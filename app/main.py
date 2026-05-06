"""
Entry point for the Resume Screener API.

Exposes FastAPI routes for submitting candidate applications against an open
job requisition and for retrieving the ranked shortlist for a given requisition.
The POST /application endpoint orchestrates the full screening pipeline:
parse → extract → strip PII → score → rank.
"""

from __future__ import annotations

import logging
from uuid import UUID

from fastapi import FastAPI, File, Query, UploadFile

from app.db import cache_rubric, get_cached_rubric, get_shortlist, save_scoring_result
from app.extractor import build_extraction_chain
from app.jd_decomposer import build_jd_decomposer_chain
from app.parser import parse_resume
from app.pii_stripper import strip_all_pii
from app.ranker import format_ranking_report, rank_candidates
from app.scorer import ScoringResult, build_scoring_chain

logger = logging.getLogger(__name__)

app = FastAPI(title="Resume Screener", version="0.1.0")


# ---------------------------------------------------------------------------
# POST /application
# ---------------------------------------------------------------------------


@app.post("/application", response_model=ScoringResult)
async def submit_application(
    resume: UploadFile = File(...),
    req_id: UUID = Query(..., description="UUID of the open job requisition to screen against."),
) -> ScoringResult:
    """
    Accept a resume file and a job requisition ID, run the full screening
    pipeline, persist the result, and return the ScoringResult.

    Args:
        resume: The uploaded resume file (PDF, DOCX, or plain text).
        req_id: The UUID of the job requisition to evaluate the candidate against.

    Returns:
        A ScoringResult with per-criterion scores, aggregate score, and any
        hard disqualifiers.
    """

    # Step 1 — Parse: convert the raw uploaded file into normalised plain text,
    # detecting the format from the filename extension (PDF / DOCX / txt).
    raw_text = parse_resume(await resume.read(), resume.filename)

    # Step 2 — PII strip: remove names, emails, phone numbers, and addresses
    # from the raw text before it is stored or passed to any LLM call, reducing
    # the risk of identity bias in downstream scoring.
    stripped_text, pii_report = strip_all_pii(raw_text)
    logger.info("PII stripped: %s", pii_report)

    # Step 3 — Extract: run the LCEL extraction chain against the PII-stripped
    # text to produce a PIIStrippedResume Pydantic model (skills, work history,
    # education, certifications, languages). The chain receives stripped_text so
    # the extracted raw_text field is already clean — no second strip needed.
    extraction_chain = build_extraction_chain(model=None)  # TODO: inject real model
    pii_safe_resume = extraction_chain.invoke({"resume_text": stripped_text})

    # Step 4 — Rubric: check whether a JDRubric for this requisition is already
    # cached in the database. If it is, reuse it to avoid a redundant LLM call.
    # Every candidate screened against the same req_id shares one rubric.
    rubric = await get_cached_rubric(req_id)
    if rubric is None:
        # No cached rubric — decompose the JD text via the LCEL chain and
        # persist the result so subsequent candidates skip this step.
        jd_chain = build_jd_decomposer_chain(model=None)  # TODO: inject real model
        rubric = jd_chain.invoke({"jd_text": ""})  # TODO: load jd_text from db by req_id
        await cache_rubric(rubric)
        logger.info("JD rubric decomposed and cached for req_id=%s", req_id)
    else:
        logger.info("JD rubric cache hit for req_id=%s", req_id)

    # Step 6 — Score: run the LCEL scoring chain which evaluates every criterion
    # in the rubric against the resume and returns per-criterion scores plus an
    # aggregate weighted score in [0.0, 1.0].
    scoring_chain = build_scoring_chain(model=None)  # TODO: inject real model
    result: ScoringResult = scoring_chain.invoke(
        {
            "resume_json": pii_safe_resume.model_dump_json(),
            "rubric_json": rubric.model_dump_json(),
            "candidate_id": str(req_id),  # TODO: generate / look up real candidate UUID
            "req_id": str(req_id),
        }
    )

    # Step 7 — Persist: write the ScoringResult to PostgreSQL so it can be
    # retrieved later via GET /shortlist/{req_id} without re-running the chain.
    await save_scoring_result(result)

    # Step 8 — Return the ScoringResult directly; the ranker is invoked at
    # shortlist retrieval time (GET /shortlist) rather than here so that the
    # ranking reflects all candidates submitted for a requisition, not just one.
    return result


# ---------------------------------------------------------------------------
# GET /shortlist/{req_id}
# ---------------------------------------------------------------------------


@app.get("/shortlist/{req_id}", response_model=list[dict])
async def get_shortlist_for_requisition(req_id: UUID) -> list[ScoringResult]:
    """
    Return all scoring results for a requisition, sorted by aggregate_score
    descending (highest-scoring candidates first).

    Args:
        req_id: The UUID of the job requisition whose shortlist is requested.

    Returns:
        A list of ScoringResult objects ordered best-match-first.
    """

    # Fetch every ScoringResult persisted for this requisition from PostgreSQL.
    results: list[ScoringResult] = await get_shortlist(req_id)

    # Pass through the ranker to apply tie-breaking, score normalisation, and
    # diversity constraints — things the db ORDER BY cannot express.
    scored_pairs = [(str(r.candidate_id), r) for r in results]
    ranked = rank_candidates(scored_pairs)

    # Serialise to dicts for the API response via format_ranking_report.
    return format_ranking_report(ranked)


# ---------------------------------------------------------------------------
# Health probe
# ---------------------------------------------------------------------------


@app.get("/health")
async def health_check() -> dict[str, str]:
    """
    Liveness probe endpoint.

    Returns:
        A dict with status 'ok' when the service is running.
    """
    pass

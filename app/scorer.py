"""
Candidate scoring engine.

Evaluates a PIIStrippedResume against a JDRubric criterion by criterion,
producing a justified score for each and an aggregate weighted score.
Hard disqualifiers (missing must-have criteria) are surfaced explicitly so
that rankers and auditors can inspect the reasoning behind every decision.
"""

from __future__ import annotations

from typing import Optional
from uuid import UUID, uuid4

from langchain.output_parsers import PydanticOutputParser
from langchain.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable, RunnableLambda
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from app.extractor import PIIStrippedResume
from app.jd_decomposer import JDRubric


class CriterionScore(BaseModel):
    """Score and justification for a single rubric criterion."""

    criterion: str = Field(
        ...,
        description="The criterion label as defined in the JDRubric.",
    )
    score: int = Field(
        ...,
        ge=0,
        le=10,
        description="Integer score from 0 (not met) to 10 (fully met).",
    )
    justification: str = Field(
        ...,
        description="One or two sentence explanation of why this score was assigned.",
    )


class ScoringResult(BaseModel):
    """
    Complete scoring output for a single candidate against a job description.

    Includes per-criterion scores, an aggregate weighted score, and any
    hard disqualifiers that would eliminate the candidate from the shortlist.
    """

    req_id: UUID = Field(
        ...,
        description="ID of the JDRubric this result is scored against.",
    )
    candidate_id: UUID = Field(
        ...,
        description="ID of the candidate being evaluated.",
    )
    scores: list[CriterionScore] = Field(
        default_factory=list,
        description="Individual criterion scores covering both must-have and nice-to-have criteria.",
    )
    aggregate_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Weighted aggregate of all criterion scores, normalised to [0.0, 1.0].",
    )
    hard_disqualifiers: list[str] = Field(
        default_factory=list,
        description="Must-have criteria that received a score of 0; these disqualify the candidate.",
    )


# ---------------------------------------------------------------------------
# LCEL chain
# ---------------------------------------------------------------------------


def build_scoring_chain(model: ChatOpenAI) -> Runnable:
    """
    Construct a LangChain LCEL chain that scores a candidate resume against a
    job description rubric and returns a structured ScoringResult.

    The chain expects two pre-serialised JSON strings (resume + rubric) and
    returns a validated ScoringResult containing per-criterion scores, a
    weighted aggregate, and any hard disqualifiers.

    The chain layout is:
        input_formatter | prompt | model | parser

    Args:
        model: A configured ChatOpenAI instance (e.g. gpt-4o).

    Returns:
        A compiled LCEL Runnable that accepts:
            {"resume_json": str, "rubric_json": str, "candidate_id": str, "req_id": str}
        and returns a validated ScoringResult instance.
    """

    # 1. Create a parser that converts the model's JSON text output into a
    #    ScoringResult Pydantic model, validating every field and constraint.
    parser = PydanticOutputParser(pydantic_object=ScoringResult)

    # 2. Build a ChatPromptTemplate with:
    #    - A system message that defines the scoring contract and injects the schema.
    #    - A human message that provides both the rubric and the resume at invocation.
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                # Instruct the model to act as an objective recruiter evaluating
                # one candidate against an explicit rubric — pure JSON output only.
                "You are an objective recruitment evaluator. "
                "You will be given a job description rubric (with must-have and "
                "nice-to-have criteria, each with a weight) and a candidate resume. "
                "Score every criterion from 0 (not met at all) to 10 (fully met). "
                "Write a one-sentence justification for each score. "
                "Compute the weighted aggregate_score (0.0–1.0). "
                "List any must-have criteria that scored 0 as hard_disqualifiers. "
                "Return ONLY a JSON object matching the schema below.\n\n"
                # Parser-generated format instructions embed the full ScoringResult
                # schema so the model knows field names, types, and valid ranges.
                "{format_instructions}",
            ),
            (
                "human",
                # Both the rubric and resume are injected as serialised JSON strings
                # to avoid any ambiguity about structure.  candidate_id and req_id
                # are passed through so the model can echo them in its output,
                # ensuring the ScoringResult is self-identifying.
                "Rubric (JSON):\n{rubric_json}\n\n"
                "Resume (JSON):\n{resume_json}\n\n"
                "candidate_id: {candidate_id}\n"
                "req_id: {req_id}",
            ),
        ]
    )

    # 3. Bind the static format instructions so callers only need to pass
    #    resume_json, rubric_json, candidate_id, and req_id at invocation.
    prompt = prompt.partial(format_instructions=parser.get_format_instructions())

    # 4. Pipe: prompt formats the four-variable message → model generates the
    #    scored JSON → parser validates it into a ScoringResult instance.
    chain = prompt | model | parser

    # 5. Return the assembled chain; invoke with:
    #    chain.invoke({
    #        "resume_json": pii_stripped_resume.model_dump_json(),
    #        "rubric_json": jd_rubric.model_dump_json(),
    #        "candidate_id": str(candidate_id),
    #        "req_id": str(rubric.req_id),
    #    })
    return chain


# ---------------------------------------------------------------------------
# Scorer functions
# ---------------------------------------------------------------------------


def score_criterion(
    criterion_label: str,
    resume: PIIStrippedResume,
) -> CriterionScore:
    """
    Evaluate a single rubric criterion against a candidate resume using an LLM.

    Args:
        criterion_label: The criterion string from CriterionWeight.criterion.
        resume: PII-stripped resume to evaluate against.

    Returns:
        A CriterionScore with a 0–10 integer score and a justification.
    """
    pass


def compute_aggregate_score(
    scores: list[CriterionScore],
    rubric: JDRubric,
) -> float:
    """
    Compute the weighted aggregate score from individual criterion scores.

    Must-have criteria are weighted according to JDRubric.must_have weights;
    nice-to-have criteria according to JDRubric.nice_to_have weights. The two
    groups are combined with a configurable split (default 70 / 30).

    Args:
        scores: List of CriterionScore objects covering all rubric criteria.
        rubric: The JDRubric providing per-criterion weights.

    Returns:
        A float in [0.0, 1.0].
    """
    pass


def identify_hard_disqualifiers(
    scores: list[CriterionScore],
    rubric: JDRubric,
) -> list[str]:
    """
    Return the labels of must-have criteria that scored 0.

    Args:
        scores: List of CriterionScore objects.
        rubric: The JDRubric identifying which criteria are must-have.

    Returns:
        A list of criterion label strings that are hard disqualifiers.
    """
    pass


def score_candidate(
    candidate_id: UUID,
    resume: PIIStrippedResume,
    rubric: JDRubric,
) -> ScoringResult:
    """
    Orchestrate per-criterion scoring and return a complete ScoringResult.

    Evaluates every criterion in the rubric (must-have and nice-to-have),
    computes the aggregate, and surfaces any hard disqualifiers.

    Args:
        candidate_id: UUID of the candidate being scored.
        resume: PII-stripped resume to evaluate.
        rubric: The JDRubric defining criteria and weights.

    Returns:
        A fully populated ScoringResult.
    """
    pass

"""
Mock ORC (Orchestration) microservice.

Simulates a lightweight orchestration sidecar that can receive scored results
for logging/auditing purposes and expose a catalogue of open job requisitions
for the main API to consume.  In production this would connect to an ATS
(Applicant Tracking System); here it returns hardcoded fixture data so the
rest of the pipeline can be developed and tested without external dependencies.
"""

from __future__ import annotations

import logging
from uuid import UUID

from fastapi import FastAPI

from app.scorer import ScoringResult

logger = logging.getLogger(__name__)

app = FastAPI(title="Mock ORC Service", version="0.1.0")


# ---------------------------------------------------------------------------
# Hardcoded requisition fixtures
# ---------------------------------------------------------------------------

_FAKE_REQUISITIONS: list[dict] = [
    {
        "req_id": "11111111-1111-1111-1111-111111111111",
        "title": "Senior Backend Engineer",
        "description": (
            "We are looking for a Senior Backend Engineer with 5+ years of Python "
            "experience, strong knowledge of FastAPI or Django, PostgreSQL, and "
            "cloud infrastructure (AWS or GCP). Experience with microservices and "
            "Docker/Kubernetes is required. Nice to have: GraphQL, Kafka, Redis."
        ),
    },
    {
        "req_id": "22222222-2222-2222-2222-222222222222",
        "title": "Machine Learning Engineer",
        "description": (
            "Seeking an ML Engineer to design and deploy production ML pipelines. "
            "Must have: Python, PyTorch or TensorFlow, MLflow, and 3+ years of "
            "hands-on ML experience. Nice to have: LangChain, vector databases, "
            "experience with LLM fine-tuning, and a master's degree in a quantitative field."
        ),
    },
    {
        "req_id": "33333333-3333-3333-3333-333333333333",
        "title": "Frontend Engineer (React)",
        "description": (
            "Join our product team as a Frontend Engineer. Must have: React 18+, "
            "TypeScript, REST API integration, and 2+ years of professional frontend "
            "experience. Nice to have: Next.js, Tailwind CSS, Storybook, and "
            "experience with design systems."
        ),
    },
]


# ---------------------------------------------------------------------------
# POST /orc/score
# ---------------------------------------------------------------------------


@app.post("/orc/score", status_code=200)
async def receive_score(result: ScoringResult) -> dict[str, str]:
    """
    Accept a ScoringResult from the main screening service, log it for audit
    purposes, and acknowledge receipt.

    In production this would write to an ATS or an audit database. Here it
    simply logs the result at INFO level so the pipeline can be traced end-to-end
    without any external dependencies.

    Args:
        result: The ScoringResult produced by the scoring chain.

    Returns:
        A dict with status 'received' confirming the payload was accepted.
    """

    # Log the incoming result so developers can inspect the full scoring output
    # in the service logs without needing a database connection.
    logger.info(
        "Received ScoringResult | req_id=%s | candidate_id=%s | aggregate=%.3f | "
        "disqualifiers=%s",
        result.req_id,
        result.candidate_id,
        result.aggregate_score,
        result.hard_disqualifiers,
    )

    # Return a minimal acknowledgement so the caller knows the POST succeeded.
    return {"status": "received"}


# ---------------------------------------------------------------------------
# GET /orc/requisitions
# ---------------------------------------------------------------------------


@app.get("/orc/requisitions")
async def list_requisitions() -> list[dict]:
    """
    Return a catalogue of open job requisitions that candidates can be screened
    against.

    In production this would query an ATS API or a database table. Here it
    returns a hardcoded list of three realistic job postings so that the
    screening pipeline can be exercised without external dependencies.

    Returns:
        A list of dicts, each with req_id, title, and description fields.
    """

    # Return the module-level fixture list directly — no database call needed.
    return _FAKE_REQUISITIONS


# ---------------------------------------------------------------------------
# Health probe
# ---------------------------------------------------------------------------


@app.get("/health")
async def health_check() -> dict[str, str]:
    """
    Liveness probe for the mock ORC service.

    Returns:
        A dict with status 'ok'.
    """
    return {"status": "ok"}

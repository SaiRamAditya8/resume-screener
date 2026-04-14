"""
Job description decomposer.

Parses a raw job description string and decomposes it into a structured
rubric: must-have criteria with weights, nice-to-have criteria with weights,
minimum experience level, and domain classification. The resulting JDRubric
is used downstream by the scorer to evaluate each candidate criterion by
criterion.
"""

from __future__ import annotations

from uuid import UUID, uuid4

from langchain.output_parsers import PydanticOutputParser
from langchain.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class CriterionWeight(BaseModel):
    """A single scoreable criterion extracted from a job description."""

    criterion: str = Field(
        ...,
        description="Human-readable label for the criterion (e.g. 'Python', '5+ years backend experience').",
    )
    weight: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Relative importance of this criterion; weights within a group should sum to 1.0.",
    )
    is_must_have: bool = Field(
        ...,
        description="True if the criterion is mandatory; False if it is a bonus.",
    )


class JDRubric(BaseModel):
    """
    Structured rubric derived from a job description.

    Encodes must-have and nice-to-have criteria with associated weights so
    that the scorer can produce a fully justified, weighted score for each
    candidate.
    """

    req_id: UUID = Field(
        default_factory=uuid4,
        description="Unique identifier for this job requirement / rubric.",
    )
    must_have: list[CriterionWeight] = Field(
        default_factory=list,
        description="Mandatory criteria; absence of any single one is a hard disqualifier.",
    )
    nice_to_have: list[CriterionWeight] = Field(
        default_factory=list,
        description="Preferred criteria that boost the score but are not eliminatory.",
    )
    experience_level: str = Field(
        ...,
        description="Seniority band inferred from the JD (e.g. 'junior', 'mid', 'senior', 'lead').",
    )
    domain: str = Field(
        ...,
        description="Primary industry or technical domain of the role (e.g. 'fintech', 'ml-ops', 'frontend').",
    )


# ---------------------------------------------------------------------------
# LCEL chain
# ---------------------------------------------------------------------------


def build_jd_decomposer_chain(model: ChatOpenAI) -> Runnable:
    """
    Construct a LangChain LCEL chain that decomposes a job description into a
    structured JDRubric with weighted must-have and nice-to-have criteria.

    The chain layout is:
        prompt | model | parser

    Args:
        model: A configured ChatOpenAI instance (e.g. gpt-4o).

    Returns:
        A compiled LCEL Runnable that accepts {"jd_text": str} and returns a
        validated JDRubric instance.
    """

    # 1. Create a parser that will validate and coerce the model's JSON output
    #    into a JDRubric Pydantic model, including UUID generation for req_id.
    parser = PydanticOutputParser(pydantic_object=JDRubric)

    # 2. Build a ChatPromptTemplate with a system message defining the model's
    #    role and a human message that receives the raw JD text at invocation time.
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                # Tell the model to act as a job analysis expert whose sole job
                # is to decompose a JD into a machine-readable rubric — no prose.
                "You are an expert job description analyst. "
                "Decompose the provided job description into a structured rubric. "
                "Identify must-have criteria (hard requirements) and nice-to-have "
                "criteria (preferred), assign each a weight so weights within each "
                "group sum to 1.0, infer the experience level, and classify the domain. "
                "Return ONLY a JSON object matching the schema below.\n\n"
                # Inject parser-generated schema instructions into the system prompt
                # so the model understands every field name, type, and constraint.
                "{format_instructions}",
            ),
            (
                "human",
                # The raw JD text is injected here at chain invocation time.
                "Decompose the following job description:\n\n{jd_text}",
            ),
        ]
    )

    # 3. Bind the static format instructions into the prompt so callers only
    #    need to pass {jd_text}; avoids repeating the schema string at each call.
    prompt = prompt.partial(format_instructions=parser.get_format_instructions())

    # 4. Pipe the prompt into the model (generates text) then into the parser
    #    (validates and converts that text into a JDRubric instance).
    chain = prompt | model | parser

    # 5. Return the chain; callers invoke it with chain.invoke({"jd_text": ...}).
    return chain


# ---------------------------------------------------------------------------
# Decomposer functions
# ---------------------------------------------------------------------------


def extract_must_have_criteria(jd_text: str) -> list[CriterionWeight]:
    """
    Identify mandatory criteria from a job description and assign weights.

    Args:
        jd_text: Raw job description text.

    Returns:
        A list of CriterionWeight objects flagged as must-have, weights summing to 1.0.
    """
    pass


def extract_nice_to_have_criteria(jd_text: str) -> list[CriterionWeight]:
    """
    Identify preferred but non-mandatory criteria from a job description.

    Args:
        jd_text: Raw job description text.

    Returns:
        A list of CriterionWeight objects flagged as nice-to-have, weights summing to 1.0.
    """
    pass


def infer_experience_level(jd_text: str) -> str:
    """
    Classify the seniority level implied by the job description.

    Args:
        jd_text: Raw job description text.

    Returns:
        A seniority string: one of 'junior', 'mid', 'senior', 'lead', or 'unknown'.
    """
    pass


def infer_domain(jd_text: str) -> str:
    """
    Identify the primary technical or industry domain of the role.

    Args:
        jd_text: Raw job description text.

    Returns:
        A domain label string (e.g. 'backend', 'data-science', 'devops').
    """
    pass


def decompose_job_description(jd_text: str) -> JDRubric:
    """
    Orchestrate all extractors and return a fully populated JDRubric.

    Makes a single LLM call with a structured-output prompt to populate all
    fields efficiently, generating a req_id automatically.

    Args:
        jd_text: Raw job description text.

    Returns:
        A JDRubric with must-have/nice-to-have criteria, experience level, and domain.
    """
    pass

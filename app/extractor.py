"""
Structured field extractor for resumes.

Uses an LLM (via the Anthropic API) to extract structured candidate
information from plain-text resume content. Output is a validated Pydantic v2
model representing skills, experience, education, and other relevant fields.
PII fields (name, email, phone, address) are intentionally absent from the
persisted models — use PIIStrippedResume for downstream scoring.
"""

from __future__ import annotations

from typing import Optional

from langchain.output_parsers import PydanticOutputParser
from langchain.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


class WorkExperience(BaseModel):
    """A single role or position from a candidate's work history."""

    title: str = Field(..., description="Job title held in this role.")
    company: str = Field(..., description="Name of the employer or organisation.")
    duration_months: Optional[int] = Field(
        None,
        description="Approximate length of the role in months; None if ongoing or unknown.",
    )
    responsibilities: list[str] = Field(
        default_factory=list,
        description="Bullet-point responsibilities and achievements in this role.",
    )


class Education(BaseModel):
    """A single educational qualification obtained by the candidate."""

    degree: str = Field(..., description="Degree or qualification title (e.g. 'BSc Computer Science').")
    institution: str = Field(..., description="Name of the awarding institution.")
    year: Optional[int] = Field(
        None,
        description="Year of graduation or expected graduation; None if not stated.",
    )


class ResumeData(BaseModel):
    """
    Fully structured representation of a candidate's resume.

    Contains all extractable fields including raw text for audit purposes.
    This model retains PII — use PIIStrippedResume for scoring.
    """

    work_history: list[WorkExperience] = Field(
        default_factory=list,
        description="Work experience entries in reverse-chronological order.",
    )
    education: list[Education] = Field(
        default_factory=list,
        description="Educational qualifications, most recent first.",
    )
    skills: list[str] = Field(
        default_factory=list,
        description="Deduplicated list of technical and soft skills.",
    )
    certifications: list[str] = Field(
        default_factory=list,
        description="Professional certifications and licences.",
    )
    languages: list[str] = Field(
        default_factory=list,
        description="Spoken or written languages the candidate lists.",
    )
    raw_text: str = Field(..., description="Original plain-text content of the resume before extraction.")


class PIIStrippedResume(BaseModel):
    """
    Resume data with all personally identifiable information removed.

    Identical structure to ResumeData but explicitly excludes name, email,
    phone, and address fields so that downstream scorers cannot inadvertently
    access or act on identity information.
    """

    work_history: list[WorkExperience] = Field(
        default_factory=list,
        description="Work experience entries in reverse-chronological order.",
    )
    education: list[Education] = Field(
        default_factory=list,
        description="Educational qualifications, most recent first.",
    )
    skills: list[str] = Field(
        default_factory=list,
        description="Deduplicated list of technical and soft skills.",
    )
    certifications: list[str] = Field(
        default_factory=list,
        description="Professional certifications and licences.",
    )
    languages: list[str] = Field(
        default_factory=list,
        description="Spoken or written languages the candidate lists.",
    )
    raw_text: str = Field(
        ...,
        description="PII-scrubbed plain-text of the resume used for keyword scoring.",
    )

    # Explicitly document excluded PII fields so the omission is intentional:
    # name, email, phone, address — see app/pii_stripper.py for removal logic.


# ---------------------------------------------------------------------------
# LCEL chain
# ---------------------------------------------------------------------------


def build_extraction_chain(model: ChatOpenAI) -> Runnable:
    """
    Construct a LangChain LCEL chain that extracts structured resume fields.

    The chain layout is:
        prompt | model | parser

    Args:
        model: A configured ChatOpenAI instance (e.g. gpt-4o).

    Returns:
        A compiled LCEL Runnable that accepts {"resume_text": str} and returns
        a validated ResumeData instance.
    """

    # 1. Create a parser that converts the model's text output into a
    #    PIIStrippedResume Pydantic model (the chain always receives pre-stripped
    #    text, so there is no need for an intermediate ResumeData step).
    parser = PydanticOutputParser(pydantic_object=PIIStrippedResume)

    # 2. Build a ChatPromptTemplate with two messages:
    #    - A system message that tells the model its role and output contract.
    #    - A human message that injects the raw resume text at call time.
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                # Instruct the model to act as a resume parser and to return
                # only valid JSON matching the ResumeData schema — no prose.
                "You are an expert resume parser. "
                "Extract all resume fields and return ONLY a JSON object that "
                "strictly conforms to the following schema.\n\n"
                # Inject the parser's format instructions (field names, types,
                # and any constraints) so the model knows the exact shape expected.
                "{format_instructions}",
            ),
            (
                "human",
                # Placeholder variable; callers pass resume_text=<string>.
                "Parse the following resume:\n\n{resume_text}",
            ),
        ]
    )

    # 3. Pre-fill the static {format_instructions} variable so callers only
    #    need to supply {resume_text}; partial() binds a value before chain execution.
    prompt = prompt.partial(format_instructions=parser.get_format_instructions())

    # 4. Assemble the LCEL chain using the pipe operator:
    #    prompt formats the messages → model generates text → parser validates JSON.
    chain = prompt | model | parser

    # 5. Return the chain; callers invoke it with chain.invoke({"resume_text": ...}).
    return chain


# ---------------------------------------------------------------------------
# Extractor functions
# ---------------------------------------------------------------------------


def extract_skills(text: str) -> list[str]:
    """
    Identify and return the list of technical and soft skills from resume text.

    Args:
        text: Normalised plain-text resume content.

    Returns:
        A deduplicated list of skill strings.
    """
    pass


def extract_experience(text: str) -> list[WorkExperience]:
    """
    Parse work history sections and return structured experience entries.

    Args:
        text: Normalised plain-text resume content.

    Returns:
        A list of WorkExperience objects in reverse-chronological order.
    """
    pass


def extract_education(text: str) -> list[Education]:
    """
    Parse education sections and return structured qualification entries.

    Args:
        text: Normalised plain-text resume content.

    Returns:
        A list of Education objects.
    """
    pass


def extract_certifications(text: str) -> list[str]:
    """
    Identify professional certifications and licences from resume text.

    Args:
        text: Normalised plain-text resume content.

    Returns:
        A list of certification name strings.
    """
    pass


def extract_resume_data(text: str) -> ResumeData:
    """
    Orchestrate all extractors and return a fully populated ResumeData.

    Makes a single LLM call with a structured-output prompt to populate all
    fields, then falls back to individual extractors for any missing sections.

    Args:
        text: Normalised plain-text resume content (may still contain PII).

    Returns:
        A ResumeData instance with all available fields populated.
    """
    pass


def strip_pii_from_resume(resume: ResumeData, stripped_text: str) -> PIIStrippedResume:
    """
    Convert a ResumeData into a PIIStrippedResume using pre-cleaned text.

    Args:
        resume: The fully extracted ResumeData (may contain PII in raw_text).
        stripped_text: PII-redacted version of the raw text from pii_stripper.

    Returns:
        A PIIStrippedResume safe to pass to the scorer.
    """
    pass

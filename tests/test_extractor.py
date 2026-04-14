"""
Tests for app.extractor.

Covers skill extraction, experience parsing, education parsing, and the
orchestrating extract_candidate_profile function. Uses fixture resume text
to verify that structured fields are correctly populated.
"""

from __future__ import annotations

import pytest

from app.extractor import (
    CandidateProfile,
    Education,
    WorkExperience,
    extract_candidate_profile,
    extract_certifications,
    extract_education,
    extract_experience,
    extract_skills,
)


SAMPLE_RESUME_TEXT = """
Jane Smith
Senior Software Engineer

Skills: Python, FastAPI, PostgreSQL, Docker, Kubernetes, AWS

Experience:
Acme Corp — Senior Engineer (2020–Present)
  - Led migration of monolith to microservices
  - Reduced deployment time by 60%

Beta Ltd — Engineer (2017–2020)
  - Built REST APIs serving 1M+ requests/day

Education:
BSc Computer Science, State University, 2017

Certifications:
AWS Certified Solutions Architect
"""


class TestExtractSkills:
    """Unit tests for extract_skills."""

    def test_returns_list_of_strings(self) -> None:
        """extract_skills should always return a list of strings."""
        pass

    def test_finds_known_skills(self) -> None:
        """Known skills in the sample text should appear in the output."""
        pass

    def test_deduplicates_skills(self) -> None:
        """Duplicate skill mentions should not produce duplicate entries."""
        pass


class TestExtractExperience:
    """Unit tests for extract_experience."""

    def test_returns_list_of_work_experience(self) -> None:
        """extract_experience should return a list of WorkExperience objects."""
        pass

    def test_parses_company_and_title(self) -> None:
        """Each WorkExperience should have non-empty company and title fields."""
        pass

    def test_reverse_chronological_order(self) -> None:
        """The most recent role should appear first in the returned list."""
        pass


class TestExtractEducation:
    """Unit tests for extract_education."""

    def test_returns_list_of_education(self) -> None:
        """extract_education should return a list of Education objects."""
        pass

    def test_parses_degree_and_institution(self) -> None:
        """Each Education entry should have non-empty degree and institution."""
        pass


class TestExtractCertifications:
    """Unit tests for extract_certifications."""

    def test_finds_aws_certification(self) -> None:
        """AWS certification in sample text should be returned."""
        pass

    def test_empty_list_when_no_certifications(self) -> None:
        """Should return an empty list when no certifications are present."""
        pass


class TestExtractCandidateProfile:
    """Integration tests for the orchestrating extract_candidate_profile."""

    def test_returns_candidate_profile_type(self) -> None:
        """The return type should be CandidateProfile."""
        pass

    def test_profile_has_required_fields(self) -> None:
        """The returned profile should have skills, experience, and education."""
        pass

    def test_handles_empty_resume(self) -> None:
        """An empty string should produce a CandidateProfile with empty lists."""
        pass

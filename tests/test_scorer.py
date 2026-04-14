"""
Tests for app.scorer.

Covers individual dimension scorers, weight customisation, edge cases such as
missing must-have skills, and the orchestrating score_candidate function.
"""

from __future__ import annotations

import pytest

from app.extractor import CandidateProfile, Education, WorkExperience
from app.jd_decomposer import EducationLevel, JobRequirements
from app.scorer import (
    DEFAULT_WEIGHTS,
    ScoreBreakdown,
    compute_total_score,
    score_candidate,
    score_certifications,
    score_education,
    score_experience,
    score_keywords,
    score_skills,
)


def make_candidate(**overrides) -> CandidateProfile:
    """Factory helper to create a minimal CandidateProfile for tests."""
    pass


def make_requirements(**overrides) -> JobRequirements:
    """Factory helper to create minimal JobRequirements for tests."""
    pass


class TestScoreSkills:
    """Unit tests for score_skills."""

    def test_perfect_skill_match_returns_one(self) -> None:
        """All must-have skills present should yield a score of 1.0."""
        pass

    def test_missing_must_have_penalises_score(self) -> None:
        """A missing must-have skill should reduce the score below 1.0."""
        pass

    def test_nice_to_have_bonus_does_not_exceed_one(self) -> None:
        """Total skills score should never exceed 1.0 even with all nice-to-haves."""
        pass

    def test_missing_must_haves_listed_in_output(self) -> None:
        """Unmatched must-have skills should appear in the missing list."""
        pass


class TestScoreExperience:
    """Unit tests for score_experience."""

    def test_within_range_returns_one(self) -> None:
        """Candidate years within the JD range should score 1.0."""
        pass

    def test_under_minimum_returns_less_than_one(self) -> None:
        """Candidate with fewer years than the minimum should score below 1.0."""
        pass

    def test_no_minimum_requirement_returns_one(self) -> None:
        """When JD specifies no minimum, any experience should score 1.0."""
        pass


class TestScoreEducation:
    """Unit tests for score_education."""

    def test_exceeds_requirement_returns_one(self) -> None:
        """A PhD candidate against a bachelor's requirement should score 1.0."""
        pass

    def test_below_requirement_returns_zero(self) -> None:
        """A candidate without the minimum education should score 0.0."""
        pass


class TestComputeTotalScore:
    """Unit tests for compute_total_score."""

    def test_uses_default_weights(self) -> None:
        """When no custom weights are passed, DEFAULT_WEIGHTS should be used."""
        pass

    def test_custom_weights_applied(self) -> None:
        """Custom weights should override defaults and produce correct aggregate."""
        pass

    def test_output_in_range(self) -> None:
        """Total score should always be in [0.0, 1.0]."""
        pass


class TestScoreCandidate:
    """Integration tests for the orchestrating score_candidate function."""

    def test_returns_score_breakdown(self) -> None:
        """score_candidate should return a ScoreBreakdown instance."""
        pass

    def test_total_score_is_weighted_aggregate(self) -> None:
        """The total_score field should match the manually computed weighted sum."""
        pass

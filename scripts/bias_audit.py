"""
Bias audit script.

Analyses historical screening results to detect statistical bias patterns
across protected demographic proxies (e.g. institution prestige, name-derived
gender signals, graduation year as an age proxy). Outputs a bias report with
fairness metrics including demographic parity and equalised odds approximations.

Run as a standalone script:
    python scripts/bias_audit.py --jd-id <uuid> [--output report.json]
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from uuid import UUID


@dataclass
class BiasMetrics:
    """Fairness metrics computed for a single demographic proxy group."""

    group_name: str
    proxy_attribute: str
    candidate_count: int
    mean_score: float
    pass_rate: float          # Fraction of candidates above a threshold
    demographic_parity_gap: float   # Difference from overall pass rate
    adverse_impact_ratio: float     # Lowest group rate / highest group rate


@dataclass
class AuditReport:
    """Full bias audit report for a job description."""

    jd_id: UUID
    total_candidates: int
    overall_pass_rate: float
    metrics_by_proxy: list[BiasMetrics]
    flagged_proxies: list[str]   # Proxies with adverse impact ratio < 0.8
    recommendations: list[str]


def load_scoring_results(jd_id: UUID) -> list[dict]:
    """
    Load all scoring results for the given JD from the database or a CSV dump.

    Args:
        jd_id: The job description UUID to audit.

    Returns:
        A list of dicts each containing candidate_id, aggregate_score, and
        any available demographic proxy fields.
    """
    pass


def compute_demographic_parity(
    results: list[dict],
    proxy_field: str,
    threshold: float,
) -> list[BiasMetrics]:
    """
    Calculate pass-rate disparities across groups defined by a proxy field.

    Args:
        results: List of scoring result dicts.
        proxy_field: The dict key representing the proxy attribute (e.g. 'institution').
        threshold: The score cutoff used to define a 'pass'.

    Returns:
        A list of BiasMetrics, one per unique group value.
    """
    pass


def compute_adverse_impact_ratio(metrics: list[BiasMetrics]) -> float:
    """
    Compute the four-fifths (80%) rule adverse impact ratio across groups.

    The ratio is defined as the selection rate of the lowest-rate group
    divided by the selection rate of the highest-rate group.  A value below
    0.8 indicates potential adverse impact.

    Args:
        metrics: List of BiasMetrics for each subgroup.

    Returns:
        The adverse impact ratio as a float in [0.0, 1.0].
    """
    pass


def generate_recommendations(metrics: list[BiasMetrics]) -> list[str]:
    """
    Produce human-readable recommendations for any flagged bias patterns.

    Args:
        metrics: List of BiasMetrics with adverse impact ratios populated.

    Returns:
        A list of recommendation strings.
    """
    pass


def run_audit(jd_id: UUID, output_path: Optional[Path] = None) -> AuditReport:
    """
    Orchestrate the full bias audit for a job description and optionally
    write the report to a JSON file.

    Args:
        jd_id: The UUID of the job description to audit.
        output_path: Optional file path to write the JSON report.

    Returns:
        A fully populated AuditReport.
    """
    pass


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for the bias audit script."""
    pass


if __name__ == "__main__":
    args = parse_args()
    report = run_audit(
        jd_id=UUID(args.jd_id),
        output_path=Path(args.output) if args.output else None,
    )

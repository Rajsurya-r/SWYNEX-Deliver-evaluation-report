"""Single-command entrypoint to regenerate the full Task 4 evaluation report."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.runner import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the SWYNEX Task 4 simulated support triage agent evaluation pipeline."
    )
    parser.add_argument(
        "--latency-rounds",
        type=int,
        default=200,
        help="Number of timed benchmark rounds per agent (default: 200).",
    )
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parent
    run_pipeline(project_root=project_root, latency_rounds=args.latency_rounds)


if __name__ == "__main__":
    main()

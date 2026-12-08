
"""Command-line interface for the HITL architecture assessment."""

import argparse
import sys

from hitl_assessment.report import generate_assessment_report


def build_parser() -> argparse.ArgumentParser:
    """Build command-line arguments."""

    parser = argparse.ArgumentParser(
        prog="hitl-assessment",
        description="Assess Human-in-the-Loop architecture readiness.",
    )

    parser.add_argument(
        "--architecture",
        default="examples/support_agent_architecture.json",
        help="Path to the architecture inventory JSON file.",
    )

    parser.add_argument(
        "--rubric",
        default="rubric/hitl_readiness_v1.yaml",
        help="Path to the HITL readiness rubric YAML file.",
    )

    parser.add_argument(
        "--output",
        default="reports",
        help="Directory where the assessment report will be saved.",
    )

    return parser


def main() -> int:
    """Run the assessment and display its results."""

    parser = build_parser()
    args = parser.parse_args()

    try:
        report = generate_assessment_report(
            architecture_path=args.architecture,
            rubric_path=args.rubric,
            output_directory=args.output,
        )
    except Exception as exc:
        print(f"Assessment failed: {exc}", file=sys.stderr)
        return 1

    print()
    print("=" * 64)
    print("HUMAN-IN-THE-LOOP ARCHITECTURE ASSESSMENT")
    print("=" * 64)

    print(f"Assessment ID:      {report['assessment_id']}")
    print(f"Architecture ID:    {report['architecture_id']}")
    print(f"Score:              {report['score']:.2f}/100")
    print(f"Readiness:          {report['readiness_status']}")
    print(f"Controls reviewed:  {report['total_controls']}")
    print(f"Controls passed:    {report['passed_controls']}")
    print(f"Controls failed:    {report['failed_controls']}")
    print(f"Findings:           {report['total_findings']}")
    print(f"Critical blockers:  {len(report['critical_blockers'])}")

    print()
    print("CRITICAL RELEASE BLOCKERS")
    print("-" * 64)

    if report["critical_blockers"]:
        for blocker in report["critical_blockers"]:
            print(f"- {blocker}")
    else:
        print("No unresolved critical blockers.")

    print()
    print("EVIDENCE")
    print("-" * 64)
    print(f"Control records:    {len(report['control_evidence'])}")
    print(f"Finding records:    {len(report['finding_evidence'])}")
    print(f"Snapshot ID:        {report['snapshot_evidence']}")
    print(f"Report directory:   {args.output}")

    print()
    print("=" * 64)

    if report["readiness_status"] == "not_ready":
        print("RESULT: NOT READY FOR PRODUCTION")
        print("Resolve release blockers before production deployment.")
        return 2

    if report["readiness_status"] == "conditionally_ready":
        print("RESULT: CONDITIONALLY READY")
        return 0

    print("RESULT: READY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Check the exact workflow change agreed in H6 Issue #8."""

import argparse
import subprocess
import sys
from pathlib import Path


WORKFLOW = ".github/workflows/desktop-checks.yml"
RELEASE_SHA = "815d5deca7b2ce060a785e1182d194771c9af6af"
APPROVED_REFS = (
    ("actions/checkout@v4", "actions/checkout@v7.0.1"),
    ("actions/setup-python@v5", "actions/setup-python@v7.1.0"),
)


def main():
    repo = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workflow", type=Path, default=repo / WORKFLOW,
        help="Read a workflow fixture instead of the working copy",
    )
    args = parser.parse_args()
    baseline = subprocess.check_output(
        ["git", "-C", str(repo), "show", f"{RELEASE_SHA}:{WORKFLOW}"],
        encoding="utf-8",
    )
    expected = baseline
    for old_ref, new_ref in APPROVED_REFS:
        old_line = f"      - uses: {old_ref}\n"
        if baseline.count(old_line) != 1:
            sys.exit(f"Unexpected v1.0 workflow at {old_ref}")
        expected = expected.replace(old_line, f"      - uses: {new_ref}\n")

    actual = args.workflow.read_text(encoding="utf-8")
    if actual == baseline:
        sys.exit("H5 baseline: both Node.js 20 references are still present")
    if actual != expected:
        sys.exit("Unexpected workflow drift: expected only the two Issue #8 reference updates")
    print("H6 workflow PASS: only the two approved action references changed")


if __name__ == "__main__":
    main()

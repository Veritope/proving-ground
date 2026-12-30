#!/usr/bin/env python3
"""30-second zero-dependency quickstart for the Veritope Proving Ground benchmark.

Usage:
    python3 quickstart.py
"""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from evaluate import evaluate_submission_dir, format_leaderboard_table
from examples.my_pipeline import generate_submission


def main() -> None:
    print("=" * 86)
    print("  VERITOPE PROVING GROUND — OPEN PRECLINICAL & CLINICAL BENCHMARK QUICKSTART")
    print("  Zero external pip dependencies · Air-gapped sys.addaudithook inference guard")
    print("=" * 86)

    sub_root = REPO_ROOT / "submissions"
    reports = [
        evaluate_submission_dir(d)
        for d in sorted(sub_root.iterdir())
        if d.is_dir() and (d / "metadata.json").is_file()
    ]

    with tempfile.TemporaryDirectory() as tmp:
        starter_dir = generate_submission(
            team_slug="your-starter-template",
            model_name="Starter Template (examples/my_pipeline.py)",
            out_root=Path(tmp),
        )
        starter_rep = evaluate_submission_dir(starter_dir)
        reports.append(starter_rep)

    print("\nLIVE BENCHMARK STANDINGS (Can your pipeline beat #1?):\n")
    print(format_leaderboard_table(reports))

    print("\n" + "-" * 86)
    print("HOW TO TEST YOUR OWN MODEL & ENTER THE LEADERBOARD:")
    print("  1. Edit the predict_* functions in examples/my_pipeline.py with your model.")
    print("  2. Generate your submission bundle:")
    print("       python3 examples/my_pipeline.py --team <your-lab-or-handle> --name '<Your Model>'")
    print("  3. Verify locally and inspect your SHA-256 receipt:")
    print("       python3 evaluate.py --submission submissions/<your-lab-or-handle>")
    print("  4. Open a Pull Request adding submissions/<your-lab-or-handle>/ to enter")
    print("     LEADERBOARD.md—including locked predictions on 11 live 2027 cancer trials!")
    print("-" * 86)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Evaluate one or all submissions across the Veritope Proving Ground benchmark tracks."""
from __future__ import annotations

from collections import Counter
import argparse
import json
from pathlib import Path
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from proving_ground.metrics import (
    canonical_sha256,
    load_jsonl,
    score_binary_safety_track,
    score_clinical_trials_track,
    verify_unlabeled_trial_predictions,
)


def evaluate_submission_dir(sub_dir: Path, data_dir: Path | None = None) -> dict[str, Any]:
    data_root = data_dir or (REPO_ROOT / "data")
    meta_path = sub_dir / "metadata.json"
    if not meta_path.is_file():
        raise ValueError(f"Missing metadata.json in {sub_dir}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if meta.get("uses_post_trial_data") is not False:
        raise ValueError(f"{sub_dir}: metadata.json must declare 'uses_post_trial_data': false")

    report: dict[str, Any] = {
        "submission_id": sub_dir.name,
        "team": meta.get("team", sub_dir.name),
        "model_name": meta.get("model_name", sub_dir.name),
        "zero_network_airgapped": bool(meta.get("zero_network_airgapped", False)),
        "tracks": {},
    }

    t3_dev_file = sub_dir / "track3_dev_val_81.jsonl"
    if t3_dev_file.is_file():
        t3_labels = load_jsonl(data_root / "track3_clinical_trials/dev_val_81_labels.jsonl")
        report["tracks"]["track3_dev_val_81"] = score_clinical_trials_track(
            load_jsonl(t3_dev_file),
            t3_labels,
            split_name="dev_val_81",
        )

    t3_hold_file = sub_dir / "track3_sealed_holdout_126.jsonl"
    if t3_hold_file.is_file():
        t3_hold_in = load_jsonl(data_root / "track3_clinical_trials/sealed_holdout_126_unlabeled.jsonl")
        report["tracks"]["track3_sealed_holdout_126"] = verify_unlabeled_trial_predictions(
            load_jsonl(t3_hold_file),
            t3_hold_in,
            id_key="case_id",
            track_id="track3_sealed_holdout_126",
        )

    t1_file = sub_dir / "track1_safety_64.jsonl"
    if t1_file.is_file():
        t1_labels = load_jsonl(data_root / "track1_safety_64/reference_labels.jsonl")
        report["tracks"]["track1_safety_64"] = score_binary_safety_track(
            load_jsonl(t1_file),
            t1_labels,
            track_id="track1_safety_64",
            check_attribution=True,
        )

    t3_mech_file = sub_dir / "track3_mechano_80.jsonl"
    if t3_mech_file.is_file():
        t3_mech_labels = load_jsonl(data_root / "track3_mechano_80/reference_labels.jsonl")
        report["tracks"]["track3_mechano_80"] = score_binary_safety_track(
            load_jsonl(t3_mech_file),
            t3_mech_labels,
            track_id="track3_mechano_80",
            check_attribution=False,
        )

    t2_file = sub_dir / "track2_dynamic_48.jsonl"
    if t2_file.is_file():
        t2_labels = load_jsonl(data_root / "track2_dynamic_48/reference_labels.jsonl")
        report["tracks"]["track2_dynamic_48"] = score_binary_safety_track(
            load_jsonl(t2_file),
            t2_labels,
            track_id="track2_dynamic_48",
            check_attribution=False,
        )

    t4_file = sub_dir / "track4_prospective_2027.jsonl"
    if t4_file.is_file():
        t4_rows = load_jsonl(t4_file)
        t4_in = load_jsonl(data_root / "track4_prospective_2027/prospective_2027_11.jsonl")
        verified = verify_unlabeled_trial_predictions(
            t4_rows,
            t4_in,
            id_key="prediction_id",
            track_id="track4_prospective_2027",
        )
        counts = Counter(r["predicted_outcome_class"] for r in t4_rows)
        verified["class_counts"] = {
            "clean_clinical_response": int(counts.get("clean_clinical_response", 0)),
            "toxicity_failure": int(counts.get("toxicity_failure", 0)),
            "efficacy_or_sink_failure": int(counts.get("efficacy_or_sink_failure", 0)),
        }
        report["tracks"]["track4_prospective_2027"] = verified

    if not report["tracks"]:
        raise ValueError(f"{sub_dir}: no track prediction files found")

    report["submission_receipt_sha256"] = canonical_sha256(report["tracks"])
    return report


def format_leaderboard_table(reports: list[dict[str, Any]]) -> str:
    def _sort_key(r: dict[str, Any]) -> tuple[float, float, float, float]:
        t3_clin = r["tracks"].get("track3_dev_val_81", {})
        t1 = r["tracks"].get("track1_safety_64", {})
        t3_mech = r["tracks"].get("track3_mechano_80", {})
        t2 = r["tracks"].get("track2_dynamic_48", {})
        return (
            float(t3_clin.get("balanced_accuracy", -1.0)),
            float(t1.get("auroc", -1.0)),
            float(t3_mech.get("auroc", -1.0)),
            float(t2.get("auroc", -1.0)),
        )

    ordered = sorted(reports, key=_sort_key, reverse=True)
    lines = [
        "| Rank | Pipeline / Model | ★ Clinical Trial Hill-Climb (1,560 Train → 81 Unseen-Family Test) | 64-Drug Whole-Body Safety | 80-Drug Scarred-Organ & Force | 48-Drug Dynamic & Bridge Height |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for idx, rep in enumerate(ordered, start=1):
        t3_clin = rep["tracks"].get("track3_dev_val_81")
        t1 = rep["tracks"].get("track1_safety_64")
        t3_mech = rep["tracks"].get("track3_mechano_80")
        t2 = rep["tracks"].get("track2_dynamic_48")

        t3_clin_str = (
            f"**{t3_clin['balanced_accuracy']*100:.1f}%** bal (`{t3_clin['accuracy']*100:.1f}%` acc · Brier `{t3_clin['brier_score']:.3f}`)"
            if t3_clin
            else "Not evaluated"
        )
        t1_str = (
            f"{t1['hazards_caught']}/32 caught · {t1['safe_drugs_falsely_flagged']}/32 FP · `{t1['auroc']:.3f}`"
            if t1
            else "Not evaluated"
        )
        t3_mech_str = (
            f"{t3['hazards_caught']}/40 caught · {t3['safe_drugs_falsely_flagged']}/40 FP · `{t3['auroc']:.3f}`"
            if (t3 := t3_mech)
            else "Not evaluated"
        )
        t2_str = (
            f"{t2['hazards_caught']}/24 caught · `{t2['auroc']:.3f}` ({t2['balanced_accuracy']*100:.1f}%)"
            if t2
            else "Not evaluated"
        )
        lines.append(
            f"| #{idx} | **{rep['model_name']}** ({rep['team']}) | {t3_clin_str} | {t1_str} | {t3_mech_str} | {t2_str} |"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Score Veritope Proving Ground benchmark submissions.")
    parser.add_argument("--submission", type=Path, help="Path to a single submissions/<team> folder")
    parser.add_argument("--all", action="store_true", help="Evaluate all folders inside submissions/")
    parser.add_argument("--markdown", action="store_true", help="Print Markdown leaderboard table")
    args = parser.parse_args()

    if args.submission:
        rep = evaluate_submission_dir(args.submission)
        print(json.dumps(rep, indent=2, sort_keys=True))
        return

    sub_root = REPO_ROOT / "submissions"
    dirs = sorted(p for p in sub_root.iterdir() if p.is_dir() and (p / "metadata.json").is_file())
    reports = [evaluate_submission_dir(d) for d in dirs]
    if args.markdown:
        print(format_leaderboard_table(reports))
    else:
        print(json.dumps(reports, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

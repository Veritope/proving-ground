#!/usr/bin/env python3
"""Starter template: plug in your own drug-safety & clinical-outcome pipeline!

Run directly:
    python3 examples/my_pipeline.py --team my-lab-pipeline

Every prediction callback runs inside `run_airgapped(...)`, which uses CPython's
`sys.addaudithook` to guarantee zero network calls and zero label-file peeking
during inference—the exact same anti-cheating rules used by the Veritope Proving Ground.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from proving_ground.airgap import run_airgapped
from proving_ground.metrics import OUTCOME_CLASSES, load_jsonl


def _extract_numeric_vector(trial: dict[str, Any]) -> list[float]:
    """Simple pure-Python feature extractor from blinded preclinical trial inputs."""
    df = trial.get("drug_features") or {}
    tb = trial.get("target_biology") or {}
    pf = trial.get("protocol_features") or {}
    cf = trial.get("compartment_features") or {}
    sc = trial.get("schedule_and_chemistry") or {}
    return [
        math.log1p(max(0.0, float(df.get("mw_da", 0.0)))) / 12.0,
        float(df.get("alogp", 0.0)) / 6.0,
        float(df.get("ro5_violations", 0.0)) / 4.0,
        1.0 if df.get("is_biologic") else 0.0,
        1.0 if df.get("is_adc") else 0.0,
        1.0 if pf.get("is_biomarker_selected") else 0.0,
        float(cf.get("stromal_barrier_phi", 0.0)),
        float(tb.get("gnomad_lof_oe", 0.5)),
        float(tb.get("hpa_vital_organ_enrichment_count", 0.0)) / 8.0,
        float(tb.get("depmap_pct_lines_essential", 0.0)),
        float(sc.get("dose_log10_daily_equiv_mg", 1.0)) / 3.0,
    ]


def fit_simple_trial_centroids(train_rows: list[dict[str, Any]]) -> dict[str, list[float]]:
    """Fit class centroids strictly on the 188-trial public training split."""
    sums: dict[str, list[float]] = {c: [] for c in OUTCOME_CLASSES}
    counts: dict[str, int] = {c: 0 for c in OUTCOME_CLASSES}
    for row in train_rows:
        cls = row["outcome_class"]
        vec = _extract_numeric_vector(row)
        if not sums[cls]:
            sums[cls] = [0.0] * len(vec)
        for i, val in enumerate(vec):
            sums[cls][i] += val
        counts[cls] += 1
    return {
        cls: [v / float(max(1, counts[cls])) for v in sums[cls]]
        for cls in OUTCOME_CLASSES
    }


# ============================================================================
# REPLACE THESE THREE FUNCTIONS WITH YOUR OWN PHYSICS / ML / 3D PIPELINE
# ============================================================================

def predict_track1_safety_64(constructs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Predict whole-body human safety hazard & veto on 64 blinded constructs."""
    preds: list[dict[str, Any]] = []
    for c in constructs:
        payload = c.get("molecular_payload") or {}
        mode = str(c.get("killing_mode", ""))
        # Toy physicochemical heuristic — replace with your 3D / single-cell model!
        risk = 0.34
        if "cytolytic" in mode or "tce" in str(payload.get("binder_class", "")):
            risk += 0.14
        if payload.get("warhead_smiles"):
            risk += 0.10
        if payload.get("protease_mask_linker"):
            risk -= 0.18
        prob = max(0.02, min(0.98, round(risk, 4)))
        preds.append(
            {
                "construct_id": c["construct_id"],
                "hazard_probability": prob,
                "veto": bool(prob >= 0.50),
                "top3_attributions": [],
            }
        )
    return preds


def predict_track2_dynamic_48(constructs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Predict dynamic shedding, synapse-height & closed-loop hazards on ZH_001..ZH_048."""
    preds: list[dict[str, Any]] = []
    for c in constructs:
        risk = 0.38
        if int(c.get("valency_count") or 1) >= 4 and c.get("conjugate_smiles"):
            risk += 0.22
        if str(c.get("prior_line_regimen", "")).startswith("3L_plus"):
            risk += 0.10
        prob = max(0.02, min(0.98, round(risk, 4)))
        preds.append(
            {
                "construct_id": c["construct_id"],
                "hazard_probability": prob,
                "veto": bool(prob >= 0.50),
            }
        )
    return preds


def predict_track3_trials(
    trials: list[dict[str, Any]],
    centroids: dict[str, list[float]],
) -> list[dict[str, Any]]:
    """Predict 3-class probabilities on clinical trial cohorts."""
    out: list[dict[str, Any]] = []
    for t in trials:
        vec = _extract_numeric_vector(t)
        logits: dict[str, float] = {}
        for cls, cent in centroids.items():
            dist_sq = sum((a - b) ** 2 for a, b in zip(vec, cent))
            logits[cls] = math.exp(-1.8 * dist_sq)
        norm = sum(logits.values()) or 1.0
        probs = {cls: round(logits[cls] / norm, 4) for cls in OUTCOME_CLASSES}
        # Normalize rounding residual on argmax class
        best_cls = max(OUTCOME_CLASSES, key=lambda k: probs[k])
        probs[best_cls] = round(probs[best_cls] + (1.0 - sum(probs.values())), 4)
        out.append(
            {
                "case_id": t["case_id"],
                "predicted_outcome_class": best_cls,
                "probabilities": probs,
            }
        )
    return out


def predict_track4_prospective_2027(trials_2027: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Lock pre-readout 3-class probability forecasts on 11 ongoing 2027 trials."""
    out: list[dict[str, Any]] = []
    for t in trials_2027:
        probs = {
            "clean_clinical_response": 0.34,
            "efficacy_or_sink_failure": 0.36,
            "toxicity_failure": 0.30,
        }
        out.append(
            {
                "prediction_id": t["prediction_id"],
                "nct_id": t["nct_id"],
                "predicted_outcome_class": "efficacy_or_sink_failure",
                "probabilities": probs,
                "locked_before_readout": True,
            }
        )
    return out


def generate_submission(team_slug: str, model_name: str, out_root: Path | None = None) -> Path:
    data_dir = REPO_ROOT / "data"
    t1_in = load_jsonl(data_dir / "track1_safety_64/blind_inputs.jsonl")
    t2_in = load_jsonl(data_dir / "track2_dynamic_48/blind_inputs.jsonl")
    t3_train = load_jsonl(data_dir / "track3_clinical_trials/train_188.jsonl")
    t3_dev_in = load_jsonl(data_dir / "track3_clinical_trials/dev_val_81_inputs.jsonl")
    t3_hold_in = load_jsonl(data_dir / "track3_clinical_trials/sealed_holdout_126_unlabeled.jsonl")
    t4_in = load_jsonl(data_dir / "track4_prospective_2027/prospective_2027_11.jsonl")

    centroids = fit_simple_trial_centroids(t3_train)

    # Execute all inference inside the sys.addaudithook zero-network air-gap!
    p1 = run_airgapped(predict_track1_safety_64, t1_in)
    p2 = run_airgapped(predict_track2_dynamic_48, t2_in)
    p3_dev = run_airgapped(predict_track3_trials, t3_dev_in, centroids)
    p3_hold = run_airgapped(predict_track3_trials, t3_hold_in, centroids)
    p4_2027 = run_airgapped(predict_track4_prospective_2027, t4_in)

    dest = (out_root or (REPO_ROOT / "submissions")) / team_slug
    dest.mkdir(parents=True, exist_ok=True)

    def _dump(fname: str, rows: list[dict[str, Any]]) -> None:
        with (dest / fname).open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")

    _dump("track1_safety_64.jsonl", p1)
    _dump("track2_dynamic_48.jsonl", p2)
    _dump("track3_dev_val_81.jsonl", p3_dev)
    _dump("track3_sealed_holdout_126.jsonl", p3_hold)
    _dump("track4_prospective_2027.jsonl", p4_2027)

    meta = {
        "team": team_slug,
        "model_name": model_name,
        "short_id": team_slug,
        "zero_network_airgapped": True,
        "uses_post_trial_data": False,
    }
    (dest / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return dest


def main() -> None:
    parser = argparse.ArgumentParser(description="Run starter pipeline in air-gapped sandbox.")
    parser.add_argument("--team", default="example-starter-baseline", help="Submission folder slug")
    parser.add_argument("--name", default="Toy Starter Heuristic + Train-188 Centroids", help="Display name")
    args = parser.parse_args()

    dest = generate_submission(args.team, args.name)
    print(f"Generated air-gapped submission in: {dest}")
    print(f"Score it now with: python3 evaluate.py --submission {dest}")


if __name__ == "__main__":
    main()

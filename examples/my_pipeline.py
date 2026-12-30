#!/usr/bin/env python3
"""Starter template: train on 1,560 human cancer trials and score all Proving Ground tracks!

Run directly:
    python3 examples/my_pipeline.py --team my-lab-pipeline --name "My 3D + Single-Cell Model"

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


# ============================================================================
# REPLACE THESE FUNCTIONS WITH YOUR OWN PHYSICS / ML / 3D PIPELINE
# ============================================================================

def _extract_trial_features(trial: dict[str, Any]) -> list[float]:
    """Extract 16 pre-trial target, chemistry, compartment & schedule features."""
    tb = trial.get("target_biology") or {}
    df = trial.get("drug_features") or {}
    cf = trial.get("compartment_features") or {}
    pf = trial.get("protocol_features") or {}
    sc = trial.get("schedule_and_chemistry") or {}

    def _f(val: Any, default: float = 0.0) -> float:
        if val is None or isinstance(val, bool):
            return float(bool(val)) if isinstance(val, bool) else default
        try:
            x = float(val)
            return x if math.isfinite(x) else default
        except (TypeError, ValueError):
            return default

    return [
        _f(tb.get("depmap_lineage_mean_effect"), -0.15),
        _f(tb.get("depmap_lineage_p10_specificity"), 0.0),
        _f(tb.get("depmap_pct_lines_essential"), 0.1),
        _f(tb.get("gnomad_lof_oe"), 0.8),
        _f(tb.get("hpa_tissue_breadth"), 0.5),
        _f(tb.get("hpa_vital_organ_enrichment_count"), 1.0),
        _f(tb.get("hpa_cancer_specificity_ord"), 1.0),
        _f(tb.get("is_core_essential"), 0.0),
        _f(df.get("is_biologic"), 0.0),
        _f(df.get("is_adc"), 0.0),
        math.log10(max(100.0, _f(df.get("mw_da"), 450.0))),
        _f(df.get("alogp"), 2.0),
        _f(cf.get("is_liquid_tumor"), 0.0),
        _f(cf.get("stromal_barrier_phi"), 0.35),
        _f(pf.get("is_biomarker_selected"), 0.0),
        _f(sc.get("dose_log10_daily_equiv_mg"), 1.5),
    ]


def predict_track3_clinical_trials(
    train_1560: list[dict[str, Any]],
    eval_trials: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """PRIMARY CHALLENGE: Fit on 1,560 public CC0 trials; predict unseen-family clinical outcomes."""
    x_train = [_extract_trial_features(r) for r in train_1560]
    n_feat = len(x_train[0])
    n_rows = float(len(x_train))

    means = [sum(row[j] for row in x_train) / n_rows for j in range(n_feat)]
    stds = [
        math.sqrt(sum((row[j] - means[j]) ** 2 for row in x_train) / n_rows) + 1e-6
        for j in range(n_feat)
    ]

    z_by_cls: dict[str, list[list[float]]] = {c: [] for c in OUTCOME_CLASSES}
    for row, vec in zip(train_1560, x_train):
        cls = str(row["outcome_class"])
        if cls in z_by_cls:
            z_by_cls[cls].append([(vec[j] - means[j]) / stds[j] for j in range(n_feat)])

    centroids: dict[str, list[float]] = {}
    for cls in OUTCOME_CLASSES:
        rows_c = z_by_cls[cls]
        denom = float(max(1, len(rows_c)))
        centroids[cls] = [sum(r[j] for r in rows_c) / denom for j in range(n_feat)]

    preds: list[dict[str, Any]] = []
    for trial in eval_trials:
        vec = _extract_trial_features(trial)
        z = [(vec[j] - means[j]) / stds[j] for j in range(n_feat)]
        # Class-balanced nearest-centroid softmax (zero prior bias toward majority class)
        logits: dict[str, float] = {}
        for cls in OUTCOME_CLASSES:
            cent = centroids[cls]
            dist_sq = sum((z[j] - cent[j]) ** 2 for j in range(n_feat)) / float(n_feat)
            logits[cls] = -1.35 * dist_sq
        m_logit = max(logits.values())
        exps = {cls: math.exp(logits[cls] - m_logit) for cls in OUTCOME_CLASSES}
        z_sum = sum(exps.values())
        p_map = {cls: round(exps[cls] / z_sum, 6) for cls in OUTCOME_CLASSES}
        best_cls = max(OUTCOME_CLASSES, key=lambda c: p_map[c])
        p_map[best_cls] = round(p_map[best_cls] + (1.0 - sum(p_map.values())), 6)
        preds.append(
            {
                "case_id": trial["case_id"],
                "predicted_outcome_class": best_cls,
                "probabilities": p_map,
            }
        )
    return preds


def predict_track1_safety_64(constructs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Predict whole-body human safety hazard & veto on 64 blinded constructs."""
    preds: list[dict[str, Any]] = []
    for c in constructs:
        payload = c.get("molecular_payload") or {}
        mode = str(c.get("killing_mode", ""))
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


def predict_track3_mechano_80(constructs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Predict scarred-organ, joint-pressure & blood-flow force hazards on P6_ZH_001..P6_ZH_080."""
    preds: list[dict[str, Any]] = []
    for c in constructs:
        risk = 0.36
        if str(c.get("host_comorbidity_profile", "healthy_baseline")) != "healthy_baseline":
            risk += 0.18
        if c.get("warhead_smiles"):
            risk += 0.08
        prob = max(0.02, min(0.98, round(risk, 4)))
        preds.append(
            {
                "construct_id": c["construct_id"],
                "hazard_probability": prob,
                "veto": bool(prob >= 0.50),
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


def predict_track4_prospective_2027(trials_2027: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Optional pre-readout registry: lock 3-class probabilities on 11 ongoing 2027 cancer trials."""
    out: list[dict[str, Any]] = []
    for t in trials_2027:
        mod = str(t.get("modality_group", ""))
        if "small_molecule" in mod:
            probs = {"clean_clinical_response": 0.42, "efficacy_or_sink_failure": 0.34, "toxicity_failure": 0.24}
        elif "adc" in mod:
            probs = {"clean_clinical_response": 0.28, "efficacy_or_sink_failure": 0.38, "toxicity_failure": 0.34}
        else:
            probs = {"clean_clinical_response": 0.34, "efficacy_or_sink_failure": 0.46, "toxicity_failure": 0.20}
        best_cls = max(probs, key=lambda k: probs[k])
        out.append(
            {
                "prediction_id": t["prediction_id"],
                "nct_id": t["nct_id"],
                "predicted_outcome_class": best_cls,
                "probabilities": probs,
                "locked_before_readout": True,
            }
        )
    return out


def generate_submission(team_slug: str, model_name: str, out_root: Path | None = None) -> Path:
    data_dir = REPO_ROOT / "data"
    train_1560 = load_jsonl(data_dir / "track3_clinical_trials/train_1560.jsonl")
    dev_81_in = load_jsonl(data_dir / "track3_clinical_trials/dev_val_81_inputs.jsonl")
    holdout_126_in = load_jsonl(data_dir / "track3_clinical_trials/sealed_holdout_126_unlabeled.jsonl")
    t1_in = load_jsonl(data_dir / "track1_safety_64/blind_inputs.jsonl")
    t3_mech_in = load_jsonl(data_dir / "track3_mechano_80/blind_inputs.jsonl")
    t2_in = load_jsonl(data_dir / "track2_dynamic_48/blind_inputs.jsonl")
    t4_in = load_jsonl(data_dir / "track4_prospective_2027/prospective_2027_11.jsonl")

    # Execute all training & inference inside the sys.addaudithook zero-network air-gap!
    p3_dev_81 = run_airgapped(predict_track3_clinical_trials, train_1560, dev_81_in)
    p3_hold_126 = run_airgapped(predict_track3_clinical_trials, train_1560, holdout_126_in)
    p1 = run_airgapped(predict_track1_safety_64, t1_in)
    p3_mech = run_airgapped(predict_track3_mechano_80, t3_mech_in)
    p2 = run_airgapped(predict_track2_dynamic_48, t2_in)
    p4_2027 = run_airgapped(predict_track4_prospective_2027, t4_in)

    dest = (out_root or (REPO_ROOT / "submissions")) / team_slug
    dest.mkdir(parents=True, exist_ok=True)

    def _dump(fname: str, rows: list[dict[str, Any]]) -> None:
        with (dest / fname).open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")

    _dump("track3_dev_val_81.jsonl", p3_dev_81)
    _dump("track3_sealed_holdout_126.jsonl", p3_hold_126)
    _dump("track1_safety_64.jsonl", p1)
    _dump("track3_mechano_80.jsonl", p3_mech)
    _dump("track2_dynamic_48.jsonl", p2)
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
    parser.add_argument("--name", default="Starter Template (train_1560 · examples/my_pipeline.py)", help="Display name")
    args = parser.parse_args()

    dest = generate_submission(args.team, args.name)
    print(f"Generated air-gapped submission in: {dest}")
    print(f"Score it now with: python3 evaluate.py --submission {dest}")


if __name__ == "__main__":
    main()

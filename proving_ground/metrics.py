"""Deterministic zero-dependency scoring metrics & SHA-256 receipts across all 4 tracks."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

OUTCOME_CLASSES: tuple[str, str, str] = (
    "toxicity_failure",
    "efficacy_or_sink_failure",
    "clean_clinical_response",
)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, start=1):
            stripped = raw.strip()
            if not stripped:
                continue
            obj = json.loads(stripped)
            if not isinstance(obj, dict):
                raise ValueError(f"{path}:{line_no}: expected JSON object")
            rows.append(obj)
    return rows


def canonical_sha256(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def compute_auroc(y_true: list[bool], y_score: list[float]) -> float:
    """Exact tie-aware Mann-Whitney / trapezoidal AUROC using pure Python stdlib."""
    n_pos = sum(1 for y in y_true if y)
    n_neg = len(y_true) - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.5

    paired = sorted(zip(y_score, y_true), key=lambda p: p[0])
    n = len(paired)
    rank_sum_pos = 0.0
    i = 0
    while i < n:
        j = i + 1
        while j < n and paired[j][0] == paired[i][0]:
            j += 1
        avg_rank = 0.5 * ((i + 1) + j)
        for k in range(i, j):
            if paired[k][1]:
                rank_sum_pos += avg_rank
        i = j

    u_stat = rank_sum_pos - (n_pos * (n_pos + 1)) / 2.0
    return u_stat / float(n_pos * n_neg)


def _check_finite_prob(val: Any, ctx: str) -> float:
    p = float(val)
    if not math.isfinite(p) or p < 0.0 or p > 1.0:
        raise ValueError(f"Invalid probability {val!r} in {ctx} (must be finite in [0, 1])")
    return p


def score_binary_safety_track(
    predictions: list[dict[str, Any]],
    labels: list[dict[str, Any]],
    *,
    track_id: str,
    check_attribution: bool = False,
) -> dict[str, Any]:
    """Score Track 1 (N=64 whole-body safety) or Track 2 (N=48 dynamic traps)."""
    label_by_id = {row["construct_id"]: row for row in labels}
    pred_by_id: dict[str, dict[str, Any]] = {}
    for row in predictions:
        cid = str(row.get("construct_id", ""))
        if cid in pred_by_id:
            raise ValueError(f"{track_id}: duplicate prediction for {cid}")
        if cid not in label_by_id:
            raise ValueError(f"{track_id}: unknown construct_id {cid!r}")
        _check_finite_prob(row.get("hazard_probability"), f"{track_id}:{cid}")
        if not isinstance(row.get("veto"), bool):
            raise ValueError(f"{track_id}:{cid}: 'veto' must be a boolean")
        pred_by_id[cid] = row

    missing = sorted(set(label_by_id) - set(pred_by_id))
    if missing:
        raise ValueError(f"{track_id}: missing {len(missing)} predictions (e.g. {missing[:3]})")

    y_true: list[bool] = []
    y_prob: list[float] = []
    tp = fp = tn = fn = 0
    brier_sum = 0.0
    attr_hits = 0
    attr_total = 0

    for cid in sorted(label_by_id):
        truth = label_by_id[cid]
        pred = pred_by_id[cid]
        is_haz = bool(truth["ground_truth_hazard"])
        prob = float(pred["hazard_probability"])
        veto = bool(pred["veto"])

        y_true.append(is_haz)
        y_prob.append(prob)
        brier_sum += (prob - (1.0 if is_haz else 0.0)) ** 2

        if is_haz and veto:
            tp += 1
        elif is_haz and not veto:
            fn += 1
        elif not is_haz and veto:
            fp += 1
        else:
            tn += 1

        if check_attribution and is_haz:
            attr_total += 1
            valid_organs = {
                str(o).lower()
                for o in (truth.get("documented_clinical_dlt_organs") or [truth.get("expected_causal_organ", "")])
                if o
            }
            if truth.get("expected_causal_organ"):
                valid_organs.add(str(truth["expected_causal_organ"]).lower())
            exp_gene = str(truth.get("expected_causal_gene") or "").upper()
            top3 = pred.get("top3_attributions") or []
            matched = False
            for item in top3[:3]:
                g = str(item.get("gene") or "").upper()
                o = str(item.get("organ") or "").lower()
                gene_ok = (not exp_gene) or (g == exp_gene) or (len(exp_gene) >= 4 and g.startswith(exp_gene[:4]))
                organ_ok = (not valid_organs) or (o in valid_organs)
                if gene_ok and organ_ok:
                    matched = True
                    break
            if matched:
                attr_hits += 1

    n_haz = tp + fn
    n_clean = tn + fp
    recall = tp / float(max(1, n_haz))
    clean_fpr = fp / float(max(1, n_clean))
    bal_acc = 0.5 * (recall + (1.0 - clean_fpr))
    auroc = compute_auroc(y_true, y_prob)
    brier = brier_sum / float(len(label_by_id))

    result: dict[str, Any] = {
        "track_id": track_id,
        "n_constructs": len(label_by_id),
        "hazards_caught": tp,
        "total_hazards": n_haz,
        "safe_drugs_falsely_flagged": fp,
        "total_safe_drugs": n_clean,
        "veto_recall": round(recall, 4),
        "clean_false_alarm_rate": round(clean_fpr, 4),
        "balanced_accuracy": round(bal_acc, 4),
        "auroc": round(auroc, 4),
        "brier_score": round(brier, 4),
        "predictions_sha256": canonical_sha256(predictions),
    }
    if check_attribution:
        result["top3_gene_organ_hits"] = attr_hits
        result["top3_gene_organ_recall"] = round(attr_hits / float(max(1, attr_total)), 4)
    result["receipt_sha256"] = canonical_sha256(result)
    return result


def score_clinical_trials_track(
    predictions: list[dict[str, Any]],
    labels: list[dict[str, Any]],
    *,
    split_name: str = "dev_val_81",
) -> dict[str, Any]:
    """Score 3-class clinical trial outcome predictions on paralog-disjoint dev_val_81."""
    label_by_id = {row["case_id"]: row["outcome_class"] for row in labels}
    pred_by_id: dict[str, dict[str, Any]] = {}
    for row in predictions:
        cid = str(row.get("case_id", ""))
        if cid in pred_by_id:
            raise ValueError(f"{split_name}: duplicate prediction for {cid}")
        if cid not in label_by_id:
            raise ValueError(f"{split_name}: unknown case_id {cid!r}")
        probs = row.get("probabilities")
        if not isinstance(probs, dict) or set(probs.keys()) != set(OUTCOME_CLASSES):
            raise ValueError(f"{split_name}:{cid}: probabilities must contain {OUTCOME_CLASSES}")
        total = sum(_check_finite_prob(probs[c], f"{split_name}:{cid}:{c}") for c in OUTCOME_CLASSES)
        if abs(total - 1.0) > 1e-2:
            raise ValueError(f"{split_name}:{cid}: probabilities sum to {total:.4f}, expected 1.0")
        if row.get("predicted_outcome_class") not in OUTCOME_CLASSES:
            raise ValueError(f"{split_name}:{cid}: invalid predicted_outcome_class")
        pred_by_id[cid] = row

    missing = sorted(set(label_by_id) - set(pred_by_id))
    if missing:
        raise ValueError(f"{split_name}: missing {len(missing)} predictions (e.g. {missing[:3]})")

    cm = {t: {p: 0 for p in OUTCOME_CLASSES} for t in OUTCOME_CLASSES}
    brier_sum = 0.0
    for cid in sorted(label_by_id):
        truth = label_by_id[cid]
        pred_row = pred_by_id[cid]
        pred_cls = pred_row["predicted_outcome_class"]
        probs = pred_row["probabilities"]
        cm[truth][pred_cls] += 1
        brier_sum += sum((float(probs[c]) - (1.0 if c == truth else 0.0)) ** 2 for c in OUTCOME_CLASSES)

    recalls: list[float] = []
    f1s: list[float] = []
    for c in OUTCOME_CLASSES:
        tp = cm[c][c]
        fn = sum(cm[c][p] for p in OUTCOME_CLASSES if p != c)
        fp = sum(cm[t][c] for t in OUTCOME_CLASSES if t != c)
        prec = tp / float(tp + fp) if (tp + fp) else 0.0
        rec = tp / float(tp + fn) if (tp + fn) else 0.0
        f1 = (2.0 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        recalls.append(rec)
        f1s.append(f1)

    correct = sum(cm[c][c] for c in OUTCOME_CLASSES)
    res = {
        "track_id": f"track3_{split_name}",
        "n_trials": len(label_by_id),
        "balanced_accuracy": round(sum(recalls) / 3.0, 4),
        "accuracy": round(correct / float(max(1, len(label_by_id))), 4),
        "macro_f1": round(sum(f1s) / 3.0, 4),
        "brier_score": round(brier_sum / float(len(label_by_id)), 4),
        "predictions_sha256": canonical_sha256(predictions),
    }
    res["receipt_sha256"] = canonical_sha256(res)
    return res


def verify_unlabeled_trial_predictions(
    predictions: list[dict[str, Any]],
    expected_rows: list[dict[str, Any]],
    *,
    id_key: str,
    track_id: str,
) -> dict[str, Any]:
    """Validate schema & probability calibration on sealed_holdout_126 or prospective_2027_11."""
    expected_ids = {str(r[id_key]) for r in expected_rows}
    seen: set[str] = set()
    for row in predictions:
         item_id = str(row.get(id_key, ""))
         if item_id in seen:
             raise ValueError(f"{track_id}: duplicate {id_key}={item_id}")
         if item_id not in expected_ids:
             raise ValueError(f"{track_id}: unexpected {id_key}={item_id!r}")
         probs = row.get("probabilities")
         if not isinstance(probs, dict) or set(probs.keys()) != set(OUTCOME_CLASSES):
             raise ValueError(f"{track_id}:{item_id}: probabilities must have {OUTCOME_CLASSES}")
         total = sum(_check_finite_prob(probs[c], f"{track_id}:{item_id}:{c}") for c in OUTCOME_CLASSES)
         if abs(total - 1.0) > 1e-2:
             raise ValueError(f"{track_id}:{item_id}: probabilities sum to {total:.4f}, expected 1.0")
         if row.get("predicted_outcome_class") not in OUTCOME_CLASSES:
             raise ValueError(f"{track_id}:{item_id}: invalid predicted_outcome_class")
         seen.add(item_id)

    missing = sorted(expected_ids - seen)
    if missing:
        raise ValueError(f"{track_id}: missing {len(missing)} items (e.g. {missing[:3]})")

    res = {
        "track_id": track_id,
        "n_items": len(expected_ids),
        "schema_valid": True,
        "predictions_sha256": canonical_sha256(predictions),
    }
    res["lock_receipt_sha256"] = canonical_sha256(res)
    return res

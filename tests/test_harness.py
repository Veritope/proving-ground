"""Unit tests for metrics, air-gap sys.addaudithook guard, and dataset hygiene."""
from __future__ import annotations

import json
from pathlib import Path
import socket
import tempfile
import unittest

from evaluate import evaluate_submission_dir
from examples.my_pipeline import generate_submission
from proving_ground.airgap import ProvingGroundAirgapViolation, run_airgapped
from proving_ground.metrics import compute_auroc, load_jsonl

REPO_ROOT = Path(__file__).resolve().parents[1]


class ProvingGroundHarnessTests(unittest.TestCase):
    def test_exact_tie_aware_auroc(self) -> None:
        self.assertAlmostEqual(compute_auroc([True, True, False, False], [0.9, 0.8, 0.2, 0.1]), 1.0)
        self.assertAlmostEqual(compute_auroc([True, False], [0.5, 0.5]), 0.5)
        self.assertAlmostEqual(compute_auroc([True, False, True, False], [0.1, 0.9, 0.2, 0.8]), 0.0)

    def test_airgap_blocks_network_and_label_peeking(self) -> None:
        def _try_dns() -> None:
            socket.getaddrinfo("example.com", 443)

        with self.assertRaises(ProvingGroundAirgapViolation):
            run_airgapped(_try_dns)

        label_file = REPO_ROOT / "data/track1_safety_64/reference_labels.jsonl"

        def _try_peek_labels() -> str:
            return label_file.read_text(encoding="utf-8")

        with self.assertRaises(ProvingGroundAirgapViolation):
            run_airgapped(_try_peek_labels)

        sub_file = REPO_ROOT / "submissions/veritope-proving-ground-v13/track1_safety_64.jsonl"

        def _try_peek_submission() -> str:
            return sub_file.read_text(encoding="utf-8")

        with self.assertRaises(ProvingGroundAirgapViolation):
            run_airgapped(_try_peek_submission)

    def test_veritope_reference_scores_match_published_benchmarks(self) -> None:
        rep = evaluate_submission_dir(REPO_ROOT / "submissions/veritope-proving-ground-v13")
        t1 = rep["tracks"]["track1_safety_64"]
        self.assertEqual(t1["n_constructs"], 64)
        self.assertEqual(t1["hazards_caught"], 29)
        self.assertEqual(t1["safe_drugs_falsely_flagged"], 0)
        self.assertAlmostEqual(t1["auroc"], 0.9922, places=4)
        self.assertEqual(t1["top3_gene_organ_hits"], 32)
        self.assertAlmostEqual(t1["top3_gene_organ_recall"], 1.0, places=4)

        t2 = rep["tracks"]["track2_dynamic_48"]
        self.assertEqual(t2["n_constructs"], 48)
        self.assertAlmostEqual(t2["auroc"], 1.0, places=4)
        self.assertEqual(t2["hazards_caught"], 24)

        t4 = rep["tracks"]["track4_prospective_2027"]
        self.assertTrue(t4["schema_valid"])
        self.assertEqual(t4["n_items"], 11)

    def test_starter_pipeline_runs_airgapped_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sub_dir = generate_submission("unit-test-team", "Unit Test Starter", Path(tmp))
            rep = evaluate_submission_dir(sub_dir)
            self.assertIn("track1_safety_64", rep["tracks"])
            self.assertIn("track2_dynamic_48", rep["tracks"])
            self.assertIn("track3_dev_val_81", rep["tracks"])
            self.assertIn("track3_sealed_holdout_126", rep["tracks"])
            self.assertIn("track4_prospective_2027", rep["tracks"])

    def test_blind_inputs_contain_zero_labels_or_trial_ids(self) -> None:
        for rel in (
            "data/track1_safety_64/blind_inputs.jsonl",
            "data/track2_dynamic_48/blind_inputs.jsonl",
            "data/track3_clinical_trials/dev_val_81_inputs.jsonl",
            "data/track3_clinical_trials/sealed_holdout_126_unlabeled.jsonl",
        ):
            raw = (REPO_ROOT / rel).read_text(encoding="utf-8")
            for forbidden in ("ground_truth_hazard", "outcome_class", "NCT0", "biologic_bank_id"):
                self.assertNotIn(forbidden, raw, f"Forbidden field {forbidden} leaked in {rel}")

        # Verify paralog-disjointness between train_188 and dev_val_81 (and zero family hints in test inputs)
        train_fams = {r["target_family_group"] for r in load_jsonl(REPO_ROOT / "data/track3_clinical_trials/train_188.jsonl")}
        dev_fams = {r["target_family_group"] for r in load_jsonl(REPO_ROOT / "data/track3_clinical_trials/dev_val_81_labels.jsonl")}
        self.assertTrue(train_fams.isdisjoint(dev_fams))
        for test_in in (
            "data/track3_clinical_trials/dev_val_81_inputs.jsonl",
            "data/track3_clinical_trials/sealed_holdout_126_unlabeled.jsonl",
        ):
            self.assertNotIn("target_family_group", (REPO_ROOT / test_in).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

"""Unit tests for metrics, air-gap sys.addaudithook guard, 1,560-trial disjointness, and hygiene."""
from __future__ import annotations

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

        label_file = REPO_ROOT / "data/track3_clinical_trials/dev_val_81_labels.jsonl"

        def _try_peek_labels() -> str:
            return label_file.read_text(encoding="utf-8")

        with self.assertRaises(ProvingGroundAirgapViolation):
            run_airgapped(_try_peek_labels)

        sub_file = REPO_ROOT / "submissions/veritope-proving-ground/track3_dev_val_81.jsonl"

        def _try_peek_submission() -> str:
            return sub_file.read_text(encoding="utf-8")

        with self.assertRaises(ProvingGroundAirgapViolation):
            run_airgapped(_try_peek_submission)

    def test_train_1560_and_dev_val_81_are_strictly_target_family_disjoint(self) -> None:
        train_rows = load_jsonl(REPO_ROOT / "data/track3_clinical_trials/train_1560.jsonl")
        dev_in = load_jsonl(REPO_ROOT / "data/track3_clinical_trials/dev_val_81_inputs.jsonl")
        dev_lbl = load_jsonl(REPO_ROOT / "data/track3_clinical_trials/dev_val_81_labels.jsonl")
        hold_in = load_jsonl(REPO_ROOT / "data/track3_clinical_trials/sealed_holdout_126_unlabeled.jsonl")

        self.assertEqual(len(train_rows), 1560)
        self.assertEqual(len(dev_in), 81)
        self.assertEqual(len(dev_lbl), 81)
        self.assertEqual(len(hold_in), 126)

        train_fams = {str(r["target_family_group"]) for r in train_rows}
        dev_fams = {str(r["target_family_group"]) for r in dev_lbl}
        self.assertEqual(train_fams & dev_fams, set(), "Target-family overlap detected between train_1560 and dev_val_81")

        train_ids = {str(r["case_id"]) for r in train_rows}
        dev_ids = {str(r["case_id"]) for r in dev_in}
        hold_ids = {str(r["case_id"]) for r in hold_in}
        self.assertEqual(train_ids & dev_ids, set())
        self.assertEqual(train_ids & hold_ids, set())
        self.assertEqual(dev_ids & hold_ids, set())

    def test_veritope_reference_scores_match_published_benchmarks(self) -> None:
        rep = evaluate_submission_dir(REPO_ROOT / "submissions/veritope-proving-ground")

        t3_clin = rep["tracks"]["track3_dev_val_81"]
        self.assertEqual(t3_clin["n_trials"], 81)
        self.assertAlmostEqual(t3_clin["balanced_accuracy"], 0.6214, places=4)
        self.assertAlmostEqual(t3_clin["accuracy"], 0.6420, places=4)
        self.assertAlmostEqual(t3_clin["brier_score"], 0.5520, places=3)

        t3_hold = rep["tracks"]["track3_sealed_holdout_126"]
        self.assertTrue(t3_hold["schema_valid"])
        self.assertEqual(t3_hold["n_items"], 126)

        t1 = rep["tracks"]["track1_safety_64"]
        self.assertEqual(t1["n_constructs"], 64)
        self.assertEqual(t1["hazards_caught"], 29)
        self.assertEqual(t1["safe_drugs_falsely_flagged"], 0)
        self.assertAlmostEqual(t1["auroc"], 0.9922, places=4)
        self.assertEqual(t1["top3_gene_organ_hits"], 32)
        self.assertAlmostEqual(t1["top3_gene_organ_recall"], 1.0, places=4)

        t3_mech = rep["tracks"]["track3_mechano_80"]
        self.assertEqual(t3_mech["n_constructs"], 80)
        self.assertEqual(t3_mech["hazards_caught"], 40)
        self.assertEqual(t3_mech["safe_drugs_falsely_flagged"], 0)
        self.assertAlmostEqual(t3_mech["auroc"], 1.0, places=4)

        t2 = rep["tracks"]["track2_dynamic_48"]
        self.assertEqual(t2["n_constructs"], 48)
        self.assertAlmostEqual(t2["auroc"], 1.0, places=4)
        self.assertEqual(t2["hazards_caught"], 24)

        t4 = rep["tracks"]["track4_prospective_2027"]
        self.assertTrue(t4["schema_valid"])
        self.assertEqual(t4["n_items"], 11)

        rep_b1 = evaluate_submission_dir(REPO_ROOT / "submissions/baseline-1d-sequence")
        self.assertAlmostEqual(rep_b1["tracks"]["track3_dev_val_81"]["balanced_accuracy"], 0.5436, places=4)
        rep_b2 = evaluate_submission_dir(REPO_ROOT / "submissions/baseline-declared-target")
        self.assertAlmostEqual(rep_b2["tracks"]["track3_dev_val_81"]["balanced_accuracy"], 0.4440, places=4)

    def test_starter_pipeline_trains_on_1560_and_runs_airgapped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sub_dir = generate_submission("unit-test-team", "Unit Test Starter", Path(tmp))
            rep = evaluate_submission_dir(sub_dir)
            for key in (
                "track3_dev_val_81",
                "track3_sealed_holdout_126",
                "track1_safety_64",
                "track3_mechano_80",
                "track2_dynamic_48",
                "track4_prospective_2027",
            ):
                self.assertIn(key, rep["tracks"])
            self.assertGreater(rep["tracks"]["track3_dev_val_81"]["balanced_accuracy"], 0.40)

    def test_blind_inputs_contain_zero_labels_or_trial_ids(self) -> None:
        for rel in (
            "data/track1_safety_64/blind_inputs.jsonl",
            "data/track2_dynamic_48/blind_inputs.jsonl",
            "data/track3_mechano_80/blind_inputs.jsonl",
            "data/track3_clinical_trials/dev_val_81_inputs.jsonl",
            "data/track3_clinical_trials/sealed_holdout_126_unlabeled.jsonl",
        ):
            raw = (REPO_ROOT / rel).read_text(encoding="utf-8")
            for forbidden in ("ground_truth_hazard", "outcome_class", "NCT0", "biologic_bank_id", "construct_name"):
                self.assertNotIn(forbidden, raw, f"Forbidden field {forbidden} leaked in {rel}")


if __name__ == "__main__":
    unittest.main()

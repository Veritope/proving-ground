# Submitting to the Veritope Proving Ground Leaderboard

We welcome submissions from academic labs, biotech teams, open-source builders, and independent researchers—whether you enter **the 1,560-trial clinical outcome hill-climb**, **one of the blind drug-physics suites**, or **all tracks**.

## Submission Folder Layout

Create a new folder `submissions/<your-team-slug>/` containing `metadata.json` and your track prediction files:

```text
submissions/<your-team-slug>/
├── metadata.json                     # Required
├── track3_dev_val_81.jsonl           # ★ Primary challenge: 81 unseen-family test trials (trained on train_1560.jsonl)
├── track3_sealed_holdout_126.jsonl   # Blind predictions on 126 vault-sealed holdout trials (anti-overfitting check)
├── track1_safety_64.jsonl            # 64-drug whole-body safety & Top-3 causal gene + organ attribution
├── track3_mechano_80.jsonl           # 80-drug scarred-organ, joint-pressure & catch-bond force traps
├── track2_dynamic_48.jsonl           # 48-drug dynamic shedding, closed-loop & 22 nm synapse-height traps
└── track4_prospective_2027.jsonl     # Optional bonus: time-stamped pre-readout calls on 11 live 2027 trials
```

### `metadata.json` Schema

```json
{
  "team": "Your Lab or Handle",
  "model_name": "Your Pipeline Name v1.0",
  "short_id": "your-team-slug",
  "zero_network_airgapped": true,
  "uses_post_trial_data": false,
  "code_or_paper_url": "https://github.com/your-org/your-repo"
}
```

## Rules of Fair Play

1. **Strictly Pre-First-in-Human Inputs (`"uses_post_trial_data": false`):**
   - Your model must predict strictly from the blinded molecular/sequence/protocol inputs in `dev_val_81_inputs.jsonl`, `sealed_holdout_126_unlabeled.jsonl`, `blind_inputs.jsonl`, and pre-trial biology.
   - Using LLMs/RAG to de-anonymize drug structures back to published clinical trial adverse-event reports or FDA labels is strictly prohibited and audited against both the **`126`-trial offline vault** and **Track 4 (`2027` prospective trials)**.
2. **Air-Gapped Inference (`"zero_network_airgapped": true`):**
   - Run your inference inside `proving_ground.airgap.run_airgapped(...)` so CPython's `sys.addaudithook` verifies zero outbound socket connections and zero label/submission file reads.
3. **4-Way Target/Paralog-Disjoint Training on `train_1560.jsonl`:**
   - Fit statistical/ML weights strictly on `data/track3_clinical_trials/train_1560.jsonl` (`1,560` public `CC0` trials across `285` target families)—never fit or tune hyperparameters on `dev_val_81_labels.jsonl`. Include `track3_sealed_holdout_126.jsonl` so maintainers can verify zero validation-split overfitting against the offline vault.

## Local Pre-PR Checklist

```bash
python3 evaluate.py --submission submissions/<your-team-slug>
python3 evaluate.py --all --markdown
python3 -m unittest discover -s tests -v
```

Once all checks exit `0`, open a Pull Request to `Veritope/proving-ground`!

# Submitting to the Veritope Proving Ground Leaderboard

We welcome submissions from academic labs, biotech teams, open-source builders, and independent researchers—whether you enter **one track** (e.g., 3D biologics off-target safety on Track 1, or clinical trial forecasting on Tracks 3 & 4) or **all four tracks**.

## Submission Folder Layout

Create a new folder `submissions/<your-team-slug>/` containing `metadata.json` and any subset of track prediction files:

```text
submissions/<your-team-slug>/
├── metadata.json                     # Required
├── track1_safety_64.jsonl            # Optional: 64-drug whole-body safety & attribution
├── track2_dynamic_48.jsonl           # Optional: 48-drug dynamic shedding & synapse traps
├── track3_dev_val_81.jsonl           # Optional: 81-trial paralog-disjoint validation
├── track3_sealed_holdout_126.jsonl   # Optional: 126-trial unlabeled sealed holdout
└── track4_prospective_2027.jsonl     # Highly encouraged: 11 live 2027 Phase 2/3 trials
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
   - Your model must predict strictly from the blinded molecular/sequence/protocol inputs in `blind_inputs.jsonl`, `dev_val_81_inputs.jsonl`, `sealed_holdout_126_unlabeled.jsonl`, and pre-trial biology.
   - Using LLMs/RAG to de-anonymize drug structures back to published clinical trial adverse-event reports or FDA labels is strictly prohibited and easily caught on **Track 4 (`2027` prospective trials)**, where clinical outcomes do not yet exist.
2. **Air-Gapped Inference (`"zero_network_airgapped": true`):**
   - Run your inference inside `proving_ground.airgap.run_airgapped(...)` so CPython's `sys.addaudithook` verifies zero outbound socket connections and zero label/submission file reads.
3. **Paralog-Disjoint Training on Track 3:**
   - If training statistical/ML weights for Track 3, fit strictly on `data/track3_clinical_trials/train_188.jsonl` (never fit or tune hyperparameters on `dev_val_81_labels.jsonl`).

## Local Pre-PR Checklist

```bash
python3 evaluate.py --submission submissions/<your-team-slug>
python3 evaluate.py --all --markdown
python3 -m unittest discover -s tests -v
```

Once all checks exit `0`, open a Pull Request to `Veritope/proving-ground`!

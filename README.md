# Veritope Proving Ground — Open Human Drug-Safety & Clinical Outcome Benchmark

Can your preclinical AI, 3D structural, or systems-pharmacology pipeline predict **what happens inside a whole human body before the first patient is dosed**?

Companion open benchmark for the Veritope research note:  
**["Why do cancer drugs that work in the lab fail in people?"](https://veritope.com/notes/whole-body-atlas/)** · **[Live Leaderboard (`LEADERBOARD.md`)](./LEADERBOARD.md)**

---

## 30-Second Quickstart (Zero `pip` Dependencies · Python 3.10+)

```bash
git clone https://github.com/Veritope/proving-ground.git
cd proving-ground
python3 quickstart.py
```

`quickstart.py` runs an air-gapped starter model (`examples/my_pipeline.py`) inside a CPython `sys.addaudithook` sandbox—blocking all outbound network calls and label/submission file peeking during inference—and prints the live benchmark standings across all 4 tracks.

---

## Why This Benchmark Exists

Roughly 90% of oncology drugs that clear lab dishes and animal models fail in human clinical trials—often because of **whole-body human failure modes** that single-target assays never test:

1. **Off-target 3D & peptide mimicry vs. healthy glycan shields:** Catching real human organ disasters (such as cardiac Titin cross-reactivity or vascular pericyte hits) *without* raising false alarms on working approved medicines whose healthy-organ look-alikes are physically covered by dense glycan sugar coats or apical tight junctions.
2. **Dynamic timing, polymer shedding & synapse geometry traps:** Slow-drip prodrug shedding into high-affinity immune sinks (e.g., 6-PEG-IL-2 vs. tumor-protease-masked IL-2) and `22 nm` (`220 Å`) CD45 T-cell synapse height limits.
3. **Target-family-disjoint clinical trial outcomes:** Predicting 3-class human oncology trial outcomes (`toxicity_failure`, `efficacy_or_sink_failure`, `clean_clinical_response`) strictly from pre-first-in-human molecular, target-biology, and dosing inputs—with zero paralog overlap between training and test splits.
4. **Prospective 2027 Phase 2/3 pre-registration:** Locking time-stamped probability forecasts in Git *before* 11 ongoing human oncology trials read out in `2027-H1` and `2027-H2`, where memorization and literature lookup are physically impossible.

---

## The Four Benchmark Tracks

| Track | Dataset (`data/`) | Task & Inputs | Primary Metrics | Veritope Proving Ground (`#1` · 33-Organ Atlas) |
| :--- | :--- | :--- | :--- | :--- |
| **Track 1: 64-Drug Whole-Body Safety & Specificity** | `data/track1_safety_64/blind_inputs.jsonl` (`PG64_001`–`PG64_064`) | `32` documented human clinical organ hazards + `32` clean approved controls. All drug names and trial IDs stripped; raw `SMILES`, amino-acid `FASTA`/`CDR` chains, `9-mer` + `HLA`, and dosing schedules only. | `AUROC`, `Hazards Caught` (`/32`), `Safe-Drug False Alarms` (`/32`), `Top-3 Causal Gene + Organ` | **`0.9922` AUROC** · `29/32` caught at **`0/32` false alarms** (`32/32` at screen gate; `100%` Top-3 gene + organ) |
| **Track 2: 48-Drug Dynamic & Geometry Traps** | `data/track2_dynamic_48/blind_inputs.jsonl` (`ZH_001`–`ZH_048`) | `24` dynamic human clinical failures vs. `24` engineered/approved rescues across polymer/ADC shedding, closed-loop feedback, membrane synapse height, and cryptic normal-organ splicing. | `AUROC`, `Balanced Accuracy` | **`1.0000` AUROC** (`97.9%` balanced accuracy; `24/24` hazards caught) |
| **Track 3: 395-Trial Paralog-Disjoint Clinical Outcomes** | `data/track3_clinical_trials/` (`train_188`, `dev_val_81`, `sealed_holdout_126_unlabeled`) | 3-class outcome prediction across `395` human oncology trials (`203` target families; zero paralog family crosses splits) from pure pre-first-in-human inputs (`33.3%` random baseline). | `3-Class Balanced Accuracy`, `Macro-F1`, `Brier Score` | **`62.8%` `dev_val_81`** (`64.9%` multi-pillar; `53.8%` nested `5×4` train CV) |
| **Track 4: 11 Live 2027 Prospective Trials** | `data/track4_prospective_2027/prospective_2027_11.jsonl` (`PROSP-2027-001`–`011`) | Pre-registered 3-class probability forecasts on `11` ongoing Phase 2/3 oncology trials scheduled to read out on ClinicalTrials.gov in `2027-H1` / `2027-H2`. | `Brier Score`, `Log-Loss`, `3-Class Balanced Accuracy` at 2027 readout | **Locked (`11/11`)** with public SHA-256 Git timestamp |

---

## Anti-Cheating & Air-Gap Rules

To keep comparisons honest across physics engines, ML models, and agentic pipelines:

1. **Zero post-trial features:** Inputs are strictly restricted to information knowable *before* the first patient is dosed (molecular structure, amino-acid sequences, dosing schedule, and public target/genetics priors). Using clinical adverse-event tables, trial termination summaries, FDA labels, or post-trial literature lookup disqualifies a submission (`"uses_post_trial_data": false`).
2. **Process-wide `sys.addaudithook` air-gap (`proving_ground/airgap.py`):** Wrap your inference function in `run_airgapped(...)`. During inference, any attempt to open a network socket (`socket.connect`, `urllib.Request`, DNS lookup) or read `reference_labels.jsonl`, `dev_val_81_labels.jsonl`, or `submissions/` immediately raises `ProvingGroundAirgapViolation`.
3. **Unlabeled sealed holdout + live 2027 trials:**
   - `sealed_holdout_126_unlabeled.jsonl` ships with **inputs only** (labels remain in an offline vault for official maintainers' blind audit).
   - `prospective_2027_11.jsonl` covers **live ongoing clinical trials** whose human outcomes do not yet exist anywhere on Earth. Your Git PR commit timestamp is your cryptographic pre-registration receipt.

---

## Test Your Own Pipeline in 3 Steps

### 1. Plug your model into `examples/my_pipeline.py`
Open [`examples/my_pipeline.py`](./examples/my_pipeline.py) and replace `predict_track1_safety_64`, `predict_track2_dynamic_48`, `predict_track3_trials`, and/or `predict_track4_prospective_2027` with your own structural, single-cell, PK/PD, or ML model (you may submit to all 4 tracks or a subset of tracks).

### 2. Run your pipeline inside the air-gapped harness
```bash
python3 examples/my_pipeline.py \
  --team my-lab-or-handle \
  --name "My 3D + Single-Cell Safety Model v1"
```

### 3. Score locally & inspect your SHA-256 receipt
```bash
# Detailed JSON metrics + SHA-256 receipt for your submission:
python3 evaluate.py --submission submissions/my-lab-or-handle

# Compare your pipeline directly against the full Markdown leaderboard:
python3 evaluate.py --all --markdown
```

---

## Submit to the Public Leaderboard

Open a Pull Request adding `submissions/<your-team-slug>/` (`metadata.json` plus one or more `track*.jsonl` files). GitHub Actions ([`.github/workflows/verify-submission.yml`](./.github/workflows/verify-submission.yml)) automatically validates schemas, probability calibration, SHA-256 receipts, and unit tests on every PR. See [`CONTRIBUTING.md`](./CONTRIBUTING.md) for full submission details.

---

## License & Data Hygiene

- **Code & Evaluation Harness:** [MIT License](./LICENSE) (`100%` Python 3.10+ standard library; zero external dependencies required).
- **Benchmark Inputs (`TIER_0` Commercial-Clean):** All exported molecular structures, clinical biologic sequences, and public target features are curated from permissive/public-domain sources (ClinicalTrials.gov, ChEMBL, FDA Inn/DailyMed sequences, UniProt, gnomAD, DepMap, Human Protein Atlas) with zero `CC-BY-NC` (`dMaSIF` / non-commercial) taint.

# Veritope Proving Ground — 1,560-Trial Clinical Hill-Climb & Human Drug-Safety Benchmark

Can your preclinical AI, 3D structural, or systems-pharmacology pipeline **train on 1,560 completed human cancer trials and beat `62.1%` unseen-target-family clinical outcome accuracy—before a single patient is dosed**?

Companion open benchmark for the Veritope research note:  
**["Why do cancer drugs that work in the lab fail in people?"](https://veritope.com/notes/whole-body-atlas/)** · **[Live Leaderboard (`LEADERBOARD.md`)](./LEADERBOARD.md)**

---

## 30-Second Quickstart (Zero `pip` Dependencies · Python 3.10+)

```bash
git clone https://github.com/Veritope/proving-ground.git
cd proving-ground
python3 quickstart.py
```

`quickstart.py` fits an air-gapped starter model (`examples/my_pipeline.py`) on **`1,560` public `CC0` human oncology clinical trials (`train_1560.jsonl`)** inside a CPython `sys.addaudithook` sandbox—blocking all outbound network calls and label/submission file peeking during inference—and prints the live standings across the `81` unseen-target-family test trials and 3 blind drug-physics suites (`192` total constructs).

---

## Why This Benchmark Exists

Roughly 90% of oncology drugs that clear lab dishes and animal models fail in human clinical trials—often because of **whole-body human failure modes** that single-target assays never test:

1. **4-way target-family-disjoint clinical trial outcomes (`1,560` Train → `81` Unseen-Family Test + `126` Sealed Vault):** Internally, every physics engine added to our Human Body Atlas must improve out-of-sample 3-class clinical outcome prediction (`toxicity_failure`, `efficacy_or_sink_failure`, `clean_clinical_response`) across target and paralog families the model has never seen during training—lifting unseen-family balanced accuracy from `44.4%` (declared-target bulk organ + chemistry) and `54.4%` (static healthy-organ baseline) to **`62.1%`** (`64.2%` overall accuracy, vs. `33.3%` random guessing; `3×` toxicity failure recall).
2. **Off-target 3D & peptide mimicry vs. healthy glycan shields (`N = 64`):** Catching real human organ disasters (such as cardiac Titin cross-reactivity or `<0.1%` vascular pericyte hits) *without* raising false alarms on working approved medicines whose healthy-organ look-alikes are physically covered by dense glycan sugar coats or apical tight junctions.
3. **Scarred patient organs, high-pressure joints & blood-flow catch-bonds (`N = 80`):** Distinguishing drugs that fail inside fibrotic lungs, post-oxaliplatin chemo-injured livers, `0.5–10 MPa` pressurized joint cartilage, and shear-activated vascular receptors (`40/40` caught at `0/40` false alarms vs. `47.7%` in static dishes).
4. **Dynamic timing, polymer shedding & synapse geometry traps (`N = 48`):** Slow-drip prodrug shedding into high-affinity immune sinks (e.g., 6-PEG-IL-2 vs. tumor-protease-masked IL-2) and `22 nm` (`220 Å`) CD45 T-cell synapse height limits.

---

## The Core Benchmark Tracks (+ Live 2027 Pre-Readout Registry)

| Track | Dataset (`data/`) | Task & Anti-Leakage Split | Primary Metrics | Veritope Proving Ground (`#1` · 33-Organ Atlas) |
| :--- | :--- | :--- | :--- | :--- |
| **★ Primary Challenge: Clinical Trial Outcome Hill-Climb (`1,767` Trials)** | `data/track3_clinical_trials/train_1560.jsonl` (`1,560` `CC0` train) → `dev_val_81_inputs.jsonl` (`81` unseen-family test) + `sealed_holdout_126_unlabeled.jsonl` (`126` vault) | Fit strictly on `1,560` completed trials (`285` target families); predict 3-class outcomes (`toxicity_failure`, `efficacy_or_sink_failure`, `clean_clinical_response`) on `81` trials across completely unseen target families + lock blind calls on `126` offline-vault trials (`0%` NCT, gene, paralog, or active-moiety overlap). | `3-Class Balanced Accuracy` (`33.3%` chance), `Accuracy`, `Brier Score` | **`62.1%` BalAcc** (`64.2%` overall · Brier `0.552`; `+7.8 pp` & `3×` toxicity recall vs. static baseline) |
| **Blind Suite 1: 64-Drug Whole-Body Safety & Specificity** | `data/track1_safety_64/blind_inputs.jsonl` (`PG64_001`–`PG64_064`) | `32` documented human clinical organ hazards + `32` clean approved controls. All drug names and trial IDs stripped; raw `SMILES`, amino-acid `FASTA`/`CDR` chains, `9-mer` + `HLA`, and dosing schedules only. | `AUROC`, `Hazards Caught` (`/32`), `Safe-Drug False Alarms` (`/32`), `Top-3 Causal Gene + Organ` | **`0.9922` AUROC** · `29/32` caught at **`0/32` false alarms** (`32/32` at screen gate; `100%` Top-3 gene + organ) |
| **Blind Suite 2: 80-Drug Scarred-Organ, Joint & Force Traps** | `data/track3_mechano_80/blind_inputs.jsonl` (`P6_ZH_001`–`P6_ZH_080`) | `40` real clinical/mechanistic failures vs. `40` clean controls across scarred fibrotic lungs, chemo-injured livers, `0.5–10 MPa` pressurized joint cartilage, and blood-flow catch-bonds. | `AUROC`, `Hazards Caught` (`/40`), `Safe-Drug False Alarms` (`/40`) | **`1.0000` AUROC** · **`40/40` caught** at **`0/40` false alarms** |
| **Blind Suite 3: 48-Drug Dynamic & Bridge-Height Traps** | `data/track2_dynamic_48/blind_inputs.jsonl` (`ZH_001`–`ZH_048`) | `24` dynamic human clinical failures vs. `24` engineered/approved rescues across polymer/ADC shedding, closed-loop feedback, `22 nm` (`220 Å`) synapse height, and cryptic normal-organ splicing. | `AUROC`, `Balanced Accuracy` | **`1.0000` AUROC** (`97.9%` balanced accuracy; `24/24` hazards caught) |
| **Bonus Registry: 11 Live 2027 Human Cancer Trials** | `data/track4_prospective_2027/prospective_2027_11.jsonl` (`PROSP-2027-001`–`011`) | Optional time-stamped 3-class forecasts locked in Git before `11` ongoing Phase 2/3 cancer trials report primary completion readouts in `2027-H1` and `2027-H2`. | `Brier Score`, `Log-Loss`, `Balanced Accuracy` at 2027 readout | **Locked (`11/11`)** (`3` clean · `1` tox · `7` eff · SHA-256 `c2abdd46…`) |

---

## Anti-Cheating & Air-Gap Rules

1. **Strictly Pre-First-in-Human Inputs (`"uses_post_trial_data": false`):** Inputs are restricted to information knowable *before* the first patient is dosed. Using post-trial adverse-event summaries, termination notices, or FDA labels disqualifies a submission.
2. **Process-wide `sys.addaudithook` air-gap (`proving_ground/airgap.py`):** Wrap training and inference inside `run_airgapped(...)`. Any attempt to open a network socket (`socket.connect`, `urllib.Request`, DNS lookup) or read `dev_val_81_labels.jsonl`, `reference_labels.jsonl`, or `submissions/` immediately raises `ProvingGroundAirgapViolation`.
3. **126-Trial Offline Holdout Vault + 2027 Live Registry:** Every clinical hill-climb submission also includes blind predictions on `sealed_holdout_126_unlabeled.jsonl` (whose labels remain in an offline vault) so maintainers can verify zero validation-split tuning.

---

## Train on 1,560 Trials & Test Your Own Pipeline in 3 Steps

### 1. Plug your model into `examples/my_pipeline.py`
Open [`examples/my_pipeline.py`](./examples/my_pipeline.py) and replace `predict_track3_clinical_trials(train_1560, eval_trials)` (plus any of the 3 blind drug-physics callbacks) with your own structural, single-cell, PK/PD, or ML pipeline.

### 2. Run your pipeline inside the air-gapped harness
```bash
python3 examples/my_pipeline.py \
  --team my-lab-or-handle \
  --name "My 3D + Single-Cell Model (1,560-Trial Fit)"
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

Open a Pull Request adding `submissions/<your-team-slug>/` (`metadata.json`, `track3_dev_val_81.jsonl`, `track3_sealed_holdout_126.jsonl`, and any blind-suite files). GitHub Actions ([`.github/workflows/verify-submission.yml`](./.github/workflows/verify-submission.yml)) automatically validates schemas, probability calibration, SHA-256 receipts, and unit tests on every PR. See [`CONTRIBUTING.md`](./CONTRIBUTING.md) for full details.

---

## License & Data Hygiene

- **Code & Evaluation Harness:** [MIT License](./LICENSE) (`100%` Python 3.10+ standard library; zero external dependencies required).
- **Benchmark Inputs (`TIER_0` Commercial-Clean):** All `1,560` training trials (`CC0` ClinicalTrials.gov v2), molecular structures, clinical biologic sequences, and public target features are curated from permissive/public-domain sources (ClinicalTrials.gov, ChEMBL, FDA INN/DailyMed sequences, UniProt, gnomAD, DepMap, Human Protein Atlas) with zero `CC-BY-NC` (`dMaSIF` / non-commercial) taint.

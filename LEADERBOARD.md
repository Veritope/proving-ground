# Veritope Proving Ground — Live Benchmark Leaderboard

Reproduce every number below locally in <2 seconds with zero external dependencies:

```bash
python3 evaluate.py --all --markdown
```

---

## Overall Standings Across All 4 Tracks

| Rank | Pipeline / Model | Track 1: 64-Drug Safety (Caught · False Alarms · AUROC) | Track 2: 48-Drug Dynamic AUROC | Track 3: 81-Trial Validation BalAcc | 2027 Trials Locked |
| :--- | :--- | :--- | :--- | :--- | :--- |
| #1 | **Veritope Proving Ground (33-Organ Human Body Atlas · TIER_0)** (Veritope) | 29/32 caught · 0/32 false alarms · `0.992` | `1.000` (97.9% acc) | `62.8%` | Yes (`11/11`) |
| #2 | **1D Sequence & Bare-Protein Proteome Scan** (Reference Baseline) | 27/32 caught · 15/32 false alarms · `0.762` | — | — | — |
| #3 | **Standard Declared-Target Bulk Organ Screen** (Reference Baseline) | 16/32 caught · 10/32 false alarms · `0.637` | `0.527` (52.1% acc) | — | — |

### Cryptographic Verification Receipts (`SHA-256`)

| Submission ID | Track 1 Receipt | Track 2 Receipt | Track 4 (2027 Lock) Receipt | Bundle Receipt |
| :--- | :--- | :--- | :--- | :--- |
| `veritope-proving-ground` | `3ec01f63c8ae5aaf…` | `f3e241d50c54ae1b…` | `c2abdd4613fc1f36…` | `0aa0dc0ab25c9c1c…` |

---

## Track 4: Living 2027 Pre-Readout Forecast Ledger (`11` Ongoing Human Cancer Trials)

Because every historical benchmark eventually faces literature leakage, Track 4 scores **time-stamped Git predictions locked before primary completion readouts in `2027-H1` and `2027-H2`**.

**Append-only living forecast protocol:** Whenever a major upgrade lands in the Human Body Atlas prior to trial unblinding (for example, adding `33`-compartment scarred lungs, post-oxaliplatin GI/livers, pressurized cartilage, and `1,560+` historical training trials), we append a new dated snapshot in [`submissions/snapshots_2027/`](./submissions/snapshots_2027/) without overwriting earlier snapshots—so any outside team can audit both our locked predictions and how added human physiology refined them before a single 2027 trial reports results.

| ID | Trial (`ClinicalTrials.gov`) | Therapy & Clinical Setting | Window | Veritope Locked Call | `P(Clean)` · `P(Eff/Sink)` · `P(Tox)` | Biophysical Rationale (Pre-Readout) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PROSP-2027-011` | [`NCT06428396`](https://clinicaltrials.gov/study/NCT06428396) | Belzutifan (`EPAS1`) + Fulvestrant in ER+/HER2- breast cancer | `2027-H1` | `clean_clinical_response` | **`0.624`** · `0.171` · `0.205` | Low `p95` physical DLT hazard (`0.043`) and zero macromolecular/fibrotic sink loss preserve a wide `0.509` eradication window. |
| `PROSP-2027-003` | [`NCT07241416`](https://clinicaltrials.gov/study/NCT07241416) | Rezvilutamide (`AR`) Phase 3 hormone-sensitive prostate cancer | `2027-H1` | `clean_clinical_response` | **`0.535`** · `0.326` · `0.139` | Polar AR antagonist clears all 33 organ compartments (`p95` DLT = `0.029`) with sustained `0.498` clonal suppression window. |
| `PROSP-2027-007` | [`NCT06051409`](https://clinicaltrials.gov/study/NCT06051409) | Olverembatinib (`ABL1`, POLARIS-1) in newly diagnosed Ph+ ALL | `2027-H2` | `clean_clinical_response` | **`0.526`** · `0.116` · `0.358` | High `p05` blast eradication window (`0.692`) outweighs moderate ABL/vascular kinase class toxicity watch (`0.358`). |
| `PROSP-2027-009` | [`NCT06596694`](https://clinicaltrials.gov/study/NCT06596694) | Patritumab deruxtecan (`ERBB3` ADC · MK-1022-011) in GI cancers | `2027-H1` | `toxicity_failure` *(refined)* | `0.264` · `0.365` · **`0.372`** | *Shifted from efficacy watch after adding 33-organ scarred lung (ILD) & pre-treated GI/liver mechanics (`p95` DLT = `0.936`).* |
| `PROSP-2027-008` | [`NCT04750954`](https://clinicaltrials.gov/study/NCT04750954) | Peposertib (`PRKDC`) + Lu-177 oxodotreotide (`SSTR1`) | `2027-H1` | `efficacy_or_sink_failure` | `0.062` · **`0.840`** · `0.099` | Shared normal-organ DNA-repair radiosensitization caps tolerable radioligand dose intensity (`p05` window = `0.214`). |
| `PROSP-2027-010` | [`NCT05761951`](https://clinicaltrials.gov/study/NCT05761951) | DKN-01 (`DKK1` mAb) Phase 2 combination | `2027-H1` | `efficacy_or_sink_failure` | `0.186` · **`0.703`** · `0.111` | Soluble circulating `DKK1` blood sink + fibrotic stromal percolation barrier limit deep intratumoral neutralization. |
| `PROSP-2027-006` | [`NCT06754930`](https://clinicaltrials.gov/study/NCT06754930) | Adebrelimab (`CD274`) + SHR-1826 ADC combination | `2027-H2` | `efficacy_or_sink_failure` | `0.257` · **`0.569`** · `0.174` | Linker microstate shedding + fibrotic solid-tumor transport hazard (`0.573`) cap dose-normalized intratumoral exposure. |
| `PROSP-2027-004` | [`NCT07448142`](https://clinicaltrials.gov/study/NCT07448142) | Pucotenlimab (`PDCD1`) + CAPEOX + low-dose RT in pMMR rectal | `2027-H2` | `efficacy_or_sink_failure` *(close)* | `0.381` · **`0.552`** · `0.067` | *Refined by post-oxaliplatin fibrotic stroma (`0.798`): `38.1%` radiation-primed upside vs. `55.2%` pMMR stromal T-cell exclusion.* |
| `PROSP-2027-002` | [`NCT06378177`](https://clinicaltrials.gov/study/NCT06378177) | Toripalimab (`PDCD1`) + LVGN6051 (`4-1BB`) in HNSCC | `2027-H2` | `efficacy_or_sink_failure` *(close)* | `0.393` · **`0.540`** · `0.067` | *`39.3%` response upside balanced against hepatic sinusoidal/glycocalyx sink limits (`0.547`) capping systemic `4-1BB` dosing.* |
| `PROSP-2027-005` | [`NCT06023862`](https://clinicaltrials.gov/study/NCT06023862) | Dostarlimab (`PDCD1`) ± Bevacizumab randomized Phase 2 | `2027-H2` | `efficacy_or_sink_failure` *(close)* | `0.398` · **`0.536`** · `0.067` | *VEGF vessel normalization yields `39.8%` response upside, narrowly trailed by fibrotic ECM exclusion in unselected arms.* |
| `PROSP-2027-001` | [`NCT04889716`](https://clinicaltrials.gov/study/NCT04889716) | Mosunetuzumab (`CD20×CD3`) consolidation post-CAR-T | `2027-H2` | `efficacy_or_sink_failure` | `0.291` · **`0.522`** · `0.187` | Post-CAR-T antigen-low residual disease and T-cell reserve attrition compress durable consolidation floor (`p05` = `0.039`). |

### Append-Only Pre-Readout Snapshot Archive (`submissions/snapshots_2027/`)

| Snapshot Date (UTC) | Atlas & Training Cohort | Snapshot File | Lock Receipt (`SHA-256`) |
| :--- | :--- | :--- | :--- |
| `2026-12-30` | **33-Organ Fibrotic/Pressurized Human Body Atlas · 1,560-Trial Train** | [`2026-12-30_33organ_1560trial_track4_prospective_2027.jsonl`](./submissions/snapshots_2027/2026-12-30_33organ_1560trial_track4_prospective_2027.jsonl) | `c2abdd4613fc1f36…` |
| `2026-12-29` | **31-Organ Healthy Human Body Atlas · 188-Trial Train** | [`2026-12-29_31organ_395trial_track4_prospective_2027.jsonl`](./submissions/snapshots_2027/2026-12-29_31organ_395trial_track4_prospective_2027.jsonl) | `4ac8df7dc36ab155…` |

---

## How to Challenge #1

1. Clone this repository and run `python3 quickstart.py`.
2. Edit [`examples/my_pipeline.py`](./examples/my_pipeline.py) to call your own 3D structural, single-cell, PK/PD, or ML pipeline inside `run_airgapped(...)`.
3. Open a Pull Request adding `submissions/<your-team-slug>/` (see [`CONTRIBUTING.md`](./CONTRIBUTING.md)).

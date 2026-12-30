# Veritope Proving Ground — Live Benchmark Leaderboard

Reproduce every number below locally in <2 seconds with zero external dependencies:

```bash
python3 evaluate.py --all --markdown
```

---

## Overall Standings Across All 4 Tracks

| Rank | Pipeline / Model | Track 1: 64-Drug Safety (Caught · False Alarms · AUROC) | Track 2: 48-Drug Dynamic AUROC | Track 3: 81-Trial Validation BalAcc | 2027 Trials Locked |
| :--- | :--- | :--- | :--- | :--- | :--- |
| #1 | **Veritope Proving Ground v13.0 (Human Body Atlas v1.3 · TIER_0)** (Veritope) | 29/32 caught · 0/32 false alarms · `0.992` | `1.000` (97.9% acc) | `62.8%` | Yes (`11/11`) |
| #2 | **1D Sequence & Bare-Protein Proteome Scan** (Reference Baseline) | 27/32 caught · 15/32 false alarms · `0.762` | — | — | — |
| #3 | **Standard Declared-Target Bulk Organ Screen** (Reference Baseline) | 16/32 caught · 10/32 false alarms · `0.637` | `0.527` (52.1% acc) | — | — |

### Cryptographic Verification Receipts (`SHA-256`)

| Submission ID | Track 1 Receipt | Track 2 Receipt | Track 4 (2027 Lock) Receipt | Bundle Receipt |
| :--- | :--- | :--- | :--- | :--- |
| `veritope-proving-ground-v13` | `3ec01f63c8ae5aaf…` | `f3e241d50c54ae1b…` | `4ac8df7dc36ab155…` | `b0364278d63d2e88…` |

---

## Track 4: Prospective 2027 Human Oncology Trial Registry (`11` Ongoing Trials)

Because every historical benchmark eventually faces literature leakage, Track 4 scores **time-stamped Git predictions locked before primary completion readouts in `2027-H1` and `2027-H2`**. Submit `track4_prospective_2027.jsonl` via Pull Request before a trial reads out to lock your team's forecast on the public Git commit graph.

| ID | Trial (`ClinicalTrials.gov`) | Program & Target | Readout Window | Veritope Locked Call | `P(Clean)` · `P(Eff/Sink)` · `P(Tox)` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PROSP-2027-001` | [`NCT04889716`](https://clinicaltrials.gov/study/NCT04889716) | Mosunetuzumab (`CD3D`) | `2027-H2` | `efficacy_or_sink_failure` | `0.33` · `0.46` · `0.21` |
| `PROSP-2027-002` | [`NCT06378177`](https://clinicaltrials.gov/study/NCT06378177) | Toripalimab (`PDCD1`) | `2027-H2` | `clean_clinical_response` | `0.46` · `0.39` · `0.14` |
| `PROSP-2027-003` | [`NCT07241416`](https://clinicaltrials.gov/study/NCT07241416) | Rezvilutamide (`AR`) | `2027-H1` | `clean_clinical_response` | `0.53` · `0.31` · `0.15` |
| `PROSP-2027-004` | [`NCT07448142`](https://clinicaltrials.gov/study/NCT07448142) | Pucotenlimab (`PDCD1`) | `2027-H2` | `clean_clinical_response` | `0.47` · `0.39` · `0.14` |
| `PROSP-2027-005` | [`NCT06023862`](https://clinicaltrials.gov/study/NCT06023862) | Dostarlimab (`PDCD1`) | `2027-H2` | `clean_clinical_response` | `0.47` · `0.39` · `0.14` |
| `PROSP-2027-006` | [`NCT06754930`](https://clinicaltrials.gov/study/NCT06754930) | Adebrelimab (`CD274`) | `2027-H2` | `efficacy_or_sink_failure` | `0.22` · `0.62` · `0.16` |
| `PROSP-2027-007` | [`NCT06051409`](https://clinicaltrials.gov/study/NCT06051409) | Olverembatinib (`ABL1`) | `2027-H2` | `clean_clinical_response` | `0.45` · `0.17` · `0.38` |
| `PROSP-2027-008` | [`NCT04750954`](https://clinicaltrials.gov/study/NCT04750954) | Lutetium Oxodotreotide (`SSTR1`) | `2027-H1` | `efficacy_or_sink_failure` | `0.10` · `0.70` · `0.20` |
| `PROSP-2027-009` | [`NCT06596694`](https://clinicaltrials.gov/study/NCT06596694) | Patritumab Deruxtecan (`ERBB3`) | `2027-H1` | `efficacy_or_sink_failure` | `0.24` · `0.39` · `0.37` |
| `PROSP-2027-010` | [`NCT05761951`](https://clinicaltrials.gov/study/NCT05761951) | Dkn-01 (`DKK1`) | `2027-H1` | `efficacy_or_sink_failure` | `0.21` · `0.56` · `0.22` |
| `PROSP-2027-011` | [`NCT06428396`](https://clinicaltrials.gov/study/NCT06428396) | Belzutifan (`EPAS1`) | `2027-H1` | `clean_clinical_response` | `0.62` · `0.17` · `0.22` |

---

## How to Challenge #1

1. Clone this repository and run `python3 quickstart.py`.
2. Edit [`examples/my_pipeline.py`](./examples/my_pipeline.py) to call your own 3D structural, single-cell, PK/PD, or ML pipeline inside `run_airgapped(...)`.
3. Open a Pull Request adding `submissions/<your-team-slug>/` (see [`CONTRIBUTING.md`](./CONTRIBUTING.md)).

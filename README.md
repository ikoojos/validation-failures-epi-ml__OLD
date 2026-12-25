# Validation Scheme Failures in Machine Learning Pipelines

Replication package for the Stage 2 Registered Report *Validation Scheme Failures in
Machine Learning Pipelines: An Exploratory Study of Taxonomy, Performance Distortion,
and Detectability* (Empirical Software Engineering; Stage 1 accepted at the ICSME 2026
Registered Reports track).

## Contents

| Path | What it holds |
|---|---|
| `data/rq2_export*/` | Weekly lag triangles, stratum-level notification lags and municipality metadata derived from SINAN, per disease. Raw SINAN microdata is not redistributed; `data/README.md` says how to obtain it. |
| `rq1/` | Coding workbook for the 34 derivation pipelines, the codebook, and the saturation figure. |
| `rq2/scripts/` | Experiment pipeline, analysis, bootstrap CIs and figures. |
| `rq2/outputs*/` | Per-stratum results, eligibility and exclusion records, delta tables and CIs. |
| `rq3/` | Evaluation set, locked ground truth with its SHA-256 fingerprint, per-pipeline tool runs, baselines and analysis. |
| `rq3/epileakcheck/` | EpiLeakCheck 0.3.2 (commit 1495f8f), the frozen version evaluated. |
| `paper/` | Figures, and the LaTeX table fragments *generated* by `rq2_tex.py` and `rq3_tex.py` (not hand-written). |

## Reproducing

```
pip install -r requirements.txt
./run_all.sh
```

Python 3.13; pinned versions in `requirements.txt`. Model scores may differ in the third
decimal on other versions; the reported conclusions do not depend on them.

## Where each result comes from

| Paper | Script | Output |
|---|---|---|
| Table 1, Table 2 (RQ1 codes, candidates) | — | `rq1/RQ1_coding_final.xlsx`, sheets `Table1_FM`, `Table2_Candidates` |
| Table 3 (effect of removing a failure) | — | `rq1/RQ1_coding_final.xlsx`, sheet `Table3_Effects` |
| Promotion rule and decisions | — | `rq1/RQ1_coding_final.xlsx`, sheet `Promotion` |
| Table 4, Table 5, Table 7 (medians, Cliff's d, CIs) | `rq2/scripts/rq2_analysis.py`, `rq2/scripts/rq2_ci.py` | `rq2/outputs*/rq2_delta_table.csv`, `rq2/outputs*/rq2_ci.csv` |
| Table 6 (IQRs) | `rq2/scripts/rq2_analysis.py` | `rq2/outputs*/rq2_delta_table.csv` (`q1`, `q3`) |
| Corpus and exclusion counts (Section 4.2) | `rq2/scripts/rq2_pipeline.py` | `rq2/outputs*/eligible_strata.csv`, `excluded_strata.csv`, `sampled_strata.csv` |
| Stability check (Section 4.2) | `rq2/scripts/rq2_analysis.py` | `rq2/outputs/rq2_analysis.json` |
| Table 8, Table 9, Table 11 (confusion matrices) | `rq3/scripts/rq3_analysis.py` | `rq3/outputs/rq3_results.json` |
| Table 10 (causes of the 36 false negatives) | — | `rq3/RQ3_fn_classification.csv` |
| Figure 3 (stability) | `rq2/scripts/stability_plot.py` | `paper/figures/fig_stability.pdf` |
| Figure 4 (schemes and distortion) | `rq2/scripts/fig_schemes.py` | `paper/figures/fig_schemes.pdf` |

## Statistical conventions

Per stratum the reported value is the mean over horizons h = 1..4. A delta is the
less-correct scheme minus the more-correct one, so positive values mean the scheme that
commits the failure reports higher performance. Bootstrap 95% CIs resample strata with
replacement: 10,000 draws for medians and 2,000 for Cliff's delta, seed 20261106. The
stability check uses 1,000 draws, seed 20261107. Permutation tests flip signs within
strata, B = 5,000. Tests are descriptive; no family-wise correction was applied, and the
study is exploratory.

## Known gaps

- `rq3/RQ3_fn_classification.csv` records the cause assigned to each of the 36 false
  negatives in Table 10. Verify every row before release; the working copy had
  unassigned causes.
- The RQ3 ground truth was coded by one author, with a second coder independently
  recoding five pipelines. The 34 derivation pipelines in `rq1/` were double-coded and
  carry Cohen's kappa; the evaluation set does not. See the deviations section of the paper.

## License

MIT (`LICENSE`). SINAN data is public and published by the Brazilian Ministry of Health.

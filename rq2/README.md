# RQ2 — performance across validation schemes

## Order of execution

| Step | Script | Where | Input → output |
|------|--------|-------|----------------|
| 1 | `scripts/rq2_export_colab.py` | Google Colab (needs the raw SINAN files) | raw SINAN dengue → `data/rq2_export/` (already included; its IBGE step was replaced by `municipalities.csv`, see `data/README.md`) |
| 2 | `scripts/rq2_pipeline.py` | any machine | `data/rq2_export/` → strata, sample, `results.csv` |
| 3 | `scripts/rq2_analysis.py` | any machine | `results.csv` → `rq2_delta_table.csv`, `rq2_analysis.json` |
| 4 | `scripts/stability_plot.py` | any machine | `results.csv` → `fig_stability.pdf` (stability check); `fig_schemes.py` → `fig_schemes.pdf` (AUC and distortion by scheme) |
| 5 | `scripts/rq2_tex.py` (optional) | any machine | `rq2_analysis.json` → `paper/rq2_results.tex` |

```bash
python rq2/scripts/rq2_pipeline.py data/rq2_export rq2_verify --strata-only   # seconds
python rq2/scripts/rq2_pipeline.py data/rq2_export rq2_verify                 # ~1 h on 2 CPUs; resumable
python rq2/scripts/rq2_analysis.py rq2_verify
python rq2/scripts/stability_plot.py rq2_verify fig_stability
python rq2/scripts/fig_schemes.py rq2_verify fig_schemes
```

`--strata-only` must reproduce `outputs/sampled_strata.csv` exactly (seed 20261107). Model scores can
differ in the third decimal across library versions; medians and verdicts should not change.

## Specification (registered design with the deviations reported in the paper)

* **Unit:** a municipality's test year (2011–2024; eras 2010–13, 2014–19, 2020–24).
* **Eligibility:** ≥ 52 consecutive weeks with cases in the test year, ≥ 1 prior year, outbreak and
  non-outbreak weeks in the test year. 570 eligible; 276 sampled (76 / 100 / 100 per era).
* **Outcome:** count at t+h (h = 1..4) above the municipality's 90th percentile of weekly counts in
  the years before the test year (min. 1 case).
* **Features:** log1p counts of the previous 8 onset weeks + week-of-year (sin, cos).
* **Training pool:** all municipalities of the stratum's state.
* **Schemes:** V1 random 5-fold; V2 walk-forward (train on weeks before the test year); V3 = V2 with
  lag correction (features use weeks ≤ t − L, L = ceil(p75 delay / 7)); V4 = V2 excluding the test
  microregion; V5 = V3 + V4.
* **Models:** `XGBClassifier()` and `LogisticRegression()` with library defaults.
* **Analysis:** Δ = less-correct − more-correct scheme per stratum (mean over horizons); median, IQR,
  Cliff's δ, Wilcoxon and sign-flip permutation p (descriptive); thresholds ΔAUC ≥ 0.05, ΔF1 ≥ 0.10;
  model dependence |δ_XGB − δ_LR| < 0.147; additivity; variation by era, tier, horizon; stability.

## Outputs (`outputs/`)

`eligible_strata.csv`, `excluded_strata.csv`, `sampled_strata.csv`, `results.csv` (one row per
stratum × scheme × horizon × model), `rq2_delta_table.csv`, `rq2_analysis.json`.

The Federal District (one municipality, one microregion) has no V4/V5 estimate.

Script fingerprints (md5): `rq2_pipeline.py` 0ed8a271fe5fc9c12e54de9f730b1690,
`rq2_analysis.py` 1f3a9a84d5feb05f93cab59ba80560d1.

## Chikungunya and Zika (replication across diseases)

The same design is applied to the other two diseases of the protocol. Inputs are in
`data/rq2_export_chikungunya/` and `data/rq2_export_zika/` (weekly confirmed counts, built from
the Colab export `scripts/rq2_export_arbo_colab.py` by `scripts/rq2_arbo_prepare.py`).

```bash
python rq2/scripts/rq2_arbo_run.py chikungunya data/rq2_export_chikungunya rq2_verify_chik
python rq2/scripts/rq2_analysis.py rq2_verify_chik
python rq2/scripts/rq2_arbo_run.py zika data/rq2_export_zika rq2_verify_zika --strata-only
```

`rq2_arbo_run.py` runs `rq2_pipeline.py` unchanged except that each series starts in the
disease's first year of SINAN data (chikungunya 2015, Zika 2016). Confirmation codes:
chikungunya 13 (and 1 in 2015-2016); Zika 1. Zika has no eligible strata, so only the
eligibility files are produced (`outputs_zika/`). Compare with `outputs_chikungunya/`.

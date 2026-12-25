#!/usr/bin/env bash
# Reproduces every table and figure in the paper from the exported data in data/.
# Raw SINAN microdata is not redistributed here; see data/README.md for how to
# obtain it and regenerate data/rq2_export*/ with rq2_export_colab.py.
set -euo pipefail
cd "$(dirname "$0")"

echo "== RQ1 =="
python rq1/saturation_plot.py                       # saturation figure

echo "== RQ2: dengue =="
python rq2/scripts/rq2_pipeline.py   data/rq2_export             rq2/outputs
python rq2/scripts/rq2_analysis.py   rq2/outputs                 # medians, IQR, Cliff's d, p-values
python rq2/scripts/rq2_ci.py         rq2/outputs                 # bootstrap 95% CIs
python rq2/scripts/stability_plot.py rq2/outputs                 # Figure 3
python rq2/scripts/fig_schemes.py    rq2/outputs                 # Figure 4

echo "== RQ2: chikungunya =="
python rq2/scripts/rq2_arbo_prepare.py data/rq2_export_chikungunya
python rq2/scripts/rq2_arbo_run.py     data/rq2_export_chikungunya rq2/outputs_chikungunya
python rq2/scripts/rq2_analysis.py     rq2/outputs_chikungunya
python rq2/scripts/rq2_ci.py           rq2/outputs_chikungunya

echo "== RQ2: zika (no eligible strata; eligibility files only) =="
python rq2/scripts/rq2_arbo_prepare.py data/rq2_export_zika

echo "== RQ3 =="
python rq3/scripts/rq3_lock.py                                   # verify ground-truth fingerprint
python rq3/scripts/naive_baseline.py                             # keyword baseline
python rq3/scripts/rq3_analysis.py                               # confusion matrices, Tables 8/9/11
python rq3/scripts/rq3_tex.py                                    # LaTeX fragments

echo "== LaTeX tables =="
python rq2/scripts/rq2_tex.py

echo "Done. Outputs in rq2/outputs*/ and rq3/outputs/."

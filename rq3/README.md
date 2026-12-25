# RQ3 — static detection of failure modes

## Files

* `RQ3_evaluation_set.xlsx` — screening of 28 supplied links, the 15 included pipelines (URL, pinned
  commit, scope, coding basis), ground truth for 14 modes with file/line evidence, tool and baseline
  outputs, predictions and scoring.
* `RQ3_ground_truth_locked.csv` — the ground truth as locked on 2026-11-06, before any tool run.
  SHA-256 `1916d30f35efc650e80022ccb235d2ad60dc1b64b8db3aeae42bddf89e32f31e`.
* `runs/epileakcheck/EVxx.json` — EpiLeakCheck 0.3.2 output per pipeline (`--format json --min-confidence low`).
* `runs/naive/EVxx.json` — naive keyword baseline output.
* `runs/yang/yang_results.json` — Yang et al. tool: per-file status and findings.
* `scripts/` — `naive_baseline.py`, `yang_prepare.py`, `yang_collect.py`, `rq3_lock.py`,
  `rq3_analysis.py` (confusion matrices, P/R/F1, bootstrap CIs), `rq3_tex.py`.
* `outputs/rq3_results.json` — all scores reported in the paper.

## Tools and versions

* **EpiLeakCheck** 0.3.2, commit `1495f8f` (rules frozen 2026-11-06), included as the git submodule
  `rq3/epileakcheck`. After cloning: `git -C rq3/epileakcheck checkout 1495f8f && pip install -e rq3/epileakcheck`.
* **Yang et al. leakage-analysis** (ASE 2022): <https://github.com/malusamayo/leakage-analysis> at
  commit `a7d038b`, its pyright submodule at `e3d7d9c`, Soufflé 2.5, Python 3.8. Notebooks were
  converted to scripts (`yang_prepare.py`); mapping fixed before the run: pre-processing leakage → CL-07,
  multi-test leakage → CL-09, overlap leakage → FM1 (partial).
* **Naive baseline**: flags calls to `KFold`, `StratifiedKFold`, `cross_val_score`, `train_test_split`
  by name; each call predicts FM1, FM2 and FM3.

## Reproducing

Scores only (no tools needed):
```bash
python rq3/scripts/rq3_analysis.py rq3/RQ3_evaluation_set.xlsx rq3_results.json
```

Tool runs: clone each pipeline listed in the `Pipelines` sheet at its pinned commit (EV11 at
`0352b0d`; scopes for EV06, EV07, EV14, EV15 as stated in the sheet), then
```bash
epileakcheck scan <pipeline-path> --format json --min-confidence low > EVxx.json
python rq3/scripts/naive_baseline.py <pipeline-path> > EVxx.json
```
`yang_prepare.py` expects the local clone layout used in the study (edit its path table first).

Scoring rule: P = positive; A and NA = negative; U excluded. A tool predicts a mode when it reports a
finding at medium confidence or above.

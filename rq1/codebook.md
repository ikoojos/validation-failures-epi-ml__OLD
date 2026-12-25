# Codebook

Codes per pipeline and mode: **P** present · **A** absent · **NA** not applicable (the pipeline has no
step where the mode could occur) · **U** undeterminable from the repository.

## Predefined failure modes (registered)

| ID | Name | Present when |
|----|------|--------------|
| FM1 | Temporal leakage via random or non-temporal split | rows of a time-ordered series are assigned to training and evaluation without respecting time (random k-fold, shuffled split, series reversed before a positional split) |
| FM2 | Notification lag ignored | the evaluation treats the most recent counts as complete although they are revised later. Registered form: notification dates used without lag correction. As coded in RQ1/RQ3 (deviation): any back-test on a single retrospective snapshot of revisable surveillance counts without delay or vintage handling |
| FM3 | Spatial leakage | spatially dependent units (e.g. neighbouring municipalities, the same outbreak in several places) appear in both training and evaluation while the study claims generalisation across space |
| FM4 | Schema heterogeneity without harmonisation | data with changing units, coverage or schema (across years or sources) are combined without harmonisation |

## Candidate failure modes (from RQ1)

Mechanism: **C** contamination (information from evaluation reaches training or selection) ·
**AM** assumption mismatch (the evaluation measures a different task from the one claimed) · **M** mixed.

| ID | Name | Mech. | Promoted |
|----|------|-------|----------|
| CL-01 | Forecast-target misalignment by position | AM | yes |
| CL-02 | Test-window composition dependence (single test block) | AM | yes |
| CL-03 | Reported metric does not describe the reported predictor | AM | yes |
| CL-04 | Test set selected on target values | AM | yes |
| CL-05 | Covariates aligned to future weeks | C | yes |
| CL-06 | Horizon counted from data week, not forecast availability | M | yes |
| CL-07 | Preprocessing statistics from evaluation data | C | yes |
| CL-08 | Mis-keyed join mixes labels across units | C | no (1 pipeline; would fold into CL-01) |
| CL-09 | Best model chosen on the test set | C | yes |
| CL-10 | Outbreak threshold set from the evaluation data | C | yes |
| CL-11 | Feature computed from the same-period target | C | yes |
| CL-12 | Evaluation window chosen for its score | C | no (1 pipeline; would fold into CL-09) |
| CL-13 | Missing periods encoded as zero counts | AM | no (1 pipeline; would fold into CL-01) |
| CL-14 | In-sample fit reported as forecast skill | C | no (1 pipeline; would fold into CL-03) |

Promotion rule: found in at least two pipelines **and** a structural cause distinct from FM1–FM4
(see the `Promotion` sheet). Full definitions, nearest predefined mode and evidence for each
occurrence are in `RQ1_coding_final.xlsx`.

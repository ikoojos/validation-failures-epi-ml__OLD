# Data

## `rq2_export/` — aggregated SINAN dengue counts (used by RQ2)

Produced from the public SINAN dengue files (DATASUS, 2010–2024) by
[`rq2/scripts/rq2_export_colab.py`](../rq2/scripts/rq2_export_colab.py). The script reads only four
columns (`ID_MUNICIP`, `DT_SIN_PRI`, `DT_NOTIFIC`, `CLASSI_FIN`) and keeps confirmed cases
(codes 1–4 for 2010–2013, 10–12 from 2014). **No individual records are included.**

| File | Content |
|------|---------|
| `lag_triangle_<year>[_k].parquet` | `mun` (6-digit IBGE code), `onset_week` (Sunday of the epidemiological week of symptom onset), `lag_w` (notification delay in weeks, 12 = 12 or more), `n` (confirmed cases). Files are by notification year; sum over files to get final counts. |
| `stratum_lag.parquet` | per municipality and notification year: `n`, `lag_p50`, `lag_p75`, `lag_mean` (days from onset to notification). |
| `municipalities.csv` | `code7`, `mun`, `name`, `uf`, `microregion`, `microregion_name`, `population` (2022 Census). |

Confirmed cases per year match the Phase 1 summary (e.g. 2017: 167,604; 2024: 6,014,359;
17,580,065 in total). Records with onset-to-notification delays outside 0–365 days were dropped
(19,918 records, plus 38 with a missing date; logged per year by the export script).

## Sources and licences

* **SINAN** dengue notifications: Brazilian Ministry of Health, DATASUS, public open data.
* **Microregions**: IBGE territorial division, taken from the public mirror
  <https://github.com/0e1/localidades> (`tabelas/municipios.csv`) because the IBGE API was unreachable.
* **Population (Census 2022)**: from <https://github.com/lsbastos/popBR_mun> (`popBR2000-2025.long.csv`, year 2022).

CHECK before release: the licences of the two GitHub mirrors, and cite them as above.

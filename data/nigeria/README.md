# Northern Nigeria: IPC acute malnutrition by LGA, October 2026 – September 2027

The REW pilot area. One row per local government area (LGA) analysed by the IPC.

| File | What it is |
|---|---|
| `ipc_amn_nga_2026.py` | Transcription of Annex 3 of the IPC report (see Source) |
| `build_table.py` | Writes the CSV and checks it against the report's totals |
| `ipc_amn_lga_nigeria_2026.csv` | The table |

## Columns

| Column | Meaning |
|---|---|
| `lga_id` | `State: LGA`, unique key |
| `state`, `region` | State and IPC region (North East, North West, North Central) |
| `domain` | IPC analysis domain; most GAM values are estimated for a domain and apply to every LGA in it |
| `lga` | LGA name as spelled by the IPC |
| `gam_whz_pct` | Global acute malnutrition, weight-for-height, percent of children 6–59 months; blank where none is given |
| `phase_oct_dec_2026` | IPC acute malnutrition phase, current period |
| `phase_jan_apr_2027`, `phase_may_sep_2027` | The IPC's own projections |
| `boundary_name` | LGA name as spelled in the 2003 boundary file of the naijR R package, for joining to polygons |

A blank phase means the IPC found inadequate evidence to classify the LGA (12 LGAs, mostly where access is restricted).

## Checks

`build_table.py` stops unless the table matches the report: 205 LGAs analysed, 193 classified; Phase 3 or worse in 43, 46 and 109 LGAs across the three periods; Phase 4 or worse in 9, 10 and 19.

## Uses in REW

* Outcome labels and the benchmark to beat: REW's estimates for these periods should be scored against the IPC projections, as well as against persistence and unit history.
* The demo page for the pilot.

## Boundaries

Not included. The polygons the demo page uses come from the naijR package, which is licensed GPL-3 and so cannot sit in this MIT-licensed repository. Get them from naijR (`data-raw/extdata/nigeria-lgas`) and join on `state` and `boundary_name`, or use GRID3 Nigeria LGA boundaries.

## Source

Integrated Food Security Phase Classification (IPC). *Nigeria: Acute Malnutrition Situation October–December 2026 and Projections for January–April 2027 and May–September 2027.* Released 2 December 2026. https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1165497/

The phases and GAM estimates are the IPC's. Credit the IPC and the Nigeria IPC Technical Working Group when using them, and check the report for any later update.

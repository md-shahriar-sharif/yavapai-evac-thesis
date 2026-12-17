# Scenario-adaptive wildfire evacuation planning for Yavapai County, Arizona

Master's thesis (MUEP, Arizona State University). Advisor: Dr. Daoqin Tong.

**Question:** which temporary evacuation points (TEPs) and shelters should be prepared before fire season so the network still works when a fire knocks out the closest ones?

The model chooses one set of sites before any fire. For each of 24 historical fires, it then routes evacuating zones to the sites that survive. It first minimizes the number of people left unserved, then travel distance.

## Status

| Part | State |
|---|---|
| Model formulation | Approved 27 October 2026 |
| Input tables | Built 11 November 2026; facility lists await the final visual check |
| First runs | Done 2 December 2026, with provisional settings |
| Advisor decisions | See [docs/decisions.md](docs/decisions.md) |
| Nearest-facility comparison | Not started |
| Sensitivity runs | Not started |

## Provisional results (2 December 2026)

Test settings: 30 km trip limits, 1.5% of evacuees needing shelter. These are not final results.

| TEPs / shelters | Evacuees unserved, all fires together | Average trip to TEP |
|---|---|---|
| 15 / 3 | 10,168 (25.5%) | 15.2 km |
| 30 / 5 | 1,612 (4.1%) | 13.4 km |
| 60 / 8 | 1,259 (3.2%) | 9.7 km |

## Folders

| Folder | Contents |
|---|---|
| `pipeline/` | Colab notebooks that build the input tables |
| `model/` | Optimization model and run scripts |
| `data/` | Model input tables, and a list of raw data kept in Google Drive |
| `results/` | One folder per model run |
| `figures/` | Maps and charts for the thesis |
| `docs/` | Formulation, decisions, meeting slides |
| `writing/` | Thesis chapters |

## Run the model

```bash
pip install -r requirements.txt
python model/check_inputs.py
python model/model.py --teps 30 --shelters 5
```

The solver is HiGHS, which is free and needs no licence.

# Data

## `model_inputs/` (in Git)

Copy these from Google Drive, `Yavapai_Thesis/07_model_inputs`, unless another folder is given.

| File | Contents | Needed to run |
|---|---|---|
| `scenarios.csv` | 24 fires with equal weights | Yes |
| `zone_evac_3km.csv` | Which zones evacuate in each fire | Yes |
| `Yavapai_Demand_Nodes_Final.geojson` | Zone populations, from `06_fire_scenarios/01_raw` | Yes |
| `TEP_master_v1.gpkg` | 325 TEP candidates and capacities | Yes |
| `Shelter_final_v1.gpkg` | 61 shelter candidates and capacities | Yes |
| `tep_status_3km.csv`, `shelter_status_3km.csv` | Usable or lost, per fire | Yes |
| `dist_zone_tep.csv`, `dist_tep_shelter.csv` | Road distances up to 60 km | Yes |
| `scenarios.gpkg` | Fire footprints, for maps | No |
| `scenario_summary_3km.csv` | Evacuees per fire | No |
| `buffer_calibration.csv`, `buffer_calibration_matches.csv` | Evidence for the 3 km buffer | No |
| `TEP_QA_review_list.csv`, `Shelter_excluded.csv` | Facility review | No |
| `snap_zones.csv`, `snap_teps.csv`, `snap_shelters.csv` | Distance from each point to the road network | No |
| `QA_report.csv`, `QA_ST_reachability.csv` | Checks | No |

Leave these in Drive: `road_graph_drive_utm12.graphml` (216 MB, over GitHub's 100 MB limit), the two `*_PROVISIONAL_3km.csv` files and `Shelter_master_v1.gpkg` (superseded).

## `raw/` (not in Git)

Raw data stays in Google Drive, `Yavapai_Thesis`. Fill in the blanks from each download page.

| Dataset | Drive folder | Source page | Downloaded |
|---|---|---|---|
| Fire perimeters (NIFC, WFIGS, MTBS) | `06_fire_scenarios/01_raw` | | |
| OpenStreetMap, for facilities | `Data/Yavapai_County/OSM` | | 28 Oct 2026 |
| OpenStreetMap Arizona (Geofabrik), for roads | | | 11 Nov 2026 |
| Evacuation zones | `06_fire_scenarios/01_raw/Evacuation_Zone_shapefile` | | |
| 2020 census blocks | `Data` | | |
| FEMA household registrations | `Data/Fema_Data` | | |

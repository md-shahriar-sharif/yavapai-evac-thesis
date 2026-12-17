"""Check that data/model_inputs is complete and consistent before any model run.
Usage: python model/check_inputs.py"""
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data" / "model_inputs"
NEED = ["scenarios.csv", "zone_evac_3km.csv", "Yavapai_Demand_Nodes_Final.geojson", "TEP_master_v1.gpkg",
        "Shelter_final_v1.gpkg", "tep_status_3km.csv", "shelter_status_3km.csv", "dist_zone_tep.csv", "dist_tep_shelter.csv"]
missing = [n for n in NEED if not (D / n).exists()]
if missing:
    sys.exit("Missing from data/model_inputs:\n  " + "\n  ".join(missing))

sc, E = pd.read_csv(D / NEED[0]), pd.read_csv(D / NEED[1])
dem, tep, sh = (gpd.read_file(D / n) for n in NEED[2:5])
aT, aS, dT, dS = (pd.read_csv(D / n) for n in NEED[5:])
Z, J, K, F = set(dem.zone_id), set(tep.tep_id), set(sh.shelter_id), set(sc.scenario_id)
evac = E[E.e_if == 1]
checks = {
    "24 fire scenarios": len(F) == 24,
    "729 zones with population": len(Z) == 729,
    "325 TEP candidates": len(J) == 325,
    "61 shelter candidates": len(K) == 61,
    "scenario weights sum to 1": abs(sc.p_f.sum() - 1) < 1e-9,
    "182 zones evacuate in at least one fire": evac.zone_id.nunique() == 182,
    "zone ids match": set(E.zone_id) == Z and set(dT.zone_id) <= Z,
    "TEP ids match": set(aT.tep_id) == J and set(dT.tep_id) <= J and set(dS.tep_id) <= J,
    "shelter ids match": set(aS.shelter_id) == K and set(dS.shelter_id) <= K,
    "a status for every facility in every fire": len(aT) == len(J) * len(F) and len(aS) == len(K) * len(F),
}
for name, ok in checks.items():
    print("PASS" if ok else "FAIL", name)
sys.exit(0 if all(checks.values()) else 1)

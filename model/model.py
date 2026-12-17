"""Two-tier, scenario-based TEP/shelter model with a two-step (lexicographic) objective.

Step 1: minimize scenario-weighted unserved people (Z1).
Step 2: hold Z1 <= Z1* + eps and minimize scenario-weighted travel (Z2).
Constraint numbers match docs/model_formulation.md.

Usage (from the repo root):
    python model/model.py --teps 30 --shelters 5
    python model/model.py --teps 30 --shelters 5 --st 30 --ss 30 --sf 0.015
"""
import argparse
import json
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyomo.environ as pyo

ROOT = Path(__file__).resolve().parents[1]

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--teps", type=int, required=True, help="gamma_T: most TEPs that can be opened")
ap.add_argument("--shelters", type=int, required=True, help="gamma_S: most shelters that can be opened")
ap.add_argument("--st", type=float, default=30.0, help="S^T: zone-to-TEP trip limit, km")
ap.add_argument("--ss", type=float, default=30.0, help="S^S: TEP-to-shelter trip limit, km")
ap.add_argument("--sf", type=float, default=0.015, help="s_f: share of evacuees needing a shelter")
ap.add_argument("--time-limit", type=float, default=600, help="solver seconds allowed per step")
ap.add_argument("--data", type=Path, default=ROOT / "data" / "model_inputs")
ap.add_argument("--out", type=Path, default=ROOT / "results")
a = ap.parse_args()

D, SF = a.data, a.sf
tag = f"GT{a.teps}_GS{a.shelters}_ST{a.st:g}_SS{a.ss:g}_sf{SF:g}"
t0 = time.time()

# ---------------- data
sc = pd.read_csv(D / "scenarios.csv")
F = sc.scenario_id.tolist()
p = dict(zip(sc.scenario_id, sc.p_f))
dem = gpd.read_file(D / "Yavapai_Demand_Nodes_Final.geojson")
P = dict(zip(dem.zone_id, dem.alloc_pop))
E = pd.read_csv(D / "zone_evac_3km.csv")
E = E[E.e_if == 1]
I = set(E.zone_id)
tep = gpd.read_file(D / "TEP_master_v1.gpkg")
J, CT = tep.tep_id.tolist(), dict(zip(tep.tep_id, tep.cap_vehicle))
sh = gpd.read_file(D / "Shelter_final_v1.gpkg")
K, CS = sh.shelter_id.tolist(), dict(zip(sh.shelter_id, sh.capacity_final))
aT = {(r.tep_id, r.scenario_id): r.a for r in pd.read_csv(D / "tep_status_3km.csv").itertuples()}
aS = {(r.shelter_id, r.scenario_id): r.a for r in pd.read_csv(D / "shelter_status_3km.csv").itertuples()}
dT = pd.read_csv(D / "dist_zone_tep.csv")
dT = dT[(dT.d_km <= a.st) & dT.zone_id.isin(I)]
dTd = {(r.zone_id, r.tep_id): r.d_km for r in dT.itertuples()}
dS = pd.read_csv(D / "dist_tep_shelter.csv")
dS = dS[dS.d_km <= a.ss]
dSd = {(r.tep_id, r.shelter_id): r.d_km for r in dS.itertuples()}
Ji = dT.groupby("zone_id").tep_id.apply(list).to_dict()

# Variables exist only where they can be non-zero (zone evacuates, facility usable, trip within limit)
L = sorted(set(zip(E.zone_id, E.scenario_id)))
G = [(i, j, f) for (i, f) in L for j in Ji.get(i, []) if aT[j, f] == 1]
JF = sorted({(j, f) for (_, j, f) in G})
Kjf = {(j, f): [k for k in K if (j, k) in dSd and aS[k, f] == 1] for (j, f) in JF}
PHI = [(j, k, f) for (j, f) in JF for k in Kjf[j, f]]
gi, gj, pk = {}, {}, {}
for i, j, f in G:
    gi.setdefault((i, f), []).append(j)
    gj.setdefault((j, f), []).append(i)
for j, k, f in PHI:
    pk.setdefault((k, f), []).append(j)
print(f"[{tag}] zones={len(I)} g={len(G)} phi={len(PHI)}", flush=True)

# ---------------- model
m = pyo.ConcreteModel()
m.z = pyo.Var(J, domain=pyo.Binary)
m.v = pyo.Var(K, domain=pyo.Binary)
m.g = pyo.Var(G, bounds=(0, 1))
m.l = pyo.Var(L, bounds=(0, 1))
m.phi = pyo.Var(PHI, domain=pyo.NonNegativeReals)
m.u = pyo.Var(JF, domain=pyo.NonNegativeReals)

# (1) every evacuating zone is served or counted as unserved
m.c1 = pyo.Constraint(L, rule=lambda m, i, f: sum(m.g[i, j, f] for j in gi.get((i, f), [])) + m.l[i, f] == 1)
# (2) people go only to open TEPs (usability is already in the index set)
m.c2 = pyo.Constraint(G, rule=lambda m, i, j, f: m.g[i, j, f] <= m.z[j])
# (3) TEP capacity
m.c3 = pyo.Constraint(JF, rule=lambda m, j, f: sum(P[i] * m.g[i, j, f] for i in gj[j, f]) <= CT[j] * m.z[j])
# (4) number of TEPs
m.c4 = pyo.Constraint(expr=sum(m.z[j] for j in J) <= a.teps)
# (5) shelter seekers at each TEP are sheltered or counted as unmet
m.c5 = pyo.Constraint(JF, rule=lambda m, j, f: sum(m.phi[j, k, f] for k in Kjf[j, f]) + m.u[j, f]
                      == SF * sum(P[i] * m.g[i, j, f] for i in gj[j, f]))
# (6) shelter capacity
m.c6 = pyo.Constraint(list(pk), rule=lambda m, k, f: sum(m.phi[j, k, f] for j in pk[k, f]) <= CS[k] * m.v[k])
# (7) number of shelters
m.c7 = pyo.Constraint(expr=sum(m.v[k] for k in K) <= a.shelters)

Z1 = sum(p[f] * P[i] * m.l[i, f] for (i, f) in L) + sum(p[f] * m.u[j, f] for (j, f) in JF)
Z2 = (sum(p[f] * dTd[i, j] * P[i] * m.g[i, j, f] for (i, j, f) in G)
      + sum(p[f] * dSd[j, k] * m.phi[j, k, f] for (j, k, f) in PHI))

opt = pyo.SolverFactory("appsi_highs")
opt.config.time_limit = a.time_limit


def solve(step, gap):
    opt.highs_options = {"mip_rel_gap": gap}
    status = str(opt.solve(m).solver.termination_condition)
    print(f"  step {step}: {status}, Z1={pyo.value(Z1):.3f}, Z2={pyo.value(Z2):.1f}, {time.time()-t0:.0f}s", flush=True)
    if status != "optimal":
        print(f"  WARNING: step {step} is not proven optimal; raise --time-limit before reporting it.")
    return status


m.o1 = pyo.Objective(expr=Z1, sense=pyo.minimize)
s1 = solve(1, 1e-6)
z1 = pyo.value(Z1)
m.o1.deactivate()
m.keep = pyo.Constraint(expr=Z1 <= z1 + max(1e-6, 1e-6 * abs(z1)))
m.o2 = pyo.Objective(expr=Z2, sense=pyo.minimize)
s2 = solve(2, 1e-3)

# ---------------- outputs
R = a.out / tag
R.mkdir(parents=True, exist_ok=True)
selT = [j for j in J if pyo.value(m.z[j]) > 0.5]
selS = [k for k in K if pyo.value(m.v[k]) > 0.5]
pd.DataFrame({"tep_id": selT}).to_csv(R / "tep_selected.csv", index=False)
pd.DataFrame({"shelter_id": selS}).to_csv(R / "shelter_selected.csv", index=False)
assign = pd.DataFrame([(i, j, f, P[i] * pyo.value(m.g[i, j, f]), dTd[i, j]) for (i, j, f) in G
                       if pyo.value(m.g[i, j, f]) > 1e-6],
                      columns=["zone_id", "tep_id", "scenario_id", "people", "d_km"])
flow = pd.DataFrame([(j, k, f, pyo.value(m.phi[j, k, f]), dSd[j, k]) for (j, k, f) in PHI
                     if pyo.value(m.phi[j, k, f]) > 1e-6],
                    columns=["tep_id", "shelter_id", "scenario_id", "people", "d_km"])
assign.to_csv(R / "assign_zone_tep.csv", index=False)
flow.to_csv(R / "flow_tep_shelter.csv", index=False)

rows = []
for f in F:
    ev = sum(P[i] for (i, ff) in L if ff == f)
    UT = sum(P[i] * pyo.value(m.l[i, ff]) for (i, ff) in L if ff == f)
    af = assign[assign.scenario_id == f]
    served = af.people.sum()
    rows.append(dict(scenario_id=f, evacuees=ev, unserved_T=UT, shelter_need=SF * served,
                     unmet_S=sum(pyo.value(m.u[j, ff]) for (j, ff) in JF if ff == f),
                     avg_km_to_TEP=(af.people * af.d_km).sum() / served if served > 0 else 0,
                     teps_used=af.tep_id.nunique()))
by_fire = pd.DataFrame(rows)
by_fire.to_csv(R / "by_fire.csv", index=False)
summary = dict(tag=tag, teps_max=a.teps, shelters_max=a.shelters, ST=a.st, SS=a.ss, sf=SF, Z1=z1, Z2=pyo.value(Z2),
               teps_open=len(selT), shelters_open=len(selS), unserved_all_fires=by_fire.unserved_T.sum(),
               evacuees_all_fires=by_fire.evacuees.sum(), status_step1=s1, status_step2=s2, secs=round(time.time() - t0, 1))
(R / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
print(f"  wrote {R}")

# Model formulation

Approved 27 October 2026. Implemented in `model/model.py` with the same constraint numbers.

## Sets

| Symbol | Meaning |
|---|---|
| $i \in I$ | Zones that evacuate in at least one fire (182 of 729) |
| $j \in J$ | Candidate TEPs (325) |
| $k \in K$ | Candidate shelters (61) |
| $f \in F$ | Fire scenarios (24) |
| $J_i$ | TEPs within $S^T$ km of zone $i$ by road |
| $I_j$ | Zones within $S^T$ km of TEP $j$ by road |
| $K_{jf}$ | Shelters within $S^S$ km of TEP $j$ and usable in fire $f$ |

## Parameters

| Symbol | Meaning |
|---|---|
| $p_f$ | Scenario weight, 1/24 each |
| $P_i$ | Population of zone $i$ |
| $e_{if}$ | 1 if zone $i$ evacuates in fire $f$ (zone touches the footprint plus 3 km) |
| $a^T_{jf}, a^S_{kf}$ | 1 if the facility is usable in fire $f$ |
| $s_f$ | Share of evacuees who need a shelter |
| $C^T_j, C^S_k$ | Capacity, in people |
| $\gamma^T, \gamma^S$ | Most TEPs and shelters that can be opened |
| $d^T_{ij}, d^S_{jk}$ | Road distance, km |

## Decisions

| Symbol | Meaning |
|---|---|
| $z_j, v_k \in \{0,1\}$ | Open TEP $j$, shelter $k$ (same in every fire) |
| $g_{ijf}$ | Share of zone $i$ sent to TEP $j$ in fire $f$ |
| $\ell_{if}$ | Share of zone $i$ left unserved |
| $\varphi_{jkf}$ | People sent from TEP $j$ to shelter $k$ |
| $u_{jf}$ | People at TEP $j$ who need a shelter but get none |

## Objective, solved in two steps

Step 1, fewest people unserved:

$$\min Z_1 = \sum_f p_f \Big( \sum_i P_i \ell_{if} + \sum_j u_{jf} \Big)$$

Step 2, least travel without giving up the step 1 result:

$$\min Z_2 = \sum_f p_f \Big( \sum_{i,j} d^T_{ij} P_i g_{ijf} + \sum_{j,k} d^S_{jk} \varphi_{jkf} \Big) \quad \text{s.t. } Z_1 \le Z_1^* + \varepsilon$$

## Constraints

$$\sum_{j \in J_i} g_{ijf} + \ell_{if} = e_{if} \quad \forall i,f \tag{1}$$

$$g_{ijf} \le a^T_{jf} z_j \quad \forall i,j,f \tag{2}$$

$$\sum_{i \in I_j} P_i g_{ijf} \le C^T_j a^T_{jf} z_j \quad \forall j,f \tag{3}$$

$$\sum_j z_j \le \gamma^T \tag{4}$$

$$\sum_{k \in K_{jf}} \varphi_{jkf} + u_{jf} = s_f \sum_{i \in I_j} P_i g_{ijf} \quad \forall j,f \tag{5}$$

$$\sum_j \varphi_{jkf} \le C^S_k a^S_{kf} v_k \quad \forall k,f \tag{6}$$

$$\sum_k v_k \le \gamma^S \tag{7}$$

$$z_j, v_k \in \{0,1\} \tag{8}$$

$$g, \ell, \varphi, u \ge 0 \tag{9}$$

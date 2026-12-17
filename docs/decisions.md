# Decision log

Record each decision once, with its date and who made it.

## Open, for Dr. Tong

| # | Question | Value used in test runs | Decision | Date |
|---|---|---|---|---|
| 1 | Countywide scope and thesis title (title still says Bradshaw WUI) | Countywide | | |
| 2 | Number of TEPs and shelters that can be staffed | 15/3, 30/5, 60/8 | | |
| 3 | Trip limits, zone to TEP and TEP to shelter | 30 km each | | |
| 4 | Share of evacuees needing a shelter | 1.5% | | |
| 5 | People per vehicle, for TEP capacity | 2.5 | | |
| 6 | Replace F21 Pilot Knob (almost no evacuees)? | Kept | | |
| 7 | Add shifted fire footprints near towns? | Historical fires only | | |

## Open, for me

- [ ] Visual check of 110 flagged TEPs (`TEP_QA_review_list.csv`)
- [ ] Visual check of shelters S057 and S061
- [ ] Send requests to Yavapai County OEM and the Red Cross
- [ ] Explain the population gap: 226,448 in the demand points, 251,329 for the county
- [ ] Justify shelter capacity assumptions: 0.70 usable floor, 6,500 campus cap

## Settled

| Date | Decision |
|---|---|
| 27 Oct 2026 | Model formulation approved by Dr. Tong |
| 8 Nov 2026 | Two-step objective is the method; a single weighted objective is comparison only |
| 11 Nov 2026 | Evacuation buffer fixed at 3 km: captures 15 of 15 documented GO communities and 0 of 2 SET |
| 11 Nov 2026 | Shelters S019 (misplaced point) and S059 (private gym) excluded; S063 added |

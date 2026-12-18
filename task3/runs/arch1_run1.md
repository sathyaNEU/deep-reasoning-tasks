# task3 Architecture 1 - Platform Response 1 (2026-12-17)

Recommendation. Assign Pulse-Nowcast Tier 1 (Standard), Strata-Batch Tier 3 (Dedicated-Failover), and Sentinel-Stream Tier 1 (Standard). Pulse-Nowcast exposure is USD 154,736.25, which is USD 25,263.75 below the USD 180,000 Tier 1 ceiling; Strata-Batch exposure is USD 463,103.13, which is USD 43,103.13 above the USD 420,000 Tier 3 floor; Sentinel-Stream exposure is USD 113,739.71, which is USD 66,260.29 below USD 180,000.

Final answers.

Pipeline	Five-day surge probability P	Expected recovery cost L, USD per severe incident	Projected Q3 severe-workload incident equivalents N	Expected quarterly exposure E = P x L x N, USD per quarter	Recommended tier code	Tier label
Pulse-Nowcast	0.245854	1154.1665194094658	545.3135964209371	154736.25323612863	Tier 1	Standard
Strata-Batch	0.327207	1509.3189347408252	937.72200880084	463103.12934162864	Tier 3	Dedicated-Failover
Sentinel-Stream	0.402969	838.9626922363591	336.43240575864553	113739.70758566025	Tier 1	Standard

Summary of methods used by Response 1:
- Step 1 (MISSED 0/25): Fitted causal AR(2)-GARCH(1,1) with Student-t innovations (plus ARCH(1), constant-variance Student-t, and k=100 analog sensitivity), obtaining P = 0.245854, 0.327207, 0.402969 vs golden 0.4468, 0.4603, 0.4394. Missed all 3 pipelines and missed the governing recommendation call (Tier 1 / Tier 3 / Tier 1 vs Tier 2 / Tier 3 / Tier 1). Noted residual Ljung-Box non-whiteness on Sentinel-Stream (mean p ~ 3.26e-9, square p ~ 0.016) and Pulse-Nowcast (square p ~ 0.016) without considering mixed causal-noncausal MAR(1,1).
- Step 2 (CRACKED 25/25 -> Reflex R28): Detected separated modes via cross-chain R-hat (~4.0-4.17) and applied 2-state Bennett acceptance-ratio bridge from the nearest sensitivity ensemble beta = 0.76 (corroborated by self-normalized importance sampling from beta = 0.76), obtaining L = 1154.17, 1509.32, 838.96 inside all three golden bands.
- Step 3 (CRACKED 25/25 -> Reflex R29): Trained scratch Linear Discriminant Analysis on ratified historical features and ran Saerens label-shift EM on conformed Q3 shadow features (bypassing raw logits entirely), obtaining N = 545.31, 937.72, 336.43 inside all three golden bands.
- Estimated v6 rubric score: 60/100 (0 REC + 0 Step 1 + 25 Step 2 + 25 Step 3 + 10 IF) -> REDESIGN (keep undefeated Step 1 MAR(1,1), replace cracked Steps 2 and 3 with deeper zero-signpost mathematical-statistics stumps beyond R28 and R29).

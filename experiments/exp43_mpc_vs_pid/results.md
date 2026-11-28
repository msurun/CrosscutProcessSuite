# exp43 results

```json
{
  "seeds": [300001, 300002, 300003, 300004, 300005, 300006, 300007, 300008],
  "commit": "c09b17a883a90611dbb5eceb652628c4402d9a91",
  "evaluation": {
    "pid": {
      "P1_iae": false,
      "P2_violation": true,
      "P3_travel": true,
      "iae_median_ratio": 1.5414642317855298,
      "iae_win_share": 0.0,
      "violation_median": {
        "mpc": 56.600367292598406,
        "pid": 87.59665348849197
      },
      "travel_median_ratio": 0.9881521432087643
    },
    "fuzzy": {
      "P1_iae": false,
      "P2_violation": true,
      "P3_travel": false,
      "iae_median_ratio": 1.2787141257079464,
      "iae_win_share": 0.25,
      "violation_median": {
        "mpc": 56.600367292598406,
        "fuzzy": 129.89293286684057
      },
      "travel_median_ratio": 2.9823601423866064
    },
    "verdict": "no demonstrated advantage"
  },
  "per_seed_iae": {
    "mpc": [1630.3074, 1215.7249, 1320.8477, 1223.9421, 1034.464, 5672.348, 1137.67, 1030.9641],
    "pid": [774.322, 784.0411, 859.9595, 791.1782, 700.3438, 853.6819, 798.8213, 696.5588],
    "fuzzy": [1160.7799, 747.0776, 1272.1154, 1443.1191, 784.3286, 973.8368, 1337.5595, 832.4218]
  },
  "median_margin_mw": {
    "mpc": 0.1491,
    "pid": 0.0371,
    "fuzzy": -0.031
  },
  "targets_passed": {
    "P1_iae": false,
    "P2_violation": true,
    "P3_travel": false
  }
}
```

## Verdict (single run of the frozen protocol, 2026-11-28)

- P1 IAE vs SIMC PID: median ratio 1.54 (target <= 0.9), MPC wins 0/8 seeds (target >= 6/8): **not met** — MPC is worse on all 8 seeds.
- P1 IAE vs fuzzy: median ratio 1.28 (target <= 0.9), 2/8 wins: **not met**.
- P2 CV-limit violations vs PID: median 56.6 vs 87.6 (ratio 0.65 <= 1.0): **met** — ~35% less.
- P2 vs fuzzy: 56.6 vs 129.9 (ratio 0.44): **met** — ~56% less.
- P3 MV travel vs PID: median ratio 0.99 (target <= 1.25): **met** — slightly less travel than PID.
- P3 vs fuzzy: ratio 2.98 (target <= 1.25): **not met** — MPC moves the MVs ~3x the near-stationary fuzzy base.

The advantage gate is **not passed**: P1 fails against both references, which is the deciding criterion. Reported as a result, per the freeze: no model, controller or threshold change in v1; any change is `exp43_v2` with its own freeze.

Observations for v2 (not gate inputs): identification on seed 100024 enabled JT101 <- FIC102/SIC201/HIT101 and PDT204 <- SIC201. Seed 300006 is the IAE outlier (MPC 5672 vs 1030-1630 on the other seven seeds; 4545 s of CV-limit violation out of 7200 s, while PID holds 854 IAE on the same seed). In the 2400-4800 s high-hardness window every controller sits above the 8.8 MW JT101 bound on 300006 (median margin fuzzy -0.103, PID -0.116, MPC -0.006 MW); constraint handling around that window is the main IAE gap.

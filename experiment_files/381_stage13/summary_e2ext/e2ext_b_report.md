# E2-ext group B (addendum 37)

Pre-registered (addendum 37, sha256 08b8dbd933f3…). b600 24/24 shards; bsa 15 shards. Primary readout: lp of the first author's surname-first token; R = Σ(lp_arm − lp_F)/Σ(lp_T − lp_F), five-title mean; team bootstrap 2,000 (paired).

## Decisions

- **T1**: {"D_auth": 0.3661, "ci": [0.2759543049094398, 0.47280819661318624], "p": 0.0005, "p_holm": 0.0015, "D_coauthor": -0.0187, "ci_coauthor": [-0.12248710805583717, 0.08614450259944592], "precondition": true, "verdict": "author-level transfer beyond topic: the late MLPs write this paper's first author from another paper of the same author"}
- **T2**: {"D_fict": 0.4835, "ci": [0.41892378248567064, 0.5465534765316669], "p": 0.0005, "p_holm": 0.0015, "share_fict_over_M": 0.7354, "share_ci": [0.6537327064011013, 0.8165304971395263], "verdict": "a meaning-only key makes the late MLPs supply part of the authors \u2014 most of what the true run supplies"}
- **T3**: {"C": 0.2844, "C_ci": [0.23805353379806718, 0.33152094996441905], "D_62": 0.031, "ci": [-0.0006865224846072562, 0.063940565979163], "p": 0.057, "p_holm": 0.057, "attn_removed_MLPs_free": {"est": 0.04494909368710154, "ci": [0.024443674793459876, 0.06703430630647023]}, "verdict": "main path: direct residual path"}
  - T3 parts: {"L62\u2013L63 MLPs": {"est": 0.03097451805465523, "ci": [-0.0006865224846072562, 0.063940565979163]}, "late attention (all MLPs frozen)": {"est": 0.012893693677019119, "ci": [0.0018327083408727865, 0.024693607949444824]}, "direct residual path": {"est": 0.24051109479756713, "ci": [0.1931572816067333, 0.2857461960252041]}}

## Recovery by arm

```
                          set       arm       R      lo      hi   n
                  b600 target     beta0  0.0000  0.0000  0.0000 300
                  b600 target      S@56  0.9986  0.9934  1.0033 300
                  b600 target     SM@56  0.2844  0.2381  0.3315 300
                  b600 target    SM+@56  0.2534  0.2053  0.3013 300
                  b600 target     SA@56  0.9536  0.9297  0.9756 300
                  b600 target    SAM@56  0.2405  0.1932  0.2857 300
                  b600 target         M  0.6732  0.6265  0.7211 300
                  b600 target    fict:M  0.4951  0.4303  0.5597 300
                  b600 target fict:S@56  0.7519  0.6843  0.8205 300
                  b600 target      dp:M  0.0116 -0.0087  0.0320 300
                  b600 target   dp:S@56 -0.0049 -0.0243  0.0102 300
        bsa guarded (primary)     beta0  0.0000  0.0000  0.0000 150
        bsa guarded (primary)         M  0.6563  0.5671  0.7398 150
        bsa guarded (primary)      S@56  0.9972  0.9905  1.0033 150
        bsa guarded (primary)      sa:M  0.7108  0.6207  0.7968 150
        bsa guarded (primary)   sa:S@56  1.0434  0.9964  1.1049 150
        bsa guarded (primary)      tp:M  0.3447  0.2377  0.4431 150
        bsa guarded (primary)   tp:S@56  0.5623  0.4524  0.6649 150
        bsa guarded (primary)      dp:M  0.0203 -0.0060  0.0444 150
        bsa guarded (primary)   dp:S@56 -0.0079 -0.0283  0.0051 150
                  bsa all 355     beta0  0.0000  0.0000  0.0000 355
                  bsa all 355         M  0.6465  0.5952  0.6988 355
                  bsa all 355      S@56  0.9976  0.9930  1.0023 355
                  bsa all 355      sa:M  0.6420  0.5704  0.7103 355
                  bsa all 355   sa:S@56  1.0061  0.9549  1.0610 355
                  bsa all 355      tp:M  0.2765  0.2086  0.3428 355
                  bsa all 355   tp:S@56  0.4836  0.4091  0.5532 355
                  bsa all 355      dp:M  0.0163 -0.0012  0.0329 355
                  bsa all 355   dp:S@56 -0.0123 -0.0259 -0.0021 355
           bsa guarded target     beta0  0.0000  0.0000  0.0000  81
           bsa guarded target         M  0.6537  0.5457  0.7522  81
           bsa guarded target      S@56  0.9964  0.9887  1.0043  81
           bsa guarded target      sa:M  0.6703  0.5440  0.7879  81
           bsa guarded target   sa:S@56  0.9842  0.8999  1.0810  81
           bsa guarded target      tp:M  0.3777  0.2530  0.5003  81
           bsa guarded target   tp:S@56  0.5975  0.4854  0.6971  81
           bsa guarded target      dp:M  0.0224 -0.0084  0.0519  81
           bsa guarded target   dp:S@56 -0.0147 -0.0407 -0.0014  81
bsa guarded, co-author tokens      sa:M  0.4654  0.3771  0.5580 114
bsa guarded, co-author tokens      tp:M  0.4841  0.4049  0.5570 114
bsa guarded, co-author tokens         M  0.7348  0.6975  0.7751 114
```

## Checks (WARN only)

- b600: beta0 {'OK': 24}; dropped (context×title) per arm: {"dp:S@56": 45, "fict:M": 285, "fict:S@56": 285, "dp:M": 45}
- bsa: beta0 {'OK': 15}; dropped (context×title) per arm: {"dp:S@56": 42, "sa:M": 883, "sa:S@56": 883, "tp:M": 738, "tp:S@56": 738, "dp:M": 42}
- S@56 b600 − addendum 35: -0.0001 (tol 0.02) → OK
- SM@56 b600 − addendum 35: -0.0007 (tol 0.02) → OK
- M b600 − addendum 35: -0.0005 (tol 0.02) → OK

# E2-ext nonlinear follow-up (addendum 36) — G_nl

Pre-registered (addendum 36, sha256 27f98b529380…; written after the addendum 35 result, before any nonlinear real-data result). nl pass 24/24 shards; 300 target papers. Same readout / bootstrap draws as addendum 35 (paired).

## Decision (target papers)

- R̄_G_nl = +0.025 [+0.006, +0.043]; R̄_M (nl pass) = +0.674 [+0.627, +0.722]; precondition (CI lower ≥ 0.2): True
- **Q_nl = R̄_G_nl / R̄_M = +0.037 [+0.009, +0.065]**; Q_lin (addendum 35) = +0.061 [+0.031, +0.093]; Δ_Q = -0.024 [-0.047, -0.003]
- R̄_G_nl − R̄_G = -0.016 [-0.032, -0.002]; G_nl-shuffled R̄ = -0.003 [-0.009, +0.003] (fit-artefact flag: False)
- Held-out R²: layers clearly improved (R²_nl ≥ 2 × linear and ≥ 0.25) 0/5 → clearly higher: False; layers with R²_nl ≥ linear + 0.05: 0/5 → not improved: True
- **Verdict (locked rule, addendum 36 §6): UNINFORMATIVE: the nonlinear map does not fit clearly better; addendum 35 lookup reading keeps its linear-map caveat**

## Held-out R² per layer (pooled over both application folds)

```
kind  layer  r2_linear  r2_nonlinear  clearly_improves  improves_005
real     57   0.128569      0.100349             False         False
real     58   0.104948      0.083539             False         False
real     59   0.061507      0.054664             False         False
real     60   0.057330      0.055055             False         False
real     61   0.061581      0.056976             False         False
shuf     57  -0.019738     -0.008065             False         False
shuf     58  -0.016558     -0.007193             False         False
shuf     59  -0.014487     -0.006454             False         False
shuf     60  -0.012547     -0.005958             False         False
shuf     61  -0.012203     -0.006030             False         False
```

## Recovery (five-title mean, primary lp readout)

```
pass_     arm   group         R        lo       hi   n
   nl    G_nl  target  0.024857  0.006058 0.043173 300
   nl G_nl_sh  target -0.002688 -0.008935 0.003275 300
   nl       M  target  0.673988  0.627437 0.721781 300
  lin       G  target  0.041227  0.021467 0.062928 300
  lin       M  target  0.673988  0.627437 0.721781 300
   nl    G_nl control  0.071535  0.032738 0.110677 300
   nl G_nl_sh control -0.004488 -0.017605 0.007093 300
   nl       M control  0.672515  0.584453 0.763176 300
  lin       G control  0.098337  0.060394 0.140362 300
  lin       M control  0.672515  0.584453 0.763176 300
   nl    G_nl     all  0.038677  0.020793 0.056424 600
   nl G_nl_sh     all -0.003283 -0.008818 0.001988 600
   nl       M     all  0.673581  0.632707 0.717971 600
  lin       G     all  0.058343  0.038882 0.076963 600
  lin       M     all  0.673581  0.632707 0.717971 600
```

## Nonlinear fit (chosen hyper-parameters per training fold)

```
kind  train_fold  layer    H  dropout  epochs  n_train  n_apply  r2_heldout_applyfold  r2_train  g0_maxabs   cv_min
real           0     57 4096      0.2       5    31950    32172              0.098851  0.482183        0.0 0.951972
real           0     58 4096      0.2       5    31950    32172              0.082204  0.440610        0.0 0.951972
real           0     59 4096      0.2       5    31950    32172              0.053659  0.389120        0.0 0.951972
real           0     60 4096      0.2       5    31950    32172              0.053822  0.364604        0.0 0.951972
real           0     61 4096      0.2       5    31950    32172              0.055919  0.349798        0.0 0.951972
real           1     57 4096      0.2       4    32172    31950              0.101903  0.452977        0.0 0.950061
real           1     58 4096      0.2       4    32172    31950              0.084919  0.411362        0.0 0.950061
real           1     59 4096      0.2       4    32172    31950              0.055692  0.357322        0.0 0.950061
real           1     60 4096      0.2       4    32172    31950              0.056302  0.329098        0.0 0.950061
real           1     61 4096      0.2       4    32172    31950              0.058047  0.315229        0.0 0.950061
shuf           0     57 1024      0.2       1    21837    22371             -0.008019  0.061178        0.0 1.006061
shuf           0     58 1024      0.2       1    21837    22371             -0.007054  0.049066        0.0 1.006061
shuf           0     59 1024      0.2       1    21837    22371             -0.006375  0.040035        0.0 1.006061
shuf           0     60 1024      0.2       1    21837    22371             -0.005899  0.033598        0.0 1.006061
shuf           0     61 1024      0.2       1    21837    22371             -0.005951  0.033693        0.0 1.006061
shuf           1     57 1024      0.2       1    22371    21837             -0.008112  0.057210        0.0 1.006479
shuf           1     58 1024      0.2       1    22371    21837             -0.007336  0.047686        0.0 1.006479
shuf           1     59 1024      0.2       1    22371    21837             -0.006535  0.038544        0.0 1.006479
shuf           1     60 1024      0.2       1    22371    21837             -0.006017  0.031608        0.0 1.006479
shuf           1     61 1024      0.2       1    22371    21837             -0.006110  0.031531        0.0 1.006479
```

## Checks (WARN only)

- beta0_G = none: {'OK': 24}, max |Δlp| 0
- M (nl pass) − M (addendum 35 pass 2), target: +0.0000 (tol 0.02) → OK
- g(0) max |value| over maps: 0.00e+00

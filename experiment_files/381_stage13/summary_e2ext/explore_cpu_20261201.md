# E2-ext follow-up — CPU explorations (EXPLORATORY, post hoc, not pre-registered)

Stored addendum 35 data only (no new forwards). 600 papers; Δ vectors at the first author's surname-first predicting position, five-title means unless stated. Intervals: author-team bootstrap 2,000 draws (a18b Boot). None of this changes any locked result or story wording.

## 1a. Is Δo carried by a few directions or spread out?

**What is possible:** only residual-space vectors were stored (Δo_j = o_T,j − o_F,j, 5,120 dims). The L57–L61 MLP hidden activations (25,600 units per layer) were NOT stored, so "how many MLP neurons" cannot be answered from stored data; that needs a forward pass that records the down_proj inputs (≈ 0.3 GPU-h). Reported instead: dimensionality across papers in residual space.

PR = participation ratio of the across-paper covariance (n = 600 papers; maximum possible = 599); topK = variance share of the top K PCs; shared_mean_share = ‖mean Δ‖² / mean ‖Δ‖² (1 = every paper the same vector, 0 = no common part).

```
               vector  PR_centred  PR_uncentred   top1   top5  top20  n_for_50pct  n_for_90pct  shared_mean_share  mean_pair_cos  mean_norm
Δs (L56 out = L57 in)    176.2243      176.2528 0.0264 0.0924 0.2480           68          327             0.0019         0.0002   620.3686
               Δo L57    337.0312      337.3469 0.0094 0.0409 0.1320          125          391             0.0018         0.0001   332.8800
               Δo L58    350.2442      350.5914 0.0145 0.0421 0.1244          134          401             0.0017         0.0001   368.7459
               Δo L59    378.3539      378.7181 0.0101 0.0353 0.1118          142          411             0.0017        -0.0000   397.3221
               Δo L60    388.0765      388.4424 0.0105 0.0340 0.1060          146          415             0.0018         0.0000   445.1123
               Δo L61    363.2610      363.5513 0.0148 0.0422 0.1168          141          412             0.0018         0.0001   521.2959
           ΣΔo L57–61    363.9180      364.3429 0.0182 0.0433 0.1152          146          418             0.0017         0.0001   896.5998
```

### Do papers whose first authors share a name have more similar Δo?

No two papers in the 600 sample share a first author (0 pairs; in the whole cohort 176 first authors have ≥ 2 papers, 16 of them with a paper in the sample), so the nearest available test uses papers whose first author shares the gold surname-first token or the surname string. Null = random pairs from different author teams (20,000); p = share of 2,000 random pair-sets of the same size with mean cosine ≥ observed. Caveat: a shared surname token also means shared teacher-forced inputs/targets at that position, so similarity can come from the token itself rather than from stored author knowledge; the given-name row is a partial control (same name start, different surname token).

```
                                                pairs     vector  n_pairs  mean_cos  null_mean_cos    diff  p_perm_one_sided
                        same gold surname-first token ΣΔo L57–61      637    0.0006         0.0003  0.0004            0.3673
                        same gold surname-first token     Δo L57      637    0.0002         0.0003 -0.0001            0.5257
                        same gold surname-first token     Δo L61      637   -0.0005         0.0005 -0.0010            0.7971
                        same gold surname-first token         Δs      637    0.0023         0.0002  0.0021            0.1899
                   same first-author surname (string) ΣΔo L57–61      148    0.0033         0.0003  0.0030            0.0890
                   same first-author surname (string)     Δo L57      148   -0.0001         0.0003 -0.0004            0.5387
                   same first-author surname (string)     Δo L61      148    0.0020         0.0005  0.0015            0.2469
                   same first-author surname (string)         Δs      148    0.0122         0.0002  0.0120            0.0095
same first-author given-name start (confound control) ΣΔo L57–61     5133   -0.0000         0.0003 -0.0003            0.7996
same first-author given-name start (confound control)     Δo L57     5133    0.0003         0.0003 -0.0000            0.5232
same first-author given-name start (confound control)     Δo L61     5133   -0.0002         0.0005 -0.0007            0.9655
same first-author given-name start (confound control)         Δs     5133    0.0003         0.0002  0.0000            0.5062
```

## 3a. Recovery by name-token role (target papers, five-title mean, lp readout, ratio of sums)

R = Σ(lp_arm − lp_F)/Σ(lp_T − lp_F) over the tokens of that role group. First column = mean true-vs-false lp gap per paper summed over the group's tokens (where the true title helps). Groups with a small gap give unstable ratios.

```
                        role_group  Σ(lp_T − lp_F) per paper  G (p2)  M (p1)  M (p2)  M@57 (p1)  M@61 (p1)  S@56 (p1)  SM@56 (p1)
           A0 surname, first piece                     2.756   0.041   0.674   0.674      0.135      0.256      0.999       0.285
           A0 given name / initial                     1.166   0.141   0.844   0.843      0.265      0.290      1.001       0.316
                  A0 surname, rest                     5.054   0.011   0.795   0.795      0.207      0.328      0.999       0.267
                    A0 punctuation                     0.063  -0.023   0.944   0.969      0.771      0.609      1.045       0.426
other authors, surname first piece                     8.761   0.057   0.646   0.646      0.145      0.217      0.995       0.288
               other authors, rest                    15.164   0.044   0.777   0.778      0.227      0.322      0.998       0.306
        other authors, punctuation                     0.162   0.076   0.167   0.209      0.733      0.567      1.003      -0.363
```

Intervals:

```
                        role_group        arm      R     lo    hi  gap_T_minus_F_per_paper
           A0 surname, first piece  S@56 (p1)  0.999  0.994 1.003                    2.756
           A0 surname, first piece     M (p1)  0.674  0.627 0.722                    2.756
           A0 surname, first piece SM@56 (p1)  0.285  0.239 0.332                    2.756
           A0 surname, first piece  M@57 (p1)  0.135  0.101 0.168                    2.756
           A0 surname, first piece  M@61 (p1)  0.256  0.216 0.297                    2.756
           A0 surname, first piece     G (p2)  0.041  0.021 0.063                    2.756
           A0 surname, first piece     M (p2)  0.674  0.627 0.722                    2.756
           A0 given name / initial  S@56 (p1)  1.001  0.989 1.012                    1.166
           A0 given name / initial     M (p1)  0.844  0.785 0.904                    1.166
           A0 given name / initial SM@56 (p1)  0.316  0.245 0.388                    1.166
           A0 given name / initial  M@57 (p1)  0.265  0.217 0.318                    1.166
           A0 given name / initial  M@61 (p1)  0.290  0.230 0.351                    1.166
           A0 given name / initial     G (p2)  0.141  0.107 0.182                    1.166
           A0 given name / initial     M (p2)  0.843  0.784 0.903                    1.166
                  A0 surname, rest  S@56 (p1)  0.999  0.997 1.001                    5.054
                  A0 surname, rest     M (p1)  0.795  0.762 0.826                    5.054
                  A0 surname, rest SM@56 (p1)  0.267  0.233 0.303                    5.054
                  A0 surname, rest  M@57 (p1)  0.207  0.181 0.234                    5.054
                  A0 surname, rest  M@61 (p1)  0.328  0.293 0.362                    5.054
                  A0 surname, rest     G (p2)  0.011 -0.002 0.024                    5.055
                  A0 surname, rest     M (p2)  0.795  0.762 0.826                    5.055
                    A0 punctuation  S@56 (p1)  1.045  0.523 1.851                    0.063
                    A0 punctuation     M (p1)  0.944 -5.998 8.391                    0.063
                    A0 punctuation SM@56 (p1)  0.426 -9.228 7.992                    0.063
                    A0 punctuation  M@57 (p1)  0.771 -5.209 6.167                    0.063
                    A0 punctuation  M@61 (p1)  0.609 -7.805 7.481                    0.063
                    A0 punctuation     G (p2) -0.023 -1.124 1.269                    0.062
                    A0 punctuation     M (p2)  0.969 -5.260 7.471                    0.062
other authors, surname first piece  S@56 (p1)  0.995  0.989 1.000                    8.761
other authors, surname first piece     M (p1)  0.646  0.612 0.679                    8.761
other authors, surname first piece SM@56 (p1)  0.288  0.258 0.319                    8.761
other authors, surname first piece  M@57 (p1)  0.145  0.128 0.165                    8.761
other authors, surname first piece  M@61 (p1)  0.217  0.189 0.243                    8.761
other authors, surname first piece     G (p2)  0.057  0.037 0.078                    8.760
other authors, surname first piece     M (p2)  0.646  0.613 0.679                    8.760
               other authors, rest  S@56 (p1)  0.998  0.996 1.001                   15.164
               other authors, rest     M (p1)  0.777  0.751 0.801                   15.164
               other authors, rest SM@56 (p1)  0.306  0.276 0.338                   15.164
               other authors, rest  M@57 (p1)  0.227  0.209 0.244                   15.164
               other authors, rest  M@61 (p1)  0.322  0.298 0.345                   15.164
               other authors, rest     G (p2)  0.044  0.029 0.059                   15.158
               other authors, rest     M (p2)  0.778  0.752 0.801                   15.158
        other authors, punctuation  S@56 (p1)  1.003  0.687 1.390                    0.162
        other authors, punctuation     M (p1)  0.167 -5.599 4.030                    0.162
        other authors, punctuation SM@56 (p1) -0.363 -7.699 4.610                    0.162
        other authors, punctuation  M@57 (p1)  0.733 -2.154 3.726                    0.162
        other authors, punctuation  M@61 (p1)  0.567 -2.807 3.616                    0.162
        other authors, punctuation     G (p2)  0.076 -0.626 0.961                    0.162
        other authors, punctuation     M (p2)  0.209 -5.257 4.786                    0.162
```

## 3b. Probe-readable author information: in the arriving state ("key") or in what the late MLPs add ("answer")?

Probe = the H3 name-position ridge map (addendum 25 recipe: surname-first rows of the true runs, standardised X, α = tr(G)/d, target = L63 residual, projected through final-norm weight × lm_head rows of the 9,137 cohort name tokens), refit at L56 on 72 b2_npprobe shards, excluding the 600 sample papers (out-of-sample for these papers). Readout of a difference vector Δ: probe logit change Δ·q(t) for the gold surname-first token, centred over the name-token vocabulary; gold − mismatched = the same minus another paper's gold token. Caveat: the probe is fitted on L56 states; applying it to the MLP outputs added at L57–L61 assumes the same residual coordinates (descriptive only). 0 papers whose gold token is not in the vocabulary are excluded.

```
                                    vector   group  probe_gold_centred     lo     hi  gold_minus_mismatched  gm_lo  gm_hi  median_rank_of_gold_among_vocab   n
           Δs (state entering L57) — "key"  target              15.457  8.289 22.893                 23.615 17.124 30.051                           3428.0 300
           Δs (state entering L57) — "key" control              15.016  9.445 20.504                  9.547  5.154 13.995                           2823.0 300
ΣΔo L57–61 (added by late MLPs) — "answer"  target               7.812  3.748 12.053                 14.012  9.914 18.480                           3411.5 300
ΣΔo L57–61 (added by late MLPs) — "answer" control               4.939  1.143  8.583                  3.459  0.181  6.535                           3540.0 300
                                    Δo L57  target               1.193  0.213  2.223                  1.520  0.517  2.533                           3942.5 300
                                    Δo L57 control              -0.140 -1.027  0.812                  0.115 -0.921  1.184                           4326.0 300
                                    Δo L58  target               3.187  1.837  4.453                  3.198  1.508  4.894                           3268.5 300
                                    Δo L58 control               1.200  0.244  2.145                  0.576 -0.638  1.723                           4100.5 300
                                    Δo L59  target               0.496 -0.727  1.720                  1.510  0.172  2.905                           4050.0 300
                                    Δo L59 control               0.480 -0.661  1.567                  0.763 -0.597  1.997                           4455.5 300
                                    Δo L60  target               2.012  0.495  3.496                  3.233  1.747  4.835                           3959.5 300
                                    Δo L60 control               2.021  0.535  3.399                  1.200 -0.368  2.752                           3462.5 300
                                    Δo L61  target               0.924 -1.145  2.863                  4.551  2.492  6.697                           4292.0 300
                                    Δo L61 control               1.378 -0.726  3.251                  0.805 -0.991  2.450                           3811.5 300
```


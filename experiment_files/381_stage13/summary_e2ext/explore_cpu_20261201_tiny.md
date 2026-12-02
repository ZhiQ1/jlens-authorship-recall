# E2-ext follow-up — CPU explorations (EXPLORATORY, post hoc, not pre-registered)

Stored addendum 35 data only (no new forwards). 75 papers; Δ vectors at the first author's surname-first predicting position, five-title means unless stated. Intervals: author-team bootstrap 2,000 draws (a18b Boot). None of this changes any locked result or story wording.

## 1a. Is Δo carried by a few directions or spread out?

**What is possible:** only residual-space vectors were stored (Δo_j = o_T,j − o_F,j, 5,120 dims). The L57–L61 MLP hidden activations (25,600 units per layer) were NOT stored, so "how many MLP neurons" cannot be answered from stored data; that needs a forward pass that records the down_proj inputs (≈ 0.3 GPU-h). Reported instead: dimensionality across papers in residual space.

PR = participation ratio of the across-paper covariance (n = 75 papers; maximum possible = 74); topK = variance share of the top K PCs; shared_mean_share = ‖mean Δ‖² / mean ‖Δ‖² (1 = every paper the same vector, 0 = no common part).

```
               vector  PR_centred  PR_uncentred   top1   top5  top20  n_for_50pct  n_for_90pct  shared_mean_share  mean_pair_cos  mean_norm
Δs (L56 out = L57 in)     49.0311       49.4384 0.0403 0.1804 0.5343           19           50             0.0137        -0.0001   586.4990
               Δo L57     55.6976       56.2966 0.0317 0.1485 0.4752           22           53             0.0127        -0.0006   318.2630
               Δo L58     57.7012       58.3285 0.0318 0.1395 0.4597           23           55             0.0140         0.0007   354.1887
               Δo L59     57.7154       58.3890 0.0293 0.1394 0.4660           23           55             0.0126        -0.0004   387.2642
               Δo L60     57.3479       57.8992 0.0317 0.1445 0.4694           22           56             0.0136         0.0002   431.8436
               Δo L61     56.4866       57.0795 0.0347 0.1482 0.4792           22           56             0.0125        -0.0009   507.4279
           ΣΔo L57–61     58.4109       59.0899 0.0320 0.1372 0.4599           23           56             0.0130        -0.0002   867.8960
```

### Do papers whose first authors share a name have more similar Δo?

No two papers in the 600 sample share a first author (0 pairs; in the whole cohort 176 first authors have ≥ 2 papers, 16 of them with a paper in the sample), so the nearest available test uses papers whose first author shares the gold surname-first token or the surname string. Null = random pairs from different author teams (20,000); p = share of 2,000 random pair-sets of the same size with mean cosine ≥ observed. Caveat: a shared surname token also means shared teacher-forced inputs/targets at that position, so similarity can come from the token itself rather than from stored author knowledge; the given-name row is a partial control (same name start, different surname token).

```
                                                pairs     vector  n_pairs  mean_cos  null_mean_cos    diff  p_perm_one_sided
                        same gold surname-first token ΣΔo L57–61        5   -0.0174        -0.0002 -0.0172            0.9225
                        same gold surname-first token     Δo L57        5   -0.0041        -0.0004 -0.0037            0.6297
                        same gold surname-first token     Δo L61        5   -0.0226        -0.0006 -0.0220            0.9665
                        same gold surname-first token         Δs        5   -0.0238         0.0009 -0.0247            0.8631
                   same first-author surname (string) ΣΔo L57–61        2    0.0060        -0.0002  0.0062            0.3603
                   same first-author surname (string)     Δo L57        2   -0.0245        -0.0004 -0.0241            0.9340
                   same first-author surname (string)     Δo L61        2   -0.0040        -0.0006 -0.0034            0.5717
                   same first-author surname (string)         Δs        2   -0.0282         0.0009 -0.0291            0.8136
same first-author given-name start (confound control) ΣΔo L57–61       64   -0.0018        -0.0002 -0.0016            0.6722
same first-author given-name start (confound control)     Δo L57       64   -0.0084        -0.0004 -0.0080            0.9965
same first-author given-name start (confound control)     Δo L61       64   -0.0008        -0.0006 -0.0002            0.5212
same first-author given-name start (confound control)         Δs       64   -0.0016         0.0009 -0.0025            0.6367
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

Probe = the H3 name-position ridge map (addendum 25 recipe: surname-first rows of the true runs, standardised X, α = tr(G)/d, target = L63 residual, projected through final-norm weight × lm_head rows of the 9,137 cohort name tokens), refit at L56 on 4 b2_npprobe shards, excluding the 600 sample papers (out-of-sample for these papers). Readout of a difference vector Δ: probe logit change Δ·q(t) for the gold surname-first token, centred over the name-token vocabulary; gold − mismatched = the same minus another paper's gold token. Caveat: the probe is fitted on L56 states; applying it to the MLP outputs added at L57–L61 assumes the same residual coordinates (descriptive only). 0 papers whose gold token is not in the vocabulary are excluded.

```
                                    vector   group  probe_gold_centred      lo     hi  gold_minus_mismatched   gm_lo  gm_hi  median_rank_of_gold_among_vocab  n
           Δs (state entering L57) — "key"  target              16.306  -2.208 35.957                 20.146   5.220 37.225                           4514.0 36
           Δs (state entering L57) — "key" control              12.520   2.396 22.439                 16.910   3.479 30.216                           2851.0 39
ΣΔo L57–61 (added by late MLPs) — "answer"  target               3.545 -10.604 17.034                  6.340  -8.138 19.790                           3668.0 36
ΣΔo L57–61 (added by late MLPs) — "answer" control              -2.699 -12.171  6.428                  4.580  -5.488 14.762                           4377.0 39
                                    Δo L57  target               1.090  -2.374  4.635                  1.597  -2.598  5.947                           4670.5 36
                                    Δo L57 control              -4.440  -7.551 -1.538                 -2.876  -6.455  0.558                           5541.0 39
                                    Δo L58  target               5.681   1.129 10.185                  5.397   0.883  9.808                           1781.0 36
                                    Δo L58 control              -2.935  -6.661  1.402                 -2.190  -6.513  2.498                           6424.0 39
                                    Δo L59  target              -2.735  -7.090  2.312                  0.215  -4.508  4.952                           4957.0 36
                                    Δo L59 control               0.007  -3.553  3.781                  2.990  -1.460  7.789                           4654.0 39
                                    Δo L60  target               4.838  -1.018 10.375                  4.182  -2.953 10.536                           2468.5 36
                                    Δo L60 control               0.189  -4.208  4.310                  2.388  -2.844  7.568                           4780.0 39
                                    Δo L61  target              -5.329 -11.904  1.456                 -5.051 -13.119  2.212                           5628.5 36
                                    Δo L61 control               4.481   0.154  8.589                  4.267  -0.053  8.605                           3458.0 39
```


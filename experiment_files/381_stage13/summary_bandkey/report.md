# X2 — What key does band A (L52–56) hand to band B (L57–61)? — EXPLORATORY

Run 2026-12-04T04:52:35; rules `rules_written_before_data.md` sha256 8a2ba9cdae3d5c17… (verified); script sha256 d7b0d4486aa985bc…; author-team bootstrap 2000 (seed 47), 95 % percentile CIs, no multiplicity correction. Edit: L52–56 MLP outputs at PS of the true chain := donor run's values at its PS. R = Σ(X(donor) − X(false_0)) / Σ(X(true) − X(false_0)); X = band-B push (Σ L57–61 MLP DLA on the gold surname token, fixed true-run scale; primary), final gold logit (own scale), band-A direct push, late L62–63 push.

## Readings (rules K1–K4)

- K1 band A's key is meaning-based — beyond topic (meaning of THIS title, not just its field/topic)
- K2 band A already writes author-level information
- partial transfer (0.2–0.5, CI > 0): b600:tp6
- NOTE fict: R_A = +0.821 ≥ 0.5 — the donor's band-A write itself already pushes the gold token (key and content not separated)
- NOTE tp6: R_A = +0.565 ≥ 0.5 — the donor's band-A write itself already pushes the gold token (key and content not separated)
- NOTE sa: R_A = +0.986 ≥ 0.5 — the donor's band-A write itself already pushes the gold token (key and content not separated)
- NOTE tp: R_A = +0.585 ≥ 0.5 — the donor's band-A write itself already pushes the gold token (key and content not separated)

Precondition (gap Bp(true) − Bp(f0) CI > 0): b600 target (primary): +1.432 [+1.136, +1.739] ok=True; bsa guarded (primary): +2.965 [+2.283, +3.696] ok=True
R_B(fict) − R_B(tp6) = +0.280 [+0.154, +0.419];  R_B(sa) − R_B(tp) = +0.417 [+0.315, +0.530]

## Recovery table

| set | donor | n | R band-B push [CI] | R final gold logit [CI] | R band-A direct push [CI] | R late L62–63 [CI] |
|---|---|---|---|---|---|---|
| b600 target (primary) | self | 299 | +1.000 [+0.997, +1.003] | +1.002 [+0.998, +1.005] | +0.999 [+0.997, +1.002] | +1.002 [+0.992, +1.013] |
| b600 target (primary) | f0 | 299 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| b600 target (primary) | f1 | 299 | +0.036 [-0.112, +0.162] | +0.093 [-0.016, +0.201] | -0.022 [-0.238, +0.191] | -0.072 [-0.533, +0.202] |
| b600 target (primary) | fict | 288 | +0.714 [+0.626, +0.795] | +0.748 [+0.669, +0.825] | +0.821 [+0.709, +0.933] | +0.702 [+0.447, +0.912] |
| b600 target (primary) | tp6 | 299 | +0.433 [+0.291, +0.549] | +0.471 [+0.356, +0.571] | +0.565 [+0.414, +0.710] | +0.168 [-0.298, +0.438] |
| b600 control | self | 300 | +1.004 [+0.995, +1.014] | +1.000 [+0.987, +1.013] | +0.996 [+0.987, +1.002] | +0.953 [+0.474, +1.419] |
| b600 control | f0 | 300 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| b600 control | f1 | 300 | +0.103 [-0.423, +0.451] | -0.134 [-0.733, +0.245] | -0.057 [-0.633, +0.347] | -1.329 [-17.870, +14.833] |
| b600 control | fict | 285 | +0.570 [+0.267, +0.762] | +0.536 [+0.207, +0.774] | +0.740 [+0.394, +0.957] | -0.698 [-13.138, +14.832] |
| b600 control | tp6 | 300 | +0.268 [-0.193, +0.566] | +0.474 [+0.138, +0.784] | +0.602 [+0.226, +0.914] | +1.006 [-7.399, +8.959] |
| b600 all | self | 599 | +1.001 [+0.998, +1.004] | +1.001 [+0.998, +1.005] | +0.998 [+0.996, +1.001] | +0.996 [+0.983, +1.011] |
| b600 all | f0 | 599 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| b600 all | f1 | 599 | +0.052 [-0.099, +0.184] | +0.047 [-0.078, +0.160] | -0.032 [-0.239, +0.159] | -0.213 [-0.917, +0.146] |
| b600 all | fict | 573 | +0.680 [+0.591, +0.758] | +0.705 [+0.625, +0.786] | +0.799 [+0.692, +0.902] | +0.524 [+0.100, +0.774] |
| b600 all | tp6 | 599 | +0.394 [+0.251, +0.504] | +0.472 [+0.364, +0.571] | +0.575 [+0.435, +0.715] | +0.262 [-0.239, +0.573] |
| bsa guarded (primary) | self | 150 | +1.001 [+0.999, +1.004] | +1.000 [+0.998, +1.002] | +0.999 [+0.998, +1.001] | +1.000 [+0.985, +1.018] |
| bsa guarded (primary) | f0 | 150 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| bsa guarded (primary) | f1 | 150 | +0.142 [+0.026, +0.261] | +0.068 [-0.046, +0.175] | +0.079 [-0.083, +0.231] | -0.381 [-1.887, +0.082] |
| bsa guarded (primary) | sa | 150 | +0.934 [+0.879, +0.985] | +0.987 [+0.937, +1.039] | +0.986 [+0.949, +1.017] | +0.689 [-0.003, +0.931] |
| bsa guarded (primary) | tp | 150 | +0.517 [+0.406, +0.617] | +0.568 [+0.468, +0.664] | +0.585 [+0.447, +0.697] | +0.364 [-0.425, +0.750] |
| bsa guarded target | self | 81 | +1.000 [+0.997, +1.004] | +0.999 [+0.996, +1.002] | +0.999 [+0.996, +1.001] | +1.013 [+0.943, +1.109] |
| bsa guarded target | f0 | 81 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| bsa guarded target | f1 | 81 | +0.089 [-0.069, +0.241] | +0.014 [-0.144, +0.162] | +0.087 [-0.101, +0.270] | -0.754 [-9.494, +5.161] |
| bsa guarded target | sa | 81 | +0.933 [+0.820, +1.036] | +0.971 [+0.866, +1.068] | +0.950 [+0.834, +1.033] | +0.838 [-0.898, +2.138] |
| bsa guarded target | tp | 81 | +0.532 [+0.431, +0.628] | +0.557 [+0.449, +0.661] | +0.543 [+0.385, +0.670] | +0.432 [-2.289, +1.819] |
| bsa all | self | 355 | +1.000 [+0.999, +1.002] | +0.999 [+0.997, +1.001] | +1.000 [+0.998, +1.001] | +1.003 [+0.994, +1.013] |
| bsa all | f0 | 355 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| bsa all | f1 | 355 | +0.069 [-0.020, +0.159] | +0.010 [-0.085, +0.095] | -0.023 [-0.143, +0.078] | -0.125 [-0.589, +0.182] |
| bsa all | sa | 355 | +0.786 [+0.714, +0.853] | +0.896 [+0.838, +0.948] | +0.947 [+0.898, +0.987] | +0.750 [+0.469, +0.968] |
| bsa all | tp | 355 | +0.452 [+0.369, +0.534] | +0.515 [+0.428, +0.598] | +0.506 [+0.399, +0.598] | +0.393 [+0.022, +0.661] |

Gaps (true − f0): b600 target (primary): Bp +1.432 [+1.136, +1.739], GL +2.428 [+1.982, +2.882]; b600 control: Bp +0.443 [+0.247, +0.662], GL +0.606 [+0.356, +0.865]; b600 all: Bp +0.936 [+0.746, +1.135], GL +1.516 [+1.254, +1.798]; bsa guarded (primary): Bp +2.965 [+2.283, +3.696], GL +4.189 [+3.238, +5.186]; bsa guarded target: Bp +3.533 [+2.744, +4.398], GL +4.783 [+3.653, +5.905]; bsa all: Bp +2.197 [+1.828, +2.601], GL +3.264 [+2.702, +3.850]

## Checks (WARN only; numbers kept)

- {"b600": {"w1_share": 1.0, "w2_share": 1.0, "w3_share": 1.0, "w4_share": 0.824, "w6_share": 1.0, "n_files": 24, "n_papers": 599, "skipped": 1}, "bsa": {"w1_share": 1.0, "w2_share": 1.0, "w3_share": 1.0, "w4_share": 0.84, "w6_share": 1.0, "n_files": 15, "n_papers": 355, "skipped": 0}, "w5_parity_bandAB": {"n": 42, "share": 1.0}}
- thresholds: W1 self = true band-B push (≤ 0.25 + 0.02|v|, ≥ 0.99); W2 donor band-A DLA installed (≤ 1e-3 + 1e-3|v|, ≥ 0.99); W3 P0 unchanged (≤ 0.25, ≥ 0.99); W4 donor PS token and post-title tail = recipient (= 1); W5 parity with bandAB true / rpos@PS (≥ 0.95); W6 DLA sum ≈ gold logit (≥ 0.99).

Figure: `x2key_recovery.png`; table `x2key_recovery.csv`; verdict `x2key_verdict.json`.

## Caveats

- Exploratory, not a locked test; one prompt format; teacher forcing; edit at PS only (band-A writes at title / earlier positions untouched); MLP outputs only; DLA = direct effect on the gold logit, fixed scale; bsa recipients few, first-author identity rests on name strings; a same-author donor may itself be recognised; made-up titles may share rare words with the true title; R is a ratio of means.

## Post-data notes (added by hand after the analysis; not part of the rule-based readings)

- The rules file names summary_x2/ as its output folder. It was moved unchanged (sha unchanged) to summary_bandkey/ on 2026-12-03 21:56, before any GPU data, because summary_x2/ belongs to an unrelated 2026-11-05 analysis. Only the path changed.
- W4 WARN (full post-title tail equal on 0.82–0.84 of donor runs): for real-title donors, the token after the title can merge with the title's end (e.g. `."`). The last S−1 tail tokens match on 1.0 (CPU precheck `w4short_*`). This does not affect the PS edit.
- bsa guarded f1 R_B = +0.142 [+0.026, +0.261]: the CI excludes 0, but |R| < 0.2, so the "unstable baseline" rule does not fire. Treat ≈ 0.14 as the noise floor of a different-paper donor in that set.
- R_A (band-A direct gold push) is about as large as R_B for every donor (fict 0.82, sa 0.99, tp6 0.57, tp 0.59). So at PS the donor's band-A write already carries the surname token itself. These data cannot separate an abstract "key" that band B reads from band A simply writing gold content that band B amplifies.
- Gold-logit recovery follows band-B recovery (fict 0.75, sa 0.99, tp6 0.47, tp 0.57).
- Budget: trial 2.1 min + full run 8.2 min on 1 A100 ≈ 0.17 GPU-h.

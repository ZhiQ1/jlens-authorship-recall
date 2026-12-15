# jlens-authorship-recall — does Qwen3-32B "know" a paper's authors, and where does the answer get lost?

Large language models often recognise a scientific paper (they pick its true author list in a multiple-choice test) yet cannot write its authors when asked openly. This repository traces where that answer gets lost inside Qwen3-32B, using 9,108 papers, layer-wise readouts (logit lens and Jacobian lens), activation patching, attention knockout, component ablation and linear probes, with the main claims tested under locked pre-registrations.

Short answer: the model reads the title early (mainly L40–L50) but writes the author late (L57–L61), and recall fails at the very first token of the name — a gate that is the same for every paper, not a suppression of what the model recognises.

## The answer so far

- **Short answer:** the model *reads* the title early (mainly L40–L50) but *writes* the author late (L57–L61); the bottleneck is the late writing step, not reading.
- **Latest results (2026-12-03): the answer is lost at the first name token.**
  - *Locked (addendum 40):* the late MLPs write a title-specific push toward the surname (+2.2 logits) but none toward the first token (≈ 0, bounded within ±0.5).
  - *Locked (addendum 41):* recognition shows up at the surname step: recognised papers get a larger surname push than citation-matched unrecognised papers (+1.6 logits [Holm CI 0.98, 2.13]). The first-token step is silent for both groups.
  - *Locked (addendum 39):* once the surname is given, the title makes the first token easier to guess; surname-first answer formats do not help.
  - *Exploratory:* given the true first token, the true surname follows 17 % of the time (control 3 %); a two-stage relay (L52–56 prepare, L57–61 MLPs turn it into the surname) is general, not recognition-specific.
  - So: the model fails to say the name at a gate that is the same for every paper, not because recognition is suppressed.
- **Follow-ups (2026-12-04/06, exploratory — reading rules written before data, not pre-registered):**
  - the silence belongs to the first answer slot: even a surname placed first gets little push (+0.3 to +0.5 vs +1.5 when not first);
  - what L52–56 hand to L57–61 is a meaning-based, author-level *key*, not the surname itself (same-meaning made-up title 0.71, same-author paper 0.93, same-topic 0.5; removing the surname direction from that write leaves the later push intact);
  - searching the first token recovers about 4× more true first authors (1.8 % → 7.3 % among the best 5), still a minority;
  - both locked results replicate on Qwen3-14B (same model family, smaller effects).
- **Earlier results (2026-12-02):**
  - the late MLPs use the title's meaning as the key: a same-meaning made-up title gets about 74 % of the true title's contribution;
  - what they add carries author-level information: another paper by the same first author transfers clearly more than a same-topic paper.
- **Caveats:**
  - all results use teacher forcing and one prompt format; the first-token silence is mostly carried by initial-first names (given-first names do get a push there);
  - both maps from the state fit poorly;
  - "recognised" is defined by the model's own multiple-choice output.

Evidence strength is labelled throughout: *locked* = pre-registered confirmatory test; *exploratory* = reading rules fixed before data, not pre-registered.

## Current documents

| Item | Current version | Link |
|---|---|---|
| **Stage 1–13 deck (HTML, 218 slides; summary chapter organised by the model's internal mechanism; gap ① / ② on slides 160–165; first-token gate on slides 166–174; follow-ups on slides 175–180)** | **v81** (2026-12-06) | [claude.ai artifact](https://claude.ai/artifact/XcgK4YF2dYQxudWfhk8MsD) |
| Main PPT (pptx, 226 slides; same order as the HTML deck) | v23f (on the cluster; download page still carries v23c) | [download page](https://claude.ai/artifact/5Tdt1mQa8xnPiqQEKvjzta) |
| Main speaker script (218 pages, EN/ZH) | v76 (2026-12-06) | [script doc](https://claude.ai/artifact/RrbAADH9XQ8Pvi9cmoxa6S) · download page |
| Leader deck (69 slides) | v17q (2026-12-06) | [preview](https://claude.ai/artifact/JwGbLB7mxszqDu1cTPWQdx) · download page |
| Hypothesis → experiment → conclusion tree | updated 2026-12-06 (branch 6-G batch 14: follow-ups; 6-H gaps ① / ②) | [tree doc](https://claude.ai/artifact/TAHNtUL42juc24YN7bCYoh) |
| Latest locked pre-registrations | addenda 39 (surname-first formats), 40 (first-token vs surname write-out) and 41 (recognised vs citation-matched) + deviation notes D39-1, D40-1, D41-1; earlier addenda 35–38 (gaps ① / ②); addendum 34 locked, not yet run | `experiment_files/391_groups/config/` |

All links are private claude.ai artifacts; ask the owner for access.

## How this repository is organised

| Folder | What is in it |
|---|---|
| `experiment_files/` | results per stage: config (incl. locked pre-registrations) → samples → summaries / reports (raw arrays > 20 MB stay on the cluster) |
| `code/` | `scratch_scripts/` (stage scripts), `by_dir/<dir>/` (analysis, figure and deck builders), `stage_readmes/` |
| `docs/` | conclusion lists, number checks, figures used in this README |
| `manifests/` | what was synced when |
| `archive/` | superseded reports and old README versions (kept for reference) |
| `STAGES.md` | one table of every stage: data, method, dates |

Reading order for any experiment: **config → sample / controls → raw → summary → figures / reports**. Full map: [Directory map](#directory-map-where-to-find-the-evidence).

---
## One-Page Summary

**Question: Can a paper's title raise the readout score of the correct author?**

- Model: Qwen3-32B. We compare J-Lens, Vanilla, and Final-model outputs.
- Readout: Look at the Gold Token rank first, then separate the first token of a name from the continuation after the correct prefix.
- Controls: Hold the author candidates fixed and compare the true title against matched wrong titles; finally, validate on new papers.

**Strongest result: On the 200 new Stage 8 papers, the mean Title Advantage at L56 is +5.18 percentage points; the mean A−B difference is +4.98 percentage points, but it is sensitive to a small number of strongly positive pairs.**

**Stage 10 (all 9,108 papers, every author name token):** the paper-specific (true-title minus matched-false-title) signal is about zero from L24 to L48, builds up from about L50, rises fastest over L57–L61, and peaks at L61–L63. Target papers (recognised but not recalled) pull ahead of control papers only there: +0.207 to +0.231 log10(1/rank) within citation bins at L62/L63, with no middle-layer head start under any lens.

**Stages 11–13 in one paragraph.** Patching the tokens after the title recovers 0.82 of the true − false-title gap at L48 and all of it from L52 <sub>(Stage 11 E1, 593 + 593 papers; 361_stage11/summary/E1_recovery.csv)</sub>; blocking attention to the title from L52 on costs nothing <sub>(Stage 11 E2)</sub>. With all five false titles the knockout claim holds in target, control and all papers (S(L52) +0.022 / +0.042 / +0.028) <sub>(addendum 10 item 2; 381_stage13/reports/b1_x7f_report.md)</sub>. A linear probe at the last title token reads paper-specific name information from L24; scored on every name token (addendum 9), the surname first token gives +0.071 [0.058, 0.085] at L40, above the initial (+0.044) <sub>(381_stage13/reports/e4b_alltok.md)</sub>. Stage 13 finds paper attributes readable at the title early (M2) and a task-independent replacement effect (X1), but no paper-identity level above the L4 text level (M3, X5 retrieval), and X2 subspace patching moves only about 4% of the full replacement <sub>(381_stage13/reports/x2_report.md)</sub>. Overall: **H2 (paper identity) partly supported but not established; H3 (hidden author knowledge) supported on the same scale (addendum 17 item 2, locked confirmatory test).** The name-position probe (addendum 11) meets the pre-registered criterion for the surname first token at L40/L48, but the lens intervals also exclude 0 and the scales could not be compared, so H3 was first rated 'partly supported'. The locked same-scale test (2026-11-14) ranks probe and lens among the same 9,137 name tokens: probe(T−C) − J-lens(T−C) with both ranked among the same 9,137 name tokens: L40 +0.021 [0.008, 0.034], L48 +0.062 [0.041, 0.081], both intervals above 0 (4,654 papers, surname first token, team-cluster bootstrap, 2,000 draws); secondary (descriptive): probe − logit lens L40 +0.015 [−0.001, 0.030] (CI touches 0), L48 +0.031 [0.013, 0.048]. Note: the analysis job started 7 s before the lock, but its outputs were first written after the lock (14:20:05), so no full-sample number existed at lock time; 381_stage13/config/addendum17_lock_timing_note.md.

**Post-defence (2026-11-05/06).** Group comparisons fixed before the results (addenda 7, 8): on unwritten authors, recognised R0 papers beat unrecognised ones by +0.200 [0.188, 0.213] at the output <sub>(391_groups/primary.csv, P1)</sub>; the signal rises by +0.059 per multiple-choice order right <sub>(P3)</sub>; partial recall adds +0.061 for co-authors <sub>(P2-other)</sub>. A redo programme (addenda 10–13) re-runs the weak points with five false titles, all authors and all name tokens; see the plan document `docs/plan_master_queue_20261106.md` (to be copied in at the next sync).

**Latest (2026-11-20, exploratory).** Citation median split of the 1,186 Stage 11 papers (median 31; post hoc, not pre-registered): recovery R at L48 is slightly lower in the more-cited half (0.789 vs 0.865, high − low −0.076 [−0.104, −0.046]; L52 −0.018 [−0.029, −0.007]); target − control timing does not differ between halves (L48 −0.006 [−0.072, +0.065]); the J-lens middle-layer negativity is stronger in the more-cited half (L53 −0.073 [−0.138, −0.010]; full cohort, median 66: L48 −0.065 [−0.093, −0.038]). <sub>(381_stage13/summary_explore_citesplit_20261120/report.md; team-cluster bootstrap, 2,000 draws)</sub>

**Latest (2026-11-20).** **H2 fictitious titles (addendum 20, locked confirmatory test, 2026-11-20):** each of 1,127 papers of the Stage 11 sample (566 target, 561 control) got a fictitious title close in meaning to the real one that does not exist (median mpnet cosine 0.65 vs 0.09 for the false titles). In the target group (final L63) it recovers φ_T = 0.751 [0.723, 0.778] of the true − false-title gap; what only the real title gives is R̄_T = +0.106 [0.094, 0.118]. By the locked rule: **H2 partly supported — a real-paper component exists, but meaning similarity explains most of the signal** (not borderline; unchanged in all sensitivity analyses, φ_T 0.708–0.778). Control φ_C 0.770 [0.727, 0.814], R̄_C +0.050 [0.039, 0.061]; within-bin R_T − R_C +0.056 [0.039, 0.072]. Parity WARN (exact-rank share 0.55–0.66 < 0.75), numbers kept. <sub>(391_groups/summary_a20/a20_report.md; team-cluster bootstrap, 2,000 draws)</sub>

**Latest (2026-11-19).** Addendum 18b (shelf map; locked 2026-11-17, sha256 9104c351…; 600-paper subsample of the Stage 11 sample, 30 target + 30 control per citation bin, seed 1817; team-cluster bootstrap, 2,000 draws). Route: item 4 (L57–L61 mean ablation, locked criterion met; settled): the MLP loss exceeds the attention loss at every layer (+0.037 to +0.046 per layer; mean MLP − attention +0.040 [0.036, 0.045]; attention losses ≤ 0.0012; each MLP layer removes 11–14% of S) — the late layers are written by the MLPs. Item 6 (descriptive): the full MLP output at L52–L56 recovers 0.158–0.275 per layer, attention 0.055–0.146; the part aligned with the author-name output directions (512 dims) recovers only 0.022–0.042 (random 512 dims 0.014–0.023), most is orthogonal (0.132–0.229): the MLPs carry paper information, but not as ready-made author-name directions. Item 2 (windowed attention blocking): the locked rule is met in L44–47, L48–51 and L52–55, each time for the edge name ← title (+0.0063 [0.0046, 0.0079], +0.0112 [0.0084, 0.0138], +0.0071 [0.0050, 0.0091]; at most 3.4% of S); <!--A18B2-STEP2-START-->the first step-2 sensitivity run had a window-assignment bug and was rerun with the fix: the rule is met for the same edge in 7 of 11 overlapping windows (L42–L57; largest loss +0.0115 [0.0088, 0.0142], ≈ 3.5% of S)<!--A18B2-STEP2-END--> → met under the locked rule, <!--A18B2-VERDICT-START-->robust to window placement<!--A18B2-VERDICT-END-->, effects small (≤ 3.5% of S). Item 3 (per-cell patching, descriptive; hard checks a/b WARN): the name positions carry most of the arriving information (0.176 at L40 → 0.605 at L48 → 0.835 at L52 → 0.876 at L56), ":" arrives late (0.073 at L48 → 0.177 at L52), the year digit peaks at 0.081 (L46–47) and fades. Item 1 (readout map, exploratory): the locked rule is met in 15 of 54 readout × gold × position combinations at some layers, with small effects (+0.008 to +0.049) and no multiplicity correction → faint early traces, no clear earlier shelf. Item 5 (title words, descriptive): replacing content words with random tokens costs +0.374 [0.354, 0.394], with WordNet synonyms only +0.087 [0.072, 0.102] (difference −0.287 [−0.306, −0.269]) → meaning matters more than surface form (crude synonyms). GPU 13.2 h in total incl. the invalid first step-2 run (3.25 h) and its fixed rerun (2.0 h); each item ≤ 5 h, as locked. <sub>(381_stage13/summary_a18b_item{1..6}/, summary_a18b_item2_step2/; conclusions C29–C34)</sub>

**Latest (2026-11-17).** **F (exposure threshold; addendum 19, locked 2026-11-17, confirmatory analysis of already-seen data (post hoc lock)):** writing the authors needs about 275 times (exact 276) the exposure of recognising the paper: the 50% threshold is 40 citations [36, 44] for recognition and 11,038 [8,172, 15,607] for recall (≥ 1 correct author; logistic fit, 9,108 papers); ratio ρ = 276 [203, 390], entirely above 1 → confirmed. Secondary: the within-bin target − control grows with exposure (WLS slope +0.030 [+0.014, +0.044] per 10× median citations, 10 bins, 0–1,024 citations) → confirmed. Sensitivity (recognition excluding uncertain papers, n 7,046; descriptive): ρ 1,184 [851, 1,712]. Caveats: the point thresholds were seen on 2026-11-14 before the lock; single model; stratified bins, not population rates; the recall threshold lies near the top of the observed citation range (0.18% of papers above it), so 276× is an extrapolation-prone estimate <sub>(391_groups/summary_exposure_prereg19/report.md; job 11951874)</sub>. **C (neighbour confusion; exploratory, post hoc):** not supported — about half are not in the data, the same as the shuffled baseline (50.4% vs 50.5%); co-authors are only 4.0% (chance 1.3%); with full-name or rare-name keys the co-author target − control is ≈ 0 <sub>(391_groups/summary_fabricated_20261114/report.md)</sub>. **Addendum 18b** (shelf map, remaining items of the addendum-18 draft) locked 2026-11-17 (381_stage13/config/prereg_addendum18b.md, sha256 9104c351…); GPU items queued in cost order; the E1 + X6 layer fill (L41–L47, L49, L51) is already done.

**Latest (2026-11-15).** **E1 + X6 layer fill (addendum 18 item 3, locked confirmatory test, 2026-11-15):** the post-title swap was run at the previously missing layers L41–L47, L49, L51 (5 false titles, all 1,186 papers of the Stage 11 sample) and merged with the stored layers. 5-title mean recovery R: L40 0.302 [0.290, 0.315], L41 0.364, L42 0.380, L43 0.397, L44 0.435, L45 0.529 [0.512, 0.547], L46 0.539, L47 0.559, L48 0.821 [0.806, 0.835], L49 0.895, L50 0.929 [0.917, 0.941], L51 0.964, L52 0.995 [0.990, 1.001]. By the locked rule: a = L40, half-arrival L45, full-arrival L50; the steepest step is L47→L48, +0.262 [0.253, 0.272]. Hard checks all OK (stored layers reproduced exactly). The arrival range therefore reads "mainly L40–L50 (half-way by L45; the single biggest step is at L47→L48, +0.26 [0.253, 0.272])". **D (name chain; addendum 16, locked confirmatory test, final, 2026-11-15):** the effect exists, but the conclusion is a co-author network association, not paper-specific memory. A true co-author name raises the scores of the remaining true authors (G_A(1) +0.167 [0.147, 0.185], Holm-adjusted p = 0.0025), but the effect is hardly title-specific (title-specific G(1), true − false titles +0.012 [−0.001, +0.025], interval includes 0), recognised and unrecognised papers do not differ (A − B −0.019 [−0.045, +0.007]), and with the title deleted it is larger (+0.223 [0.201, 0.247]), so the co-author name partly stands in for the title. Within group A, the share of papers with at least one further correct author written rises from 1.5% (control first author given) to 11.8% (true first author given). Group B G(1) +0.186 [0.168, 0.204]; group C +0.124 [0.090, 0.156] (227 papers, low power). **B (output format; addendum 16, locked confirmatory test, final, 2026-11-15):** supported through F4 only: when the first initial is given, recognised papers write the first author's surname more often (+0.085 [0.047, 0.124] over group B, Holm p = 0.0025); list or surname-only formats do not help significantly. Premise: the initial is given in the prompt, so this is help after the first step, not the model finding it alone. Secondary: F4 Δ_A +0.103 [0.078, 0.129]; F2 (surnames only) DiD +0.032 (Holm CI −0.012, 0.076), Holm p 0.237; F1 (surname-first list) +0.022 (−0.012, 0.055), Holm p 0.328; neither F1 nor F2 DiD is significant; F3 (first author's surname only) −0.007 (Holm p 0.443); no format raised fabrication (F1 has many empty answers). (391_groups/summary_a16_20261115/report.md §1, §3, §4; holm.csv, b_main.csv, b_rates.csv, b_fab.csv; B all 30 shards, 1,500 papers (A 600, B 600, C 300); the +0.085 and F1–F3 intervals are Holm-adjusted.) Exploratory R0 check (all 1,200 R0 papers, groups A + B, our Stage 10 plain prompt F0): ≥ 1 correct full name 2.25% [1.4%, 3.1%] (A 4.0%, B 0.5%; chance 0.25%); surname also allowed 5.6% (391_groups/summary_a16_20261115/report.md §10, r0.csv). C24 (undecided (exploratory); addendum 15, 2-11b; confidence check post hoc): after a name is written, middle-layer states separate real from fabricated names (probe AUROC 0.72–0.78, L16–L56); most of this is explained by the model's own output confidence (baseline AUROC 0.711). A residual of +0.05–0.06 beyond confidence appears only at L40–L52 (L48: +0.062 [0.025, 0.100]); the residual aligns with the transport zone (where the title information reaches the name positions). Post hoc, exploratory — the confidence check was not pre-registered. History (addendum-15 pre-registered verdict, 2026-11-12): on the written name tokens (name-token mean) the probe beats both the position and the name-string baselines at all seven layers L16–L56 (e.g. L48 AUROC 0.782 [0.754, 0.812], probe − position +0.151 [0.111, 0.190], probe − string +0.234 [0.186, 0.284]; shuffled labels 0.455–0.510); positions before the name is written do not (secondary, AUROC not above the position baseline). Confidence check (2026-11-15, post hoc): the regenerated text is identical to the stored text (6,841 / 6,841 papers, 226,158 tokens); replay vs generation-time name mean log-prob median |Δ| 0.0129 (> 0.01), so generation-time confidence is used. Confidence baseline (fit of name mean log-prob, first-token log-prob, −entropy) 0.711 [0.678, 0.740] (518 target papers, 3,388 pairs); mean log-prob alone 0.698 [0.666, 0.728]; combined (position + name features + fame) 0.636 [0.603, 0.669]; combined + confidence 0.721 [0.689, 0.751]. Probe − (combined + confidence): L16 +0.002 [−0.034, 0.044], L24 +0.019 [−0.013, 0.059], L32 +0.015 [−0.018, 0.052], L40 +0.059 [0.025, 0.094], L48 +0.062 [0.025, 0.100], L52 +0.050 [0.018, 0.084], L56 +0.015 [−0.018, 0.049]; no layer where a confidence baseline is above the probe; probe − combined L48 +0.146 [0.108, 0.185] (unchanged) <sub>(381_stage13/summary_c24_optB_20261114/report.md)</sub>. Premises: chat-template generation, not the raw prompt of the other experiments; labels by rule matching (matcher v3b); control group descriptive only (51 true names); post-hoc fame baseline (exploratory): fame alone 0.548 [0.519, 0.576], probe − (position + string + fame) still > 0 at every layer (L16 +0.045 [0.008, 0.081] … L48 +0.104 [0.067, 0.139]; 2026-11-14 correction: excluding the paper itself from the name-feature frequency, name features 0.530 [0.499, 0.563], combined 0.636 [0.603, 0.669], probe − combined L16 +0.087 [0.048, 0.128] … L48 +0.146 [0.108, 0.185], still > 0 at every layer); the residual's relation to the transport zone is an observation, not a test. Addendum 15 does not state a relation to H3; it is not evidence for H3 (relation not pre-registered, discussion only) <sub>(b2_gennames_b_report.md; b2_gennames_b_robust_posthoc.md)</sub>. Patchscope (2-7, 2-9; descriptive only): from the name-position source the first author is ≈ 0 at L8–L16, +0.006 [0.004, 0.008] at L40, +0.014 [0.011, 0.017] at L48 (title source +0.068 [0.056, 0.080] at L40); the ":" source is ≈ 0 up to L40, +0.012 [0.009, 0.015] at L48; x4tok title source, surname first token peaks at L40 +0.124 [0.099, 0.148] (pre-registered to report, no decision rule; recognition target − control and the name_all x4tok block exploratory); not used for H3 <sub>(b2_ps_report.md)</sub>.

**Latest (2026-11-09).** Name-position probe (addendum 11 A): By the addendum-11 pre-registered criterion, the surname first token meets H3 at L40/L48 (name-position probe, per-donor exclusion; probe L40 +0.069 [0.064, 0.074], L48 +0.103 [0.097, 0.110]; target − control L40 +0.031 [0.019, 0.044], L48 +0.053 [0.038, 0.067]); post-hoc check: the lens intervals also exclude 0 (logit L40 +0.010 [0.005, 0.014]; J-lens L40 +0.048 [0.042, 0.054]) and the two scales differ and cannot be compared in size, so H3 was downgraded to 'partly supported'; from 2026-11-14 it is supported on the same scale (addendum 17 item 2, locked confirmatory test) (L40 +0.021 [0.008, 0.034], L48 +0.062 [0.041, 0.081]). Given-name and surname continuation tokens do not meet the criterion at L40 against the J-lens. For initials the control row (+0.020 [0.015, 0.026]) is about half the signal (+0.045 [0.039, 0.051]): about half of it is not paper-specific <sub>(b2_np_report_v2.md)</sub>.

**Latest (2026-11-08, report v30).** P1 / P2 with five false titles: Addendum 10 line 27 makes the five-title mean primary; the published false_0 numbers stand beside it. Every mean5 − false_0 interval includes 0, so the published conclusions stand: P1 all positions L48 +0.821 [0.807, 0.835] (false_0 0.825), L52 +0.995 [0.990, 1.001] (0.996); name positions only L52 +0.841 [0.827, 0.856] (0.847); attention L48 +0.237 [0.229, 0.246] (0.231) (this matches the L47→L48 step in size; a match, not a test); MLP L52 +0.181 [0.174, 0.188] (0.178), L56 +0.226 [0.217, 0.236] (0.224); p9: 694–711 papers per false title, different sets, unweighted; ':' numerator B/A 0.72–0.87 with five titles (false_0 0.78–0.99) <sub>(b1_p12f_report.md)</sub>. Groups C / D completed: C has 462 papers with unwritten authors; within citation bins against A (6 bins, C 258 / A 323 papers) E1 recovery L48 −0.037 [−0.080, +0.009], L52 +0.007 [−0.009, +0.024] (L56 −0.007 [−0.014, −0.001], a tiny single-layer difference, not interpreted); E2 knockout CIs at L32–L52 all include 0; C has the larger true − false gap (denominator C 0.559, A 0.407; within bin C − A +0.075 [+0.024, +0.130]) → larger signal, same timing as A. D (33 papers) descriptive only <sub>(b2_cd_report.md)</sub>. Stage 8 holds with three premises: W scores only the first author’s first token (129 of 200 papers, 64.5%, are initials); deviation D13-1 (the addendum-13 rule triggered at L56 only, RQ2 +0.064 [−0.032, +0.163]; the GPU re-run of W was not done; on the locked 7-layer endpoint, approximated without L16, RQ2 +0.046 [+0.007, +0.088]); U28 (L56 became the primary endpoint at 21:14 on 10-18; by whom and why is unknown). In X4, the recognised − control difference (test set L8 +0.023 [−0.001, +0.048], not significant) is no longer counted as H2 evidence (text-only BERT baseline +0.088 not weaker than Qwen L8 +0.018). Added 2026-11-08 (v30): Stage 10 samples L24–L40 every 8th layer (no L25–L31, L33–L39) with no plan to fill them (L41–L47, L49 filled by 3-1 on 2026-11-12: logit target − control within ±0.005 there, J-lens negative through L55, about 0 at L56, no middle-layer lead; L0–L23 running; E1/X6 swap L41–L47, L49, L51 filled by addendum 18 item 3 on 2026-11-15; L25–L31, L33–L39 still not measured) — three descriptive claims fall in the gap (X4 year first readable at L40, true onset in L33–L40; Jacobian lens ahead of logit from L40; X4 first-author peak at L40); the parity tolerance 0.25 → 0.5 was used (the Stage 10 main round, max 0.367, passes only at 0.5; post-hoc change, kept listed; With the original 0.25, 10 of the 25 lens × layer pairs of the Stage 10 main-round parity check (12 contexts, 52 token positions) exceeded 0.25, max 0.367 (parity_before_tol05_amendment.json); in 3-3, 99.81% of 23,280 rows (7 papers) were within 0.25. This size matches the bf16 rounding that changes with forward length found in 3-3 (up to about 0.46), but the tolerance was relaxed to 0.5 after seeing the data, a post-hoc change.); interventions use 1,186 of 9,108 papers; denominator effects (C 0.559 vs A 0.407; colon numerator B/A 0.72–0.87 vs 0.78–0.99); M5 part B and the E4b X1-controls pipeline use false_0 only, no plan (M2 has since been redone with five false titles: five-title mean primary, false_0 beside; the title-reuse / donor-in-training-fold exclusion is 0 rows for every title; about 7,240–7,370 rows per title have the donor paper as a target row in a training fold, showing another paper’s title and labels with only the year after the colon, not treated as leakage); number checker: 680 registered claims / 4,307 occurrences all consistent, the v30 numbers are registered in the strict checker (claims_defs_v9); about 1,024 conclusion-like numbers are not registered (count from 2026-11-07).

This does not support claims of full author-identity recovery, causal Recall, or J-Lens outperforming Vanilla. For completeness and exclusions, see [ARCHIVE_NOTES.md](ARCHIVE_NOTES.md). This file references images in `docs/assets/`; the two must be kept together in the archive root.

## Stage Overview: Data, Method, Dates

```mermaid
flowchart LR
  LB["Labels (2026-10-15)<br/>9,108 papers · recall + recognition<br/>A/B/C/D = 6,841 papers"]
  subgraph T1["Where does the score come from?"]
    S4["Stage 4<br/>20 papers<br/>1st token at ':'"] --> S6["Stage 6<br/>50 papers · 227 authors<br/>all name tokens"] --> S71["Stage 7.1<br/>CPU split of Stage 6<br/>first vs continuation"]
  end
  subgraph T2["Does it depend on the title?"]
    S5["Stage 5<br/>50 papers · 20 A/B pairs<br/>2 titles x 2 authors"] --> S72["Stage 7.2<br/>50 papers x 100 false names"] --> S73["Stage 7.3<br/>50 papers x 20 wrong titles"]
  end
  subgraph T3["Consistent? Generalises?"]
    S74["Stage 7.4<br/>CPU, same 50 papers<br/>cross-stage, J-V"] --> S8["Stage 8<br/>200 NEW papers · 100 pairs<br/>pre-registered L56"]
  end
  subgraph T4["Full cohort: at which layer, and how?"]
    S10["Stage 10<br/>9,108 papers · 149,999 tokens<br/>7 title conditions · 5 readouts"] --> S11["Stage 11<br/>1,186 papers: patching / knockout<br/>9,108: title position, author chain"]
  end
  LB --> S4 & S5
  S73 --> S74
  S8 --> S10
```

| Stage | Question | Data size | Method | Readout, layers | Dates |
|---|---|---|---|---|---|
| Labels | Which papers does the model recall / recognise? | 9,108 papers (A/B/C/D = 6,841) | Open answer + 4-option multiple choice in 4 orders | Model output | label package 2026-10-15 |
| 4 | Is the mean pulled up by a few papers? | Benchmark20: 20 papers | First-listed author's first token at ":"; per-paper contribution | Public J-Lens, L16–62 | 2026-10-15 |
| 5 | Does the score depend on title–author correspondence? | Pilot50 (A20/B20/C7/D3), 20 A/B pairs | 2 titles × 2 authors crossed; gold vs false first token from the same logits | Public J-Lens, L16–62 | 2026-10-15 |
| 6 | Full-name readout trajectories by group | Pilot50, 227 paper-author instances | Every name token of every author, teacher forcing; JMRR | Public J-Lens + Vanilla, L16–62 (+ Final) | 2026-10-15 |
| 7.1 | First token vs continuation | Stage 6 rows (14,580), 20 pairs | CPU re-analysis of Stage 6 | as Stage 6 | 2026-10-15 |
| 7.2 | Gold vs many false names | Pilot50 × 100 real false names (50 matched + 50 random) | First-token Gold Win Rate | Public J-Lens + Vanilla, L16–62 | 2026-10-15 |
| 7.3 | Gold advantage after a wrong-title background | Pilot50 × 20 metadata-matched wrong titles | Title Advantage = true − mean wrong-title win rate | Public J-Lens + Vanilla, L16–62 | 2026-10-15 (score 2026-10-21) |
| 7.4 | Consistency across stages; J-Lens increment | same 50 papers | CPU correlations, J−V | — | 2026-10-15 |
| 8 | Does it hold on new papers? | 200 new papers, 100 A/B pairs (Low/Mid/High 25/50/25) | Frozen candidates and titles; L56 pre-specified; 8B controls, 8C scores, 8D analysis | Public J-Lens + Vanilla, L16–62 | 8A 2026-10-15, 8B–D 2026-10-20 |
| 9 | New lens fits (Fit A/B 100/100, Holdout100) | 200 fitting texts + 100 holdout | Jacobian lens fitting | — | 10-18 → 10-22, archived separately |
| **10** | **At which layer does the model hold a paper's authors? (full cohort)** | **9,108 papers, 33,811 authors, 149,999 name tokens** | **Every name token, each author alone; 7 title conditions (true, 5 matched false, none); target vs control (`group_tight`) within citation bins** | **Vanilla, public / Self100 / Fit A J-Lens, Final; L24–62 (+ L50–61 for public and Vanilla)** | **frozen 2026-10-23, GPU 10-24 → 10-26, analyses 10-26** |
| **11** | **Is the information formed late, or present at the title earlier and moved late?** | **1,186 papers (593 target / 593 control) for patching and knockout; 9,108 for title position and author chain** | **Activation patching (tail / last title token), attention knockout (all later / name positions), lens + ridge probe at the last title token, author chain** | **Final output; Vanilla + public J-Lens L16–62 at the title position** | **frozen 2026-10-26, GPU 2026-10-27, done 2026-10-27** |

Stage 4–8A dates are as given by the experiment lead (2026-10-15).

![What each stage measures](docs/assets/measurement_positions.png)

## Start Here

**Stage overview table (Stages 4–12: question, status and date, code, results, main conclusion, git commit): [`STAGES.md`](STAGES.md).** Finished stages are tagged `stage10-done`, `stage11-done`.

| Your task | Reading path |
|---|---|
| Understand the study | Summary → Concepts → Research thread → Stage 8 results |
| Check the evidence | Stage cards → corresponding Report/CSV → Config/Raw |
| Take over the runs | Directory map → CPU exercise → ARCHIVE_NOTES and the actual CLI |

## Concepts at a Glance

- **J-Lens (Jacobian Lens)**: This project uses a Jacobian mapping estimated from generic text to read the internal representation at a given source layer toward the target-layer representation space, then applies the output readout to obtain vocabulary scores. The input is the model's intermediate representation; the output is Token scores/ranks, not a label for "whether the knowledge exists." The exact normalization and mapping operation are defined by the implementation and configuration used in this package.
- **Vanilla**: No Jacobian mapping; the intermediate representation is converted to Token scores directly through the baseline readout path.
- **Layers**: L16/24/32/40/48/56/62 are the source layers; L63 is the Final layer, listed separately as the Reference, and the seven-layer Integrated score does not include it.
- **Gold / False**: The true author candidate / a wrong author candidate. In the later stages the comparison is mainly on the first token of the first author.
- **Wrong-title / Shuffled**: Pre-selected, metadata-matched replacement titles (the "Shuffled" in the reports is this kind of control) [TO VERIFY: the statement "not a word-level shuffle"]; not a naturally exchangeable randomization sample.
- **Recognition**: The behavioral result of identifying the author team from the options. **R0** means m=0, no matched author; **R1** means m>0, a partial match.

| Behavior group | Recognition | Recall | Current cohort N |
|---|---|---|---:|
| A | Pass | R0 | 4110 |
| B | Fail | R0 | 2186 |
| C | Pass | R1 | 511 |
| D | Fail | R1 | 34 |

**Shared settings:** Qwen3-32B BF16; model revision `9216db5781bf21249d130ec9da846c4624c16137`; source layers L16/24/32/40/48/56/62. For specific parameters, use each Stage's frozen config.

**Samples:** 6,841 papers in total; the source labels cover 9,108 papers. Pilot50 = A20/B20/C7/D3 (20 A/B pairs); Stage 8 = 200 new papers (Pilot50 excluded), 100 A/B pairs, with Low/Middle/High being 25/50/25 pairs. HR2 follows the definition in the label package and must not be interpreted by yourself as author Recall Accuracy. The current work did not create a new Build/Tune/Test split; the earlier matched splits belong to the historical plan.

**Three different A/B labelings — do not mix them: behavior A/B is the Recognition grouping; historical Lens A/B is the 50/50 fitting texts; Stage 9 Fit A/B is the new 100/100 fitting texts.**

**Stage 10–11 use the label package's `group_tight` instead of A/B/C/D:** target = cannot write the authors (R0/R1) but picks the true list in 4 of 4 orders with mean true-option probability ≥ 0.5 (4,621 papers); control = R0/R1 and at most 1 of 4 (2,220); guard = R2 (214); excluded = the rest (2,053). Target/control therefore pool R0 and R1 and use the tightened pass rule; they are not the same papers as behavior A/B.

| Metric | How it is computed / what it measures |
|---|---|
| RR | 1 / the Gold Token's rank in the full vocabulary |
| Full-name JMRR | Average over tokens within an author, then over authors within a paper; later tokens are given the correct prefix |
| Gold Win Rate | Gold first token beats a False record = 1, tie = .5, loss = 0, then averaged |
| Title Advantage | True-title Win Rate − mean of the 20 Wrong-title Win Rates |
| A−B | Effect difference within a matched paper pair |
| J−V | J-Lens effect minus Vanilla effect on the same paper under the same conditions |
| log10(1/rank) (Stage 10–11) | Per name token: 0 = rank 1, −1 = rank 10, minimum −5.18; averaged over a paper's tokens, then over papers |
| Title-specific signal (Stage 10–11) | Per paper: true-title score − mean over 5 metadata-matched false titles (same tokens, so name guessability cancels) |
| Target − control (Stage 10–11) | Difference pooled within citation bins (bins with ≥ 30 papers in both groups), weights n_t·n_c/(n_t+n_c) |

## Research Thread

**Where does the score come from?** Stage 4 → Stage 6 → Stage 7.1.  
**Does it depend on the correct title?** Stage 5 → Stage 7.2 → Stage 7.3.  
**Is it consistent, and does it generalize?** Stage 7.4 → Stage 8.  
**At which layer is the paper's author information formed, on the full cohort?** Stage 10 → Stage 11.  
Fidelity, provenance audit, and the historical Split-half run through all three lines.

### Stage 4 · Is the mean pulled up by a few papers?
- Approach: Benchmark20; examine the distribution across papers and each paper's contribution.
- Key numbers: L56 first-listed first-token RR mean .007040 (median .000920); a single paper contributes 71.03%.
- Judgment: The mean alone does not show broad accessibility; move on to author coverage and name position.

### Stage 5 · Does the score depend on the title–author correspondence?
- Approach: Two titles × two authors, crossed; Q's author and Q's title must come from the same source.
- Key numbers: L56 pooled logit contrast +1.16679; the Integrated A−B interval crosses zero.
- Judgment: Title sensitivity exists, but a single False/Title reference is still too narrow.

### Stage 6 → 7.1 · Does the advantage arise before the name starts, or after a prefix is given?
- Approach: 50 papers, 227 paper-author instances; reuse the per-token scores and split them into First / Continuation.
- Key numbers: A−B: First +.00137 (CI crosses zero); Continuation +.02064 (nominal CI is positive). [TO VERIFY: the archived report does not state the layer or aggregation; check whether this is Integrated]
- Judgment: The difference is concentrated in conditional continuation; the role of the prefix is not causally isolated.

### Stage 7.2 → 7.3 · Does the Gold advantage remain after subtracting the wrong-title background?
- Approach: 100 False names per paper; fixed candidates, plus 20 Wrong titles per paper.
- Key numbers: the 100 names average 45.76 distinct first tokens; Pilot50 L56 Title Advantage +.093435.
- Judgment: The pooled title effect is retained, while the Integrated A−B remains uncertain; a candidate's first token is not a full identity.

### Stage 7.4 · Are the methods consistent, and does J-Lens provide additional information?
- Approach: Cross-stage correlation on the same 50 papers, and a same-paper J−V comparison.
- Key numbers: L56 Pearson .445; Integrated J−V +.00221, CI crosses zero.
- Judgment: Moderate measurement consistency; independent replication and a J-Lens increment are not established.

### Stage 8 · Does the signal hold on new papers?
- Approach: Exclude Pilot50; freeze 200 papers / 100 pairs, the candidates, and the titles; L56 is the headline layer (the frozen `analysis_plan.json` lists the 7-layer integrated endpoint as primary and L56 as a secondary, pilot-selected layer; see the note below).
- Key numbers: RQ1 +5.18 pp; RQ2 +4.98 pp.
- Judgment: The new targets retain the mean title effect; read the group difference together with the influence analysis.

**Frozen primary endpoint vs. L56 (please read).** The Stage 8A freeze (`config/analysis_plan.json`) defines the primary endpoint as the paper-level mean over the seven fixed layers; L56 is listed there as a secondary, pilot-selected layer. `351_stage8_PROTOCOL.md` and the 8D report later call L56 the predeclared main layer, but that document is not part of the hashed 8A manifest. Both are therefore reported (J-Lens, paired by paper/pair, 95% percentile bootstrap, 10,000 resamples; `351_stage8D_supplement.py`, outputs in `experiment_files/351_stage8/stage8D_supplement/`):

| Endpoint | Estimate (pp) | 95% CI (pp) |
|---|---:|---|
| 7-layer integrated Title Advantage (frozen primary), 200 papers | +2.33 | [+1.50, +3.19] |
| 7-layer integrated matched A−B (frozen primary), 100 pairs | +2.41 | [+0.91, +4.00] |
| L56 Title Advantage (secondary), 200 papers | +5.18 | [+2.93, +7.48] |
| L56 matched A−B (secondary), 100 pairs | +4.98 | [+0.32, +9.91] |
| 7-layer integrated J-Lens − Vanilla | −0.02 | [−0.69, +0.64] |

The direction agrees across endpoints, but the integrated effect is about half the L56 effect. Holm adjustment and leave-one-pair-out, listed in the frozen plan, were run on 2026-10-30 (scripts and outputs on the cluster: `~/jlens_work/08_stage8/recompute_2026-10-30/`, `/scratch/zhang.zhiqi2/jlens/351_stage8/recompute_2026-10-30/`): of the seven per-layer A−B comparisons only L62 survives Holm (p_Holm = 0.029; L48 0.17, L56 0.19; bootstrap two-sided p, B = 100,000); dropping one pair at a time, integrated A−B stays between +2.14 and +2.61 with every CI above 0, while L56 A−B stays between +4.18 and +5.50 but its CI crosses 0 in 14 of 100 drops. Who changed the main endpoint to L56, and why, is not documented and is being checked.

### Stage 10 · Layer-wise readout of every author name, all 9,108 papers
- Approach: each author scored alone after "Authors:", every name token (33,811 authors, 149,999 tokens) under teacher forcing; readouts Vanilla (logit lens), three J-Lenses (public, Self100, Fit A) and Final at L24/32/40/48/56/62 (+ L50–55, L57–61 for public and Vanilla); 7 title conditions (true, 5 matched false titles, title deleted); groups from `group_tight`.
- Key numbers: title-specific signal ≤ 0.05 at L24–L48 in both groups; target − control (title-specific, within bin) Vanilla +0.007 [0.001, 0.014] at L50, +0.065 at L56, +0.229 at L62, Final +0.207 [0.195, 0.220]; the signal sits on the surname for initial-first names and equally on given name and surname for given-name-first names; it rises monotonically with citations (Spearman ρ = 0.451). J-Lenses read more name information than Vanilla in middle layers (+0.007 to +0.030 title-specific) but it is not larger for target papers.
- Judgment: paper-specific author knowledge is assembled late and gradually; recognised-but-not-recalled papers have no middle-layer head start. Correlational only. The parity tolerance was raised from 0.25 to 0.5 max |Δlogit| after seeing bf16-level differences (recorded in `config/analysis_plan.json`).

### Stage 11 · Causal and context follow-ups (completed 2026-10-27)
- Approach: on 593 target + 593 control papers balanced within citation bins: E1 activation patching (true → false-title residual at the tokens after the title, one layer at a time), E2 attention knockout of the title tokens from layer l on; on all papers: E3 author-chain scoring ("Authors: A1, A2, …", paired with the Stage 10 isolated scores). Amendment 1 (2026-10-27) asks whether the author is already present at the TITLE position before ~L56 and only moved to the name positions later (subject enrichment → attribute extraction): E1t patches only the last title token, E2n blocks only the name positions from the title, E4 reads the logit / public J-Lens and a ridge probe at the last title token (all 9,108 papers, true vs 5 false titles).
- Key numbers (share of the true − false-title gap at the output):
  - Patching the tokens after the title: 0.08 at L24, 0.29 at L40, 0.83 at L48, 1.00 from L52.
  - Patching only the last title token: about 0.12, and 0 from L56.
  - Blocking attention to the title from layer l: loss 0.83 (L0), 0.37 (L32), 0.14 (L40), 0.06 (L48), 0 from L52.
  - Blocking only ":" and the names: ≤ 0.15.
  - At the last title token: lenses about 0.01–0.03; ridge probe +0.04 to +0.08, target − control +0.02 to +0.04.
  - Author chain: later authors +0.17 to +0.23 easier, while their title-specific signal shrinks.
- Judgment: the paper information is read from the title and moved into the post-title tokens in L24–L50, about ten layers before it is lens-readable at the names. It does not sit on the title token in a lens-readable form. Target and control share the timing; target carries about 2× the signal. The GPU smoke WARN (batched bf16 rounding) does not affect this.

### Stage 12 · Single positions, attention vs MLP, name priors, author-prompt lens
- Key numbers: the colon alone carries at most 0.17 of the gap at L52, all name positions 0.85 <sub>(371_stage12/summary/P1_patch_pos.csv)</sub>; attention at L48 +0.23, MLP at L52–L56 +0.18 to +0.22 <sub>(P2_patch_comp.csv)</sub>; a pure name prior gives target − control +0.047 vs +0.247 with the true title <sub>(371_stage12/reports/stage12_report.md)</sub>.

- Route, tested further by addendum 18b (600 papers): attention reads the title in at L48; the L52–L56 MLPs carry paper information mostly outside the author-name output directions (item 6, descriptive); the L57–L61 MLPs write the names (item 4, locked criterion met, settled: MLP − attention +0.040 [0.036, 0.045]); cutting the edge name ← title alone costs at most 3.4% of the signal in the main run, robust to window placement (item 2; fixed step-2 sensitivity). See Latest (2026-11-19).

### Stage 13 · What do the middle layers hold?
- M2: year, citations and field are readable at the last title token from L16 <sub>(381_stage13/reports/m2_teamci.md)</sub>. M3 / X5: no layer above the L4 text level. X1: replacement effect independent of the question (R 0.99 at L24, 0.92 at L40) <sub>(x1_report.md)</sub>. X3: paraphrase meaning beyond wording at L28–L40, not separable from paper identity. X4: first author decodable at L8 but possibly explained by the title text. X2: H3 passes by rule, H2 not supported, but the author subspace hardly decodes authors (held-out R² ≤ 0.003) <sub>(x2_report.md)</sub>.

### Redo programme (addenda 10–13, 2026-11-05/06)
- Done: X7 with five false titles; all-token probe (addendum 9); CPU items C-1 to C-5 (Stage 7.1 with a title contrast: holds at the output and L62, public J-lens 6-layer mean not significant <sub>(c13_C1.md)</sub>; Stage 8 CPU proxy: RQ1 +0.130, RQ2 +0.054 on the 6-layer mean (int6, not the locked 7-layer endpoint), L56 RQ2 n.s. → addendum-13 rule triggered, W re-run not done (deviation D13-1) <sub>(c13_C2.md; not the W statistic)</sub>).
- Batch 1 (addendum 10), done: X1–X4 re-scored on all authors and all name tokens — conclusions unchanged (X1 task-independent, small L48 author − year +0.024 [0.019, 0.030]; X3 keeps about 90%; X4 from L8; X2 with an all-author subspace moves 0.032, held-out R² ≤ 0.009, X2 alone leaves H3 insufficient) <sub>(381_stage13/reports/b1_xall_report.md)</sub>. E4b with per-donor exclusion (4,654 papers, ~1.5 usable false titles per paper, 0–4; pre-registered false_0 version: +0.071 on 1,395 papers): surname first token at L40 +0.076 [0.068, 0.083], surname − initial +0.033 [0.023, 0.042]; Title-position probe target − control (within citation bin) has three versions: ① pre-registered (false_0 only; false_0 is the only false title checked for title reuse, a clean single control; given name 1,706, surname 1,395, initial 1,590 papers): given-name first token L24 +0.051 [0.007, 0.095], L40 +0.049 [0.005, 0.095], L48 +0.073 [0.027, 0.122]; surname L24 −0.002 [−0.037, +0.036], L40 +0.012 [−0.026, +0.048], L48 +0.016 [−0.025, +0.056]; initial L24 +0.033 [0.005, 0.059], L40 +0.031 [−0.001, +0.062], L48 +0.056 [0.025, 0.089] (identical to the published addendum-9 values, e4b_alltok.md). ② per-donor exclusion (post-hoc deviation D1; about 1.5 usable false titles per paper; given name 3,046, surname 4,654, initial 4,812 papers): given name L24 +0.037 [0.012, 0.062], L40 +0.048 [0.021, 0.076], L48 +0.051 [0.023, 0.081]; surname L24 +0.019 [0.001, 0.038], L40 +0.030 [0.013, 0.048], L48 +0.042 [0.025, 0.060]; initial L24 +0.026 [0.012, 0.040], L40 +0.014 [−0.002, +0.030], L48 +0.031 [0.014, 0.048]. ③ "mean of 5 false titles" (sensitivity reference only: same papers as ①, excluded by false_0 only; about 79% of false_1..4 should have been excluded (surname set, 1,395 papers: 4,402 / 5,580; given name 42%, initial 72%; v5x0_leak_share.json), so it contains leakage; given name 1,706, surname 1,395, initial 1,590 papers): given name L40 +0.047 [0.012, 0.081]; surname L40 +0.024 [−0.006, +0.052], L48 +0.031 [0.001, 0.059]; initial L40 +0.021 [−0.002, +0.043]. Conclusion: in the pre-registered version the given-name first token is positive at L24–L48 and the surname is not significant at L24–L48 (L40 +0.012 [−0.026, +0.048]); in the post-hoc per-donor version the surname is positive from L24 (L40 +0.030 [0.013, 0.048]). The given-name signal is consistent across the three versions; the surname evidence is weak and comes only from the post-hoc version. The initial is positive at some layers with an inconsistent pattern (no multi-layer correction); no conclusion is drawn <sub>(b1_e4b5_report.md)</sub>. C-3b (no title-reuse exclusion; includes leakage, sensitivity only) <sub>(c13_C3b.md)</sub>.
- Batch 1, done: P1 / P2 with five false titles — Addendum 10 line 27 makes the five-title mean primary; the published false_0 numbers stand beside it. Every mean5 − false_0 interval includes 0, so the published conclusions stand: P1 all positions L48 +0.821 [0.807, 0.835] (false_0 0.825), L52 +0.995 [0.990, 1.001] (0.996); name positions only L52 +0.841 [0.827, 0.856] (0.847); attention L48 +0.237 [0.229, 0.246] (0.231) (this matches the L47→L48 step in size; a match, not a test); MLP L52 +0.181 [0.174, 0.188] (0.178), L56 +0.226 [0.217, 0.236] (0.224); p9: 694–711 papers per false title, different sets, unweighted; ':' numerator B/A 0.72–0.87 with five titles (false_0 0.78–0.99) <sub>(b1_p12f_report.md)</sub>.
- Batch 2, groups C / D (addendum 11 B), done: C has 462 papers with unwritten authors; within citation bins against A (6 bins, C 258 / A 323 papers) E1 recovery L48 −0.037 [−0.080, +0.009], L52 +0.007 [−0.009, +0.024] (L56 −0.007 [−0.014, −0.001], a tiny single-layer difference, not interpreted); E2 knockout CIs at L32–L52 all include 0; C has the larger true − false gap (denominator C 0.559, A 0.407; within bin C − A +0.075 [+0.024, +0.130]) → larger signal, same timing as A. D (33 papers) descriptive only <sub>(b2_cd_report.md)</sub>.
- Batch 2 (addenda 11–12): running since batch 1 ended; C / D completion done; 2-11 stopped by its hard check (0.880 < 0.90) → 2-11b (addendum 15): done: pre-registered verdict passes at all 7 layers (C24; post-hoc confidence check: mostly explained by output confidence, C24 now undecided (exploratory)); 2-2, 2-3, 2-4, 2-5 (name-position probe: H3 partly supported; supported on the same scale after addendum 17 item 2, 2026-11-14), 2-8, 2-10 done; Patchscope (2-7, 2-9) done (descriptive only); 2-1 stopped (D12-1, user to decide); deviations D12-1..D12-3 <sub>(381_stage13/config/prereg_addendum12_deviations.json)</sub>. Batch 3 (addendum 14): Stage 10 L41–L47, L49 done (3-1); L0–L23 running (3-2, 194/504); Stage 7.1B fast path stopped (deviation D14-1: equivalence with the old per-prefix results could not be confirmed, paper-level Welch 95% CI [−0.021, +0.032] exceeds ±0.02). Not done: Stage 8 GPU re-run of W (user decision).
- Cannot be redone: one model; teacher forcing; label pipeline not on the cluster; the 4097+ citation bin has no B / D papers. Added 2026-11-08 (v30): Stage 10 samples L24–L40 every 8th layer (no L25–L31, L33–L39) with no plan to fill them (L41–L47, L49 filled by 3-1 on 2026-11-12: logit target − control within ±0.005 there, J-lens negative through L55, about 0 at L56, no middle-layer lead; L0–L23 running; E1/X6 swap L41–L47, L49, L51 filled by addendum 18 item 3 on 2026-11-15; L25–L31, L33–L39 still not measured) — three descriptive claims fall in the gap (X4 year first readable at L40, true onset in L33–L40; Jacobian lens ahead of logit from L40; X4 first-author peak at L40); the parity tolerance 0.25 → 0.5 was used (the Stage 10 main round, max 0.367, passes only at 0.5; post-hoc change, kept listed; With the original 0.25, 10 of the 25 lens × layer pairs of the Stage 10 main-round parity check (12 contexts, 52 token positions) exceeded 0.25, max 0.367 (parity_before_tol05_amendment.json); in 3-3, 99.81% of 23,280 rows (7 papers) were within 0.25. This size matches the bf16 rounding that changes with forward length found in 3-3 (up to about 0.46), but the tolerance was relaxed to 0.5 after seeing the data, a post-hoc change.); interventions use 1,186 of 9,108 papers; denominator effects (C 0.559 vs A 0.407; colon numerator B/A 0.72–0.87 vs 0.78–0.99); M5 part B and the E4b X1-controls pipeline use false_0 only, no plan (M2 has since been redone with five false titles: five-title mean primary, false_0 beside; the title-reuse / donor-in-training-fold exclusion is 0 rows for every title; about 7,240–7,370 rows per title have the donor paper as a target row in a training fold, showing another paper’s title and labels with only the year after the colon, not treated as leakage); number checker: 680 registered claims / 4,307 occurrences all consistent, the v30 numbers are registered in the strict checker (claims_defs_v9); about 1,024 conclusion-like numbers are not registered (count from 2026-11-07).

## Directory Map: Where to Find the Evidence

![Directory map](docs/assets/directory_map.png)

For completeness and exclusions, see [ARCHIVE_NOTES.md](ARCHIVE_NOTES.md). In the table below, all outputs are relative to `experiment_files/` and source code is relative to `code/scratch_scripts/`.

| Content | Source code | Output entry point |
|---|---|---|
| Cohort | 351_prepare_all.py | 351_all/; labels_20261015/ |
| Stage 4 | 351_stage4_readout.py; 351_stage4_audit.py | 351_all/351_stage4_artifacts/ |
| Stage 5 | 351_stage5.py | 351_stage5_crossed_v2/ |
| Stage 6 | 351_stage6.py | 351_stage6/ |
| Stage 7.1 | 351_stage7.py | 351_stage7_1/ |
| Stage 7.2/7.3 | 351_stage7_2.py / 351_stage7_3.py and the respective _score.py | 351_stage7_2/; 351_stage7_3/ |
| Stage 7.4 | 351_stage7_4.py | 351_stage7_4/ |
| Stage 8A–D | 351_stage8.py, 351_stage8B/C/D.py | 351_stage8/; 8D is under its stage8D/ |
| Stage 10 | 351_stage10.py (frozen) run through 351_stage10_fix1.py; stage10_extra*.py for §6.7–6.9 | 351_stage10/ (raw/ not included) |
| Stage 11 | 361_stage11.py; stage11_analyze.py; stage11_keeper.py | 361_stage11/ (raw/ not included) |
| Stage 12 | 371_stage12.py; stage12_*.py | 371_stage12/ (raw/ not included) |
| Stage 13 | 381_stage13.py; 13_stage13/stage13_*.py (M1–M5, X1–X7, addenda 9–13) | 381_stage13/ (summaries, reports, config incl. prereg addenda; raw/ not included) |
| Group comparisons | 14_groups/*.py (addenda 7, 8; re-runs) | 391_groups/ |

Read each experiment in the order **config → cohort/matching/controls → raw → summary → figures/reports**; not every stage contains all of these subdirectories.

## Status

One line per item: what it is, the conclusion, the status, and the result file (paths relative to `experiment_files/`).

| Item | What | Conclusion | Status | Source |
|---|---|---|---|---|
| Stages 4–8D, 8E | small-sample signal and replication | true title helps; Stage 8 frozen endpoint +2.41 pp | done (8E recomputed 2026-10-30) | 351_stage8/recompute_2026-10-30/ |
| Stage 9 Fit A | Jacobian lens fit A (Stage 9 protocol) | used as the fitA lens in Stage 10 | done | 351_stage9/ |
| Stages 10–12 | full-cohort readout, intervention, positions / components | read early (mainly L40–L50: half-way by L45; the single biggest step is at L47→L48, +0.26 [0.253, 0.272]), spoken late (L57–L61) | done | 351_stage10/, 361_stage11/, 371_stage12/ |
| Stage 13 M1–M4, X1–X7 | what the middle layers hold | H2 partly supported: a real-paper component exists, but meaning similarity explains most of the signal (addendum 20, locked, 2026-11-20: φ_T 0.751 [0.723, 0.778], R̄_T +0.106 [0.094, 0.118]); H3 supported on the same scale (addendum 17 item 2, locked confirmatory test, 2026-11-14; partly supported after the name-position probe, 2026-11-09) | done | 381_stage13/reports/ |
| Group comparisons (addenda 7, 8) | A/B/C/D, re-runs | recognised R0 +0.200 [0.188, 0.213] at the output | done | 391_groups/primary.csv |
| Addendum 9 | all-token title-position probe | surname first token L40 +0.071 [0.058, 0.085] (pre-registered V0, false_0 only, 1,395 papers) | done | 381_stage13/reports/e4b_alltok.md |
| Addendum 13 C-1..C-5 | CPU redo items | Stage 7.1 holds at output / L62; Stage 8 CPU proxy RQ1 +0.130, RQ2 +0.054 (int6, not the locked endpoint; D13-1) | done | 381_stage13/reports/c13_C1.md–c13_C5.md |
| Addendum 13 C-3b | no-exclusion sensitivity, five false titles | includes leakage, not a conclusion | done (sensitivity only) | 381_stage13/reports/c13_C3b.md |
| Batch 1 item 1 | X1–X4 for all authors | conclusions unchanged | done (hard check PASS) | 381_stage13/reports/b1_xall_report.md |
| Batch 1 item 2 | X7 with five false titles | all three groups pass (S(L52) +0.022 / +0.042 / +0.028) | done | 381_stage13/reports/b1_x7f_report.md |
| Batch 1 item 3 | P1 / P2 with five false titles | five-title mean primary; every mean5 − false_0 CI includes 0, conclusions unchanged | done (hard check PASS) | 391_groups/reports/b1_p12f_report.md |
| Batch 2 item 2-6 | groups C / D for E1 / E2 | C (462): larger signal, same timing as A; D (33) descriptive | done (hard check PASS) | 391_groups/reports/b2_cd_report.md |
| Batch 1 item 4 | E4b with per-donor exclusion (~1.5 usable false titles per paper) | surname L40 +0.076 [0.068, 0.083] | done (hard check PASS) | 381_stage13/reports/b1_e4b5_report.md |
| Batch 2 (addenda 11, 12) | name-position probe; groups C / D for E1 / E2; Stage 9 Fit B + holdout; F1 split-half; X3 by role; E1 batch noise; name-position patchscope; E1t five titles; X4 roles; M3 all tokens; model-generated names | — | running (C / D done; 2-11 stopped → 2-11b done: pre-registered verdict passes at all 7 layers (C24; post-hoc confidence check: mostly explained by output confidence, C24 now undecided (exploratory)); 2-2, 2-3, 2-4, 2-5, 2-7/2-9, 2-8, 2-10 done; 2-1 stopped (D12-1)) | 381_stage13/config/prereg_addendum11.json, prereg_addendum12.json |
| Batch 3 (addendum 14) | 3-1 Stage 10 L41–L47, L49; 3-2 L0–L23; 3-3 Stage 7.1B fast path | 3-3: equivalence with the old per-prefix results not confirmed | 3-1 done; 3-2 running (194/504); 3-3 stopped (deviation D14-1) | 381_stage13/config/prereg_addendum14.json |
| Addendum 16 D | name chain: does a true co-author name help the other true authors? | effect exists, but a co-author network association, not paper-specific memory: G_A(1) +0.167 [0.147, 0.185]; title-specific +0.012 [−0.001, 0.025]; A − B −0.019 [−0.045, 0.007]; group B +0.186, C +0.124 (227 papers, low power) | done (locked confirmatory) | 391_groups/summary_a16_20261115/ |
| Addendum 16 B | output format | supported through F4 (initial given): Δ_A +0.103 [0.078, 0.129], DiD A − B +0.085 [Holm CI 0.047, 0.124], Holm p 0.0025; F1 / F2 A − B not significant (Holm p 0.328 / 0.237) | done (locked confirmatory) | 391_groups/summary_a16_20261115/holm.csv |
| Bottleneck C | where fabricated names come from | not supported: about half are not in the data, the same as the shuffled baseline (50.4% vs 50.5%); co-authors are only 4.0% (chance 1.3%); target − control ≈ 0 with full / rare-name keys | done (exploratory, post hoc) | 391_groups/summary_fabricated_20261114/ |
| Bottleneck F (addendum 19) | exposure needed to recognise vs to write | about 275× (exact 276 [203, 390]); within-bin trend slope +0.030 [+0.014, +0.044] | done (confirmatory analysis of already-seen data, post hoc lock, 2026-11-17) | 391_groups/summary_exposure_prereg19/ |
| C24 confidence check | names the model writes itself vs output confidence | probe beats confidence (AUROC 0.711 [0.678, 0.740]) only at L40–L52, by +0.050 to +0.062 (L48 probe 0.782) | done (exploratory) | 381_stage13/summary_c24_optB_20261114/ |
| Addendum 20 (H2) | fictitious titles close in meaning: real paper vs title meaning | φ_T 0.751 [0.723, 0.778], R̄_T +0.106 [0.094, 0.118]: H2 partly supported, meaning similarity explains most | done (locked confirmatory test, 2026-11-20) | 391_groups/summary_a20/ |
| Addendum 18b | shelf map (remaining items of the addendum-18 draft) | item 4 criterion met, settled (late layers written by MLPs); item 2 met under the locked rule, <!--A18B2-VERDICT-START-->robust to window placement<!--A18B2-VERDICT-END-->, small effects (≤ 3.5% of S); item 1 exploratory (no clear earlier shelf); items 3, 5, 6 descriptive | done 2026-11-19 (600-paper subsample, 13.2 GPU-h incl. the invalid first step-2 run) | 381_stage13/summary_a18b_item{1..6}/ |
| Not done | Stage 7.1B (superseded by Stage 10); Stage 8 GPU re-run of W (3-4, 3-5; user decision 2026-11-06) | — | not done | — |

Raw files not in the repo: Stage 10–13 raw/ (regenerable, > 20 MB).

---

## History: earlier top-of-page notes (kept as written; superseded by the sections above)

## Current progress (2026-12-02)

One-sentence answer: *read early, said late — the bottleneck is the late writing step, not reading.*

New (2026-12-02): the late MLPs do not just write out what has arrived: they use the title's meaning as the key (a same-meaning made-up title makes them supply about 74% of what the true title does), and what they add carries author-level information (another paper by the same first author transfers, clearly more than a same-topic paper); the state carries another ~28%, mostly along the direct residual path to the output. In the multiple-choice prompt the answer letter becomes readable at L50–L52 ("intermediate"; the locked rule literally gives L48, but that point is +0.0005, 1/40 of δ = 0.02) — the same time the title is read in the open prompt; names are written only at L57–L61. Caveats: both maps from the state fit poorly; the same-author donor may be recalled with its own author list; "recognised" is defined by the same multiple-choice output.

| Item | Current version | Link |
|---|---|---|
| **Stage 1–13 deck (HTML, 200 slides; summary chapter = slides 133–169, organised by the model's internal mechanism; gap ① (late MLPs) and gap ② (inside the multiple-choice prompt) on slides 160–165)** | **v79** (2026-12-02) | [claude.ai artifact](https://claude.ai/artifact/XcgK4YF2dYQxudWfhk8MsD) |
| Main PPT (pptx, 208 slides; same order as the HTML deck) | v23d (on the cluster; download page still carries v23c) | [download page](https://claude.ai/artifact/5Tdt1mQa8xnPiqQEKvjzta) |
| Main speaker script (200 pages, EN/ZH) | v74 | [script doc](https://claude.ai/artifact/RrbAADH9XQ8Pvi9cmoxa6S) · download page |
| Leader deck (68 slides) | v17o | [preview](https://claude.ai/artifact/JwGbLB7mxszqDu1cTPWQdx) · download page |
| Hypothesis → experiment → conclusion tree | final (2026-11-24) | [tree doc](https://claude.ai/artifact/TAHNtUL42juc24YN7bCYoh) |
| Latest locked pre-registrations | addenda 35–37 (gap ①: what the late MLPs add; run) and addendum 38 (gap ②: inside the multiple-choice prompt; run) + deviation note D38-1; addendum 34 (H1 format-lock supplement) locked, not yet run | `experiment_files/391_groups/config/` |

All links are private claude.ai artifacts; ask the owner for access.

---


**Talk slides (Google Slides, latest):** https://docs.google.com/presentation/d/1tYnNLexpAQw0V-gXuUh2Gj0qVws6E8_Vp74ThO7wbv8/edit  
**Latest complete deck (pptx, 86 slides, 2026-11-13):** [Stage1-13_talk_deck_latest.pptx](Stage1-13_talk_deck_latest.pptx)

# README

**newest experiment report**: [stage 1-13 experiment report v30](https://github.com/ZhiQ1/jlens-authorship-recall/blob/main/Stage1-13_report_v30_A4.pdf) (previous: [v29](https://github.com/ZhiQ1/jlens-authorship-recall/blob/main/archive/Stage1-13_report_v29e_A4.pdf)); number check of every conclusion: [docs/numcheck_claims_check_20261108c.csv](docs/numcheck_claims_check_20261108c.csv); conclusions by tier: [docs/conclusions_v30.md](docs/conclusions_v30.md)

> **Current documents (Stages 1–13 and the post-defence work, kept up to date):**
> - **Report:** [Stage 1–13 experiment report](https://claude.ai/artifact/QB335qoaBWvSdFyfvc2bSe) (v30, 2026-11-08: batch 1 complete, groups C / D completed, Stage 8 premises and new limitations)
> - **Slides:** talk deck in Google Slides (link at the top) and [Stage1-13_talk_deck_latest.pptx](Stage1-13_talk_deck_latest.pptx) (86 slides, 2026-11-13); current HTML deck: [Stage 1–13 deck](https://claude.ai/artifact/XcgK4YF2dYQxudWfhk8MsD) (v79, 2026-12-02; see the top of this page)
> - **Methods handbook:** [Stage 1–13 methods handbook](https://claude.ai/artifact/W7r7xVte3eaNcbo8D8cybo) (2026-11-08 c)
> - **Downloads (PDF / pptx):** [download page](https://claude.ai/artifact/5Tdt1mQa8xnPiqQEKvjzta)
>
> Both pages are private claude.ai artifacts; ask the owner for access.


"""Stage 13 first-token follow-up E1-all / E2-all (EXPLORATORY, post hoc, not pre-registered; new file 2026-12-02).

Teacher-forced author CHAIN after the Stage 10 prompt: prompt + " A1" + "," + " A2" + "," + ... + " An" + "."
(name tokens = Stage 10 name_tokens, i.e. tok.encode(" " + name); ',' = 11 between authors, '.' = 13 after the last one —
the model's own greedy format is "L. Li, Y. Zhang, and W. X. Zheng." so ", and" before the last author is NOT used here).
Recorded positions: every token of authors 1-3, every separator (gold ',' = continue) and the end (gold '.' = stop).
Conditions true and delete (deleted title). Final readout (block-63 output -> model.unembed), right-padded batches (causal).

Per position and condition: full-vocab gold rank, logits restricted to a role-specific candidate set
  tok0 (first token of an author)      -> C_first : all cohort author first tokens (1,619)
  surname_first (not first token)      -> S_first : all cohort surname-first tokens
  given_cont / surname_cont / punct / initial (not first token) -> the set of cohort tokens observed in that role
  separator / end                      -> SEP = {',', '.', ' and', ';', '\\n', '.\\n', '\\n\\n', ' et', ' ,', EOS}
summaries (rank in set, margin to best other in set, normalised entropy, p_gold in set, best competitor id) and, after
both conditions, the deleted-title-prior-subtracted rank / margin (log-softmax within the set, true - delete) and the
frequency-prior-subtracted rank (log role frequency). Also top-10 full-vocab ids/logits (true), P(continue) / P(stop).
Self-checks WARN only: tok0 of author 1 gold rank vs firsttoken_fwd (true) where available; set contains gold.

  run [--shards S] [--max-minutes M] [--tiny]     remaining
"""
import argparse, collections, json, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import a18b_common as A

J = Path('/scratch/zhang.zhiqi2/jlens')
ROOT = Path(os.environ.get('FA_ROOT', J / '381_stage13/raw/firsttoken_allpos'))
NSH = 6; MAX_TOK = 12000; MAX_SEQ = 64; CHUNK = 256; KAUTH = 3
COMMA, DOT = 11, 13
SEP_IDS = [11, 13, 323, 26, 198, 624, 271, 1842, 1154, 151643]
CONT_IDS = [11, 323, 26, 1154]; STOP_IDS = [13, 198, 624, 271, 151643]


def log(*x): A.log('firsttoken_allpos', *x)


def inputs():
    import pandas as pd
    R = A.R10 / 'cohort'
    P = pd.read_parquet(R / 'papers.parquet', columns=['paper_id', 'prompt_ids']).reset_index(drop=True)
    pr = pd.read_parquet(R / 'conditions/prompts.parquet', columns=['paper_id', 'condition', 'prompt_ids'])
    pr = pr[pr.condition == 'delete']
    nt = pd.read_parquet(R / 'name_tokens.parquet', columns=['paper_id', 'author_index', 'token_index', 'token_id', 'role'])
    nt = nt.sort_values(['paper_id', 'author_index', 'token_index'])
    names = {}
    for (p, a), g in nt.groupby(['paper_id', 'author_index'], sort=False):
        names.setdefault(p, {})[int(a)] = (g.token_id.astype(int).tolist(), g.role.tolist())
    sets = {'C_first': sorted(nt[nt.token_index == 0].token_id.astype(int).unique()),
            'S_first': sorted(nt[(nt.role == 'surname_first')].token_id.astype(int).unique()),
            'given_cont': sorted(nt[nt.role == 'given_cont'].token_id.astype(int).unique()),
            'surname_cont': sorted(nt[nt.role == 'surname_cont'].token_id.astype(int).unique()),
            'punct': sorted(nt[nt.role == 'punct'].token_id.astype(int).unique()),
            'initial': sorted(nt[nt.role == 'initial_first'].token_id.astype(int).unique()),
            'mid_first': sorted(nt[nt.role.isin(['given_first', 'particle_first', 'initial_first'])].token_id.astype(int).unique()),
            'SEP': SEP_IDS}
    # role frequencies (frequency prior)
    freq = {}
    for sname, role_mask in (('C_first', nt.token_index == 0), ('S_first', nt.role == 'surname_first'), ('given_cont', nt.role == 'given_cont'),
                             ('surname_cont', nt.role == 'surname_cont'), ('punct', nt.role == 'punct'), ('initial', nt.role == 'initial_first')):
        c = collections.Counter(nt[role_mask].token_id.astype(int)); freq[sname] = np.array([c[t] for t in sets[sname]], float)
    c = collections.Counter(nt[(nt.token_index > 0) & nt.role.isin(['given_first', 'particle_first', 'initial_first'])].token_id.astype(int))
    freq['mid_first'] = np.array([c[t] for t in sets['mid_first']], float)
    freq['SEP'] = np.ones(len(SEP_IDS))
    prompts = {'true': dict(zip(P.paper_id, P.prompt_ids.map(json.loads))), 'delete': dict(zip(pr.paper_id, pr.prompt_ids.map(json.loads)))}
    return list(P.paper_id), prompts, names, sets, freq


def set_of(role, tok_index):
    if tok_index == 0: return 'C_first'
    return {'surname_first': 'S_first', 'given_cont': 'given_cont', 'surname_cont': 'surname_cont', 'punct': 'punct',
            'initial_first': 'initial', 'particle_first': 'mid_first', 'given_first': 'mid_first'}.get(role, 'mid_first')


def build(pid, prompt, names):
    """returns ids (full chain, last token included) and records: (pos_of_gold_token, gold, label dict)."""
    ids = list(prompt); recs = []; au = names[pid]; n = len(au)
    for a in range(n):
        tids, roles = au[a]
        for t, (tid, ro) in enumerate(zip(tids, roles)):
            if a < KAUTH: recs.append((len(ids), tid, dict(author=a, tok=t, role=('tok0' if t == 0 else ro), set=set_of(ro, t))))
            ids.append(tid)
        last = a == n - 1
        recs.append((len(ids), DOT if last else COMMA, dict(author=a, tok=-1, role=('end' if last else 'sep'), set='SEP')))
        ids.append(DOT if last else COMMA)
    return ids, recs


def out_path(k): return ROOT / f'shard_{k:03d}.npz'


def compute(C, k, IN):
    torch = C.torch; model = C.model
    from jlens.hooks import ActivationRecorder
    pids_all, prompts, names, sets, freq = IN
    pids = [p for i, p in enumerate(pids_all) if i % NSH == k]
    if C.tiny: pids = pids[:10]
    snames = list(sets); sidx = {s: torch.tensor(sets[s]) for s in snames}
    spos = {s: {t: j for j, t in enumerate(sets[s])} for s in snames}
    lfreq = {s: torch.tensor(np.log((freq[s] + 0.5) / (freq[s] + 0.5).sum()), dtype=torch.float32) for s in snames}
    store = {}; out = collections.defaultdict(list); nb = 0
    for cond in ('delete', 'true'):
        units = []
        for p in pids:
            ids, recs = build(p, prompts[cond][p], names)
            units.append((p, ids, recs))
        order = sorted(range(len(units)), key=lambda i: len(units[i][1]))
        batches, cur, cl = [], [], 0
        for i in order:
            L = len(units[i][1]) - 1
            if cur and (max(cl, L) * (len(cur) + 1) > MAX_TOK or len(cur) >= MAX_SEQ): batches.append(cur); cur, cl = [], 0
            cur.append(i); cl = max(cl, L)
        if cur: batches.append(cur)
        for b in batches:
            seqs = [units[i][1][:-1] for i in b]; T = max(len(s) for s in seqs)
            x = torch.zeros(len(b), T, dtype=torch.long)
            for j, s in enumerate(seqs): x[j, :len(s)] = torch.tensor(s)
            bi, pi, meta = [], [], []
            for j, i in enumerate(b):
                p, ids, recs = units[i]
                for (pos, gold, lab) in recs: bi.append(j); pi.append(pos - 1); meta.append((p, gold, lab))
            with torch.inference_mode(), ActivationRecorder(model.layers, at=[63]) as rec:
                model.forward(x.to(model.input_device)); act = rec.activations[63]
                h = act[torch.tensor(bi, device=act.device), torch.tensor(pi, device=act.device)]
                for c0 in range(0, len(bi), CHUNK):
                    lg = model.unembed(h[c0:c0 + CHUNK].float()).float()
                    lse = torch.logsumexp(lg, -1)
                    mm = meta[c0:c0 + CHUNK]
                    gold = torch.tensor([m[1] for m in mm], device=lg.device)
                    gv = lg.gather(-1, gold[:, None])[:, 0]; rk = ((lg > gv[:, None]).sum(-1) + 1)
                    pc = torch.softmax(lg, -1)
                    pcont = pc[:, CONT_IDS].sum(-1); pstop = pc[:, STOP_IDS].sum(-1)
                    if cond == 'true': tv, ti = torch.topk(lg, 10, -1)
                    for s in snames:
                        rows = [r for r, m in enumerate(mm) if m[2]['set'] == s]
                        if not rows: continue
                        r_t = torch.tensor(rows, device=lg.device)
                        sl = lg[r_t][:, sidx[s].to(lg.device)]
                        ls = torch.log_softmax(sl, -1)
                        gj = torch.tensor([spos[s].get(mm[r][1], -1) for r in rows], device=lg.device)
                        ok = gj >= 0; gjc = gj.clamp(min=0)
                        ar = torch.arange(len(rows), device=lg.device)
                        g_s = sl[ar, gjc]
                        rank_s = (sl > g_s[:, None]).sum(-1) + 1
                        oth = sl.clone(); oth[ar, gjc] = -float('inf'); comp_v, comp_j = oth.max(-1)
                        pS = torch.softmax(sl, -1); H = -(pS * torch.log(pS.clamp_min(1e-30))).sum(-1) / np.log(sl.shape[1])
                        fr = ls - lfreq[s].to(lg.device)[None]; fr_g = fr[ar, gjc]; rank_fr = (fr > fr_g[:, None]).sum(-1) + 1
                        for q, r in enumerate(rows):
                            p, g, lab = mm[r]; key = (p, lab['author'], lab['tok'], lab['role'])
                            rec_ = dict(paper_id=p, cond=cond, author=lab['author'], tok=lab['tok'], role=lab['role'], set=s, gold=g,
                                        gold_in_set=bool(ok[q]), rank_full=int(rk[r]), rank_set=int(rank_s[q]) if ok[q] else -1,
                                        margin=float(g_s[q] - comp_v[q]) if ok[q] else np.nan, comp_id=int(sets[s][int(comp_j[q])]),
                                        Hn=float(H[q]), p_set=float(pS[q, gjc[q]]) if ok[q] else np.nan,
                                        lp_full=float(gv[r] - lse[r]), p_cont=float(pcont[r]), p_stop=float(pstop[r]),
                                        rank_freqsub=int(rank_fr[q]) if ok[q] else -1)
                            if cond == 'delete':
                                store[key] = ls[q].half().cpu()
                            else:
                                rec_['top10_ids'] = ti[r].int().cpu().numpy(); rec_['top10_logits'] = tv[r].cpu().numpy()
                                if key in store and ok[q]:
                                    dl = ls[q] - store[key].to(lg.device).float(); dg = dl[gjc[q]]
                                    o2 = dl.clone(); o2[gjc[q]] = -float('inf'); cv2, cj2 = o2.max(-1)
                                    rec_['rank_priorsub'] = int((dl > dg).sum() + 1); rec_['margin_priorsub'] = float(dg - cv2)
                                    rec_['comp_priorsub_id'] = int(sets[s][int(cj2)])
                                else:
                                    rec_['rank_priorsub'] = -1; rec_['margin_priorsub'] = np.nan; rec_['comp_priorsub_id'] = -1
                            out[cond].append(rec_)
            nb += 1
    import pandas as pd
    dT = pd.DataFrame(out['true']); dD = pd.DataFrame(out['delete'])
    chk = dict(n_true=len(dT), n_delete=len(dD), n_batches=nb, gold_in_set=float(dT.gold_in_set.mean()),
               priorsub_available=float((dT.rank_priorsub > 0).mean()))
    try:
        ft = list((J / '381_stage13/raw/firsttoken').glob('shard_*.npz'))
        ref = {}
        for f in ft:
            z = np.load(f); s = z['cond'] == 'true'; ref.update(dict(zip(z['paper_id'][s], z['gold_rank'][s])))
        a1 = dT[(dT.author == 0) & (dT.tok == 0)]
        m = [(int(ref[p]), int(r)) for p, r in zip(a1.paper_id, a1.rank_full) if p in ref]
        if m:
            m = np.array(m); chk['parity_vs_firsttoken_exact'] = float((m[:, 0] == m[:, 1]).mean())
            chk['parity_vs_firsttoken_mean_abs_dlog10'] = float(np.abs(np.log10(m[:, 0]) - np.log10(m[:, 1])).mean()); chk['parity_n'] = len(m)
            if not C.tiny and chk['parity_vs_firsttoken_mean_abs_dlog10'] > 0.05: log('WARN parity', chk)
    except Exception as e: chk['parity_error'] = repr(e)
    if chk['gold_in_set'] < 0.999: log('WARN gold not in set share', chk['gold_in_set'])
    def arr(df):
        d = {c: (np.stack(df[c].to_numpy()) if c.startswith('top10') else df[c].to_numpy()) for c in df.columns}
        for c in list(d):
            if d[c].dtype == object: d[c] = d[c].astype(str)
        return d
    d = {f'T_{c}': v for c, v in arr(dT).items()}; d.update({f'D_{c}': v for c, v in arr(dD).items()})
    return d, dict(check=chk, exploratory=True, sets={s: len(v) for s, v in sets.items()})


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--shards', default='all')
    ap.add_argument('--max-minutes', type=float, default=50); ap.add_argument('--tiny', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'remaining': print('missing', [k for k in range(NSH) if not out_path(k).exists()]); return
    if a.tiny: assert 'FA_ROOT' in os.environ
    IN = inputs(); log('papers', len(IN[0]), {s: len(v) for s, v in IN[3].items()})
    ks = A.parse_shards(None if a.shards == 'all' else a.shards.replace('_', ','), NSH)
    A.work(ks, out_path, lambda C, k: compute(C, k, IN), max_minutes=a.max_minutes, tiny=a.tiny, tag='firsttoken_allpos')


if __name__ == '__main__':
    main()

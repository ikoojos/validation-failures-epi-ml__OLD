"""RQ3 analysis: per-mode and pooled confusion matrices, precision/recall/F1 and
pipeline-level bootstrap 95% CIs (percentile, B = 10,000, seed 20261106) for
EpiLeakCheck, the naive baseline and the no-tool baseline. Reads the recalculated
workbook (Predictions sheet). Writes results.json."""
import sys, json, random
from openpyxl import load_workbook
REG = ['FM1', 'FM2', 'FM3', 'FM4']
IMPL_CL = ['CL-05', 'CL-06', 'CL-07', 'CL-09', 'CL-10', 'CL-11']
UNIMPL_CL = ['CL-01', 'CL-02', 'CL-03', 'CL-04']
def load(f):
    pr = load_workbook(f, data_only=True)['Predictions']; cells = []
    for r in pr.iter_rows(min_row=2, values_only=True):
        if r[5] != 'Yes' or r[4] in (None, '', 'U'): continue
        cells.append(dict(ev=r[1], mode=r[2], truth=1 if r[4] == 'P' else 0, tool=int(r[7] or 0), naive=int(r[10] or 0), yang=int(r[13] or 0)))
    return cells
def cm(cells, key, modes):
    c = [x for x in cells if x['mode'] in modes]
    tp = sum(1 for x in c if x['truth'] and x[key]); fp = sum(1 for x in c if not x['truth'] and x[key])
    fn = sum(1 for x in c if x['truth'] and not x[key]); tn = len(c) - tp - fp - fn
    return tp, fp, fn, tn
def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else None; r = tp / (tp + fn) if tp + fn else None
    f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else None
    return p, r, f1
def boot(cells, key, modes, B=10000, seed=20261106):
    evs = sorted({x['ev'] for x in cells}); by = {e: [x for x in cells if x['ev'] == e] for e in evs}
    rng = random.Random(seed); out = {'P': [], 'R': [], 'F1': []}
    for _ in range(B):
        s = [x for e in (rng.choice(evs) for _ in evs) for x in by[e]]
        p, r, f1 = prf(*cm(s, key, modes)[:3])
        for k, v in zip(('P', 'R', 'F1'), (p, r, f1)):
            if v is not None: out[k].append(v)
    ci = {}
    for k, v in out.items():
        if len(v) < 0.5 * B: ci[k] = None; continue
        v.sort(); ci[k] = (v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1], len(v))
    return ci
def table(cells, key, groups):
    rows = []
    for name, modes in groups:
        tp, fp, fn, tn = cm(cells, key, modes); p, r, f1 = prf(tp, fp, fn)
        rows.append(dict(name=name, tp=tp, fp=fp, fn=fn, tn=tn, P=p, R=r, F1=f1, ci=boot(cells, key, modes)))
    return rows
if __name__ == '__main__':
    cells = load(sys.argv[1])
    for x in cells: x['none'] = 0
    groups_reg = [(m, [m]) for m in REG] + [('FM1–FM4 pooled', REG)]
    groups_ext = [(m, [m]) for m in IMPL_CL] + [('Implemented CL pooled', IMPL_CL), ('All 10 implemented modes', REG + IMPL_CL), ('All 14 modes', REG + IMPL_CL + UNIMPL_CL)]
    res = {'n_cells': len(cells), 'pipelines': sorted({x['ev'] for x in cells}),
           'positives': {m: sum(x['truth'] for x in cells if x['mode'] == m) for m in REG + UNIMPL_CL + IMPL_CL},
           'tool_reg': table(cells, 'tool', groups_reg), 'naive_reg': table(cells, 'naive', groups_reg), 'none_reg': table(cells, 'none', groups_reg),
           'tool_ext': table(cells, 'tool', groups_ext)}
    YC = ['FM1', 'CL-07', 'CL-09']
    res['yang'] = table(cells, 'yang', [(m, [m]) for m in YC] + [('Yang-covered pooled', YC)])
    res['tool_yangmodes'] = table(cells, 'tool', [('Yang-covered pooled', YC)])
    res['yang_files'] = {'analysed': 201, 'total': 204}
    noev05 = [x for x in cells if x['ev'] != 'EV05']
    res['sens_noEV05'] = {'tool_reg': table(noev05, 'tool', [('FM1–FM4 pooled', REG)]), 'tool_all10': table(noev05, 'tool', [('All 10 implemented modes', REG + IMPL_CL)])}
    noev14 = [x for x in cells if x['ev'] != 'EV14']
    res['sens_noEV14'] = {'tool_all10': table(noev14, 'tool', [('All 10 implemented modes', REG + IMPL_CL)]), 'tool_reg': table(noev14, 'tool', [('FM1–FM4 pooled', REG)])}
    json.dump(res, open(sys.argv[2], 'w'), indent=1, default=str); print('ok', len(cells))

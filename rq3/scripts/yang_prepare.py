"""Copy each pipeline's in-scope .py files (and notebooks converted to .py: code cells
joined, IPython magics and shell lines blanked) into a flat work folder for the
Yang et al. leakage-analysis tool. Same file set and scope as EpiLeakCheck."""
import json, os, shutil, sys
src_root, work = sys.argv[1], sys.argv[2]
P = {'EV01': 'SC05/repo', 'EV02': 'SC06/repo', 'EV03': 'SC07/repo', 'EV04': 'SC08/repo', 'EV05': 'SC09/repo',
     'EV06': 'SC10/repo/Approach 3 (Neural-SEIR-PINN)', 'EV07': 'SC11/repo/model/LSTM.py', 'EV08': 'SC14/repo',
     'EV09': 'SC15/repo', 'EV10': 'SC16/repo', 'EV11': 'SC23/code', 'EV12': 'SC25/repo', 'EV13': 'SC26/repo',
     'EV14': 'SC27/repo/Models/Deep_Learning_Models.py', 'EV15': 'SC28/repo/baselines/Revised Code for All Baselines'}
index = []
for ev, rel in P.items():
    root = os.path.join(src_root, rel); out = os.path.join(work, ev); os.makedirs(out, exist_ok=True)
    files = [root] if os.path.isfile(root) else [os.path.join(d, f) for d, _, fs in os.walk(root) if '/.git' not in d for f in fs]
    for p in sorted(files):
        r = os.path.relpath(p, root) if os.path.isdir(root) else os.path.basename(p)
        if 'tests' in r.split(os.sep) or os.path.basename(p).startswith('test_'): continue
        if not p.endswith(('.py', '.ipynb')): continue
        name = 'f%03d.py' % len([x for x in index if x['ev'] == ev])
        if p.endswith('.py'):
            shutil.copy(p, os.path.join(out, name))
        else:
            try: nb = json.load(open(p, encoding='utf-8'))
            except Exception: continue
            cells = [''.join(c.get('source', '')) for c in nb.get('cells', []) if c.get('cell_type') == 'code']
            code = '\n'.join('\n'.join('' if l.lstrip().startswith(('%', '!')) else l for l in c.split('\n')) for c in cells)
            open(os.path.join(out, name), 'w').write(code)
        index.append({'ev': ev, 'file': r, 'work': os.path.join(out, name)})
json.dump(index, open(os.path.join(work, 'index.json'), 'w'), indent=1); print(len(index))

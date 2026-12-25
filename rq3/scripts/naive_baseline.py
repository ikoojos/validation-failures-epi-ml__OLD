"""Naive keyword baseline (registered report, Phase 5): flag every call to KFold,
StratifiedKFold, cross_val_score or train_test_split by function name, with no
check for temporal guards, lag correction or spatial grouping. Each flagged call
counts as a prediction for FM1, FM2 and FM3. Same file set as EpiLeakCheck
(.py and .ipynb code cells; tests/ and test_*.py skipped)."""
import ast, json, os, re, sys
NAMES = {'KFold', 'StratifiedKFold', 'cross_val_score', 'train_test_split'}
def sources(root):
    files = [root] if os.path.isfile(root) else [os.path.join(d, f) for d, _, fs in os.walk(root) if '/.git' not in d for f in fs]
    for p in sorted(files):
        rel = os.path.relpath(p, root) if os.path.isdir(root) else os.path.basename(p)
        parts = rel.split(os.sep)
        if 'tests' in parts or os.path.basename(p).startswith('test_'): continue
        if p.endswith('.py'):
            yield rel, open(p, encoding='utf-8', errors='replace').read()
        elif p.endswith('.ipynb'):
            try: nb = json.load(open(p, encoding='utf-8'))
            except Exception: continue
            cells = [''.join(c.get('source', '')) for c in nb.get('cells', []) if c.get('cell_type') == 'code']
            src = '\n'.join('\n'.join('' if l.lstrip().startswith(('%', '!')) else l for l in c.split('\n')) for c in cells)
            yield rel, src
def calls(src):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        for i, l in enumerate(src.split('\n'), 1):
            code = l.split('#')[0]
            for n in NAMES:
                if re.search(rf'\b{n}\s*\(', code) and not re.match(r'\s*(from|import)\b', code): yield n, i, 'regex (file not parseable)'
        return
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func; n = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
            if n in NAMES: yield n, node.lineno, 'ast'
if __name__ == '__main__':
    out = []
    for rel, src in sources(sys.argv[1]):
        for n, line, how in calls(src): out.append({'file': rel, 'line': line, 'call': n, 'how': how})
    print(json.dumps(out))

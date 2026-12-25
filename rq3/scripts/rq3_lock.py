import sys, csv, hashlib, datetime as dt
from openpyxl import load_workbook
from openpyxl.styles import Font
f, out = sys.argv[1], sys.argv[2]
wb = load_workbook(f); D = dt.date(2026, 11, 6); TS = '2026-11-06 16:55 -03:00'
p, g, r = wb['Pipelines'], wb['GroundTruth'], wb['README']
commit = {p[f'A{i}'].value: p[f'D{i}'].value for i in range(2, 17)}
note = 'Locked 2026-11-06: authors reviewed and accepted Claude\'s code as final; no independent coder pass.'
rows = []
for i in range(2, 212):
    ev, m, c = g[f'B{i}'].value, g[f'C{i}'].value, g[f'E{i}'].value
    assert ev in commit and c in ('P', 'A', 'NA', 'U'), (i, ev, m, c)
    g[f'K{i}'] = c; g[f'M{i}'] = note
    rows.append([g[f'A{i}'].value, ev, commit[ev], m, c, g[f'F{i}'].value, g[f'G{i}'].value])
for i in range(2, 17):
    p[f'S{i}'] = D
    p[f'S{i}'].number_format = 'yyyy-mm-dd'
with open(out, 'w', newline='', encoding='utf-8') as h:
    w = csv.writer(h, lineterminator='\n'); w.writerow(['Key', 'Eval ID', 'Commit', 'Mode', 'Final code', 'Evidence file', 'Evidence lines']); w.writerows(rows)
sha = hashlib.sha256(open(out, 'rb').read()).hexdigest()
base = r.max_row + 2
lines = [
 ('Annotation lock record', True),
 (f'Locked: {TS}, on the authors\' instruction. Scope: EV01–EV15 (15 pipelines, 210 mode codes: P 63, A 94, NA 42, U 11). After this point no GroundTruth cell for these pipelines changes.', False),
 ('Basis: the authors reviewed Claude\'s coding and accepted it as the ground truth. "Adjudicated code" = Claude code for every row; Coder 1/Coder 2 columns are empty, so the Agreement sheet has no κ for the evaluation set. This departs from the bias safeguard above (independent human coding) and must be reported as a deviation.', False),
 (f'Integrity: SHA-256 of RQ3_ground_truth_locked.csv (Key, Eval ID, Commit, Mode, Final code, Evidence file, Evidence lines; UTF-8, LF) = {sha}. Recompute after any later step; a different hash means the ground truth was changed.', False),
 ('No EpiLeakCheck, naive or Yang run has been made on any evaluation pipeline before this lock (Pipelines T–V empty).', False),
 ('Open at lock: SC17 (umasri2006/EPIDEMIC_MODELING) is excluded with the proposed reason "Scope", which is not a registered criterion. If the authors do not approve it, SC17 becomes EV16 and must be coded and locked separately before any tool run on it.', False),
]
for k, (t, b) in enumerate(lines):
    r[f'A{base+k}'] = t
    if b: r[f'A{base+k}'].font = Font(bold=True)
wb.save(f); print(sha)

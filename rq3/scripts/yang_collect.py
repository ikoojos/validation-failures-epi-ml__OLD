"""Collect Yang et al. leakage-analysis results per file, using the same counts as the
tool's own HTML summary: pre-processing leaks = unique test invocations in
Telemetry_PreProcessingLeak; overlap leaks = unique invocations in FinalOverlapLeak;
multi-test leaks = rows of FinalNoTestDataWithMultiUse (located at the val/test
invocations). Lines are mapped back to the input file (notebooks: the converted script)."""
import json, os, sys, csv
work = sys.argv[1]; index = json.load(open(os.path.join(work, 'index.json')))
def rows(p):
    if not os.path.exists(p) or os.path.getsize(p) == 0: return []
    return [l.rstrip('\n').split('\t') for l in open(p) if l.strip()]
out = []; status = []
for x in index:
    w = x['work']; log = w[:-3] + '.log'; fact = w[:-3] + '-fact'
    txt = open(log).read() if os.path.exists(log) else ''
    ok = 'Success!' in txt
    st = 'success' if ok else next((l.strip() for l in txt.splitlines() if l.startswith('Failed')), 'no result (timeout or crash)' if txt else 'not run')
    status.append({**x, 'status': st})
    if not ok: continue
    ir2orig = dict(r[:2] for r in rows(os.path.join(fact, 'LinenoMapping.facts')) if len(r) >= 2)
    inv = {r[0]: ir2orig.get(r[1], '') for r in rows(os.path.join(fact, 'InvokeLineno.facts')) if len(r) >= 2}
    pre = sorted({r[7] for r in rows(os.path.join(fact, 'Telemetry_PreProcessingLeak.csv')) if len(r) > 7})
    ovl = sorted({r[2] for r in rows(os.path.join(fact, 'FinalOverlapLeak.csv')) if len(r) > 2})
    multi = rows(os.path.join(fact, 'FinalNoTestDataWithMultiUse.csv'))
    vt = sorted({r[2] for r in rows(os.path.join(fact, 'ValOrTestDataWithModel.csv')) if len(r) > 2})
    for i in pre: out.append({**x, 'type': 'pre-processing leakage', 'mode': 'CL-07', 'line': inv.get(i, '')})
    for i in ovl: out.append({**x, 'type': 'overlap leakage', 'mode': 'FM1', 'line': inv.get(i, '')})
    if multi: out.append({**x, 'type': 'multi-test leakage', 'mode': 'CL-09', 'line': ', '.join(sorted({inv.get(i, '') for i in vt} - {''}, key=lambda s: int(s))), 'msg': ' | '.join('\t'.join(m) for m in multi)})
json.dump({'findings': out, 'status': status}, open(sys.argv[2], 'w'), indent=1)
import collections
print('findings', len(out), collections.Counter((f['ev'], f['mode']) for f in out))
print('status', collections.Counter(s['status'] for s in status))

import json, sys
d = json.load(open(sys.argv[1])); out = sys.argv[2]
f = lambda v: '--' if v is None else f'{v:.2f}'
def ci(r, k):
    x = r['ci'].get(k)
    return '' if not x else f' {{\\scriptsize[{x[0]:.2f}, {x[1]:.2f}]}}'
def pc(r, k):
    x = r['ci'].get(k)
    return f(r[k]) + ('' if not x or r[k] is None else f' [{x[0]:.2f}, {x[1]:.2f}]')
def cell(r, k): return f(r[k]) + ci(r, k)
def row(label, r): return f"{label} & {r['tp']} & {r['fp']} & {r['fn']} & {r['tn']} & {cell(r,'P')} & {cell(r,'R')} & {cell(r,'F1')} \\\\"
T, N, Z = d['tool_reg'], d['naive_reg'], d['none_reg']
reg_rows = []
Y = d['yang']
for i, m in enumerate(['FM1', 'FM2', 'FM3', 'FM4']):
    extra = [row('& Yang et al.', Y[0])] if m == 'FM1' else []
    reg_rows += [f"\\multirow{{{3+len(extra)}}}{{*}}{{{m}}} " + row('& Tool', T[i])[0:], row('& Naive', N[i])] + extra + [row('& No tool', Z[i]), '\\midrule']
reg_rows += [f"\\multirow{{3}}{{*}}{{Pooled}} " + row('& Tool', T[4]), row('& Naive', N[4]), row('& No tool', Z[4])]
E = d['tool_ext']; pos = d['positives']
ext_rows = [row(r['name'], r) for r in E[:6]] + ['\\midrule'] + [row(f"{r['name']} (Yang et al.)", r) for r in d['yang'][1:3]] + ['\\midrule'] + [row(r['name'].replace('Implemented CL pooled', 'CL pooled (6 rules)'), r) for r in E[6:]]
tex = r"""%% =====================================================================
%% RQ3 results -- generated from RQ3_evaluation_set.xlsx (ground truth locked
%% 2026-11-06, SHA-256 1916d30f...2f31e) by scripts/rq3_analysis.py and rq3_tex.py.
%% Needs: booktabs, multirow, todonotes (or define \todo).
%% =====================================================================
\subsection{RQ3: Automatic detection by static analysis}
\label{sec:rq3}

\paragraph{Evaluation set}
We screened 27 repositories supplied by the authors (28 links, one supplied twice).
Three were already in the derivation set and were excluded by the overlap check;
eight lacked a complete training--validation--evaluation loop (E2); and one was
excluded by the authors.
Fifteen pipelines entered the evaluation set (EV01--EV15), disjoint from the 41
derivation pipelines. They cover COVID-19, influenza and ILI, dengue, HIV,
RSV and a multi-disease outbreak benchmark, and range from single scripts to
published research code. Each was pinned to a commit; EV11 was coded at the last
public commit that still contains its code (0352b0d), and EV14 was restricted to its
Python file because its main model is written in R.

\paragraph{Ground truth}
Each pipeline was coded for all 14 modes (FM1--FM4 and the ten promoted modes of
RQ1) from source code, configuration and committed data, with file and line
evidence, before EpiLeakCheck was run on it. The 210 codes comprise %(P)d present,
%(A)d absent, %(NA)d not applicable and %(U)d undetermined; undetermined codes are
excluded from scoring, leaving %(n)d scored cells. The annotation was locked on
6~November 2026 and fingerprinted (SHA-256 of the exported codes); all tool and
baseline runs postdate the lock. Positives per mode: FM1 %(FM1)d, FM2 %(FM2)d, FM3 %(FM3)d,
FM4 %(FM4)d; CL-01 %(CL-01)d, CL-02 %(CL-02)d, CL-03 %(CL-03)d, CL-04 %(CL-04)d, CL-05 %(CL-05)d,
CL-06 %(CL-06)d, CL-07 %(CL-07)d, CL-09 %(CL-09)d, CL-10 %(CL-10)d, CL-11 %(CL-11)d.
\todo[inline]{Deviation: ground truth is the authors' review of one coder's labels; no independent second coding, so no $\kappa$ for this set. Add $\kappa$ if a blind subset is coded.}

\paragraph{Registered analysis (FM1--FM4)}
With 15 pipelines, all estimates are preliminary and indicative, as the protocol
anticipated; bracketed ranges are pipeline-level bootstrap 95\%% CIs.
Table~\ref{tab:rq3-registered} gives the per-mode confusion matrices for
EpiLeakCheck~0.3.2 (rules frozen before the evaluation set was assembled; findings
of medium confidence or higher), the naive keyword baseline and the no-tool baseline.
Pooled over FM1--FM4, the tool reached precision %(tP)s, recall %(tR)s and F1 %(tF)s.
The naive baseline, which flags any call to \texttt{KFold}, \texttt{StratifiedKFold},
\texttt{cross\_val\_score} or \texttt{train\_test\_split}, reached %(nP)s, %(nR)s and %(nF)s.
Because it checks neither temporal guards, lag correction nor spatial grouping, each
flagged call counts as a prediction of FM1, FM2 and FM3. Its only flags came from one pipeline (EV09, six \texttt{cross\_val\_score} calls), so
its precision rests on a single repository. The no-tool baseline detects nothing (recall 0).
\textbf{On the registered modes the tool did not outperform keyword search}: both
found two of the 17 registered failures, and the confidence intervals overlap almost
entirely. FM4 is reported separately as registered: its detector fired on no
pipeline (no false positives, two misses), so the expected excess of false positives
did not materialise, and with two positives its scores are not informative. Both
FM4 failures (EV03, EV08) are coverage changes within or across sources rather than
the year-keyed loading loops that Detector~4 targets.
\paragraph{External baseline: Yang et al.~[9]}
We ran the original leakage-analysis tool of Yang et al.\ (commit a7d038b, with its
customised pyright and the Souffl\'{e} engine, Python~3.8) on the same %(yfiles)s in-scope files;
%(yok)s were analysed and three were not (two parse failures, one timeout). Before the run we
fixed the mapping to our taxonomy: pre-processing leakage $\to$ CL-07, multi-test leakage
$\to$ CL-09, and overlap leakage $\to$ FM1 (partial; the tool does not target random
splits of time-ordered data). \textbf{The tool reported no leakage in any pipeline}, so it
detected none of the 19 positives in the three shared modes (FM1 3, CL-07 8, CL-09 8),
against five for EpiLeakCheck (Table~\ref{tab:rq3-registered} and~\ref{tab:rq3-extension}).
Its facts show why: it recognised a model being trained in 19 files and a train--test
pair in only two, because it models scikit-learn-style \texttt{fit}/\texttt{score} calls on
explicit train and test variables within one notebook, whereas these pipelines train in
PyTorch or Keras loops, custom classes and multi-file packages, and evaluate on
rolling or windowed forecasts. Its zero false positives therefore reflect silence, not
precision.

\begin{table*}[t]
\centering\footnotesize
\caption{RQ3 registered analysis: FM1--FM4 on the 15 evaluation pipelines. P, R, F1
with pipeline-level bootstrap 95\%% CIs (10{,}000 resamples); -- = undefined (no
predictions or no positives).}
\label{tab:rq3-registered}
\setlength{\tabcolsep}{3pt}
\begin{tabular}{llrrrrlll}
\toprule
Mode & Method & TP & FP & FN & TN & Precision & Recall & F1 \\
\midrule
%(regrows)s
\bottomrule
\end{tabular}
\end{table*}

\paragraph{Extension: promoted modes}
EpiLeakCheck implements six of the ten promoted modes (CL-05, CL-06, CL-07, CL-09,
CL-10, CL-11); CL-01 to CL-04 were removed during development because their failures
depend on the data calendar or on the authors' claims and produced mainly
low-confidence findings on the derivation set. Table~\ref{tab:rq3-extension} reports
these rules. CL-07 was the best-detected mode (F1 %(c7F)s), with three of eight
failures found. Over the ten implemented modes the tool reached precision %(aP)s,
recall %(aR)s and F1 %(aF)s. \textbf{A third of the observed failures (21 of 63) fall in
the four promoted modes the tool does not implement}, ten of them CL-02; counting
them as misses lowers recall over all 14 modes to %(zR)s. Lowering the threshold to
\emph{low} adds two true positives (EV08 CL-05, CL-07) and one false positive (EV03 CL-11).
Excluding EV05, whose split code derives from a derivation pipeline, leaves every
pooled figure unchanged. EV14's in-scope file is not valid Python (a syntax error at
line~25), so neither tool could analyse it; excluding EV14 raises recall over the ten
implemented modes to %(r14)s.

\begin{table*}[t]
\centering\footnotesize
\caption{RQ3 extension: EpiLeakCheck on the promoted modes it implements, and pooled
coverage. Same conventions as Table~\ref{tab:rq3-registered}.}
\label{tab:rq3-extension}
\setlength{\tabcolsep}{3pt}
\begin{tabular}{lrrrrlll}
\toprule
Mode & TP & FP & FN & TN & Precision & Recall & F1 \\
\midrule
%(extrows)s
\bottomrule
\end{tabular}
\end{table*}

\paragraph{False positives}
All four false positives came from heuristics that read surface form rather than
role. The FM1 reverse-order rule fired on \texttt{np.argsort(\dots)[::-1]} used to
rank attention weights in a plotting script (EV03) and to trim outlying samples
(EV04): neither reverses time. The CL-07 rule read a scaler fitted on
\texttt{x[:val\_start]}, i.e.\ the training rows, as fitted on validation data because
of the variable name (EV13). The CL-10 rule flagged a quantile hotspot threshold in a
dashboard whose events are never scored (EV08).

\paragraph{Are the correct detections right for the right reason?}
Scoring is per pipeline and mode, so a hit can come from a finding at the wrong
place. We therefore checked each true positive against the ground-truth evidence.
Five of EpiLeakCheck's six hits point at the failure itself: the k-fold calls in EV09
(FM1), the JHU download in EV08 (FM2), the test-score ranking in EV01 (CL-09) and the
full-series scalers in EV10 and EV11 (CL-07; for EV11 the high-confidence finding,
alongside two unrelated medium ones). The sixth, EV01 CL-07, is coincidental: the tool
flagged per-window standardisation in \texttt{two\_stage\_model.py}, which is not
leakage, and missed the full-series scalers in \texttt{pipeline.py}. Of the naive
baseline's two hits, the FM1 hit is genuine, but its FM2 hit (EV09) is
coincidental: it was triggered by \texttt{cross\_val\_score}, whereas the FM2 failure
is the provisional InfoDengue snapshot. Counting only evidence-matched hits, the tool
found two of the 17 registered failures and the naive baseline one; the registered
metrics in Table~\ref{tab:rq3-registered} keep the protocol's mode-level scoring.

\paragraph{False negatives and the detectability frontier}
Table~\ref{tab:rq3-fn} classifies the 36 misses in the implemented modes. The three
sources anticipated in the protocol (variable indirection, non-standard library
usage, multi-file pipelines) account for 13; the other 23 have causes the protocol
did not anticipate. The largest is evidence outside the code: in nine of the ten FM2
misses the failure is that a single retrospective snapshot of revisable surveillance
data is back-tested with no delay handling, which is visible only from the data's
provenance, not from a code pattern. Three CL-09 misses are pipelines that select
the checkpoint on the validation set and then report that same set as the evaluation;
the rule looks for selection on a split named \emph{test}. Five misses are failure
shapes outside the rule definitions (e.g.\ monthly covariates merged onto weekly rows,
transductive graph inputs, centred rolling windows). Together with the 21 failures
in unimplemented modes, these mark the frontier of static detection for this
problem class: failures defined by the data's calendar or provenance, by library
defaults, or by what a split is used for, rather than by how it is constructed.
\todo[inline]{Verify the FN classification (Table~\ref{tab:rq3-fn}) against GroundTruth before submission.}

\begin{table}[t]
\centering\footnotesize
\caption{Causes of the 36 false negatives in the ten implemented modes (registered + extension).}
\label{tab:rq3-fn}
\setlength{\tabcolsep}{3pt}
\begin{tabular}{p{0.42\columnwidth}rp{0.40\columnwidth}}
\toprule
Cause & FN & Examples \\
\midrule
\multicolumn{3}{l}{\emph{Anticipated in the protocol}}\\
Non-standard library or API semantics & 4 & \texttt{torch random\_split}, \texttt{df.sample} series split (FM1, FM3), NNI objective on test MAE \\
Multi-file or data-flow dependence & 5 & decoder input built across three files (EV11 CL-11), order search on the full series (EV10) \\
Variable indirection / pattern variant & 4 & \texttt{fillna(df[c].mean())} in a loop, InfoDengue URL built by concatenation (EV09) \\
\midrule
\multicolumn{3}{l}{\emph{Not anticipated}}\\
Evidence outside the code (data provenance, documents) & 10 & FM2 snapshot back-tests (9), tuning season stated in README (EV03 CL-09) \\
Failure shape outside the rule definition & 5 & FM4 coverage changes (2), monthly-to-weekly merge, transductive graph, same-window input/target \\
Validation set reported as evaluation & 3 & EV06, EV08, EV09 (CL-09) \\
Below the reporting threshold & 2 & EV08 CL-05, CL-07 (found at low) \\
Source file is not valid Python & 3 & EV14 CL-06, CL-07, CL-09 (syntax error at line 25; neither tool can parse the file) \\
\midrule
Total & 36 & \\
\bottomrule
\end{tabular}
\end{table}

\paragraph{Main finding (RQ3)}
Static analysis detected the failure modes only to a limited extent: findings were
mostly correct (precision %(aP0)s over the implemented modes) but most failures were
missed (recall %(aR0)s; %(zR0)s over all 14 modes), and on the registered modes the tool was
no better than keyword search at the protocol's mode-level scoring (two hits each;
two against one when hits must match the evidence). The misses are structured: most (23 of 36) have causes
the protocol did not anticipate, led by evidence that is not in the code at all
(data provenance), and a further 21 failures lie in modes no static rule covers.
This locates the frontier of static detection and motivates checks that inspect data
provenance and run-time behaviour.

\paragraph{Deviations (RQ3)}
(i) The ground truth is one coder's labels reviewed and accepted by the authors,
not two independent codings. (ii) The protocol states that the tool is applied
``to the pipeline corpus from Phase~2''; it was applied to the evaluation set only,
consistent with the partition in Section~\ref{sec:method}\todo[inline]{check label}. (iii) EV14
was restricted to its Python file. (iv) The six CL rules are reported as an extension
beyond the registered FM1--FM4 analysis. (v) Notebooks were converted to scripts for
the Yang et al.\ tool, which analyses one file at a time.
"""
def g(lst, name): return next(r for r in lst if r['name'] == name)
A, Zall = g(E, 'All 10 implemented modes'), g(E, 'All 14 modes')
vals = dict(r14=pc(d['sens_noEV14']['tool_all10'][0],'R'), yfiles=d['yang_files']['total'], yok=d['yang_files']['analysed'], P=63, A=94, NA=42, U=11, n=d['n_cells'], regrows='\n'.join(reg_rows), extrows='\n'.join(ext_rows),
    tP=pc(T[4],'P'), tR=pc(T[4],'R'), tF=pc(T[4],'F1'), nP=pc(N[4],'P'), nR=pc(N[4],'R'), nF=pc(N[4],'F1'),
    c7F=pc(E[2],'F1'), aP=pc(A,'P'), aR=pc(A,'R'), aF=pc(A,'F1'), zR=pc(Zall,'R'))
vals.update({k: v for k, v in pos.items()}); vals.update(aP0=f(A['P']), aR0=f(A['R']), zR0=f(Zall['R']))
open(out, 'w').write(tex % vals); print('written')

"""Cell-level bootstrap for the composite/prime width ratio and the unexplained fraction.
Run from a directory holding ledger_stageA/B.jsonl, traces/, gc_threshold_refit.py and the rows
written by:  python analysis/analyze_width2.py . --json-out width2_rows.json
W = median(composite widths)/median(prime widths), exactly as analyze_width2.py computes it.
S = mean composite shift / mean prime shift (70->99, dex), from gc_threshold_refit.py's own sample (U, dY).
Unit resampled: cell = (modulus, width) pair, jointly for W and S. Seed 0, 1000 resamples."""
import json,sys,collections,contextlib,io,math
import numpy as np
NB=1000
src=open('gc_threshold_refit.py',encoding='utf-8').read()
hook="k0,k1=K[0],K[-1];dY=Y[k1]-Y[k0];m0=C['c']==0;m1=C['c']==1"
assert src.count(hook)==1
src=src.replace(hook,hook+";globals()['_DUMP']=(U,dY)").rstrip()[:-len('sys.exit(main())')]
g={'__name__':'gc'};exec(compile(src,'gc','exec'),g)
with contextlib.redirect_stdout(io.StringIO()): assert g['main']()==0
U,dY=g['_DUMP']
def isp(x): return x>1 and all(x%q for q in range(2,int(x**.5)+1))
rows=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'width2_rows.json'))
sh=collections.defaultdict(lambda:([],[]))      # cell -> (prime dY, composite dY)
for r,d in zip(U,dY): sh[(r['n'],r['dim'])][0 if r['c']==0 else 1].append(d)
wd=collections.defaultdict(lambda:([],[]))      # cell -> (prime w, composite w)
for r in rows: wd[(r['n'],r['d'])][0 if isp(r['n']) else 1].append(r['w'])
cells=sorted(set(sh)|set(wd));nc=len(cells)
def stat(cs):
    pw=[w for c in cs for w in wd[c][0]];cw=[w for c in cs for w in wd[c][1]]
    ps=[x for c in cs for x in sh[c][0]];cs_=[x for c in cs for x in sh[c][1]]
    W=np.median(cw)/np.median(pw);S=np.mean(cs_)/np.mean(ps);return W,S
W0,S0=stat(cells);f0=1-W0/S0
print("cells %d (shift sample %d, width rows %d)"%(nc,len(sh),len(wd)))
print("point: W=%.3f S=%.3f  W/S=%.3f  unexplained=1-W/S=%.3f"%(W0,S0,W0/S0,f0))
rng=np.random.default_rng(0);Ws=[];Ss=[];Fs=[]
for b in range(NB):
    cs=[cells[i] for i in rng.integers(0,nc,nc)];W,S=stat(cs);Ws.append(W);Ss.append(S);Fs.append(1-W/S)
Ws,Ss,Fs=map(np.array,(Ws,Ss,Fs));q=lambda x:np.percentile(x,[2.5,97.5])
print("W 95%% [%.3f, %.3f]"%tuple(q(Ws)));print("S 95%% [%.3f, %.3f]"%tuple(q(Ss)))
print("W/S 95%% [%.3f, %.3f]"%tuple(q(Ws/Ss)));print("unexplained 95%% [%.3f, %.3f]; P(<=0)=%.3f P(>=1)=%.3f"%(*q(Fs),(Fs<=0).mean(),(Fs>=1).mean()))
print("corr(W,S) across resamples %.2f"%np.corrcoef(Ws,Ss)[0,1])
print("P(W<=1.20)=%.3f  P(W>=1.46)=%.3f"%((Ws<=1.2).mean(),(Ws>=1.46).mean()))

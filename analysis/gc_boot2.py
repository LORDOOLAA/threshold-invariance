import json,math,os,sys
import numpy as np
TH=(70,85,90,95,98,99)
PRUNE={'.git','.venv','venv','node_modules','__pycache__','site-packages','.cache','.conda'}
def ip(x): return x>1 and all(x%q for q in range(2,int(math.sqrt(x))+1))
def prm(n,d): return 32*d*d+(2*n+9)*d
def fc(a,t):
    i=np.nonzero(a>=t)[0]
    return int(i[0])+1 if i.size else None
def traces(root):
    o={};nf=0;fs=[]
    for dp,dn,fn in os.walk(root):
        dn[:]=[d for d in dn if d.lower() not in PRUNE]
        if 'trace.npz' in fn: fs.append(os.path.join(dp,'trace.npz'))
    fs.sort(key=lambda f: 0 if 'stageb' in f.lower() else 1)
    for f in fs:
        p=os.path.normpath(f).split(os.sep)
        if 'data' not in p: continue
        r=p[len(p)-2-p[::-1].index('data')]
        if r in o: continue
        try:
            z=np.load(f)
            if 'val_acc' not in z.files: continue
            v=np.asarray(z['val_acc'],float)
        except Exception: continue
        nf+=1
        if v.size>1: o[r]={t:fc(v,t) for t in TH}
    return o,nf
def find():
    for root in (r'C:\Users\DELL\Downloads\gc',r'C:\Research Paper','.'):
        if not os.path.isdir(root): continue
        hits=[]
        for dp,dn,fn in os.walk(root):
            dn[:]=[d for d in dn if d.lower() not in PRUNE]
            for f in fn:
                if f in ('ledger_stageA.jsonl','ledger_stageB.jsonl'):
                    hits.append(os.path.join(dp,f))
        if hits: return hits
    return []
def load(fs):
    R=[];s=set()
    for f in fs:
        for l in open(f,encoding='utf-8'):
            try: r=json.loads(l)
            except Exception: continue
            if r.get('status')!='ok' or r.get('kind')!='task' or r['run_id'] in s: continue
            s.add(r['run_id']);r['c']=0.0 if ip(r['n']) else 1.0;R.append(r)
    return R
M={'A':('ld',),'W':('ld','ln','c'),'S':('ln','lp')}
EX=(('alpha','A',1),('nu','W',2),('g','W',3),('a','S',1),('b','S',2))
def main():
    fs=find()
    if not fs: print('no ledger found'); return 1
    R=load(fs)
    T,nf=traces(r'C:\Research Paper')
    if not nf: T,nf=traces('.')
    ag=tt=0
    for r in R:
        q=T.get(r['run_id'])
        if q:
            ag+=(q.get(98)==r.get('e_val98'))+(q.get(99)==r.get('e_val99'));tt+=2
    print('guard: %d/%d = %.2f%%'%(ag,tt,100.*ag/tt if tt else 0))
    if tt and ag<0.99*tt: print('GUARD FAILED'); return 1
    V={}
    for t in TH:
        d={}
        for r in R:
            v=T.get(r['run_id'],{}).get(t)
            if v: d[r['run_id']]=math.log10(v)
        if len(d)>50: V[t]=d
    K=sorted(V)
    ids=set(r['run_id'] for r in R)
    for k in K: ids&=set(V[k])
    B={r['run_id']:r for r in R}
    U=sorted((B[i] for i in ids),key=lambda r:r['run_id'])
    ck=[(r['n'],r['dim']) for r in U];kk=sorted(set(ck));ci_={k:i for i,k in enumerate(kk)}
    cell=np.array([ci_[k] for k in ck]);nc=len(kk)
    C={'ld':np.array([math.log10(r['dim']) for r in U]),
       'ln':np.array([math.log10(r['n']) for r in U]),
       'lp':np.array([math.log10(prm(r['n'],r['dim'])) for r in U]),
       'c':np.array([r['c'] for r in U])}
    Y={k:np.array([V[k][r['run_id']] for r in U]) for k in K}
    Xs={nm:np.column_stack([np.ones(len(U))]+[C[c] for c in cols]) for nm,cols in M.items()}
    idx=[np.nonzero(cell==c)[0] for c in range(nc)]
    XtX={nm:{c:(Xs[nm][idx[c]].T@Xs[nm][idx[c]]) for c in range(nc)} for nm in M}
    Xty={}
    for k in K:
        for nm in M:
            Xty[(k,nm)]={c:(Xs[nm][idx[c]].T@Y[k][idx[c]]) for c in range(nc)}
    def solve(nm,k,w):
        A=np.zeros_like(XtX[nm][0]);b=np.zeros(Xs[nm].shape[1])
        for c,m in w.items():
            A+=m*XtX[nm][c];b+=m*Xty[(k,nm)][c]
        try: return np.linalg.solve(A,b)
        except Exception: return np.linalg.lstsq(A,b,rcond=None)[0]
    allc=np.arange(nc)
    pt={}
    for k in K:
        for nm in M: pt[(k,nm)]=solve(nm,k,{c:1.0 for c in allc})
    rng=np.random.default_rng(7);NB=1000
    bo={}
    for k in K:
        for nm in M: bo[(k,nm)]=np.zeros((NB,len(pt[(k,nm)])))
    for b in range(NB):
        cs=rng.integers(0,nc,nc)
        w={}
        for c in cs:
            c=int(c); m=len(idx[c])
            cnt=np.bincount(rng.integers(0,m,m),minlength=m).astype(float)
            w[c]=w[c]+cnt if c in w else cnt
        for k in K:
            for nm in M:
                A=np.zeros_like(XtX[nm][0]);bb=np.zeros(Xs[nm].shape[1])
                for c,wt in w.items():
                    A+=XtX[nm][c]*(wt.sum()/len(idx[c]))
                    bb+=Xs[nm][idx[c]].T@(Y[k][idx[c]]*wt)
                try: bo[(k,nm)][b]=np.linalg.solve(A,bb)
                except Exception: bo[(k,nm)][b]=np.linalg.lstsq(A,bb,rcond=None)[0]
    def ci(x): return float(np.percentile(x,2.5)),float(np.percentile(x,97.5))
    print('\nTWO-LEVEL BOOTSTRAP (cells, then seeds within cell), 95 percent')
    print('th   alpha(ld)              nu(ln)                g(class)              a(ln)                 b(lp)')
    for k in K:
        s=[]
        for nm,md,j in EX:
            v=pt[(k,md)][j];lo,hi=ci(bo[(k,md)][:,j])
            s.append('%+.3f[%+.3f,%+.3f]'%(v,lo,hi))
        print('%-4d '%k+' '.join(s))
    print('\nsame run, cell-only bootstrap half-widths for comparison are in the paper; this run is the check.')
    return 0
sys.exit(main())

import json,math,os,sys
import numpy as np
TH=(70,85,90,94,95,98,99)
def ip(x): return x>1 and all(x%q for q in range(2,int(math.sqrt(x))+1))
def prm(n,d): return 32*d*d+(2*n+9)*d
def fc(a,t):
    i=np.nonzero(a>=t)[0]
    return int(i[0])+1 if i.size else None
PRUNE={'.git','.venv','venv','node_modules','__pycache__','site-packages','.cache','.conda'}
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
M={'A':('ld',),'W':('ld','ln','c'),'S':('ln','lp'),'N':('ln','c')}
EX=(('alpha','A',1),('nu','W',2),('g','W',3),('a','S',1),('b','S',2))
PAIRS=[(70,85),(85,90),(90,94),(94,95),(95,98),(98,99),(70,99)]
def main():
    fs=find()
    if not fs:
        print('no ledger_stageA/B.jsonl found'); return 1
    R=load(fs)
    T,nf=traces(r'C:\Research Paper')
    if not nf: T,nf=traces('.')
    ag=tt=0
    for r in R:
        q=T.get(r['run_id'])
        if q:
            ag+=(q.get(98)==r.get('e_val98'))+(q.get(99)==r.get('e_val99'));tt+=2
    print('guard: %d/%d = %.2f%%'%(ag,tt,100.*ag/tt if tt else 0))
    if tt and ag<0.99*tt:
        print('GUARD FAILED, stopping'); return 1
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
    C={'ld':[],'ln':[],'lp':[],'c':[]}
    for r in U:
        C['ld'].append(math.log10(r['dim']));C['ln'].append(math.log10(r['n']))
        C['lp'].append(math.log10(prm(r['n'],r['dim'])));C['c'].append(r['c'])
    C={k:np.array(v) for k,v in C.items()}
    ck=[(r['n'],r['dim']) for r in U];kk=sorted(set(ck));ci_={k:i for i,k in enumerate(kk)}
    cell=np.array([ci_[k] for k in ck]);nc=len(kk)
    modn=np.array([k[0] for k in kk])
    Y={k:np.array([V[k][r['run_id']] for r in U]) for k in K}
    S={}
    for k in K:
        for nm,cols in M.items():
            X=np.column_stack([np.ones(len(U))]+[C[c] for c in cols])
            s=np.zeros((nc,X.shape[1],X.shape[1]));t=np.zeros((nc,X.shape[1]))
            for c in range(nc):
                m=cell==c;Xc=X[m];s[c]=Xc.T@Xc;t[c]=Xc.T@Y[k][m]
            S[(k,nm)]=(s,t)
    def sl(key,cs):
        s,t=S[key];A=s[cs].sum(0);b=t[cs].sum(0)
        try: return np.linalg.solve(A,b)
        except Exception: return np.linalg.lstsq(A,b,rcond=None)[0]
    rng=np.random.default_rng(0);NB=1000
    allc=np.arange(nc)
    pt={k:sl(k,allc) for k in S}
    bo={k:np.zeros((NB,pt[k].size)) for k in S}
    for b in range(NB):
        cs=rng.integers(0,nc,nc)
        for k in S: bo[k][b]=sl(k,cs)
    def ci(x): return float(np.percentile(x,2.5)),float(np.percentile(x,97.5))
    print('\nPAIRED CONTRASTS (same cell resample at both thresholds)')
    print('%-8s %-6s %9s  %-22s %s'%('pair','exp','delta','95% interval','|delta|/own half-width'))
    for (k0,k1) in PAIRS:
        if k0 not in V or k1 not in V: continue
        for nm,md,j in EX:
            d=bo[(k1,md)][:,j]-bo[(k0,md)][:,j]
            lo,hi=ci(d);dp=pt[(k1,md)][j]-pt[(k0,md)][j]
            hw=0.5*(hi-lo)
            print('%-8s %-6s %+9.4f  [%+.4f, %+.4f]      %.1fx'%('%d-%d'%(k0,k1),nm,dp,lo,hi,abs(dp)/hw if hw>0 else 0))
    k0=K[0];k1=K[-1]
    print('\nLEAVE-ONE-MODULUS-OUT (point estimates, g/a/nu at %d and %d)'%(k0,k1))
    mods=sorted(set(modn.tolist()))
    print('%-6s %10s %10s %10s %10s %10s %10s'%('drop','g@%d'%k0,'g@%d'%k1,'a@%d'%k0,'a@%d'%k1,'nu@%d'%k0,'nu@%d'%k1))
    def drop_solve(k,md,j,drop):
        s,t=S[(k,md)];cs=np.array([c for c in allc if modn[c]!=drop])
        A=s[cs].sum(0);b=t[cs].sum(0)
        try: v=np.linalg.solve(A,b)
        except Exception: v=np.linalg.lstsq(A,b,rcond=None)[0]
        return v[j]
    full=[pt[(k0,'W')][3],pt[(k1,'W')][3],pt[(k0,'S')][1],pt[(k1,'S')][1],pt[(k0,'W')][2],pt[(k1,'W')][2]]
    print('%-6s %+10.4f %+10.4f %+10.4f %+10.4f %+10.4f %+10.4f'%('none',*full))
    for m in mods:
        if m not in modn: continue
        row=[drop_solve(k0,'W',3,m),drop_solve(k1,'W',3,m),drop_solve(k0,'S',1,m),
             drop_solve(k1,'S',1,m),drop_solve(k0,'W',2,m),drop_solve(k1,'W',2,m)]
        print('%-6d %+10.4f %+10.4f %+10.4f %+10.4f %+10.4f %+10.4f'%(m,*row))
    return 0
sys.exit(main())

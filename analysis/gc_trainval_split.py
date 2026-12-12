import glob,json,math,os,sys
import numpy as np
TH=(70,85,90,95,98,99)
def ip(x): return x>1 and all(x%q for q in range(2,int(x**.5)+1))
def prm(n,d): return 32*d*d+(2*n+9)*d
def fc(a,t):
    i=np.nonzero(a>=t)[0]
    return int(i[0])+1 if i.size else None
def traces(root):
    o={};nf=0
    fs=glob.glob(os.path.join(root,'**','trace.npz'),recursive=True)
    fs.sort(key=lambda f: 0 if 'stageb' in f.lower() else 1)
    for f in fs:
        p=os.path.normpath(f).split(os.sep)
        if 'data' not in p: continue
        r=p[len(p)-2-p[::-1].index('data')]
        if r in o: continue
        try:
            z=np.load(f)
            if 'val_acc' not in z.files or 'train_acc' not in z.files: continue
            v=np.asarray(z['val_acc'],float);u=np.asarray(z['train_acc'],float)
        except Exception: continue
        nf+=1
        if v.size>1: o[r]={'v':{t:fc(v,t) for t in TH},'u':{t:fc(u,t) for t in TH}}
    return o,nf
def find():
    for root in (r'C:\Users\DELL\Downloads\gc',r'C:\Research Paper','.'):
        g=[x for x in glob.glob(os.path.join(root,'**','ledger_stage*.jsonl'),recursive=True)
           if os.path.basename(x) in ('ledger_stageA.jsonl','ledger_stageB.jsonl')]
        if g: return g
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
M={'W':('ld','ln','c'),'N':('ln','c')}
def main():
    fs=find()
    if not fs:
        print('no ledger_stageA/B.jsonl found'); return 1
    R=load(fs)
    print('ledger %d files, %d task runs'%(len(fs),len(R)))
    T,nf=traces(r'C:\Research Paper')
    if not nf: T,nf=traces('.')
    print('traces %d files, %d with a train and a val curve'%(nf,len(T)))
    V={};G={}
    for t in TH:
        dv={};dg={}
        for r in R:
            q=T.get(r['run_id'])
            if not q: continue
            ev=q['v'][t];eu=q['u'][t]
            if not ev or not eu: continue
            dv[r['run_id']]=math.log10(ev)
            dg[r['run_id']]=math.log10(ev)-math.log10(eu)
        if len(dv)>50: V[t]=dv;G[t]=dg
    K=sorted(V)
    print('thresholds: '+' '.join('%d%%(%d)'%(k,len(V[k])) for k in K))
    ids=set(r['run_id'] for r in R)
    for k in K: ids&=set(V[k])
    B={r['run_id']:r for r in R}
    U=sorted((B[i] for i in ids),key=lambda r:r['run_id'])
    print('sample %d runs, %d cells'%(len(U),len({(r['n'],r['dim']) for r in U})))
    C={'ld':np.array([math.log10(r['dim']) for r in U]),
       'ln':np.array([math.log10(r['n']) for r in U]),
       'c':np.array([r['c'] for r in U])}
    ck=[(r['n'],r['dim']) for r in U];kk=sorted(set(ck));ci_={k:i for i,k in enumerate(kk)}
    cell=np.array([ci_[k] for k in ck]);nc=len(kk)
    YV={k:np.array([V[k][r['run_id']] for r in U]) for k in K}
    YG={k:np.array([G[k][r['run_id']] for r in U]) for k in K}
    X={}
    for nm,cols in M.items():
        X[nm]=(np.column_stack([np.ones(len(U))]+[C[c] for c in cols]),cols.index('c')+1)
    idx=[np.nonzero(cell==c)[0] for c in range(nc)]
    rng=np.random.default_rng(0);NB=1000
    draws=[rng.integers(0,nc,nc) for _ in range(NB)]
    def coef(nm,y,sel=None):
        A,j=X[nm]
        if sel is not None: A=A[sel];y=y[sel]
        return np.linalg.lstsq(A,y,rcond=None)[0][j]
    def ci(x): return np.percentile(x,2.5),np.percentile(x,97.5)
    print('\ndefinition: E_train and E_val are the first epochs at which the train and the val curve')
    print('reach the level. The fit is log10(E) = b0 + b_ld*log10(dim) + b_ln*log10(n) + g*c at each')
    print('level, the same model that gives g in gc_threshold_refit.py. The gap is the per-run')
    print('difference log10(E_val) - log10(E_train), so g_val = g_fit + g_gap exactly on the log scale.')
    print('Intervals are cell bootstrap, 1,000 resamples, seed 0, one shared set of draws.')
    for nm in ('W','N'):
        print('\nmodel %s, covariates %s'%(nm,', '.join(M[nm])))
        print('th   g_val                g_fit                g_gap')
        bo={k:[[],[],[]] for k in K}
        for k in K:
            for cs in draws:
                sel=np.concatenate([idx[c] for c in cs])
                for i,y in enumerate((YV[k],YV[k]-YG[k],YG[k])):
                    bo[k][i].append(coef(nm,y,sel))
        for k in K:
            out=[]
            for i,y in enumerate((YV[k],YV[k]-YG[k],YG[k])):
                lo,hi=ci(bo[k][i]);out.append('%+.4f[%+.4f,%+.4f]'%(coef(nm,y),lo,hi))
            print('%-4d '%k+' '.join(out))
        k0,k1=K[0],K[-1]
        d=[[],[],[]]
        for cs in draws:
            sel=np.concatenate([idx[c] for c in cs])
            for i,y in enumerate((YV[k1],YV[k1]-YG[k1],YG[k1])):
                y0=(YV[k0],YV[k0]-YG[k0],YG[k0])[i]
                d[i].append(coef(nm,y,sel)-coef(nm,y0,sel))
        pt=[coef(nm,YV[k1])-coef(nm,YV[k0]),
            coef(nm,YV[k1]-YG[k1])-coef(nm,YV[k0]-YG[k0]),
            coef(nm,YG[k1])-coef(nm,YG[k0])]
        print('delta %d->%d  g_val %+.4f[%+.4f,%+.4f]  g_fit %+.4f[%+.4f,%+.4f]  g_gap %+.4f[%+.4f,%+.4f]'%(
            k0,k1,pt[0],ci(d[0])[0],ci(d[0])[1],pt[1],ci(d[1])[0],ci(d[1])[1],pt[2],ci(d[2])[0],ci(d[2])[1]))
        sh=[x/y for x,y in zip(d[1],d[0])]
        print('share of the movement from the fitting curve %.4f [%.4f,%.4f]'%(pt[1]/pt[0],ci(sh)[0],ci(sh)[1]))
        print('max |g_val-(g_fit+g_gap)| over the levels %.1e'%max(
            abs(coef(nm,YV[k])-coef(nm,YV[k]-YG[k])-coef(nm,YG[k])) for k in K))
    print('\nconsecutive steps, model W, share of the increment from the fitting curve:')
    for i in range(len(K)-1):
        a,b=K[i],K[i+1]
        s=[]
        for cs in draws:
            sel=np.concatenate([idx[c] for c in cs])
            dv=coef('W',YV[b],sel)-coef('W',YV[a],sel)
            df=coef('W',YV[b]-YG[b],sel)-coef('W',YV[a]-YG[a],sel)
            s.append(df/dv)
        pv=coef('W',YV[b])-coef('W',YV[a]);pf=coef('W',YV[b]-YG[b])-coef('W',YV[a]-YG[a])
        print('  %d->%d  %.3f [%.3f,%.3f]'%(a,b,pf/pv,ci(s)[0],ci(s)[1]))
    print('\nmedian epochs to the crossing, train/val, by class:')
    for k in K:
        out=[]
        for nm,m in (('prime',0.0),('composite',1.0)):
            sel=np.array([r['c']==m for r in U])
            et=10**(YV[k][sel]-YG[k][sel]);ev=10**YV[k][sel]
            out.append('%s %3.0f/%3.0f'%(nm,np.median(et),np.median(ev)))
        print('  %d%%  '%k+'  '.join(out))
    return 0
sys.exit(main())

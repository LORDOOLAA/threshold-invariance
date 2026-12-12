import glob,json,math,os,sys
import numpy as np
TH=(70,85,90,95,98,99,94)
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
            if 'val_acc' not in z.files: continue
            v=np.asarray(z['val_acc'],float)
        except Exception: continue
        nf+=1
        if v.size>1: o[r]={t:fc(v,t) for t in TH}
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
M={'A':('ld',),'W':('ld','ln','c'),'S':('ln','lp'),'N':('ln','c')}
EX=(('alpha','A',1),('nu','W',2),('g','W',3),('a','S',1),('b','S',2))
def main():
    fs=find()
    if not fs:
        print('no ledger_stageA/B.jsonl found'); return 1
    R=load(fs)
    print('ledger %d files, %d task runs, %d moduli (%d prime)'%(
        len(fs),len(R),len({r['n'] for r in R}),len({r['n'] for r in R if r['c']==0})))
    T,nf=traces(r'C:\Research Paper')
    if not nf: T,nf=traces('.')
    print('traces %d files, %d with a val curve'%(nf,len(T)))
    ag=tt=0
    for r in R:
        q=T.get(r['run_id'])
        if q:
            ag+=(q.get(98)==r.get('e_val98'))+(q.get(99)==r.get('e_val99'));tt+=2
    if tt: print('trace vs ledger agreement at 98/99: %d/%d = %.2f%%'%(ag,tt,100.*ag/tt))
    if tt and ag<0.99*tt:
        print('*** trace reader does not reproduce the ledger; stopping'); return 1
    V={}
    for t in TH:
        d={}
        for r in R:
            if T: v=T.get(r['run_id'],{}).get(t)
            else: v=r.get('e_val%d'%t) if t in (98,99) else None
            if v: d[r['run_id']]=math.log10(v)
        if len(d)>50: V[t]=d
    K=sorted(V)
    print('thresholds: '+' '.join('%d%%(%d)'%(k,len(V[k])) for k in K))
    for k in sorted(V):
        vv=[10**x for x in V[k].values()]
        print('  epochs at %d%%: %d..%d'%(k,min(vv),max(vv)))
    ids=set(r['run_id'] for r in R)
    for k in K: ids&=set(V[k])
    B={r['run_id']:r for r in R}
    U=sorted((B[i] for i in ids),key=lambda r:r['run_id'])
    print('sample %d runs, %d cells'%(len(U),len({(r['n'],r['dim']) for r in U})))
    C={}
    for r in U:
        C.setdefault('ld',[]).append(math.log10(r['dim']))
        C.setdefault('ln',[]).append(math.log10(r['n']))
        C.setdefault('lp',[]).append(math.log10(prm(r['n'],r['dim'])))
        C.setdefault('c',[]).append(r['c'])
    C={k:np.array(v) for k,v in C.items()}
    print('corr(log10 width, log10 modulus) = %.2f'%np.corrcoef(C['ld'],C['ln'])[0,1])
    ck=[(r['n'],r['dim']) for r in U];kk=sorted(set(ck));ci_={k:i for i,k in enumerate(kk)}
    cell=np.array([ci_[k] for k in ck]);nc=len(kk)
    Y={k:np.array([V[k][r['run_id']] for r in U]) for k in K}
    mods={}
    for k in K:
        for nm,cols in M.items():
            mods[(k,nm)]=np.column_stack([np.ones(len(U))]+[C[c] for c in cols])
    S={}
    for key,X in mods.items():
        y=Y[key[0]];k=X.shape[1]
        s=np.zeros((nc,k,k));t=np.zeros((nc,k))
        for c in range(nc):
            m=cell==c;Xc=X[m];s[c]=Xc.T@Xc;t[c]=Xc.T@y[m]
        S[key]=(s,t)
    def sl(key,cs):
        s,t=S[key];A=s[cs].sum(0);b=t[cs].sum(0)
        try: return np.linalg.solve(A,b)
        except Exception: return np.linalg.lstsq(A,b,rcond=None)[0]
    rng=np.random.default_rng(0);NB=1000
    allc=np.arange(nc);pt={k:sl(k,allc) for k in S}
    bo={k:np.zeros((NB,pt[k].size)) for k in S}
    for b in range(NB):
        cs=rng.integers(0,nc,nc)
        for k in S: bo[k][b]=sl(k,cs)
    def ci(x): return np.percentile(x,2.5),np.percentile(x,97.5)
    print('\nth   alpha(ld)              nu(ln)                g(class)              a(ln)                 b(lp)')
    for k in K:
        s=[]
        for nm,md,j in EX:
            v=pt[(k,md)];lo,hi=ci(bo[(k,md)][:,j])
            s.append('%+.3f[%+.3f,%+.3f]'%(v[j],lo,hi))
        print('%-4d '%k+' '.join(s))
    print('\nmovement, |delta| / own CI half-width (MOVE if >1):')
    for (k0,k1) in ([(K[i],K[i+1]) for i in range(len(K)-1)]+([(K[0],K[-1])] if len(K)>2 else [])):
        out=[]
        for nm,md,j in EX:
            lo1,hi1=ci(bo[(k1,md)][:,j])
            hw=0.5*(hi1-lo1);dp=pt[(k1,md)][j]-pt[(k0,md)][j]
            out.append('%s %+.3f %s%.1fx'%(nm,dp,'MOVE ' if abs(dp)>hw else 'inside ',abs(dp)/hw))
        print(' %s->%s  '%(k0,k1)+'  '.join(out))
    print('\nwidth term removed (nu without log width):')
    for k in K:
        lo,hi=ci(bo[(k,'N')][:,1]-bo[(k,'W')][:,2])
        hw=0.5*(ci(bo[(k,'W')][:,2])[1]-ci(bo[(k,'W')][:,2])[0])
        dp=pt[(k,'N')][1]-pt[(k,'W')][2]
        print('  %d%%  %+.3f -> %+.3f  delta %+.3f [%+.3f,%+.3f] %.1fx'%(
            k,pt[(k,'W')][2],pt[(k,'N')][1],dp,lo,hi,abs(dp)/hw))
    k0,k1=K[0],K[-1];dY=Y[k1]-Y[k0];m0=C['c']==0;m1=C['c']==1
    rb=np.zeros(NB)
    for b in range(NB):
        cs=rng.integers(0,nc,nc)
        sel=np.concatenate([np.nonzero(cell==c)[0] for c in cs])
        rb[b]=dY[sel][m1[sel]].mean()/dY[sel][m0[sel]].mean()
    lo,hi=ci(rb)
    print('\nthreshold shift %s->%s: mean %+.4f dex, prime %+.4f, composite %+.4f, ratio %.2f [%.2f,%.2f]'%(
        k0,k1,dY.mean(),dY[m0].mean(),dY[m1].mean(),dY[m1].mean()/dY[m0].mean(),lo,hi))
    mv=[]
    for nm,md,j in EX:
        hw=0.5*(ci(bo[(k1,md)][:,j])[1]-ci(bo[(k1,md)][:,j])[0])
        if abs(pt[(k1,md)][j]-pt[(k0,md)][j])>hw: mv.append(nm)
    print('VERDICT %d->%d: %d of 5 exponents move beyond their own interval%s'%(
        k0,k1,len(mv),(' ('+','.join(mv)+')') if mv else ''))
    return 0
sys.exit(main())


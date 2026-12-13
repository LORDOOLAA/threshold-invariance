import glob,json,math,os,sys
import numpy as np
TH=(70,85,88,90,95,98,99)
FIT=(70,85,95,98,99)
HELD=88
X0=1.9924
NB=1000
SEED=0
FROZEN={'alpha':(-1.4627,-0.9891),'nu':(-1.6042,-0.6350),'g':(0.0137,0.0914),
        'a':(-1.6935,-0.6859),'b':(-0.6490,-0.3911)}
PRE={'alpha':-1.2259,'nu':-1.1196,'g':0.0525,'a':-1.1897,'b':-0.5201}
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
def lg(p):
    q=p/100.0
    return math.log(q/(1-q))
def ols(xs,ys,x0):
    n=len(xs);xb=sum(xs)/n;yb=sum(ys)/n
    sxx=sum((x-xb)**2 for x in xs);sxy=sum((x-xb)*(y-yb) for x,y in zip(xs,ys))
    b=sxy/sxx;a=yb-b*xb
    return a,b,a+b*x0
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
        print('*** GUARD FAILED: the reader reproduces the ledger on less than 99 percent of comparisons')
        print('*** the %d percent test is not scored; the guard failure is the reported outcome'%HELD)
        return 1
    if not tt:
        print('*** GUARD NOT RUN: no run carried both a ledger epoch and a trace'); return 1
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
    rng=np.random.default_rng(SEED)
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
    xs=[lg(k) for k in FIT]
    print('\nfit: unweighted least squares of each exponent on logit(level), five levels %s'%(
        ', '.join('%d'%k for k in FIT)))
    print('90 percent dropped (nearest neighbour of the held-out level in logit terms); logit(88) = %.4f'%X0)
    print('  exponent   slope     fit at 88   prereg      diff')
    for nm,md,j in EX:
        ys=[float(pt[(k,md)][j]) for k in FIT]
        a,b,p0=ols(xs,ys,X0)
        print('  %-8s %+9.4f %+11.4f %+11.4f %+9.4f'%(nm,b,p0,PRE[nm],p0-PRE[nm]))
    print('\nheld-out %d percent: measured exponents, cell-bootstrap 95%% intervals (%d draws, seed %d)'%(
        HELD,NB,SEED))
    print('  exponent  measured   95% interval            frozen interval         verdict')
    inside={}
    for nm,md,j in EX:
        v=float(pt[(HELD,md)][j]);lo,hi=ci(bo[(HELD,md)][:,j]);f0,f1=FROZEN[nm]
        inside[nm]=bool(f0<=v<=f1)
        print('  %-8s %+9.4f  [%+8.4f,%+8.4f]   [%+8.4f,%+8.4f]   %s'%(
            nm,v,lo,hi,f0,f1,'inside' if inside[nm] else 'OUTSIDE'))
    gv=float(pt[(HELD,'W')][3]);glo,ghi=ci(bo[(HELD,'W')][:,3])
    pin=inside['g'];plow=bool(glo>0)
    print('\nprimary: measured g %+.4f, 95%% interval [%+.4f,%+.4f]'%(gv,glo,ghi))
    print('  inside the frozen interval [%+.4f,%+.4f]: %s'%(
        FROZEN['g'][0],FROZEN['g'][1],'yes' if pin else 'no'))
    print('  bootstrap lower bound above zero: %s'%('yes' if plow else 'no'))
    n_in=sum(1 for nm,md,j in EX if inside[nm])
    print('secondary: %d of 5 exponents inside their frozen intervals'%n_in)
    if pin and plow: r='HIT'
    elif pin: r='INCONCLUSIVE'
    else: r='MISS'
    print('RESULT at %d percent: %s'%(HELD,r))
    if r=='INCONCLUSIVE':
        print('  measured g inside the interval but its bootstrap lower bound is at or below zero: inconclusive, not a hit')
    if r=='MISS':
        print('  measured g outside the frozen interval: published miss, falsifies logit-linearity of g across 70 to 99 percent')
    return 0
sys.exit(main())

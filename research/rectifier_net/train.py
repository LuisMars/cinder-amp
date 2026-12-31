import sys,os;A,mins,tag=sys.argv[1],float(sys.argv[2]),sys.argv[3];OPT=os.environ.get('OPT','soap');LR=float(os.environ.get('LR','3e-3'));CH=int(os.environ.get('CH','16'));FIL=os.environ.get('FILES','tr tb tc').split();_a=sys.argv
sys.argv=['x',A,'1',tag];sys.path[:0]=['../../engineast'];_o=sys.stdout;src=open('common.py').read().split("if __name__=='__main__':")[0];_m=mins;exec(src);mins=_m;from fnet import *;from soap import SOAP
torch.set_flush_denormal(True);torch.set_num_threads(int(os.environ.get('TH','2')));C.omp_set_num_threads(I(int(os.environ.get('TH','2'))));rng=np.random.default_rng(int(os.environ.get('SEED','1')));fp=FPow(sd)
def PW(u):
    if u.shape[-1]<200000:return fp(u)
    o=[];n=u.shape[-1] # long pieces ten seconds at a time
    for i in range(0,n,480000):a=max(0,i-9600);o.append(fp(u[...,a:min(n,i+480064)])[...,i-a:min(n,i+480000)-a])
    return torch.cat(o,-1)
net=Net16(len(SC),CH)
name=lambda p:os.path.basename(p)[3:-4]
def corr(F):return 30*net(F/SC) # batch x time x inputs
def rn(F,y,u,b,h,lin,m_=None):
    d=conv(corr(F),h);z=PW((u+d)/su)*sy-b;return y+(lin[:,None]*d+(lin[:,None]==0)*z)
def shift(r,t):return torch.tensor(frac(r.numpy(),t).astype(np.float32))
class Ref:pass
def pack(p): # everything lives on disk and is read a clip at a time
    k='c/'+os.path.basename(p)[:-4]
    if not os.path.exists(k+'.ok'):
        F,y,r,u,b,h,lin=load(p);np.save(k+'_F.npy',F.T.contiguous().numpy())
        for n_,z in zip('yrubh',(y,r,u,b,h)):np.save(k+'_%s.npy'%n_,z.numpy())
        open(k+'.ok','w').write(str(float(lin)));del F,y,r,u,b
    g=lambda n_:torch.from_numpy(np.load(k+'_%s.npy'%n_,mmap_mode='c'));y,r,u,b=map(g,'yrub');h=torch.from_numpy(np.load(k+'_h.npy'));lin=float(open(k+'.ok').read());q=Ref();q.n=name(p);q.p=p;q.F=g('F');q.y=y;q.r=r;q.u=u;q.b=b;q.h=h;q.lin=lin;return q
def fitted(y,r):
    y=y.numpy().astype(float);r=r.numpy().astype(float);e=lambda t:(lambda s:((y-(y@s)/(s@s)*s)**2).sum()/(((y@s)/(s@s)*s)**2).sum())(frac(r,t));b=[(e(t),t) for t in np.arange(-4,4.1,.5)];return min(b)
def run(q,n=None):
    n=n or len(q.r)
    with torch.no_grad():return rn(q.F[None,:n],q.y[None,:n],q.u[None,:n],q.b[None,:n],q.h[None],torch.tensor([float(q.lin)]))[0]
if __name__=='__main__':
    ok=lambda p:(os.path.basename(p)[3] in'ROS')==(A=='R') and os.environ.get('ONLY','') in p;T=[pack(p) for k in FIL for p in sorted(glob.glob('d/%s_*.npz'%k)) if ok(p) and not(os.environ.get('SKIP') and os.environ['SKIP'] in p)];V=[pack(p) for p in sorted(glob.glob('d/te_*.npz')) if (os.path.basename(p)[3] in'ROS')==(A=='R')]
    nm=sorted({q.n for q in T});gi=nn.Parameter(torch.zeros(len(nm)));ti=nn.Parameter(torch.zeros(len(nm)))
    # one level per capture, not per file: undo the per-file guess
    raw={q.p:float(np.load(q.p)['r'].std()/q.r.numpy().std()) for q in T}
    for n in nm:
        G=[q for q in T if q.n==n];k=min(raw[q.p] for q in G)
        for q in G:q.k=raw[q.p]/k
    for q in T:q.i=nm.index(q.n);q.sd=float(q.r.std())
    W6=np.load('d/sines_%s.npz'%A);SN=(torch.tensor(W6['F']),torch.tensor(W6['y']),[int(q)//4 for q in W6['f']]);h0=torch.tensor(np.load('d/h1_%s.npy'%('R5' if A=='R' else 'J_P5B6M8T6_MV6_G7')));us=conv(SN[0][...,-1],h0[None]);hs=torch.tensor(frac(h0.numpy(),-1.5).astype(np.float32))[None]
    with torch.no_grad():bs=torch.cat([PW(us[i:i+20]/su)*sy for i in range(0,len(us),20)])
    def false_(ix):
        p=torch.fft.rfft(rn(SN[0][ix],SN[1][ix],us[ix],bs[ix],hs,torch.zeros(len(ix)))[:,4000:]).abs()**2;k=torch.ones_like(p)
        for i,j in enumerate(ix):k[i,::SN[2][j]]=0
        return (p*k).sum(-1)/p.sum(-1)
    P_=list(net.parameters());ema=[p.detach().clone() for p in P_];opt=(SOAP if OPT=='soap' else torch.optim.Adam)(P_,lr=LR);o2=torch.optim.Adam([gi,ti],lr=5e-3)
    Lc,W,Bn=8192,3400,8;spent=0;it=0;log=time.time();hist=[]
    def exam(full=0):
        sv=[p.detach().clone() for p in P_]
        with torch.no_grad():
            for p,e in zip(P_,ema):p.copy_(e)
        o={}
        for q in V:
            y=run(q,None if full else 48000*8)[9600:];o[q.n]=fitted(y,q.r[9600:9600+len(y)]) if full else fitted(y[:48000*6],q.r[9600:9600+48000*6])
        fa=[]
        for i in range(170,200,10):
            with torch.no_grad():fa.append(false_(list(range(i,i+10))))
        with torch.no_grad():
            for p,e in zip(P_,sv):p.copy_(e)
        return o,10*math.log10(torch.cat(fa).mean().item())
    if len(_a)>4:
        s_=torch.load(_a[4]);net.load_state_dict(s_['net']);ema=[p.detach().clone() for p in P_]
        with torch.no_grad():
            for i,n in enumerate(nm):
                if n in s_['g']:gi[i]=s_['g'][n];ti[i]=s_['t'][n]
    while spent<mins*60:
        t=time.time();fr=spent/60/mins;lr=min(1,(it+1)/200)*(1 if fr<.4 else .5*(1+math.cos(math.pi*(fr-.4)/.6))*.98+.02)
        for p in opt.param_groups:p['lr']=LR*lr
        X=[]
        while len(X)<Bn:
            q=T[rng.integers(len(T))];i=int(rng.integers(0,len(q.r)-Lc-W-2))
            if q.r[i+W:i+W+Lc].std()<.12*q.sd:continue
            X.append((q,slice(i,i+W+Lc),slice(i+W,i+W+Lc)))
        ix=torch.tensor([q.i for q,_,_ in X]);r=torch.stack([q.r[k]*q.k for q,_,k in X])+ti[ix,None]*torch.stack([q.k*(q.r[k.start+1:k.stop+1]-q.r[k.start-1:k.stop-1])/2 for q,_,k in X]);r=r*torch.exp(gi[ix])[:,None]
        yh=rn(*[torch.stack([getattr(q,a)[j] for q,j,_ in X]) for a in('F','y','u','b')],torch.stack([q.h for q,_,_ in X]),torch.tensor([float(q.lin) for q,_,_ in X]))[:,W:]
        u,v=esr(yh,r);hist.append(u.detach().mean().item());L=u.mean()+v.mean()
        for n in(256,1024):w=torch.hann_window(n);a=torch.stft(yh,n,n//4,window=w,return_complex=True).abs();z=torch.stft(r,n,n//4,window=w,return_complex=True).abs();L=L+.1*((a-z).abs().sum((1,2))/z.sum((1,2))).mean()
        L=L+1e-3*(gi**2).sum()+1e-3*(ti**2).sum()/9
        if it%4==0:L=L+1.5*false_(rng.integers(0,170,4)).sqrt().mean()
        opt.zero_grad();o2.zero_grad();L.backward();nn.utils.clip_grad_norm_(P_,1.);opt.step();o2.step();it+=1
        with torch.no_grad():
            k=min(.998,it/(it+20))
            for p,e in zip(P_,ema):e.lerp_(p,1-k)
        spent+=min(4,time.time()-t)
        if time.time()-log>float(os.environ.get('LOG','150')):
            o,fa=exam();log=time.time();print(it,'%.1f min'%(spent/60),'studied %.3f'%np.mean(hist[-300:]),'unseen %.4f'%np.mean([e for e,_ in o.values()]),'false %.1f'%fa,' '.join('%s %.3f'%(n[-9:],e) for n,(e,_) in o.items()),flush=True);torch.save({'net':dict(zip([k for k,_ in net.named_parameters()],ema)),'g':dict(zip(nm,gi.tolist())),'t':dict(zip(nm,ti.tolist()))},tag+'.pt')
    o,fa=exam(1);torch.save({'net':dict(zip([k for k,_ in net.named_parameters()],ema)),'g':dict(zip(nm,gi.tolist())),'t':dict(zip(nm,ti.tolist()))},tag+'.pt');print('END',it,'steps, false %.1f'%fa)
    print('level dB',{n:round(8.686*g,2) for n,g in zip(nm,gi.tolist())});print('delay',{n:round(g,2) for n,g in zip(nm,ti.tolist())})
    for q in V:e0=fitted(q.y[9600:],q.r[9600:]);print(q.n.ljust(22),'circuit %.3f'%e0[0],'network %.3f (delay %+.1f)'%o[q.n],flush=True)

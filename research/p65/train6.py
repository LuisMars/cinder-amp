from model6 import *
LAT=json.load(open('data/p65/lat.json'))
mode,mins,tag=sys.argv[1],float(sys.argv[2]),sys.argv[3];init=sys.argv[4] if len(sys.argv)>4 else None
torch.set_num_threads(1);torch.manual_seed(1);rng=np.random.default_rng(1)
def frac(r,t):N=len(r);w=2*np.pi*np.arange(N+1)/(2*N);return np.fft.irfft(np.fft.rfft(r.astype(np.float64),2*N)*np.exp(1j*w*t))[:N]
def load6(p,dl=None):
    d=np.load(p);y=d['y'].astype(np.float64);r=d['r'].astype(np.float64);r=frac(r,LAT[p.split('_',1)[1][:-4]])
    g=(y@r)/(r@r);return 'p',torch.tensor(d['F'].T.copy()),torch.tensor(d['y']),torch.tensor((r*g).astype(np.float32)),torch.tensor(d['h'])
from pw2 import esr as E2
P=sorted(glob.glob('d/t[rb]_*.npz'));_d=np.load([p for p in P if '/tr_' in p][8]);DEL=E2(_d['y'].astype(float)[:FS_] if 0 else _d['y'].astype(float),_d['r'].astype(float))[1]
Q=sorted(glob.glob('d/te_*.npz')+glob.glob('d/eb_*.npz'))
if __name__=='__main__':
    print('delay %.2f'%DEL,len(P),len(Q));own=mode=='own';both=mode in('both','jvm')
    T=[] if mode=='jvm' else [load6(p) for p in P];V=[load6(p) for p in Q if '_Pr3_B6_M6_T6_R8' in p or '_Pr4_B7_M3_T7' in p or '_Pr2_B5_M6' in p or '_Pr5_B6_M6_T6_R8' in p]
    from base import cfg;from chk2 import kn;import base
    c6=cfg({}, {'hf':80});sys.path.insert(0,'../engine')
    D={}
    if not own:
        import subprocess;J=subprocess.Popen(['node','data/p65/srv.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        cj=cfg({}, {}, 'Marshall JVM410H')
        from restv import rest
        for a,c,ns,use in(('p',c6,7,6),('j',cj,5,5)):
            rv=rest(c,ns);i=64;Vb=[]
            for s in range(ns):Vb.append(c[i+4]);i+=8+4*int(c[i+7])
            D[a]=(desc(c,ns,rv,use),torch.tensor([Vb[s]*.2 for s in range(use)],dtype=torch.float32))
        CJ=json.load(open('data/jvm/nn/cal.json'));H5=torch.tensor(np.load('data/p65/h5.npy'))
        def loadj(n):
            d=np.load('data/jvm/nn/P_%s.npz'%n);r=frac(d['r'],CJ['delay'])*CJ['gain'];F=d['F'].copy();F[:,1:]*=np.array([1.4,21,28,63,45.5],np.float32);return 'j',torch.tensor(F.T.copy()),torch.tensor(d['y']*40),torch.tensor(r.astype(np.float32)),H5
        if mode!='p':T+=[loadj('tr_g%d'%g) for g in(1,2,4,5,8,10)]
        VJ=[loadj('va_g%d'%g) for g in(1,5,8)]
    m=Own() if own else Shared(D)
    if init:
        q=torch.load(init);
        if own:
            sd={k:v for k,v in q.items() if k.startswith('net.')};o=m.state_dict()
            for k in sd:
                if sd[k].shape==o[k].shape:o[k]=sd[k]
            m.load_state_dict(o)
        else:m.load_state_dict(q)
    BF=torch.fft.rfftfreq(Lc_:=9000,1/48000);FB=torch.stack([((BF>=z/1.122)&(BF<z*1.122)).float() for z in 80*2**(np.arange(23)/3)]);HW=torch.hann_window(9000);TW=float(os.environ.get('TONE','0'))
    def tone(y,r):f=lambda q:10*torch.log10((torch.fft.rfft(q*HW).abs()**2)@FB.T+1e-6);return (f(y)-f(r)).abs().mean()
    SN=None
    if os.path.exists('sines6.npz'):S6=np.load('sines6.npz');SN=(torch.tensor(S6['F'].transpose(0,2,1).copy()),torch.tensor(S6['y']),[int(f)//4 for f in S6['f']],torch.tensor(S6['h']))
    def out(it,F,y,h,a):
        e=m(F,a)
        if a=='j':e=nn.functional.conv1d(nn.functional.pad(e,(5,5)),TAPJ);return y+conv(e[:,0],h)
        e=conv(nn.functional.pad(e,(0,5)),h)[...,5:];return y+e[:,0]
    def false_(ix):
        p=(torch.fft.rfft(out(0,SN[0][ix],SN[1][ix],SN[3],'p')[:,4000:]).abs()**2);k=torch.ones_like(p)
        for i,j in enumerate(ix):k[i,::SN[2][j]]=0
        return (p*k).sum(-1)/p.sum(-1)
    print(sum(p.numel() for p in m.parameters()),'numbers');LR=float(os.environ.get('LR','4e-3'));opt=torch.optim.AdamW(m.parameters(),LR,weight_decay=1e-4);B,Lc,W=8,9000,3000;spent=0;it=0;best=9
    while spent<mins*60:
        t=time.time();fr=spent/60/mins
        for p in opt.param_groups:p['lr']=LR*min(1,it/200)*(.01+.99*.5*(1+math.cos(math.pi*fr)))
        F=[];Y=[];R=[];a,_,_,_,h0=T[rng.integers(len(T))];ks=[i for i,q in enumerate(T) if q[0]==a];L=0
        for _b in range(2): # two amps settings per step, four clips each
            aa,f,y,r,h=T[ks[rng.integers(len(ks))]];F=[];Y=[];R=[]
            while len(F)<B//2:
                i=int(rng.integers(0,len(r)-Lc-W))
                if r[i+W:i+W+Lc].std()<.15*r.std():continue
                F.append(f[:,i:i+W+Lc]);Y.append(y[i:i+W+Lc]);R.append(r[i+W:i+W+Lc])
            yh=out(it,torch.stack(F),torch.stack(Y),h,aa)[:,W:];r=torch.stack(R);u,v=esr(yh,r);L=L+.5*(u.mean()+v.mean())
            for n in(256,1024):w=torch.hann_window(n);A=torch.stft(yh,n,n//4,window=w,return_complex=True).abs();Z=torch.stft(r,n,n//4,window=w,return_complex=True).abs();L=L+.05*((A-Z).abs().sum()/Z.sum())
        if TW:L=L+TW*tone(yh,r)
        if SN and own and it%2:L=L+1.0*false_(rng.integers(0,200,4)).sqrt().mean()
        opt.zero_grad();L.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();it+=1;spent+=min(4,time.time()-t)
        if it%300==0:
            with torch.no_grad():
                b=np.mean([esr(q[2][None,9600:480000],q[3][None,9600:480000])[0].item() for q in V]);v=[esr(out(0,q[1][None,:,:480000],q[2][None,:480000],q[4],q[0])[:,9600:],q[3][None,9600:480000])[0].item() for q in V];s=np.mean(v)
                vj='' if own else 'jvm %.4f'%np.mean([esr(out(0,q[1][None,:,:480000],q[2][None,:480000],q[4],q[0])[:,9600:],q[3][None,9600:480000])[0].item() for q in VJ])
                fa='false %.1f'%(10*math.log10(false_(list(range(200,240))).mean().item())) if SN and own else ''
            if TW:tn=np.mean([tone(out(0,q[1][None,:,:480000],q[2][None,:480000],q[4],q[0])[:,9600:9600+9000*50].reshape(-1,9000),q[3][9600:9600+9000*50].reshape(-1,9000)).item() for q in V]) if 0 else np.mean([tone(out(0,q[1][None,:,:480000],q[2][None,:480000],q[4],q[0])[0,9600:9600+450000].detach().reshape(-1,9000),q[3][9600:459600].reshape(-1,9000)).item() for q in V]);s=s+TW*tn;vj+=' tone %.2f'%tn
            if s<best or mode=='jvm':best=s;torch.save(m.state_dict(),tag+'.pt')
            print(it,'%.1f min'%(spent/60),'6505 circuit %.4f now %.4f'%(b,s),vj,fa,flush=True)

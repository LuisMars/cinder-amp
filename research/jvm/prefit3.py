from pre import *
sys.path.insert(0,'data/jvm/lib2');from eng_tv import run
from scipy.signal import lfilter
VF=int(sys.argv[4])
EX=['hp','lp','Cp1','Cp2','Cp3','Rs']
VK=['mu','ex','kg','kp','kvb','gs','go']
import cma,warnings
st=int(sys.argv[1]);seed=int(sys.argv[2]);bud=int(sys.argv[3]);SEG=[(1,90.),(5,52.),(10,171.)]
import itertools
X=[(g,*seg(g,s,1.)) for g,s in SEG]
from scipy.fft import rfft,irfft
W_={}
def fast(y,r):
    N=98304;y=y[2400:]*1.;r=r[2400:];w=W_.setdefault('w',2*np.pi*np.arange(N//2+1)/N);A=W_.setdefault('a',aw(np.arange(N//2+1)*FS/N))
    Y=rfft(y,N);R=rfft(r,N);X=R*np.conj(Y);c=irfft(X,N);c=np.r_[c[:60],c[-60:]];i=int(np.argmax(abs(c)));i=i if i<60 else i-120;sg=np.sign(c[i])
    a,b_,d=[(X*np.exp(1j*w*(i+e))).real.sum()*sg for e in(-.5,0,.5)];t=i+.25*(a-d)/(a-2*b_+d+1e-30);t=min(i+1,max(i-1,t));Q=X*np.exp(1j*w*t);o=[]
    for q in(None,A):
        q2=1 if q is None else q*q;p2=(abs(Y)**2*q2).sum();r2=(abs(R)**2*q2).sum();o.append(1-min(1,max(0,(Q.real*q2).sum()*sg)/np.sqrt(p2*r2))**2)
    return o
NB=len(KEY)+3
LIM=dict(Rp1=(82e3,220e3),Rk1=(820,4.7e3),Rk2=(680,4.7e3),Rk3=(1e3,47e3),Rk4=(470,2.7e3),Rg=(47e3,1e6),R4=(47e3,1e6),S3=(47e3,1e6),S4=(47e3,1e6),Pg=(470e3,1e6),Cg=(1e-13,4.7e-9),Cb=(1e-13,4.7e-9),Vb=(270,400),C1=(1e-9,1e-7),C2=(1e-9,1e-7),C3=(1e-9,1e-7),Cs3=(1e-13,4.7e-9),Cs4=(1e-13,4.7e-9))
def full_(z):
    v,lv,G=dec(z[:NB]);
    for a,(lo,hi) in LIM.items():v[a]=min(hi,max(lo,v[a]))
    e=z[NB:NB+6];h=dict(hp=12*np.exp(e[0]),lp=22000,Cp=[60e-12*np.exp(e[i]*1.2) for i in(2,3,4)],go=e[5]*.1)
    t=z[NB+6:NB+13] if VF else np.zeros(7);h['tube']=[np.exp(.08*t[0]),np.exp(.06*t[1]),np.exp(.25*t[2]),np.exp(.3*t[3]),np.exp(.6*t[4]),np.exp(1.*t[5]),.15*t[6]];return v,lv,G,h
def bld(v,h,gp,os_):
    q=build(v,4,gp,os_=os_);i=64;c=[None]*5
    for s_ in range(int(q[1])):
        if s_<3:q[i+3]+=h['Cp'][s_]
        i+=8+4*int(q[i+7])
    q[57:64]=h['tube'];return q
def post(y,h):
    a=np.exp(-2*np.pi*h['hp']/FS);b=np.exp(-2*np.pi*h['lp']/FS);return lfilter([1-b],[1,-b],lfilter([(1+a)/2,-(1+a)/2],[1,-a],y-y[:200].mean()))
def loss(z,full=0):
    try:
        v,lv,G,h=full_(z);o=[]
        for g,x,r in X:
            y=run(x*lv,bld(v,h,G[g],2),os_=2)
            if not np.isfinite(y).all() or y.std()<1e-6:return 9
            y=post(y,h);e1,e2=fast(y,r);o.append((e1**.5+e2**.5,lsd(y,r)))
        o=np.array(o);return o if full else float(o[:,0].mean()+.06*o[:,1].mean()+.004*(np.asarray(z)**2).mean())
    except Exception as e:return 9
if __name__=='__main__':
    t=time.time();z0=np.r_[np.load('q0_1.npy')] if seed<5 else np.load('r%d_%d.npy'%(VF,seed-5));print(loss(z0),time.time()-t,flush=True)
    es=cma.CMAEvolutionStrategy(z0,.3,dict(seed=seed,popsize=14,maxfevals=bud,verbose=-9));b=(9,None);sv='r%d_%d.npy'%(VF,seed)
    while not es.stop():
        Zs=es.ask();L=[loss(z) for z in Zs];es.tell(Zs,L)
        if es.best.f<b[0]:b=(es.best.f,es.best.x.copy());np.save(sv,b[1])
        if es.countiter%10==0:print(es.countiter,'%.3f'%b[0],int(time.time()-t),flush=True)
    print(loss(b[1],1))

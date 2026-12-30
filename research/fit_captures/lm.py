"""Fit part values (as log multipliers) so the circuit's wave matches captures at known knobs."""
from blind import *
import multiprocessing as mp,time
from scipy.signal import resample_poly
xs=np.concatenate([x[int(.1*FS):int(.9*FS)],x[int(1.7*FS):int(2.5*FS)],x[int(3.3*FS):int(4.1*FS)]]);W0=int(.02*FS)
N=len(xs);f=np.fft.rfftfreq(N,1/FS);HP=(f>60)*(f<9000)/(1+(f/3500)**2)**.5*np.minimum(1,f/90)
third=63*2**(np.arange(22)/3)
def cap_s(n):
    p='data/captures/s_%s.npy'%n
    if not os.path.exists(p):a='/tmp/s_%d.wav'%os.getpid();sf.write(a,xs,FS,subtype='FLOAT');subprocess.run(['tools/render','data/captures/'+n+'.nam',a,a+'o.wav'],check=True,capture_output=True);np.save(p,sf.read(a+'o.wav')[0][:N])
    return np.load(p).astype(float)
def res(y,r):
    Y=np.fft.rfft(y)*HP;R=np.fft.rfft(r)*HP;c=np.fft.irfft(R*np.conj(Y),N*4);l=40*4;c=np.r_[c[-l:],c[:l+1]];i=int(np.argmax(np.abs(c)));i=min(max(i,1),len(c)-2);a,b,d=np.abs(c[i-1:i+2]);t=(i-l+.5*(a-d)/(a-2*b+d+1e-30))/4/FS
    Y=Y*np.exp(-2j*np.pi*f*t);g=(R@np.conj(Y)).real/(Y@np.conj(Y)).real;E=np.fft.irfft(g*Y-R,N);E=E/np.sqrt((np.fft.irfft(R,N)**2).mean())
    B=lambda Z:np.array([10*np.log10((np.abs(Z[(f>=q/1.122)&(f<q*1.122)])**2).sum()+1e-20) for q in third]);d=B(Y)-B(R);d-=d.mean()
    return E[::3]*(3/N)**.5,d
def fit(model,names,FIT,TEST,it=7,wt=.02,prior=.06,step=.12,P=2):
    T={n:cap_s(n) for n in FIT+TEST};K=len(names)
    global _one
    def _one(a):n,p=a;e,d=res(model(n,xs*VS,dict(zip(names,p))),T[n]);return e,d
    with mp.Pool(P,initializer=ini) as pool:
        def F(p,S,det=False):
            o=pool.map(call,[(n,p) for n in S])
            if det:return [(round(float((e**2).sum()),4),round(float(np.sqrt((d**2).mean())),2)) for e,d in o]
            return np.concatenate([np.r_[e,wt*d] for e,d in o]+[prior*np.asarray(p)])
        rep=lambda p,s:(print(s,'fit',np.mean(F(p,FIT,1),0).round(3),'test',np.mean(F(p,TEST,1),0).round(3),F(p,TEST,1),flush=True))
        p=np.zeros(K);r=F(p,FIT);c=r@r;rep(p,'start');lam=.03;t=time.time()
        for i in range(it):
            Q=pool.map(call,[(n,p+step*np.eye(K)[k]) for k in range(K) for n in FIT]);m=len(FIT);J=np.array([(np.concatenate([np.r_[e,wt*d] for e,d in Q[k*m:k*m+m]]+[prior*(p+step*np.eye(K)[k])])-r)/step for k in range(K)]).T
            ok=0
            for _ in range(6):
                d=np.clip(np.linalg.solve(J.T@J+lam*np.diag(np.diag(J.T@J)+1e-6),-J.T@r),-.8,.8);q=F(p+d,FIT)
                if q@q<c:ok=c-q@q>2e-3*c;p,r,c=p+d,q,q@q;lam*=.3;break
                lam*=5
            print(i,'%.4f'%c,int(time.time()-t),dict(zip(names,p.round(2))),flush=True)
            if not ok:break
        rep(p,'end')
    return dict(zip(names,p))
def ini():
    import base;base.J=subprocess.Popen(['node','../p65/srv.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def call(a):return _one(a)

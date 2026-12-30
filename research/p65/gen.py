from chk2 import kn;from base import *;sys.path.insert(0,'data/p65/f');import eng_f6 as F6,ctypes as C
from scipy.signal import resample_poly
F6.L.feat.argtypes=[C.c_void_p,C.c_int];Hz={'hf':80}
def feats(x,c):
    c=list(c);c[55]=2;c[56]=1;B=np.zeros((len(x)+64,8),np.float32);F6.L.feat(B.ctypes.data,1);y=F6.run(x.astype(np.float32),c,os_=4).copy();return y,B[:len(x)+32,:7]
def tail(c,n=8192):
    """volts at the seventh valve's grid to speaker output, small signal, everything the engine does to them included"""
    # long noise, strong enough to rise above the solver's rounding, averaged: cross spectrum over spectrum
    c=list(c);c[55]=2;c[56]=1;N=48000*12;e=np.random.default_rng(1).standard_normal(N+100).astype(np.float32)*AMP;F6.L.feat(e.ctypes.data,2);y=F6.run(np.zeros(N,np.float32),c,os_=4).copy().astype(float);F6.L.feat(None,0)
    E=e[15:15+N].astype(float);m=2*n;w=np.hanning(m);X=0;P=0
    for a in range(4800,N-m-10,m//4):A=np.fft.rfft(w*E[a:a+m]);B=np.fft.rfft(w*y[a-5:a-5+m]);X=X+B*np.conj(A);P=P+abs(A)**2
    h=np.fft.irfft(X/P);h=h[:n]*np.r_[np.ones(n//2),np.cos(np.linspace(0,np.pi/2,n//2))**2];return h.astype(np.float32)
AMP=20.
HOLD=[(5,6,5,7,8.0),(6,6,6,8,8.5),(7,3,7,6,8.0)]
TR=[k for k in LD if k[3:] not in HOLD and k[2]!=3];TE=[k for k in LD if k[3:] in HOLD or k[2]==3]
rng=np.random.default_rng(5)
def stim():
    g=sf.read('../web/di_thrash.wav',always_2d=True)[0][:,0];o=[]
    sys.path.insert(0,'data/jvm');from load import get
    j=np.array(get((5,5,5,5),'input'));j=resample_poly(j[44100*16:44100*276].astype(float),160,147)*.12
    names=['chug','thrash','groove','doom','lead','chords'];D=[sf.read('../web/di_%s.wav'%n,always_2d=True)[0][:,0] for n in names if os.path.exists('../web/di_%s.wav'%n)]
    return j,D
def piece(j,D,i,L=36):
    o=[]
    for s in range(L//3):
        if s%2:a=rng.integers(0,len(j)-3*FS);q=j[a:a+3*FS]
        else:d=D[rng.integers(len(D))];n=int(len(d)*.75);a=rng.integers(0,max(1,n-3*FS));q=d[a:a+3*FS]
        q=np.pad(q,(0,3*FS-len(q)))*10**(rng.uniform(-14,6)/20);w=np.ones(len(q));w[:240]=np.linspace(0,1,240);w[-240:]=w[:240][::-1];o.append(q*w)
    return np.clip(np.concatenate(o),-1,1).astype(np.float32)
def make(a):
    n,k,x=a;p='data/p65/d/%s_%s.npz'%(n,nm(k))
    if os.path.exists(p):return
    c=cfg(kn(k),Hz);y,B=feats(x*VS,c);r=cap(k,x,'gen'+n);os.remove('data/p65/r/gen%s_%s.npy'%(n,nm(k)));np.savez(p,y=y,F=B[15:15+len(x)],r=r,h=tail(c));print(n,nm(k),'%.3f %.3f'%(y.std(),r.std()),B.std(0).round(1),flush=True)
if __name__=='__main__':
    import multiprocessing as mp;j,D=stim();print(len(TR),len(TE),len(D));J_=[('tr',k,piece(j,D,i)) for i,k in enumerate(TR)]
    # test riffs: the last quarter of the riffs and the held-back end of the session, never used above
    from load import get;e=resample_poly(np.array(get((5,5,5,5),'input'))[44100*304:44100*312].astype(float),160,147)*.12
    X=np.concatenate([e]+[d[int(len(d)*.75):][:2*FS] for d in D]).astype(np.float32);print('test length',len(X)/FS);J_+=[('te',k,X) for k in LD if k[2] in(3,5) or k[3:] in HOLD]
    with mp.Pool(2) as p:p.map(make,J_,chunksize=1)

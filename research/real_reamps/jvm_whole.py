"""Where the remaining error sits, against recordings of the physical JVM410H. Shipped engine, guitar in, seconds 308 to 316 (never trained or fitted on)."""
import sys;sys.argv=['x','1','x'];sys.path[:0]=['../jvm','../jvm/nn']
from pdata import *;from load import SET,TEST;import importlib.util as U;from scipy.optimize import minimize_scalar as M,minimize
sp=U.spec_from_file_location('eng_a','../../engine/eng.py');A=U.module_from_spec(sp);sp.loader.exec_module(A)
def cfg_(s,net=1,ma=5,pr=4.5,re=3,direct=0):
    J.stdin.write(json.dumps(dict(n='Marshall JVM410H',k=dict(Bass=s[0],Mid=s[1],Treble=s[2],Gain=float(iaud(POT[s[3]])),Master=ma,Presence=pr,Resonance=re),b=dict(power='direct') if direct else {}))+'\n');J.stdin.flush();c=json.loads(J.stdout.readline());c[55]=net;return c
sh=lambda r,t:np.fft.irfft(np.fft.rfft(r,2*len(r))*np.exp(1j*2*np.pi*np.arange(len(r)+1)/(2*len(r))*t))[:len(r)]
def e(y,s):s=s*(y@s)/(s@s);return ((y-s)**2).sum()/(s**2).sum()
def fit_(y,r,b=4):
    y=y[9600:].astype(float);r=r[9600:].astype(float);
    if y@r<0:r=-r
    t=min(np.arange(-b,b+.1,.5),key=lambda t:e(y,sh(r,t)));o=M(lambda q:e(y,sh(r,q)),bounds=(t-.6,t+.6),method='bounded');return o.fun,o.x
def seg(s,w,a=308,L=8):return up(get(s,w)[slice(44100*a,44100*(a+L))]).astype(np.float32)
if __name__=='__main__':
    s=(5,5,5,5);x=seg(s,'input',200,5)*LV;r=seg(s,'speakerout',200,5);f=lambda v:fit_(A.run(x,cfg_(s,1,*np.clip(v,0,10)),os_=2),r)[0]
    G=[(f((m,4.5,3)),m) for m in(1,1.5,2,2.5,3,4,5,6,8)];print('Master scan',[(m,round(q,4)) for q,m in G]);m0=min(G)[1]
    o=minimize(f,(m0,4.5,3),method='Nelder-Mead',options=dict(maxfev=45,initial_simplex=[(m0,4.5,3),(m0*1.25,4.5,3),(m0,7,3),(m0,4.5,6)]));v=np.clip(o.x,0,10);print('knobs that fit the recording: Master %.2f Presence %.2f Resonance %.2f'%tuple(v),'error %.4f'%o.fun,flush=True);np.save('/tmp/mpr.npy',v)
    R=[]
    for s in SET:
        if s[3]==0:continue
        x=seg(s,'input')*LV;p=seg(s,'preamp');r=seg(s,'speakerout');a=fit_(A.run(x,cfg_(s,1,10,direct=1),os_=4),p);b=fit_(A.run(x,cfg_(s,1,*v),os_=4),r);c=fit_(A.run(x,cfg_(s,0,*v),os_=4),r);R.append((s in TEST,a[0],b[0],c[0]));print('B%d M%d T%d G%d'%s,'test' if s in TEST else '    ','preamp %.4f | whole amp %.4f (%+.2f) | whole amp, no network %.4f'%(a[0],*b,c[0]),flush=True)
    R=np.array(R)
    for t in(0,1):print('test' if t else 'other',R[R[:,0]==t].mean(0)[1:].round(4))

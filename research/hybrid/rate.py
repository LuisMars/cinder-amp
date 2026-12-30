exec(open('/tmp/ood.py').read().split("print('chug riff")[0])
t=np.arange(72000)/48000
def ft(c,f,os_=4):
    y=run(.1*np.sin(2*np.pi*f*t),c,os_=os_)[-48000:]*S.windows.blackmanharris(48000);P=abs(np.fft.rfft(y))**2;q=np.zeros(len(P),bool)
    for h in range(1,int(24000/f)+1):a=int(round(h*f));q[max(0,a-6):a+7]=1
    q[:30]=1;return round(float(10*np.log10(P[~q].sum()/P.sum())),1)
from score import align
r=np.load('./P_te_g5.npz');X=r['x'][48000*4:48000*12];Rr=r['r'][48000*4:48000*12].astype(float)
from pw2 import esr
sys.path.insert(0,'.');from pdata import cp,POT
C5=cp(POT[5])
for m,q in((0,1),(1,1),(1,2),(1,4)):
    for os_ in(4,8) if q==2 else (4,):
        c=list(C5);c[55]=m;c[56]=q;a=time.time();y=run(X,c,os_=os_);a=time.time()-a;print('net' if m else 'circuit','rate',q,'os',os_,'ESR %.4f'%10**(esr(y[9600:].astype(float),Rr[9600:])[0]/10),'false',[ft(c,f,os_) for f in(659.3,1318.5,2637,4640)],'load %.0f%%'%(a/8*100),flush=True)

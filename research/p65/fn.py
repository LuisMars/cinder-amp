from chk2 import *;import time
t=np.arange(72000)/48000
def ft(c,f,A,os_=4):
    y=run(A*np.sin(2*np.pi*f*t),c,os_=os_)[-48000:]*S.windows.blackmanharris(48000);P=abs(np.fft.rfft(y))**2;q=np.zeros(len(P),bool)
    for h in range(1,int(24000/f)+1):a=int(round(h*f));q[max(0,a-6):a+7]=1
    q[:30]=1;return round(float(10*np.log10(P[~q].sum()/P.sum())),1)
X=d('thrash',0,6).astype(np.float32)
for m,q in((0,1),(2,1),(2,2),(2,4)):
    c=list(cfg(kn(LD[8]),{'hf':80}));c[55]=m;c[56]=q;a=time.time();run(X*VS,c,os_=4);a=(time.time()-a)/6;print('net' if m else 'circuit',q,'cpu %.2f'%a,'false',[ft(c,f,A) for f in(329.6,659.3,1318.5,2637) for A in(.03,.2)],flush=True)

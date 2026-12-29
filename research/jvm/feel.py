"""How an amp reacts to playing strength, on real amps (captures) and on ours.
A: output level against input level on a real riff. B: 2nd to 5th harmonic at five strengths. C: two-tone mud: difference tones under a low power chord."""
import sys;sys.path.insert(0,'tools')
from fit import *
from scipy import signal as SG
LV=(-36,-30,-24,-18,-12,-6,0);d=ld('chug',0,4)
def comp_(f):
    x=np.concatenate([np.r_[d*10**(l/20),np.zeros(9600)] for l in LV]);y=f(x);n=len(d)+9600;L=np.array([20*np.log10(np.std(c(y[i*n:i*n+len(d)]))+1e-12) for i in range(len(LV))]);return L-L[-1]
T=np.arange(FS)/FS
def harm(f):
    o=[]
    for l in(-42,-30,-18,-9):
        x=np.r_[np.zeros(4800),10**(l/20)*np.sin(2*np.pi*200*T)];y=f(x)[-24000:]*np.hanning(24000);S=abs(np.fft.rfft(y));p=[S[int(200*k/2)-2:int(200*k/2)+3].max() for k in range(1,8)];o+=[20*np.log10(p[k]/p[0]+1e-6) for k in(1,2,3,4)]
    return np.array(o)
def imd(f): # low E and B, as in a power chord
    o=[]
    for l in(-24,-12):
        x=np.r_[np.zeros(4800),10**(l/20)*.5*(np.sin(2*np.pi*82*T)+np.sin(2*np.pi*123*T))];y=c(f(x))[-24000:]*np.hanning(24000);S=abs(np.fft.rfft(y))**2;g=lambda q:S[int(q/2)-1:int(q/2)+2].sum();o.append(10*np.log10((g(41)+1e-20)/(g(82)+g(123)+g(164)+g(205)+g(246))))
    return np.array(o)
def ours(n):q=cfg(n,os_=4);return lambda x:run(x,q,os_=4)
if __name__=='__main__':
    R=['Helga B 5150 BlockLetter - NoBoost','Helga B 6505+ Red ch - NoBoost','Helga B 6534+ NoBoost','Helga B III Red - NoBoost','Phillipe P JVM-OD2-RD-NoDrive-ESR0,003','Tim R 5152 Lead'];have={f[:-4] for f in os.listdir('data/captures')};R=[r for r in R if r in have]+sorted(h for h in have if 'oBoost' in h and h not in R)[:4]
    A=[]
    for n in R:
        f=lambda x:nam(n,x);v=np.r_[comp_(f),harm(f),imd(f)];A.append(v);print(n[:34].ljust(34),np.round(v,0).astype(int),flush=True)
    A=np.array(A);print('spread'.ljust(34),np.round(A.std(0),0).astype(int))
    for n in('Peavey 5150','Soldano SLO-100','Mesa Dual Rectifier','Diezel VH4','Friedman BE-100'):
        f=ours(n);v=np.r_[comp_(f),harm(f),imd(f)];z=(v-A.mean(0))/(A.std(0)+1);print(n.ljust(34),np.round(v,0).astype(int),'rms z %.2f'%np.sqrt((z**2).mean()),flush=True)
    v=A[0];f=ours('Peavey 5150');w=np.r_[comp_(f),harm(f),imd(f)];print('5150 against its own capture, dB:',np.round(w-v,1));print('other real amps against it, rms:',[round(float(np.sqrt(((a-v)**2).mean())),1) for a in A[1:]],'ours',round(float(np.sqrt(((w-v)**2).mean())),1))

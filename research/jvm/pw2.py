import sys;sys.path.insert(0,'tools/w');sys.path.insert(0,'data/jvm')
import numpy as np,json,subprocess
from load import get
from eng import run
from scipy.signal import resample_poly,welch,csd
FS=48000
up=lambda x:resample_poly(x.astype(float),160,147)
S_=subprocess.Popen(['node','tools/srv.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def cfg(n,k={},t=[],p={},b={},os_=4):
    S_.stdin.write(json.dumps(dict(n=n,k=k,t=t,p=p,b=b,os=os_))+'\n');S_.stdin.flush();return json.loads(S_.stdout.readline())
def esr(y,r,filt=None):
    # best gain, sub-sample delay by phase fit is left out: integer lag at 48k plus gain
    N=1<<int(np.ceil(np.log2(2*len(y))));c=np.fft.irfft(np.fft.rfft(r,N)*np.conj(np.fft.rfft(y,N)));c=np.r_[c[:200],c[-200:]];i=int(np.argmax(c));i=i if i<200 else i-400;y=np.roll(y,i);g=(y@r)/(y@y);return 10*np.log10(((r-g*y)**2).sum()/(r@r)),i,g
def fr_(a,b,q=(50,63,80,100,125,160,250,500,1000,2000,4000,6000,8000,11000,14000)):
    f,C=csd(a,b,FS,nperseg=8192);_,A=welch(a,FS,nperseg=8192);H=20*np.log10(abs(C)/A);v=np.array([H[(f>x/1.08)&(f<max(x*1.08,x/1.08+12))].mean() for x in q]);return v-v[7:10].mean()
def esr(y,r,pre=None):
    """error to signal ratio in dB after the best gain and the best (fractional) delay: neither is audible"""
    n=len(y);N=1<<int(np.ceil(np.log2(2*n)));Y=np.fft.rfft(y,N);R=np.fft.rfft(r,N);w=2*np.pi*np.fft.rfftfreq(N)
    if pre is not None:W=pre(np.fft.rfftfreq(N,1/FS));Y=Y*W;R=R*W
    X=R*np.conj(Y);c=np.fft.irfft(X,N);c2=np.r_[c[:300],c[-300:]];i=int(np.argmax(c2));i=i if i<300 else i-600
    d=np.linspace(i-1,i+1,81);v=np.array([(X*np.exp(1j*w*t)).real.sum() for t in d]);t=d[int(np.argmax(v))];E=lambda Q:2*(abs(Q[1:-1])**2).sum()+abs(Q[0])**2
    g=2*(X*np.exp(1j*w*t)).real.sum()/E(Y);D=R-g*Y*np.exp(-1j*w*t);return 10*np.log10(E(D)/E(R)),float(t),float(g)

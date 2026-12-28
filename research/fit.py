import sys;sys.path.insert(0,'w')
import numpy as np,json,soundfile as sf,subprocess,os
from eng import run
from scipy.signal import csd,welch
FS=48000;h=sf.read('../web/c412.wav')[0];from scipy.signal import fftconvolve
c=lambda y:fftconvolve(y,h)[:len(y)]
_s=subprocess.Popen(['node','srv.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def cfg(n,k={},t=[],p={},b={},os_=2):
    _s.stdin.write(json.dumps(dict(n=n,k=k,t=t,p=p,b=b,os=os_))+'\n');_s.stdin.flush();q=json.loads(_s.stdout.readline());q[60]=.9;q[63]=1;q[21]=0;return q
def ld(k,a,b):
    v=sf.read('../web/di_%s.wav'%k)[0];v=v[:,0] if v.ndim>1 else v;return v[int(a*FS):int(b*FS)]
TR=[ld('chug',0,2),ld('lead',1,3)];TE=[ld('thrash',0,2.5),ld('groove',1,3.5),ld('chords',0,2.5)]
def nam(n,x):
    a='i%d.wav'%os.getpid();o=a.replace('/i','/o');sf.write(a,x,FS,subtype='FLOAT');subprocess.run(['nam-render','captures/'+n+'.nam',a,o],capture_output=True,check=True);return sf.read(o)[0][:len(x)]
def res(a,b):
    N=1<<19;X=np.fft.irfft(np.fft.rfft(b,N)*np.conj(np.fft.rfft(a,N)));X=np.r_[X[:100],X[-100:]];i=int(np.argmax(abs(X)));a=np.roll(a,i if i<100 else i-200)
    k=dict(nperseg=2048,noverlap=1536);_,A=welch(a,FS,**k);_,B=welch(b,FS,**k);_,X=csd(a,b,FS,**k);return 10*np.log10((B*(1-abs(X)**2/(A*B+1e-30))).sum()/B.sum())
class Fit:
    def __init__(s,cap,n):s.n=n;s.R=[c(nam(cap,x)) for x in TR];s.E=[c(nam(cap,x)) for x in TE]
    def f(s,v,test=False):
        k={a[2:]:b for a,b in v.items() if a[:2]=='k:'};t=[(a.split(':')[1],int(a.split(':')[2]),b) for a,b in v.items() if a[:2]=='t:'];p={a[2:]:b for a,b in v.items() if a[:2]=='p:'}
        q=cfg(s.n,k,t,p,os_=4 if test else 2);g=10**(v.get('in',0)/20)
        return float(np.mean([res(c(run(x*g,q,os_=int(q[0]))),r) for x,r in zip(TE if test else TR,s.E if test else s.R)]))
    def go(s,v,step,rounds=3):
        v=dict(v);b=s.f(v)
        for r in range(rounds):
            for k in list(step):
                for sg in(1,-1):
                    ok=False
                    while 1:
                        w=dict(v);w[k]=w[k]*step[k]**sg if k[:2] in('t:','p:') else w[k]+sg*step[k]
                        if k[:2]=='k:':w[k]=min(10,max(0,w[k]))
                        if w[k]==v[k]:break
                        e=s.f(w)
                        if e<b-.01:v,b,ok=w,e,True
                        else:break
                    if ok:break
            for k in step:step[k]=step[k]**.5 if k[:2] in('t:','p:') else step[k]/2
        return v,b

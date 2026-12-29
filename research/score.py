"""Scorecard: how far is y from r, in several senses. Every distance is after matching loudness and delay. Lower is better."""
import numpy as np
from scipy import signal as SG
FS=48000
def sos(lo,hi):return SG.butter(3,[lo,hi],'band',fs=FS,output='sos')
def align(y,r):
    N=1<<int(np.ceil(np.log2(2*len(y))));Y=np.fft.rfft(y,N);R=np.fft.rfft(r,N);w=2*np.pi*np.arange(N//2+1)/N;X=R*np.conj(Y);c=np.fft.irfft(X);c=np.r_[c[:480],c[-480:]];i=int(np.argmax(abs(c)));s=np.sign(c[i]);i=i if i<480 else i-960
    v=[(X*np.exp(1j*w*(i+e))).real.sum()*s for e in(-.5,0,.5)];t=i+np.clip(.25*(v[0]-v[2])/(v[0]-2*v[1]+v[2]+1e-30),-1,1);z=np.fft.irfft(Y*np.exp(-1j*w*t))[:len(y)]*s
    return z*np.sqrt((r@r)/(z@z))
def st(x,N):return abs(SG.stft(x,FS,nperseg=N,noverlap=N*3//4)[2])
BANDS=[(60,160),(160,400),(400,1000),(1000,2500),(2500,6000)]
def env(x,lo,hi,f=200):return np.maximum(SG.sosfiltfilt(SG.butter(2,f,fs=FS,output='sos'),abs(SG.hilbert(SG.sosfilt(sos(lo,hi),x)))),1e-9)[::48]
def onsets(r):
    e=20*np.log10(env(r,60,6000,60)+1e-6);d=e[12:]-e[:-12];p,_=SG.find_peaks(d,height=6,distance=90);return p[(p>10)&(p<len(e)-160)]
def score(y,r):
    y=y-y.mean();r=r-r.mean();y=align(y,r);o={}
    # tone: third octave balance
    f,A=SG.welch(y,FS,nperseg=8192);_,B=SG.welch(r,FS,nperseg=8192);q=63*2**(np.arange(22)/3);b=lambda P:10*np.log10([P[(f>=z/1.122)&(f<z*1.122)].sum()+1e-20 for z in q]);d=b(A)-b(B);d-=d.mean();o['tone dB']=np.sqrt((d**2).mean())
    # waveform, phase included
    g=(y@r)/(y@y);o['waveform dB']=10*np.log10(((r-g*y)**2).sum()/(r@r))
    # phase alone: angle left between the two where they are coherent, weighted by energy
    fc,C=SG.csd(y,r,FS,nperseg=4096);_,A=SG.welch(y,FS,nperseg=4096);_,B=SG.welch(r,FS,nperseg=4096);m=(fc>60)&(fc<6000);w=abs(C[m]);o['phase deg']=np.degrees((w*abs(np.angle(C[m]))).sum()/w.sum())
    o['unlinked dB']=10*np.log10((B[m]*(1-abs(C[m])**2/(A[m]*B[m]))).sum()/B[m].sum())
    # spectrograms, short windows for attacks and long ones for decay; the balance is taken out first so this is about time
    for nm,N in(('spectrogram short dB',256),('spectrogram long dB',4096)):
        a,c_=st(y,N),st(r,N);e=c_.max()*10**(-60/20);L=20*np.log10(a+e)-20*np.log10(c_+e);W=c_.mean(1)>c_.mean(1).max()*1e-3;L=L[W]-np.median(L[W],1,keepdims=True);o[nm]=abs(L).mean()
    # attacks: level rise and fall around each pick stroke, per band
    p=onsets(r);E=[]
    for lo,hi in BANDS:
        a,c_=20*np.log10(env(y,lo,hi)),20*np.log10(env(r,lo,hi));ix=p[:,None]+np.arange(-5,150);D=a[ix]-c_[ix];E.append(np.sqrt(((np.median(D,0)-np.median(D))**2).mean()))
    o['attack dB']=float(np.mean(E))
    # flutter inside notes, 20-200 Hz, per band: heard as roughness and fizz
    M=[]
    for lo,hi in BANDS[1:]:
        h=[]
        for x in(y,r):
            e=env(x,lo,hi,400);s=SG.sosfiltfilt(SG.butter(2,[20,200],'band',fs=1000,output='sos'),e);k=SG.sosfiltfilt(SG.butter(2,15,fs=1000,output='sos'),e);L=k>np.percentile(k,40);h.append(20*np.log10(s[L].std()/k[L].mean()))
        M.append(h[0]-h[1])
    o['roughness dB']=float(np.sqrt(np.mean(np.square(M))))
    # shape: skew and peakiness of the wave
    sh=lambda x:np.array([((x/x.std())**3).mean(),20*np.log10(np.percentile(abs(x),99.9)/x.std())]);u=sh(y)-sh(r);o['asymmetry']=abs(u[0]);o['peaks dB']=abs(u[1])
    return {k:float(v) for k,v in o.items()}
def table(rows):
    K=list(next(iter(rows.values())));print(' '*30,*[k[:11].rjust(11) for k in K])
    for n,v in rows.items():print(n[:30].ljust(30),*['%11.2f'%v[k] for k in K])
if __name__=='__main__':
    # do the tests work? plant one fault at a time in a real recording
    import sys;sys.path.insert(0,'data/jvm');from pw2 import up;from load import get
    a=slice(44100*300,44100*308);r=up(get((5,5,5,5),'speakerout')[a]);T={}
    T['same']=score(r*1.7,r)
    T['EQ +3 dB at 3 kHz']=score(SG.lfilter(*(lambda A,w,q:([1+q*A,-2*np.cos(w),1-q*A],[1+q/A,-2*np.cos(w),1-q/A]))(10**(3/40),2*np.pi*3000/FS,np.sin(2*np.pi*3000/FS)/1.4),r),r)
    y=r
    for f in(120,400,1200):t=np.tan(np.pi*f/FS);k=(t-1)/(t+1);y=SG.lfilter([k,1],[1,k],y)
    T['phase only (allpass)']=score(y,r)
    T['phase, room-like smear']=score(SG.lfilter(np.r_[np.zeros(400),1.],[1],r)*.35+SG.lfilter([-.35,*np.zeros(399),1],[1,*np.zeros(399),-.35],r),r)
    e=np.repeat(env(r,60,6000,30),48)[:len(r)];y=r/(e+.02)**.5;T['squashed dynamics']=score(y,r)
    rng=np.random.default_rng(0);T['fizz noise -20 dB']=score(r+SG.sosfilt(sos(2000,7000),rng.standard_normal(len(r)))*abs(r)*.35,r)
    T['harder clipping']=score(np.tanh(2.5*r/r.std()/2),r);T['one-sided clipping']=score(np.where(r>0,np.tanh(r/r.std()/1.2)*r.std()*1.2,r),r)
    n=48;T['soft attack']=score(SG.lfilter(np.ones(n*5)/(n*5),1,np.ones(len(r)))*0+r*np.clip(np.convolve(np.repeat(env(r,60,6000,20),48)[:len(r)],np.r_[np.ones(4800)/4800],'full')[:len(r)]/(e+1e-3),.2,1.3),r)
    table(T)

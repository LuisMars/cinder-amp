import soundfile as sf,numpy as np,librosa
from scipy.signal import correlate,medfilt
FS=48000
def e(z):q=np.sqrt(np.convolve(z*z,np.ones(480)/480,'same'));d=np.maximum(np.diff(q,prepend=0),0);return np.convolve(d,np.hanning(720),'same')[::48]
def off(a,b,w=1100,h=250):
    t=[];o=[]
    for i in range(0,len(a)-w+1,h):
        A=a[i:i+w]-a[i:i+w].mean();B=b[i:i+w]-b[i:i+w].mean();c=correlate(B,A,'full')/np.sqrt((A**2).sum()*(B**2).sum()+1e-20);m=len(A)-1;s=c[m-90:m+91];t.append(i+w/2);o.append(np.argmax(s)-90 if s.max()>.45 else np.nan)
    o=np.array(o,float);k=~np.isnan(o);return np.array(t),medfilt(np.interp(t,np.array(t)[k],o[k]),3)
def fix(L,R):
    for _ in range(3):
        t,o=off(e(L),e(R));on=librosa.onset.onset_detect(y=R.astype(np.float32),sr=FS,hop_length=256,units='samples',backtrack=True);on=np.r_[0,[int(q)-int(.004*FS) for q in on if q>FS*.08 and q<len(R)-FS*.05],len(R)];Y=np.zeros(len(R));n=int(.006*FS)
        for a,b in zip(on[:-1],on[1:]):
            d=0 if a==0 else int(np.interp(a/48,t,o)*.85*48);d2=0 if b==len(R) else int(np.interp(b/48,t,o)*.85*48);p,q=max(a-d,0),min(b-d2,len(R));
            if q-p<3*n:continue
            ln=q-p+(n if q<len(R) else 0);src=R[a:a+ln];src=np.pad(src,(0,ln-len(src)));f=np.ones(ln)
            if p>0:f[:n]=np.linspace(0,1,n)
            if q<len(R):f[-n:]=np.linspace(1,0,n)
            Y[p:p+ln]+=src*f
        R=Y
    t,o=off(e(L),e(R));return R,o

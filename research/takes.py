# Real double tracks: two passes of the same riff by the same player, from the ht1 set of Automated-GuitarAmpModelling (GPL v3)
from diag import *
x,s=sf.read('../y_Automated-GuitarAmpModelling/Data/train/ht1-input.wav');x=resample_poly(x if x.ndim==1 else x[:,0],160,147)
q=np.sqrt(np.convolve(x*x,np.ones(480)/480,'same'));print('noise floor dB %.0f'%(20*np.log10(np.percentile(q,2)/abs(x).max())))
def env(z):e=np.sqrt(np.convolve(z*z,np.ones(144)/144,'same'));d=np.maximum(np.diff(np.log(e+1e-3),prepend=0),0);return np.convolve(d,np.ones(96)/96,'same')[::24]
for nm,s0,lag in(('chug',68.4,9.6),('thrash',87.3,10.43),('doom',109.1,10.01),('groove',50.6,8.34)):
    # exact period from onsets, then start both takes just before a pick attack
    a=env(x[int(s0*FS):int((s0+lag)*FS)]);best=max(range(-160,161),key=lambda d:float((a*env(x[int((s0+lag)*FS)+d*24:int((s0+2*lag)*FS)+d*24])[:len(a)]).sum()));lg=int(lag*FS)+best*24
    i0=int(s0*FS);w=env(x[i0-FS//2:i0+FS//2]);i=i0-FS//2+int(np.argmax(w))*24-int(.012*FS)
    t=[]
    for k in(0,1):
        z=x[i+k*lg:i+k*lg+lg].copy();n=int(.018*FS);f=np.linspace(0,1,n);z[-n:]=z[-n:]*np.sqrt(1-f)+x[i+k*lg-n:i+k*lg]*np.sqrt(f);t.append(z)
    e=[np.corrcoef(env(t[0])[j:j+2000],env(t[1])[j:j+2000])[0,1] for j in range(0,len(t[0])//24-2000,1000)];g=.32/max(abs(t[0]).max(),abs(t[1]).max());sf.write(f'site/di_{nm}.wav',np.stack(t,1)*g,FS,subtype='PCM_16');print(nm,'%.2f s'%(lg/FS),'shift %.0f ms'%(best*.5),'attack match',[round(float(v),2) for v in e],'sample corr %.2f'%np.corrcoef(*t)[0,1])

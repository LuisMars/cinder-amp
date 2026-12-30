"""The page's riffs: single uncut takes, 10 to 15 s. Sources: Marshall JVM 410H Dataset and Guitar-TECHS, both CC BY 4.0."""
import numpy as np,soundfile as sf,zipfile,io,subprocess
from scipy.signal import resample_poly,fftconvolve,butter,sosfiltfilt
FS=48000;D='data/di/';OUT='../../engine/site/'
def cut(k,a,b,pk=.32):
    x=np.load(D+k+'.npy').astype(float);e=np.sqrt(np.convolve(x*x,np.ones(240)/240,'same'));w=lambda t,r:np.arange(int((t-r)*FS)if t>r else 0,min(int((t+r)*FS),len(x)))
    q=w(a,.35);on=np.log(e[q]+1e-3);d=on[480:]-on[:-480];i=q[int(d.argmax())];i=max(0,i-int(.012*FS))
    q=w(b,.35);j=q[int(e[q].argmin())];y=x[i:j].copy();n=int(.004*FS);y[:n]*=np.linspace(0,1,n);n=int(.05*FS);y[-n:]*=np.cos(np.linspace(0,np.pi/2,n))**2
    g=pk/abs(y).max() if pk else 1;return y*g,i,j,e[j]/e.max()
R=[('chug','jtrain',36.0,46.75,.32),('thrash','jtrain',87.0,99.9,.32),('breakdown','jtrain',300.45,314.4,.32),('doom','P3_directinput_01',.05,14.8,.32),('groove','P3_directinput_02',.05,10.5,.32),('rhythm','P3_directinput_07',.05,15.05,.4),('lead','P3_directinput_10',.05,14.2,.3),('chords','P3_directinput_05',.15,14.1,.45)]
for n,k,a,b,pk in R:
    y,i,j,q=cut(k,a,b,pk);sf.write(OUT+'di_%s.wav'%n,y,FS,subtype='PCM_16');print(n,'%.2f s from %.2f'%(len(y)/FS,i/FS),'level at the end %.0f dB'%(20*np.log10(q+1e-9)),'rms %.0f'%(20*np.log10(y.std())))
sf.write('/tmp/c.wav',sf.read(OUT+'di_chug.wav')[0],FS,subtype='FLOAT')
# the JVM410H session: dry guitar at its true level, and the real amp playing it (Bass 5, Middle 5, Treble 5, Gain 5)
y,i,j,q=cut('jtrain',315.0,327.6,None);sf.write(OUT+'di_jvm.wav',y*.1139,FS,subtype='PCM_24')
z=zipfile.ZipFile('../jvm/j.zip');s=sf.read(io.BytesIO(z.read('final/B5_M5_T5_G5/B5_M5_T5_G5-speakerout.wav')),always_2d=True)[0][:,0];s=-resample_poly(s,160,147)[i:j];n=int(.05*FS);s[-n:]*=np.linspace(1,0,n);sf.write(OUT+'ref_jvm.wav',s*.9/abs(s).max(),FS,subtype='PCM_16');print('jvm %.2f s'%(len(y)/FS))
def cap(x,f):sf.write('/tmp/c.wav',x,FS,subtype='FLOAT');subprocess.run(['tools/render',f,'/tmp/c.wav','/tmp/co.wav'],check=True,capture_output=True);return sf.read('/tmp/co.wav')[0][:len(x)]
o=sf.read(D+'old/di_chug.wav')[0][:,0];r=sf.read(D+'old/ref_5150.wav')[0][:,0];B=[]
for f in('Boosted','NoBoost'):
    for gi in(1,.5,2):f_='data/captures/Helga B 5150 BlockLetter - %s.nam'%f;y=cap(o*gi,f_);B.append((np.corrcoef(y[4800:],r[4800:])[0,1],f_,gi))
b=max(B);print(b);y=cap(sf.read(OUT+'di_chug.wav')[0]*b[2],b[1]);sf.write(OUT+'ref_5150.wav',y*.9/abs(y).max(),FS,subtype='PCM_16')

import numpy as np,soundfile as sf,time
from pedalboard import load_plugin
from scipy.signal import resample_poly
x=sf.read('../web/di_chug.wav',always_2d=True)[0][:48000*4,0].astype(np.float32)
for fs,u,dn in((44100,147,160),(48000,1,1),(88200,147,80),(96000,2,1)):
    p=load_plugin('../dpf/bin/Cinder.vst3');z=resample_poly(x,u,dn).astype(np.float32);t=time.time();y=p.process(np.stack([z,z]),fs,buffer_size=512);dt=(time.time()-t)/4;q=y[0][fs//2:];F=np.abs(np.fft.rfft(q))**2;f=np.fft.rfftfreq(len(q),1/fs);print(fs,'rms %.2f'%(20*np.log10(q.std())),[round(10*np.log10(F[(f>=a)&(f<b)].sum()/F.sum()),1) for a,b in((60,150),(150,450),(450,1500),(1500,5000),(5000,12000))],'cpu %.2f'%dt)

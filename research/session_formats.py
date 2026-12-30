"""Session tests for the built plugin. Run from the engine folder: python3 ../research/session_formats.py path/to/Cinder.vst3"""
import numpy as np,soundfile as sf,time
from pedalboard import load_plugin
import sys;V=sys.argv[1];P=load_plugin(V);x=sf.read('../web/di_chug.wav',always_2d=True)[0][:,0].astype(np.float32)
db=lambda y:20*np.log10(np.std(y)+1e-9);go=lambda p,x,fs=48000,n=512,**k:p.process(np.stack([x,x]),fs,buffer_size=n,**k)
P.room=0
r=go(P,x)[0]
for n in(1,16,32,64,100,441,1024,2048,8192):
    m=len(x) if n>8 else 24000;P.reset();y=go(P,x[:m],n=n)[0];print('buffer',n,'null vs 512: %.1f dB'%(db(y-r[:m])-db(r[:m])))
from scipy.signal import resample_poly
for fs,a,b in((44100,147,160),(88200,147,80),(96000,2,1),(192000,4,1)):
    z=resample_poly(x,a,b).astype(np.float32);P.reset();y=go(P,z,fs)[0];w=resample_poly(y,b,a);m=min(len(w),len(r));
    import numpy.fft as F
    A=abs(F.rfft(w[:m]))**2;B=abs(F.rfft(r[:m]))**2;f=F.rfftfreq(m,1/48000);print(fs,'finite',np.isfinite(y).all(),'level diff %.2f'%(db(w)-db(r)),'bands',[round(10*np.log10(A[(f>l)&(f<h)].sum()/B[(f>l)&(f<h)].sum()),2) for l,h in((60,200),(200,800),(800,3000),(3000,9000))])
P.reset()
# state
names=list(P.parameters);print(len(names),'parameters')
Q=load_plugin(V)
P.reset();P.second_mic=[q for q in P.parameters['second_mic'].valid_values if 'DV' in str(q)][0];P.mic_blend=7;P.chug_control=8;P.low_cut_hz=95;P.gain=7
go(P,x);a=go(P,x)[0];Q.raw_state=P.raw_state;b=go(Q,x)[0];b2=go(Q,x)[0];print('state restore null %.1f dB, blend %s cut %s'%(db(a-b2)-db(a),Q.mic_blend,Q.low_cut_hz))
# immediate offline render right after topology change
Q=load_plugin(V);k='power_amp';v=[q for q in Q.parameters[k].valid_values];cur=getattr(Q,k);go(Q,x[:4800]);new=v[3] if v[3]!=cur else v[4];setattr(Q,k,new);y=go(Q,x,reset=False)[0]
R=load_plugin(V);setattr(R,k,new);go(R,np.zeros(48000,np.float32));z=go(R,x)[0];L=31;y=y[L:];z=z[:len(y)];s=slice(24000,None) # reset=False is not latency compensated
print('after swap vs settled: first 0.5 s %.1f dB, rest %.1f dB'%(db(y[:24000]-z[:24000])-db(z[:24000]),db(y[s]-z[s])-db(z[s])))
# hostile input
for n,u in(('nan',np.full(4800,np.nan,np.float32)),('+40 dB',x[:48000]*100),('dc 1',np.ones(48000,np.float32))):
    y=go(Q,u,reset=False);print(n,'finite',np.isfinite(y).all(),'peak %.2f'%np.nanmax(abs(y)));y=go(Q,x[:96000],reset=False);print('   recovers %.1f dB'%db(y[0][48000:]))
I=[load_plugin(V) for _ in range(8)];t=time.time()
for p in I:go(p,x[:48000*2],n=128)
print('8 instances: %.0f%% of one core each'%((time.time()-t)/16*100))

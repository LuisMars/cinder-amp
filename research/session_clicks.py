"""Session tests for the built plugin. Run from the engine folder: python3 ../research/session_clicks.py path/to/Cinder.vst3"""
import numpy as np,soundfile as sf,time,sys
from pedalboard import load_plugin
P=load_plugin(sys.argv[1]);fs=48000
x=sf.read('../web/di_chug.wav',always_2d=True)[0][:,0].astype(np.float32)
def play(ev,n=128,sec=4,src=x,times=False):
    P.reset();o=[];T=[];k=0
    for i in range(0,int(sec*fs),n):
        while k<len(ev) and ev[k][0]*fs<=i:
            ev[k][1]();k+=1
        b=src[i:i+n];t=time.perf_counter();o.append(P.process(np.stack([b,b]),fs,buffer_size=n,reset=False));T.append(time.perf_counter()-t)
    return np.concatenate(o,1),np.array(T)*1e3
def S(k,v):return lambda:setattr(P,k,v)
names=list(P.parameters);print(names)
def click(y,t,w=.03): # biggest second difference around the change against the rest
    d=abs(np.diff(y[0],2));a=int(t*fs);return d[a-200:a+int(w*fs)].max()/np.percentile(d,99.9)
base={k:getattr(P,k) for k in names}
print('budget per 128 block: 2.67 ms')
y,T=play([]);print('steady: median %.2f ms, 99%% %.2f, max %.2f'%(np.median(T[50:]),np.percentile(T[50:],99),T[50:].max()))
sine=(.03*np.sin(2*np.pi*110*np.arange(fs*4)/fs)).astype(np.float32)
for k,vals in (('pre_gain',(5,9)),('master',(3.5,6)),('treble',(7.5,2)),('output_db',(base['output_db'],base['output_db']-12)),('input_trim_db',(0,-12)),('mud_cut',(1.5,8)),('room',(3,8)),('chug_control',(6,0)),('low_cut_hz',(70,180)),('high_cut_hz',(10500,5000)),('interface_level_dbu',(12,18)),('second_mic',None),('mic_blend',(4,9)),('pedal',None),('cab',None),('power_amp',None),('tube_2',None),('quality',None)):
    kk=[q for q in names if q.replace('_','')==k or q==k];
    if not kk:kk=[q for q in names if k in q]
    kk=kk[0];old=getattr(P,kk)
    if vals is None:
        V=[q for q in P.parameters[kk].valid_values if q!=old];new=V[len(V)//2]
    else:new=vals[1]
    try:y,T=play([(1.5,S(kk,new))],src=sine);b=int(1.5*fs/128);print(kk.ljust(18),str(new)[:22].ljust(23),'click ratio %.1f'%click(y,1.5),'| slowest block %.1f ms'%T[b-2:b+40].max(),'| gap below -20 dB: %d ms'%(1000/fs*(np.abs(np.convolve(abs(y[0]),np.ones(480)/480,'same'))[int(1.45*fs):int(1.9*fs)]<.1*abs(y[0]).mean()).sum()))
    except Exception as e:print(kk,e)
    setattr(P,kk,old)
# same automation, different buffer sizes
def au(n):
    ev=[(1+i*.02,S(names[[q.replace('_','') for q in names].index('gain')] if 'gain' in names else 'gain',5+i*.05)) for i in range(60)];return play(ev,n=n)[0][0]
print('latency reported',getattr(P,'reported_latency_samples',None))
z,T=play([],src=np.zeros(fs*4,np.float32));print('silent input: median %.2f ms'%np.median(T[50:]))

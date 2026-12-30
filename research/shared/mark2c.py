"""Our Mark IIC+ against a GuitarML model of a real one with a Drive knob (direct out). 44.1 kHz."""
import sys,json;sys.path[:0]=['../p65','../jvm','../../engine'];import numpy as np,torch,soundfile as sf
from base import cfg;from eng import run;from score import score;from scipy.signal import resample_poly
d=json.load(open('data/ToneLibrary/Proteus/Mesa_IICplus_DriveKnob_DirectOut.json'));m=torch.nn.LSTM(2,40,batch_first=True);q=torch.nn.Linear(40,1);s=d['state_dict'];m.load_state_dict({k[4:]:torch.tensor(v) for k,v in s.items() if k.startswith('rec')});q.load_state_dict({k[4:]:torch.tensor(v) for k,v in s.items() if k.startswith('lin')})
D=lambda n,a,b:sf.read('../../engine/site/di_%s.wav'%n,always_2d=True)[0][int(a*48000):int(b*48000),0]
x=np.concatenate([D('chug',0,1.3),D('thrash',0,1.3),D('lead',0,1.4)]).astype(np.float32);x4=resample_poly(x,147,160).astype(np.float32)
for dk in(0,.25,.5,.75,1):
    with torch.no_grad():z=torch.stack([torch.tensor(x4),torch.full((len(x4),),float(dk))],1)[None];r=(q(m(z)[0])[0,:,0]+torch.tensor(x4)).numpy()
    r=resample_poly(r,160,147)[:len(x)].astype(float);b=None
    for g in(2,4,7,10):
        for v in(3,6):
            y=run(x,cfg({'Lead drive':g,'Volume':v},{'gate':0},'Mesa Mark IIC+'),os_=2).astype(float);n=min(len(y),len(r));e=score(y[:n],r[:n])
            if b is None or e['unlinked dB']<b[0]['unlinked dB']:b=(e,g,v)
    e,g,v=b;print('real Drive %.0f%%'%(dk*100),'best ours: Lead drive %g Volume %g'%(g,v),'unlinked %.1f attack %.2f roughness %.2f tone %.1f'%tuple(e[k] for k in('unlinked dB','attack dB','roughness dB','tone dB')),flush=True)

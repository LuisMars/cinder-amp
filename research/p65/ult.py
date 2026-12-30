import sys,os,json,re;sys.path[:0]=['tools','data/p65']
import numpy as np,soundfile as sf
from base import cfg as bc
s=open('tools/pop.py').read();i=s.index('B=[50');j=s.index('def popstat')
FS=48000
from scipy.signal import fftconvolve,welch;from scipy import signal as SG
sys.path.insert(0,'../engine');import importlib.util as U
sp=U.spec_from_file_location('ee','../engine/eng.py');E_=U.module_from_spec(sp);sp.loader.exec_module(E_);run=E_.run
def ld(k,a,b):return sf.read('../web/di_%s.wav'%k,always_2d=True)[0][int(a*FS):int(b*FS),0].astype(np.float32)
V=sf.read('../web/v30.wav',always_2d=True)[0][:,0];cv=lambda y:fftconvolve(y,V)[:len(y)]
exec(s[i:j]);A=np.load('tools/pop.npz')['A'];md=np.median(A,0);sd=np.maximum(A.std(0),.3)
D=[ld('chug',0,3),ld('thrash',0,3)]
Z=lambda q,o=2:(np.mean([feat(cv(run(x,q,os_=o))) for x in D],0)-md)/sd
def show(n,z):print(n.ljust(26),'rms z %.2f worst %.1f (%s)'%(np.sqrt((z**2).mean()),abs(z).max(),N[int(abs(z).argmax())]),' '.join('%.1f'%v for v in z),flush=True)
P={p['name']:p for p in json.loads(os.popen('node -e "console.log(JSON.stringify(require(\'../engine/parts.js\').PRESETS))"').read())}
if __name__=='__main__':
    for n in('Cinder Ultimate','Cinder Tar','Cinder Flare','Peavey 5150, boosted'):show(n,Z(bc({'Gate':0},{'gate':0},n)))
    for i,a in enumerate(A[:4]):show('real '+CAP[i][8:30],(a-md)/sd)
    t=P['Peavey 5150']['tubes'];b=dict(tubes=t,stack='p5150',at=6,follower=0,master=0,power='engl',eq=1,vb=390,hf=80,boost='od',gate=0,cab='v30')
    K=['Boost drive','Boost tone','Boost level','Pre gain','Treble','Mid','Bass','Post gain','Presence','Depth punch','80 Hz','240 Hz','750 Hz','2.2 kHz','6.6 kHz']
    u0=np.array([2,5,6,4.5,5,4,4,3,5,5,5,4.5,5,5,5.]);lo=np.array([0,2,3,3,1,1,0,1,0,1,3,2,3,3,3.]);hi=np.array([6,9,9,7,9,9,8,6,9,9,8,7,7.5,7.5,7.5])
    from scipy.optimize import least_squares
    for pw in('engl','peavey','diezel'):
        b['power']=pw;KK=[k if k!='Depth punch' else {'engl':'Depth punch','peavey':'Resonance','diezel':'Deep'}[pw] for k in K];f=lambda v:np.r_[Z(bc({**dict(zip(KK,map(float,v))),'Gate':0},b,'Peavey 5150')),.12*(v-u0)]
        o=least_squares(f,u0,bounds=(lo,hi),diff_step=.06,max_nfev=6);show('5150 front + '+pw,f(o.x)[:len(md)]);print(dict(zip(KK,o.x.round(1).tolist())),flush=True)

"""Each Cinder amp as it is, and on a power stage checked against real recordings. The free power knobs are set so the two have the same overall tone."""
import sys;sys.path.insert(0,'../rectifier_net');import rgen;from rgen import *;sys.path.insert(0,'../../engine');import importlib.util as U;from scipy.signal import fftconvolve;from scipy.optimize import minimize
sp=U.spec_from_file_location('eng_a','../../engine/eng.py');A=U.module_from_spec(sp);sp.loader.exec_module(A);import json
P=json.loads(subprocess.check_output(['node','-e',"const P=require('../../engine/parts.js');console.log(JSON.stringify(P.PRESETS.filter(p=>/Cinder/.test(p.name))))"]))
P={p['name']:p for p in P};C={k:sf.read('../../engine/site/%s.wav'%k)[0] for k in('v30','c412')}
RF={'Cinder Ultimate':'chug','Cinder Tar':'doom','Cinder Flare':'lead'};ALT={'Cinder Ultimate':'jvm','Cinder Tar':'rect','Cinder Flare':'jvm'}
F=[(80,125),(125,200),(200,400),(400,800),(800,1600),(1600,3200),(3200,6400)]
def B(y):return np.array([10*np.log10((S.sosfilt(S.butter(3,q,'band',fs=FS,output='sos'),y)**2).mean()+1e-12) for q in F])
def ren(n,over,kn,x,os_=2):
    p=P[n];c=cfg({**p['knobs'],**kn,'Gate':0},{k:v for k,v in {**p,**over}.items() if k not in('knobs','name','note','riff')},n);y=A.run((x*4.36*.2294).astype(np.float32) if 0 else x.astype(np.float32),c,os_=os_).astype(float);return fftconvolve(y,C.get(p['cab'],C['v30']))[:len(y)],c
if __name__=='__main__':
    out={}
    for n in P:
        x=sf.read('../../engine/site/di_%s.wav'%RF[n],always_2d=True)[0][:,0];q=x[FS:FS*5];t=B(ren(n,{},{},q)[0]);t-=t.mean();o={'power':ALT[n],'valve':''}
        K=['Master','Presence']+(['Resonance'] if ALT[n]=='jvm' else []);old=P[n]['knobs'];K=[('Post gain' if k=='Master' and 'Post gain' in old else k) for k in K]
        def f(v):
            v=np.clip(v,.3,9.7);v[0]=max(v[0],2);b=B(ren(n,o,dict(zip(K,v)),q)[0]);b-=b.mean();return ((b-t)**2).mean()**.5
        z0=[old.get(K[0],4),4.5]+[4]*(len(K)-2);r=minimize(f,z0,method='Nelder-Mead',options=dict(maxfev=36,initial_simplex=[z0]+[[a+(2 if i==j else 0) for j,a in enumerate(z0)] for i in range(len(z0))]));v=np.clip(r.x,.3,9.7);v[0]=max(v[0],2);out[n]=dict(zip(K,v.round(1).tolist()));print(n,'net',cfg.__name__,ren(n,o,out[n],q[:4800])[1][55],ALT[n],out[n],'tone difference %.1f dB rms'%r.fun,'(untouched %.1f)'%f(z0),flush=True)
    json.dump(out,open('out/frank.json','w'))

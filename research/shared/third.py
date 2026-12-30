"""The shared network on amps it was never trained on. Only gain and input level are matched, and 'unlinked' ignores EQ."""
import sys;TG=sys.argv[1];sys.argv=['x','both','0','_x']
sys.path[:0]=['../p65','../jvm','../jvm/nn']
import torch,numpy as np,ctypes as C,json,subprocess,os,soundfile as sf
from model6 import *;import importlib.util as U
from restv import rest;from base import cfg
sp=U.spec_from_file_location('ez','./z/eng.py');E=U.module_from_spec(sp);sp.loader.exec_module(E);NB=E.L.nnwbuf;NB.restype=C.POINTER(C.c_float);SB=E.L.scbuf;SB.restype=C.POINTER(C.c_float)
from score import score
q=torch.load('../p65/%s.pt'%TG);hy=lambda d:torch.tanh(d@q['hy.0.weight'].T+q['hy.0.bias'])@q['hy.2.weight'].T+q['hy.2.bias']
def vb(c,use):
    i=64;V=[]
    for s in range(int(c[1])):V.append(c[i+4]);i+=8+4*int(c[i+7])
    return np.array(V[:use])*.2
def load(c,k):
    ns=int(c[1]);use=5 if k==1 else 6;d=desc(c,ns,rest(c,ns),use);A=torch.cat([q['x'][:,None],hy(d).T],1);w=[]
    f=lambda n:torch.einsum('oic,ij->ojc',q[n],A)[:,:,0].numpy().T.ravel();P=lambda n,b=1:w.extend([q['net.%s.weight'%n][:,:,0].numpy().T.ravel()]+([q['net.%s.bias'%n].numpy()] if b else []))
    w.append(f('net.inp.weight'));w.append(q['net.inp.bias'].numpy())
    for l in range(10):
        cv=q['net.cv.%d.weight'%l].numpy();[w.append(cv[:,:,j].T.ravel()) for j in range(3)];w.append(q['net.cv.%d.bias'%l].numpy());w.append(f('net.mx.%d.weight'%l));P('rs.%d'%l);P('sk.%d'%l,0)
    P('o1');w+=[q['net.out.weight'][0,:,0].numpy(),q['net.out.bias'].numpy()];w=np.concatenate(w).astype(np.float32);C.memmove(NB(k),w.ctypes.data,w.nbytes);s=(1/vb(c,use)).astype(np.float32);b=SB()
    for i,v in enumerate(s):b[(k-1)*7+i]=v
def go(x,c,k,on,os_=2):
    c=list(c);c[55]=0
    if on:load(c,k);c[55]=k
    return E.run(x,c,os_=os_)
FS=48000;D=lambda n,a,b:sf.read('../../engine/site/di_%s.wav'%n,always_2d=True)[0][int(a*FS):int(b*FS),0]
x=np.concatenate([D('chug',0,1.3),D('thrash',0,1.3),D('lead',0,1.4)]).astype(np.float32)
def nam(n):
    p='./r_%s.npy'%n.replace(' ','_')
    if not os.path.exists(p):sf.write('/tmp/zz.wav',x,FS,subtype='FLOAT');subprocess.run(['tools/render','data/captures/'+n+'.nam','/tmp/zz.wav','/tmp/zo.wav'],check=True,capture_output=True);np.save(p,sf.read('/tmp/zo.wav')[0][:len(x)])
    return np.load(p).astype(float)
if __name__=='__main__':
    from base import LD,cap,VS;from chk2 import kn
    # sanity: the two amps it was trained on
    P=np.load('../jvm/nn/P_te_g6.npz');X,R=P['x'][FS*4:FS*8],P['r'][FS*4:FS*8].astype(float);from pdata import cp,POT;c=cp(POT[6]);print('JVM gain 6',['%.1f'%score(go(X,c,1,m)[4800:].astype(float),R[4800:])['waveform dB'] for m in(0,1)],flush=True)
    k=LD[8];X=D('thrash',3,7).astype(np.float32);r=cap(k,X,'real_t').astype(float);c=cfg(kn(k),{'hf':80});print('6505',['%.1f'%score(go(X*VS,c,2,m)[4800:].astype(float),r[4800:])['waveform dB'] for m in(0,1)],flush=True)
    for n,a,kn_ in(('Tim R JCM2000 L2 G6','Marshall JCM2000 DSL','Gain'),('Tim R JCM2000 L2 G8','Marshall JCM2000 DSL','Gain'),('Tim R Jet City G4','Soldano SLO-100','Gain'),('Tim R Jet City G6','Soldano SLO-100','Gain'),('Helga B 5150 BlockLetter - NoBoost','Peavey 5150','Pre gain')):
        r=nam(n);o=[]
        for m in(0,1):
            b=None
            for g in(2,3.5,5,7,9):
                for i in(-12,-6,0,6):
                    s=score(go(x*10**(i/20),cfg({kn_:g,'Gate':0},{'boost':'none','gate':0,**({'hf':80} if 'Pea' in a else {})},a),2 if 'Pea' in a else 1,m),r)
                    if b is None or s['unlinked dB']<b[0]['unlinked dB']:b=(s,g,i)
            o.append(b)
        print(n.ljust(36),*['%s: unlinked %.1f attack %.2f roughness %.2f (gain %g, in %+d)'%(('circuit','golden')[j],b[0]['unlinked dB'],b[0]['attack dB'],b[0]['roughness dB'],b[1],b[2]) for j,b in enumerate(o)],sep=' | ',flush=True)

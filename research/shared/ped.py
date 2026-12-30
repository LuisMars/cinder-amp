import sys;sys.path[:0]=['.'];import numpy as np,ctypes as C,json,subprocess
sys.path.append('../p65');import eng;assert '/ts/' in eng.__file__
from base import cfg
L=eng.L;L.pset.argtypes=[C.c_double]*6;d=np.load('ts.npz');X,P,Y=d['x'],d['p'],d['y'];cb=L.cfgbuf();c0=cfg({'Gate':0},{'boost':'od','gate':0,'power':'direct'},'Cinder Ultimate');LAT=31
def run(x,dr,tn,lv=1.,gi=1.,p=(2.5e-9,.0475,51e3,500e3,20e3,220)):
    c=list(c0);c[0]=4;c[17]=1;c[18]=dr;c[19]=tn;c[20]=lv;c[21]=0
    for i,a in enumerate(c):cb[i]=a
    L.pset(*p);assert L.init(44100.);y=np.r_[x*gi/4.36,np.zeros(LAT+1)].astype(np.float32);L.process(y.ctypes.data_as(C.POINTER(C.c_float)),len(y),-1);return y[LAT:LAT+len(x)]
aud=lambda x:(10**(2*x)-1)/99
def esr(f,ix,**k):
    n=e=0;o=[]
    for i in ix:
        y=f(X[i],P[i]);a,b=y[900:],Y[i][900:];o.append((a,b))
    return o

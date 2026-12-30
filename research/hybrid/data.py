import sys,os,json,subprocess,ctypes,numpy as np
sys.path.insert(0,'../jvm');sys.path.insert(0,'.')
import eng_nn;from eng_nn import L,LAT
from pw2 import up;from load import get
C=ctypes;L.states.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int]
J=subprocess.Popen(['node','../jvm/srv3.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
iaud=lambda r:np.log10(1+99*r)/2*10;pot=[.0165,.2051,1.];LV=.114
gk=lambda g:float(iaud(np.exp(np.interp(g,[1,5,10],np.log(pot))))) if g else 0.
def comp(B,M,T,g):J.stdin.write(json.dumps(dict(n='Marshall JVM410H',k=dict(Bass=B,Mid=M,Treble=T,Gain=gk(g),Master=10),b=dict(power='direct')))+'\n');J.stdin.flush();return json.loads(J.stdout.readline())
def render(x,c,K=5):
    b=L.cfgbuf();
    for i,a in enumerate(c):b[i]=a
    b[0]=4;assert L.init(48000)==K,L.init(48000)
    x=np.r_[x,np.zeros(LAT)].astype(np.float32);o=np.zeros((len(x),K+1),np.float32);L.states(x.ctypes.data,o.ctypes.data,len(x),K);return o[LAT:]
def make(s,a,b,name):
    sl=slice(44100*a,44100*b);x=(up(get(s,'input')[sl])*LV).astype(np.float32);r=up(get(s,'preamp')[sl]).astype(np.float32);o=render(x,comp(*s));np.savez('./%s.npz'%name,x=x,r=r,o=o);print(name,x.shape,o.std(0),r.std(),flush=True)
if __name__=='__main__':
    w=int(sys.argv[1]);J_=[((5,5,5,g),16,176,'tr_g%d'%g) for g in(1,2,5,10)]+[((5,5,5,g),176,196,'va_g%d'%g) for g in(1,2,4,5,6,8,10)]+[((5,5,5,g),304,336,'te_g%d'%g) for g in(1,2,4,5,6,8,10)]+[(s,304,336,'te_t%d%d%d'%s[:3]) for s in((0,0,10,5),(0,10,0,5),(0,10,10,5),(1,3,7,5),(3,7,1,5),(10,0,0,5),(10,0,10,5),(10,10,0,5))]
    for j in J_[w::2]:make(*j)

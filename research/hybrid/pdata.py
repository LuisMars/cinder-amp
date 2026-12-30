import sys,ctypes,json,numpy as np
sys.path[:0]=['../jvm','.','./f']
import eng_f;from data import J,iaud,LV,up,get
POT={0:0.,1:.016,2:.031,4:.158,5:.205,6:.243,8:.66,10:1.}
def cp(pt,B=5,M=5,T=5,**k):J.stdin.write(json.dumps(dict(n='Marshall JVM410H',k=dict(Bass=B,Mid=M,Treble=T,Gain=float(iaud(pt)),Master=10,**k),b=dict(power='direct')))+'\n');J.stdin.flush();return json.loads(J.stdout.readline())
eng_f.L.feat.argtypes=[ctypes.c_void_p]
def feats(x,c):
    c=list(c);c[55]=2;F=np.zeros((len(x)+64,6),np.float32);x=x.astype(np.float32);eng_f.L.feat(F.ctypes.data);y=eng_f.run(x,c,os_=4);return y.copy(),F[:len(x)+32]
if __name__=='__main__':
    w=int(sys.argv[1]);Q=[((5,5,5,g),16,176,'tr_g%d'%g) for g in(1,4,5,2,8,10)]+[((5,5,5,g),176,196,'va_g%d'%g) for g in(1,2,4,5,6,8,10)]+[((5,5,5,g),304,336,'te_g%d'%g) for g in(1,2,4,5,6,8,10)]+[(s,304,336,'te_t%d%d%d'%s[:3]) for s in((0,0,10,5),(0,10,0,5),(0,10,10,5),(1,3,7,5),(3,7,1,5),(10,0,0,5),(10,0,10,5),(10,10,0,5))]
    for s,a,b,n in Q[w::2]:
        sl=slice(44100*a,44100*b);x=(up(get(s,'input')[sl])*LV).astype(np.float32);r=up(get(s,'preamp')[sl]).astype(np.float32);y,F=feats(x,cp(POT[s[3]],*s[:3]));np.savez('./P_%s.npz'%n,x=x,r=r,y=y,F=F[15:15+len(x)]);print(n,y.std(),F.std(0).round(2),flush=True)

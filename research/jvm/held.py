from ts2 import *
from load import TEST
W0=slice(FS*301,FS*392)
def spec(s,r=REF):
    f,A=welch(get(r,'preamp')[W0].astype(float),FS,nperseg=8192);_,B=welch(get(s,'preamp')[W0].astype(float),FS,nperseg=8192)
    g=lambda P,q:P[(f>=q/1.06)&(f<max(q*1.06,q/1.06+11))].sum();return np.array([10*np.log10(g(B,q)/g(A,q)) for q in fr])
E={s:spec(s) for s in TEST}
print(list(E))
for nm,a in(('stock Cinder',(OURS,lambda x:x,aud,lambda x:x)),('drawing+plain',(BASE,lambda x:x,aud,lambda x:x)),('drawing+pot curves',un(r.x,0)),('fitted values',un(r2.x,1))):
    v,tf,bf,mf=a;P=lambda s:db(tone(fr,tf(s[2]/10),bf(s[0]/10),mf(s[1]/10),v));e=[(P(s)-P(REF)-E[s])[1:] for s in E];print(nm,'held-out rms %.2f'%rms(np.concatenate(e)),['%.2f'%rms(q) for q in e])

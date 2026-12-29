from ts import *
Dn=np.load('ts.npz');D={tuple(map(int,k.split('_'))):Dn[k][0] for k in Dn.files}
db=lambda x:20*np.log10(abs(x));X=np.array([0,.2,.4,.5,.6,.8,1])
BASE=(470e-12,22e-9,22e-9,200e3,1e6,20e3,33e3)
def err(v,tf,bf,mf,sets=S):
    P=lambda s:db(tone(fr,tf(s[2]/10),bf(s[0]/10),mf(s[1]/10),v));r=P(REF);return np.concatenate([(P(s)-r-D[s])[1:] for s in sets])
rms=lambda e:np.sqrt((e**2).mean())
print('JVM drawing values, plain tapers',rms(err(BASE,lambda x:x,aud,lambda x:x)),' ours',rms(err(OURS,lambda x:x,aud,lambda x:x)))
# one-parameter tapers: exponential law for the bass, tanh S for treble and mid
def bfam(a):return lambda x:(np.exp(a*x)-1)/(np.exp(a)-1)
def sfam(a):return lambda x:.5+.5*np.tanh(a*(2*x-1))/np.tanh(a)
def un(p,free):
    v=list(BASE) if not free else [b*np.exp(q) for b,q in zip(BASE,p[3:])];return v,sfam(abs(p[0])+1e-3),bfam(p[1]),sfam(abs(p[2])+1e-3)
r=least_squares(lambda p:err(*un(p,0)),[.5,4,.5]);print('tapers only',r.x,rms(r.fun))
r2=least_squares(lambda p:np.r_[err(*un(p,1)),p[3:]*3],np.r_[r.x,np.zeros(7)]);v=un(r2.x,1)[0];print('tapers and values',r2.x[:3],['%.3g'%q for q in v],rms(err(*un(r2.x,1))))
# free taper points
def pts(p):
    f=lambda q:(lambda x:float(np.interp(x,X,q)));z=np.cumsum(np.r_[0,np.exp(p[:6])]);b=np.cumsum(np.r_[0,np.exp(p[6:12])]);m=np.cumsum(np.r_[0,np.exp(p[12:18])]);return f(z/z[-1]),f(b/b[-1]),f(m/m[-1])
for vv,nm in((BASE,'drawing'),(v,'fitted values')):
    q=np.r_[np.log(np.diff(X)),np.log(np.diff([aud(t) for t in X])),np.log(np.diff(X))];r3=least_squares(lambda p:np.r_[err(vv,*pts(p)),(p-q)*.05],q);T=pts(r3.x);print('free tapers,',nm,rms(err(vv,*T)));[print('  ',n,[round(t(x),3) for x in X]) for n,t in zip(('treble','bass','mid'),T)]
print('A pot 10/15/20% at half', [round(aud(x),3) for x in X])

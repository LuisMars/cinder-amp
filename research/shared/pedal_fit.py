from ped import *
from scipy.optimize import minimize
# drive levels: energy ratio out/in at each setting, to see the tapers
G=np.array([[20*np.log10(Y[(abs(P[:,0]-a/10)<.02)&(abs(P[:,1]-t/10)<.02)].std()/X[(abs(P[:,0]-a/10)<.02)&(abs(P[:,1]-t/10)<.02)].std()) for t in(0,5,10)] for a in range(11)]);print(G.round(1))
SH=range(-24,4)
rng=np.random.default_rng(0);I=np.flatnonzero(Y[:,900:].std(1)>.004);tr=rng.permutation(I)[:90]
def E(v,ix,out=0):
    gi=np.exp(v[0]);p=(2.5e-9,.0475*np.exp(v[1]),51e3*np.exp(v[2]),500e3*np.exp(v[3]),20e3,220);td,tt=v[4],v[5];g=np.exp(v[6]);N=D=0;r=[]
    pw_=lambda x,a:(np.exp(a*x)-1)/(np.exp(a)-1) if abs(a)>1e-3 else x
    for i in ix:
        y=run(X[i],pw_(P[i][0],td),.5+.5*np.sign(P[i][1]-.5)*abs(2*P[i][1]-1)**np.exp(tt),1.,gi,p)*g;best=min((((y[900+k:4380+k]-Y[i][900:4380])**2).sum(),k) for k in SH);q=(Y[i][900:4380]**2).sum();N+=best[0]/q;r.append((best[0]/q,best[1]))
    return r if out else N/len(ix)
v0=np.array([1.,0,0,0,0.,0,-1.]);print('start',E(v0,tr[:30]))
b=None
for gi in(0,.3):
    for g in(-1,-.7):
        for td in(0,3):
            e=E(np.r_[gi,0,0,0,td,0,g],tr[:24]);b=min(b or (9,),(e,gi,g,td))
print(b);o=minimize(E,np.r_[b[1],0,0,0,b[3],0,b[2]],args=(tr[:60],),method='Nelder-Mead',options=dict(maxfev=260,initial_simplex=None));print(o.fun,o.x.round(3));te=np.setdiff1d(I,tr)[::7];r=E(o.x,te,1);print('unseen',np.mean([a for a,_ in r]),'median',np.median([a for a,_ in r]),np.bincount([k+30 for _,k in r]))
np.save('p1.npy',o.x)
for a in(0,.3,.6,1):
    q=[r[j][0] for j,i in enumerate(te) if abs(P[i][0]-a)<.02];print('drive',a,'error %.3f'%np.mean(q))

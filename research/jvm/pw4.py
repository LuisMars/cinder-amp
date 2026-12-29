from pw3 import *
from scipy.optimize import least_squares
x,r=data(5);q0=cfg('Friedman BE-100',{'Presence':5,'Resonance':5},b={'eq':0,'boost':'none'});q0[21]=0;q0[16]=1;q0[11:16]=[0]*5
print('power cfg',[round(v,8) for v in q0[24:49]])
F=(45,55,65,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500,15000);tr=fr_(x,r,F)
rng=np.random.default_rng(1);nz=rng.standard_normal(FS*3)*.02 # small signal response
def make(p,dr=1.):
    q=list(q0);q[50:56]=[1]*6;q[22]=dr
    q[50+1]=np.exp(p[0]);q[52]=np.exp(p[1]);q[53]=np.exp(p[2]);q[54]=np.exp(p[3]);q[55]=np.exp(p[4]);q[48]=105*np.exp(p[5]);q[40]=np.clip(p[6],0,1);q[44]=np.clip(p[7],0,1)**2;q[38]=q0[38]*np.exp(p[8]);return q
def lin(q):
    y=prun(nz,q,os_=2);return fr_(nz,y,F)
P0=np.array([0,0,0,0,0,0,.5,.5,0.])
f=lambda p:np.r_[lin(make(p))-tr,(p-P0)*np.array([.3]*6+[.5,.5,.3])]
e=lambda p:np.sqrt(((lin(make(p))-tr)**2).mean());print('start',e(P0))
if __name__=="__main__":
    if len(sys.argv)>1:p=np.load('pfit.npy')
    else:p=least_squares(f,P0,diff_step=.03,max_nfev=25).x;np.save('pfit.npy',p)
    print('stock');[print('drive %.1f V'%(dr*abs(x).max()*4.36),'ESR %.1f dB, delay %.2f'%esr(prun(x,make(P0,dr),os_=4),r)[:2]) for dr in(1,4)]
    print('fit %.2f dB'%e(p),np.round(p,2))
    for dr in(1,2,3,4,5,6):
        y=prun(x,make(p,dr),os_=4);E,l,g=esr(y,r);print('drive %.1f V'%(dr*abs(x).max()*4.36),'own nonlin %.1f'%unexp(x,y),'ESR %.1f dB, delay %.2f'%(E,l),'any filter %.1f'%unexp(y,r))

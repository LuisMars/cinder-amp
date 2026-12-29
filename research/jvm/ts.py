from load import *
from scipy.signal import csd,welch
from scipy.optimize import least_squares
FS=44100;REF=(5,5,5,5)
fr=np.geomspace(50,9000,46)
def H(s,w='preamp'):
    a=get(REF,w)[:FS*280].astype(float);b=get(s,w)[:FS*280].astype(float);f,X=csd(a,b,FS,nperseg=8192);_,A=welch(a,FS,nperseg=8192);_,B=welch(b,FS,nperseg=8192)
    g=lambda P,l,h:P[(f>=l)&(f<h)].sum()
    o=[];c=[]
    for q in fr:l,h=q/1.06,max(q*1.06,q/1.06+11);x=g(X,l,h);aa,bb=g(A,l,h),g(B,l,h);o.append(10*np.log10(bb/aa));c.append(abs(x)**2/(aa*bb))
    return np.array(o),np.array(c)
def tone(f,t,l,m,v,RsrcL=(1000,1e6)):
    c1,c2,c3,rt,rb,rm,rs=v;Rs,RL=RsrcL;w=2j*np.pi*np.asarray(f);n=6;out=np.zeros(len(w),complex)
    # nodes 0 in,1 treble top,2 wiper,3 slope end,4 treble bottom,5 mid top(e),6 mid wiper
    for i,s in enumerate(w):
        A=np.zeros((7,7),complex);b=np.zeros(7,complex)
        def y(a,c,g):
            if a>=0:A[a,a]+=g
            if c>=0:A[c,c]+=g
            if a>=0 and c>=0:A[a,c]-=g;A[c,a]-=g
        A[0,0]+=1/Rs;b[0]=1/Rs;e=1.
        y(0,1,s*c1);y(0,3,1/rs);y(1,2,1/(rt*(1-t)+e));y(2,4,1/(rt*t+e));y(3,4,s*c2);y(4,5,1/(rb*l+e));y(5,6,1/(rm*(1-m)+e));y(6,-1,1/(rm*m+e));y(3,6,s*c3);y(2,-1,1/RL)
        out[i]=np.linalg.solve(A,b)[2]
    return out
aud=lambda v:(10**(2*v)-1)/99
OURS=(470e-12,22e-9,22e-9,220e3,1e6,25e3,33e3)
S=[s for s in SET if s[3]==5 and s not in TEST and s!=REF]
if __name__=='__main__':
    D={s:H(s) for s in S};np.savez('ts.npz',**{'_'.join(map(str,s)):np.array(D[s]) for s in S})
    db=lambda x:20*np.log10(abs(x));P=lambda s,v=OURS,tf=lambda x:x,bf=aud,mf=lambda x:x:db(tone(fr,tf(s[2]/10),bf(s[0]/10),mf(s[1]/10),v))
    r0=P(REF);print('coherence min per setting; our stock Marshall stack error dB rms / max')
    for s in S:d,c=D[s];e=P(s)-r0-d;print(s,'%.4f'%c[2:].min(),'%.2f %.2f'%(np.sqrt((e**2).mean()),abs(e).max()),np.round(d[::5],1),np.round((P(s)-r0)[::5],1))

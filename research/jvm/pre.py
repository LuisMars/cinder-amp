import sys,json,subprocess,numpy as np,time
sys.path.insert(0,'data/jvm')
from pw2 import esr,up,FS;from load import get
sys.path.insert(0,'data/jvm/lib');from eng_pw import run
from scipy.signal import stft
J=subprocess.Popen(['node','data/jvm/srv2.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def comp(q):J.stdin.write(json.dumps(q)+'\n');J.stdin.flush();return json.loads(J.stdout.readline())
k=1e3;M=1e6;n=1e-9;u=1e-6;p=1e-12
iaud=lambda r:np.log10(1+99*r)/2*10
ist=lambda t:t # filled by the pot curve below
S3=lambda a,x:.5+.5*np.tanh(a*(2*x-1))/np.tanh(a)
def build(v,st,gain,B=5,Mi=5,T=5,os_=2,power=None):
    """v: dict of values; gain: electrical position 0..1 of the gain pot"""
    e=[('v1',None),('v2','g'),('v3','n3'),('v4','n4')];e=[x for x in e if st==4 or x[0]!='v3']
    Tt={'v1':[v['Rp1'],v['Rk1'],v['Ck1'],0,0],'v2':[100*k,v['Rk2'],v['Ck2'],0,0],'v3':[100*k,v['Rk3'],0,0,0],'v4':[100*k,v['Rk4'],0,v['Cp4'],0]}
    N={'g':[['C',v['C1']],['R',v['Rg'],v['Cg']],['P','Gain',v['Pg'],v['Cb']]],'n3':[['C',v['C2']],['R',470*k,v['Cs3']],['S',v['S3']]],'n4':[['C',v['C3']],['R',v['R4'],v['Cs4']],['S',v['S4']]]}
    tb=S3(1.05,B/10) if 0 else None
    kn={'Gain':float(iaud(gain)),'Treble':10*float(S3(1.05,T/10)),'Mid':10*float(S3(1.27,Mi/10)),'Bass':float(iaud((np.exp(3.7*B/10)-1)/(np.exp(3.7)-1)))}
    return comp(dict(T=Tt,N=N,S={'jvm':[470*p,22*n,22*n,200*k,1*M,20*k,33*k,0]},os=os_,b=dict(tubes=[[a,b] if b else [a] for a,b in e],stack='jvm',at=-1,follower=1,master=0,power='direct',eq=0,vb=v['Vb'],knobs=kn)))
D0=dict(Rp1=100*k,Rk1=2.7*k,Ck1=.68*u,Rk2=2.2*k,Ck2=1*u,Rk3=10*k,Rk4=820,Cp4=100*p,C1=22*n,Rg=470*k,Cg=470*p,Pg=1*M,Cb=470*p,C2=22*n,Cs3=100*p,S3=470*k,C3=22*n,R4=470*k,Cs4=470*p,S4=470*k,Vb=320)
WID=dict(Rp1=.35,Rk1=.7,Ck1=1.2,Rk2=.7,Ck2=1.2,Rk3=.9,Rk4=.7,Cp4=1,C1=1.2,Rg=.8,Cg=1.2,Pg=.5,Cb=1.2,C2=1,Cs3=1.5,S3=1,C3=1,R4=.8,Cs4=1.2,S4=.8,Vb=.12)
KEY=list(D0)
def dec(z):return {q:D0[q]*np.exp(np.clip(z[i],-3,3)*WID[q]) for i,q in enumerate(KEY)},np.exp(z[len(KEY)]*.7)*.6,dict(zip((1,5,10),(1/(1+np.exp(3.2-z[len(KEY)+1])),1/(1+np.exp(1.5-z[len(KEY)+2])),1.)))
def seg(g,s,L=2.5,w='preamp'):
    a=slice(int(44100*s),int(44100*(s+L)));return up(get((5,5,5,g),'input')[a]),up(get((5,5,5,g),w)[a])
def aw(f):f=np.maximum(f,1);return 1.2589*12194**2*f**4/((f**2+20.6**2)*np.sqrt((f**2+107.7**2)*(f**2+737.9**2))*(f**2+12194**2))
def lsd(y,r):
    o=0
    for N in(512,2048):
        A=abs(stft(y,FS,nperseg=N)[2]);Bb=abs(stft(r,FS,nperseg=N)[2]);A=A*np.sqrt((Bb**2).sum()/(A**2).sum());e=1e-3*Bb.max();o+=np.abs(20*np.log10((A+e)/(Bb+e))).mean()/2
    return o

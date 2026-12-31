import sys,os,json,glob,time,math;sys.path[:0]=['../p65','../jvm/nn','../jvm']
import numpy as np,torch,torch.nn as nn;from model6 import Net,conv,esr
A,mins,tag=sys.argv[1],float(sys.argv[2]),sys.argv[3];torch.set_num_threads(1);torch.manual_seed(1);rng=np.random.default_rng(1)
SC=torch.tensor({'R':[1.,25,50,30,100,75],'J':[1.,22,42,80,58]}[A])
from pw2 import esr as E2
def frac(r,t):N=len(r);w=2*np.pi*np.arange(N+1)/(2*N);return np.fft.irfft(np.fft.rfft(r.astype(np.float64),2*N)*np.exp(1j*w*t))[:N]
from scipy import signal as S
def lat(y,r):
    o=[]
    for lo,hi in((700,1500),(1500,3000)):
        b=S.butter(3,[lo,hi],'band',fs=48000,output='sos');a,c=[S.sosfiltfilt(b,q[48000:48000*9].astype(float)) for q in(y,r)];Y=np.fft.rfft(a,2**20);R=np.fft.rfft(c,2**20);k=np.fft.irfft(R*np.conj(Y),2**22);k=np.r_[k[-240:],k[:240]];i=int(np.argmax(abs(k)));u,v,w=abs(k[i-1:i+2]);o.append(((i-240)+.5*(u-w)/(u-2*v+w))/4)
    return float(np.mean(o)),o
def load(p):
    d=np.load(p);y,r=d['y'].astype(float),d['r'].astype(float);c=np.correlate(r[48000:58000],y[48000:58000],'full');t,o=lat(y,r*np.sign(c[abs(c).argmax()]));r=r*np.sign(c[abs(c).argmax()]);r=frac(r,t);g=(y@r)/(r@r)
    print(os.path.basename(p),'delay %.2f'%t,np.round(o,2),'circuit %.4f'%esr(torch.tensor(y[None,9600:]),torch.tensor(r[None,9600:]*g))[0].item(),flush=True);u,_,h=data(p,A);h=torch.tensor(frac(h.numpy(),-1.5).astype(np.float32));lin=0;b=torch.zeros(len(u))
    if '_JP' in p:lin=float((u.numpy()@y)/(u.numpy()@u.numpy()))
    else:
        with torch.no_grad():b=PW(u[None]/su)[0]*sy
    return torch.tensor(d['F'].T.copy()),torch.tensor(d['y']),torch.tensor((r*g).astype(np.float32)),u,b,h,lin
class Own(nn.Module):
    def __init__(s):super().__init__();s.net=Net(len(SC))
    def forward(s,F):return 30*s.net(F/SC[None,:,None])
from power_standin import Pow,data
sd,su,sy=torch.load('pow_%s.pt'%A,weights_only=False);PW=Pow();PW.load_state_dict(sd);[q.requires_grad_(False) for q in PW.parameters()]
m=Own()
# circuit output, plus what the correction changes once the tone knobs and the power amp have had their say
def out(F,y,u,b,h,lin):
    d=conv(m(F)[:,0],h) # h already carries the 1.5 samples the network needs to answer
    return y+lin*d if lin else y+PW((u+d)/su)*sy-b
def ck(q):
    with torch.no_grad():return esr(out(q[0][None],q[1][None],*[z[None] for z in q[3:5]],q[5],q[6])[:,9600:],q[2][None,9600:])[0].item()
if __name__=='__main__':pass

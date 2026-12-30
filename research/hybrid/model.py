import torch,torch.nn as nn,numpy as np,sys,json,time,math
sys.path.insert(0,'../jvm');sys.path.insert(0,'.')
FS=48000;NF=8192
def fir(cfg):
    """impulse response of the last network: driver valve to preamp out, for the tone settings in cfg"""
    i=64
    for _ in range(int(cfg[1])):i+=8+4*int(cfg[i+7])
    n=int(cfg[i]);E=np.array(cfg[i+1:i+1+4*n]).reshape(n,4);N=int(E[:,1:3].max())+1;f=np.fft.rfftfreq(NF*2,1/FS);w=2j*np.pi*f;A=np.zeros((len(f),N,N),complex)
    for c,a,b,v in E:
        g=(w*v if c else np.full(len(f),1/v,complex));a,b=int(a),int(b)
        for p,q,s in((a,a,1),(b,b,1),(a,b,-1),(b,a,-1)):A[:,p,q]+=s*g
    idx=[k for k in range(2,N)];M=A[:,idx][:,:,idx]+1e-12*np.eye(len(idx));rhs=-A[:,idx,1];H=np.linalg.solve(M,rhs[...,None])[:,0,0];h=np.fft.irfft(H)[:NF];return h.astype(np.float32)
SC=np.array([2.,30.,40.,90.,65.],np.float32)*.7
class Net(nn.Module):
    def __init__(s,ci,ch=12,dil=(1,2,4,8,16,32,64,128,256,512),k=3):
        super().__init__();s.dil=dil;s.inp=nn.Conv1d(ci,ch,1);s.cv=nn.ModuleList(nn.Conv1d(ch,2*ch,k,dilation=d) for d in dil);s.mx=nn.ModuleList(nn.Conv1d(ci,2*ch,1,bias=False) for d in dil);s.rs=nn.ModuleList(nn.Conv1d(ch,ch,1) for d in dil);s.sk=nn.ModuleList(nn.Conv1d(ch,ch,1,bias=False) for d in dil);s.o1=nn.Conv1d(ch,ch,1);s.out=nn.Conv1d(ch,1,1);nn.init.zeros_(s.out.weight);nn.init.zeros_(s.out.bias);s.rf=1+sum(d*(k-1) for d in dil);s.ch=ch
    def forward(s,c):
        h=s.inp(c);S=0
        for cv,m,r,sk,d in zip(s.cv,s.mx,s.rs,s.sk,s.dil):
            a=cv(nn.functional.pad(h,(2*d,0)))+m(c);z=torch.tanh(a[:,:s.ch])*torch.sigmoid(a[:,s.ch:]);S=S+sk(z);h=h+r(z)
        return s.out(torch.tanh(s.o1(torch.tanh(S))))
def conv(x,h):
    n=x.shape[-1]+h.shape[-1];n=2**math.ceil(math.log2(n));return torch.fft.irfft(torch.fft.rfft(x,n)*torch.fft.rfft(h,n),n)[...,:x.shape[-1]]
class Amp(nn.Module):
    """hybrid: circuit + correction added to the driver valve. black: the same network with only guitar and gain, then the same tone stack"""
    def __init__(s,mode,ch=12):super().__init__();s.mode=mode;s.net=Net(6 if mode!='black' else 2,ch);s.g=nn.Parameter(torch.tensor(1.));s.register_buffer('sc',torch.tensor(SC)[None,:,None])
    def forward(s,x,o,h,lp):
        if s.mode=='black':c=torch.cat([x*8,lp.expand_as(x)],1);e=s.net(c)*65;return s.g*conv(e,h)
        c=torch.cat([x*8,o[:,1:]/s.sc],1);return s.g*(o[:,:1]+conv(s.net(c)*30,h))
def esr(y,r):
    p=lambda z:z[...,1:]-.85*z[...,:-1];return ((y-r)**2).sum(-1)/(r**2).sum(-1),((p(y)-p(r))**2).sum(-1)/(p(r)**2).sum(-1)

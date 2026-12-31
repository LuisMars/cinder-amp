"""A differentiable stand-in for the solved power amp: volts at its input to speaker output. Used in training only."""
import sys,os,glob,time,math;sys.path[:0]=['../p65','../jvm/nn','../jvm']
import numpy as np,torch,torch.nn as nn;from model6 import conv,esr
class Pow(nn.Module):
    def __init__(s,ch=10,dil=(1,2,4,8,16,32,64,128,256,512)):
        super().__init__();s.dil=dil;s.i=nn.Conv1d(1,ch,1);s.c=nn.ModuleList(nn.Conv1d(ch,2*ch,3,dilation=d) for d in dil);s.r=nn.ModuleList(nn.Conv1d(ch,ch,1) for d in dil);s.k=nn.ModuleList(nn.Conv1d(ch,ch,1,bias=False) for d in dil);s.o=nn.Conv1d(ch,1,1);s.g=nn.Conv1d(1,1,65,bias=False,padding=0);s.ch=ch
    def forward(s,u): # u: batch x time. looks 4 samples ahead
        u=nn.functional.pad(u,(0,4))[:,None,4:];h=s.i(u);S=s.g(nn.functional.pad(u,(64,0)))
        for c,r,k,d in zip(s.c,s.r,s.k,s.dil):a=c(nn.functional.pad(h,(2*d,0)));z=torch.tanh(a[:,:s.ch])*torch.sigmoid(a[:,s.ch:]);S=S+0;h=h+r(z);Q=k(z) if d==1 else Q+k(z)
        return (S+s.o(torch.tanh(Q)))[:,0]
def H1(n):
    from rgen import rec;from model import fir;return fir(rec(n))
def data(p,A):
    n=os.path.basename(p)[3:-4];q='d/h1_%s.npy'%n
    if not os.path.exists(q):np.save(q,H1(n))
    d=np.load(p);h=torch.tensor(np.load(q));u=conv(torch.tensor(d['F'][:,-1].copy())[None],h)[0];return u,torch.tensor(d['y']),h
if __name__=='__main__':
    A,mins=sys.argv[1],float(sys.argv[2]);torch.set_num_threads(1);torch.manual_seed(1);rng=np.random.default_rng(1)
    ok=lambda p:(os.path.basename(p)[3] in'RO')==(A=='R') and os.path.basename(p)[3] in'ROJ' and '_JP' not in p
    T=[data(p,A) for p in sorted(glob.glob('d/tr_*.npz')) if ok(p)];V=[data(p,A) for p in sorted(glob.glob('d/te_*.npz')) if ok(p)][:4]
    su=float(np.mean([q[0].std() for q in T]));sy=float(np.mean([q[1].std() for q in T]));m=Pow();opt=torch.optim.AdamW(m.parameters(),5e-3);sp=0;it=0;W,L=4096,6000
    print('volts in %.2f out %.3f'%(su,sy),flush=True)
    while sp<mins*60:
        t=time.time()
        for g in opt.param_groups:g['lr']=5e-3*min(1,it/100)*(.01+.5*(1+math.cos(math.pi*min(1,sp/60/mins))))
        U=[];Y=[]
        while len(U)<8:
            u,y,_=T[rng.integers(len(T))];i=int(rng.integers(0,len(u)-W-L))
            if y[i+W:i+W+L].std()<.1*sy:continue
            U.append(u[i:i+W+L]);Y.append(y[i+W:i+W+L])
        a,b=esr(m(torch.stack(U)/su)[:,W:]*sy,torch.stack(Y));l=(a+b).mean();opt.zero_grad();l.backward();nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();it+=1;sp+=min(4,time.time()-t)
        if it%400==0:
            with torch.no_grad():print(it,'%.1f'%(sp/60),['%.4f'%esr(m(u[None]/su)[:,9600:]*sy,y[None,9600:])[0].item() for u,y,_ in V],flush=True)
    torch.save((m.state_dict(),su,sy),'pow_%s.pt'%A)

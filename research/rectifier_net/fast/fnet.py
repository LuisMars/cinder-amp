import ctypes,torch,torch.nn as nn,numpy as np,math,os
C=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/wn.so');P=lambda t:ctypes.c_void_p(t.data_ptr());I=ctypes.c_int
_pool={}
def buf(k,n):
    f=_pool.setdefault((k,n),[])
    return f.pop() if f else torch.empty(n)
class Stack(torch.autograd.Function):
    @staticmethod
    def forward(x,h0,c,W,n,NL,key):
        B,T,_=h0.shape;ni=c.shape[2];S=torch.empty(B,T,16);H=buf(key+'H',B*NL*T*16);A=buf(key+'A',B*NL*T*32);C.fwd(I(B),I(T),I(n),I(ni),I(NL),P(h0),P(c),P(W),P(S),P(H),P(A));x.c=c.detach();x.W=W.detach();x.H=H;x.A=A;x.kH=(key+'H',H.numel());x.kA=(key+'A',A.numel());x.live=torch.is_grad_enabled();x.n=n;x.NL=NL;x.wg=W.requires_grad;return S
    @staticmethod
    def backward(x,dS):
        B,T,_=dS.shape;dS=dS.contiguous();d=torch.empty(B,T,16);G=torch.zeros_like(x.W);C.bwd(I(B),I(T),I(x.n),I(x.c.shape[2]),I(x.NL),P(x.c),P(x.W),P(dS),P(x.H),P(x.A),P(d),P(G),I(int(x.wg)));_pool[x.kH].append(x.H);_pool[x.kA].append(x.A);x.H=x.A=None;return d,None,(G if x.wg else None),None,None,None
class Body(nn.Module):
    """same maths as Net's dilated part; parameters kept as separate matrices, packed on the fly"""
    def __init__(s,ci,ch,NL=10):
        super().__init__();s.ch=ch;s.ci=ci;s.NL=NL;s.key=str(id(s))
        g=lambda o,i,f:nn.Parameter((torch.rand(o,i)*2-1)/math.sqrt(f))
        s.cv=nn.ParameterList(g(2*ch,3*ch,3*ch) for _ in range(NL));s.cb=nn.ParameterList(g(2*ch,1,3*ch) for _ in range(NL));s.mx=nn.ParameterList(g(2*ch,max(ci,1),max(ci,1)) for _ in range(NL));s.rs=nn.ParameterList(g(ch,ch,ch) for _ in range(NL));s.rb=nn.ParameterList(g(ch,1,ch) for _ in range(NL));s.sk=nn.ParameterList(g(ch,ch,ch) for _ in range(NL))
    def pack(s):
        n=s.ch;pd=lambda M:nn.functional.pad(M.T,(0,16-n)) # in x 16
        two=lambda M:torch.cat([pd(M[:n]),pd(M[n:])],1)
        return torch.cat([torch.cat([two(s.cv[l]).reshape(-1),two(s.cb[l]).reshape(-1),two(s.mx[l]).reshape(-1)[:s.ci*32],pd(s.rs[l]).reshape(-1),pd(s.rb[l]).reshape(-1),pd(s.sk[l]).reshape(-1)]) for l in range(s.NL)])
    def forward(s,h,c):return Stack.apply(h,c,s.pack().contiguous(),s.ch,s.NL,s.key)
class Net16(nn.Module):
    def __init__(s,ci,ch=16):
        super().__init__();s.ch=ch;s.inp=nn.Linear(ci,ch);s.body=Body(ci,ch);s.o1=nn.Linear(ch,ch);s.out=nn.Linear(ch,1);nn.init.zeros_(s.out.weight);nn.init.zeros_(s.out.bias)
    def forward(s,c): # batch x time x inputs -> batch x time
        h=nn.functional.pad(s.inp(c),(0,16-s.ch));S=s.body(h.contiguous(),c.contiguous())[...,:s.ch];return s.out(torch.tanh(s.o1(torch.tanh(S))))[...,0]
def from_net(q,ci,ch,pre='net.'):
    m=Net16(ci,ch);w=lambda k:q[pre+k]
    with torch.no_grad():
        m.inp.weight.copy_(w('inp.weight')[:,:,0]);m.inp.bias.copy_(w('inp.bias'));m.o1.weight.copy_(w('o1.weight')[:,:,0]);m.o1.bias.copy_(w('o1.bias'));m.out.weight.copy_(w('out.weight')[:,:,0]);m.out.bias.copy_(w('out.bias'))
        for l in range(10):
            c=w('cv.%d.weight'%l);m.body.cv[l].copy_(torch.cat([c[:,:,j] for j in range(3)],1));m.body.cb[l].copy_(w('cv.%d.bias'%l)[:,None]);m.body.mx[l].copy_(w('mx.%d.weight'%l)[:,:,0]);m.body.rs[l].copy_(w('rs.%d.weight'%l)[:,:,0]);m.body.rb[l].copy_(w('rs.%d.bias'%l)[:,None]);m.body.sk[l].copy_(w('sk.%d.weight'%l)[:,:,0])
    return m
class FPow(nn.Module):
    """the frozen power-amp stand-in on the fast kernels"""
    def __init__(s,sd):
        super().__init__();ch=sd['i.weight'].shape[0];s.ch=ch;s.body=Body(0,ch)
        with torch.no_grad():
            for l in range(10):
                c=sd['c.%d.weight'%l];s.body.cv[l].copy_(torch.cat([c[:,:,j] for j in range(3)],1));s.body.cb[l].copy_(sd['c.%d.bias'%l][:,None]);s.body.rs[l].copy_(sd['r.%d.weight'%l][:,:,0]);s.body.rb[l].copy_(sd['r.%d.bias'%l][:,None]);s.body.sk[l].copy_(sd['k.%d.weight'%l][:,:,0])
        s.iw=sd['i.weight'][:,0,0];s.ib=sd['i.bias'];s.ow=sd['o.weight'][0,:,0];s.ob=sd['o.bias'];s.g=sd['g.weight'][0,0].flip(0)
        for p in s.parameters():p.requires_grad_(False)
        s.W=s.body.pack().contiguous()
    def forward(s,u):
        from model6 import conv
        u=nn.functional.pad(u,(0,4))[:,4:];h=nn.functional.pad(u[...,None]*s.iw+s.ib,(0,16-s.ch));Q=Stack.apply(h.contiguous(),torch.empty(*u.shape,0),s.W,s.ch,10,'pow')[...,:s.ch];return conv(u,s.g)+torch.tanh(Q)@s.ow+s.ob

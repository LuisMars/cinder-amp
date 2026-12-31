import sys,time;sys.argv=['x','R','1','z'];sys.path[:0]=['.','../../engineast'];import os;os.chdir('.')
exec(open('common.py').read().split("if __name__=='__main__':")[0])
from fnet import *
torch.set_num_threads(2);q=torch.load('net_R2.pt');m.load_state_dict(q);f=from_net(q,6,12);F=torch.randn(8,6,12100);x=F.transpose(1,2).contiguous()
a=m.net(F)[:,0];b=f(x);print('forward diff',float((a-b).abs().max()/a.abs().max()))
w=torch.randn_like(a);(a*w).sum().backward();(b*w).sum().backward()
g=lambda A,B:print(float((A-B).abs().max()/A.abs().max()));g(m.net.cv[3].weight.grad[:,:,1],f.body.cv[3].grad[:,12:24]);g(m.net.inp.weight.grad[:,:,0],f.inp.weight.grad);g(m.net.sk[9].weight.grad[:,:,0],f.body.sk[9].grad);g(m.net.mx[0].weight.grad[:,:,0],f.body.mx[0].grad);g(m.net.rs[2].weight.grad[:,:,0],f.body.rs[2].grad)
fp=FPow(sd);u=torch.randn(8,12100,requires_grad=True);v=u.detach().clone().requires_grad_();a=PW(u);b=fp(v);g(a,b);(a*w).sum().backward();(b*w).sum().backward();g(u.grad,v.grad)
def tm(fn,n=10):
    fn();t=time.time()
    for _ in range(n):fn()
    return (time.time()-t)/n*1e3
f=Net16(6,16);print('16 channels, 8 clips: %.0f ms, power stand-in %.0f ms'%(tm(lambda:f(x).sum().backward()),tm(lambda:fp(v).sum().backward())))

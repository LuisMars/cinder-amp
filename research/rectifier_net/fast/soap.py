import torch
class SOAP(torch.optim.Optimizer):
    """Adam run in the eigenbasis of the running gradient covariance (Vyas et al. 2024), for small matrices"""
    def __init__(s,params,lr=3e-3,b=(.95,.95),eps=1e-8,every=10):super().__init__(params,dict(lr=lr,b=b,eps=eps,every=every))
    @torch.no_grad()
    def step(s):
        for g in s.param_groups:
            b1,b2=g['b']
            for p in g['params']:
                if p.grad is None:continue
                G=p.grad.reshape(p.shape[0],-1) if p.dim()>1 else p.grad[:,None];q=s.state[p]
                if not q:
                    q['t']=0;q['m']=torch.zeros_like(G);q['v']=torch.zeros_like(G);q['K']=[(G@G.T),(G.T@G)];q['Q']=[torch.linalg.eigh(k+1e-30*torch.eye(len(k)))[1].flip(1) for k in q['K']];continue
                q['t']+=1;t=q['t'];L,R=q['Q'];q['m'].lerp_(G,1-b1);a=L.T@G@R;q['v'].mul_(b2).addcmul_(a,a,value=1-b2);u=L.T@q['m']@R/(1-b1**t)/((q['v']/(1-b2**t)).sqrt()+g['eps']);p.add_((L@u@R.T).reshape(p.shape),alpha=-g['lr'])
                q['K'][0].lerp_(G@G.T,1-b2);q['K'][1].lerp_(G.T@G,1-b2)
                if t%g['every']==0:
                    for i in(0,1):
                        K,Q=q['K'][i],q['Q'][i];e=(Q*(K@Q)).sum(0);o=e.argsort(descending=True);Q=Q[:,o];q['v']=q['v'][o] if i==0 else q['v'][:,o];q['Q'][i]=torch.linalg.qr(K@Q)[0]

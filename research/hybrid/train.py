from model import *;import os
from data import comp
mode,mins,tag=sys.argv[1],float(sys.argv[2]),sys.argv[3];ch=int(sys.argv[4]) if len(sys.argv)>4 else 12;torch.set_num_threads(1);torch.manual_seed(0);rng=np.random.default_rng(0)
CAL=json.load(open('cal.json'));pot=lambda g:float(np.exp(np.interp(g,[1,5,10],np.log([.0165,.2051,1.]))))
def load(n):
    d=np.load(n+'.npz');r=d['r'].astype(np.float64);N=len(r);R=np.fft.rfft(r,2*N);w=2*np.pi*np.arange(N+1)/(2*N);r=np.fft.irfft(R*np.exp(1j*w*CAL['delay']))[:N]*CAL['gain'];return torch.tensor(d['x']),torch.tensor(d['o'].T.copy()),torch.tensor(r.astype(np.float32))
H5=torch.tensor(fir(comp(5,5,5,5)))
if __name__=='__main__':
    T={g:load('tr_g%d'%g) for g in(1,2,5,10)};V={g:load('va_g%d'%g) for g in(1,5,10,4,8)};G=list(T);m=Amp(mode,ch);print(mode,sum(p.numel() for p in m.parameters()),'weights',flush=True)
    opt=torch.optim.AdamW(m.parameters(),4e-3,weight_decay=1e-4);B,Lc,W=8,9000,3000;t0=time.time();it=0;best=9;run_=0
    while True:
        fr=(time.time()-t0)/60/mins
        if fr>=1:break
        for p in opt.param_groups:p['lr']=4e-3*(min(1,it/200))*(.02+.98*.5*(1+math.cos(math.pi*fr)))
        X=[];O=[];R=[];P=[]
        while len(X)<B:
            g=G[rng.integers(4)];x,o,r=T[g];a=int(rng.integers(0,len(x)-Lc-W))
            if r[a+W:a+W+Lc].std()<.01:continue
            X.append(x[a:a+W+Lc]);O.append(o[:,a:a+W+Lc]);R.append(r[a+W:a+W+Lc]);P.append(math.log(pot(g))/2+1)
        y=m(torch.stack(X)[:,None],torch.stack(O),H5,torch.tensor(P,dtype=torch.float32)[:,None,None])[:,0,W:];r=torch.stack(R)
        # the circuit part before the crop already carries its own history, only the correction needs the warm-up
        a,b=esr(y,r);L=a.mean()+b.mean()
        for n in(256,1024):w=torch.hann_window(n);A=torch.stft(y,n,n//4,window=w,return_complex=True).abs();Q=torch.stft(r,n,n//4,window=w,return_complex=True).abs();L=L+.1*((A-Q).abs().sum()/Q.sum())
        opt.zero_grad();L.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();it+=1;run_=.98*run_+.02*a.mean().item() if it>1 else a.mean().item()
        if it%400==0:
            with torch.no_grad():v={g:float(esr(m(V[g][0][None,None,:480000],V[g][1][None,:,:480000],H5,torch.tensor([[[math.log(pot(g))/2+1]]]))[0,0,9600:],V[g][2][9600:480000])[0]) for g in V}
            s=np.mean([v[g] for g in(1,5,10)])
            if s<best:best=s;torch.save(m.state_dict(),tag+'.pt')
            print(it,'%.1f min'%((time.time()-t0)/60),'train %.4f'%run_,'val',{g:round(q,4) for g,q in v.items()},flush=True)

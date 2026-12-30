from model import *;import os
mins,tag=float(sys.argv[1]),sys.argv[2];torch.manual_seed(1);rng=np.random.default_rng(1);CAL=json.load(open('cal.json'))
from pdata import cp,POT
def load(n):
    d=np.load('P_%s.npz'%n);r=d['r'].astype(np.float64);N=len(r);R=np.fft.rfft(r,2*N);w=2*np.pi*np.arange(N+1)/(2*N);r=np.fft.irfft(R*np.exp(1j*w*CAL['delay']))[:N]*CAL['gain'];return torch.tensor(d['F'].T.copy()),torch.tensor(d['y'].astype(np.float32)*40),torch.tensor(r.astype(np.float32))
H5=torch.tensor(fir(cp(POT[5])))
TAP=torch.tensor([-.008,.017,-.028,.043,-.074,.254,.753,.063,-.018,.012,-.002][::-1])[None,None]
class Prod(nn.Module): # exactly what the engine does with the network's volts
    def __init__(s):super().__init__();s.net=Net(6)
    def forward(s,F,y,h):e=nn.functional.conv1d(nn.functional.pad(30*s.net(F),(5,5)),TAP)[:,0];return y+conv(e,h)
if __name__=='__main__':
    torch.set_num_threads(2);T={g:load('tr_g%d'%g) for g in(1,2,4,5,8,10)};V={g:load('va_g%d'%g) for g in(1,2,4,5,6,8,10)};G=list(T);m=Prod()
    if len(sys.argv)>3:m.load_state_dict(torch.load(sys.argv[3]))
    LR=float(sys.argv[4]) if len(sys.argv)>4 else 4e-3;opt=torch.optim.AdamW(m.parameters(),LR,weight_decay=1e-4);B,Lc,W=8,9000,3000;t0=time.time();it=0;best=9
    # time only what is spent training, the machine sleeps now and then
    spent=0;Sn=np.load('sines.npz');SF=torch.tensor(Sn['F'].transpose(0,2,1).copy());SY=torch.tensor(Sn['y']);SM=torch.ones(len(SF),6001)
    for i,f in enumerate(Sn['f']):SM[i,::int(f)//4]=0
    def false_(ix):P=torch.fft.rfft(m(SF[ix],SY[ix],H5)[:,4000:]).abs()**2;return (P*SM[ix]).sum(-1)/P.sum(-1)
    while spent<mins*60:
        t=time.time();fr=spent/60/mins
        for p in opt.param_groups:p['lr']=LR*min(1,it/200)*(.01+.99*.5*(1+math.cos(math.pi*fr)))
        F=[];Y=[];R=[]
        while len(F)<B:
            g=G[rng.integers(len(G))];f,y,r=T[g];a=int(rng.integers(0,len(r)-Lc-W))
            if r[a+W:a+W+Lc].std()<.01*CAL['gain']/40:continue
            F.append(f[:,a:a+W+Lc]);Y.append(y[a:a+W+Lc]);R.append(r[a+W:a+W+Lc])
        y=m(torch.stack(F),torch.stack(Y),H5)[:,W:];r=torch.stack(R);a,b=esr(y,r);L=a.mean()+b.mean()
        for n in(256,1024):w=torch.hann_window(n);A=torch.stft(y,n,n//4,window=w,return_complex=True).abs();Q=torch.stft(r,n,n//4,window=w,return_complex=True).abs();L=L+.1*((A-Q).abs().sum()/Q.sum())
        fa=false_(torch.tensor(rng.integers(0,250,4)));L=L+.35*fa.sqrt().mean()
        opt.zero_grad();L.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();it+=1;spent+=min(3,time.time()-t)
        if it%300==0:
            with torch.no_grad():v={g:esr(m(V[g][0][None,:,:480000],V[g][1][None,:480000],H5)[0,9600:],V[g][2][9600:480000])[0].item() for g in V}
            s=np.mean([v[g] for g in G])+.1*10**(10*math.log10(false_(torch.arange(250,300)).mean().item())/20)
            if s<best:best=s;torch.save(m.state_dict(),tag+'.pt')
            fv=10*np.log10(false_(torch.arange(250,300)).mean().item());print(it,'false %.1f dB'%fv,'%.1f'%(spent/60),{g:round(q,4) for g,q in v.items()},flush=True)

import sys;sys.argv=['x','d','1','x']
from train import *;from data import render;from pdata import cp,POT
sys.path.insert(0,'../jvm');from score import score,table
torch.set_num_threads(2);H={m:Amp(m) for m in('hybrid','black')};[H[m].load_state_dict(torch.load(m+'.pt')) for m in H]
E={k:[] for k in('circuit','hybrid','black')};T={}
for s in [(5,5,5,g) for g in(1,2,5,10,4,6,8)]+[(0,0,10,5),(0,10,0,5),(0,10,10,5),(1,3,7,5),(3,7,1,5),(10,0,0,5),(10,0,10,5),(10,10,0,5)]:
    n='te_g%d'%s[3] if s[:3]==(5,5,5) else 'te_t%d%d%d'%s[:3];x,_,r=load(n);c=cp(POT[s[3]],*s[:3]);sl=slice(48000*4,48000*14);x=x[sl];r=r[sl]
    o=torch.tensor(render(x.numpy(),c).T.copy());h=torch.tensor(fir(c));lp=torch.tensor([[[math.log(POT[s[3]])/2+1]]],dtype=torch.float32)
    with torch.no_grad():Y={'circuit':o[0],**{m:H[m](x[None,None],o[None],h,lp)[0,0] for m in H}}
    R=[]
    for m in E:q=score(Y[m][9600:].numpy().astype(float),r[9600:].numpy().astype(float));T[m+' B%d M%d T%d G%d'%s]=q;e=10**(q['waveform dB']/10);E[m].append(e);R.append(round(e,4))
    print(s,dict(zip(E,R)),flush=True)
table({k:v for k,v in T.items() if k.endswith('T5 G6') or 'M3' in k or k.endswith('B5 M5 T5 G5')})

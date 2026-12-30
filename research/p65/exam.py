import re
import sys;TG,mode=sys.argv[1],sys.argv[2];sys.argv=['x',mode,'0','_x']
src=open('train6.py').read();src=src[:src.index("    print(sum(p.numel()")].replace("V=[load6(p) for p in Q if","V=[load6(p) for p in Q if 0 and");src=src.replace("T=[] if mode=='jvm' else [load6(p) for p in P]","T=[]")
exec(src);m.load_state_dict(torch.load(TG+'.pt'));m.eval();R={}
with torch.no_grad():
    if SN:print('false notes',round(10*math.log10(false_(list(range(200,240))).mean().item()),1))
    for p in Q:
        a,F,y,r,h=load6(p);s=slice(9600,480000);k=re.search(r'Pr\d+_(.*)\.npz',p)[1] if 'tone' else 0
        b=esr(y[None,s],r[None,s])[0].item();n=esr(out(0,F[None,:,:480000],y[None,:480000],h,'p')[:,9600:],r[None,s])[0].item();pr=p.split('Pr')[1][0];nw=any(z in p for z in('B6_M6_T6_R8','B7_M3_T7','B5_M6_T5'));R.setdefault(('boosted ' if '/eb_' in p else '')+('new tone' if nw else 'known tone')+(', new gain 3' if pr=='3' else ''),[]).append((b,n))
    for k,v in R.items():print(k.ljust(28),len(v),'circuit %.3f  with network %.3f'%tuple(np.mean(v,0)))
    if not own:
        for i,q in enumerate(VJ):print('JVM',(1,5,8)[i],'circuit %.3f'%esr(q[2][None,9600:480000],q[3][None,9600:480000])[0].item(),'net %.3f'%esr(out(0,q[1][None,:,:480000],q[2][None,:480000],q[4],'j')[:,9600:],q[3][None,9600:480000])[0].item())

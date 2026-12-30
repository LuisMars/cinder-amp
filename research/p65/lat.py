import numpy as np,glob,sys,json,re;sys.path.insert(0,'data/jvm')
from pw2 import esr
from scipy import signal as S
D={}
for p in sorted(glob.glob('d/t[re]_*')+glob.glob('d/[te]b_*')):
    d=np.load(p);k=p.split('_',1)[1][:-4]
    for a in(3,8,13):
        if len(d["y"])<48000*(a+3):continue
        for lo,hi in((700,1500),(1500,3000)):
            b=S.butter(3,[lo,hi],'band',fs=48000,output='sos');y,r=[S.sosfiltfilt(b,d[q][48000*a:48000*(a+5)].astype(float)) for q in'yr']
            if len(y)<48000:continue
            e=esr(y,r);D.setdefault(k,[]).append((float(e[1]),10**(-e[0]/10)-1))
o={}
for k,v in D.items():v=np.array(v);v=v[(v[:,0]>4)&(v[:,0]<40)];w=np.maximum(v[:,1],.01);o[k]=float((v[:,0]*w).sum()/w.sum());print(k,'%.2f'%o[k],'spread %.2f'%v[:,0].std())
json.dump(o,open('lat.json','w'))

from chk2 import *
sys.path.insert(0,'data');from score import score
import time;X=d('thrash',3,7) if len(sys.argv)<2 else d(sys.argv[1],0,4);X=X.astype(np.float32);T={0:[],1:[],2:[]}
KS=[k for k in LD if k[2] in(3,) or k[2:] ] ;KS=KS[1::4]
for k in KS:
    r=cap(k,X,'real_'+(sys.argv[1] if len(sys.argv)>1 else 't'))
    for m,(nn_,rt) in enumerate(((0,0),(2,0),(2,1))):
        c=list(cfg(kn(k),{'hf':80}));c[55]=nn_;c[56]=rt;y=run(X*VS,c,os_=4);T[m].append(score(y[4800:].astype(float),r[4800:].astype(float)))
    print(nm(k),*['%.1f'%T[m][-1]['waveform dB'] for m in T],flush=True)
for m in T:print(('circuit','network 192k','network 48k')[m],{q:round(float(np.mean([a[q] for a in T[m]])),2) for q in T[m][0]},'ESR %.3f'%np.mean([10**(a['waveform dB']/10) for a in T[m]]))

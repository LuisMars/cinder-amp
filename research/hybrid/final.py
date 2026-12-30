"""The shipped engine, with and without the learned correction, against the real preamp output. Seconds 308 to 330, never used in training."""
import sys;sys.argv=['x','1','x'];sys.path[:0]=['../jvm','.']
from pdata import *;import importlib.util as U
from score import score,table
sp=U.spec_from_file_location('eng_a','../../engine/eng.py');A=U.module_from_spec(sp);sp.loader.exec_module(A)
T={};E={0:[],1:[]}
for s in [(5,5,5,g) for g in(1,2,4,5,8,10,6)]+[(0,0,10,5),(0,10,0,5),(0,10,10,5),(1,3,7,5),(3,7,1,5),(10,0,0,5),(10,0,10,5),(10,10,0,5)]:
    n='te_g%d'%s[3] if s[:3]==(5,5,5) else 'te_t%d%d%d'%s[:3];d=np.load('./P_%s.npz'%n);sl=slice(48000*4,48000*26);x=d['x'][sl];r=d['r'][sl].astype(float);c=cp(POT[s[3]],*s[:3]);o=[]
    for m in(0,1):c[55]=m;y=A.run(x,c,os_=4).astype(float);q=score(y[9600:],r[9600:]);E[m].append(10**(q['waveform dB']/10));o.append(round(E[m][-1],4));T[('with ' if m else 'without ')+'B%d M%d T%d G%d'%s]=q
    print(s,o,flush=True)
print('8 unseen tone settings: without %.4f with %.4f'%tuple(np.mean(E[m][-8:]) for m in(0,1)),'unseen gain 6: %.4f %.4f'%(E[0][6],E[1][6]));K=list(T)
for m in('without','with '):
    v=[T[k] for k in K if k.startswith(m)][-8:];print(m,{k:round(float(np.mean([a[k] for a in v])),2) for k in v[0]})

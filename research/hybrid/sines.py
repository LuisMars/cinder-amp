from pdata import *
rng=np.random.default_rng(3);N=16000;W=12000;t=np.arange(N+48)/48000;O=[]
fs=[int(f)*4 for f in np.geomspace(330,5600,60)/4];fs=[f for f in fs if 48000%f]
for i in range(300):
    f=fs[i%len(fs)];g=[1,2,5,8,10,5][i%6];l=10**(rng.uniform(-40,-14)/20);x=(l*np.sin(2*np.pi*f*t+rng.uniform(0,6))).astype(np.float32);y,F=feats(x,cp(POT[g]));O.append((f,y[:N],F[15:15+N]))
np.savez('sines.npz',f=[o[0] for o in O],y=np.stack([o[1] for o in O])*40,F=np.stack([o[2] for o in O]));print(len(O))

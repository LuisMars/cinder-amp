from ped import *
v=np.load('p1.npy');exec(open('p1.py').read().split("# drive levels")[0].split("\n",1)[1]);I=np.flatnonzero(Y[:,900:].std(1)>.004);tr=np.random.default_rng(0).permutation(I)[:90];te=np.setdiff1d(I,tr)[::9]
def ev(dt,tt,p,gi):
    r=[]
    for i in te:
        y=run(X[i],dt(P[i][0]),tt(P[i][1]),1,gi,p);b=9
        for k in range(-3,12):a,q=y[900-k:4380-k],Y[i][900:4380];b=min(b,((a*((a@q)/(a@a))-q)**2).sum()/(q@q))
        r.append(b)
    return np.mean(r)
new=lambda x:(np.exp(3.33*x)-1)/(np.exp(3.33)-1);nt=lambda x:.5+.5*np.sign(x-.5)*abs(2*x-1)**.7;P0=(2.5e-9,.0475,51e3,500e3,20e3,220);P1=(2.5e-9,.0442,47.7e3,584e3,20e3,220);g=np.exp(.233)
print('1.9-2.0 pedal %.3f'%ev(aud,lambda x:x,P0,g),'new knobs %.3f'%ev(new,nt,P0,g),'new knobs and parts %.3f'%ev(new,nt,P1,g))

import gen;from gen import *
def ts(x,rng):
    v=x*4.12;h=lambda y,f,t:S.sosfilt(S.butter(1,f,t,fs=192000,output='sos'),y);u=S.resample_poly(v,4,1);g=10**(rng.uniform(1.0,1.9));a=h(u,720,'high')*g;a=.55*np.arcsinh(a/.18)/np.arcsinh(1/.18);a=np.clip(a,-1.2,1.2)
    y=h(h(u+a,rng.uniform(700,2500),'low'),60,'high');y=S.resample_poly(y,1,4)[:len(x)];return np.clip(y*10**(rng.uniform(-4,10)/20)/4.12,-1,1).astype(np.float32)
if __name__=='__main__':
    import multiprocessing as mp;j,D=stim();gen.rng=np.random.default_rng(77);r2=np.random.default_rng(78);J_=[]
    for i,k in enumerate(TR):
        p=gen.piece(j,D,i,24);J_.append(('tb',k,np.concatenate([ts(p[a:a+6*FS],r2) for a in range(0,len(p),6*FS)])))
    X=np.concatenate([d_[int(len(d_)*.75):][:2*FS] for d_ in D]).astype(np.float32);X=np.concatenate([ts(X[a:a+2*FS],r2) for a in range(0,len(X),2*FS)])
    J_+=[('eb',k,X) for k in LD if k[3:] in HOLD][:6]
    with mp.Pool(2) as p:p.map(make,J_,chunksize=1)

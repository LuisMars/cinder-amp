import rgen,sys;from rgen import *;from train2h import fitted;from multiprocessing import Pool
j_=np.load('d/x_te.npy');rng=np.random.default_rng(3);X=np.concatenate([j_[48000*4:48000*7],.25*j_[48000*8:48000*11]]).astype(np.float32)
def ref(n):
    w='/tmp/kj_%s.wav'%n;sf.write(w,X,FS,subtype='FLOAT');subprocess.run(['tools/render','data/captures/%s.nam'%n,w,w+'o.wav'],check=True,capture_output=True);return sf.read(w+'o.wav')[0].astype(float)
def go(n):
    r=ref(n);P,B,m,t,mv,G=KN[n];o=[f'{n}'];best=(9,)
    for g in(-1.5,-.8,0,.8,1.6):
        l=[]
        for v in((-1.2,-.6,0,.6,1.2,2) if n[:2]!='JP' else (0,)):
            if not(G+g<=10 and mv+v<=10):continue
            KN['tmp']=(P,B,m,t,mv+v,G+g);c=rec2(n);y=E.run((X*VS).astype(np.float32),c,os_=2).copy().astype(float);h=48000*3;e=np.mean([fitted(y[a:a+h-4800],r[a:a+h-4800])[0] for a in(4800,h+4800)]);l.append('%g:%.3f'%(mv+v,e));best=min(best,(e,G+g,mv+v))
        if l:o.append('  gain %g | master '%(G+g)+' '.join(l))
    print('\n'.join(o),'\n  best',best,flush=True)
def rec2(n):
    P,B,m,t,mv,G=KN['tmp'];return cfg({'Preamp':G,'Treble':t,'Mid':m,'Bass':B,'Master':mv,'Presence':P,'Gate':0},{'boost':'none','gate':0,**({'power':'direct'} if n[:2]=='JP' else {})},'Marshall JCM800 2203')
if __name__=='__main__':
    with Pool(2) as p:p.map(go,[k for k in KN],chunksize=1)

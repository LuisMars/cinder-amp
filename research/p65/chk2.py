from base import *;from eng import run
d=lambda n,a,b:sf.read('../web/di_%s.wav'%n,always_2d=True)[0][int(a*FS):int(b*FS),0]
x=np.concatenate([d('chug',0,3),d('thrash',0,3),d('lead',0,3)]).astype(np.float32);f3=63*2**(np.arange(24)/3)
def bands(y):f,P=S.welch(y,FS,nperseg=8192);return np.array([10*np.log10(P[(f>=z/1.122)&(f<z*1.122)].sum()+1e-20) for z in f3])
kn=lambda k:{'Pre gain':k[2],'Bass':k[3],'Mid':k[4],'Treble':k[5],'Post gain':3,'Resonance':k[6],'Presence':k[7]}
if __name__=='__main__':
    E=[]
    for k in LD[::3]:r=cap(k,x,'blind');y=run(x*VS,cfg(kn(k),{'hf':80}),os_=4);e=bands(y)-bands(r);e-=e.mean();E.append(np.sqrt((e**2).mean()));print(nm(k),'%.2f'%E[-1],flush=True)
    print(np.mean(E))

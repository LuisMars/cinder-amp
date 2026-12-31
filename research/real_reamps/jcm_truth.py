"""Captures and Cinder against the recordings of the physical JCM800 2203 they were made from. REF performance, 24 s, delay and level matched."""
import sys;sys.argv=['x','J'];exec(open('../rectifier_net/real.py').read().split("if __name__")[0]);from scipy.optimize import minimize_scalar as MS
V='data/vossen/ref/';di=sf.read(V+'di.wav')[0]
sh=lambda r,t:np.fft.irfft(np.fft.rfft(r,2*len(r))*np.exp(1j*2*np.pi*np.arange(len(r)+1)/(2*len(r))*t))[:len(r)]
def e(y,s):s=s*(y@s)/(s@s);return ((y-s)**2).sum()/(s**2).sum()
def fit_(y,r):
    y=np.asarray(y,float)[9600:-4800];r=np.asarray(r,float)[9600:-4800];c=S.correlate(r,y,'same',method='fft');m=len(r)//2;k=np.arange(m-600,m+600);i=k[np.argmax(abs(c[k]))]-m;t0=float(i);r=r*np.sign(c[m+i])
    o=MS(lambda q:e(y,sh(r,q)),bounds=(t0-3,t0+3),method='bounded');return o.fun,o.x
def bands(y,r):
    P=lambda z:np.array([10*np.log10((S.sosfilt(S.butter(4,[u,v],'band',fs=FS,output='sos'),np.asarray(z,float))[9600:]**2).mean()) for u,v in((60,150),(150,400),(400,1000),(1000,2500),(2500,5000),(5000,10000))]);d=P(y)-P(r);return np.round(d-d.mean(),1)
def cap(n,x):
    w='/tmp/tr.wav';sf.write(w,x.astype(np.float32),FS,subtype='FLOAT');subprocess.run(['tools/render','data/captures/%s.nam'%n,w,w+'o.wav'],check=True,capture_output=True);return sf.read(w+'o.wav')[0][:len(x)]
if __name__=='__main__':
    lv=[20*np.log10(di[i:i+FS*8].std()+1e-9) for i in range(0,len(di)-FS*8,FS*8)];print('DI level per 8 s',np.round(lv).astype(int))
    A=[FS*24,FS*80,FS*120]
    for n,f in(('JP_B2.5M5T5_G8','pre_b25'),('J_B2.5M5T5_G8_MV4','b25_g8_m4'),('J_all11','all11'),('J_x_G6_MV4','x_g6_m4'),('J_x_G8_MV4','x_g8_m4'),('J_SD1_G7_MV4','sd1_g7_m4')):
        r=sf.read(V+f+'.wav')[0];o=[];q=[]
        for a in A:
            x=di[a:a+8*FS];R=r[a:a+8*FS];y=cap(n,x);o.append(fit_(y,R))
            if n in KN:
                c=list(rec(n));c[55]=0;z=eng.run((x*VS).astype(np.float32),c,os_=4);q.append((*fit_(z,R),bands(z,R)))
        print(f.ljust(12),'capture',' '.join('%.3f (%.1f)'%k for k in o),'| Cinder',' '.join('%.3f (%.1f)'%k[:2] for k in q),*( [np.mean([k[2] for k in q],0).round(1)] if q else []),flush=True)

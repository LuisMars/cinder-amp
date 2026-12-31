import sys,os,subprocess;sys.path[:0]=['../../engine','../p65','../jvm','../../engine'];import numpy as np,soundfile as sf,ctypes as C,multiprocessing as mp
import eng_fr as E;from base import cfg;from scipy.signal import resample_poly;from scipy import signal as S
import importlib.util as U
FS=48000;VS=.7746*2**.5*10**(12.2/20)/4.36;E.L.feat.argtypes=[C.c_void_p,C.c_int]
KN={'J_P5B6M8T6_MV6_G7':(5,6,8,6,6,7),'J_P5B6M8T6_MV4_G10':(5,6,8,6,4,10),'J_P5B4M7T9_MV6_G10':(5,4,7,9,6,10),'J_P5B6M8T6_MV6_G10':(5,6,8,6,6,10),'J_B2.5M5T5_G8_MV4':(5,2.5,5,5,4,8),'JP_B2.5M5T5_G8':(5,2.5,5,5,10,8),'J_all11':(10,)*6}
def rec(n):
    if n[0]=='S':return cfg({'Gain':float(n[1:]),'Treble':8.6,'Mid':.1,'Bass':5,'Master':2.5,'Presence':1.2,'Gate':0},{'boost':'none','gate':0},'Mesa Dual Rectifier')
    if n[0]!='J':return cfg({'Gain':float(n[1:]),'Treble':5,'Mid':5,'Bass':5,'Master':2.6,'Presence':5,'Gate':0},{'boost':'none','gate':0},'Mesa Dual Rectifier')
    P,B,m,t,mv,G=KN[n];return cfg({'Preamp':G,'Treble':t,'Mid':m,'Bass':B,'Master':mv,'Presence':P,'Gate':0},{'boost':'none','gate':0,**({'power':'direct'} if n[:2]=='JP' else {})},'Marshall JCM800 2203')
def feats(x,c):
    c=list(c);c[55]=1;c[56]=1;B=np.zeros((len(x)+64,8),np.float32);E.L.feat(B.ctypes.data,1);y=E.run(x.astype(np.float32),c,os_=4).copy();return y,B[15:15+len(x),:int(c[1])+1].copy()
def tail(c,x=None,y0=None,AMP=8.,n=8192):
    """volts added after the last valve to speaker output, averaged over what the amp does while x plays"""
    c=list(c);c[55]=1;c[56]=1
    if x is None:x=np.zeros(FS*12,np.float32)
    N=len(x);r=np.random.default_rng(1);X=0;P=0
    if y0 is None:y0=E.run(x,[*c[:55],0,*c[56:]],os_=4).copy()
    e=r.standard_normal(N+100).astype(np.float32)*AMP;E.L.feat(e.ctypes.data,2);y=E.run(x.astype(np.float32),c,os_=4).copy().astype(float)-y0;E.L.feat(None,0)
    e=e[15:15+N].astype(float);m=2*n;w=np.hanning(m)
    for a in range(4800,N-m-10,m//4):A=np.fft.rfft(w*e[a:a+m]);B=np.fft.rfft(w*y[a-5:a-5+m]);X=X+B*np.conj(A);P=P+abs(A)**2
    H=X/P;f=np.fft.rfftfreq(m,1/FS);h=np.fft.irfft(H);t=np.arange(n);return (h[:n]*np.where(t<1500,1,np.exp(-(t-1500)/1200.))).astype(np.float32)
rng=np.random.default_rng(5)
j=np.load('data/di/jtrain.npy')*.6;D=[np.load('data/di/P3_directinput_%s.npy'%k)*.7 for k in('01','02','04','05','06','07','08','09','10')]
def ts(x,r):
    u=resample_poly(x*4.12,4,1);h=lambda y,f,t:S.sosfilt(S.butter(1,f,t,fs=192000,output='sos'),y);g=10**r.uniform(1.,1.9);a=h(u,720,'high')*g;a=np.clip(.55*np.arcsinh(a/.18)/np.arcsinh(1/.18),-1.2,1.2);y=h(h(u+a,r.uniform(700,2500),'low'),60,'high');return resample_poly(y,1,4)[:len(x)]*10**(r.uniform(-4,10)/20)/4.12
def piece(L,boost):
    o=[]
    while len(o)<L//3:
        d=j[:250*FS] if rng.random()<.6 else D[rng.integers(len(D))];n=int(len(d)*(1 if d.size>200*FS else .75));a=rng.integers(0,max(1,n-3*FS));q=d[a:a+3*FS]
        if len(q)<3*FS or q.std()<.004:continue
        q=q/abs(q).max()*10**(rng.uniform(-30,-3)/20)
        if boost and len(o)%3==2:q=ts(q,rng)
        w=np.ones(len(q));w[:240]=np.linspace(0,1,240);w[-240:]=w[:240][::-1];o.append(np.clip(q*w,-1,1))
    return np.concatenate(o).astype(np.float32)
def make(a):
    t,n,x=a;p='d/%s_%s.npz'%(t,n);c=rec(n);y,F=feats(x*VS,c);w='/tmp/g%d.wav'%os.getpid();sf.write(w,x,FS,subtype='FLOAT');subprocess.run(['tools/render','data/captures/%s.nam'%n,w,w+'o.wav'],check=True,capture_output=True);r=sf.read(w+'o.wav',dtype='float32')[0][:len(x)]
    np.savez(p,y=y,F=F,r=r,h=tail(c,x*VS,y));print(t,n,'%.3f %.3f'%(y.std(),r.std()),F.std(0).round(1),flush=True)
if __name__=='__main__':
    os.makedirs('d',exist_ok=True)
    X=np.concatenate([j[302*FS:310*FS]*1.3,D[0][-3*FS:],D[1][-3*FS:],D[5][-4*FS:-FS],D[8][-6*FS:-3*FS]]).astype(np.float32)
    np.save('d/x_te.npy',X);J_=[('tr',n,piece(54,1)) for n in('R1','R2','R4','R6','R8','R10','J_P5B6M8T6_MV4_G10','J_P5B6M8T6_MV6_G10','J_B2.5M5T5_G8_MV4','JP_B2.5M5T5_G8','J_all11')]+[('te',n,X) for n in('R3','R5','R7','R9','O4','O7','S5','S7.5','S10','J_P5B6M8T6_MV6_G7','J_P5B4M7T9_MV6_G10','J_all11','R6','J_P5B6M8T6_MV4_G10')]
    with mp.Pool(2) as p:p.map(make,J_,chunksize=1)

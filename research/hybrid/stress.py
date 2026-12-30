import sys;sys.path[:0]=['../../engine','../jvm']
import json,time,numpy as np,soundfile as sf
from eng import run,L;from scipy import signal as S
import subprocess
J=subprocess.Popen(['node','../jvm/srv3.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def C(k={},b={}):J.stdin.write(json.dumps(dict(n='Marshall JVM410H',k=k,b=b))+'\n');J.stdin.flush();return json.loads(J.stdout.readline())
x=sf.read('../../web/di_chug.wav',always_2d=True)[0][:48000*4,0];x=x/abs(x).max()
B=[(60,250),(250,1000),(1000,4000),(4000,10000)]
def bands(y):f,P=S.welch(y,48000,nperseg=4096);return np.array([10*np.log10(P[(f>=a)&(f<b)].sum()+1e-20) for a,b in B])
print('chug riff, peak level: change the correction makes, whole and per band, dB')
for name,k,b in(('',{},{}),('808 on',{'Boost drive':3,'Boost tone':5,'Boost level':7},{'boost':'od'})):
    for l in(-50,-30,-20,-12,-6,0,12):
        c=C(k,b);c[55]=1;y=run(x*10**(l/20),c,os_=4);c[55]=0;z=run(x*10**(l/20),c,os_=4);print(name,l,'rms %+.1f'%(20*np.log10(y.std()/z.std())),np.round(bands(y)-bands(z),1),'crest %.1f %.1f'%tuple(20*np.log10(abs(q).max()/q.std()) for q in(y,z)))
c=C();c[55]=1;print('silence: peak',abs(run(np.zeros(48000),c,os_=4)[24000:]).max());n=1e-4*np.random.default_rng(0).standard_normal(96000)
y=run(n,c,os_=4);c[55]=0;z=run(n,c,os_=4);print('hiss %+.1f dB'%(20*np.log10(y[9600:].std()/z[9600:].std())))
t=np.arange(96000)/48000
for f in(1318.5,2637,4640):
    o=[]
    for m in(0,1):
        for os_ in(4,8):
            c[55]=m;y=run(.1*np.sin(2*np.pi*f*t),c,os_=os_)[-48000:]*S.windows.blackmanharris(48000);P=abs(np.fft.rfft(y))**2;q=np.zeros(len(P),bool)
            for h in range(1,int(24000/f)+1):a=int(round(h*f));q[max(0,a-6):a+7]=1
            q[:30]=1;o.append(round(10*np.log10(P[~q].sum()/P.sum()),1))
    print('false tones at %d Hz: off 4x/8x, on 4x/8x'%f,o)
for m,r in((0,0),(1,1),(1,2),(1,4)):c[55]=m;c[56]=r;a=time.time();run(np.tile(x,3)*.3,c,os_=4);print("correction",m,"rate",r,"load %.0f%%"%((time.time()-a)/12*100))
c[55]=1;A=run(x*.3,c,os_=4);A2=run(x*.3,c,os_=2);print('2x quality vs 4x: %.1f dB'%(10*np.log10(((A-A2)[9600:]**2).sum()/(A[9600:]**2).sum())))

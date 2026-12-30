import sys,time
sys.path.insert(0,sys.argv[1])
from eng import *
import json,soundfile as sf
P={p['name']:p['cfg'] for p in json.load(open(sys.argv[2]))};d=sf.read('../web/di_chug.wav',always_2d=True)[0][:96000,0]
def ali(c,f,o,A=.2):
    n=FS;t=np.arange(int(n*1.5))/FS;y=run(A*np.sin(2*np.pi*f*t),c,os_=o)[-n:];Y=np.abs(np.fft.rfft(y*np.hanning(n)))**2;k=np.arange(len(Y));h=np.zeros(len(Y),bool)
    for m in range(1,int(20000/f)+1):h[max(0,m*f-3):m*f+4]=True
    h[:30]=True;return 10*np.log10(Y[(~h)&(k<16000)].sum()/Y[h][30:].sum())
def comp(c):
    t=np.arange(FS//2)/FS;o=[20*np.log10(run(10**(a/20)*np.sin(2*np.pi*196*t),c,os_=4)[-9600:].std()+1e-9) for a in(-70,-60,-50,-40,-10)];return ' '.join('%.0f'%(v-o[-1]) for v in o[:-1])
for n in('Cinder Ultimate','Cinder Tar','Cinder Flare','Peavey 5150','Mesa Mark IIC+'):
    q=list(P[n]);q[21]=0;t=time.time();run(d,q,os_=4);t=(time.time()-t)/2;print(n.ljust(17),'cpu %.2f'%t,'alias 4x',' '.join('%.0f'%ali(q,f,4) for f in(1237,2711)),'2x',' '.join('%.0f'%ali(q,f,2) for f in(1237,2711)),'| gain curve',comp(q),flush=True)

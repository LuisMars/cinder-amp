import sys
from eng import *
import json
P={p['name']:p['cfg'] for p in json.load(open('presets.json'))}
def ali(c,f,os_,A=.2):
    c=list(c);c[21]=0;n=FS;t=np.arange(int(n*1.5))/FS;y=run(A*np.sin(2*np.pi*f*t),c,os_=os_)[-n:];Y=np.abs(np.fft.rfft(y*np.hanning(n)))**2;k=np.arange(len(Y));h=np.zeros(len(Y),bool)
    for m in range(1,int(20000/f)+1):h[max(0,m*f-3):m*f+4]=True
    h[:30]=True;return 10*np.log10(Y[(~h)&(k<16000)].sum()/Y[h][30:].sum())
if __name__=='__main__':
  for n in('Cinder Ultimate','Peavey 5150','Diezel VH4','Mesa Mark IIC+','Marshall 1959 Super Lead'):
      for f in(1237,2711,4603):print(n[:16].ljust(17),f,'Hz  alias dB:',' '.join('%dx %.0f'%(o,ali(P[n],f,o)) for o in(2,4,8)))
  # how far each quality setting is from a very fine reference, small signal and driven
  import soundfile as sf
  x=sf.read('../web/di_chug.wav',always_2d=True)[0][:FS*3,0]
  for n in('Cinder Ultimate','Peavey 5150'):
      c=list(P[n]);c[21]=0;R=run(x,c,os_=16);F=lambda y:np.abs(np.fft.rfft(y))**2;f=np.fft.rfftfreq(len(x),1/FS)
      for o in(2,4,8):
          y=run(x,c,os_=o);print(n[:16],'%dx'%o,'null vs 16x %.0f dB'%(10*np.log10(((y-R)**2).sum()/(R**2).sum())),'tilt dB',[round(float(10*np.log10(F(y)[(f>=a)&(f<b)].sum()/F(R)[(f>=a)&(f<b)].sum())),2) for a,b in((80,200),(500,1500),(2000,4000),(4000,7000),(7000,12000))])

from pw2 import *
sys.path.insert(0,'data/jvm/lib');from eng_pw import run as prun
from load import get
import itertools
a0=slice(44100*300,44100*314)
def data(g):return up(get((5,5,5,g),'preamp')[a0]),-up(get((5,5,5,g),'speakerout')[a0])
def unexp(y,r):
    f,C=csd(y,r,FS,nperseg=4096);_,A=welch(y,FS,nperseg=4096);_,B=welch(r,FS,nperseg=4096);return 10*np.log10((B*(1-abs(C)**2/(A*B+1e-30))).sum()/B.sum())
if __name__=='__main__':
    x,r=data(5);print('real',np.round(fr_(x,r),1),'nonlin %.1f'%unexp(x,r))
    base=cfg('Friedman BE-100' if 0 else 'Friedman BE-100',{'Presence':5,'Resonance':5},b={'eq':0,'boost':'none'});base[21]=0
    for dr in(3,6,10,20,40):
        q=list(base);q[22]=dr;q[16]=1;q[11:16]=[0]*5;y=prun(x,q,os_=4);e,l,g=esr(y,r);print('volts',dr*4.36,np.round(fr_(x,y),1),'own nonlin %.1f'%unexp(x,y),'ESR %.1f dB lag %d'%(e,l),'left after any filter %.1f'%unexp(y,r))

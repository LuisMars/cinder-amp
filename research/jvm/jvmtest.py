"""The finished JVM preset against the real JVM410H, guitar input to speaker output, on playing not used to find the parts."""
import sys;sys.argv=['x','4','2','0','0']
from prefit3 import *;from load import TEST as TEST_;from score import score,table
from eng_pw import run as prun
J3=subprocess.Popen(['node','data/jvm/srv3.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def pc(k,b={}):J3.stdin.write(json.dumps(dict(n='Marshall JVM410H',k=k,b=b))+'\n');J3.stdin.flush();return json.loads(J3.stdout.readline())
z=np.load('r0_2.npy');lv=full_(z)[1];X=[0,1,5,10];pot=[.0165,.2051,1.];gk=lambda g:float(iaud(np.exp(np.interp(g,[1,5,10],np.log(pot)))))
pp=np.load('pfit2.npy')
def amp(x,B,M_,T,g,drive=None):
    q=pc(dict(Bass=B,Mid=M_,Treble=T,Gain=gk(g),Master=10),dict(power='direct'));q[50:56]=[1]*6;y=run(x*lv,q,os_=4);return y-y[:100].mean()
def spk(y,r,dr=1.5):
    from pw4 import make
    q=make(pp[:9],1.);y=y/abs(y).max()*.6;q[22]=dr;return lfilter([(1+.99657)/2,-(1+.99657)/2],[1,-.99657],prun(y,q,os_=4))
def take(s,w,a,L=8.):sl=slice(int(44100*a),int(44100*(a+L)));return up(get(s,w)[sl])
if __name__=='__main__':
    P={};S={}
    for s in((5,5,5,5),(5,5,5,1),(5,5,5,2),(5,5,5,8),(5,5,5,10),(1,3,7,5),(3,7,1,5),(0,10,0,5),(0,0,10,5),(0,10,10,5),(10,0,0,5),(10,0,10,5),(10,10,0,5)):
        x=take(s,'input',320);r=take(s,'preamp',320);y=amp(x,*s);nm='B%d M%d T%d G%d'%s+(' held out' if s in TEST_ else '');P[nm]=score(y,r);S[nm]=score(spk(y,r),take(s,'speakerout',320))
    print('PREAMP OUT');table(P);print('SPEAKER OUT');table(S)
    h=[v for k_,v in S.items() if 'held' in k_];print('held out mean ESR, speaker: %.3f'%np.mean([10**(v['waveform dB']/10) for v in h]),'preamp %.3f'%np.mean([10**(v['waveform dB']/10) for k_,v in P.items() if 'held' in k_]))

import sys,os,subprocess;sys.path[:0]=['../p65','../jvm','../../engine'];import numpy as np,soundfile as sf
from base import cfg;from eng import run;from score import score
FS=48000;D=lambda n,a,b:sf.read('../../web/di_%s.wav'%n,always_2d=True)[0][int(a*FS):int(b*FS),0]
x=np.concatenate([D('chug',0,1.6),D('thrash',0,1.6),D('lead',0,1.6)]).astype(np.float32);VS=.7746*2**.5*10**(12.2/20)/4.36
def nam(n):
    p='data/captures/r_%s.npy'%n
    if not os.path.exists(p):sf.write('/tmp/zz.wav',x,FS,subtype='FLOAT');subprocess.run(['tools/render','data/captures/'+n+'.nam','/tmp/zz.wav','/tmp/zo.wav'],check=True,capture_output=True);np.save(p,sf.read('/tmp/zo.wav')[0][:len(x)])
    return np.load(p).astype(float)
def t(n,a,k,b={}):
    y=run(x*VS,cfg({**k,'Gate':0},{'boost':'none','gate':0,**b},a),os_=2);s=score(y,nam(n));print(n.ljust(20),' '.join('%s %.2f'%i for i in s.items()),flush=True)
if __name__=='__main__':
    q=lambda p,b,m,t_,mv,g:{'Presence':p,'Bass':b,'Mid':m,'Treble':t_,'Master':mv,'Preamp':g}
    J='Marshall JCM800 2203'
    for n,v in(('J_P5B6M8T6_MV6_G7',(5,6,8,6,6,7)),('J_P5B6M8T6_MV4_G10',(5,6,8,6,4,10)),('J_P5B4M7T9_MV6_G10',(5,4,7,9,6,10)),('J_P5B6M8T6_MV6_G10',(5,6,8,6,6,10)),('J_B2.5M5T5_G8_MV4',(5,2.5,5,5,4,8)),('J_all11',(10,)*6)):t(n,J,q(*v))
    for b in('direct',):t('JP_B2.5M5T5_G8',J,q(5,2.5,5,5,10,8),{'power':b})
    for g in(1,2,3,4,5,6,8,10):t('R%d'%g,'Mesa Dual Rectifier',{'Gain':g,'Treble':5,'Mid':5,'Bass':5,'Master':2.6,'Presence':5})

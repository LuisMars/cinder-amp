"""Clips for the blind test. Two channels per file, aligned and equally loud."""
import sys;exec(open('jvm_exam.py').read().split("def yr(")[0]);import soundfile as sf;from scipy import signal as SG;from scipy.signal import fftconvolve
FS=48000;cab=sf.read('../../engine/site/v30.wav')[0];O='out/site/clips/'
def kw(y):return SG.lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],SG.lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],y))
def save(n,Z,L=6):
    Z=[np.asarray(z,float)[:L*FS].copy() for z in Z];w=np.ones(len(Z[0]));w[:480]=np.linspace(0,1,480);w[-4800:]=np.cos(np.linspace(0,np.pi/2,4800))**2;Z=[z*w/np.sqrt((kw(z*w)**2).mean()) for z in Z];Z=np.array(Z);Z*=.85/abs(Z).max();sf.write(O+n+'.wav',Z.T,FS,subtype='PCM_16')
SH=lambda y,t:np.fft.irfft(np.fft.rfft(y,2*len(y))*np.exp(-1j*2*np.pi*np.arange(len(y)+1)/(2*len(y))*t))[:len(y)]
if __name__=='__main__':
    z=np.asarray(get((5,5,5,5),'input'),float);fs=44100;print('levels from 300 s',[int(round(20*np.log10(z[fs*t:fs*(t+2)].std()+1e-9))) for t in range(300,366,2)])
    for k,(s,a) in enumerate((((5,5,5,6),301),((0,10,0,5),317),((3,7,1,5),331),((1,3,7,5),308),((10,10,0,5),343),((0,10,10,5),324))):
        x=seg(s,'input',a-1,8)*LV;r=seg(s,'speakerout',a-1,8).astype(float);y=A.run(x,cfg_(s,1,*v),os_=8).astype(float);e_v,t=fit_(y,r)
        if y@SH(r,-t)<0:r=-r
        y=SH(y,t);y,r=[fftconvolve(q,cab)[FS:FS*8] for q in(y,r)];B=lambda q:np.array([10*np.log10((SG.sosfilt(SG.butter(4,b,'band',fs=FS,output='sos'),q)**2).mean()) for b in((60,150),(150,400),(400,1000),(1000,2500),(2500,5000),(5000,10000))]);d=B(y)-B(r);d-=d.mean()
        print(k+1,s,'error %.4f delay %.2f'%(e_v,t),'after cab corr %.4f'%np.corrcoef(y,r)[0,1],'tone dB',d.round(1),flush=True);save('jvm%d'%(k+1),(r,y))

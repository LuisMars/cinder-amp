from fit import *
import warnings;warnings.filterwarnings('ignore')
from scipy import signal as SG
V=sf.read('../web/v30.wav')[0];cv=lambda y:fftconvolve(y,V)[:len(y)]
B=[50,80,125,200,315,500,800,1250,2000,3150,5000,8000]
D=[ld('chug',0,5),ld('thrash',0,5)]
def feat(y):
    f,Pw=welch(y,FS,nperseg=8192);r=np.array([10*np.log10(Pw[(f>=q/1.26)&(f<q*1.26)].sum()+1e-20) for q in B]);r=r-r[5:10].mean()
    z=SG.sosfilt(SG.butter(3,[60,400],'band',fs=FS,output='sos'),y);e=np.sqrt(np.convolve(z*z,np.ones(480)/480,'same'))[::48];gap=20*np.log10(np.percentile(e,90)/np.percentile(e,15))
    z=SG.sosfilt(SG.butter(3,[800,5000],'band',fs=FS,output='sos'),y);e=np.sqrt(np.convolve(z*z,np.ones(240)/240,'same'))[::48];g2=20*np.log10(np.percentile(e,95)/np.percentile(e,15))
    # flatness 1-5k: noise-like (fizz) against tonal
    F,t,Z=SG.stft(y,FS,nperseg=4096);m=(F>1000)&(F<5000);Q=abs(Z[m])**2+1e-16;w=Q.sum(0);fl=10*np.log10(np.exp(np.log(Q).mean(0))/Q.mean(0));fl=(fl*w).sum()/w.sum()
    cr=20*np.log10(np.percentile(abs(y),99.9)/y.std());return np.r_[r,gap,g2,fl,cr]
N=[str(b) for b in B]+['gapLo','gapHi','flat','crest']
CAP=['Helga B 5150 BlockLetter - Boosted','Helga B 5150 BlockLetter - NoBoost','Helga B 6505+ Red ch - MXR Drive','Helga B 6534+ OD808','Helga B III Red - 805 Boost','Helga B III Blue - M77 Boost','Helga B JSX Ultra - OD808','Luis R driftwood purple nightmare TS engaged','Tudor N Driftwood Nightmare Low Gain   TS','Tim R 5152 Lead + TS9','Tim R JCM2000 L2 G8 805\'d','Tim R Splawn Pro Mod G12 Gear 3 OD2 TS9','Phillipe P Bugera6262-Lead-M77-ESR0,020','Roman A BUGERA_333_BOOSTED','Roman A YERASOV_MESHUGGAH_BOOSTED','Tim R Jet City G9 Boosted','Phillipe P JVM-OD2-RD-NoDrive-ESR0,003','Phillipe P LaneyGH100S-Hi-MidGain-ESR0,003','Roman A LT_MESA_MARKIV_1']
def popstat():
    p='pop.npz'
    if os.path.exists(p):q=np.load(p);return q['A']
    A=np.array([np.mean([feat(cv(nam(n,x))) for x in D],0) for n in CAP]);np.savez(p,A=A);return A
if __name__=='__main__':
    A=popstat();print(' '*20,' '.join(n.rjust(5) for n in N));line=lambda n,v:print(n[:20].ljust(20),' '.join('%5.1f'%a for a in v))
    for n,a in zip(CAP,A):line(n[8:],a)
    md=np.median(A,0);sd=A.std(0);line('MEDIAN',md);line('SD',sd)
    for n in('Cinder Ultimate','Cinder Tar','Cinder Flare','Peavey 5150','Mesa Dual Rectifier','Soldano SLO-100','Diezel VH4','ENGL Powerball','Bogner Uberschall','Friedman BE-100','Mesa Mark IIC+','Marshall JCM2000 DSL'):
        q=cfg(n,os_=4);v=np.mean([feat(cv(run(x,q,os_=4))) for x in D],0);line(n,v);print(' '*20,' '.join('  ***' if abs(z)>2 else '   * ' if abs(z)>1.4 else '     ' for z in (v-md)/sd),flush=True)

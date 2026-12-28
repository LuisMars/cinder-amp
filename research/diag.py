import sys;sys.path.insert(0,'../engine')
from ref import *
from scipy.signal import resample_poly,stft
T,_=sf.read('../y_PedalNetRT/data/ts9_test1_in_FP32.wav');T=resample_poly(T,160,147);H,_=sf.read('../y_Automated-GuitarAmpModelling/Data/test/ht1-input.wav');H=resample_poly(H if H.ndim==1 else H[:,0],160,147)
def LS(y,n=1024):
    f,t,Z=stft(y,FS,nperseg=n,noverlap=n*3//4);P=np.abs(Z)**2;e=np.geomspace(70,9000,33);return np.array([10*np.log10(P[(f>=a)&(f<b)].sum(0)+P[(np.abs(f-a)).argmin()]*.01+1e-9) for a,b in zip(e[:-1],e[1:])])
def dist(a,b):
    A,B=LS(a/a.std()),LS(b/b.std());w=A.max(0)>A.max()-45;A,B=A[:,w],B[:,w];D=B-A;D=D-np.median(D,1)[:,None];return np.sqrt((np.clip(D,-20,20)**2).mean(1)),D
if __name__=='__main__':
    for nm,x in(('ts9 DI',T),('ht1 DI',H)):
        S=LS(x[:FS*60]);e=np.convolve(x**2,np.ones(2400)/2400,'same');F=np.abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/FS);print(nm,'peak %.2f rms %.3f'%(abs(x).max(),x.std()),'low share',round(float(F[(f>70)&(f<130)].sum()/F.sum()),2),'loud 1s blocks:',[int(i) for i in np.argsort([x[i*FS:(i+1)*FS].std() for i in range(len(x)//FS)])[::-1][:12]])
    R=['Helga B 5150 BlockLetter - NoBoost','Helga B 6505+ Red ch - NoBoost','Helga B III Red - NoBoost','Tim R JCM2000 L2 G6','Phillipe P JVM-OD2-RD-NoDrive-ESR0,003','Roman A LT_MESA_MARKIV_1']
    for nm,x in(('ts9',T[FS*20:FS*50]),('ht1',H[:FS*30])):
        x=x/abs(x).max()*.35;sf.write('/tmp/dx.wav',x,FS,subtype='FLOAT');r={n:nam(n,'/tmp/dx.wav') for n in R}
        m={n:run(x,P[n],os_=4) for n in('Peavey 5150','Soldano SLO-100','Mesa Dual Rectifier','Marshall JCM2000 DSL','Mesa Mark IIC+','Cinder Ultimate')}
        A=r[R[0]];print('---',nm,'distance to the real 5150, dB: all | lows mids highs');
        for q,y in list(r.items())[1:]+list(m.items()):
            d,_=dist(A,y);print(q[:36].ljust(37),'%.2f | %.1f %.1f %.1f'%(np.sqrt((d**2).mean()),d[:8].mean(),d[8:22].mean(),d[22:].mean()),'crest %.1f vs %.1f'%(crest(y),crest(A)))

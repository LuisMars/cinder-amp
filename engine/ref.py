import numpy as np,soundfile as sf,subprocess,json,os
from eng import run
FS=48000;C=[63,100,160,250,400,630,1000,1600,2500,4000,6300,10000]
def ltas(y):
    F=np.abs(np.fft.rfft(y))**2;f=np.fft.rfftfreq(len(y),1/FS);r=np.array([10*np.log10(F[(f>=c/1.26)&(f<c*1.26)].sum()+1e-12) for c in C]);return r-r[4:9].mean()
ir=sf.read('../web/c412.wav')[0]
def cab(y,h=ir):return np.convolve(y,h)[:len(y)]
def nam(n,wav,g=1.):
    x,_=sf.read(wav);sf.write('/tmp/i.wav',x*g,FS,subtype='FLOAT');subprocess.run(['../core/b/tools/render','../real/'+n+'.nam','/tmp/i.wav','/tmp/o.wav'],capture_output=True,check=True);return sf.read('/tmp/o.wav')[0][:len(x)]
P={p['name']:p['cfg'] for p in json.load(open('presets.json'))}
def crest(y):return 20*np.log10(np.percentile(abs(y),99.9)/y.std())
if __name__=='__main__':
    f=lambda n,y:print(n[:34].ljust(35),' '.join('%4d'%v for v in ltas(y)),'| crest %.1f'%crest(y))
    print(' '*35,' '.join('%4d'%c for c in C))
    w='../web/di_riff.wav';x=sf.read(w)[0];f('DI',x);H=20*np.log10(np.abs(np.fft.rfft(ir,48000))+1e-9);print('IR'.ljust(35),' '.join('%4d'%(H[c]-H[[400,630,1000,1600,2500]].mean()) for c in C))
    print('--- amp only, no cab: REAL');R=['Helga B 5150 BlockLetter - NoBoost','Helga B 5150 BlockLetter - Boosted','Helga B 6505+ Red ch - NoBoost','Helga B III Red - NoBoost','Tim R JCM2000 L2 G6','Phillipe P JVM-OD2-RD-NoDrive-ESR0,003','Roman A LT_MESA_MARKIV_1','Phillipe P LaneyGH100S-Hi-MidGain-ESR0,003','Tim R Fender TwinVerb Norm Bright','Tim R Splawn Pro Mod 2nd Gear - G12']
    r={n:nam(n,w) for n in R}
    for n in R:f(n,r[n])
    print('--- MINE');S=['Peavey 5150','Cinder Ultimate','Soldano SLO-100','Mesa Dual Rectifier','Diezel VH4','Friedman BE-100','Marshall JCM2000 DSL','Marshall JCM800 2203','Fender Twin Reverb'];
    m={n:run(x,P[n]) for n in S}
    for n in S:f(n,m[n])
    print('--- with cab');
    for n in R[:5]:f('REAL '+n,cab(r[n]))
    for n in S[:5]:f(n,cab(m[n]))

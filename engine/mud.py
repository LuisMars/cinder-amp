import sys,glob,numpy as np,soundfile as sf,librosa
from ref import *
C2=[50,80,125,200,315,500,800,1250,2000,3150,5000,8000,12500]
def L(y,H=None):
    F=np.abs(np.fft.rfft(y))**2;f=np.fft.rfftfreq(len(y),1/FS);r=np.array([10*np.log10(F[(f>=c/1.26)&(f<c*1.26)].sum()+1e-15) for c in C2]);return r-r[5:10].mean()
def mud(y):
    F=np.abs(np.fft.rfft(y))**2;f=np.fft.rfftfreq(len(y),1/FS);b=lambda a,c:F[(f>=a)&(f<c)].sum();return 10*np.log10(b(150,450)/b(1500,5000)),10*np.log10(b(60,150)/b(1500,5000))
def show(n,y):print(n[:38].ljust(39),' '.join('%4d'%v for v in L(y)),'| mud %.1f low %.1f'%mud(y))
if __name__=='__main__':
    d=sf.read('site/di_chug.wav',always_2d=True)[0][:,0];print(' '*39,' '.join('%4d'%c for c in C2))
    for g in(1,.4):
        sf.write('/tmp/d.wav',d*g,FS);print('--- input gain',g);show('DI',d)
        for n in[f[8:-4] for f in glob.glob('../real/*Cab*.nam')]:
            if 'Lead' in n or 'OD2' in n:show('RIG '+n[11:],nam(n,'/tmp/d.wav'))
        show('REAL 5150 + my cab',cab(nam('Helga B 5150 BlockLetter - NoBoost','/tmp/d.wav')));show('mine 5150',cab(run(d*g,P['Peavey 5150'])));show('mine Ultimate',cab(run(d*g,P['Cinder Ultimate'])))
    # cab population: every 4x12 recording at hand, analysed only
    R=[];N=[]
    for f in glob.glob('../x_Speaker-Cabinets-IRs/**/*.wav',recursive=True):
        try:
            x,s=sf.read(f);x=x.mean(1) if x.ndim>1 else x
            if len(x)<256 or abs(x).max()<1e-4:continue
            H=np.abs(np.fft.rfft(x,s))**2;f0=np.arange(len(H));r=np.array([10*np.log10(H[(f0>=c/1.26)&(f0<c*1.26)].mean()+1e-15) for c in C2]);r-=r[5:10].mean();R.append(r);N.append(f)
        except Exception as e:pass
    R=np.array(R);v=[i for i,n in enumerate(N) if any(k in n.lower() for k in('v30','mesa','recto','ngl','engl'))]
    print('--- cabs',len(R),'V30 type',len(v));print('my cab'.ljust(39),end=' ');H=np.abs(np.fft.rfft(ir,FS))**2;f0=np.arange(len(H));r=np.array([10*np.log10(H[(f0>=c/1.26)&(f0<c*1.26)].mean()) for c in C2]);print(' '.join('%4d'%q for q in r-r[5:10].mean()))
    print('median all'.ljust(39),' '.join('%4d'%q for q in np.median(R,0)));print('median V30 type'.ljust(39),' '.join('%4d'%q for q in np.median(R[v],0)));print('V30 quartiles'.ljust(39),' '.join('%4d'%q for q in np.percentile(R[v],25,0)),'/',' '.join('%4d'%q for q in np.percentile(R[v],75,0)))
    print(sorted({N[i].split('/')[2] for i in v}))

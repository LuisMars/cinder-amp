from mud import *
import subprocess
def mx(y,m):
    y.astype(np.float32).tofile('/tmp/a.f32');subprocess.run(['node','mixrun.js','/tmp/a.f32','/tmp/b.f32',str(m)],check=True);return np.fromfile('/tmp/b.f32',np.float32).astype(float)
def gap(y): # how far the level falls between palm mutes, low band 60-400 Hz: deeper is cleaner
    from scipy import signal as S
    z=S.sosfilt(S.butter(3,[60,400],'band',fs=FS,output='sos'),y);e=np.sqrt(np.convolve(z*z,np.ones(480)/480,'same'))[::48];return 20*np.log10(np.percentile(e,90)/np.percentile(e,15))
if __name__=='__main__':
    d=sf.read('site/di_chug.wav',always_2d=True)[0][:,0];sf.write('/tmp/d.wav',d,FS)
    A={'REAL 5150':cab(nam('Helga B 5150 BlockLetter - NoBoost','/tmp/d.wav'))};
    for n in('Cinder Ultimate','Peavey 5150','Soldano SLO-100','Mesa Dual Rectifier','Diezel VH4','Bogner Uberschall','ENGL Powerball','Friedman BE-100','Marshall JCM800 2203'):A[n]=cab(run(d,P[n]))
    print(' '*39,' '.join('%4d'%c for c in C2))
    for m in(0,5,7):
        print('mud cut',m)
        for n in A:y=mx(A[n],m);show(n,y);print('      gap %.1f'%gap(y)) if n in('REAL 5150','Cinder Ultimate','Peavey 5150') else 0

from diag import *
from mixtest import mx,L,C2,mud,gap
import glob,librosa
I={k:sf.read(f'site/{k}.wav')[0] for k in('v30','c412')}
RG=[os.path.basename(f)[:-4] for f in glob.glob('../real/*Cab*.nam') if 'Clean' not in f]
if __name__=='__main__':
    print(' '*39,' '.join('%4d'%c for c in C2))
    x=H[:FS*20];x=x/abs(x).max()*.35;sf.write('/tmp/dx.wav',x,FS,subtype='FLOAT');M=[]
    for n in RG:
        y=nam(n,'/tmp/dx.wav');l=L(y);M.append(l);print(('RIG '+n[8:])[:38].ljust(39),' '.join('%4d'%v for v in l),'| mud %.1f crest %.1f'%(mud(y)[0],crest(y)))
    print('median rig'.ljust(39),' '.join('%4d'%v for v in np.median(M,0)))
    for n in('Peavey 5150','Cinder Ultimate','Mesa Dual Rectifier'):
        a=run(x,P[n],os_=4)
        for k in I:
            for m in(0,2.5,5):y=mx(cab(a,I[k]),m);print(f'{n[:18]} {k} mud{m}'.ljust(39),' '.join('%4d'%v for v in L(y)),'| mud %.1f crest %.1f'%(mud(y)[0],crest(y)))

import re
from mixtest import *
d=sf.read('site/di_chug.wav',always_2d=True)[0][:,0];sf.write('/tmp/d.wav',d,FS)
if __name__=='__main__':
    import sys;m=5;print(' '*39,' '.join('%4d'%c for c in C2))
    for n in('Helga B 5150 BlockLetter - NoBoost','Helga B 5150 BlockLetter - Boosted','Helga B 6505+ Red ch - NoBoost','Helga B III Red - NoBoost','Tim R JCM2000 L2 G6','Roman A LT_MESA_MARKIV_1'):
        r=nam(n,'/tmp/d.wav');y=mx(cab(r),m);show('REAL '+n[:30],y);print('      gap %.1f crest amp %.1f'%(gap(y),crest(r)))
    for n in list(P):
        if len(sys.argv)>1 and not any(a in n for a in sys.argv[1:]):continue
        a=run(d,P[n]);y=mx(cab(a),m);show(n,y);print('      gap %.1f crest amp %.1f rms %.1f'%(gap(y),crest(a),20*np.log10(a.std())))

from ref import *
import json
P={p['name']:p['cfg'] for p in json.load(open('presets.json'))}
d=sf.read('site/di_chug.wav',always_2d=True)[0][:,0]
def sg(f,A=1e-4):
    t=np.arange(FS//2)/FS;y=f(A*np.sin(2*np.pi*700*t))[-9600:];return y
def comp(f):
    # output level against input level, sustained 196 Hz note: how early it saturates
    t=np.arange(FS//2)/FS;o=[]
    for db in(-70,-60,-50,-40,-30,-20,-10):
        y=f(10**(db/20)*np.sin(2*np.pi*196*t))[-9600:];o.append(20*np.log10(y.std()+1e-9))
    return np.array(o)-o[-1]
if __name__=='__main__':
    def real(n):
        def f(x):sf.write('/tmp/g.wav',x,FS,subtype='FLOAT');return nam(n,'/tmp/g.wav')
        return f
    print('peak of riff',abs(d).max());print('output re full, for input',(-70,-60,-50,-40,-30,-20,-10))
    for n in P:
        c=list(P[n]);c[21]=0;f=lambda x:run(x,c,os_=4);print(n[:24].ljust(26),' '.join('%4.0f'%v for v in comp(f)),'crest riff %.1f, riff -12 dB %.1f'%(crest(f(d)),crest(f(d*.25))))
    for n in('Helga B 5150 BlockLetter - NoBoost','Helga B 5150 BlockLetter - Boosted','Helga B 6505+ Red ch - NoBoost','Helga B III Red - NoBoost','Roman A LT_MESA_MARKIV_1'):f=real(n);print(('REAL '+n)[:25].ljust(26),' '.join('%4.0f'%v for v in comp(f)),'crest riff %.1f, riff -12 dB %.1f'%(crest(f(d)),crest(f(d*.25))))

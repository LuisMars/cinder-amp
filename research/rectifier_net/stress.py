import sys;sys.argv=['x','R']+sys.argv[1:];exec(open('exam_engine.py').read().split("if __name__")[0]);net=int(sys.argv[2]);name=sys.argv[3]
def cf(**b):
    k={'Gain':8.,'Treble':5,'Mid':5,'Bass':5,'Master':2.6,'Presence':5,'Gate':0} if net==3 else {'Preamp':9.,'Treble':5,'Mid':6,'Bass':5,'Master':5,'Presence':5,'Gate':0}
    return cfg({**k,'Boost drive':3,'Boost level':8,'Boost tone':6},{'boost':'none','gate':0,**b},name)
def R(x,c,on):c=list(c);c[55]=net if on else 0;return eng.run(x.astype(np.float32),c,os_=4).copy().astype(float)
t=np.arange(48000*2)/48000;o={0:[],1:[]}
for f in(82,146,330,587,880,1318,2093,3520):
    N=48000;f=round(f)
    for lv in(.05,.4):
        for on in(0,1):
            y=R(lv*np.sin(2*np.pi*f*t),cf(),on)[N:];p=abs(np.fft.rfft(y*np.hanning(N)))**2;k=np.zeros(len(p),bool)
            for h in range(0,24001,f):k[max(0,h-3):h+4]=1
            o[on].append(10*np.log10(p[~k][:20000].sum()/p[k].sum()))
print('false notes dB, circuit',np.round(o[0],0),'with network',np.round(o[1],0))
for lb,x in(('silence',np.zeros(96000)),('hiss',np.random.default_rng(1).standard_normal(96000)*1e-4),('10x too loud',8*np.sin(2*np.pi*110*t)),('clicks',(np.arange(96000)%12000==0)*3.)):
    a,b=[R(x,cf(),k) for k in(0,1)];print(lb,'level off/on %.5f %.5f'%(a[48000:].std(),b[48000:].std()),'peak %.2f %.2f'%(abs(a).max(),abs(b).max()),'dc %.4f'%b[48000:].mean(),np.isfinite(b).all())
X=np.load('d/x_te.npy')[:48000*6]
for bo in('none','od'):
    a,b=[R(X*VS,cf(boost=bo),k) for k in(0,1)];S1=lambda z:np.array([np.sqrt((S.sosfilt(S.butter(3,[u,v],'band',fs=48000,output='sos'),z)**2).mean()) for u,v in((60,150),(150,400),(400,1000),(1000,2500),(2500,5000),(5000,10000))]);print('pedal',bo,'tone change dB by band',np.round(20*np.log10(S1(b)/S1(a)),1),'difference %.3f'%fitted(b,a)[0])

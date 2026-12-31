import sys;exec(open('exam_engine.py').read().split("if __name__")[0])
t=np.arange(96000)/48000;FR=(82,146,330,587,880,1318,2093,3520)
def m(run):
    o=[]
    for f in FR:
        for lv in(.05,.4):
            y=run(lv*np.sin(2*np.pi*f*t))[48000:];p=abs(np.fft.rfft(y*np.hanning(48000)))**2;k=np.zeros(len(p),bool)
            for h in range(0,24001,f):k[max(0,h-3):h+4]=1
            o.append(10*np.log10(p[~k][:20000].sum()/p[k].sum()))
    return np.array(o)
def cap(n):
    def r(x):w='/tmp/fn.wav';sf.write(w,(x/VS).astype(np.float32),FS,subtype='FLOAT');subprocess.run(['tools/render','data/captures/%s.nam'%n,w,w+'o.wav'],check=True,capture_output=True);return sf.read(w+'o.wav')[0]
    return r
def en(c,net=None,os_=4):
    c=list(c)
    if net is not None:c[55]=net
    return lambda x:eng.run(x.astype(np.float32),c,os_=os_).astype(float)
pr=lambda l,v:print(l.ljust(28),np.round(v).astype(int),'mean power %.1f'%(10*np.log10((10**(v/10)).mean())),flush=True)
for n in('R5','R8'):pr('real capture '+n,m(cap(n)));pr('circuit',m(en(rec(n),0)));pr('circuit+network',m(en(rec(n),3)));pr('same, 8x quality',m(en(rec(n),3,8)))
pr('5150 network',m(en(cfg({},{'boost':'none'},'Peavey 5150'))));pr('JVM network',m(en(cfg({},{'boost':'none'},'Marshall JVM410H'))))

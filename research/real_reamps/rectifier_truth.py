exec(open('data/vossen/lowcut.py').read().split("\nif __name__=='__main__'")[0]);U='data/vossen/rect/';d2=sf.read(U+'di.wav')[0];off=133488;L=5*FS
print('DI rms %.1f dB, JCM DI %.1f dB'%(20*np.log10(d2.std()),20*np.log10(di.std())))
for n,f in(('S5','s5'),('S7.5','s75'),('S10','s10')):
    r=sf.read(U+f+'.wav')[0][off:];o=[]
    for g in(-4,-2,0,2,4,6):
        c=list(rec(n));c[55]=3;o.append([fit_(eng.run((d2[w:w+L]*VS*10**(g/20)).astype(np.float32),c,os_=2),r[w:w+L])[0] for w in(FS*24,FS*60,FS*100)])
    print(f,' '.join('%+d: %s'%(g,'/'.join('%.3f'%q for q in k)) for g,k in zip((-4,-2,0,2,4,6),o)),flush=True)

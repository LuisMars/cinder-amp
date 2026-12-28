from cmp import *
o={};CB=json.load(open('cabs.json'))
import scipy.signal as S
for n in P:
    x=d[:FS*6]; h=sf.read('../web/%s.wav'%CB[n])[0][:4096].copy();h=np.r_[h,np.zeros(4096-len(h))];h[3072:]*=np.cos(np.arange(1024)/1024*np.pi/2)**2;h/=np.sqrt((h**2).sum());y=mx(np.convolve(run(x,P[n],os_=4),h)[:len(x)]*.4,1.5);o[n]=round(float(min(-18-20*np.log10(y.std()),-1.5-20*np.log10(abs(y).max()))),1)
json.dump(o,open('outdb.json','w'));print(o)

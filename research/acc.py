import sys;sys.path.insert(0,sys.argv[1])
import numpy as np,json,soundfile as sf
from eng import run
from scipy.optimize import minimize_scalar
from scipy.signal import fftconvolve
P={p['name']:p['cfg'] for p in json.load(open('w/presets.json'))};d=sf.read('../web/di_chug.wav',always_2d=True)[0][:96000,0];h=sf.read('../web/c412.wav')[0];c=lambda y:fftconvolve(y,h)[:len(y)]
e=lambda a,b:10*np.log10(((a-b)[200:-200]**2).sum()/(b[200:-200]**2).sum())
def ef(a,b):
    N=len(a);A=np.fft.rfft(a);w=2*np.pi*np.fft.rfftfreq(N);return minimize_scalar(lambda t:e(np.fft.irfft(A*np.exp(1j*w*t),N),b),bounds=(-1.5,1.5),method='bounded').fun
for n in P:
    q=list(P[n]);q[21]=0;r=c(run(d,q,os_=16));print(n[:24].ljust(25),*['%.0f'%ef(c(run(d,q,os_=o)),r) for o in(2,4)],flush=True)

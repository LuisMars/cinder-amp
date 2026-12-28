# Brutal Pack 1.0 by Bastian Karschewski, Jester Dyne Productions, CC0: 44.1 kHz originals to 48 kHz, first 104 ms, faded
import numpy as np,soundfile as sf,glob
from scipy.signal import resample_poly
for k,n in(('v30','26 - Brutal 14'),('v30r','24 - Brutal 12')):
    x,s=sf.read(f'plugins/MPC Guitar/irs/{n}.wav');y=resample_poly(x,160,147,window=('kaiser',10));y=y[:5000].copy();y[-1250:]*=np.cos(np.linspace(0,np.pi/2,1250))**2;p=np.argmax(abs(y));print(k,'peak',p,'sign',np.sign(y[p]),'energy after 85 ms dB',10*np.log10((y[4096:]**2).sum()/(y**2).sum()));sf.write(f'site/{k}.wav',y/abs(y).max()*.9,48000,subtype='PCM_24')

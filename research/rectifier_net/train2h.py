import numpy as np
def frac(r,t):N=len(r);w=2*np.pi*np.arange(N+1)/(2*N);return np.fft.irfft(np.fft.rfft(r.astype(np.float64),2*N)*np.exp(1j*w*t))[:N]
def fitted(y,r):
    if y@r<0:r=-r
    e=lambda t:(lambda s:((y-(y@s)/(s@s)*s)**2).sum()/(((y@s)/(s@s)*s)**2).sum())(frac(r,t));return min((e(t),t) for t in np.arange(-10,12,.5))

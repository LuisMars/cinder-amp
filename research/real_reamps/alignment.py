import sys;sys.argv=['x','R'];exec(open('../rectifier_net/real.py').read().split("if __name__")[0]);from scipy.optimize import minimize_scalar as M
X=np.load('d/x_te.npy')
def sh(r,t):N=len(r);w=2*np.pi*np.arange(N+1)/(2*N);return np.fft.irfft(np.fft.rfft(r,2*N)*np.exp(1j*w*t))[:N]
def e(y,s):s=s*(y@s)/(s@s);return ((y-s)**2).sum()/(s**2).sum()
T=(.02,.05,.1,.25,.5,1,2,3)
print('a capture against itself, late by',T)
for n in('R3','R5','R9','S5','S10'):
    r=np.load('d/te_%s.npz'%n)['r'][9600:].astype(float);print(n,' '.join('%.2f%%'%(100*e(r,sh(r,t))) for t in T))
print('Cinder against capture: half-sample search | fine search | worst case of not aligning (0) | after also undoing phase per band')
A=[]
for n in('R3','R5','R7','R9','S5','S7.5','S10','R6'):
    r=np.load('d/te_%s.npz'%n)['r'][9600:].astype(float);y=go(n,3,X=X)[0][9600:]
    if y@r<0:r=-r
    c,t=fitted(y,r);m=M(lambda q:e(y,sh(r,q)),bounds=(t-.6,t+.6),method='bounded');R=sh(r,m.x)
    # one fixed smooth filter (64 taps either side, whole clip): what any constant EQ and phase difference is worth
    L=33;N=2**18;f=S.csd(R,y,48000,nperseg=4096)[1];p=S.welch(R,48000,nperseg=4096)[1];H=f/p
    def ap(H):h=np.fft.irfft(H);h=np.roll(h,2048)*np.hanning(4096);return S.fftconvolve(R,h)[2048:2048+len(R)]
    # each split into: phase only, gain only, both
    v=(100*c,100*m.fun,100*e(y,r),100*e(y,ap(H/abs(H))),100*e(y,ap(abs(H))),100*e(y,ap(H)));A.append(v);print(n,'%+.2f'%m.x,'  '.join('%.2f%%'%q for q in v),flush=True)
print('mean',np.round(np.mean(A,0),2),'(half-step, fine, unaligned, +phase only, +EQ only, +both)')

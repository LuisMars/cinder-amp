from pw4 import *
def H(a,b):
    f,C=csd(a,b,FS,nperseg=8192);_,A=welch(a,FS,nperseg=8192);H=C/A;return f,H
fT,HT=H(x,r);_,R=welch(r,FS,nperseg=8192);m=(fT>35)&(fT<14000);w=np.sqrt(R[m]/R[m].sum());ff=fT[m]
def cres(p,full=0):
    _,Y=H(nz,prun(nz,make(p[:9]),os_=2));Y=Y[m]*np.exp(-2j*np.pi*ff*p[9]*1e-5)*(1j*ff/(1j*ff+abs(p[10])+1e-3));g=(np.conj(Y*w)*HT[m]*w).sum()/((abs(Y*w)**2).sum());g=g.real
    d=(g*Y-HT[m])*w/np.sqrt((abs(HT[m]*w)**2).sum());return d if full else np.r_[d.real,d.imag,(p[:9]-P0)*np.array([.01]*9)]
if __name__=='__main__':
    s=least_squares(cres,np.r_[np.load('pfit.npy'),-1.,3.],diff_step=.02,max_nfev=40);p=s.x;print(np.round(p,2),'linear ESR %.1f dB'%(20*np.log10(np.linalg.norm(cres(p,1)))));np.save('pfit2.npy',p)
    from scipy.signal import lfilter
    a=np.exp(-2*np.pi*abs(p[10])/FS)
    def hp(y):return lfilter([(1+a)/2,-(1+a)/2],[1,-a],y)
    for nm,sl in(('fitted section',slice(44100*300,44100*314)),('new section',slice(44100*340,44100*354))):
        for g in(1,5,10):
            X=up(get((5,5,5,g),'preamp')[sl]);Rr=-up(get((5,5,5,g),'speakerout')[sl]);print(nm,'gain',g,[('%.1f'%(dr*abs(X).max()*4.36),'%.1f'%esr(hp(prun(X,make(p[:9],dr),os_=4)),Rr)[0]) for dr in(1,2,3,4,5,6)])

import sys;sys.argv=['x','1','x'];exec(open('jvm_whole.py').read().split("if __name__=='__main__'")[0]);from scipy.signal import lfilter
def hp(y,f):
    if not f:return y
    a=np.exp(-2*np.pi*f/48000);return lfilter([(1+a)/2,-(1+a)/2],[1,-a],np.asarray(y,float))
s=(5,5,5,5);x=seg(s,'input',26,5)*LV;r=seg(s,'speakerout',26,5)
B={}
for ma in(3,4,5,5.3,5.7,6,6.5):
    for pr,re in((4.5,3),(7,3),(4.5,5)):B[ma,pr,re]=A.run(x,cfg_(s,1,ma,pr,re),os_=2)
for f in(0,10,18,26,35,45):
    o=sorted((fit_(hp(y,f),r)[0],k) for k,y in B.items());print('low cut',f,'Hz: best error %.4f with Master, Presence, Resonance'%o[0][0],o[0][1],'| second %.4f'%o[1][0],o[1][1],flush=True)

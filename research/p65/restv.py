import sys;sys.path.insert(0,'data/p65/f');import eng_f6 as F6,numpy as np,ctypes as C
def rest(c,ns): # plate volts at idle, read through the probe
    o=[]
    for s in range(ns):
        z=np.zeros(4800,np.float32)
        try:y=F6.run(z,list(c),probe=s,os_=4)
        except TypeError:
            b=F6.L.cfgbuf()
            for i,a in enumerate(c):b[i]=a
            b[0]=4;b[55]=0;F6.L.init(48000);F6.L.process(z.ctypes.data,len(z),s);y=z
        o.append(float(y[-1]))
    return o

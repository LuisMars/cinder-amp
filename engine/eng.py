import ctypes,numpy as np,os
L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'libeng.so'))
L.cfgbuf.restype=ctypes.POINTER(ctypes.c_double);L.init.argtypes=[ctypes.c_double]
FS=48000;LAT=31
def run(x,cfg,probe=-1,os_=8):
    """cfg: the 'engine' list from a saved recipe (compiled by parts.js)."""
    c=L.cfgbuf()
    for i,a in enumerate(cfg):c[i]=a
    c[0]=os_
    if not L.init(FS):raise ValueError('bad recipe')
    y=np.r_[np.asarray(x,np.float32),np.zeros(LAT+1,np.float32)].astype(np.float32)
    L.process(y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),len(y),probe);return y[LAT:LAT+len(x)] if probe<0 else y[:len(x)]

import sys;sys.path.insert(0,'../rectifier_net');from finger import *
t=np.arange(FS)/FS;LV=np.arange(-90,1,3.)
def curve(n,f):
    x=np.concatenate([10**(l/20)*np.sin(2*np.pi*f*t[:12000])*np.minimum(1,np.minimum(np.arange(12000),12000-np.arange(12000))/480) for l in LV]);y=cap(n,np.r_[np.zeros(12000),x]);w=np.exp(-2j*np.pi*f*np.arange(6000)/FS)*np.hanning(6000);return np.array([20*np.log10(abs((y[12000+i*12000+4800:12000+i*12000+10800]*w).sum())+1e-12) for i in range(len(LV))])-LV
if __name__=='__main__':
    for n,s in(('J_P5B6M8T6_MV6_G7','2023 gain 7'),('J_P5B6M8T6_MV4_G10','2023 gain 10'),('J_P5B6M8T6_MV6_G10','2023 gain 10'),('J_P5B4M7T9_MV6_G10','2023 gain 10'),('J_x_G6_MV4','2024 gain 6'),('JP_B2.5M5T5_G8','2024 gain 8, preamp'),('J_B2.5M5T5_G8_MV4','2024 gain 8'),('J_x_G8_MV4','2024 gain 8'),('J_all11','2024 gain 10')):
        o=[]
        for f in(500,1000,2000):
            g=curve(n,f);g0=np.median(g[5:9]);i=np.argmax(g<g0-3);o.append(LV[i-1]+(g[i-1]-(g0-3))/(g[i-1]-g[i])*3 if i else np.nan)
        print(s.ljust(22),n.ljust(20),'loses 3 dB at input',np.round(o,1),flush=True)

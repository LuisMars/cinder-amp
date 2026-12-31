import rgen;from rgen import *;from train2h import fitted
X=np.load("d/x_te.npy")[:48000*8]
for n in("R1","R2","R4","R6","R8","R10","S5","S10"):
    w='/tmp/kn.wav';sf.write(w,X,FS,subtype='FLOAT');subprocess.run(['tools/render','data/captures/%s.nam'%n,w,w+'o.wav'],check=True,capture_output=True);r=sf.read(w+'o.wav')[0][9600:48000*8].astype(float);o=[];b=float(n[1:])
    for g in({"R1":(-.9,-.75,-.6,-.4),"R2":(-.5,-.4,-.3,-.2,-.1),"R4":(.2,.35,.5,.65),"R6":(.1,.25,.4,.55),"R8":(.3,.45,.6,.75),"R10":(-2.2,-1.8,-1.4,-1),"S5":(0,.15,.3,.45),"S10":(-2.2,-1.8,-1.4,-1)}[n]):
        if not 0<b+g<=10:continue
        c=rec(('R' if n[0]=='O' else n[0])+'%g'%(b+g));c=list(c);c[55]=0;y=E.run((X*VS).astype(np.float32),c,os_=2).copy()[9600:].astype(float);y=np.r_[y[:]];o.append('%g: %.3f'%(b+g,fitted(y,r)[0]))
    print(n,' '.join(o),flush=True)

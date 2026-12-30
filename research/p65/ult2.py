from ult import *;import subprocess
def nam(c,x):
    a='/tmp/u.wav';sf.write(a,x,FS,subtype='FLOAT');subprocess.run(['render','data/captures/'+c+'.nam',a,a+'o.wav'],capture_output=True,check=True);return sf.read(a+'o.wav')[0][:len(x)]
G=ld('groove',0,4);A2=np.array([feat(cv(nam(c,G))) for c in CAP]);m2=np.median(A2,0);s2=np.maximum(A2.std(0),.3)
t=P['Peavey 5150']['tubes'];b=dict(tubes=t,stack='p5150',at=6,follower=0,master=0,power='engl',eq=1,vb=390,hf=80,boost='od',gate=0,cab='v30')
kn={'Boost drive':2.3,'Boost tone':6.7,'Boost level':4.7,'Pre gain':3.0,'Treble':6.2,'Mid':2.8,'Bass':4.5,'Post gain':4.1,'Presence':3.7,'Depth punch':4.5,'80 Hz':4.9,'240 Hz':5.6,'750 Hz':4.6,'2.2 kHz':4.4,'6.6 kHz':3.4,'Gate':0}
new=bc(kn,b,'Peavey 5150');print('net',new[55])
def g(q):
    f=lambda a:20*np.log10(run(G*10**(a/20),q,os_=2)[4800:].std()+1e-12);return f(0)-f(-30)
for d in ({'Pre gain':4},{'Pre gain':5},{'Pre gain':5,'Boost level':6},{'Pre gain':6},{'Pre gain':5,'Boost level':6,'Mid':3.3,'2.2 kHz':4.6}):
    q=bc({**kn,**d},b,'Peavey 5150');z=(feat(cv(run(G,q,os_=4)))-m2)/s2;print(d,'rms z %.2f'%np.sqrt((z**2).mean()),'gain -%.1f'%g(q),flush=True)

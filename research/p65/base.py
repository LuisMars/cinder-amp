import sys,os,re,glob,json,subprocess,numpy as np,soundfile as sf
sys.path[:0]=['data/p65','data/jvm','../engine']
from scipy import signal as S
FS=48000;VS=.7746*2**.5*10**(11.5/20)/4.36
CAPS={}
for f in glob.glob('data/p65/cap/**/*.nam',recursive=True):
    m=re.search(r'1992 (Ld|Rhy) ?(SD1|GS|M94SE)? ?Pr-(\d+) B-(\d+) M-(\d+) T-(\d+) Po-3 R-(\d+) P-([\d.]+)\.nam',f);CAPS[(m[1],m[2] or '',*[int(m[k]) for k in range(3,8)],float(m[8]))]=f
LD=sorted(k for k in CAPS if k[0]=='Ld' and not k[1]);RH=sorted(k for k in CAPS if k[0]=='Rhy' and not k[1])
nm=lambda k:'%s%s_Pr%d_B%d_M%d_T%d_R%d_P%g'%k
def cap(k,x,tag):
    p='data/p65/r/%s_%s.npy'%(tag,nm(k))
    if not os.path.exists(p):
        os.makedirs('data/p65/r',exist_ok=True);a='/tmp/c%d.wav'%os.getpid();o=a[:-4]+'o.wav';sf.write(a,x,FS,subtype='FLOAT');subprocess.run(['render',CAPS[k],a,o],capture_output=True,check=True);np.save(p,sf.read(o,dtype='float32')[0][:len(x)])
    return np.load(p)
J=subprocess.Popen(['node','data/p65/srv.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def cfg(k={},b={},n='Peavey 5150',**q):J.stdin.write(json.dumps(dict(n=n,k=k,b=b,**q))+'\n');J.stdin.flush();return json.loads(J.stdout.readline())

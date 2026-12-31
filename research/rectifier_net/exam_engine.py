import sys;sys.path[:0]=['.'];import rgen;from rgen import *;from train2h import fitted
sys.path.insert(0,'../../engine');import eng,time
def go(n,net,os_=4,X=None):
    c=list(rec(n if n[0]!='O' else 'R'+n[1:]));c[55]=net;t=time.time();y=eng.run((X*VS).astype(np.float32),c,os_=os_).copy().astype(float);return y,(time.time()-t)/len(X)*FS
if __name__=='__main__':
    X=np.load('d/x_te.npy');A=sys.argv[1]
    for p in sorted(glob.glob('d/te_%s*.npz'%A) if 0 else __import__('glob').glob('d/te_*.npz')):
        n=os.path.basename(p)[3:-4]
        if (n[0]=='J')!=(A=='J'):continue
        r=np.load(p)['r'][9600:].astype(float);o=[]
        for net in(0,3 if A=='R' else 4):y,t=go(n,net,X=X);o.append('%.3f (%+.1f)'%fitted(y[9600:],r)+' cpu %.0f%%'%(100*t))
        print(n.ljust(20),' | '.join(o),flush=True)

import zipfile,io,soundfile as sf,numpy as np,re,os
Z=zipfile.ZipFile('data/jvm/j.zip');I={}
for i in Z.namelist():
    m=re.match(r'final/(test/)?B(\d+)_M(\d+)_T(\d+)_G(\d+)/.*-(input|preamp|speakerout)\.wav',i)
    if m:I[tuple(int(m[k]) for k in(2,3,4,5)),m[6]]=(i,bool(m[1]))
SET=sorted({k[0] for k in I});TEST=[s for s in SET if I[s,'input'][1]]
def get(s,w):
    p='data/jvm/c/%d_%d_%d_%d_%s.npy'%(*s,w)
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True);x,fs=sf.read(io.BytesIO(Z.read(I[s,w][0])),dtype='float32');np.save(p,x.squeeze());open(p[:-4]+'.fs','w').write(str(fs))
    return np.load(p,mmap_mode='r')
if __name__=='__main__':
    print(len(SET),'settings, test',TEST)
    for s in SET:
        r=[get(s,w) for w in('input','preamp','speakerout')];print(s,r[0].shape,open('data/jvm/c/%d_%d_%d_%d_input.fs'%s).read(),['%.1f/%.2f'%(20*np.log10(np.std(a)+1e-12),abs(a).max()) for a in r],flush=True)

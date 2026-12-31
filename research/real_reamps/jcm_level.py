exec(open('jcm_truth.py').read().split("if __name__=='__main__'")[0]);from multiprocessing import Pool
a=FS*24;b=FS*88;L=5*FS;W=(a,b)
def go_(n):
    real={'JP_B2.5M5T5_G8':'pre_b25','J_B2.5M5T5_G8_MV4':'b25_g8_m4','J_all11':'all11'}.get(n);o=[]
    R=[(sf.read(V+real+'.wav')[0][w:w+L] if real else None) for w in W]
    import tempfile
    for i,w in enumerate(W):
        if R[i] is None:
            p='/tmp/lv_%s_%d.wav'%(n,i);sf.write(p,di[w:w+L].astype(np.float32),FS,subtype='FLOAT');subprocess.run(['tools/render','data/captures/%s.nam'%n,p,p+'o.wav'],check=True,capture_output=True);R[i]=sf.read(p+'o.wav')[0][:L]
    for g in(-12,-9,-6,-3,0,3,6,9):
        c=list(rec(n));c[55]=0;o.append(np.mean([fit_(eng.run((di[w:w+L]*VS*10**(g/20)).astype(np.float32),c,os_=2),R[i])[0] for i,w in enumerate(W)]))
    k=np.array((-12,-9,-6,-3,0,3,6,9));return n,real,o,k[int(np.argmin(o))]
if __name__=='__main__':
    print('input level, dB:      ',' '.join('%6d'%g for g in(-12,-9,-6,-3,0,3,6,9)))
    with Pool(2) as p:
        for n,real,o,k in p.imap(go_,['J_P5B6M8T6_MV6_G7','J_P5B6M8T6_MV4_G10','J_P5B6M8T6_MV6_G10','J_P5B4M7T9_MV6_G10','JP_B2.5M5T5_G8','J_B2.5M5T5_G8_MV4','J_all11']):print(('2024 ' if real else '2023 ')+n[:18].ljust(18),' '.join('%6.3f'%q for q in o),'best',k,flush=True)

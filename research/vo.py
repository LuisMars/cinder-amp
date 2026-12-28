from pop import *
from eq import ltf
A=popstat();md=np.median(A,0);sd=np.maximum(A.std(0),[3,2.5,2.5,1.5,1.2,1,.8,.6,.8,1,1.3,1.6,1.3,1.9,.5,.7])
PR={p['name']:p for p in json.loads(subprocess.run(['node','-e','console.log(JSON.stringify(require("../engine/parts.js").PRESETS))'],capture_output=True,text=True).stdout)}
Dq=[ld('chug',0,2.5),ld('thrash',0,2.5)]
REF={'Peavey 5150':['Helga B 5150 BlockLetter - NoBoost'],'Marshall JCM2000 DSL':['Tim R JCM2000 L2 G6','Tim R JCM2000 L2 G8'],'Marshall JCM800 2203':['Phillipe P JVM-OD1-GR-NoDrive-ESR0,015'],'Mesa Mark IIC+':['Roman A LT_MESA_MARKIV_1']}
W=np.r_[[.5,1,1,1,1,1,1,1,1,1.2,1.5,1.5],[1,.5,1,.7]]
def feats(n,v,D=Dq,os_=2):
    k={a[2:]:b for a,b in v.items() if a[:2]=='k:'};q=cfg(n,k,b={'hf':v.get('hf',0)},os_=os_);return np.mean([feat(cv(run(x,q,os_=os_))) for x in D],0)
def target(n):
    if n in REF:return np.mean([np.mean([feat(cv(nam(c_,x))) for x in Dq],0) for c_ in REF[n]],0),.2
    return md,{'Cinder Tar':1.4,'Cinder Flare':1.3,'Orange Rockerverb':1.2,'Soldano SLO-100':1.}.get(n,.8)
def cost(f,t,z0,v,v0):
    z=np.maximum(0,abs(f-t)/sd-z0)*W;pen=sum(.03*(v[k]-v0[k])**2 for k in v if k[:2]=='k:')+.15*np.log2(1+v['hf']/150);return (z**2).sum()+pen
ST=json.loads(os.environ.get('ST','{}'))
def tune(n,keys):
    t,z0=target(n);v0={'k:'+k:float(PR[n]['knobs'][k]) for k in keys if k in PR[n]['knobs']};v0['hf']=0.;v=dict(v0);f0=feats(n,v);b=c0=cost(f0,t,z0,v,v0)
    for r,(st,hs) in enumerate(((2,(100,220,470,1000,2200)),(1,None),(.5,None))):
        for k in ['hf']+[k for k in v if k!='hf']:
            cand=[(k,x) for x in (hs or (v['hf']*.7,v['hf']*1.4))] if k=='hf' else [(k,v[k]+st),(k,v[k]-st)]
            for kk,x in cand:
                w=dict(v);w[kk]=min(10,max(.5,x)) if kk!='hf' else x
                e=cost(feats(n,w),t,z0,w,v0)
                if e<b-.02:v,b=w,e
    return v0,v,c0,b,f0,feats(n,v),t
if __name__=='__main__':
    K=['Treble','Mid','Bass','Presence','Resonance','Deep','Depth punch','80 Hz','240 Hz','750 Hz','2.2 kHz','6.6 kHz']
    for n in sys.argv[1:]:
        v0,v,c0,b,f0,f1,t=tune(n,K);print(json.dumps({'n':n,'v':{k:round(x,1) for k,x in v.items()},'cost':[round(float(c0),1),round(float(b),1)]}));L_=lambda s,x:print('   ',s.ljust(7),' '.join('%5.1f'%a for a in x));L_('before',f0);L_('after',f1);L_('target',t);sys.stdout.flush()

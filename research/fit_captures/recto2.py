from recto import *;import json
NAMES='gl Cg R68 C2 R47 Dg hf ck1 ck2 rk3 cp3 rd3 c4 cs1 rs rm c2s c3s ms pr id Rk vb rt tk mk bk dT psd ra'.split()
D0=json.load(open('recto.json'))
def model(n,xx,D,os_=2):
    G=float(n[1:])/10;s=n[0]=='S';Q,b=spec(D);g_=lambda k,z=1:float(E(D.get(k,0)*z));g=law(4.6*E(.6*D.get('gl',0)),G)
    st=Q['S']['rect'];st[1]=20e-9*g_('c2s');st[2]=20e-9*g_('c3s');st[3]=250e3*g_('rt',.3)
    Q['W']['rect']['Ra']=1900*g_('ra',.5)
    # noon on this amp's tone pots, in terms of our knobs; the ends stay where they are
    k=lambda v,o:float(np.clip(v+o*(1-abs(v-5)/5),0,10))
    t,m,ba,pr,ma=(8.6+.6*D.get('dT',0),.1,5,1.2,2.5) if s else (5,5,5,5,2.6)
    return run(xx,cfg({'Gain':iaud(g),'Treble':k(t,1.5*D.get('tk',0)),'Mid':k(m,1.5*D.get('mk',0)),'Bass':k(ba,1.5*D.get('bk',0)),'Master':min(10,ma*E(.5*D.get('ms',0))),'Presence':min(10,pr*.3*E(D.get('pr',0))),'Gate':0},{'boost':'none','gate':0,'tubes':[['q1'],['q2','n2'],['q3','n3'],['q4','n4']],**b},'Mesa Dual Rectifier',**Q),os_=os_).astype(float)
if __name__=='__main__':
    # start: last fit, on the presence scale of the old shelf
    import lm;S0=dict(D0);S0['c2s']=S0['c3s']=S0.pop('c23');S0['pr']=0;S0['id']=.6
    os.environ['PARTS']='../../engine/bak/v21/parts.js'
    p0=np.array([S0.get(k,0) for k in NAMES]);old=model;lm_model=lambda n,x_,D:old(n,x_,{k:D[k]+S0.get(k,0) for k in NAMES})
    d=fit(lm_model,NAMES,['R2','R4','R7','R10','S5','S10'],['R1','R3','R5','R6','R8','R9','S7.5'],it=7,prior=.07);json.dump({k:float(v+S0.get(k,0)) for k,v in d.items()},open('recto2.json','w'))

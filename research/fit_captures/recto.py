from lm import *
E=np.exp;iaud=lambda r:float(np.log10(1+99*np.clip(r,1e-6,1))/2*10);law=lambda a,v:(np.exp(a*v)-1)/(np.exp(a)-1)
NAMES='gl Cg R68 C2 R47 Dg hf ck1 ck2 rk3 cp3 rd3 c4 cs1 rs rm c23 ms pr id Rk vb'.split()
def spec(D):
    g=lambda n,s=1:float(E(D.get(n,0)*s))
    return dict(T={'q1':[220e3,1800,1e-6*g('ck1'),0,0],'q2':[100e3,1800,1e-6*g('ck2'),0,0],'q3':[100e3,39e3*g('rk3',.6),0,1e-9*g('cp3'),0],'q4':[220e3,1800,1e-6*g('ck1'),0,0]},
     N={'n2':[['C',20e-9],['R',680e3*g('R68',.6),2e-9*g('C2')],['S',2.2e6],['P','Gain',1e6,1e-9*g('Cg')],['R',470e3*g('R47',.6)],['D',20e-12*g('Dg')]],'n3':[['C',20e-9],['R',470e3*g('rd3',.6)],['S',1e6]],'n4':[['C',20e-9*g('c4')],['S',330e3],['R',220e3]]},
     S={'rect':[680e-12*g('cs1',.6),20e-9*g('c23'),20e-9*g('c23'),250e3,1e6,25e3*g('rm',.6),47e3*g('rs',.6),0]},W={'rect':{'id':.6*g('id',.6),'Rk':470*g('Rk',.6)}}),{'hf':920*g('hf'),'vb':405*g('vb',.3)}
def model(n,xx,D,os_=2):
    red=n[0]=='R';G=int(n[1:])/10;Q,b=spec(D);g=law(4.6*E(.6*D.get('gl',0)),G)
    return run(xx,cfg({'Gain':iaud(g),'Treble':5,'Mid':5,'Bass':5,'Master':min(10,2.6*E(.5*D.get('ms',0))),'Presence':5*E(D.get('pr',0)),'Gate':0},{'boost':'none','gate':0,'tubes':[['q1'],['q2','n2'],['q3','n3'],['q4','n4']],**b},'Mesa Dual Rectifier',**Q),os_=os_).astype(float)
if __name__=='__main__':
    import json;D=fit(model,NAMES,['R2','R4','R6','R8','R10'],['R1','R3','R5','R7','R9'],it=6);json.dump({k:float(v) for k,v in D.items()},open('recto.json','w'))

from recto import *
KN={'J_P5B6M8T6_MV6_G7':(5,6,8,6,6,7),'J_P5B6M8T6_MV4_G10':(5,6,8,6,4,10),'J_P5B4M7T9_MV6_G10':(5,4,7,9,6,10),'J_P5B6M8T6_MV6_G10':(5,6,8,6,6,10),'J_B2.5M5T5_G8_MV4':(5,2.5,5,5,4,8),'JP_B2.5M5T5_G8':(5,2.5,5,5,10,8),'J_all11':(10,)*6}
NJ='gl Cg R47 C47 ck1 rk1 rk2 rk3 R4b C4b cs1 rs rm c23 rt ms pr id Rk vb hf nf Rf Cc inp ff'.split()
def specj(D):
    g=lambda n,s=1:float(E(D.get(n,0)*s))
    return dict(T={'q1':[100e3,2700*g('rk1',.6),.68e-6*g('ck1'),0,0],'q2':[100e3,10e3*g('rk2',.6),0,0,0],'q3':[100e3,820*g('rk3',.6),0,0,0]},
     N={'n2':[['C',22e-9],['R',470e3*g('R47',.6),470e-12*g('C47')],['P','Preamp',1e6,1e-9*g('Cg')]],'n3':[['C',22e-9],['R',470e3*g('R4b',.6),470e-12*g('C4b')],['S',470e3]]},
     S={'marshall':[470e-12*g('cs1',.6),22e-9*g('c23'),22e-9*g('c23'),220e3*g('rt',.3),1e6,25e3*g('rm',.6),33e3*g('rs',.6),0]},W={'el34':{'id':.6*g('id',.6),'Rk':470*g('Rk',.6),'nf':47e3*g('nf'),'Rf':5e3*g('Rf'),'Cc':22e-9*g('Cc')}}),{'vb':320*g('vb',.3),'hf':300*(g('hf')-1) if D.get('hf',0)>0 else 0}
def modelj(n,xx,D,os_=2):
    P_,b_,m,t_,mv,G=KN[n];Q,b=specj(D);g=law(4.6*E(.6*D.get('gl',0)),G/10);mm=iaud(law(4.6*E(.6*D.get('ms',0)),mv/10))
    if n[:2]=='JP':b['power']='direct'
    return run(xx/1.023*E(.5*D.get('inp',0)),cfg({'Preamp':iaud(g),'Treble':t_,'Mid':m,'Bass':b_,'Master':mm,'Presence':10*law(1e-3+D.get('pr',0)*2,P_/10),'Gate':0},{'boost':'none','gate':0,'tubes':[['q1'],['q2','n2'],['q3','n3']],**b},'Marshall JCM800 2203',**Q),os_=os_).astype(float)
if __name__=='__main__':
    import json;D=fit(modelj,NJ,['JP_B2.5M5T5_G8','J_P5B6M8T6_MV4_G10','J_P5B6M8T6_MV6_G10','J_all11'],['J_P5B6M8T6_MV6_G7','J_P5B4M7T9_MV6_G10','J_B2.5M5T5_G8_MV4'],it=7);json.dump({k:float(v) for k,v in D.items()},open('jcm.json','w'))

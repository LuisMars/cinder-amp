from blind import *
def best(n,a,kn,k):
    r=nam(n);o=[]
    for g in(1,2,3,4,5,6,7,8,9,10):
        s=score(run(x*VS,cfg({**k,kn:g,'Gate':0},{'boost':'none','gate':0},a),os_=2),r);o.append((s['tone dB'],s['unlinked dB'],g))
    a_=min(o);b=min(o,key=lambda q:q[1]);print(n.ljust(20),'best tone %.2f dB at Gain %g | best wave match %.1f dB at Gain %g'%(a_[0],a_[2],b[1],b[2]),flush=True)
for g in(1,2,3,4,5,6,7,8,9,10):best('R%d'%g,'Mesa Dual Rectifier','Gain',{'Treble':5,'Mid':5,'Bass':5,'Master':2.6,'Presence':5})
for n,v in(('J_P5B6M8T6_MV6_G7',(5,6,8,6,6)),('J_B2.5M5T5_G8_MV4',(5,2.5,5,5,4)),('J_P5B6M8T6_MV6_G10',(5,6,8,6,6))):best(n,'Marshall JCM800 2203','Preamp',dict(zip(('Presence','Bass','Mid','Treble','Master'),v)))

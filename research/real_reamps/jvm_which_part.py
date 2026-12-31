exec(open('jvm_exam.py').read().split("def yr(")[0])
c=cfg_((5,5,5,5),1,*v);print('indices now',{i:c[i] for i in(34,35,50,51,52)})
P=[((5,5,5,1),40),((5,5,5,5),60),((5,5,5,10),90),((5,5,5,4),120)];D=[(cfg_(s,1,*v),seg(s,'input',a,5)*LV,seg(s,'speakerout',a,5)) for s,a in P]
def E_(ch,f=0):
    o=[]
    for c,x,r in D:
        c=list(c)
        for i,q in ch.items():c[i]=q
        o.append(fit_(hp(A.run(x,c,os_=2),f),r)[0])
    return np.mean(o)
print('end filter 42 Hz %.4f'%E_({},42),flush=True)
print('transformer limit, Hz',{f:round(E_({51:f}),4) for f in(14,30,60,100,150,220,300)},flush=True)
print('inverter coupling cap, nF',{q:round(E_({34:q*1e-9}),4) for q in(22,14,10,7,5)},flush=True)

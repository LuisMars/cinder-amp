exec(open('jvm_low_cut.py').read().split("s=(5,5,5,5)")[0]);import pickle,os
v=(4,4.5,3)
def yr(s,a,L=8,v=v):return A.run(seg(s,'input',a,L)*LV,cfg_(s,1,*v),os_=4),seg(s,'speakerout',a,L)
T=[yr(s,a,6) for s,a in(((5,5,5,1),40),((5,5,5,5),60),((5,5,5,10),90),((5,5,5,4),120))]
g={f:np.mean([fit_(hp(y,f),r)[0] for y,r in T]) for f in(30,38,42,46,50,55,62,72)};print('one pole',{k:round(q,4) for k,q in g.items()});f0=min(g,key=g.get)
g2={(a,b):np.mean([fit_(hp(hp(y,a),b),r)[0] for y,r in T]) for a in(12,20,28) for b in(18,26,34,42)};k2=min(g2,key=g2.get);print('two poles, best',k2,round(g2[k2],4),flush=True)
del T
R=[]
for s in SET:
    if s[3]==0 or not(s in TEST or s[:3]==(5,5,5)):continue
    y,r=yr(s,308);p=fit_(A.run(seg(s,'input')*LV,cfg_(s,1,10,direct=1),os_=4),seg(s,'preamp'))[0];q=(s in TEST,p,fit_(y,r)[0],fit_(hp(y,f0),r)[0]);R.append(q);print('B%d M%d T%d G%d'%s,'unseen tone' if q[0] else '','preamp %.4f | whole amp as shipped %.4f | with %d Hz low cut %.4f'%(q[1],q[2],f0,q[3]),flush=True)
R=np.array(R);[print(('unseen tone' if t else 'noon'),R[R[:,0]==t].mean(0)[1:].round(4)) for t in(0,1)]

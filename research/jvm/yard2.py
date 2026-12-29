# the new scorecard on amps we only have captures of: is ours closer to its model than another real amp is?
import sys;sys.path.insert(0,'tools');sys.path.insert(0,'data/jvm')
from fit import *;from score import score,table
x=np.concatenate([ld('groove',1,5),ld('doom',1,5)]);q=lambda n:(lambda c_:run(x,c_,os_=4))(cfg(n,os_=4))
R=nam('Helga B 5150 BlockLetter - Boosted',x);T={}
T['CINDER 5150 boosted']=score(q('Peavey 5150, boosted'),R)
for n in('Helga B 6505+ Red ch - MXR Drive','Helga B 6534+ OD808','Helga B III Red - 805 Boost','Tim R 5152 Lead + TS9','Helga B 5150 BlockLetter - NoBoost'):T['real: '+n[8:]]=score(nam(n,x),R)
table(T)

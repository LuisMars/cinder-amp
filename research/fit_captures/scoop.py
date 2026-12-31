from shipt import *
def g(n,k,b={}):
    y=run(xs*VS,cfg({**k,'Gate':0},{'boost':'none','gate':0,**b},'Mesa Dual Rectifier'),os_=4).astype(float);e,d=res(y,S(n));return round(float((e**2).sum()),3),round(float(np.sqrt((d**2).mean())),2)
if __name__=='__main__':
    for n,G in(('S5',5),('S7.5',7.5),('S10',10)):print(n,g(n,{'Gain':G,'Treble':8.6,'Mid':.1,'Bass':5,'Master':2.5,'Presence':1.2}),flush=True)


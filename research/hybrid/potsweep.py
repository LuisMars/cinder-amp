from train import *;from data import render,comp as cc,iaud,J
import json as js
def cp(pt):J.stdin.write(js.dumps(dict(n='Marshall JVM410H',k=dict(Bass=5,Mid=5,Treble=5,Gain=float(iaud(pt)),Master=10),b=dict(power='direct')))+'\n');J.stdin.flush();return js.loads(J.stdout.readline())
import re
if __name__=='__main__':
    m=Amp('hybrid');m.load_state_dict(torch.load('hybrid.pt'))
    for g in(1,2,4,5,6,8,10):
        x,o,r=load('va_g%d'%g);x=x[48000*4:48000*8];r=r[48000*4:48000*8];o_=[]
        for f in(.5,.7,.85,1,1.2,1.4,1.7,2.1):
            pt=min(1,pot(g)*f);z=torch.tensor(render(x.numpy(),cp(pt)).T.copy())
            with torch.no_grad():
                y=m(x[None,None],z[None],H5,torch.zeros(1,1,1))[0,0];q=lambda y:round(float(1-((y[9600:]*r[9600:]).sum()**2)/((y[9600:]**2).sum()*(r[9600:]**2).sum())),3);o_.append((round(pt,3),q(z[0]),q(y),round(float((y[9600:]*r[9600:]).sum()/(y[9600:]**2).sum()),2)))
        print(g,o_,flush=True)

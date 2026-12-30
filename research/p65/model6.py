import torch,torch.nn as nn,numpy as np,math,sys,json,glob,os,time
sys.path[:0]=['data/p65','data/jvm/nn','data/jvm']
import importlib;jm=importlib.import_module('model');conv=jm.conv;esr=jm.esr;Net=jm.Net;fir=jm.fir
TAPJ=torch.tensor([-.008,.017,-.028,.043,-.074,.254,.753,.063,-.018,.012,-.002][::-1])[None,None]
SC2=torch.tensor([1.,20,30,30,60,75,60])  # input scales of the 6505, volts
# what the shared network is told about each valve: place from the end, place from the start, idle plate share, log Rk, bypassed, log(plate cap), follower
def desc(cfg,ns,rest,use):
    i=64;D=[]
    for s in range(ns):
        Rk,Ck,Rp,Cp,Vb,cf=cfg[i:i+6]
        if s<use:D.append([(use-1-s)/5,s/5,1-rest[s]/Vb if not cf else .5,math.log10(max(Rk,100))-3.5,1. if Ck>1e-7 else 0.,math.log10(max(Cp,1e-12))+11,float(cf)])
        i+=8+4*int(cfg[i+7])
    return torch.tensor(D,dtype=torch.float32)
class Own(nn.Module):
    def __init__(s):super().__init__();s.net=Net(7)
    def forward(s,F,amp):return 30*s.net(F/SC2[None,:,None])
class Shared(nn.Module):
    def __init__(s,D):
        super().__init__();s.net=Net(12);s.hy=nn.Sequential(nn.Linear(7,24),nn.Tanh(),nn.Linear(24,12));s.x=nn.Parameter(torch.randn(12)*.3);s.D=D
    def forward(s,F,amp):
        d,sw=s.D[amp];A=torch.cat([s.x[:,None],s.hy(d).T],1);u=torch.cat([F[:,:1],F[:,1:]/sw[None,:,None]],1);return 30*s.net(torch.einsum('oc,bct->bot',A,u))

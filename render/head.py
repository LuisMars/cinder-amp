from kit import *
import numpy as np
# units: 22 wide = page width. Slices are cut from this one render.
W=22;S=int(sys.argv[1]);PPU=float(sys.argv[2]);Hw,Hp=3.5,5.0;fr=.85;top=fr+Hp+.22+Hw+fr
def head():
    tol=mat('tolex',(.016,.0155,.016),.5,bump=tolex);pipe=mat('pipe',(.72,.60,.36),.35,.65);nick=mat('nick',(.68,.67,.65),.2,1,bump=tarnish);nickb=mat('nickb',(.62,.6,.56),.3,1,bump=brushed(1,30,.05));black=mat('bk',(.008,.008,.008),.6);steel=mat('st',(.33,.33,.34),.4,.9,bump=brushed(.5,8,.06));plate=mat('pl',(.26,.016,.028),.3,.85,coat=.3,cr=.3,bump=brushed(.18,45,.16))
    b=box(-W/2+.05,W/2-.05,0,8,0,top,tol,.58,12);cut=box(-W/2+fr,W/2-fr,-1,6.6,fr,top-fr,None,.42,10);boolean(b,cut);apply(b)
    for p in b.data.polygons:p.use_smooth=True
    k=b.modifiers.new('w','WEIGHTED_NORMAL')
    tubec(rrect(-W/2+fr-.05,W/2-fr+.05,fr-.05,top-fr+.05,.44,-.03,16),.065,pipe,True)
    box(-W/2+fr-.1,W/2-fr+.1,6.4,6.6,fr-.1,top-fr+.1,black)
    # faceplate, slightly recessed, and the chassis deck behind the window
    box(-W/2+fr+.03,W/2-fr-.03,.25,.4,fr+.03,fr+Hp,plate,.05,3)
    zd=fr+Hp+.12;box(-W/2+fr,W/2-fr,.3,6.4,zd-.2,zd,steel,.04,3);box(-W/2+fr,W/2-fr,.2,.34,fr+Hp-.02,zd+.02,nickb,.03)
    for x in np.linspace(-9,9,9):lathe([(.16,0),(.16,.05),(.11,.09),(0,.09)],nick,at=(x,4.9,zd),seg=6)
    # vents in the rear wall: a dark perforated sheet
    for i in range(23):box(-9.4+i*.82,-9.0+i*.82,6.3,6.42,zd+1.0,zd+2.4,mat('v%d'%i,(.10,.10,.10),.35,.8) if i==0 else bpy.data.materials['v0'],.12)
    # corners
    for sx in(-1,1):
        for z0,z1 in((-.02,1.25),(top-1.25,top+.02)):
            zc=(z0 if z0<0 else z1)+(.60 if z0<0 else -.60);o=box(-W/2+.0,W/2-.0,-.05,8.05,-.05,top+.05,nick,.62,12);c=lathe([(1.12*math.sin(q*math.pi/36),-1.12*math.cos(q*math.pi/36)) for q in range(37)],None,axis='z',at=(sx*(W/2-.60),.62,zc),seg=96);inner=box(-W/2+.40,W/2-.40,.35,9,.40,top-.40,None,.3,6);boolean(o,c,'INTERSECT');apply(o);boolean(o,inner);apply(o);boolean(o,box(-W/2+fr+.0,W/2-fr-.0,-2,3,fr,top-fr,None,.42,10));apply(o);k=o.modifiers.new('b','BEVEL');k.width=.028;k.segments=3;k.limit_method='ANGLE';k.angle_limit=math.radians(50)
            sc=lathe([(.1,0),(.1,.03),(.06,.06),(0,.06)],nick,axis='y',at=(sx*(W/2-.50),-.05,(z0 if z0<0 else z1)+(.50 if z0<0 else -.50)),seg=32)
    # handle
    pts=[(x,3.4,top+.12+.62*(1-(abs(x)/3.0)**4)) for x in np.linspace(-3,3,60)]
    c=tubec(pts,.2,mat('strap',(.01,.01,.01),.5,bump=tolex));c.scale=(1,1.9,1);c.location=(0,3.4-3.4*1.9,0)
    for sx in(-1,1):box(sx*3.0-.55,sx*3.0+.55,2.85,3.95,top-.05,top+.3,nick,.12,5)
    text('Cinder','fonts/logo.ttf',.0001,.0,nick,(0,50,0))
if __name__=='__main__':
    h=top+3.0;reset(W+.5,h,PPU,0,top/2+.75,S);head();rim();studio(1.35);area((-3,-30,-3.5),(0,0,3),30,620,(1,.98,.96),5);area((9,-26,-7),(3,0,3),9,260,(1,.95,.92),3);area((-14,-24,4),(0,0,5),10,900,(1,.98,.95),14);area((0,1.2,top-fr-.15),(0,3.5,fr+Hp),17,330,(1,.80,.58),1.2);render('out/head.png');print('top',top,'h',h)

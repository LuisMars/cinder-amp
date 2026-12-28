from kit import *
from surf import *
import numpy as np
S=int(sys.argv[1]);PPU=float(sys.argv[2]);L=sys.argv[3].split(',');W=22;D=7.4
# name: thread colours a, b, open fraction, weave scale, piping, speakers
C={'black':((.018,.018,.019),(.035,.034,.034),.34,16,(.62,.52,.32)),'salt':((.02,.02,.02),(.42,.41,.38),.16,13,(.75,.73,.66)),'silver':((.34,.37,.40),(.16,.18,.21),.10,15,(.55,.56,.56)),'brown':((.16,.085,.045),(.34,.24,.13),.10,13,(.62,.50,.25))}
def cloth(c1,c2,op,sc,name):
    m=bpy.data.materials.new('cl');m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.75;b.inputs['Sheen Weight'].default_value=.25;c=coord(n,(1,1,1));sp=n.nodes.new('ShaderNodeSeparateXYZ');n.links.new(c,sp.inputs[0])
    def M(op_,a,b_=None,c_=None):
        k=n.nodes.new('ShaderNodeMath');k.operation=op_
        for i,q in enumerate((a,b_,c_)):
            if q is None:continue
            if isinstance(q,(int,float)):k.inputs[i].default_value=q
            else:n.links.new(q,k.inputs[i])
        return k.outputs[0]
    f=math.pi*sc;sx=M('SINE',M('MULTIPLY',sp.outputs[0],f));sz=M('SINE',M('MULTIPLY',sp.outputs[2],f));hx=M('ABSOLUTE',sx);hz=M('ABSOLUTE',sz)
    ck=M('GREATER_THAN',M('MULTIPLY',M('SINE',M('MULTIPLY',sp.outputs[0],f/2)),M('SINE',M('MULTIPLY',sp.outputs[2],f/2))),0) # over or under
    h=M('ADD',M('MULTIPLY',ck,hx),M('MULTIPLY',M('SUBTRACT',1,ck),hz))
    if name=='brown':
        d=M('ADD',sp.outputs[0],sp.outputs[2]);e=M('SUBTRACT',sp.outputs[0],sp.outputs[2]);q=M('GREATER_THAN',M('MAXIMUM',M('ABSOLUTE',M('SINE',M('MULTIPLY',d,3.4))),M('ABSOLUTE',M('SINE',M('MULTIPLY',e,3.4)))),.93)
    else:q=M('GREATER_THAN',M('FRACT',M('MULTIPLY',M('ADD',M('FLOOR',M('MULTIPLY',sp.outputs[0],sc)),M('MULTIPLY',M('FLOOR',M('MULTIPLY',sp.outputs[2],sc)),1 if name=='salt' else 0)),.5 if name!='silver' else .25)),.4)
    mx=node(n,'ShaderNodeMix',data_type='RGBA');mx.inputs[6].default_value=(*c1,1);mx.inputs[7].default_value=(*c2,1);n.links.new(q,mx.inputs[0]);n.links.new(mx.outputs[2],b.inputs['Base Color']);bumpnode(n,b,h,.9,.017)
    t=n.nodes.new('ShaderNodeBsdfTransparent');ms=n.nodes.new('ShaderNodeMixShader');g=M('LESS_THAN',M('MAXIMUM',hx,hz),op*1.6);ou=[x for x in n.nodes if x.type=='OUTPUT_MATERIAL'][0];n.links.new(g,ms.inputs[0]);n.links.new(b.outputs[0],ms.inputs[1]);n.links.new(t.outputs[0],ms.inputs[2]);n.links.new(ms.outputs[0],ou.inputs[0]);return m
for k in L:
    c1,c2,op,sc,pc=C[k];reset(W+.5,D+1.2,PPU,0,-D/2+.55,S);tol=mat('tolex',(.016,.0155,.016),.5,bump=tolex);nick=chrome('nick',seed=2,pit=1.1)
    b=box(-W/2+.05,W/2-.05,0,8,-22,0,tol,.58,12);cut=box(-W/2+.8,W/2-.8,-1,6.5,-21.2,-.8,None,.42,10);boolean(b,cut);apply(b);b.modifiers.new('w','WEIGHTED_NORMAL')
    tubec(rrect(-W/2+.75,W/2-.75,-21.25,-.75,.44,-.03,16),.065,chrome('p',tuple(min(.8,x) for x in pc),seed=7,pit=.5),True)
    box(-W/2+.8,W/2-.8,.3,.32,-21.2,-.8,cloth(c1,c2,op,sc,k))
    baf=mat('baf',(.02,.018,.016),.8);bb=box(-W/2+.8,W/2-.8,.9,1.2,-21.2,-.8,baf)
    for x in(-5.2,5.2):
        h=lathe([(4.55,-1),(4.55,3)],None,axis='y',at=(x,1,-5.9));boolean(bb,h);lathe([(5.0,-.1),(5.0,.05),(4.6,.05)],mat('ring',(.03,.03,.03),.5),axis='y',at=(x,1,-5.9),caps=False)
        for a in range(8):
            t=math.pi*(a+.5)/4;lathe([(.2,0),(.2,.12),(0,.14)],nick,axis='y',at=(x+4.8*math.cos(t),.88,-5.9+4.8*math.sin(t)),seg=6)
        cone=mat('cone',(.11,.105,.10),.8);lathe([(4.6,-.15),(4.45,.05),(4.3,-.1),(4.15,.05),(4.0,-.12),(1.55,-2.1)],cone,axis='y',at=(x,1.1,-5.9),caps=False);lathe([(1.55,-1.95),(1.4,-1.6),(.9,-1.35),(0,-1.25)],mat('cap',(.05,.05,.05),.55),axis='y',at=(x,1.1,-5.9),caps=False)
    for sx in(-1,1):
        o=box(-W/2,W/2,-.05,8.05,-22,.05,nick,.62,12);c=lathe([(1.12*math.sin(q*math.pi/36),-1.12*math.cos(q*math.pi/36)) for q in range(37)],None,axis='z',at=(sx*(W/2-.60),.62,-.60),seg=96);inner=box(-W/2+.40,W/2-.40,.35,9,-21,-.40,None,.3,6);boolean(o,c,'INTERSECT');apply(o);boolean(o,inner);apply(o);boolean(o,box(-W/2+.8,W/2-.8,-2,3,-21.2,-.8,None,.42,10));apply(o);bv=o.modifiers.new('b','BEVEL');bv.width=.028;bv.segments=3;bv.limit_method='ANGLE';bv.angle_limit=math.radians(50)
        lathe([(.1,0),(.1,.03),(.06,.06),(0,.06)],nick,axis='y',at=(sx*(W/2-.50),-.05,-.50),seg=32)
    text('Cinder','fonts/logo.ttf',2.5,.09,chrome('badge',seed=9,pit=.6),(0,.05,-2.55),.035)
    rim();studio(1.35);area((-3,-30,-3.5),(0,0,-3),30,620,(1,.98,.96),5);area((-14,-24,4),(0,0,-3),10,900,(1,.98,.95),14);area((0,1.0,-1.0),(0,2.5,-7),17,160,(1,.9,.8),.5)
    render(f'out/cab_{k}.png')

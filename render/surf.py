# Procedural surfaces. Everything is in scene units (about 45 page pixels each), so grain, scratches and chips match on every part.
from kit import *
class G:
    def __init__(s,name,seed=0):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.n=s.m.node_tree;s.b=s.n.nodes['Principled BSDF'];s.seed=seed;s.tc=s.n.nodes.new('ShaderNodeTexCoord').outputs['Object']
    def M(s,op,a,b=None,c=None,clamp=False):
        k=s.n.nodes.new('ShaderNodeMath');k.operation=op;k.use_clamp=clamp
        for i,q in enumerate((a,b,c)):
            if q is None:continue
            if isinstance(q,(int,float)):k.inputs[i].default_value=q
            else:s.n.links.new(q,k.inputs[i])
        return k.outputs[0]
    def at(s,scale=(1,1,1),rot=(0,0,0),off=0):
        m=s.n.nodes.new('ShaderNodeMapping');m.vector_type='POINT';m.inputs['Scale'].default_value=scale;m.inputs['Rotation'].default_value=rot;m.inputs['Location'].default_value=(s.seed*3.7+off,s.seed*1.3-off,off*.7);s.n.links.new(s.tc,m.inputs[0]);return m.outputs[0]
    def rotat(s,ang,scale,off): # rotate first, then stretch
        a=s.n.nodes.new('ShaderNodeVectorRotate');a.rotation_type='Y_AXIS';a.inputs['Angle'].default_value=ang;s.n.links.new(s.tc,a.inputs[0]);m=s.n.nodes.new('ShaderNodeMapping');m.inputs['Scale'].default_value=scale;m.inputs['Location'].default_value=(off+s.seed,off*.3,off*1.7);s.n.links.new(a.outputs[0],m.inputs[0]);return m.outputs[0]
    def noise(s,scale,detail=6,rough=.6,v=None,off=0,dist=0):
        z=node(s.n,'ShaderNodeTexNoise',Scale=scale,Detail=detail,Roughness=rough,Distortion=dist);s.n.links.new(v or s.at(off=off),z.inputs['Vector']);return z.outputs[0]
    def cells(s,scale,off=0,v=None): # distance to the nearest cell centre, and a random value per cell
        z=node(s.n,'ShaderNodeTexVoronoi',Scale=scale);s.n.links.new(v or s.at(off=off),z.inputs['Vector']);w=s.n.nodes.new('ShaderNodeSeparateColor');s.n.links.new(z.outputs['Color'],w.inputs[0]);return z.outputs['Distance'],w.outputs[0],w.outputs[1]
    def ramp(s,x,a,b,lo=0,hi=1):
        r=node(s.n,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');r.inputs[1].default_value=a;r.inputs[2].default_value=b;r.inputs[3].default_value=lo;r.inputs[4].default_value=hi;s.n.links.new(x,r.inputs[0]);return r.outputs[0]
    def mix(s,f,a,b):
        k=node(s.n,'ShaderNodeMix',data_type='RGBA');k.clamp_factor=True
        if isinstance(f,(int,float)):k.inputs[0].default_value=f
        else:s.n.links.new(f,k.inputs[0])
        for i,q in((6,a),(7,b)):
            if isinstance(q,tuple):k.inputs[i].default_value=(*q,1)
            else:s.n.links.new(q,k.inputs[i])
        return k.outputs[2]
    def scale(s,col,f):
        k=node(s.n,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');k.inputs[0].default_value=1
        if isinstance(col,tuple):k.inputs[6].default_value=(*col,1)
        else:s.n.links.new(col,k.inputs[6])
        c=s.n.nodes.new('ShaderNodeCombineColor')
        for i in range(3):s.n.links.new(f,c.inputs[i])
        s.n.links.new(c.outputs[0],k.inputs[7]);return k.outputs[2]
    def edge(s,r=.07): # 0 on flats, rising on sharp edges
        v=node(s.n,'ShaderNodeBevel',Radius=r);v.samples=6;g=s.n.nodes.new('ShaderNodeNewGeometry');d=s.n.nodes.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';s.n.links.new(v.outputs[0],d.inputs[0]);s.n.links.new(g.outputs['Normal'],d.inputs[1]);return s.M('SUBTRACT',1,d.outputs['Value'])
    def tilt(s): # 0 on flat faces, up to .42 where a rounded edge turns
        g=s.n.nodes.new('ShaderNodeNewGeometry');q=s.n.nodes.new('ShaderNodeSeparateXYZ');s.n.links.new(g.outputs['Normal'],q.inputs[0]);a=[s.M('ABSOLUTE',q.outputs[i]) for i in range(3)];return s.M('SUBTRACT',1,s.M('MAXIMUM',a[0],s.M('MAXIMUM',a[1],a[2])))
    def cavity(s,dist=.4):
        a=node(s.n,'ShaderNodeAmbientOcclusion',Distance=dist);a.samples=8;return s.M('SUBTRACT',1,a.outputs['AO'])
    def scratches(s,n=4,dens=.62,w=30.,off=0): # hairlines in several directions, broken up so none runs edge to edge
        o=None;R=random.Random(s.seed*17+off)
        for i in range(n):
            ang=R.uniform(-1.4,1.4);l=s.noise(1.,2,.5,s.rotat(ang,(.8,1,w*1.9*R.uniform(.7,1.3)),off+i*11.3),dist=.25);k=s.noise(1.7,3,.55,off=off+i*5.1+40)
            x=s.M('MULTIPLY',s.ramp(l,dens,dens+.035),s.ramp(k,.55,.72));o=x if o is None else s.M('MAXIMUM',o,x)
        return o
    def drips(s,off=0): # streaks running down, soft and uneven
        a=s.noise(1.,4,.55,s.rotat(0,(3.2,1,.22),off));b=s.noise(.8,3,.5,off=off+9);return s.M('MULTIPLY',s.ramp(a,.54,.74),s.ramp(b,.42,.62))
    def put(s,col=None,rough=None,metal=None,coat=None,h=None,st=.3,dist=.02,cr=None):
        L=s.n.links;b=s.b
        for q,nm in((rough,'Roughness'),(metal,'Metallic'),(coat,'Coat Weight')):
            if q is None:continue
            if isinstance(q,(int,float)):b.inputs[nm].default_value=q
            else:L.new(q,b.inputs[nm])
        if col is not None:
            if isinstance(col,tuple):b.inputs['Base Color'].default_value=(*col,1)
            else:L.new(col,b.inputs['Base Color'])
        if cr is not None:b.inputs['Coat Roughness'].default_value=cr
        if h is not None:bumpnode(s.n,b,h,st,dist)
        return s.m
def enamel(name,c,seed=0,rough=.34,flake=.5,wear=1.,metal=0): # sprayed paint over primer over metal, played for years
    g=G(name,seed);M=g.M;big=g.noise(1.3,5,.6);mid=g.noise(5.5,7,.68,off=3);fine=g.noise(24,5,.65,off=7)
    peel=g.noise(15,2,.4,off=2);d,r1,r2=g.cells(46,off=5) # orange peel, and one brightness per metal flake
    col=g.scale(c,M('ADD',g.ramp(big,.3,.7,.80,1.12),M('MULTIPLY',M('SUBTRACT',M('POWER',r1,3.),.25),flake)))
    f=M('ADD',M('ADD',M('MULTIPLY',g.ramp(g.tilt(),.04,.27,0,.46*wear),g.ramp(g.noise(1.05,4,.62,off=51),.44,.64,.12,1)),M('MULTIPLY',mid,.75)),M('MULTIPLY',fine,.42))
    dd,q1,q2=g.cells(1.9,off=21,v=None);ds=M('ADD',M('ADD',dd,M('MULTIPLY',M('SUBTRACT',fine,.5),.55)),M('MULTIPLY',M('SUBTRACT',g.noise(9,4,.6,off=31),.5),.5));spot=M('MULTIPLY',M('LESS_THAN',ds,M('MULTIPLY',q2,.085*wear)),M('GREATER_THAN',q1,.60)) # single knocks
    bare=M('MAXIMUM',g.ramp(f,.95,.965),spot);ds2=M('MULTIPLY',M('LESS_THAN',ds,M('MULTIPLY',q2,.13*wear)),M('GREATER_THAN',q1,.60));prim=M('MAXIMUM',g.ramp(f,.905,.92),ds2) # primer shows as a ring round every chip
    sc=g.scratches(4,.635,26.,off=2);cav=g.cavity(.45);grime=M('MULTIPLY',cav,g.ramp(mid,.3,.7,.35,1.5));dr=g.drips(off=4)
    col=g.mix(M('MULTIPLY',sc,.48),col,tuple(min(1,.16+1.1*x) for x in c));col=g.mix(M('MULTIPLY',dr,.42),col,(.035,.022,.012));col=g.mix(prim,col,(.23,.20,.165));steel=g.mix(g.ramp(fine,.42,.62),(.46,.44,.41),(.20,.115,.06));col=g.mix(bare,col,steel);col=g.mix(grime,col,(.018,.014,.010))
    ro=M('ADD',M('ADD',g.ramp(big,.3,.7,rough-.12,rough+.14),M('MULTIPLY',sc,.22)),M('ADD',M('MULTIPLY',prim,.25),M('MULTIPLY',dr,.18)));coat=M('MULTIPLY',M('SUBTRACT',1,prim),.55)
    h=M('ADD',M('ADD',M('MULTIPLY',peel,.16),M('MULTIPLY',fine,.03)),M('ADD',M('MULTIPLY',M('ADD',prim,bare),-.32),M('MULTIPLY',sc,-.10)))
    return g.put(col,ro,M('MAXIMUM',M('MULTIPLY',bare,.9),metal),coat if not metal else 0,h,.5,.02,.14)
def chrome(name,c=(.70,.69,.66),seed=0,pit=1.,smudge=1.,sc=1.): # plated steel: bright on edges, hazed by hands, pitted in clusters
    g=G(name,seed);M=g.M;haze=g.noise(1.7,6,.62);mid=g.noise(7,7,.7,off=4);fine=g.noise(30,4,.6,off=8)
    hair=g.scratches(5,.62,34.,off=1);d,r1,r2=g.cells(13,off=6);cl=g.ramp(g.noise(1.5,4,.6,off=15),.50,.66);p=M('MULTIPLY',M('LESS_THAN',M('ADD',d,M('MULTIPLY',M('SUBTRACT',fine,.5),.25)),M('MULTIPLY',r2,.30*pit)),M('MULTIPLY',cl,M('GREATER_THAN',r1,.45)))
    d2,s1,s2=g.cells(13,off=6);halo=M('MULTIPLY',g.ramp(d2,.12,.55,1,0),M('MULTIPLY',cl,M('GREATER_THAN',s1,.45)));cav=g.cavity(.30);e=g.ramp(g.edge(.05),.02,.22)
    col=g.scale(c,g.ramp(mid,.3,.75,1.04,.80));col=g.mix(M('MULTIPLY',halo,.45*pit),col,(.36,.25,.14));col=g.mix(p,col,g.mix(g.ramp(fine,.4,.6),(.17,.075,.03),(.055,.03,.018)));col=g.mix(M('MULTIPLY',cav,g.ramp(mid,.3,.7,.4,1.3)),col,(.03,.024,.017));col=g.mix(M('MULTIPLY',e,.5),col,tuple(min(1,x*1.25) for x in c))
    ro=M('ADD',M('ADD',g.ramp(haze,.36,.66,.10,.10+.26*smudge),M('MULTIPLY',mid,.10)),M('ADD',M('MULTIPLY',hair,.20*sc),M('MULTIPLY',M('MAXIMUM',p,M('MULTIPLY',halo,.4)),.45)))
    h=M('ADD',M('ADD',M('MULTIPLY',mid,.035),M('MULTIPLY',hair,-.10*sc)),M('MULTIPLY',p,-.6));return g.put(col,ro,g.ramp(p,.2,.8,1,.25),0,h,.45,.012)
def plate(name,c,seed=0,metal=.85,wear=1.): # brushed and dyed aluminium: grain on three scales, rubbed edges, stains, scratches
    g=G(name,seed);M=g.M;b1=g.noise(1,6,.62,g.rotat(0,(.10,1,20),1));b2=g.noise(1,5,.6,g.rotat(0,(.35,1,52),4));b3=g.noise(1,3,.5,g.rotat(0,(1.6,1,120),7));br=M('ADD',M('ADD',M('MULTIPLY',b1,.30),M('MULTIPLY',b2,.42)),M('MULTIPLY',b3,.28))
    big=g.noise(.55,5,.6,off=2);mid=g.noise(5,7,.7,off=5);fine=g.noise(26,4,.6,off=9);hair=g.scratches(5,.645,28.,off=3);dr=g.drips(off=6);cav=g.cavity(.55)
    col=g.scale(c,M('MULTIPLY',g.ramp(br,.34,.66,.80,1.20),g.ramp(big,.3,.7,.82,1.14)));rub=g.ramp(M('ADD',M('MULTIPLY',g.ramp(g.edge(.12),0,.16),.34*wear),M('ADD',M('MULTIPLY',mid,.55),M('MULTIPLY',br,.5))),.84,.98)
    dd,q1,q2=g.cells(1.3,off=12);nick=M('MULTIPLY',M('LESS_THAN',M('ADD',dd,M('MULTIPLY',M('SUBTRACT',fine,.5),.5)),M('MULTIPLY',q2,.045*wear)),M('GREATER_THAN',q1,.62));bare=M('MAXIMUM',rub,nick)
    col=g.mix(M('MULTIPLY',hair,.42),col,tuple(min(1,.10+1.9*x) for x in c));col=g.mix(M('MULTIPLY',dr,.38),col,(.02,.010,.008));col=g.mix(bare,col,(.50,.47,.44));col=g.mix(M('MULTIPLY',cav,g.ramp(mid,.3,.7,.5,1.4)),col,(.012,.008,.007))
    ro=M('ADD',g.ramp(br,.35,.65,.22,.42),M('ADD',M('MULTIPLY',g.ramp(big,.42,.62),.08),M('MULTIPLY',dr,.20)));h=M('ADD',M('MULTIPLY',br,.5),M('ADD',M('MULTIPLY',hair,-.18),M('MULTIPLY',bare,-.20)));return g.put(col,ro,metal,M('MULTIPLY',M('SUBTRACT',1,bare),.25),h,.28,.010,.22)
def rawsteel(name,seed=0,c=(.30,.30,.31),rust=1.): # chassis: rolled steel with rust creeping in from edges
    g=G(name,seed);M=g.M;b=g.noise(1,5,.6,g.rotat(0,(.4,1,14),2));mid=g.noise(3.4,8,.72,off=3);fine=g.noise(22,5,.65,off=6);hair=g.scratches(4,.62,24.,off=9);r=g.ramp(M('ADD',M('ADD',M('MULTIPLY',mid,.8),M('MULTIPLY',fine,.25)),M('MULTIPLY',g.cavity(.5),.32*rust)),.62,.78)
    col=g.scale(c,g.ramp(b,.35,.65,.75,1.2));col=g.mix(M('MULTIPLY',hair,.4),col,(.5,.5,.5));col=g.mix(M('MULTIPLY',r,.75*rust),col,g.mix(g.ramp(fine,.4,.65),(.15,.058,.02),(.055,.03,.018)));return g.put(col,M('ADD',g.ramp(b,.35,.65,.30,.48),M('MULTIPLY',r,.35)),g.ramp(r,0,1,.95,.25),0,M('ADD',M('MULTIPLY',b,.3),M('MULTIPLY',r,.35)),.3,.012)
def bakelite(name,seed=0,c=(.012,.012,.013)): # knob plastic: scuffed gloss with dust in the flutes
    g=G(name,seed);M=g.M;big=g.noise(2.2,5,.6);hair=g.scratches(5,.60,30.,off=2);d,a,b=g.cells(17,off=4);dust=M('MULTIPLY',M('LESS_THAN',d,M('MULTIPLY',b,.15)),M('GREATER_THAN',a,.78));cav=g.cavity(.22)
    col=g.mix(M('MULTIPLY',hair,.28),c,(.10,.10,.10));col=g.mix(M('MULTIPLY',cav,.30),col,(.075,.066,.055));col=g.mix(M('MULTIPLY',dust,.55),col,(.24,.22,.19));return g.put(col,M('ADD',g.ramp(big,.35,.65,.22,.44),M('MULTIPLY',hair,.2)),0,.3,M('MULTIPLY',hair,-.3),.2,.006,.2)

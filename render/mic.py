# The cab panel: a bare 12 inch speaker with one or two microphones on it
from kit import *
from surf import *
S=int(sys.argv[1]);PPU=float(sys.argv[2]);W,H=11.4,5.9
def paper(name):
    g=G(name,3);M=g.M;sp=g.n.nodes.new('ShaderNodeSeparateXYZ');g.n.links.new(g.tc,sp.inputs[0]);r=M('SQRT',M('ADD',M('MULTIPLY',sp.outputs[0],sp.outputs[0]),M('MULTIPLY',sp.outputs[2],sp.outputs[2])))
    fib=g.noise(38,6,.7);big=g.noise(1.4,5,.6,off=3);mid=g.noise(6,6,.7,off=5);rib=M('SINE',M('MULTIPLY',r,34.));cav=g.cavity(.5)
    col=g.scale((.040,.036,.033),M('ADD',g.ramp(big,.3,.7,.75,1.25),M('MULTIPLY',M('SUBTRACT',fib,.5),.9)));col=g.mix(M('MULTIPLY',g.ramp(mid,.5,.75),.35),col,(.13,.115,.095));col=g.mix(M('MULTIPLY',cav,.6),col,(.008,.007,.006))
    return g.put(col,.82,0,0,M('ADD',M('MULTIPLY',fib,.35),M('MULTIPLY',rib,.10)),.6,.02)
def speaker(cx,cz):
    p=[(6.15,-.1),(6.15,.12),(5.75,.16),(5.62,.02)];lathe(p,rawsteel('fr',5,(.10,.10,.105),.7),160,'y',(cx,0,cz),False)
    p=[(5.7,.24),(5.35,.24),(5.30,.10)];lathe(p,mat('gask',(.02,.018,.016),.9),160,'y',(cx,0,cz),False)
    p=[(5.34,.10)]
    for i in range(49):t=i/48;p.append((5.34-.82*t,.06+.09*math.sin(t*math.pi*5)-.10*t))
    for i in range(1,30):t=i/29;p.append((4.52-2.75*t,-.04-2.15*t**.86))
    lathe(p,paper('cone'),220,'y',(cx,0,cz),False)
    p=[(1.82,-2.16),(1.74,-2.02)]+[(1.70*math.cos(a),-2.02+.78*math.sin(a)) for a in[math.pi/2*i/24 for i in range(25)]];g=G('cap',9);lathe(p,enamel('capm',(.030,.029,.029),8,.42,flake=.1,wear=.25),160,'y',(cx,0,cz),False)
    for i in range(8):a=math.radians(22.5+45*i);lathe([(0,.0),(.17,0),(.17,.13),(.13,.17),(0,.18)],chrome('sc',seed=i,pit=1),24,'y',(cx+5.95*math.cos(a),-.14,cz+5.95*math.sin(a)))
def mic(tip,tail,seed,ring):
    d=(Vector(tip)-Vector(tail));q=d.to_track_quat('Z','Y');o=[]
    grey=enamel('mg%d'%seed,(.085,.087,.092),seed,.42,flake=.25,wear=.9);dark=bakelite('mb%d'%seed,seed,(.02,.02,.021))
    # body narrows to the cable, head carries slots and a steel mesh cap
    o.append(lathe([(0,-6.2),(.36,-6.2),(.38,-6.1),(.40,-3.4),(.50,-1.75),(.52,-1.5)],grey,64));o.append(lathe([(.54,-1.52),(.56,-1.48),(.56,-1.38),(.54,-1.34)],ring,64));o.append(lathe([(.50,-1.36),(.57,-1.28),(.58,-.16),(.52,-.06),(.50,-.05)],dark,64))
    for i in range(14):
        a=2*math.pi*i/14;b=box(-.045,.045,.555,.60,-1.05,-.32,mat('sl',(.004,.004,.004),.9),.02,2);b.rotation_euler=(0,0,a);o.append(b)
    me=mat('mesh%d'%seed,(.45,.45,.44),.32,1,bump=lambda n,b:bumpnode(n,b,node_grid(n),1.,.03));o.append(lathe([(.50,-.08),(.49,-.01),(.40,.03),(0,.04)],me,64))
    o.append(tubec([(0,0,-6.1),(0,0,-6.6),(.05,-.02,-8.5)],.17,mat('cb',(.012,.012,.012),.55)))
    from mathutils import Matrix
    m=Matrix.Translation(Vector(tip))@q.to_matrix().to_4x4()
    for x in o:x.matrix_world=m@x.matrix_basis
def node_grid(n):
    c=coord(n,(1,1,1));sp=n.nodes.new('ShaderNodeSeparateXYZ');n.links.new(c,sp.inputs[0]);k=[]
    for i in(0,1):
        m=n.nodes.new('ShaderNodeMath');m.operation='MULTIPLY';m.inputs[1].default_value=70;n.links.new(sp.outputs[i],m.inputs[0]);s=n.nodes.new('ShaderNodeMath');s.operation='SINE';n.links.new(m.outputs[0],s.inputs[0]);k.append(s.outputs[0])
    m=n.nodes.new('ShaderNodeMath');m.operation='MAXIMUM';n.links.new(k[0],m.inputs[0]);n.links.new(k[1],m.inputs[1]);return m.outputs[0]
for two in(0,1):
    reset(W,H,PPU,0,-.35,S,False,.16);tol=enamel('baf',(.030,.027,.025),11,.62,flake=.12,wear=.5);lathe([(6.05,-.6),(6.05,-.02),(6.12,.0),(24,.0)],tol,160,'y',(0,0,0),False);speaker(0,0)
    mic((-.75,-.15,-.35),(-3.7,-5.4,-2.0),4,chrome('r1',seed=2,pit=.4))
    if two:mic((2.05,-.20,.35),(4.7,-5.2,1.75),6,chrome('r2',(.55,.42,.22),seed=5,pit=.4))
    area((-9,-15,13),(0,0,0),4,4600,(1,.86,.70));area((12,-10,5),(1,0,0),7,1500,(.70,.80,1.));area((0,-20,-9),(0,0,0),12,500,(1,.7,.5))
    t=time.time();bpy.context.scene.render.filepath='out/mic%d.png'%two;bpy.ops.render.render(write_still=True);print('mic',two,'%.1f s'%(time.time()-t))

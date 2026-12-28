from kit import *
S=int(sys.argv[1]);L=sys.argv[2].split(',')
# name, paint, roughness, lettering colour, knob spots
P={'od':('Ember',(.018,.085,.045),.34,(.83,.80,.68),[(-1.0,1.35),(0,1.75),(1.0,1.35)]),'treble':('Spark',(.42,.20,.022),.38,(.03,.02,.02),[(0,1.45)]),'clean':('Bellows',(.55,.52,.45),.42,(.05,.03,.03),[(0,1.45)]),'saw':('Chainsaw',(.40,.40,.40),.36,(.10,.008,.012),[(-1.0,1.35),(0,1.75),(1.0,1.35)]),'gate':('Damper',(.022,.035,.062),.36,(.80,.80,.78),[(0,1.45)])}
def paint(c,r,metal=0):
    m=mat('paint',c,r,metal,coat=.35 if not metal else 0,cr=.22);n=m.node_tree;b=n.nodes['Principled BSDF'];co=coord(n,(1,1,1))
    nz=node(n,'ShaderNodeTexNoise',Scale=3.2,Detail=9.,Roughness=.68);n.links.new(co,nz.inputs['Vector']);fi=node(n,'ShaderNodeTexNoise',Scale=26.,Detail=6.,Roughness=.7);n.links.new(co,fi.inputs['Vector'])
    bv=node(n,'ShaderNodeBevel',Radius=.10);bv.samples=6;ge=n.nodes.new('ShaderNodeNewGeometry');dt=n.nodes.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';n.links.new(bv.outputs[0],dt.inputs[0]);n.links.new(ge.outputs['Normal'],dt.inputs[1])
    def M(op,a,b_=None,c_=None):
        k=n.nodes.new('ShaderNodeMath');k.operation=op
        for i,q in enumerate((a,b_,c_)):
            if q is None:continue
            if isinstance(q,(int,float)):k.inputs[i].default_value=q
            else:n.links.new(q,k.inputs[i])
        return k.outputs[0]
    edge=M('SUBTRACT',1,dt.outputs['Value']) # worn metal: paint lost on edges and in chips
    chip=M('ADD',M('MULTIPLY',edge,5.0),M('MULTIPLY',nz.outputs[0],1.0));chip=M('ADD',chip,M('MULTIPLY',fi.outputs[0],.45));w=M('GREATER_THAN',chip,.965)
    ao=node(n,'ShaderNodeAmbientOcclusion',Distance=.5);dirt=M('MULTIPLY',M('SUBTRACT',1.05,ao.outputs['AO']),M('MULTIPLY',nz.outputs[0],1.5)) # dark corners collect dirt
    mx=node(n,'ShaderNodeMix',data_type='RGBA');mx.inputs[6].default_value=(*c,1);mx.inputs[7].default_value=(.52,.50,.47,1);n.links.new(w,mx.inputs[0]);md=node(n,'ShaderNodeMix',data_type='RGBA');n.links.new(mx.outputs[2],md.inputs[6]);md.inputs[7].default_value=(.03,.024,.018,1);md.clamp_factor=True;n.links.new(dirt,md.inputs[0]);n.links.new(md.outputs[2],b.inputs['Base Color'])
    n.links.new(M('MAXIMUM',w,metal),b.inputs['Metallic']);rr=M('ADD',M('MULTIPLY',nz.outputs[0],.34),r-.17);n.links.new(rr,b.inputs['Roughness']);cw=M('MULTIPLY',M('SUBTRACT',1,w),.35 if not metal else 0);n.links.new(cw,b.inputs['Coat Weight']);bumpnode(n,b,M('SUBTRACT',M('MULTIPLY',fi.outputs[0],.10),M('MULTIPLY',w,.25)),.35,.02);return m
for k in L:
    nm,c,r,lc,sp=P[k]
    for on in(0,1):
        s_=reset(4.2,6.3,104,0,0,S,world=.3)
        if on:r_=s_.render;r_.use_border=True;r_.border_min_x=.2;r_.border_max_x=.8;r_.border_min_y=.06;r_.border_max_y=.56
        pc=box(-6,6,.0,.02,-8,8,mat('c',(.05,.05,.05),.4));pc.is_shadow_catcher=True;pt=paint(c,r,1 if k=='saw' else 0);nick=mat('n',(.70,.69,.66),.17,1)
        n=nick.node_tree;b=n.nodes['Principled BSDF'];nz=node(n,'ShaderNodeTexNoise',Scale=9.,Detail=8.,Roughness=.7);mr=node(n,'ShaderNodeMapRange');mr.inputs[3].default_value=.06;mr.inputs[4].default_value=.40;n.links.new(coord(n,(1,1,1)),nz.inputs['Vector']);n.links.new(nz.outputs[0],mr.inputs[0]);n.links.new(mr.outputs[0],b.inputs['Roughness'])
        box(-1.75,1.75,-1.05,0,-2.75,2.75,pt,.22,8);box(-1.45,1.45,-1.10,-1.0,-.42,.42,pt,.045,3)
        for x in(-1,1):
            lathe([(.27,-.0),(.27,.28),(.2,.3),(.2,.05)],nick,axis='y',seg=48,at=(0,0,0)).matrix_world=__import__('mathutils').Matrix.Translation((x*1.72,-.55,1.55))@__import__('mathutils').Euler((0,0,math.radians(90*x))).to_matrix().to_4x4()
        for x in(-1.5,1.5):
            for z in(-2.5,2.5):lathe([(.12,0),(.12,.03),(.08,.055),(0,.055)],nick,axis='y',at=(x,-1.04,z),seg=32);box(x-.07,x+.07,-1.105,-1.08,z-.012,z+.012,mat('sl',(.01,.01,.01),.6))
        for x,z in sp:lathe([(.42,0),(.42,.04),(.36,.05)],mat('w',(.02,.02,.02),.5),axis='y',at=(x,-1.05,z),seg=64)
        # footswitch, washer and nut
        lathe([(.60,0),(.60,.05),(.55,.08)],nick,axis='y',at=(0,-1.05,-1.72));lathe([(.47,.05),(.47,.24),(.42,.28),(.3,.28)],nick,axis='y',at=(0,-1.05,-1.72),seg=6);d=.10 if on else 0;lathe([(.31,.2),(.31,.62-d),(.27,.72-d),(.14,.76-d),(0,.77-d)],nick,axis='y',at=(0,-1.05,-1.72))
        lathe([(.17,0),(.17,.07),(.13,.10),(.12,.04)],nick,axis='y',at=(0,-1.05,-.72));led=mat('led',(.8,.02,.01) if on else (.16,.012,.01),.12,trans=.4,emit=(1,.045,.01),estr=9 if on else 0);lathe([(.12,.04),(.12,.11),(.085,.165),(0,.185)],led,axis='y',at=(0,-1.05,-.72))
        if on:
            l=bpy.data.lights.new('p','POINT');l.energy=9;l.color=(1,.08,.02);l.shadow_soft_size=.1;o=bpy.data.objects.new('p',l);bpy.context.scene.collection.objects.link(o);o.location=(0,-1.5,-.72)
        text(nm,'fonts/logo.ttf',.74 if len(nm)<8 else .62,.004,mat('ink',lc,.5),(0,-1.108,-.02),0)
        area((-7,-14,13),(0,0,0),5,1500,(1,.95,.88));area((10,-6,4),(0,0,0),2.2,430,(.70,.82,1),9);area((0,-16,-5),(0,0,0),9,190);area((-7,-1.2,-3),(0,-.5,0),1.2,130,(1,.62,.34),7)
        render(f'out/ped_{k}{on}.png')

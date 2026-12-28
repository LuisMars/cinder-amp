from kit import *
import numpy as np
# bulb: family, radius, glass height above the base, anode half width, anode half depth, anode height, base colour, plate tone
V={'pre':('mini',.40,1.62,.29,.13,.78),'EL84':('mini',.42,2.10,.25,.17,1.18),'6L6':('straight',.60,2.02,.40,.20,1.02),'EL34':('straight',.54,2.42,.34,.21,1.30),'6V6':('coke',.60,1.80,.31,.17,.86),'KT66':('coke',.80,2.42,.40,.20,1.26),'KT88':('fat',.86,2.36,.47,.23,1.28),'6550':('fat',.80,2.22,.45,.22,1.20),'KT77':('straight',.54,2.32,.33,.20,1.22)}
def mixnode(m,shader2,fac):pass
def profile(sh,R,z0,H):
    top=z0+H;p=[]
    if sh in('mini','straight'):
        foot=.16 if sh=='mini' else .22
        for i in range(12):a=math.pi/2*i/11;p.append((R*(.72+.28*math.sin(a)),z0+foot*(1-math.cos(a))))
        h=R*(.98 if sh=='mini' else .92) # a real dome: close to a hemisphere
        for i in range(40):a=math.pi/2*i/39;p.append((R*math.cos(a)**.96 if i<39 else .035,top-h+h*math.sin(a)))
    else:
        if sh=='coke':k=[(0,.66),(.05,.70),(.16,.86),(.28,.97),(.38,1),(.48,.985),(.58,.90),(.66,.76),(.72,.67),(.78,.64),(.86,.635)];cap=.635
        else:k=[(0,.66),(.06,.72),(.18,.88),(.32,.975),(.45,1),(.60,.985),(.72,.93),(.80,.86)];cap=.86
        from scipy.interpolate import PchipInterpolator as PI
        f=PI([a for a,b in k],[b for a,b in k]);z=np.linspace(0,k[-1][0],60);p=[(R*float(f(q)),z0+H*q) for q in z];r1,z1=p[-1];h=top-z1;s=(p[-1][0]-p[-2][0])/(p[-1][1]-p[-2][1])
        for i in range(1,34):a=math.pi/2*i/33;p.append((max(r1*math.cos(a)**(.90),.035),z1+h*math.sin(a)))
    return p,top
def valve(kind):
    sh,R,H,px,py,ph=V[kind];oct_=sh!='mini'
    glass=mat('g',(.985,.992,.99),0,trans=1,ior=1.46);nt=glass.node_tree;lp=nt.nodes.new('ShaderNodeLightPath');tr=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');ou=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0];nt.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],ou.inputs[0])
    def coated(n,b): # carbonised nickel: blotchy grey, slightly burnished
        c=coord(n,(1,1,1));z=node(n,'ShaderNodeTexNoise',Scale=9.,Detail=9.,Roughness=.65);f=node(n,'ShaderNodeTexNoise',Scale=70.,Detail=4.);n.links.new(c,z.inputs['Vector']);n.links.new(c,f.inputs['Vector']);q=n.nodes.new('ShaderNodeValToRGB');d=.055 if kind in('KT88','6550','KT66','6L6','KT77') else .15;q.color_ramp.elements[0].position=.3;q.color_ramp.elements[0].color=(d*.6,d*.6,d*.63,1);q.color_ramp.elements[1].position=.75;q.color_ramp.elements[1].color=(d*1.5,d*1.48,d*1.45,1);n.links.new(z.outputs[0],q.inputs[0]);n.links.new(q.outputs[0],b.inputs['Base Color']);r=node(n,'ShaderNodeMapRange');r.inputs[3].default_value=.38;r.inputs[4].default_value=.62;n.links.new(z.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],b.inputs['Roughness']);bumpnode(n,b,f.outputs[0],.25,.006)
    plate=mat('p',(.1,.1,.1),.5,.55,bump=coated);mica=mat('mi',(.80,.77,.68),.3,trans=.55,ior=1.55);nick=mat('n',(.66,.64,.60),.25,1);copper=mat('cu',(.72,.36,.20),.3,1);white=mat('w',(.82,.80,.74),.75);black=mat('bk',(.010,.010,.011),.45)
    def bake(n,b):c=coord(n,(1,1,1));z=node(n,'ShaderNodeTexNoise',Scale=22.,Detail=8.);n.links.new(c,z.inputs['Vector']);r=node(n,'ShaderNodeMapRange');r.inputs[3].default_value=.22;r.inputs[4].default_value=.48;n.links.new(z.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],b.inputs['Roughness']);bumpnode(n,b,z.outputs[0],.06,.01)
    bak=mat('ba',(.011,.010,.009) if kind!='EL34' else (.050,.020,.011),.35,coat=.25,bump=bake)
    # emission falls off away from the middle of the heater
    def ember(s):
        m=mat('h',(.9,.55,.35),.7);n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.27,.045,1);b.inputs['Emission Strength'].default_value=s;return m
    hot=ember(5.5);warm=ember(1.3)
    z0=.62 if oct_ else .12
    if oct_:
        b=min(R*.98,.58) if sh!='fat' else .60;lathe([(0,-.06),(.70,-.06),(.70,.02),(.66,.06),(.60,.07),(.60,.13),(.52,.15)],black);rim_=nick if kind in('KT88','6550') else bak
        lathe([(b*.93,.13),(b*.985,.15),(b,.18),(b,.24)],bak);lathe([(b,.24),(b,.60),(b*.99,.645),(b*.95,.665),(b*.90,.668)],rim_);lathe([(b*1.004,.27),(b*1.012,.28),(b*1.012,.295),(b*1.004,.305)],rim_,caps=False)
    else:
        lathe([(0,-.06),(.58,-.06),(.58,-.01),(.55,.02),(.47,.03),(.47,.09),(.44,.115),(.36,.12)],black);lathe([(.585,-.06),(.60,-.05),(.60,.0),(.575,.03),(.555,.03)],nick,caps=False)
        for i in range(9):a=2*math.pi*(i+.5)/10-math.pi/2;tubec([(.23*math.cos(a),.23*math.sin(a),.0),(.23*math.cos(a),.23*math.sin(a),.22)],.016,nick)
    pf,top=profile(sh,R,z0,H);t=.026;inner=[(max(r-t,.004),z-t*max(0,min(1,(z-(top-.5*R))/(.5*R)))) for r,z in pf];tip=[(.035,top),(.05,top+.012),(.046,top+.05),(.028,top+.095),(.010,top+.115),(0,top+.118)] if sh in('mini','straight') else [(.0,top)]
    lathe(pf+tip+[(0,top-t)]+inner[::-1]+[pf[0]],glass,caps=False,seg=160)
    pz=[z for r,z in pf];rr=[r for r,z in pf];rad=lambda z:float(np.interp(z,pz,rr))
    # getter flash: silver mirror with a smoky brown, ragged edge
    fl=mat('fl',(.80,.80,.82),.16,1);n=fl.node_tree;b=n.nodes['Principled BSDF'];ge=n.nodes.new('ShaderNodeNewGeometry');sp=n.nodes.new('ShaderNodeSeparateXYZ');n.links.new(ge.outputs['Position'],sp.inputs[0]);nz=node(n,'ShaderNodeTexNoise',Scale=3.4,Detail=7.,Roughness=.6);n.links.new(ge.outputs['Position'],nz.inputs['Vector']);dep=(.62 if sh=='mini' else .60)*R+(.10 if sh in('coke','fat') else 0)
    ma=n.nodes.new('ShaderNodeMath');ma.operation='MULTIPLY_ADD';ma.inputs[1].default_value=.30*R;n.links.new(nz.outputs[0],ma.inputs[0]);n.links.new(sp.outputs[2],ma.inputs[2]);mr=node(n,'ShaderNodeMapRange');mr.inputs[1].default_value=top-dep;mr.inputs[2].default_value=top-dep+.20*R;n.links.new(ma.outputs[0],mr.inputs[0]);n.links.new(mr.outputs[0],b.inputs['Alpha']);q=n.nodes.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.25;q.color_ramp.elements[0].color=(.20,.11,.055,1);q.color_ramp.elements[1].position=.95;q.color_ramp.elements[1].color=(.82,.82,.84,1);n.links.new(mr.outputs[0],q.inputs[0]);n.links.new(q.outputs[0],b.inputs['Base Color'])
    lathe([(max(r-t-.004,.002),z-t-.004) for r,z in pf if z>top-dep-.35*R]+[(0,top-t-.004)],fl,caps=False,seg=160)
    zb=z0+(.36 if oct_ else .32);zt=zb+ph
    # micas: scalloped discs that just touch the glass
    for z in(zb-.035,zt+.018):
        mr_=min(rad(z)-t-.015,px+.17);k=[]
        for i in range(96):a=2*math.pi*i/96;e=1 if (i%16)<9 else .93;k.append((mr_*e*math.cos(a),mr_*e*math.sin(a)*(.92 if oct_ else 1),z))
        me=bpy.data.meshes.new('m');me.from_pydata(k+[(x,y,z_+.014) for x,y,z_ in k],[],[tuple(range(96))[::-1],tuple(range(96,192))]+[(i,(i+1)%96,96+(i+1)%96,96+i) for i in range(96)]);obj(me,mica)
    def shell(cx,hx,hy,z1,z2,ribs,power=2.6): # pressed plate with ribs
        S_=72;rows=[]
        zs=np.linspace(z1,z2,60)
        for z in zs:
            u=(z-z1)/(z2-z1);g=sum(math.exp(-((u-c)/.018)**2) for c in ribs)*.022
            rows.append([(cx+math.copysign(abs(math.cos(a))**(2/power),math.cos(a))*(hx+g*.6),math.copysign(abs(math.sin(a))**(2/power),math.sin(a))*(hy+g),z) for a in np.linspace(0,2*math.pi,S_,endpoint=False)])
        vs=[q for r in rows for q in r];fs=[(j*S_+i,j*S_+(i+1)%S_,(j+1)*S_+(i+1)%S_,(j+1)*S_+i) for j in range(59) for i in range(S_)];me=bpy.data.meshes.new('s');me.from_pydata(vs,[],fs)
        for f in me.polygons:f.use_smooth=True
        o=obj(me,plate);so=o.modifiers.new('t','SOLIDIFY');so.thickness=.012;so.offset=-1;return o
    def sleeve(x,y,r,z1,z2):
        lathe([(r,z1),(r,z1+.10)],hot,at=(x,y,0),seg=20);lathe([(r,z2-.10),(r,z2)],hot,at=(x,y,0),seg=20);lathe([(r,z1+.1),(r,z2-.1)],warm,at=(x,y,0),seg=20)
        for s in(-1,1):tubec([(x+s*r*.4,y,z1-.10),(x+s*r*.4,y,z1+.02)],.010,white);tubec([(x-r*.4,y,z2-.01),(x-r*.35,y,z2+.045),(x+r*.35,y,z2+.045),(x+r*.4,y,z2-.01)],.010,hot)
    if kind=='pre':
        for cx in(-.152,.152):
            shell(cx,.128,py,zb,zt,(.16,.38,.62,.84),4);box(cx-.142,cx+.142,-.010,.010,zb+.02,zt-.02,plate,.004);sleeve(cx,0,.030,zb-.12,zt+.10)
            for s in(-1,1):tubec([(cx+s*.075,0,zb-.09),(cx+s*.075,0,zt+.075)],.011,copper)
        box(-.004,.004,-.13,.13,zb+.02,zt-.02,nick)
    else:
        shell(0,px,py,zb,zt,(.10,.30,.70,.90) if sh!='mini' else (.12,.5,.88),2.5)
        fo=min(px+.13,min(rad(z) for z in np.linspace(zb,zt,24))-t-.03)
        for s in(-1,1): # side seams, folded, with weld dots
            a,b_=sorted((s*(px-.02),s*fo));box(a,b_,-.014,.014,zb+.03,zt-.03,plate,.006)
            if kind in('6L6','KT88','6550','KT66'):box(min(s*fo,s*(fo-.018)),max(s*fo,s*(fo-.018)),-.075,.075,zb+.05,zt-.05,plate,.006)
            for q in np.linspace(zb+.12,zt-.12,6):lathe([(.011,0),(.011,.004),(0,.005)],nick,axis='y',at=(s*(px+fo)/2,-.014,q),seg=12)
        for q in(.5,) if kind in('EL34','KT77','EL84') else ():
            for x in(-.10,.10):box(x-.035,x+.035,-py*1.02-.004,-py*.9,zb+ph*q-.09,zb+ph*q+.09,black,.02)
        sleeve(0,0,.045,zb-.13,zt+.12)
        for s in(-1,1):
            for y,m in((-.05,copper),(.05,nick)):tubec([(s*px*.52,y,zb-.12),(s*px*.52,y,zt+.10)],.014,m)
            if oct_:box(s*px*.52-.05,s*px*.52+.05,-.07,.07,zt+.085,zt+.10,plate,.004)
    # leads down to the stem
    lathe([(.17 if oct_ else .24,z0+.01),(.15 if oct_ else .22,z0+.12),(.10 if oct_ else .16,z0+.17),(0,z0+.18)],glass,seg=48)
    for k in range(7):a=2*math.pi*k/7+.3;tubec([(.11*math.cos(a),.09*math.sin(a),z0+.10),(px*.62*math.cos(a),py*.7*math.sin(a),zb-.10),(px*.62*math.cos(a),py*.7*math.sin(a),zb)],.0095,nick)
    # getter ring
    gz=min(zt+(.24 if oct_ else .20),top-.42*R);gr=min(.17,rad(gz)*.42);tubec([(gr*math.cos(a/16*math.pi),gr*.55*math.sin(a/16*math.pi),gz) for a in range(32)],.012,nick,True);tubec([(px*.4,.04,zt),(px*.42,.04,gz-.03),(gr,0,gz)],.010,nick)
    # printed type number, wrapped on the glass
    ink=mat('ink',(.86,.86,.82),.6);nm='12AX7' if kind=='pre' else kind
    for tx,sz,zz,ft in((nm,.150 if kind!='pre' else .115,zb+ph*.60,'fonts/700.ttf'),('Cinder',.10 if kind!='pre' else .08,zb+ph*.60+(.15 if kind!='pre' else .115),'fonts/logo.ttf')):
        c=bpy.data.curves.new('t','FONT');c.body=tx;c.font=bpy.data.fonts.load(ft);c.size=sz;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o);rz=rad(zz)+.003
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.03],cuts=2)
        for v in bm.verts:x,y=v.co.x,v.co.y;a=x/rz-.32;v.co=(rz*math.sin(a),-rz*math.cos(a),zz+y)
        bm.to_mesh(me);bm.free();me.materials.clear();obj(me,ink)
if __name__=='__main__':
    L=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2]!='all' else list(V);S=int(sys.argv[1])
    for k in L:
        reset(1.9,3.4,180,0,1.55,S,world=.75);valve(k);area((-8,-15,8),(0,0,1.4),2.2,1500,(1,.97,.93),15);area((9,-10,6),(0,0,1.4),1.1,900,(.85,.92,1),14);area((-6,6,5),(0,0,1.6),2,520,(1,.72,.45),10);area((7,5,5),(0,0,1.6),1.5,380,(.6,.75,1),10);area((0,-6,13),(0,0,1),6,620);area((0,-16,1),(0,0,1.2),6,240,(1,.95,.9))
        render(f'out/v_{k}.png')

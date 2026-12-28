from kit import *
S=int(sys.argv[2]) if len(sys.argv)>2 else 48;which=sys.argv[1].split(',')
def catcher():
    p=box(-6,6,.0,.02,-6,6,mat('c',(.10,.01,.015),.4));p.is_shadow_catcher=True
def lights():area((-7,-14,13),(0,0,0),5,1500,(1,.98,.95));area((10,-9,5),(0,0,0),2,420,(.88,.93,1),9);area((0,-16,-4),(0,0,0),9,260)
def knob():
    blk=mat('k',(.012,.012,.013),.32,coat=.35);al=mat('al',(.62,.62,.63),.22,1);wh=mat('wh',(.85,.85,.83),.5)
    # spun aluminium: concentric micro grooves
    n=al.node_tree;b=n.nodes['Principled BSDF'];t=n.nodes.new('ShaderNodeTexCoord');w=node(n,'ShaderNodeTexWave',wave_type='RINGS',rings_direction='SPHERICAL',Scale=14.,Distortion=.6);n.links.new(t.outputs['Object'],w.inputs['Vector']);bumpnode(n,b,w.outputs[0],.10,.004);ge=n.nodes.new('ShaderNodeNewGeometry');sx=n.nodes.new('ShaderNodeSeparateXYZ');n.links.new(ge.outputs['Position'],sx.inputs[0]);at=n.nodes.new('ShaderNodeMath');at.operation='ARCTAN2';n.links.new(sx.outputs[2],at.inputs[0]);n.links.new(sx.outputs[0],at.inputs[1]);ml=n.nodes.new('ShaderNodeMath');ml.operation='MULTIPLY_ADD';ml.inputs[1].default_value=2;ml.inputs[2].default_value=-.75;n.links.new(at.outputs[0],ml.inputs[0]);co=n.nodes.new('ShaderNodeMath');co.operation='COSINE';n.links.new(ml.outputs[0],co.inputs[0]);mr=n.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;mr.inputs[2].default_value=1;n.links.new(co.outputs[0],mr.inputs[0]);pw=n.nodes.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=2.6;n.links.new(mr.outputs[0],pw.inputs[0]);rp=n.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(.13,.13,.135,1);rp.color_ramp.elements[1].color=(.93,.93,.92,1);n.links.new(pw.outputs[0],rp.inputs[0]);n.links.new(rp.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.3
    root=bpy.data.objects.new('r',None);bpy.context.scene.collection.objects.link(root)
    P=[lathe([(1.0,0),(1.0,.10),(.97,.16),(.80,.24),(.775,.28)],blk,axis='y',seg=128)]
    # fluted grip
    seg=240;vs=[];fs=[];pr=[(.775,.27),(.765,.95),(.75,1.0),(.70,1.02)]
    for j,(r,z) in enumerate(pr):
        for i in range(seg):
            a=2*math.pi*i/seg;g=(.028 if j<2 else .012 if j==2 else 0)*max(0,math.cos(a*30))**2;vs.append(((r-g)*math.cos(a),-z,(r-g)*math.sin(a)))
    for j in range(3):
        for i in range(seg):fs.append((j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i))
    me=bpy.data.meshes.new('g');me.from_pydata(vs,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for q in me.polygons:q.use_smooth=True
    P.append(obj(me,blk));P.append(lathe([(.70,1.02),(.69,1.03),(.67,1.0),(0,1.0)],al,axis='y',seg=128))
    P.append(box(-.045,.045,-.2,-.10,.80,.985,wh,.01));P.append(box(-.045,.045,-1.03,-.99,.18,.67,blk,.008));P.append(box(-.045,.045,-1.03,-.3,.70,.79,wh,.005))
    for o in P:o.parent=root
    return root
if 'knob' in which:
    reset(2.7,2.7,53.4,0,0,S,world=.5);catcher();lights();r=knob()
    for i in (range(64) if len(sys.argv)<4 else [int(q) for q in sys.argv[3].split(",")]):r.rotation_euler=(0,math.radians(-140+280*i/63),0);render(f'out/k_{i:02d}.png')
if 'cap' in which:
    reset(1.4,1.0,120,0,0,S,world=.5);catcher();lights();blk=mat('k',(.014,.014,.015),.4,coat=.2);wh=mat('w',(.9,.9,.88),.5)
    o=box(-.5,.5,-.55,0,-.26,.26,blk,.08,5);c=lathe([(.5,-1),(.5,1)],None,axis='z',at=(0,-1.0,0));c.rotation_euler=(0,math.pi/2,0);c.scale=(1,1,1);c.location=(0,0,0);boolean(o,c) if 0 else bpy.data.objects.remove(c);box(-.505,.505,-.565,-.3,-.022,.022,wh,.005);render('out/cap.png')
if 'lamp' in which:
    for on in(0,1):
        reset(2.2,2.2,70,0,0,S,world=.5);catcher();lights();nick=mat('n',(.7,.69,.67),.16,1);lathe([(1.0,0),(1.0,.12),(.9,.24),(.74,.3),(.70,.22)],nick,axis='y')
        g=mat('j',(.75,.02,.02) if on else (.35,.008,.01),.06,trans=.75,ior=1.55,emit=(1,.05,.02),estr=.35 if on else 0)
        vs=[(0,-.85,0)];fs=[];R=[(.36,-.74),(.62,-.46),(.68,-.2)];n=12
        for j,(r,y) in enumerate(R):
            for i in range(n):a=2*math.pi*(i+.5*(j%2))/n;vs.append((r*math.cos(a),y,r*math.sin(a)))
        for i in range(n):
            fs.append((0,1+i,1+(i+1)%n))
            for j in range(2):
                a,b=1+j*n+i,1+j*n+(i+1)%n;c,d=1+(j+1)*n+i,1+(j+1)*n+(i+1)%n
                fs+=[(a,c,b),(b,c,d)] if j%2==0 else [(a,c,d),(a,d,b)]
        me=bpy.data.meshes.new('j');me.from_pydata(vs,[],fs);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();obj(me,g);lathe([(.6,.05),(0,.05)],mat('in',(1,.12,.06),.3,.8,emit=(1,.08,.02),estr=2.2 if on else 0),axis='y')
        render(f'out/lamp{on}.png')
if 'tog' in which:
    for on in(0,1):
        reset(2.2,3.0,70,0,0,S,world=.5);catcher();lights();nick=mat('n',(.72,.71,.69),.14,1);lathe([(.86,0),(.86,.06),(.8,.1)],nick,axis='y');lathe([(.74,.08),(.74,.34),(.68,.4),(.4,.4)],nick,axis='y',seg=6);lathe([(.42,.3),(.42,.62),(.36,.68),(.2,.6)],nick,axis='y')
        o=lathe([(.13,.4),(.14,.7),(.24,1.9),(.25,2.05),(.2,2.18),(.1,2.24),(0,2.25)],nick,axis='y',seg=64);o.rotation_euler=(math.radians(-26 if on else 26),0,0)
        render(f'out/tog{on}.png')

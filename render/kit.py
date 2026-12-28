import bpy,bmesh,math,sys,time,random
from mathutils import Vector
TILT=math.radians(10)
def reset(w,h,ppu,cx=0,cz=0,samples=128,transparent=True,world=.35):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=samples;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.max_bounces=12;c.transmission_bounces=10;c.transparent_max_bounces=16;c.caustics_reflective=False;c.caustics_refractive=False
    s.render.film_transparent=transparent;c.film_transparent_glass=True;c.film_transparent_roughness=.3;s.render.resolution_x=round(w*ppu);s.render.resolution_y=round(h*ppu);s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.view_settings.view_transform='AgX'
    try:s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e:print(e)
    cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=max(w,h);o=bpy.data.objects.new('c',cam);s.collection.objects.link(o);d=60;o.location=(cx,-d*math.cos(TILT),cz+d*math.sin(TILT));o.rotation_euler=(math.pi/2-TILT,0,0);cam.clip_end=500;s.camera=o
    wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;n=wd.node_tree;bg=n.nodes['Background'];tc=n.nodes.new('ShaderNodeTexCoord');sp=n.nodes.new('ShaderNodeSeparateXYZ');r=n.nodes.new('ShaderNodeValToRGB');n.links.new(tc.outputs['Generated'],sp.inputs[0]);n.links.new(sp.outputs[2],r.inputs[0]);e=r.color_ramp.elements;e[0].position=.3;e[0].color=(.01,.01,.012,1);e[1].position=.95;e[1].color=(.55,.57,.62,1);n.links.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=world;return s
def area(loc,to,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.color=col;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def studio(k=1):
    area((-14,-26,24),(0,0,2),16,5200*k,(1,.97,.93));area((20,-18,14),(0,0,2),5,1700*k,(.86,.92,1),18);area((0,-10,34),(0,2,0),26,2600*k,(1,1,1),7)
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,coat=0,trans=0,ior=1.5,emit=None,estr=0,bump=None,cr=.1):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;b=n.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=cr;b.inputs['Transmission Weight'].default_value=trans;b.inputs['IOR'].default_value=ior
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=estr
    if bump:bump(n,b)
    return m
def node(n,t,**k):
    x=n.nodes.new(t)
    for a,v in k.items():
        if a in x.inputs:x.inputs[a].default_value=v
        else:setattr(x,a,v)
    return x
def coord(n,scale):
    t=n.nodes.new('ShaderNodeTexCoord');m=n.nodes.new('ShaderNodeMapping');m.inputs['Scale'].default_value=scale;n.links.new(t.outputs['Object'],m.inputs[0]);return m.outputs[0]
def bumpnode(n,b,h,strength,dist=.02):
    k=n.nodes.new('ShaderNodeBump');k.inputs['Strength'].default_value=strength;k.inputs['Distance'].default_value=dist;n.links.new(h,k.inputs['Height']);n.links.new(k.outputs[0],b.inputs['Normal']);return k
def tolex(n,b): # pebbled vinyl
    c=coord(n,(1,1,1));v=node(n,'ShaderNodeTexVoronoi',feature='SMOOTH_F1',Scale=21.,Smoothness=.55);nz=node(n,'ShaderNodeTexNoise',Scale=7.,Detail=7.);mx=node(n,'ShaderNodeMix',data_type='VECTOR',Factor=.12);n.links.new(c,nz.inputs['Vector']);va=n.nodes.new('ShaderNodeVectorMath');va.operation='MULTIPLY_ADD';va.inputs[1].default_value=(.075,.075,.075);n.links.new(nz.outputs['Color'],va.inputs[0]);n.links.new(c,va.inputs[2]);n.links.new(va.outputs[0],v.inputs['Vector']);f=node(n,'ShaderNodeTexNoise',Scale=85.,Detail=5.);n.links.new(c,f.inputs['Vector']);a=n.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=.12;n.links.new(f.outputs[0],a.inputs[0]);n.links.new(v.outputs['Distance'],a.inputs[2]);bumpnode(n,b,a.outputs[0],.85,.030)
    r=node(n,'ShaderNodeMapRange');r.inputs[3].default_value=.32;r.inputs[4].default_value=.62;n.links.new(nz.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],b.inputs['Roughness'])
def brushed(sx=.35,sz=90,st=.12):
    def f(n,b):
        c=coord(n,(sx,1,sz));z=node(n,'ShaderNodeTexNoise',Scale=3.,Detail=8.,Roughness=.7);n.links.new(c,z.inputs['Vector']);r=node(n,'ShaderNodeMapRange');r.inputs[3].default_value=.24;r.inputs[4].default_value=.44;n.links.new(z.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],b.inputs['Roughness']);bumpnode(n,b,z.outputs[0],st,.004)
    return f
def obj(me,m,name='o'):
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if m:me.materials.append(m)
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=0,seg=4):
    me=bpy.data.meshes.new('b');b=bmesh.new();bmesh.ops.create_cube(b,size=1)
    for v in b.verts:v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    b.to_mesh(me);b.free();o=obj(me,m)
    if bev:
        k=o.modifiers.new('b','BEVEL');k.width=bev;k.segments=seg;k.limit_method='ANGLE'
        for p in me.polygons:p.use_smooth=True
    return o
def boolean(o,c,op='DIFFERENCE'):
    k=o.modifiers.new('x','BOOLEAN');k.object=c;k.operation=op;k.solver='EXACT';c.hide_render=True;c.display_type='WIRE'
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;return o
def lathe(prof,m,seg=96,axis='z',at=(0,0,0),caps=True,sx=1,sy=1):
    vs=[];fs=[]
    for r,z in prof:
        for i in range(seg):a=2*math.pi*i/seg;vs.append((r*math.cos(a)*sx,r*math.sin(a)*sy,z))
    for j in range(len(prof)-1):
        for i in range(seg):a,b=j*seg+i,j*seg+(i+1)%seg;fs.append((a,b,b+seg,a+seg))
    if caps:
        if prof[0][0]>1e-4:fs.append(tuple(range(seg))[::-1])
        if prof[-1][0]>1e-4:fs.append(tuple(range((len(prof)-1)*seg,len(prof)*seg)))
    if axis=='y':vs=[(x,-z,y) for x,y,z in vs]
    me=bpy.data.meshes.new('l');me.from_pydata([(x+at[0],y+at[1],z+at[2]) for x,y,z in vs],[],fs);me.update()
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    o=obj(me,m);k=o.modifiers.new('e','EDGE_SPLIT');k.split_angle=math.radians(38);return o
def tubec(pts,r,m,closed=False,res=6):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=res;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_cyclic_u=closed;s.use_smooth=True;o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
def rrect(x0,x1,z0,z1,r,y,n=10):
    o=[]
    for cx,cz,a in((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):
        for i in range(n+1):t=math.radians(a+90*i/n);o.append((cx+r*math.cos(t),y,cz+r*math.sin(t)))
    return o
def text(t,font,size,ext,m,loc,bev=.02):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.font=bpy.data.fonts.load(font);c.size=size;c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=3;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(math.pi/2,0,0);c.materials.append(m);return o
def render(path):
    t=time.time();bpy.context.scene.render.filepath=path;bpy.ops.render.render(write_still=True);print(path,round(time.time()-t,1),'s',flush=True)

def tarnish(n,b):
    c=coord(n,(1,1,1));z=node(n,'ShaderNodeTexNoise',Scale=6.,Detail=9.,Roughness=.72);n.links.new(c,z.inputs['Vector']);r=node(n,'ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.68;r.inputs[3].default_value=.10;r.inputs[4].default_value=.46;n.links.new(z.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],b.inputs['Roughness']);q=n.nodes.new('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.48;q.color_ramp.elements[0].color=(.70,.68,.65,1);q.color_ramp.elements[1].position=.72;q.color_ramp.elements[1].color=(.50,.46,.41,1);n.links.new(z.outputs[0],q.inputs[0]);n.links.new(q.outputs[0],b.inputs['Base Color'])
def rim():
    area((-19,7,15),(-9,2,6),3,2600,(1,.55,.26),12);area((19,8,13),(9,2,6),3,1700,(.55,.68,1),12)

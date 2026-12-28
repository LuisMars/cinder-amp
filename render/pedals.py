from kit import *
from surf import *
S=int(sys.argv[1]);L=sys.argv[2].split(',')
# name, paint, roughness, lettering colour, knob spots
P={'od':('Ember',(.018,.085,.045),.34,(.83,.80,.68),[(-1.0,1.35),(0,1.75),(1.0,1.35)]),'treble':('Spark',(.42,.20,.022),.38,(.03,.02,.02),[(0,1.45)]),'clean':('Bellows',(.55,.52,.45),.42,(.05,.03,.03),[(0,1.45)]),'saw':('Chainsaw',(.40,.40,.40),.36,(.10,.008,.012),[(-1.0,1.35),(0,1.75),(1.0,1.35)]),'gate':('Damper',(.022,.035,.062),.36,(.80,.80,.78),[(0,1.45)])}
for k in L:
    nm,c,r,lc,sp=P[k]
    for on in(0,1):
        s_=reset(4.2,6.3,104,0,0,S,world=.3)
        if on:r_=s_.render;r_.use_border=True;r_.border_min_x=.2;r_.border_max_x=.8;r_.border_min_y=.06;r_.border_max_y=.56
        pc=box(-6,6,.0,.02,-8,8,mat('c',(.05,.05,.05),.4));pc.is_shadow_catcher=True;sd=list(P).index(k)+1;pt=enamel('paint',c,sd,r,flake=.75 if k in('od','gate') else .45,wear=1.5 if k=='saw' else 1.1);nick=chrome('n',seed=sd,pit=1.)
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

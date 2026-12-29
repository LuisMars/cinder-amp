import sys,os,glob,numpy as np;from PIL import Image,ImageFilter
O='out/';S='../web/';P='plug/';os.makedirs(P,exist_ok=True)
def sv(im,n,q=88):im.save(S+n+'.webp',quality=q,method=6);im.save(P+n+'.png')
def fe(im,n):
    x=np.asarray(im.convert('RGBA')).astype(float);H,W=x.shape[:2];r=lambda L:np.clip(np.minimum(np.arange(L),L-1-np.arange(L))/n,0,1);x[...,3]*=r(H)[:,None]*r(W)[None];return Image.fromarray(x.astype('uint8'))
def grade(im,k=1.0):return im
if os.path.exists(O+'head.png') and 'head' in sys.argv:
    a=Image.open(O+'head.png');u=98;print(a.size)
    sv(a.crop((0,0,2205,676)),'head_a');b=a.crop((0,676,2205,676+456));z=np.asarray(b).astype(float);z[:,118:-118,:3]*=.86;b=Image.fromarray(z.astype('uint8'));sv(b,'head_b')
    x=np.asarray(b).astype(float);n=40 # blend the ends so the plate can tile downwards
    t=np.linspace(0,1,n)[:,None,None];y=x[:-n].copy();y[:n]=x[:n]*t+x[-n:]*(1-t);sv(Image.fromarray(y.astype('uint8')),'head_t',84);sv(a.crop((0,1132,2205,1240)),'head_c')
if 'valves' in sys.argv:
    for f in glob.glob(O+'v_*.png'):
        a=Image.open(f);x=np.asarray(a).astype(float)/255;rgb,al=x[...,:3]*x[...,3:],x[...,3:];hot=np.clip(rgb[...,0]-1.35*rgb[...,2]-.18,0,1)[...,None]*rgb*1.2;g=np.zeros_like(rgb)
        for r,w in((4,.35),(12,.30),(30,.32)):
            for c in range(3):g[...,c]+=w*np.asarray(Image.fromarray((np.clip(hot[...,c],0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)/255
        p=1-(1-rgb)*(1-g);q=1-(1-al)*(1-g.max(-1,keepdims=True));o=np.concatenate([np.where(q>1e-4,p/np.maximum(q,1e-4),0),q],-1);sv(Image.fromarray((np.clip(o,0,1)*255).astype('uint8')),os.path.basename(f)[:-4],90)
if 'knob' in sys.argv:
    g=Image.new('RGBA',(144*8,144*8))
    for i in range(64):g.paste(fe(Image.open(O+f'k_{i:02d}.png').resize((144,144)),14),(i%8*144,i//8*144))
    sv(g,'knob',90)
if 'small' in sys.argv:
    for n in('cap','lamp0','lamp1','tog0','tog1'):sv(fe(Image.open(O+n+'.png'),10),n,92)
if 'cab' in sys.argv:
    for f in glob.glob(O+'cab_*.png'):
        a=Image.open(f);u=a.width/22.5;sv(a.crop((0,round(1.17*u),a.width,round(1.17*u)+round(3.68*u))).convert('RGB') if 0 else a.crop((0,round(1.17*u),a.width,round(1.17*u)+round(3.68*u))),os.path.basename(f)[:-4],82)

if 'ped' in sys.argv:
    for k in('od','saw','treble','clean','gate'):
        a=Image.open(O+f'ped_{k}0.png');b=Image.open(O+f'ped_{k}1.png');c=a.copy();m=Image.new('L',a.size,0);w,h=a.size;x0,x1,y0,y1=int(.22*w),int(.78*w),int(.46*h),int(.92*h);m.paste(255,(x0,y0,x1,y1));m=m.filter(ImageFilter.GaussianBlur(5));c=Image.composite(b,a,m)
        x=np.asarray(c).astype(float)/255;hot=np.clip(x[...,0]-1.5*x[...,1]-.12,0,1)*x[...,3];hot[:int(.5*h)]=0;hot[int(.72*h):]=0;g=sum(w_*np.asarray(Image.fromarray((np.clip(hot,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)/255 for r,w_ in((4,.8),(14,.9),(36,.9)));y=x.copy();y[...,0]=1-(1-y[...,0])*(1-np.clip(g,0,1));y[...,1]=1-(1-y[...,1])*(1-.12*np.clip(g,0,1))
        sv(fe(a,26),f'ped_{k}0',88);sv(fe(Image.fromarray((np.clip(y,0,1)*255).astype('uint8')),26),f'ped_{k}1',88)
if 'room' in sys.argv:
    w=Image.open(O+'wall.png').convert('RGB');x=np.asarray(w).astype(float)/255;H,W_=x.shape[:2];yy,xx=np.mgrid[0:H,0:W_];xx=xx/W_;yy=yy/H;rng=np.random.default_rng(3);nz=sum(np.asarray(Image.fromarray((rng.random((n,n*2))*255).astype('uint8')).resize((W_,H),Image.BICUBIC)).astype(float)/255*a for n,a in((4,.5),(9,.3),(22,.2)))
    hz=np.zeros((H,W_))
    for cx,a in((.18,.26),(.76,.17)):sp=.05+.26*yy;hz+=a*np.exp(-((xx-cx)/sp)**2)*np.exp(-yy*1.5)*(.55+.9*nz)
    x=1-(1-x)*(1-hz[...,None]*np.array([1,.66,.42]));x=x*np.clip((1-yy)/.30,0,1)[...,None]+np.array([11,7,6])/255*(1-np.clip((1-yy)/.30,0,1)[...,None]);sv(Image.fromarray((np.clip(x,0,1)*255).astype('uint8')),'wall',80);f=Image.open(O+'floor.png').convert('RGB');sv(f,'floor',82)
if 'mic' in sys.argv:
    for i in(0,1):a=Image.open(O+f'mic{i}.png').convert('RGB').crop((0,0,912,471));a.save(S+f'mic{i}.webp',quality=86,method=6);a.save(P+f'mic{i}.png')
if 'plug' in sys.argv:
    import io;Z=1.5;WW,HH=1120,800;D='../plugins/Cinder/';rs=lambda im,w,h:im.resize((round(w*Z),round(h*Z)),Image.LANCZOS)
    wall=Image.open(P+'wall.png').convert('RGBA');bg=Image.new('RGBA',(round(WW*Z),round(HH*Z)),(10,7,6,255));k=48*Z*40/wall.width;w=wall.resize((round(wall.width*k),round(wall.height*k)));bg.paste(w,(round((WW*Z-w.width)/2),0))
    top=np.asarray(bg).astype(float);t=np.clip(np.linspace(1.15,-.2,top.shape[0]*48//800+30),0,1)[:,None,None];top[:t.shape[0],:,:3]*=1-.72*t;bg=Image.fromarray(top.astype('uint8'))
    U=48;a=Image.open(P+'head_a.png').convert('RGBA');u=98;a=a.crop((0,round(2.30*u),2205,676));b=Image.open(P+'head_b.png').convert('RGBA');c=Image.open(P+'head_c.png').convert('RGBA')
    sh=Image.new('L',bg.size,0);sh.paste(230,(round(8*Z),round(70*Z),round(1112*Z),round(560*Z)));sh=sh.filter(ImageFilter.GaussianBlur(26));bg.paste(Image.new('RGBA',bg.size,(3,2,2,255)),(0,0),sh)
    y=48
    for im,h in((a,4.6*U),(b,4.65*U),(c,1.1*U)):r=rs(im,1080,h+.7);bg.alpha_composite(r,(round(20*Z),round(y*Z)));y+=h
    fl=Image.open(P+'floor.png').convert('RGBA');f=fl.resize((round(1920*Z),round(1920*Z*fl.height/fl.width)),Image.LANCZOS);x0=(f.width-round(WW*Z))//2;bg.paste(f.crop((x0,0,x0+round(WW*Z),round(254*Z)+1)),(0,round(546*Z)));g=np.asarray(bg).astype(float);y0=round(546*Z);n=round(40*Z);g[y0:y0+n,:,:3]*=np.linspace(.12,.75,n)[:,None,None];bg=Image.fromarray(g.astype('uint8'))
    for on in(0,1):
        q=bg.copy()
        for i,kk in enumerate(('od','saw','treble','clean','gate')):q.alpha_composite(rs(Image.open(P+f'ped_{kk}{on}.png').convert('RGBA'),147,220.5),(round((80+i*204)*Z),round(580*Z)-1))
        q=q.convert('RGB')
        if not on:base=q
        q.crop((0,round(580*Z),q.width,q.height)).save(P+f'plug_peds{on}.jpg',quality=90)
    base.save(P+'plug_bg.jpg',quality=90,subsampling=0)
    kn=Image.open(P+'knob.png').resize((864,864),Image.LANCZOS);kn.quantize(256,method=Image.Quantize.FASTOCTREE).save(P+'plug_knob.png',optimize=False) if 0 else kn.save(P+'plug_knob.png')
    Image.open(P+'cap.png').resize((84,60),Image.LANCZOS).save(P+'plug_cap.png')
    L=[('bg',P+'plug_bg.jpg'),('peds0',P+'plug_peds0.jpg'),('peds1',P+'plug_peds1.jpg'),('knob',P+'plug_knob.png'),('cap',P+'plug_cap.png')]
    for i in(0,1):Image.open(P+f'mic{i}.png').resize((630,325),Image.LANCZOS).save(P+f'plug_mic{i}.jpg',quality=88);L.append((f'mic{i}',P+f'plug_mic{i}.jpg'))
    for v_ in('6L6','EL34','6V6','EL84','KT88','6550','KT66','KT77','pre'):Image.open(P+f'v_{v_}.png').resize((172,307),Image.LANCZOS).save(P+f'plug_v_{v_}.png');L.append(('v_'+v_,P+f'plug_v_{v_}.png'))
    import soundfile as sf
    x=sf.read('measuring_riff.wav')[0][6000:33000,0];o='// Rendered in Blender Cycles; the riff is from Guitar-TECHS, CC BY 4.0\n#pragma once\n#include <cstdint>\nstatic const int16_t RIFF[]={'+','.join(str(int(v*32767)) for v in x)+'};\n'
    for n,p_ in L:d=open(p_,'rb').read();print(n,len(d));o+=f'static const unsigned char IMG_{n}[{len(d)}]={{'+','.join(map(str,d))+'};\n'
    open(D+'Images.h','w').write(o)

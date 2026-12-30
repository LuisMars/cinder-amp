"""Pictures for the plugin window, from the rendered artwork. Writes Images.h"""
from PIL import Image,ImageFilter
import re,io,sys
S=sys.argv[1]+'/';D=sys.argv[2]+'/';Z=1.5;R=lambda im,w,h:im.resize((round(w*Z),round(h*Z)),Image.LANCZOS);PAN=(42,31,32,255);O=[]
def add(n,im,jpg=1):
    b=io.BytesIO();im.convert('RGB').save(b,'JPEG',quality=90,subsampling=0) if jpg else im.save(b,'PNG');O.append((n,b.getvalue()));print(n,im.size,len(b.getvalue()))
a,b,c=[Image.open(S+f'head_{k}.webp').convert('RGBA') for k in 'abc'];H=Image.new('RGBA',(2205,558+320+108));H.alpha_composite(a.crop((0,118,2205,676)),(0,0));H.alpha_composite(b.crop((0,0,2205,320)),(0,558));H.alpha_composite(c,(0,878))
w=Image.open(S+'wall.webp').convert('RGBA');w=w.resize((1512,round(1512*w.height/w.width)));q=Image.new('RGBA',(1512,591),(11,7,6,255));q.paste(w.crop((0,0,1512,min(591,w.height))),(0,0))
sh=Image.new('L',q.size,0);sh.paste(220,(24,20,1488,591));q.paste(Image.new('RGBA',q.size,(3,2,2,255)),(0,0),sh.filter(ImageFilter.GaussianBlur(24)));h=R(H,960,429.3);q.alpha_composite(h.crop((0,45,h.width,h.height)),(36,0));add('hero',q)
P=Image.new('RGBA',(round(5*156*Z),round(2*234*Z)),PAN)
for i,k in enumerate(('od','treble','clean','saw','gate')):
    for on in(0,1):P.alpha_composite(R(Image.open(S+f'ped_{k}{on}.webp').convert('RGBA'),156,234),(round(i*156*Z),round(on*234*Z)))
add('peds',P)
for i in(0,1):add(f'mic{i}',Image.open(S+f'mic{i}.webp').convert('RGB').resize((630,325),Image.LANCZOS))
old=open(D+'Images.h').read();keep=''.join(m+'\n' for m in re.findall(r'static const unsigned char IMG_(?:knob|cap|v_\w+)\[.*?\};',old));riff=re.search(r'static const int16_t RIFF\[\].*?\};',old,re.S)[0]
open(D+'Images.h','w').write('// Rendered in Blender Cycles; the riff is from Guitar-TECHS, CC BY 4.0\n#pragma once\n#include <cstdint>\n'+riff+'\n'+keep+''.join(f'static const unsigned char IMG_{n}[{len(d)}]={{'+','.join(map(str,d))+'};\n' for n,d in O))

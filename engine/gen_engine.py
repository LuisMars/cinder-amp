import re,sys,numpy as np,soundfile as sf
s=open('engine.c').read();out=sys.argv[1]
i=s.index('// ---- networks between');head,body=s[:i],s[i:]
head=head[:head.index('#ifdef __wasm__')]+'#include <cmath>\n#include <cstring>\n'+head[head.index('#endif')+6:]
body=re.sub(r'EXPORT\(\w+\) ','',body)
body=body.replace('double*cfgbuf(void){static double c[1200];return c;}','double cbuf[1200];double*cfgbuf(){return cbuf;}').replace('float*iobuf(void){static float b[48000];return b;}','')
body=re.sub(r'static (?!const)','',body);body=body.replace('static const','static constexpr').replace('void boostinit(const double*c);\n','').replace('(void)','()').replace('double chain(double v,double dt);\n','')
import shutil;shutil.copy('jvm_net.h',out+'/JvmNet.h');shutil.copy('p65_net.h',out+'/P65Net.h');body=body.replace('#include "jvm_net.h"\n','').replace('#include "p65_net.h"\n','');head=head.replace('#include "jvm_net.h"','').replace('#include "p65_net.h"','')
open(out+'/Engine.hpp','w').write('// Generated from engine.c by gen_engine.py: the same engine, one instance per plugin. Included twice by Plugin.cpp, for old and new CPUs\nnamespace cinder{\n'.replace('namespace cinder{\n','')+head.replace('#include <cmath>\n#include <cstring>\n','#include <cmath>\n#include <cstring>\nnamespace cinder{\n#include "JvmNet.h"\n#include "P65Net.h"\nusing std::fabs;using std::sqrt;using std::memset;using std::memcpy;\nstatic inline double fmax(double a,double b){return a>b?a:b;}\n')+'\nstruct Engine{\n'+body+'\n};\n}\n')
o='// Cab impulse responses, 48 kHz\n#pragma once\n'
for k,n in(('c412',4096),('c112',2048),('c212',2048),('c212v',2048),('v30',4096),('v30b',4096),('v30p',4096),('dv77',4096),('e606',4096)):
    h=sf.read(f'../web/{k}.wav')[0][:n];h[-n//4:]*=np.cos(np.linspace(0,np.pi/2,n//4))**2;h/=np.sqrt((h**2).sum());o+=f'static const float IR_{k}[{len(h)}]={{'+','.join('%.6gf'%v if '.' in '%.6g'%v or 'e' in '%.6g'%v else '%.1ff'%v for v in h)+'};\n'
open(out+'/Cabs.h','w').write(o)

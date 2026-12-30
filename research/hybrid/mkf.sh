cd .; python3 - <<'P'
s=open('../../engine/engine.c').read()
a="ne1=30*nnrun(c);";assert s.count(a)==1
s=s.replace(a,"if(cfgbuf()[55]==2){memcpy(FB+FN*NI,c,sizeof c);FN++;}else if(cfgbuf()[55]==3){memcpy(FB+FN*NI,c,sizeof c);ne1=30*nnrun(c);FB[FN*NI]=ne1;FN++;}else ne1=30*nnrun(c);")
s=s.replace("static double ne0,ne1","static float*FB;static int FN;EXPORT(feat) void feat(float*p){FB=p;FN=0;}\nstatic double ne0,ne1",1);open('f/engine.c','w').write(s)
P
cp ../../engine/jvm_net.h f/; cd f; gcc -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC engine.c -o libeng.so -lm

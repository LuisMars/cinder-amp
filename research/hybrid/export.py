import torch,sys,numpy as np
q=torch.load(sys.argv[1],map_location='cpu');w=[];P=lambda k,b=1:w.extend([q['net.%s.weight'%k][:,:,0].numpy().T.ravel()]+([q['net.%s.bias'%k].numpy()] if b else []))
P('inp')
for l in range(10):
    c=q['net.cv.%d.weight'%l].numpy();[w.append(c[:,:,j].T.ravel()) for j in range(3)];w.append(q['net.cv.%d.bias'%l].numpy());P('mx.%d'%l,0);P('rs.%d'%l);P('sk.%d'%l,0)
P('o1');w+= [q['net.out.weight'][0,:,0].numpy(),q['net.out.bias'].numpy()]
w=np.concatenate(w);assert len(w)==13573,len(w)
f=lambda v:(lambda s:s+('f' if '.' in s or 'e' in s else '.f'))('%.7g'%v)
open(sys.argv[2],'w').write('// Learned correction for the JVM410H preamp, 13573 weights. Trained on the Marshall JVM 410H Dataset\n// (Miklanek, Wright, Valimaki, Schimmel, CC BY 4.0, zenodo.org/record/7970723). Order: see nnrun() in engine.c\nstatic const float NNW[13573]={'+','.join(f(v) for v in w)+'};\n')

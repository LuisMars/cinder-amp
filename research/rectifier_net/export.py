"""trained weights -> C header. usage: checkpoint name header 'title' """
import torch,sys,numpy as np
q=torch.load(sys.argv[1]);q=q['net'];n=16;w=[];A=lambda t:w.append(t.numpy().ravel())
A(q['inp.weight'].T.contiguous());A(q['inp.bias']);ni=q['inp.weight'].shape[1]
for l in range(10):
    A(q['body.cv.%d'%l].T.contiguous());A(q['body.cb.%d'%l]);A(q['body.mx.%d'%l].T.contiguous());A(q['body.rs.%d'%l].T.contiguous());A(q['body.rb.%d'%l]);A(q['body.sk.%d'%l].T.contiguous())
A(q['o1.weight'].T.contiguous());A(q['o1.bias']);A(q['out.weight']);A(q['out.bias']);w=np.concatenate(w)
f=lambda v:(lambda s:s+('f' if '.' in s or 'e' in s else '.f'))('%.7g'%v)
open(sys.argv[3],'w').write('// %s\n// %d weights, order: see nnrun16() in engine.c\nstatic const float %s[%d]={'%(sys.argv[4],len(w),sys.argv[2],len(w))+','.join(f(v) for v in w)+'};\n#define %s {%s}\n'%('SC'+sys.argv[2][-1],sys.argv[5]));print(len(w),ni)

import sys;a,tags=sys.argv[1],sys.argv[2:];sys.argv=['x',a,'1','z']
exec(open('train.py').read().split("if __name__=='__main__':\n    ok=")[0])
V=[pack(p) for p in sorted(glob.glob('d/te_*.npz')) if (os.path.basename(p)[3] in'ROS')==(A=='R')]
for g in tags:
    s=torch.load(g+'.pt');net.load_state_dict(s['net']);o=[(q.n[-9:],)+fitted(run(q)[9600:],q.r[9600:]) for q in V];print(g,'mean %.4f'%np.mean([e for _,e,_ in o]),' '.join('%s %.3f'%(n,e) for n,e,_ in o),flush=True)

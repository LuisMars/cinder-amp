import rgen,sys;from rgen import *
rgen.tail=lambda *a:np.zeros(1,np.float32)
rgen.rng=np.random.default_rng(700+int(sys.argv[1]));L=['R1','R10','R2','R4','R6','R8','S5','S10','JP_B2.5M5T5_G8','J_P5B6M8T6_MV4_G10','J_P5B6M8T6_MV6_G10','J_all11','J_B2.5M5T5_G8_MV4'][int(sys.argv[1])::2]
for n in L:
    for k in "bc":
        if not os.path.exists("d/t%s_%s.npz"%(k,n)):make(('t'+k,n,piece(80,1)))

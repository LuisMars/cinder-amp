from jcm import *
S=lambda n:cap_s(n)
def go(n):
    if n[0] in'RO':G=float(n[1:]);k={'Gain':G,'Treble':5,'Mid':5,'Bass':5,'Master':2.6,'Presence':5};a='Mesa Dual Rectifier';b={}
    else:P_,B_,m,t_,mv,G=KN[n];k={'Preamp':G,'Treble':t_,'Mid':m,'Bass':B_,'Master':mv,'Presence':P_};a='Marshall JCM800 2203';b={'power':'direct'} if n[:2]=='JP' else {}
    y=run(xs*VS,cfg({**k,'Gate':0},{'boost':'none','gate':0,**b},a),os_=4).astype(float);e,d=res(y,S(n));return (e**2).sum(),np.sqrt((d**2).mean())
if __name__=='__main__':
    for t,l in(('Rectifier fitted',['R2','R4','R6','R8','R10']),('Rectifier held out',['R1','R3','R5','R7','R9']),('Orange channel',['O4','O7','O10']),('JCM fitted',['JP_B2.5M5T5_G8','J_P5B6M8T6_MV4_G10','J_P5B6M8T6_MV6_G10','J_all11']),('JCM held out',['J_P5B6M8T6_MV6_G7','J_P5B4M7T9_MV6_G10','J_B2.5M5T5_G8_MV4'])):
        o=[go(n) for n in l];print(t.ljust(20),'wave %.3f tone %.2f'%tuple(np.mean(o,0)),[('%.3f'%a,'%.1f'%b) for a,b in o],flush=True)

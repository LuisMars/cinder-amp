from gain import *
from mixtest import mx,L,C2,mud,gap
I={k:sf.read(f'../web/{k}.wav')[0] for k in('v30','c412')};z=sf.read('../web/di_doom.wav',always_2d=True)[0][:,0]
print(' '*26,'-70 -60 -50 -40 |',' '.join('%4d'%c for c in C2))
for q in json.load(open('var.json')):
    c=list(q['cfg']);g=c[21];c[21]=0;f=lambda x:run(x,c,os_=2);s=comp(f);y=mx(cab(f(z if q['name'][0]=='T' else d),I[q['cab']]),1.5)
    print(q['name'].ljust(24),' '.join('%4.0f'%v for v in s[:4]),'|',' '.join('%4d'%v for v in L(y)),'| gap %.1f mud %.1f'%(gap(y),mud(y)[0]))

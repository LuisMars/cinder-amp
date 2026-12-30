"""Other people's 5150-family amps, never used for training. Only the input level and Pre gain are matched. 'unlinked' ignores EQ: the share of the sound no equaliser could explain."""
import sys;W=sys.argv[1];sys.argv=['x',W,'0:0']
exec(open('ba2.py').read().split("if __name__")[0]);from score import score
C=['Helga B 5150 BlockLetter - NoBoost','Helga B 6505+ Red ch - NoBoost','Helga B 6534+ No Boost','Tim R 5152 Lead No Boost','Phillipe P Bugera6262-Lead-NoDrive-ESR0,009','Phillipe P Bug333-Lead-NoDrive-ESR0,004']
B=dict(zip(('Treble','Mid','Bass','Post gain','Presence','Resonance'),(5,5,5,3,5,5)))
if W=='old':B=dict(zip(B,(6.8,6.5,2.7,5,2.2,6)))
for c in C:
    r=nam(c,x)
    for nm_,b in ((W+' circuit',{'plain':1}),)+(((W+' network',{}),) if W=='new' else ()):
        best=None
        for pg in(3,4.5,6,7.5):
            for g in(-12,-6,0,5):
                if pg==3 and g==-12:continue
                q=score(run(x*10**(g/20),cfg('Peavey 5150',{**B,'Pre gain':pg,'Gate':0},{'boost':'none','gate':0,'hf':80,**b}),os_=2),r)
                if best is None or q['unlinked dB']<best[0]['unlinked dB']:best=(q,pg,g)
        q,pg,g=best;print(c[:34].ljust(34),nm_.ljust(12),'unlinked %.1f attack %.2f roughness %.2f peaks %.1f phase %.0f'%tuple(q[k] for k in('unlinked dB','attack dB','roughness dB','peaks dB','phase deg')),'at Pre %g, input %+d dB'%(pg,g),flush=True)

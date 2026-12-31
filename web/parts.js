// The parts shelf. Values follow published schematics of the named amps; see "Where the values come from" on the page.
const k=1e3,M=1e6,n=1e-9,u=1e-6,p=1e-12;
const TUBES={ // plate, cathode R, cathode C, plate C, tube type
 ax_std:['Bypassed','Fender blackface, most clean stages',100*k,1.5*k,25*u,0,0],
 ay_tweed:['12AY7 tweed','Fender 5E3 first stage',100*k,1.64*k,12.5*u,0,1],
 rec:['Recovery','Fender blackface, after the reverb',100*k,820,25*u,0,0],
 vox1:['High load','Vox Top Boost first stage',220*k,1.5*k,25*u,0,0],
 jtm1:['JTM first','Marshall JTM45 first stage',100*k,1.64*k,125*u,0,0],
 lead:['Lead','Marshall 1959 and 2203 first stage',100*k,2.7*k,.68*u,0,0],
 drv:['Driver','Marshall stage before the follower',100*k,820,0,0,0],
 cold10:['Cold 10k','Marshall 2203 clipper',100*k,10*k,0,0,0],
 hot:['Hot 220k','Soldano, Mesa and Peavey gain stage',220*k,1.8*k,1*u,0,0],
 mid:['Warm 100k','Soldano, Mesa and Peavey second stage',100*k,1.8*k,1*u,0,0],
 cold39:['Cold 39k','Soldano, Mesa and Peavey clipper',100*k,39*k,0,1*n,0],
 mk1:['Mark input','Mesa Mark IIC+ first stage',150*k,1.5*k,22*u,0,0],
 mk3:['Mark lead one','Mesa Mark IIC+ lead stage',82*k,1.5*k,2.2*u,0,0],
 mk4:['Mark lead two','Mesa Mark IIC+ lead stage',274*k,3.3*k,.22*u,0,0],
 cold39n:['Cold 39k, open','Peavey 5150 clipper, no plate capacitor',100*k,39*k,0,0,0],
 pv5:['Follow-on 220k','Peavey 5150, fifth valve',220*k,2.2*k,0,0,0],
 pv6:['Feedback stage','Peavey 5150, sixth valve, feedback folded into its network',100*k,2.2*k,0,0,0],
 pv7:['Post driver','Peavey 5150, after the tone stack',68*k,3.3*k,4.7*n,0,0],
 dz1:['VH4 input','Diezel VH4 first stage',120*k,2.2*k,47*u,0,0],
 dz2:['VH4 lead one','Diezel VH4 lead channel',120*k,3.3*k,1*u,0,0],
 dz3:['VH4 lead two','Diezel VH4 Mega and Lead',120*k,680,1*u,0,0],
 dz4:['VH4 driver','Diezel VH4 before the follower',120*k,680,2.2*u,0,0],
 dz5:['VH4 recovery','Diezel VH4 after the tone stack',120*k,640,0,0,0],
 en1:['Powerball input','ENGL Powerball first stage',100*k,1*k,22*u,0,0],
 en3:['Powerball lead','ENGL Powerball lead stage, 330k plate',330*k,3.3*k,1*u,0,0],
 bo1:['Uberschall input','Bogner Uberschall first stage',180*k,1.8*k,4.7*u,0,0],
 bo2:['Uberschall tight','Bogner Uberschall second stage',100*k,2.4*k,.47*u,0,0],
 bo3:['Uberschall drive','Bogner Uberschall third and fourth stage',100*k,1.8*k,4.7*u,0,0],
 ec1:['Ecstasy input','Bogner Ecstasy first stage',100*k,820,.68*u,0,0],
 ec2:['Ecstasy cool','Bogner Ecstasy second stage',100*k,4.7*k,0,1*n,0],
 ec4:['Ecstasy driver','Bogner Ecstasy last stage',100*k,1*k,.68*u,0,0],
 ds2:['DSL lead','Marshall JCM2000 added stage',100*k,2.2*k,1*u,0,0],
 or1:['Rockerverb input','Orange Rockerverb first and last stage',100*k,1.5*k,10*u,0,0],
 or2:['Rockerverb two','Orange Rockerverb second stage',100*k,1*k,10*u,100*p,0],
 or3:['Rockerverb three','Orange Rockerverb third stage',100*k,2.2*k,10*u,100*p,0],
 su1:['Model T input','Sunn Model T first stage',100*k,1.36*k,125*u,0,0],
 su2:['Model T driver','Sunn Model T second stage',100*k,820,22*u,0,0],
 tight:['Tight','Original, trims bass',100*k,2.2*k,.47*u,0,0],
 cold33:['Cold 33k','Original clipper',100*k,33*k,0,330*p,0],
 jv1:['JVM input','Marshall JVM410H, fitted to recordings',220*k,1.2*k,180*n,180*p,0],
 jv2:['JVM second','Marshall JVM410H, fitted to recordings',100*k,1.2*k,820*n,33*p,0],
 jv3:['JVM cold 27k','Marshall JVM410H, fitted to recordings',100*k,27*k,0,68*p,0],
 jv4:['JVM driver','Marshall JVM410H, fitted to recordings',100*k,2.7*k,0,120*p,0],
 rc1:['Rectifier gain','Mesa Dual Rectifier, fitted to recordings',220*k,1.8*k,2.2*u,0,0],
 rc2:['Rectifier second','Mesa Dual Rectifier, fitted to recordings',100*k,1.8*k,1.6*u,0,0],
 rc3:['Rectifier cold 33k','Mesa Dual Rectifier, fitted to recordings',100*k,32.6*k,0,2*n,0],
 jc1:['2203 input','Marshall JCM800, fitted to recordings',100*k,2.5*k,1.2*u,0,0]};
// Networks in front of a tube, input to grid: C series cap, R series resistor (optional bypass), S shunt resistor, D shunt cap, P pot (knob, value, bright cap)
const NETS={
 plain:['Straight through','22 nF and 1M',[['C',22*n],['S',M]]],
 half:['Divider','470k over 470k',[['C',22*n],['R',470*k],['S',470*k]]],
 bright:['Bright divider','Marshall 2203, 470k with 470 pF',[['C',22*n],['R',470*k,470*p],['S',470*k]]],
 dark:['Dark divider','330 pF to ground',[['C',22*n],['R',470*k],['S',470*k],['D',330*p]]],
 rev:['Reverb mixer','Fender blackface, 3.3M over 220k',[['C',22*n],['R',3.3*M,10*p],['S',220*k]]],
 slo2:['Lead divider','Soldano and Mesa, 470k over 1M',[['C',20*n],['R',470*k],['S',M]]],
 slo3:['Grid stopper','Soldano and Mesa, 220k in series',[['C',20*n],['S',330*k],['R',220*k]]],
 pad:['Heavy pad','Peavey 5150, 1M over 100k',[['C',22*n],['R',M],['S',100*k]]],
 mk:['Mark divider','270k over 68k',[['C',22*n],['R',270*k,250*p],['S',68*k]]],
 vtweed:['Tweed volume','Fender 5E3',[['C',100*n],['P','Volume',M,0]]],
 vfender:['Blackface volume','1M with 120 pF bright',[['C',22*n],['P','Volume',M,120*p]]],
 vvox:['Vox volume','500k with 100 pF bright',[['C',22*n],['P','Volume',500*k,100*p]]],
 vjtm:['JTM45 volume','1M, 270k mixer',[['C',22*n],['P','Volume',M,100*p],['R',270*k],['S',270*k]]],
 vplexi:['Plexi volume','2.2 nF, big bright cap',[['C',2.2*n],['P','Volume',M,4.7*n],['R',470*k,470*p],['S',470*k]]],
 gjcm:['2203 preamp volume','Treble peaker, 1M',[['C',22*n],['R',820*k,500*p],['P','Preamp',M,400*p,1.39]]],
 gslo:['SLO gain','2 nF peaker, 500k',[['C',20*n],['R',470*k,2*n],['P','Gain',500*k,1*n],['R',470*k]]],
 grect:['Rectifier gain','1.5M, 1.2 nF peaker, 1M',[['C',20*n],['R',1.49*M,1.23*n],['S',2.2*M],['P','Gain',M,555*p,-7.35],['R',576*k],['D',14.5*p]]],
 g5150:['5150 pre gain','2.2 nF peaker, 1M',[['C',22*n],['R',470*k,2.2*n],['S',M],['P','Pre gain',M,1*n],['R',470*k]]],
 pv4:['5150 grid','1 nF to ground, 220k in series',[['C',22*n],['D',1*n],['S',330*k],['R',220*k]]],
 pv5:['5150 pad','1M, then 22 nF and 100k',[['R',M],['C',22*n],['S',100*k]]],
 pv6:['5150 feedback','1M into a low input',[['R',M],['C',22*n],['S',42*k]]],
 pv7:['5150 post gain','After the tone stack, 1M',[['P','Post gain',M,0],['S',100*k]]],
 gdz:['VH4 lead gain','1 nF, 220k, 250k pot',[['C',1*n],['R',220*k],['P','Gain',250*k,0],['S',220*k]]],
 dz3:['VH4 divider','2.2 nF, 470k over 220k',[['C',2.2*n],['R',470*k],['S',220*k],['R',47*k]]],
 dz4:['VH4 bus','4.7 nF, 1M and 470k',[['C',4.7*n],['S',M],['R',470*k]]],
 dz5:['VH4 volume','After the tone stack, heavy mixer loss',[['R',470*k],['P','Volume',470*k,0],['R',680*k],['S',47*k]]],
 gen:['Powerball gain','47 nF, 100k, 1M',[['C',47*n],['S',2.2*M],['R',100*k],['P','Gain',M,0]]],
 en3:['Powerball divider','High lead mode, 100k over 470k',[['C',47*n],['S',2.2*M],['R',100*k],['S',470*k]]],
 en4:['Powerball bus','220k over 1M',[['C',47*n],['R',220*k],['S',M]]],
 en5:['Powerball lead volume','After the tone stack',[['R',470*k],['P','Lead volume',M,0],['R',220*k],['S',100*k]]],
 gbo:['Uberschall gain','300 pF bright, 330 pF shunt',[['C',100*n],['P','Gain',475*k,300*p],['D',330*p]]],
 bo2:['Uberschall divider','22 nF, 68k over 68k',[['C',22*n],['R',68*k],['S',68*k]]],
 bo3:['Uberschall coupling','22 nF, 39k, 470k',[['C',22*n],['R',39*k],['S',470*k]]],
 gec:['Ecstasy gain','2.2 nF, 470 pF bright',[['C',2.2*n],['P','Gain',M,470*p]]],
 ec3:['Ecstasy tight','2.2 nF, 470k with 470 pF',[['C',2.2*n],['R',470*k,470*p],['S',M]]],
 gds:['DSL gain','4.7 nF, 470 pF bright',[['C',4.7*n],['P','Gain',M,470*p]]],
 gor:['Rockerverb gain','1 nF, bright cap',[['C',1*n],['R',220*k],['S',220*k],['P','Gain',M,100*p]]],
 or3:['Rockerverb second gain','Second gang of the same knob',[['C',2.2*n],['R',220*k],['P','Gain',470*k,0]]],
 or4:['Rockerverb divider','4.7 nF, 470k over 220k',[['C',4.7*n],['R',470*k],['S',220*k]]],
 vsu:['Model T volume','Bright input, 470k with 470 pF',[['C',22*n],['P','Volume',M,0],['R',470*k,470*p],['S',470*k]]],
 vmark:['Mark volume','1M with 180 pF bright',[['C',22*n],['P','Volume',M,180*p]]],
 dmark:['Lead drive','Mark IIC+, 1M',[['C',22*n],['R',680*k,47*p],['P','Lead drive',M,0],['R',220*k]]],
 mmark:['Lead master','Mark IIC+, 250k',[['C',47*n],['R',220*k,250*p],['P','Lead master',250*k,0]]],
 gcin:['Tight gain','Original, 2.2 nF',[['C',2.2*n],['R',680*k],['P','Gain',470*k,0]]],
 gjvm:['JVM gain','1M with 2.7 nF, 3.3 nF bright',[['C',6.8*n],['R',M,2.7*n],['P','Gain',M,3.3*n]]],
 jv3:['JVM coupling','4.7 nF, 470k over 1M',[['C',4.7*n],['R',470*k],['S',M]]],
 jv4:['JVM treble peaker','1M with 4.7 nF over 560k',[['C',100*n],['R',M,4.7*n],['S',560*k]]],
 rc3:['Rectifier divider','840k over 1M',[['C',20*n],['R',836*k],['S',M]]],
 jc3:['2203 bright divider','510k with 570 pF',[['C',22*n],['R',510*k,570*p],['S',470*k]]]};
// Tone stacks: C1 C2 C3 treble bass mid slope, mid resistor fixed (0/1)
const STACKS={
 none:['No tone controls','Nothing to dial',null],
 tweed:['Tweed tone','Fender 5E3, one knob',['tweed']],
 deluxe:['Deluxe Reverb','Two knobs, fixed 6.8k mid',[250*p,100*n,47*n,250*k,250*k,6.8*k,100*k,1]],
 twin:['Twin Reverb','Three knobs, deep scoop',[250*p,100*n,47*n,250*k,250*k,10*k,100*k,0]],
 vox:['Top Boost','Vox, two knobs, fixed 10k mid',[50*p,22*n,22*n,M,M,10*k,100*k,1]],
 jtm:['JTM45','56k slope, softer top',[250*p,22*n,22*n,250*k,M,25*k,56*k,0]],
 marshall:['Marshall','33k slope, forward mids',[470*p,22*n,22*n,220*k,M,25*k,33*k,0]],
 slo:['Soldano and Peavey','47k slope',[470*p,20*n,20*n,250*k,M,25*k,47*k,0]],
 rect:['Rectifier','50k slope, 660 pF treble',[660*p,13.4*n,17*n,225*k,M,30*k,50*k,0,null,0,[.889,.816,2]]],
 p5150:['Peavey 5150','Big loss before it, wide mid control',[660*p,22*n,22*n,300*k,M,85*k,37.5*k,0,[['C',22*n],['R',470*k],['S',33*k],['Z',47*k,10*n]]]],
 diezel:['Diezel VH4','39k slope, 560 pF, tight mids',[560*p,22*n,22*n,220*k,M,22*k,39*k,0]],
 engl:['ENGL Powerball','100k slope, 220 nF bass, focused mid',[470*p,220*n,47*n,250*k,M,20*k,100*k,0]],
 bogner:['Uberschall','56k slope, 150 pF, dark top',[150*p,22*n,22*n,240*k,720*k,25*k,56*k,0]],
 orange:['Rockerverb','39k slope, 560 pF',[560*p,22*n,22*n,250*k,500*k,25*k,39*k,0]],
 sunn:['Model T','56k slope, 270 pF',[270*p,22*n,22*n,250*k,M,25*k,56*k,0]],
 mark:['Mark','150k slope, use before the gain',[250*p,100*n,47*n,250*k,250*k,10*k,150*k,0]],
 jvm:['Marshall JVM','33k slope, 3.3 nF output',[470*p,22*n,22*n,200*k,M,20*k,33*k,0,null,3.3*n]],
 jcm:['JCM800','29k slope, 350 pF treble',[350*p,26*n,26*n,215*k,M,28*k,29*k,0]]};
// Power stages, solved as circuits. pi 0 long-tailed pair, 1 cathodyne; pt phase inverter triode; v output valve; n per side; B supply; id idle share of rated dissipation;
// Rt tail, Rk, R1 R2 plates, Cc coupling, Ra plate to plate, Z speaker, W rating, nf feedback, Rf feedback node, cb cathode bias, sag supply ohms, rs resonance pot, sp speaker resonance
const D0={pi:0,pt:0,n:2,B:470,id:.6,Rt:10*k,Rk:470,R1:82*k,R2:100*k,Cc:22*n,Ra:1900,Z:8,W:100,nf:47*k,Rf:5*k,cb:0,sag:110,rs:0,Rg:220*k,sp:105};
const PW=(name,from,v,o,kn)=>[name,from,v,{...D0,...o},kn];
const POWER={
 direct:['No power amp','For a real power amp',null,null,{}],
 tweed:PW('Tweed 15 W','Fender 5E3, cathodyne, cathode bias','6V6',{pi:1,n:1,B:350,id:.95,Rk:1.5*k,R1:56*k,R2:56*k,Cc:100*n,Ra:8000,W:15,nf:0,cb:1,sag:260,sp:95},{}),
 deluxe:PW('Blackface 22 W','Fender Deluxe Reverb','6V6',{pt:3,n:1,B:415,Rt:22*k,Cc:100*n,Ra:6600,W:22,nf:820,Rf:47,sag:170,sp:95},{}),
 twin:PW('Blackface 85 W','Fender Twin Reverb','6L6',{pt:3,B:460,Rt:22*k,Cc:100*n,W:85,nf:820,Rf:100,sp:95},{}),
 vox:PW('Class A style 30 W','Vox AC30, cathode bias, no feedback','EL84',{B:315,id:1,Rt:47*k,Rk:1.2*k,R1:100*k,Cc:100*n,Ra:4000,Z:16,W:30,nf:0,cb:1,sag:120,sp:80},{Cut:1}),
 kt66:PW('Early British 35 W','Marshall JTM45','KT66',{n:1,B:430,Cc:100*n,Ra:6600,Z:16,W:35,nf:27*k,sag:150},{Presence:1}),
 el34:PW('British 100 W','Marshall Super Lead and 2203','EL34',{Ra:1700,Z:16},{Presence:1}),
 slo:PW('American 100 W','Soldano SLO-100','6L6',{B:460,nf:39*k},{Presence:1}),
 rect:PW('No feedback 100 W','Mesa Rectifier Modern mode','6L6',{B:460,id:1.1,Ra:2640,Rt:14.7*k,R2:90*k,Cc:47*n,nf:0,ml:5.65},{Presence:[2800,1.33]}),
 peavey:PW('Cold bias 120 W','Peavey 5150 and 6505','6L6',{B:490,id:.3,W:120,nf:39*k,Rf:28*k,rs:M,Cp:29*n,Cr:3.4*n,Lp:6.2,Csh:66e3,pl:1.42,dl:-.2,sp:116},{Presence:1,Resonance:1}),
 diezel:PW('German 100 W','Diezel VH4, representative','EL34',{B:480,Rk:680,R1:120*k,R2:120*k,Cc:100*n,nf:33*k,rs:M},{Presence:1,Deep:1}),
 engl:PW('Powerball 100 W','ENGL Powerball','6L6',{B:480,id:.45,Rt:22*k,Cc:100*n,nf:60*k,Rf:4.7*k,rs:M},{Presence:1,'Depth punch':1}),
 bogner:PW('Uberschall 120 W','Bogner Uberschall','EL34',{B:460,Cc:47*n,Ra:1700,W:120,nf:56*k},{Presence:1}),
 friedman:PW('Modded British 100 W','Friedman BE style','EL34',{Ra:1700,Z:16,rs:M},{Presence:1,Resonance:1}),
 orange:PW('Orange 50 W','Rockerverb 50, no Presence','6V6',{B:390,Ra:4000,W:50,nf:47*k,sag:90},{}),
 sunn:PW('Sunn 140 W','Model T','6550',{B:505,Rt:4.7*k,R2:120*k,Cc:100*n,W:140,nf:22*k,Rf:10*k},{Presence:1}),
 mark:PW('Mark 100 W','Mesa Mark IIC+, representative','6L6',{B:460},{Presence:1}),
 jvm:PW('JVM 100 W','Marshall JVM410H, fitted to recordings','EL34',{Ra:1700,Z:16,nf:30*k,rs:M,Lp:125},{Presence:1,Resonance:1}),
 jcm:PW('JCM800 100 W','Marshall 2203, light feedback','EL34',{Ra:1700,Z:16,id:.73,Rk:590,nf:550*k,Rf:39*k,Cc:14*n,pl:-2,ml:3.75},{Presence:1})};
// Valve types. gm is the grid-to-cathode capacitance scale (Miller effect follows gain)
const TRIODES=[['12AX7','ECC83. Highest gain, the standard'],['12AY7','ECC823. Low gain, warm, tweed amps'],['5751','About 70% of a 12AX7, smoother'],['12AT7','ECC81. Medium gain, stiff and clean'],['12AU7','ECC82. Very low gain']],MU=[1,.44,.73,.6,.22];
const PENTODES={'6L6':[0,'Big lows, firm top. Fender, Soldano, 5150'],EL34:[1,'Mid growl, breaks up sooner. Marshall'],'6V6':[2,'Small, soft, sweet breakup'],EL84:[3,'Small, bright, chimey. Vox'],KT88:[4,'Huge headroom, deep lows'],'6550':[5,'Loud, stiff, hi-fi. Sunn, Ampeg'],KT66:[6,'Round and open. Early Marshall'],KT77:[7,'EL34 punch with a tighter bottom']};

// Pedals in front: type, knobs
const BOOSTS={none:['No pedal','Straight in',0,[]],od:['Overdrive','Tube Screamer 808 circuit: trims lows, pushes mids',1,['Boost drive','Boost tone','Boost level']],treble:['Treble booster','Rangemaster style, approximate',2,['Boost level']],clean:['Clean boost','Level only',3,['Boost level']],saw:['Swedish chainsaw','HM-2 style, approximate. Tone is both Color knobs',4,['Boost drive','Boost tone','Boost level']]};
const CABS={c112:['1x12 open back','Approximation, small American combo'],c212:['2x12 open back','Approximation, large American combo'],c212v:['2x12 British','Approximation, chiming British combo'],c412:['4x12 British','Real recording, Greenback type speaker, SM57 type mic'],v30:['V30, SM57','Real 4x12 recording. The metal standard: tight and forward'],v30b:['V30, SM57, fuller','Real 4x12 recording. Same speaker and mic type, 2 dB more low mids'],v30p:['V30, PDMIC75','Real 4x12 recording. Second dynamic mic: scooped low mids, more edge'],dv77:['DV-77, SM57','Real 4x12 recording. Different speaker: warmer, thicker mids'],e606:['V30 SM57 + Rockdriver e606','Real 4x12 recording, two mics already mixed. Full and dark'],off:['No cab','Raw amp output']};
const EQ=['80 Hz','240 Hz','750 Hz','2.2 kHz','6.6 kHz'];
// Presets: tubes [part, network in front], tone stack, its position (tube index it feeds, or -1 for after the last tube), follower, master, power amp, graphic EQ, supply volts, knobs
const A=(name,cab,kind,tubes,stack,at,follower,master,power,eq,vb,K,note)=>({riff:/Clean/.test(kind)?'chords':/Chime/.test(kind)?'rhythm':/Doom/.test(kind)?'doom':'chug',name,cab,kind,tubes,stack,at,follower,master,power,eq,vb,knobs:K,note,pots:1});
const PRESETS=[
 {...A('Cinder Ultimate','v30','Cinder',[["hot"],["mid","g5150"],["cold39n","slo2"],["hot","pv4"],["pv5","pv5"],["pv6","pv6"],["pv7","pv7"]],'p5150',6,0,0,'engl',1,390,{"Boost drive":2.3,"Boost tone":6.7,"Boost level":5,"Pre gain":5,"Treble":6.2,"Mid":2.8,"Bass":4.5,"Post gain":4.1,"Presence":3.7,"Depth punch":4.5,"80 Hz":4.9,"240 Hz":5.6,"750 Hz":4.6,"2.2 kHz":4.4,"6.6 kHz":3.4,"Gate":2.5},'Tight, with 5150 gain. For palm mutes and fast riffing. The whole 5150 preamp with its learned correction, a Powerball power amp, a graphic EQ and an 808 in front.'),hf:80,riff:'chug',gate:1,boost:'od'},
 {...A('Cinder Tar','c412','Cinder',[["bo1"],["mid","gbo"],["bo3","dz3"],["ec4","dz3"]],'bogner',-1,1,1,'diezel',0,380,{"Boost drive":0,"Boost tone":7.5,"Boost level":3.5,"Gain":5.5,"Gate":2.5,"Treble":6.1,"Mid":8.3,"Bass":0.9,"Master":2.5,"Presence":4,"Deep":7.8,"Bias":7,"Sag":8},'Huge and slow. For doom and sludge. Uberschall input, Soldano second stage, Uberschall third stage, Ecstasy driver, and a hot-biased, sagging Diezel power amp with 6L6s.'),hf:430,riff:'doom',gate:1,boost:'od',trim:1,valve:'6L6'},
 {...A('Cinder Flare','v30','Cinder',[["lead"],["ec2","g5150"],["cold10","ec3",2],["dz4","pv4"]],'marshall',-1,1,1,'friedman',0,380,{"Pre gain":6,"Treble":7.4,"Mid":6,"Bass":1.7,"Master":5,"Presence":5,"Resonance":5.6},'Singing lead that cleans up with your volume knob. Marshall first stage, Ecstasy second stage, a 5751 as the cold clipper, Friedman power amp with 6L6s.'),riff:'lead',valve:'6L6'},
 A('Fender Tweed Deluxe 5E3','c112','Clean to blues',[['ay_tweed'],['ax_std','vtweed']],'tweed',1,0,0,'tweed',0,250,{Volume:6,Tone:6},'Two knobs, no feedback. It breaks up everywhere at once.'),
 A('Fender Deluxe Reverb','c112','Clean to blues',[['ax_std'],['ax_std','vfender'],['rec','rev']],'deluxe',1,0,0,'deluxe',0,280,{Volume:4,Treble:6,Bass:3.1},'Tone stack right after the first valve. Reverb and tremolo are left out.'),
 A('Fender Twin Reverb','c212','Clean to blues',[['ax_std'],['ax_std','vfender'],['rec','rev']],'twin',1,0,0,'twin',0,280,{Volume:3.5,Treble:5.5,Mid:5.7,Bass:3.6},'The clean headroom reference. Reverb and tremolo are left out.'),
 A('Vox AC30 Top Boost','c212v','Chime and rock',[['vox1'],['ax_std','vvox']],'vox',-1,1,0,'vox',0,275,{Volume:5,Treble:5.8,Bass:3.1,Cut:4},'Four EL84s without feedback. Cut works backwards: more is darker.'),
 A('Marshall JTM45','c412','Chime and rock',[['jtm1'],['drv','vjtm']],'jtm',-1,1,0,'kt66',0,300,{Volume:7,Treble:5.8,Mid:5.7,Bass:3.1,Presence:4},'The tweed Bassman seen from London. Round and warm.'),
 A('Marshall 1959 Super Lead','c412','Chime and rock',[['lead'],['drv','vplexi']],'marshall',-1,1,0,'el34',0,320,{Volume:8,Treble:5.8,Mid:6.4,Bass:3.1,Presence:4},'The plexi bright channel. No master, so the power amp does the work.'),
 A('Marshall JCM800 2203','c412','Chime and rock',[['jc1'],['cold10','gjcm'],['drv','jc3']],'jcm',-1,1,1,'jcm',0,300,{Preamp:8,Treble:5,Mid:6.4,Bass:4.1,Master:5,Presence:4},'Three stages and a 10k cold clipper. Eighties metal starts here. Part values fitted to captures of a 1989 one.'),
 A('Soldano SLO-100','v30','Metal',[['hot'],['mid','gslo'],['cold39','slo2'],['hot','slo3']],'slo',-1,1,1,'slo',0,400,{Gain:6,Treble:5,Mid:5.7,Bass:3.6,Master:5,Presence:4},'Overdrive channel. The parent of most modern high gain.'),
 {...A('Mesa Dual Rectifier','v30','Metal',[['rc1'],['rc2','grect'],['rc3','rc3'],['rc1','slo3']],'rect',-1,1,1,'rect',0,340,{Gain:6,Treble:7,Mid:5.3,Bass:3.1,Master:4.5,Presence:0.5},'Red channel, Modern mode. Loose and huge. Part values fitted to captures of a real one, across the whole Gain knob and two tone settings.'),hf:1090},
 {...A('Peavey 5150','c412','Metal',[['hot'],['mid','g5150'],['cold39n','slo2'],['hot','pv4'],['pv5','pv5'],['pv6','pv6'],['pv7','pv7']],'p5150',6,0,0,'peavey',0,390,{'Pre gain':4,Treble:6,Mid:5,Bass:6,'Post gain':3,Presence:7,Resonance:7},'Lead channel, checked against 41 captures of a real 6505 at known knob settings. Seven valve stages, most of the gain thrown away before the tone stack.'),hf:80},
 {...A('Peavey 5150, boosted','v30','Metal',[['hot'],['mid','g5150'],['cold39n','slo2'],['hot','pv4'],['pv5','pv5'],['pv6','pv6'],['pv7','pv7']],'p5150',6,0,0,'peavey',0,390,{"Boost drive":0.1,"Boost tone":9,"Boost level":9,"Pre gain":3.8,"Treble":3.8,"Mid":1.1,"Bass":2.7,"Post gain":3.3,"Presence":8.5,"Resonance":5.2,"Gate":2.5},'The studio recipe: overdrive in front to cut the lows, held-back drive. Matched to a real boosted 5150.'),hf:80,boost:'od',gate:1},
 {...A('Mesa Mark IIC+','v30','Metal',[['mk1'],['ax_std','vmark'],['mk3','dmark'],['mk4','mk'],['mid','mmark']],'mark',1,0,1,'mark',1,400,{Volume:7,Treble:9,Mid:3.2,Bass:0.3,'Lead drive':6,'Lead master':5,Master:4,Presence:3,'80 Hz':7,'240 Hz':4,'750 Hz':2.5,'2.2 kHz':7,'6.6 kHz':4},'Lead mode. The tone stack feeds the distortion, the graphic EQ shapes it.'),hf:2200},
 A('Diezel VH4','v30','Metal',[['dz1'],['dz2','gdz'],['dz3','dz3'],['dz4','dz4'],['dz5','dz5']],'diezel',4,1,1,'diezel',0,367,{Gain:6,Treble:6.5,Mid:4.7,Bass:2.1,Volume:8,Master:7,Presence:4,Deep:4.3},'Lead channel. Tiny coupling capacitors cut the lows before every valve, Deep puts them back.'),
 {...A('ENGL Powerball','v30','Metal',[['en1'],['ax_std','gen'],['en3','en3'],['ax_std','en4'],['ax_std','en5']],'engl',4,0,1,'engl',0,380,{Gain:4,Treble:3.5,Mid:6.8,Bass:0.3,'Lead volume':5,Master:4,Presence:5.5,'Depth punch':5},'High lead mode, focused middle. Full range going in, huge saturation, control comes from the pedal in front.'),hf:2200},
 {...A('Bogner Uberschall','v30','Metal',[['bo1'],['bo2','gbo'],['bo3','bo2'],['bo3','bo3']],'bogner',-1,1,1,'bogner',0,380,{Gain:5,Treble:3.5,Mid:7.7,Bass:0.6,Master:4.5,Presence:5.5},'Overdrive channel. Thick and dark, held together by a small second-stage capacitor.'),hf:3080},
 {...A('Bogner Ecstasy','v30','Metal',[['ec1'],['ec2','gec'],['cold10','ec3'],['ec4','bright']],'marshall',-1,1,1,'bogner',0,380,{Gain:7,Treble:6.1,Mid:5.7,Bass:2.6,Master:5,Presence:3},'Red channel. Two cold stages in a row and 2.2 nF couplings.'),hf:1000},
 {...A('Friedman BE-100','v30','Metal',[['lead'],['lead','gec'],['cold10','bright'],['drv','bright']],'marshall',-1,1,1,'friedman',0,340,{Gain:6,Treble:5,Mid:7.2,Bass:0.9,Master:5,Presence:2,Resonance:2.5},'A hot-rodded 2203 with one more valve.'),hf:1400},
 {...A('Marshall JCM2000 DSL','c412','Metal',[['lead'],['ds2','bright'],['cold10','gds'],['drv','bright']],'marshall',-1,1,1,'friedman',0,330,{Gain:6,Treble:3,Mid:7.7,Bass:0.9,Master:5,Presence:5,Resonance:4.3},'Ultra Gain channel. The 2203 idea with the gain moved one valve later.'),hf:3080},
 {...A('Marshall JVM410H','v30','Metal',[['jv1'],['jv2','gjvm'],['jv3','jv3'],['jv4','jv4']],'jvm',-1,1,1,'jvm',0,360,{Gain:6.6,Treble:5,Mid:5,Bass:5,Master:5,Presence:4.5,Resonance:3},'OD1 channel. Part values were found by matching recordings of a real one, valve by valve and knob by knob.'),riff:'jvm'},
 A('Orange Rockerverb','v30','Doom and sludge',[['or1'],['or2','gor'],['or3','or3'],['or1','or4']],'orange',-1,0,1,'orange',0,320,{Gain:7,Treble:5,Mid:5.7,Bass:5.2,Master:6},'Dirty channel. One Gain knob turns two controls at once.'),
 A('Sunn Model T','c412','Doom and sludge',[['su1'],['su2','vsu']],'sunn',-1,1,1,'sunn',0,340,{Volume:9,Treble:4.2,Mid:5.7,Bass:6.4,Master:8,Presence:3},'Two valves and brutal headroom. Doom happens when a pedal hits it.')];
// ---- compile a build into numbers for the engine
function resolve(b){const act=b.tubes.map((t,i)=>t[0]?i:-1).filter(i=>i>=0);let at=b.at<0?-1:act.find(i=>i>=Math.max(b.at,1)&&i!=act[0])??-1;return{act,at}}
function knobsOf(b){const{act,at}=resolve(b),o=[],add=x=>o.includes(x)||o.push(x),bo=BOOSTS[b.boost||'none'][3].forEach(add),st=STACKS[b.stack][2],tone=()=>{if(!st)return;if(st[0]=='tweed')add('Tone');else{add('Treble');st[7]||add('Mid');add('Bass')}};
 act.slice(1).forEach(i=>{if(i==at&&st?.[0]!='tweed')tone();NETS[b.tubes[i][1]||'plain'][2].forEach(e=>e[0]=='P'&&add(e[1]));if(i==at&&st?.[0]=='tweed')tone()});if(at<0)tone();if(b.master)add('Master');Object.keys(POWER[b.power][4]).forEach(add);if(b.trim&&b.power!='direct'){add('Bias');add('Sag')}if(b.eq)EQ.forEach(add);if(b.gate)add('Gate');return o}
// The learned correction fits one circuit: the JVM410H preamp with its own valves. Swap anything before the tone stack and it steps aside.
const like=(b,n,N)=>{const j=PRESETS.find(p=>p.name==n).tubes;return b.tubes.length>=N&&b.tubes.every((t,i)=>i>=N?!t[0]:t[0]==j[i][0]&&(!i||t[1]==j[i][1])&&!t[2])};
// which learned correction fits this build, 0 for none. Change any part it was trained with and it steps aside
const plainTone=b=>b.at<0&&Array.isArray(STACKS[b.stack][2])&&b.stack!='tweed';
const LEARNED=[['Marshall JVM410H',4,b=>!!b.follower&&plainTone(b)&&(b.hf||0)==0&&b.vb==360],['Peavey 5150',7,b=>!b.follower&&b.at==6&&b.stack=='p5150'&&b.hf==80&&b.vb==390],['Mesa Dual Rectifier',4,b=>!!b.follower&&plainTone(b)&&b.hf==1090&&b.vb==340]];
const trained=b=>1+LEARNED.findIndex(([n,k,ok])=>like(b,n,k)&&ok(b));
// Travel of the real Rectifier Gain pot, knob 0 to 10, read off captures at 1, 2, 4, 5, 6, 8 and 10. It has done nearly all its work by 8
const TRAVEL=[0,.03,.175,.307,.44,.52,.64,.743,.847,.853,.86],lawf=(a,x)=>{if(a<-5){const u=Math.min(9.999,Math.max(0,x*10)),i=Math.floor(u);x=TRAVEL[i]+(TRAVEL[i+1]-TRAVEL[i])*(u-i);a=-a}return(Math.exp(a*x)-1)/(Math.exp(a)-1)};
const aud=v=>(10**(2*v)-1)/99;
// Pot curves measured on a real JVM410H: 'linear' tone pots are S shaped, because the ends of the track are conductive. The audio bass pot is close to exponential.
const bend=(a,x)=>.5+.5*Math.tanh(a*(2*x-1))/Math.tanh(a),bassPot=x=>(Math.exp(3.7*x)-1)/(Math.exp(3.7)-1);
// builds saved before 1.8 used ideal pots: turn their knobs so the pots sit where they did
function migrate(b){if(b.pots)return b;const s=STACKS[b.stack]?.[2],k=b.knobs,ub=(a,y)=>.5+.5*Math.atanh((2*y-1)*Math.tanh(a))/a,r=x=>Math.round(Math.min(10,Math.max(0,x*10))*10)/10,has=x=>k[x]!=null;
 if(s&&s[0]!='tweed'){if(has('Treble')&&(s[3]!=25e4||s[4]!=25e4))k.Treble=r(ub(1.05,k.Treble/10));if(has('Mid'))k.Mid=r(ub(1.27,k.Mid/10));if(has('Bass'))k.Bass=r(Math.log(1+aud(k.Bass/10)*(Math.exp(3.7)-1))/3.7)}
 for(const d of['Resonance','Deep','Depth punch'])if(has(d))k[d]=r(Math.log10(1+99*(k[d]/10)**2)/2);b.pots=1;return b}
function compile(b,os){const K=x=>(b.knobs[x]??5)/10,{act,at}=resolve(b),st=STACKS[b.stack][2],pw=POWER[b.power],kn=pw[4],bo=BOOSTS[b.boost||'none'],deep=['Resonance','Deep','Depth punch'].find(x=>kn[x]),o=pw[3],pv=o&&PENTODES[b.valve||pw[2]][0],shelf=Array.isArray(kn.Presence),
  cfg=[os,0,o?3:0,40,0,shelf?kn.Presence[1]*K('Presence'):0,shelf?kn.Presence[0]:3000,0,0,0,0,...EQ.map(f=>b.eq?(K(f)-.5)*24:0),1,b.boostOff?0:bo[2],aud(K('Boost drive')),K('Boost tone'),bo[2]==3?K('Boost level'):K('Boost level')**1.5,b.gate&&!b.gateOff?10**((-84+44*K('Gate'))/20):0,0,0,
   ...(o?[o.pi,o.pt,pv,o.n,o.B,o.id*(b.trim?.4+1.2*K('Bias'):1),o.Rt,o.Rk,o.R1,o.R2,o.Cc,o.Ra,o.Z,o.W,o.nf,o.Rf,kn.Presence&&!shelf?(o.pl?lawf(o.pl,K('Presence')):K('Presence')):-1,o.cb,kn.Cut?K('Cut'):-1,o.rs,deep?(o.dl?lawf(o.dl,K(deep)):aud(K(deep))):0,o.sag,b.trim?K('Sag'):.5,o.Rg,o.sp,o.Cp||0,o.Cr||0,o.Lp||0,o.Csh||0]:Array(29).fill(0)),...Array(11).fill(0)];
 const net=(els,stack,src)=>{const o=[];let nx=3,cur=1,top=0;const R=(a,c,v)=>o.push([0,a,c,Math.max(v,1)]),C=(a,c,v)=>v&&o.push([1,a,c,v]),nw=()=>nx++;
  if(src){const x=nw();R(cur,x,src);cur=x}
  const run=l=>{for(const e of l){if(e[0]=='C'){const x=nw();C(cur,x,e[1]);cur=x}else if(e[0]=='R'){const x=nw();R(cur,x,e[1]);cur=x}else if(e[0]=='S')R(cur,0,e[1]);else{const x=nw();R(cur,x,e[1]);C(x,0,e[2])}}};if(stack?.[8])run(stack[8]);
  if(stack&&stack[0]!='tweed'){const[c1,c2,c3,rt,rb,rm,rs,fix]=stack,[gt,gm,gb]=stack[10]||[1,1,3.7],a=nw(),w=nw(),d=nw(),s=nw(),e=nw(),f=nw(),t=rt!=250*k||rb!=250*k?bend(1.05,K('Treble')**gt):aud(K('Treble')),l=lawf(gb,K('Bass')),m=fix?0:bend(1.27,K('Mid')**gm);
   C(cur,a,c1);R(cur,s,rs);R(a,w,rt*(1-t));R(w,d,rt*t);C(s,d,c2);R(d,e,rb*l);if(fix){C(s,e,c3);R(e,0,rm)}else{R(e,f,rm*(1-m));R(f,0,rm*m);C(s,f,c3)}cur=w;if(stack[9]){const x=nw();C(cur,x,stack[9]);cur=x}els=els.filter((x,i)=>i||x[0]!='C')}
  for(const e of els){if(e[0]=='C'){const x=nw();C(cur,x,e[1]);cur=x}else if(e[0]=='R'){const x=nw();R(cur,x,e[1]);C(cur,x,e[2]);cur=x}else if(e[0]=='S')R(cur,0,e[1]);else if(e[0]=='D')C(cur,0,e[1]);else if(e[0]=='Z'){const x=nw();R(cur,x,e[1]);C(x,0,e[2])}else{const x=nw(),g=e[4]?lawf(e[4],K(e[1])):aud(K(e[1]));top=cur;R(cur,x,e[2]*(1-g));R(x,0,e[2]*g);C(cur,x,e[3]);cur=x}}
  if(stack?.[0]=='tweed'){const T=nw(),B=nw(),t=K('Tone');C(top||1,T,500*p);R(T,cur,M*(1-t));R(cur,B,M*t);C(B,0,4.7*n)}
  return[o,cur]};
 const fin=([o,cur],grid)=>{if(grid){o.push([0,cur,2,grid==1?10:grid]);o.push([1,2,0,grid==1?cap:15*p])}else{o.push([0,cur,2,1]);o.push([0,2,0,M])}return[o.length,...o.flat()]};
 let ns=0,cap=120*p;const tube=(t,vb,N,ty)=>{ns++;cfg.push(t[3],t[4],t[2],t[5],vb,0,ty,...N)},follow=t=>{ns++;cfg.push(100*k,0,100,0,b.vb,1,0,...fin([[],1],t[2]*62*k/(t[2]+62*k)))};
 act.forEach((i,j)=>{const t=[...TUBES[b.tubes[i][0]]],ty=b.tubes[i][2]??t[6];if(j&&j==act.length-1)t[5]+=(b.hf||0)*p; // treble bleed after the last valve
  cap=120*p*(.2+.8*MU[ty]);if(!j)tube(t,b.vb*.93,fin([[[0,1,3,34*k],[0,3,0,M]],3],1),ty);else{const here=i==at&&st;if(here&&b.follower&&st[0]!='tweed')follow(TUBES[b.tubes[act[j-1]][0]]);tube(t,b.vb,fin(net(NETS[b.tubes[i][1]||'plain'][2],here?st:null),1),ty)}});
 const end=at<0&&st&&st[0]!='tweed';if(b.follower&&at<0)follow(TUBES[b.tubes[act.at(-1)][0]]);
 cfg.push(...fin(net([['C',22*n],b.master?['P','Master',M,0,o?.ml]:['S',M]],end?st:null),0));cfg[1]=ns;cfg[55]=b.plain?0:trained(b);return cfg}
if(typeof module!='undefined')module.exports={TRIODES,PENTODES,MU,BOOSTS,CABS,TUBES,NETS,STACKS,POWER,PRESETS,EQ,knobsOf,compile,resolve,migrate,trained};

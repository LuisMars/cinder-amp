// Six traits, measured by playing test signals through the engine. Used by the page and by the design search.
// e: engine exports, cfg: compiled build, riff: 48 kHz DI excerpt, ir: cab impulse response
const TRAITS=[['gain','Gain','Small-signal gain up to the tube that distorts most'],['tight','Tightness','Bass removed before that tube, against 700 Hz'],['low','Low end','70 to 160 Hz left in the final sound'],['clear','Clarity','Power chord notes against the mud between them'],['bite','Bite','1 to 4 kHz in the final sound'],['smooth','Smooth top','Lack of fizz above 5 kHz']];
function measure(e,cfg,riff,ir){
 cfg=cfg.slice();cfg[21]=0;const FS=48000,run=(x,probe)=>{new Float64Array(e.memory.buffer,e.cfg(),1200).set(cfg);e.init(FS);const y=new Float32Array(x.length),io=new Float32Array(e.memory.buffer,e.io(),48000);for(let i=0;i<x.length;i+=12000){const k=Math.min(12000,x.length-i);io.set(x.subarray(i,i+k));e.process(io.byteOffset,k,probe);y.set(io.subarray(0,k),i)}return y};
 const sine=(n,...fa)=>Float32Array.from({length:n},(_,i)=>{let s=0;for(const[f,a]of fa)s+=a*Math.sin(2*Math.PI*f*i/FS);return s*Math.min(1,i/1500)});
 const amp=(y,f,a,b)=>{let c=0,s=0,m=0;for(let i=a;i<b;i++)m+=y[i];m/=b-a;for(let i=a;i<b;i++){const w=.5-.5*Math.cos(2*Math.PI*(i-a)/(b-a));c+=w*(y[i]-m)*Math.cos(2*Math.PI*f*i/FS);s+=w*(y[i]-m)*Math.sin(2*Math.PI*f*i/FS)}return Math.hypot(c,s)*4/(b-a)},db=x=>20*Math.log10(x+1e-12);
 const N=cfg[1];let hot=0,best=-1;const x=sine(4800,[220,.03]);for(let i=0;i<N;i++){const y=run(x,i);let a=1e9,b=-1e9;for(let k=2400;k<4800;k++){a=Math.min(a,y[k]);b=Math.max(b,y[k])}if(b-a>best*1.15){best=b-a;hot=i}}
 const A=1e-4,ss=f=>db(amp(run(sine(9600,[f,A]),hot),f,4800,9600)/(A*4.36)),g7=ss(700),g9=ss(100);
 const pc=run(sine(19200,[110,.08],[165,.08]),-1),at=f=>amp(pc,f,9600,19200)**2,good=[110,165,220,330,440,495,550,660].reduce((s,f)=>s+at(f),0),mud=[55,275,385,605].reduce((s,f)=>s+at(f),0);
 const y=run(riff,-1),n=32768,re=new Float64Array(n),im=new Float64Array(n),P=new Float64Array(n/2),H=fftmag(ir,n);let c=0;
 for(let o=0;o+8192<=y.length;o+=8192){re.fill(0);im.fill(0);for(let i=0;i<8192;i++)re[i]=y[o+i]*(.5-.5*Math.cos(2*Math.PI*i/8192));fft(re,im);for(let i=0;i<n/2;i++)P[i]+=(re[i]**2+im[i]**2)*H[i];c++}
 const band=(a,b)=>{let s=0;for(let i=Math.round(a*n/FS);i<b*n/FS;i++)s+=P[i];return s},tot=band(60,10000);
 return{gain:g7,tight:g7-g9,low:10*Math.log10(band(70,160)/tot),clear:10*Math.log10(good/mud),bite:10*Math.log10(band(1000,4000)/tot),smooth:-10*Math.log10(band(5000,10000)/band(1000,4000))}}
function fft(re,im){const n=re.length;for(let i=1,j=0;i<n;i++){let b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}
 for(let l=2;l<=n;l<<=1){const w=-2*Math.PI/l,wr=Math.cos(w),wi=Math.sin(w);for(let i=0;i<n;i+=l){let a=1,b=0;for(let k=0;k<l/2;k++){const p=i+k,q=p+l/2,xr=re[q]*a-im[q]*b,xi=re[q]*b+im[q]*a;re[q]=re[p]-xr;im[q]=im[p]-xi;re[p]+=xr;im[p]+=xi;const t=a*wr-b*wi;b=a*wi+b*wr;a=t}}}}
function fftmag(h,n){const re=new Float64Array(n),im=new Float64Array(n);re.set(h);fft(re,im);return re.slice(0,n/2).map((v,i)=>v*v+im[i]**2)}
function wavread(ab){const b=new DataView(ab);let o=12;const id=()=>b.getUint32(o,false);let bits=b.getUint16(34,true);while(id()!=0x64617461)o+=8+b.getUint32(o+4,true);const n=b.getUint32(o+4,true);o+=8;const ch=b.getUint16(22,true);return Float32Array.from({length:n/(bits/8)/ch},(_,i)=>bits==16?b.getInt16(o+2*ch*i,true)/32768:(b.getUint16(o+3*i,true)|b.getInt8(o+3*i+2)<<16)/8388608)}
if(typeof module!='undefined')module.exports={measure,TRAITS,wavread};

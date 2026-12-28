// Record mix: steep low cut, low-mid cut, a dynamic band that holds back palm-mute boom, presence, top roll-off.
// The dynamic part compares the low band with the mids, so it works at any level. amount: 0 to 10.
globalThis.Mixer=class{constructor(fs,m){this.fs=fs;this.f=Array.from({length:7},()=>[0,0]);this.el=0;this.em=0;this.g=1;this.set(m)}
 set(m){const q=(t,F,dB,Q)=>{const A=10**(dB/40),w=2*Math.PI*F/this.fs,c=Math.cos(w),a=Math.sin(w)/2/Q;let b,d;if(t=='hp'){b=[(1+c)/2,-1-c,(1+c)/2];d=[1+a,-2*c,1-a]}else if(t=='lp'){b=[(1-c)/2,1-c,(1-c)/2];d=[1+a,-2*c,1-a]}else if(t=='bp'){b=[a,0,-a];d=[1+a,-2*c,1-a]}else{b=[1+a*A,-2*c,1-a*A];d=[1+a/A,-2*c,1-a/A]}return[...b,d[1],d[2]].map(x=>x/d[0])};
  const h=60+m*6;this.c=[q('hp',h,0,.54),q('hp',h,0,1.31),q('pk',210,-1.1*m,.75),q('bp',150,0,.7),q('bp',1500,0,.5),q('pk',3000,.45*m,.8),q('lp',10500,0,.7)];
  this.R=10**((11-1.7*m)/20);this.a=1-Math.exp(-1/(.004*this.fs));this.r=1-Math.exp(-1/(.06*this.fs));this.on=m>0}
 b(i,x){const c=this.c[i],z=this.f[i],y=c[0]*x+z[0];z[0]=c[1]*x-c[3]*y+z[1];z[1]=c[2]*x-c[4]*y;return y}
 go(x){if(!this.on)return x;x=this.b(2,this.b(1,this.b(0,x)));const l=this.b(3,x),m=this.b(4,x),L=l*l,M=m*m;this.el+=(L-this.el)*(L>this.el?this.a:this.r);this.em+=(M-this.em)*(M>this.em?this.a:this.r);
  const t=Math.min(1,this.R*Math.sqrt((this.em+1e-14)/(this.el+1e-14)));this.g+=(t-this.g)*(t<this.g?this.a:this.r);return this.b(6,this.b(5,x+(this.g-1)*l))}};

// Room: two diffusers into eight feedback delays, mono in, stereo out. amount: 0 to 10.
globalThis.Room=class{constructor(fs,a){const L=[1103,1361,1549,1787,2011,2239,2473,2687],k=fs/48000;this.D=L.map(l=>new Float64Array(Math.round(l*k)));this.G=L.map(l=>10**(-3*l/48000/.55));this.A=[new Float64Array(Math.round(233*k)),new Float64Array(Math.round(709*k))];this.P=new Float64Array(Math.round(480*k));this.i=new Int32Array(11);this.z=new Float64Array(8);this.h=0;this.hc=1-Math.exp(-2*Math.PI*350/fs);this.d=1-Math.exp(-2*Math.PI*4200/fs);this.set(a);this.L=this.R=0}
 set(a){this.a=.05*(a/3)**1.5}
 go(x){if(!this.a){this.L=this.R=0;return}const I=this.i,t=(b,n,v)=>{const y=b[I[n]];b[I[n]]=v;if(++I[n]==b.length)I[n]=0;return y};x=t(this.P,10,x);this.h+=(x-this.h)*this.hc;x-=this.h;
  for(let j=0;j<2;j++){const b=this.A[j],d=b[I[8+j]],w=x+.6*d;x=d-.6*w;b[I[8+j]]=w;if(++I[8+j]==b.length)I[8+j]=0}
  let s=0;const y=this.y??=new Float64Array(8);for(let j=0;j<8;j++){const v=this.D[j][I[j]];this.z[j]+=(v-this.z[j])*this.d;y[j]=this.z[j]*this.G[j];s+=y[j]}s*=.25;for(let j=0;j<8;j++)t(this.D[j],j,x*(j&1?-1:1)+y[j]-s);
  this.L=this.a*(y[0]+y[2]-y[4]+y[6]);this.R=this.a*(y[1]-y[3]+y[5]+y[7])}};

// Offline renders. {id, cfg, x} plays audio, {scope} reads plate voltages, {cmp} measures a list of builds for the pickers.
importScripts('metrics.js','mix.js');let mod;
onmessage=async({data:m})=>{
  mod??=await WebAssembly.compile(m.wasm);
  const e=(await WebAssembly.instantiate(mod,{})).exports,run=(x,probe,tell,cfg=m.cfg)=>{
    new Float64Array(e.memory.buffer,e.cfg(),1200).set(cfg);e.init(48000);
    const n=x.length,lag=probe<0?31:0,y=new Float32Array(n+lag),io=new Float32Array(e.memory.buffer,e.io(),48000);
    for(let i=0;i<n+lag;i+=12000){const k=Math.min(12000,n+lag-i);io.fill(0,0,k);if(i<n)io.set(x.subarray(i,Math.min(n,i+k)));e.process(io.byteOffset,k,probe);y.set(io.subarray(0,k),i);tell&&postMessage({id:m.id,p:Math.min(1,(i+k)/n)})}
    return y.subarray(lag).slice()};
  if(m.scope){const s=[...Array(m.scope).keys()].map(i=>run(m.x,i));s.push(run(m.x,-1));return postMessage({id:m.id,scope:s})}
  if(m.cmp){let Y={};const N=65536,H={},tone=Float32Array.from({length:4800},(_,i)=>1e-4*Math.sin(2*Math.PI*700*i/48000)*Math.min(1,i/900));
    for(const c of m.cmp){const cfg=c.cfg.slice();cfg[21]=0;const ky=cfg.join();if(Y.k!=ky){const g=run(tone,-1,0,cfg);let a=0,b=0;for(let i=2400;i<4800;i++){a+=g[i]*Math.cos(2*Math.PI*700*i/48000);b+=g[i]*Math.sin(2*Math.PI*700*i/48000)}
      const y=run(m.x,-1,0,cfg);let s=0,p=0;for(const v of y){s+=v*v;p=Math.max(p,Math.abs(v))}
      const re=new Float64Array(N),im=new Float64Array(N);re.set(y);fft(re,im);const P=re.map((v,i)=>v*v+im[i]**2);Y={k:ky,a,b,p,s,n:y.length,P}}const{a,b,p,s,P}=Y,Q=H[c.cab]??=m.irs[c.cab]?(h=>{const r=new Float64Array(N),q=new Float64Array(N);r.set(h.subarray(0,5000));fft(r,q);return r.map((v,i)=>v*v+q[i]**2)})(m.irs[c.cab]):null;
      const band=(lo,hi)=>{let t=0;for(let i=Math.round(lo*N/48000);i<hi*N/48000;i++)t+=P[i]*(Q?Q[i]:1);return t},db=(lo,hi)=>10*Math.log10(band(lo,hi)+1e-20),L=db(60,160),Z=db(300,1000),U=db(1500,5000),A=(L+Z+U)/3;
      postMessage({id:m.id,r:c.id,v:[20*Math.log10(Math.hypot(a,b)+1e-12),L-A,Z-A,U-A,20*Math.log10(p/Math.sqrt(s/Y.n+1e-20)+1e-9)]})}
    return postMessage({id:m.id,done:1})}
  const y=run(m.x,-1,true);postMessage({id:m.id,y},[y.buffer])};

// Live guitar through the amp engine, 128 samples at a time.
registerProcessor('cinder',class extends AudioWorkletProcessor{
  constructor(o){super();const p=o.processorOptions;this.e=new WebAssembly.Instance(new WebAssembly.Module(p.wasm),{}).exports;
    this.trim=1;this.set(p.cfg);this.port.onmessage=({data:d})=>{if(d.cfg)this.knob(d.cfg);if(d.trim)this.trim=d.trim};this.n=0;this.pk=0}
  set(c){this.last=c;new Float64Array(this.e.memory.buffer,this.e.cfg(),1200).set(c);this.e.init(sampleRate);this.io=new Float32Array(this.e.memory.buffer,this.e.io(),48000)}
  knob(c){const same=this.last&&this.sig(this.last)==this.sig(c);if(!same)return this.set(c);this.last=c;new Float64Array(this.e.memory.buffer,this.e.cfg(),1200).set(c);this.e.update()}
  sig(c){const o=[c[1],c[2],c[17],c[55],...c.slice(24,29),...c.slice(30,40),c[41],c[43],c[47]];let i=64;for(let s=0;s<=c[1];s++){if(s<c[1]){o.push(...c.slice(i,i+7));i+=7}const n=c[i++];o.push(n);for(let j=0;j<n;j++){o.push(c[i],c[i+1],c[i+2],c[i]?c[i+3]:0);i+=4}}return o.join()}
  process([i],[o]){const x=i[0],y=o[0];if(!x)return true;
    for(let k=0;k<x.length;k++){const v=x[k]*this.trim,a=Math.abs(v);this.pk=Math.max(this.pk,a);this.io[k]=v}
    this.e.process(this.io.byteOffset,x.length,-1);for(let k=0;k<y.length;k++)y[k]=this.io[k];
    if(++this.n%24==0){this.port.postMessage(this.pk);this.pk=0}return true}});
registerProcessor('cindermix',class extends AudioWorkletProcessor{constructor(o){super();const p=o.processorOptions;this.m=new Mixer(sampleRate,p.m);this.r=new Room(sampleRate,p.r);this.port.onmessage=({data:d})=>{if(d.m!=null)this.m.set(d.m);if(d.r!=null)this.r.set(d.r)}}process([i],[o]){const x=i[0];if(x)for(let k=0;k<x.length;k++){const y=this.m.go(x[k]);this.r.go(y);o[0][k]=y+this.r.L;o[1][k]=y+this.r.R}return true}});

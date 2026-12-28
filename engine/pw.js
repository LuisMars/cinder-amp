const P=require('./parts.js'),fs=require('fs');let o='',seen={};
for(const b0 of P.PRESETS){if(seen[b0.power])continue;seen[b0.power]=1;const b=JSON.parse(JSON.stringify(b0));for(const k of ['Presence','Resonance','Deep','Depth punch'])b.k&&k in b.k&&(b.k[k]=0);const c=P.compile(b,4);o+=b.power+' '+c.length+' '+c.join(' ')+'\n'}fs.writeFileSync('pw.txt',o)

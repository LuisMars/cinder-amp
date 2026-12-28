const P=require('./parts.js'),fs=require('fs');const U=P.PRESETS.find(p=>p.name=='Cinder Ultimate'),T=P.PRESETS.find(p=>p.name=='Cinder Tar'),c=x=>structuredClone(x),O=[];
const v=(b,n,f)=>{const q=c(b);f(q);O.push({name:n,cab:q.cab,b:q,cfg:P.compile(q,4)})};
v(U,'U now',b=>b);v(U,'U pre gain 7.5',b=>b.knobs['Pre gain']=7.5);v(U,'U pre gain 10',b=>b.knobs['Pre gain']=10);
const five=[['bo1'],['bo2','g5150'],['cold39n','slo2'],['hot','pv4'],['mk4','dz4']];
v(U,'U 5 valves A',b=>b.tubes=c(five));
for(const n of ['pv4','half','dz3','dz4','bright','ec3'])for(const t of ['bo3','mid','dz4']){v(U,`U +${t}/${n}`,b=>b.tubes=[['bo1'],['bo2','g5150'],['cold39n','dz3'],[t,n],['mk4','pv4']])}
v(U,'U light dividers',b=>b.tubes=[['bo1'],['bo2','g5150'],['cold39n','slo2'],['mk4','bright']]);
v(T,'T now',b=>b);v(T,'T od',b=>{b.knobs['Boost level']=6});v(T,'T +hot',b=>b.tubes=[['bo1'],['mid','gbo'],['bo3','dz3'],['ec4','dz3']]);v(T,'T +hot2',b=>b.tubes=[['bo1'],['mid','gbo'],['bo3','half'],['ec4','half']]);
fs.writeFileSync('var.json',JSON.stringify(O))

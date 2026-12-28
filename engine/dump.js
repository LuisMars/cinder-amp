const P=require('./parts.js'),f=require('fs');f.writeFileSync('presets.json',JSON.stringify(P.PRESETS.map(b=>({name:b.name,knobs:P.knobsOf(b),cfg:P.compile(b,8)}))))

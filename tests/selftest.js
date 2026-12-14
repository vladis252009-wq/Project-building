// Autotest: generează 200 de exerciții pe temă și verifică fiecare răspuns printr-o recalculare independentă.
// Rulare: node tests/selftest.js
const fs=require('fs'),vm=require('vm'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'..','teza-matematica.html'),'utf8');
const code=html.match(/<script id="app">([\s\S]*?)<\/script>/)[1];
const ctx={console,Math,JSON,Date,Number,String,Object,Array,Set,RegExp,isFinite,isNaN,parseFloat,setTimeout};ctx.globalThis=ctx;
vm.createContext(ctx);vm.runInContext(code,ctx);
const T=ctx.T12;const r=T.selfTest(200),p=T.parserTest();
for(const [id,x] of Object.entries(r.topics))console.log(id.padEnd(5),`${x.n-x.fail}/${x.n} ok`,x.adevarat_fals?`A/F=${x.adevarat_fals}`:'',x.continua_discontinua?`cont/disc=${x.continua_discontinua}`:'',x.fail?JSON.stringify(x.sample,null,1):'');
console.log('parser+calculator:',p.length?'FAIL '+JSON.stringify(p):'ok');
process.exit(r.ok&&!p.length?0:1);

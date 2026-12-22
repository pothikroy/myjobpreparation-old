// Every formula in content/ must render in KaTeX. Used by books.test.cjs; run alone to list failures.
const fs=require('fs'),path=require('path'),R=path.join(__dirname,'..');
const katex=require(path.join(R,'assets/vendor/katex/katex.min.js'));
const un=s=>s.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&amp;/g,'&');
exports.check=()=>{const bad=[];let n=0;for(let v=1;v<=5;v++)for(const f of fs.readdirSync(path.join(R,'content/v'+v))){
 const t=JSON.stringify(JSON.parse(fs.readFileSync(path.join(R,'content/v'+v,f),'utf8')));
 const seen=new Set();for(const m of t.matchAll(/<(span class=\\"m\\"|div class=\\"M\\")>((?:(?!<\/).)*)<\//g)){const x=un(JSON.parse('"'+m[2]+'"'));if(seen.has(x))continue;seen.add(x);n++;try{katex.renderToString(x,{throwOnError:true,strict:false,displayMode:m[1].startsWith('div')})}catch(e){bad.push(v+'/'+f+': '+x.slice(0,120)+' => '+e.message.slice(0,140))}}}return{n,bad}};
if(require.main===module){const r=exports.check();console.log(r.n,'formulas,',r.bad.length,'bad');console.log(r.bad.slice(0,40).join('\n'))}

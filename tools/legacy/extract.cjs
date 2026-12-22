// Reads the embedded question data out of the original study pages. Used by build_bank.cjs.
const fs=require('fs'),vm=require('vm'),path=require('path');
const R=path.join(__dirname,'../../').replace(/\\/g,'/');global.window={};
eval(fs.readFileSync(R+'study-catalog.js','utf8'));
function literalEnd(s,i){let d=0,q=null;for(;i<s.length;i++){const c=s[i];if(q){if(c=='\\')i++;else if(c==q)q=null;continue}
 if(c=='"'||c=="'"||c=='`')q=c;else if(c=='/'&&s[i+1]=='*'){i=s.indexOf('*/',i)+1}else if(c=='/'&&s[i+1]=='/'){i=s.indexOf('\n',i)}else if('[{('.includes(c))d++;else if(']})'.includes(c)){d--;if(!d)return i+1}}return -1}
exports.extract=function(p){const h=fs.readFileSync(R+p,'utf8');const out={};let m;const re=/<script([^>]*)>([\s\S]*?)<\/script>/g;
 while(m=re.exec(h)){const [,at,body]=m;if(/src=/.test(at)||body.length<400)continue;
  if(/application\/json/.test(at)){const id=(at.match(/id="([^"]+)"/)||[])[1];try{out['json#'+id]=JSON.parse(body)}catch(e){out['json#'+id]='ERR '+e.message};continue}
  if(/octet-stream/.test(at)){try{out.b64=JSON.parse(Buffer.from(body.trim(),'base64').toString('utf8'))}catch(e){out.b64='ERR '+e.message}continue}
  const r2=/(?:const|let|var|window\.)\s*([\w$]+)\s*=\s*(?:JSON\.parse\()?([\[{`"'])/g;let k;while(k=r2.exec(body)){const st=k.index+k[0].length-1;let en;if('[{'.includes(k[2]))en=literalEnd(body,st);else{en=st+1;while(en<body.length&&body[en]!=k[2]){if(body[en]=='\\')en++;en++}en++}
   if(en-st>1500){let v;try{v=vm.runInNewContext('('+body.slice(st,en)+')',{},{timeout:20000})}catch(e){v='EVALERR '+e.message+' len '+(en-st)}
    if(typeof v==='string'&&!v.startsWith('EVALERR')){try{v=JSON.parse(v)}catch(e){try{v=JSON.parse(Buffer.from(v,'base64').toString('utf8'))}catch(e2){}}}
    out[k[1]]=v;r2.lastIndex=en}}}
 return out};

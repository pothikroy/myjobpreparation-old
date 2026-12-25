/* Library: marking, spaced revision, older records, converted content. */
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path'),vm=require('vm');
const root=path.join(__dirname,'..'),L=require('../library/core.js'),{summarize,configs}=require('../shared-progress.js');
const J=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8'));
const box={window:{}};vm.runInNewContext(fs.readFileSync(path.join(root,'study-catalog.js'),'utf8'),box);const catalog=box.window.STUDY_CATALOG;
const IX=J('content/index.json'),chapters=IX.vols.flatMap(v=>v.parts.flatMap(p=>p.ch));
const NOW=Date.parse('2026-12-22T06:00:00Z'),DAY=864e5;

test('BCS, bank and no-negative marking give the real scores',()=>{
 const qs=Array.from({length:200},(_,i)=>({id:'q'+i,a:1,o:['a','b','c','d'],sub:i<100?'x':'y'})),p={};for(let i=0;i<150;i++)p['q'+i]=i<120?1:2;
 const m=L.mark(qs,p,.5);assert.deepEqual([m.right,m.wrong,m.blank,m.score,m.max,m.accuracy],[120,30,50,105,200,80]);assert.equal(m.parts.x.score,100);assert.equal(m.parts.y.score,5);
 assert.equal(L.mark(qs,p,.25).score,112.5);assert.equal(L.mark(qs,p,0).score,120)});
test('cancelled, keyless and double-key questions are treated as a board would',()=>{
 const o=['a','b'];const m=L.mark([{id:1,a:-1,o},{id:2,o},{id:3,a:[0,1],o},{id:4,a:0,o}],{1:0,2:0,3:1,4:1},.5);assert.deepEqual([m.total,m.cancelled,m.right,m.wrong,m.score],[2,2,1,1,.5]);assert.equal(L.mark([{id:5,a:0,o}],{5:0}).right,1,'option 0 must count as an answer')});
test('every timed test has its full set of keyed questions and rules',()=>{
 for(const c of chapters.filter(c=>c.tests?.length)){const d=J(`content/v${c.id}.json`);for(const t of c.tests){const q=d.q.filter(x=>x.test===t.id);assert.equal(q.length,t.n,t.id);assert.ok(t.min>0&&t.neg>=0,t.id);assert.ok(q.every(x=>x.a!=null&&(x.a===-1||[].concat(x.a).every(i=>i<x.o.length))),t.id)}}
 const b=chapters.flatMap(c=>c.tests||[]).find(t=>t.id==='bcs1');assert.deepEqual([b.n,b.min,b.neg],[200,120,.5])});
test('wrong answers return the next day and right ones move further away',()=>{
 let r=L.answer(null,true,NOW);assert.deepEqual([r[0],r[1],r[2],r[3]-L.today(NOW)],[1,1,1,1]);assert.equal(L.answer(r,true,NOW)[2],1,'same day does not advance');
 for(const gap of[3,7,16,35,70]){const t=(r[3]*DAY);r=L.answer(r,true,t);assert.equal(r[3]-L.today(t),gap)}
 assert.ok(L.mastered(r));const w=L.answer(r,false,NOW+200*DAY);assert.equal(w[2],1);assert.equal(w[3]-w[4],1);assert.ok(L.isWrong(w));assert.ok(L.isDue(w,NOW+201*DAY)&&!L.isDue(w,NOW+200*DAY))});
test('older record shapes are read without changing them',()=>{
 const a=L.decodeRow({attempts:4,correctCount:3,wrongCount:1,status:'mastered',nextRevision:'2020-01-01',note:'n'});assert.deepEqual([a.a,a.c,a.known,a.note],[4,3,true,'n']);assert.ok(a.due>0);
 assert.deepEqual((({a,c,last})=>[a,c,last])(L.decodeRow({attempts:[{correct:true},{correct:false}]})),[2,1,0]);assert.equal(L.decodeRow({correct:true}).last,1);assert.equal(L.decodeRow('wrong').last,0);assert.equal(L.decodeRow({}),null);assert.equal(L.decodeRow(null),null)});
test('every merged tool: a saved wrong answer reaches the same question in the library',()=>{
 const alias=J('content/bank/alias.json'),qi=J('content/qindex.json'),known=new Set(Object.values(qi).flatMap(x=>(x[0]+' '+x[1]).split(' ')));let n=0;
 for(const m of catalog.filter(m=>m.feeds)){const refs=alias[m.id];assert.ok(refs&&Object.keys(refs).length,m.id+' has no question map');const ref=Object.keys(refs).find(k=>known.has(refs[k]));assert.ok(ref,m.id);let raw;const bad={attempts:1,correct:false,status:'wrong',lastAt:NOW};
  if(m.id==='exam-simulator')raw={qhistory:[{key:ref,attempts:[{correct:false,ts:NOW}]}]};
  else{const cfg=configs[m.id]||{},key=cfg.key||m.storage.keys[0];let d={};if(m.id==='english-lang-lit-study-app')d={mcqStats:{attempted:{[ref]:1},correct:{}}};else if(m.id==='english-literature-master')d={qStatus:{[ref]:'wrong'}};else if(m.id==='geography-study-app')d={mistakes:{[ref]:{type:'mcq',ts:NOW}}};else if('rows'in cfg){const p=cfg.rows?cfg.rows.split('.'):[];let o=d;for(const k of p)o=o[k]={};o[ref]=bad}else continue;raw={[key]:JSON.stringify(d)}}
  const frozen=JSON.stringify(raw),rows=L.legacyRows(m.id,raw,configs);assert.ok(rows[ref],m.id+' row not read');const v=L.overlay({},alias,{[m.id]:rows},NOW);assert.ok(L.isWrong(v.rows[refs[ref]]),m.id+' '+ref);assert.equal(JSON.stringify(raw),frozen);n++}
 assert.ok(n>=24,'only '+n+' tools checked')});
test('answering in the library continues an older schedule and never copies its counts',()=>{
 const o=L.overlay({},{t:{r:'q'}},{t:{r:{a:6,c:5,last:1,when:NOW-5*DAY,due:NOW-DAY,mk:true,note:'x',known:true}}},NOW);assert.deepEqual([o.rows.q[0],o.rows.q[6],o.notes.q],[6,1,'x']);assert.ok(L.isDue(o.rows.q,NOW));
 const own=L.next(null,o.rows.q,true,NOW);assert.equal(own[0],1);assert.equal(own[2],5);const m=L.overlay({q:own},{t:{r:'q'}},{t:{r:{a:6,c:5,last:1,when:1,due:0,mk:true,note:'',known:true}}},NOW).rows.q;assert.deepEqual([m[0],m[1],m[3]],[7,6,own[3]]);
 const off=[...own];off[6]=-1;assert.equal(L.overlay({q:off},{t:{r:'q'}},{t:{r:{a:1,c:1,last:1,when:1,due:0,mk:true,note:'',known:false}}},NOW).rows.q[6],-1,'a removed bookmark stays removed')});
test('dashboard totals for the library',()=>{const d=L.today(NOW),s=summarize(catalog[0],{jp_lib_rows:JSON.stringify({a:[4,3,4,d,d-1,1,1],b:[1,0,1,d+1,d,0,-1]}),jp_lib_cards:JSON.stringify({c:[1,1,1,d-1,d-2,1,0]}),jp_lib_read:'{"x":1}'},NOW);assert.deepEqual([s.attempted,s.correct,s.mastered,s.due,s.bookmarks,s.studied],[5,3,1,2,1,1])});
test('converted chapters agree with the index and hold no raw LaTeX',()=>{
 const ids=new Set;for(const c of chapters){const d=J(`content/v${c.id}.json`);assert.deepEqual(d.sec.map(s=>s.id),c.sec.map(s=>s.id),c.id);for(const q of d.q){assert.ok(!ids.has(q.id),'duplicate id '+q.id);ids.add(q.id)}
  const h=d.intro+d.sec.map(s=>s.html).join('')+d.q.map(q=>[q.s,...q.o,q.w,q.t].join(' ')).join(' '),plain=h.replace(/<(span|div) class="[mM]">[\s\S]*?<\/\1>/g,'').replace(/<code>[\s\S]*?<\/code>/g,'');assert.ok(!/\\[a-zA-Z]{2,}/.test(plain),c.id+' '+(plain.match(/.{30}\\[a-zA-Z]{2,}.{20}/)||''));
  assert.ok(!/_kb\/|topic_priority|\.md\b/.test(h),c.id+' names an internal file');assert.ok(!/<p>\s*\[[\d.]*\]\s*<\/p>/.test(h),c.id+' shows a print setting');assert.ok(!d.q.some(q=>/&(amp|lt|gt|quot);/.test(q.e||'')),c.id+' escapes an exam name twice');assert.ok(!h.includes('data-fig='),c.id+' has a picture without a file');for(const m of h.matchAll(/data-q="(\w+)"/g))assert.ok(d.q.some(q=>q.id===m[1]));for(const m of h.matchAll(/<\w[^<>]*\ssrc="([^"]+)"/g))assert.ok(fs.existsSync(path.join(root,m[1])),m[1]);
  for(const m of h.matchAll(/href="#\/([^"]+)"/g)){const[v,k,s]=m[1].split('/');const t=chapters.find(x=>x.id===v+'/'+k)||(!k&&v>0&&v<6);assert.ok(t&&(!s||t.sec.some(x=>x.id===s)),c.id+' broken link '+m[1])}}});
test('older questions keep the option their app marked right, sign and all',()=>{
 const bank=ch=>JSON.parse(fs.readFileSync(path.join(__dirname,'../content/bank/'+ch+'.json'),'utf8'));
 const q=bank('3/05-bijganit').find(q=>/x\+5y=16/.test(q.s));assert.equal(q.o[q.a],'2');
 const h=bank('3/05-bijganit').find(q=>/x³\+hx\+10=0/.test(q.s));assert.equal(h.o[h.a],'−9');
});
test('the content version changes with the content, so saved copies are replaced',()=>assert.equal(IX.rev,require('../tools/books/rev.cjs').rev(),'run node tools/legacy/inventory.cjs after a rebuild'));
test('every formula renders',()=>{const r=require('./books-math.cjs').check();assert.ok(r.n>4000);assert.deepEqual(r.bad,[])});
test('syllabus lines and resource links point to existing lessons',()=>{
 const has=(c,s)=>chapters.find(x=>x.id===c)?.sec.some(x=>!s||x.id===s);const S=J('library/syllabus.json');assert.equal(S.reduce((a,g)=>a+g.m,0),200);for(const g of S)for(const l of g.l){assert.ok(l.r.length,l.t);for(const[c,s]of l.r)assert.ok(has(c,s),l.t+' '+c+' '+s)}
 const R=J('library/resources.json');for(const l of R.links){assert.ok(!/youtu/.test(l.u),'no video channels');assert.match(l.u,/^https?:\/\//);for(const c of l.at||[])assert.ok(has(c),l.t+' '+c)}assert.equal(new Set(R.links.map(l=>l.u)).size,R.links.length);for(const u of Object.values(R.terms))assert.match(u,/^https:\/\//)});
test('no video files in the site: they play from their own sites, Google Drive or YouTube',()=>{const bad=fs.readdirSync(root,{recursive:true}).map(String).filter(f=>!/^\.git([\\/]|$)/.test(f)&&/\.(mp4|webm|mov|mkv|avi)$/i.test(f));assert.deepEqual(bad,[])});
test('covers and clips on the site are complete',()=>{const m=J('content/media/index.json'),has=p=>fs.existsSync(path.join(root,p));for(const u of Object.values(m.covers))assert.ok(has(u.split('?')[0]));
 const links=has('content/media/links.json')?J('content/media/links.json'):{};assert.equal(m.clips.length,Object.keys(links).length,'run media.py after links.json changes');assert.equal(new Set(m.clips.map(c=>c.y)).size,m.clips.length,'one video used twice');
 for(const c of m.clips){assert.equal(c.y,links[c.k]);if(c.y[0]==='g')assert.equal(c.y,`g:${c.ch[0]}/${c.id}`);else assert.match(c.y,/^(d:[\w-]{20,}|y:[\w-]{11})$/);assert.ok(!/FAKE/.test(c.y),'a made-up link: '+c.k);assert.ok(has(`content/media/p/${c.k}.webp`),c.k);const x=chapters.find(x=>x.id===c.ch);assert.ok(x&&(!c.sec||x.sec.some(s=>s.id===c.sec)),c.k);assert.ok(J(`content/media/cap/${c.ch.replace('/','-')}.json`)[c.k],c.k)}});
test('QR pages: every printed code opens its topic, and none ever disappears',()=>{const {execFileSync,spawnSync}=require('child_process'),dir=path.join(root,'v/q'),now=fs.readdirSync(dir),links=fs.existsSync(path.join(root,'content/media/links.json'))?J('content/media/links.json'):{};
 const was=execFileSync('git',['ls-tree','--name-only','HEAD','v/q/'],{cwd:root,encoding:'utf8'}).split('\n').filter(Boolean).map(f=>path.basename(f));for(const f of was)assert.ok(now.includes(f),f+' was published and is gone');assert.ok(now.length>=388);
 for(const f of now){assert.match(f,/^Q\d{3,4}\.json$/);const d=J('v/q/'+f),[v,c,s]=d.h.split('/'),x=chapters.find(x=>x.id===v+'/'+c);assert.ok(x&&(!s||x.sec.some(z=>z.id===s)),f);assert.ok(d.t&&d.n&&d.c.length,f);for(const c of d.c){assert.equal(c.y,links[c.k],f);assert.ok(c.t)}}
 const page=fs.readFileSync(path.join(root,'v/index.html'),'utf8');assert.ok(!/firebase|auth-gate|progress/.test(page.replace(/<!--[\s\S]*?-->/g,'')),'the QR page opens without signing in')});
test('the QR command of the books leaves nothing behind',()=>{
 const py=`import sys;sys.path.insert(0,'tools/books')\nfrom texconv import *\ns=r"""\\section{ধ্বনি ও বর্ণ}\n\\unithead{BCS/3, BANK/2}{152}\n@@\nপ্রথম অনুচ্ছেদ \\textbf{গাঢ়}।\n\nদ্বিতীয় অনুচ্ছেদ।\n"""\nr=[]\nfor q in ('%','\\\\videoqr{Q002}','\\\\videoqr{Q002}%','\\\\vspace{-4mm}\\\\kern0pt','\\\\tcbbreak','\\\\tikzset{every picture/.style={yscale=.78}}'):\n r.append(Converter(1,lambda p:'').conv(strip_comments(s.replace('@@',q))))\nc=Converter(5,lambda p:'');c.conv('\\\\tikzset{every picture/.style={yscale=.78}}');assert not c.figdefs\nprint(len(set(r)),'Q002' in ''.join(r),len(r[0])>40)`;
 const r=require('child_process').spawnSync('python',['-c',py],{cwd:root,encoding:'utf8',env:{...process.env,PYTHONIOENCODING:'utf8',PYTHONUTF8:'1'}});assert.equal(r.stdout.trim(),'1 False True',r.stderr);
 (function walk(d){for(const f of fs.readdirSync(d)){const p=path.join(d,f);if(fs.statSync(p).isDirectory())walk(p);else if(f.endsWith('.json'))assert.ok(!/videoqr|jpqr/.test(fs.readFileSync(p,'utf8')),p)}})(path.join(root,'content'))});
test('the music choice of the clips stays on this device: no progress record holds it',()=>{
 const s=fs.readFileSync(path.join(root,'library/clip-player.js'),'utf8'),key=s.match(/KEY='([^']+)'/)[1],hit=JSON.stringify(catalog,(k,v)=>k==='storage'&&v&&(v.type==='prefix'?key.startsWith(v.prefix):v.keys?.includes(key))?'HIT':v);
 assert.ok(!hit.includes('"HIT"'));assert.ok(!/muted=true;v\.preload|no sound/.test(s));
 const v=f=>['clip-player.js','library.css'].map(n=>fs.readFileSync(path.join(root,f),'utf8').match(new RegExp(n.replace('.','\\.')+'\\?v=(\\d+)'))[1]);assert.deepEqual(v('learn.html'),v('v/index.html'),'both pages load the same player and style')});
test('reading before sign-in: one real chapter per volume, answers in no progress record',()=>{
 const free=J('library/free.json').chapters;assert.deepEqual(free.map(i=>i[0]).sort(),['1','2','3','4','5']);for(const i of free)assert.ok(chapters.some(c=>c.id===i),i);
 const s=fs.readFileSync(path.join(root,'library/visitor.js'),'utf8'),key=s.match(/KEY='([^']+)'/)[1];
 for(const m of catalog){const x=m.storage||{};assert.ok(x.type!=='prefix'||!key.startsWith(x.prefix)&&!x.prefix.startsWith(key),m.id);assert.ok(!(x.keys||[]).some(k=>k.startsWith(key)),m.id)}
 assert.ok(!/firestore|collection\(|StudyStore/i.test(s));assert.ok(!/চিরকাল|সবসময় ফ্রি|আজীবন/.test(s),'no promise that it stays free')});
test('a half or quarter paper adds up exactly',()=>{const b=[30,30,25,25,10,15,15,20,15,15],sum=a=>a.reduce((x,y)=>x+y,0);assert.equal(sum(L.shares(b,.5)),100);assert.equal(sum(L.shares(b,.25)),50);assert.deepEqual(L.shares(b,1),b)});
test('search text shows symbols, not LaTeX',()=>{for(const v of'12345')assert.ok(!/\\[A-Za-z]/.test(J(`content/search/v${v}.json`).map(x=>x[3]).join(' ')),'v'+v)});
test('speech text: language runs, sentences and formulas',()=>{
 assert.deepEqual(L.runs('ভাষা Bangla ১৯৫২ সালে').map(r=>r.lang),['bn','en','bn']);const s='ড. শহীদুল্লাহ ১.৫ লেখেন। আর কী?';assert.deepEqual(L.sentences(s).map(([a,b])=>s.slice(a,b).trim()),['ড. শহীদুল্লাহ ১.৫ লেখেন।','আর কী?']);assert.match(L.sayMath('\\frac{a}{2}=x^2'),/a ভাগ 2 সমান x স্কয়ার/);assert.ok(!/\\/.test(L.sayMath('\\sqrt{x}\\le\\alpha')))});
test('answers follow a question that moved, and the stored record is not touched',()=>{const D=L.today(NOW),old=[2,1,1,D,D-1,0,1],now=[1,1,2,D+3,D,1,0],rows={gone:[1,0,1,D,D,0,0],L1:old,L2:old,b2:now,b3:now},was=JSON.stringify(rows);
 const o=L.follow(rows,{gone:'',L1:'b1',L2:'b2'});assert.deepEqual(Object.keys(o).sort(),['b1','b2','b3']);assert.deepEqual(o.b1,old);assert.deepEqual(o.b2,[3,2,2,D+3,D,1,1]);assert.equal(JSON.stringify(rows),was);
 const ix=J('content/index.json'),qi=J('content/qindex.json'),live=new Set(Object.values(qi).flatMap(m=>(m[0]+' '+m[1]).split(' ')));for(const i in ix.moved){assert.ok(!live.has(i),i+' is still on the site');if(ix.moved[i])assert.ok(live.has(ix.moved[i]),i+' points nowhere')}});

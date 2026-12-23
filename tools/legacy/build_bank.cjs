/* Merges the question banks of the older study tools into the book chapters.
     node tools/legacy/build_bank.cjs          (run after tools/books/convert.py)
   - the original pages stay untouched and remain the source of truth for old records
   - a question already in the books (same stem and options) is not repeated: its old id becomes an alias of the book question
   - duplicates between tools are merged; when their keys disagree the question is marked u:2 (disputed), when a key was guessed u:1
   Output: content/bank/<vol>/<chapter>.json, content/bank/index.json, content/bank/alias.json, tools/legacy/report.json */
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const {extract}=require('./extract.cjs');const ROOT=path.join(__dirname,'../..'),OUT=path.join(ROOT,'content/bank');
const CAT=global.window.STUDY_CATALOG,load=id=>extract(CAT.find(m=>m.id===id).path);
const L={'ক':0,'খ':1,'গ':2,'ঘ':3,'ঙ':4,a:0,b:1,c:2,d:3,e:4,A:0,B:1,C:2,D:3,E:4};
const esc=s=>String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').trim();
const nl=s=>esc(s).replace(/\s*\n\s*/g,'<br>');
const plain=h=>String(h).replace(/<[^>]+>/g,' ').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
const BN='০১২৩৪৫৬৭৮৯';const norm=s=>plain(s).normalize('NFC').replace(/[০-৯]/g,c=>BN.indexOf(c)).replace(/য়/g,'য়').replace(/ড়/g,'ড়').replace(/ঢ়/g,'ঢ়').replace(/\\(?:d?frac|text|times|circ|sqrt|left|right|,|;|quad)/g,'').toLowerCase().replace(/[^\p{L}\p{M}\p{N}+\-=<>%√²³°]/gu,'');
const words=s=>plain(s).normalize('NFC').replace(/[০-৯]/g,c=>BN.indexOf(c)).toLowerCase().match(/[\p{L}\p{M}\p{N}]{2,}/gu)||[];
const all=[];
function add(m,r,s,o,a,w,e,topic,subj,x={}){s=String(s??'').trim();o=(Array.isArray(o)?o:Object.values(o||{})).map(v=>typeof v==='object'&&v?v.text:v).map(v=>String(v??'').trim());
 if(typeof a==='string')a=L[a.trim()];if(!s||o.filter(Boolean).length<2){skip[m]=(skip[m]||0)+1;return}
 while(o.length&&!o[o.length-1])o.pop();all.push({m,r:String(r),s,o,a:Number.isInteger(a)&&a>=0&&a<o.length?a:null,w:w||'',e:e||'',topic:topic||'',subj,...x})}
const skip={};
{const d=load('exam-simulator')['json#data-blob'],S={bangla:'bn',english:'en',bd:'gk',intl:'gk',geo:'gk',science:'gk',ict:'gk',math:'ma',mental:'ma',ethics:'gk'};
 for(const[y,qs]of Object.entries(d.exams))for(const q of qs)add('exam-simulator',y+'#'+q.num,q.text,q.options,q.answer,'',d.meta[y].label,d.subjects.find(s=>s.id===q.subject)?.name,S[q.subject],{fig:q.hasFigure?1:0,sj:q.subject})}
for(const q of load('bangla-uttaran-system')['json#qdata'])add('bangla-uttaran-system',q.id,q.q,q.o,q.a,q.e,q.exam,q.ct+' '+q.st,'bn');
for(const q of load('bangla-uttaran-app').RAW_QUESTIONS)add('bangla-uttaran-app',q.id,q.question,q.options,q.answer,q.explanation,q.source,q.chapter+' '+(q.author||''),'bn');
for(const q of load('english-language').QUESTIONS)add('english-language',q.id,q.question,q.options,q.answerKey,q.explanation_bn,q.source_tag,q.chapter+' '+q.topic,'en');
for(const q of load('english-literature')['json#questions-data'])add('english-literature',q.id,q.q,q.options,q.correct,q.expl,q.exam,'Literature '+q.chapter+' '+q.section,'en');
for(const q of load('bangladesh-affairs')['json#questionsData'])add('bangladesh-affairs',q.id,q.q,q.options,q.answer,q.exp,q.exam,q.chapterName+' '+q.topic,'gk');
for(const q of load('international-affairs').QUESTIONS)add('international-affairs',q.id,q.q,q.opts,q.ans,q.expl,q.exam,'আন্তর্জাতিক '+q.subtitle,'gk');
for(const q of load('geography').__GEO_QUESTIONS__)add('geography',q.id,q.question,q.options,q.answer,q.explanation,q.source,q.chapter+' '+q.topic,'gk');
for(const q of load('science-quiz').QUESTIONS)add('science-quiz',q.id,q.question,q.options,q.answer,q.explanation,q.exam_ref,q.chapter_title+' '+q.topic_title,'gk');
for(const q of load('math')['json#qdata'])add('math',q.id,q.question,q.options,q.answer,q.explanation,q.source,q.chapter+' '+q.topic,'ma');
for(const q of load('ict').__QUESTIONS_B64__)add('ict',q.id,q.question,q.options,q.answerIdx,q.explanation,q.source,'কম্পিউটার ICT '+q.topic+' '+q.subtopic,'gk');
for(const q of load('morality').DATA)add('morality',q.id,q.question,q.options,q.answer,q.explanation,q.tag,'নৈতিকতা মূল্যবোধ সুশাসন '+q.chapterTitle,'gk');
{const d=load('lal-neel-dipaboli').CONTENT;for(const q of d.questions)if(q.options)add('lal-neel-dipaboli',q.id,q.prompt,q.options,q.answer,q.explanation,'','বাংলা সাহিত্য '+(d.chapters.find(c=>c.id===q.chapter)?.title||''),'bn')}
for(const q of load('bangla-bhasha-sahitya').MCQS)add('bangla-bhasha-sahitya',q.id,q.q,q.options,q.answer,q.explain,'',q.section,'bn');
{const d=load('bangla-sahitya-study-app').b64,t=l=>d.lectures.find(x=>x.id===l)?.title||'';
 d.mcqs.forEach((q,i)=>add('bangla-sahitya-study-app','mcq_'+i,q.question,q.options,q.answer,q.note,/বিসিএস|ব্যাংক|পরীক্ষা/.test(q.section)&&/আসা/.test(q.section)?'পিএসসি/অন্যান্য পরীক্ষা':'',t(q.lecture)+' '+q.section,'bn',{g:q.verified||q.answerSource==='pdf'?0:1}));
 d.pyq.forEach(q=>add('bangla-sahitya-study-app',q.id||'pyq_'+q.lecture+'_'+q.qnum,q.question,q.options,q.answer,q.note,q.exam,t(q.lecture),'bn',{g:q.verified?0:1}))}
for(const q of load('english-literature-master').APP_DATA.questions)add('english-literature-master',q.id,q.q,q.options,q.answer,'',q.source,'Literature '+q.period,'en');
for(const l of load('bcs-english-command')['json#app-data'])for(const k of['tsw','bcs','practice'])for(const q of l.questions[k]||[]){const t=(q.stem.match(/\(([^()]*(?:BCS|বিসিএস|Bank|ব্যাংক)[^()]*)\)\s*$/)||[])[1];add('bcs-english-command',q.id,t?q.stem.replace(/\s*\([^()]*\)\s*$/,''):q.stem,q.options,q.answer,'',q.year_tag||t||'',l.title,'en',{g:q.verified?0:1})}
{const d=load('english-lang-lit-study-app').APP_DATA;for(const q of d.questions)add('english-lang-lit-study-app',q.id,q.question,q.options,q.answer,'','',d.topics.find(t=>t.id===q.topicId)?.title,'en',{g:q.guessed?1:0})}
for(const q of load('budget-2026-27').MCQ_DATA)add('budget-2026-27',q.id,q.q,q.opts,q.ans,q.exp,'','বাজেট অর্থনীতি','gk');
{const d=load('bangladesh-affairs-study-app')['json#app-data'],t={};d.lectures.forEach(l=>l.topics.forEach(x=>t[x.id]=l.title+' '+x.title));
 for(const q of[...d.mcqs,...d.pyqs,...d.practice])add('bangladesh-affairs-study-app','Q_'+q.id,q.q,q.options,q.answer??q.aiAnswer,q.aiNote,q.year,t[q.topicId],'gk',{g:q.hasAnswerKey?0:1})}
{const d=load('international-affairs-study-app').b64,t=l=>'আন্তর্জাতিক '+(d.lectures.find(x=>x.id===l)?.title||'');
 d.mcqs.forEach((q,i)=>add('international-affairs-study-app','mcq'+i,q.question,q.options,q.answer,'','',t(q.lecture),'gk',{g:q.answerSource==='pdf'?0:1}));d.pyq.forEach((q,i)=>add('international-affairs-study-app','pyq'+i,q.question,q.options,q.answer,'',q.exam,t(q.lecture),'gk'))}
{const d=load('math-mental-ability-study-system');for(const q of d.MCQS)add('math-mental-ability-study-system',q.id,q.q,q.opts,q.ans,q.sol,q.year,(d.LECTURES.find(l=>l.id===q.lec)?.title||'')+' '+q.topic,'ma')}
{const d=load('computer-ict-study-system').DB_B64;d.mcqs.forEach((q,i)=>add('computer-ict-study-system',q.id||'mcq_'+i,q.question,q.options,q.answer,'','','কম্পিউটার ICT '+(d.lectures.find(l=>l.id===q.lecture)?.title||''),'gk'));(d.pyq||[]).forEach((q,i)=>add('computer-ict-study-system',q.id||'pyq_'+(q.lecture||'x')+'_'+(q.qnum||i),q.question,q.options,q.answer,'',q.exam,'কম্পিউটার ICT','gk'))}
for(const l of load('ethics-values-governance-46th-bcs').b64.lectures)for(const q of l.mcq)add('ethics-values-governance-46th-bcs',l.id+'-'+q[0],q[1],q[2],q[3],'','','নৈতিকতা মূল্যবোধ সুশাসন '+l.topic,'gk');
for(const l of load('general-science-46th-bcs').b64.lectures)for(const[k,a]of[['mcq',l.mcq],['pyq',l.pyq]])for(const q of a||[])add('general-science-46th-bcs',l.id+':'+k+':'+q[0],q[1],q[2],q[3],'',k==='pyq'?q[4]:'',l.topic,'gk');
for(const l of load('geography-study-app').b64.lectures)for(const q of l.realQuestions||[])add('geography-study-app',q.id,q.q,q.options,q.correct,q.flag,/বিসিএস/.test(q.source)?q.source:'',l.title,'gk');
for(const q of load('senior-officer-study')['json#data-questions'].questions)add('senior-officer-study',q.id,q.q,q.options,q.answer,q.explain,'সিনিয়র অফিসার (ব্যাংক)',q.topic,{english:'en',bangla:'bn',math:'ma',mathematics:'ma',banking:'gk',finance:'gk',computer:'gk',ict:'gk'}[q.section]||'');
for(const s of load('mod-ad-study')['json#data-questions'].sets)for(const q of s.questions)add('mod-ad-study',q.id,q.q,q.o,q.a,q.e,/প্রকৃত|বাংলাদেশ ব্যাংক/.test(s.title)?s.title.replace(/ — প্রকৃত প্রশ্ন/,''):'',q.s+' '+q.t,/English|ইংরেজি/.test(q.s)?'en':/বাংলা (ব্যা|সা|ভা)|^বাংলা$/.test(q.s)?'bn':/গণিত|Math|মানসিক/.test(q.s)?'ma':'gk');
for(const q of load('petrobangla-am-study')['json#data-pb'].questions)add('petrobangla-am-study',q.id,q.q,q.options,q.answer,q.explain,/ACTUAL/.test(q.label||'')?q.src:'',q.section,{english:'en',bangla:'bn',math:'ma',analytical:'ma'}[q.section]||'');
console.log('collected',all.length,'skipped (no options)',skip);
// ---- books: questions and chapter vocabulary ----
const SV={bn:[1],en:[2],ma:[3],gk:[4],'':[1,2,3,4]};const chaps=[],book=[];
const idx=JSON.parse(fs.readFileSync(path.join(ROOT,'content/index.json'),'utf8'));
for(const v of idx.vols)for(const p of v.parts)for(const c of p.ch){const d=JSON.parse(fs.readFileSync(path.join(ROOT,'content/v'+c.id+'.json').replace(/\\/g,'/'),'utf8'));
 for(const q of d.q)book.push({q,ch:c.id,v:v.v});if(v.v<5)chaps.push({id:c.id,v:v.v,title:c.t,secs:c.sec.map(s=>({id:s.id,t:s.t,w:!!s.w})),d})}
// ---- duplicates: exact stem+options, then near-identical stems sharing the option set ----
const okey=o=>o.map(norm).filter(Boolean).sort().join('|');const byStem=new Map(),byOpt=new Map(),groups=[];
const grams=s=>{const n=norm(s),r=new Set();for(let i=0;i<n.length-2;i++)r.add(n.slice(i,i+3));return r};const sim=(a,b)=>{let k=0;for(const x of a)if(b.has(x))k++;return k/Math.max(1,a.size+b.size-k)};
// norm() forgives spelling and LaTeX, so it also forgets minus signs and decimal points: never trust it alone to say which option is right.
const strict=s=>plain(s).normalize('NFC').replace(/[০-৯]/g,c=>BN.indexOf(c)).replace(/[−–]/g,'-').replace(/\\(?:left|right|text|,|;|quad)/g,'').toLowerCase().replace(/[\s'"‘’“”।{}$\\]/g,'');
// the place, in the shared option list, of the option a tool marks right (-1: not there)
const place=(x,q)=>{const t=q.o[q.a];if(q.o.length===x.o.length&&q.o.every((v,i)=>norm(v)===norm(x.o[i])))return q.a;const h=x.o.map((v,i)=>i).filter(i=>strict(x.o[i])===strict(t));if(h.length===1)return h[0];const l=x.o.map((v,i)=>i).filter(i=>norm(x.o[i])===norm(t));if(l.length===1)return l[0];if(l.length)return -1;const m=x.o.map((v,i)=>[lev(norm(v),norm(t)),i]).sort((a,b)=>a[0]-b[0]);return /\d/.test(norm(t))||norm(t).length<5||m[0][0]>2||m[1]&&m[1][0]<=m[0][0]+1?-1:m[0][1]};
const lev=(a,b)=>{const d=[...Array(b.length+1).keys()];for(let i=1;i<=a.length;i++){let p=d[0];d[0]=i;for(let j=1;j<=b.length;j++){const t=d[j];d[j]=Math.min(d[j]+1,d[j-1]+1,p+(a[i-1]===b[j-1]?0:1));p=t}}return d[b.length]};
// two stems that swap one thing for another ('river' for 'Dhaka', 12 for 15) are two questions however alike they look
const bare=s=>plain(s).normalize('NFC').replace(/[০-৯]/g,c=>BN.indexOf(c)).replace(/[−–]/g,'-').replace(/[(\[][^)\]]*(?:BCS|বিসিএস|ব্যাংক|Bank|পরীক্ষা)[^)\]]*[)\]]/gi,' ').replace(/\\[a-z]+/gi,' ').toLowerCase();
const nums=s=>(bare(s).match(/\d+(?:\.\d+)?/g)||[]).sort().join(),neg=s=>(bare(s).match(/(?:^|[\s=(,+*/])-\s*[\da-z(]/g)||[]).length;
const swapped=(a,b)=>{const T=s=>[...new Set(bare(s).match(/[\p{L}\p{M}\p{N}]+/gu)||[])],A=T(a),B=T(b),near=(x,l)=>l.some(y=>x===y||(Math.min(x.length,y.length)>3&&(x.startsWith(y)||y.startsWith(x)||lev(x,y)<=(Math.max(x.length,y.length)>5?2:1))));return A.some(x=>!near(x,B))&&B.some(x=>!near(x,A))};
const same=(a,b)=>nums(a)===nums(b)&&neg(a)===neg(b);
function find(s,o,g){const k=norm(s),ok=okey(o);for(const x of byStem.get(k)||[]){const A=new Set(ok.split('|'));const B=x.ok.split('|');if(B.filter(y=>A.has(y)).length>=Math.min(2,B.length)&&same(s,x.s))return x}
 for(const x of byOpt.get(ok)||[])if(sim(g,x.g)>=.55&&same(s,x.s)&&!swapped(s,x.s))return x;return null}
function put(x){const k=norm(x.s);(byStem.get(k)||byStem.set(k,[]).get(k)).push(x);(byOpt.get(x.ok)||byOpt.set(x.ok,[]).get(x.ok)).push(x);groups.push(x)}
for(const b of book)if(b.q.o.length>1){const o=b.q.o.map(plain);const g=grams(b.q.s);if(!find(b.q.s,o,g))put({book:b,s:b.q.s,o,ok:okey(o),g,a:Array.isArray(b.q.a)?b.q.a[0]:b.q.a??-1,src:[]})}
const conflicts=[];for(const q of all){const g=grams(q.s);let x=find(q.s,q.o,g);if(!x){x={s:q.s,o:q.o,ok:okey(q.o),g,src:[]};put(x)}x.src.push(q)}
// ---- which chapter: TF-IDF of the question + its old topic label against chapter text and already placed book questions ----
const df=new Map(),docs=[];for(const c of chaps){const tf=new Map();const feed=(t,k)=>{for(const w of words(t))tf.set(w,(tf.get(w)||0)+k)};feed(c.title,30);for(const s of c.d.sec){feed(s.t,12);feed(s.html,1)}for(const q of c.d.q){feed(q.s,1);feed(q.o.join(' '),1)}docs.push({c,tf});for(const w of tf.keys())df.set(w,(df.get(w)||0)+1)}
for(const d of docs){let n=0;d.w=new Map();for(const[w,t]of d.tf){const x=(1+Math.log(t))*Math.log((docs.length+1)/df.get(w));d.w.set(w,x);n+=x*x}d.n=Math.sqrt(n)}
const secdocs=new Map();function section(c,ws){if(!secdocs.has(c.id)){secdocs.set(c.id,c.d.sec.filter(s=>!/পুনরাবৃত্ত|প্রশ্নব্যাংক|Repeat bank|অনুশীলন|Practice/i.test(s.t)).map(s=>{const m=new Map();for(const w of words(s.t+' '+s.t+' '+s.t+' '+s.html))m.set(w,(m.get(w)||0)+1);return{id:s.id,m}}))}
 let b='',bs=0;for(const s of secdocs.get(c.id)){let k=0;for(const w of ws)if(s.m.has(w))k+=Math.log((docs.length+1)/(df.get(w)||1)+1)*(1+Math.log(s.m.get(w)));k/=Math.sqrt(s.m.size+20);if(k>bs){bs=k;b=s.id}}return b}
const ETH=/নৈতিক|মূল্যবোধ|সুশাসন/;const INT=/^আন্তর্জাতিক/;
const RULES=[[/^Literature|literature|Period|সাহিত্যিক/i,'en','2/09-literature'],[ETH,'gk','4/14-noitikota'],[/কম্পিউটার|ICT|Computer|তথ্য প্রযুক্তি|আইসিটি/i,'gk','4/13-ict'],[/বাজেট/,'gk','4/03-bd-orthoniti'],[/সংবিধান/,'gk','4/02-songbidhan'],[/^Banking|ব্যাংকিং|Finance/i,'gk','4/15-banking']];
function classify(x){const ws=[];for(const q of x.src){ws.push(...words(q.s),...words(q.o.join(' ')),...words(q.w).slice(0,40),...words(q.topic),...words(q.topic))}const topic=x.src.map(q=>q.topic).join(' '),sj=x.src.find(q=>q.subj)?.subj||'';
 let c=null;for(const[r,s,id]of RULES)if((sj===s||!sj)&&x.src.some(q=>r.test(q.topic)))c=chaps.find(k=>k.id===id);
 if(!c){let bs=-1;for(const d of docs){if(!SV[sj].includes(d.c.v))continue;if(/likhito|rochona|bhabsom|potro|essay|argument|letters|translation|comprehension|porishishto/.test(d.c.id))continue;let k=0;for(const w of ws){const y=d.w.get(w);if(y)k+=y*Math.log((docs.length+1)/df.get(w)+.01)}k/=d.n;if(INT.test(topic)&&/bd-/.test(d.c.id))k*=.6;if(k>bs){bs=k;c=d.c}}}
 return{c,sec:section(c,ws)}}
// how often each tool's key disagrees with the verified book key (spelling variants do not count)
const rate={};for(const x of groups)if(x.book&&x.a>=0)for(const q of x.src)if(q.a!=null){const t=rate[q.m]??={n:0,bad:0};t.n++;if(place(x,q)!==x.a&&lev(norm(q.o[q.a]),norm(x.o[x.a]))>2)t.bad++}
const LOW=new Set(Object.keys(rate).filter(m=>rate[m].bad>=3&&rate[m].bad/rate[m].n>=.07));console.log('answers marked "verify" when nothing else confirms them:',[...LOW]);
const out={},alias={},stat={};let dupBook=0,dupTools=0,noKey=0,guess=0,disp=0;const id=x=>'L'+crypto.createHash('sha1').update(norm(x.s)+'|'+x.ok).digest('hex').slice(0,9);const usedIds=new Set();
const EX=[['BCS',/বিসিএস|BCS|\dth|তম/i],['BB',/বাংলাদেশ ব্যাংক|Bangladesh Bank/i],['NSI',/এনএসআই|NSI/],['PETRO',/পেট্রো|Petro|গ্যাস|Gas/i],['SR',/সাব-?রেজি/],['IBA',/আইবিএ|IBA/],['BANK',/(?<!বাংলাদেশ )ব্যাংক|(?<!Bangladesh )Bank|সিনিয়র অফিসার/i],['OTHER',/প্রতিরক্ষা|পিএসসি|DGFI/]];
// two old tools disagree on these spellings; checked, one is right
const SURE=[['কোন বানানটি শুদ্ধ?','মরীচিকা'],['কোনটি শুদ্ধ?','উপর্যুক্ত']];
for(const x of groups){if(!x.src.length)continue;const votes=new Map();for(const q of x.src)if(q.a!=null){const i=place(x,q),t=i<0?'?'+norm(q.o[q.a]):i;const w=(q.g?.5:1)*(LOW.has(q.m)?.7:1);votes.set(t,(votes.get(t)||0)+w)}const rank=[...votes].sort((a,b)=>b[1]-a[1]);
 for(const q of x.src){const s=stat[q.m]??={n:0,inBook:0,shared:0,unique:0};s.n++;if(x.book)s.inBook++;else if(new Set(x.src.map(k=>k.m)).size>1)s.shared++;else s.unique++}
 if(x.book){dupBook+=x.src.length;const qid=x.book.q.id;for(const q of x.src)(alias[q.m]??={})[q.r]=qid;if(x.a>=0)for(const q of x.src)if(q.a!=null&&place(x,q)!==x.a&&norm(q.o[q.a])!==norm(x.o[x.a]))conflicts.push({type:'book-vs-tool',tool:q.m,ref:q.r,ch:x.book.ch,s:plain(x.s).slice(0,160),book:plain(x.o[x.a]),toolKey:q.o[q.a],tag:q.e});continue}
 dupTools+=x.src.length-1;let qid=id(x);while(usedIds.has(qid))qid+='x';usedIds.add(qid);for(const q of x.src)(alias[q.m]??={})[q.r]=qid;
 const o={id:qid,s:nl(x.s),o:x.o.map(esc)};const {c,sec}=classify(x);o.sec=sec;
 if(rank.length){const k=rank.find(r=>typeof r[0]==='number');if(k)o.a=k[0];else{noKey++;o.u=3}}else{noKey++;o.u=3}
 const sure=SURE.find(k=>k[0]===x.s&&x.o.includes(k[1]));if(sure){o.a=x.o.indexOf(sure[1]);rank.length=1}
 if(rank.length>1){o.u=2;disp++;conflicts.push({type:'tools-disagree',ch:c.id,id:qid,s:x.s.slice(0,160),keys:x.src.filter(q=>q.a!=null).map(q=>[q.m,q.o[q.a]]),tag:x.src.map(q=>q.e).filter(Boolean)[0]||''})}else if(rank.length&&x.src.filter(q=>q.a!=null).every(q=>q.g||LOW.has(q.m))&&new Set(x.src.map(q=>q.m)).size===1){o.u=1;guess++}
 const w=x.src.map(q=>q.w).filter(Boolean).sort((a,b)=>b.length-a.length)[0];if(w)o.w=nl(w);const e=[...new Set(x.src.map(q=>String(q.e).trim()).filter(Boolean))];if(e.length){o.e=esc(e[0]);const t=e.join(' ');const k=EX.filter(([k,r])=>r.test(t)).map(k=>k[0]);if(k.length)o.x=k}
 if(x.src.some(q=>q.fig))o.fig=1;o.m=[...new Set(x.src.map(q=>q.m))];(out[c.id]??=[]).push(o)}
// ---- short question-answer cards of the old tools ----
const cards={},cardOut=(m,f,b,topic,subj)=>{f=String(f||'').trim();b=(Array.isArray(b)?b.join('\n'):String(b||'')).trim();if(!f||!b||norm(f)===norm(b))return;const{c,sec}=classify({src:[{s:f,o:[b.slice(0,200)],w:'',topic,subj}]});const id='K'+crypto.createHash('sha1').update(norm(f)+'|'+norm(b)).digest('hex').slice(0,8);const l=cards[c.id]??=[];if(!l.some(k=>k.id===id))l.push({id,f:nl(f),b:nl(b),sec,m})};
{const d=load('bangla-sahitya-study-app').b64;for(const q of d.qas)cardOut('bangla-sahitya-study-app',q.question,q.answer,d.lectures.find(l=>l.id===q.lecture)?.title,'bn')}
{const d=load('international-affairs-study-app').b64;for(const q of d.qas)cardOut('international-affairs-study-app',q.question,q.answer,'আন্তর্জাতিক '+d.lectures.find(l=>l.id===q.lecture)?.title,'gk')}
for(const q of load('computer-ict-study-system').DB_B64.qas)cardOut('computer-ict-study-system',q.question,q.answer,'কম্পিউটার ICT','gk');
{const d=load('english-lang-lit-study-app').APP_DATA;for(const q of d.flashcards)cardOut('english-lang-lit-study-app',q.front,q.back,d.topics.find(t=>t.id===q.topicId)?.title,'en')}
for(const l of load('geography-study-app').b64.lectures)for(const q of l.facts||[])cardOut('geography-study-app',q.prompt,q.answer,l.title+' '+(q.topic||''),'gk');
for(const q of load('lal-neel-dipaboli').CONTENT.flashcards)cardOut('lal-neel-dipaboli',q.front,q.back,'বাংলা সাহিত্য প্রাচীন মধ্যযুগ আধুনিক','bn');
for(const q of load('budget-2026-27').FLASH_DATA)cardOut('budget-2026-27',q.f,q.b,'বাজেট','gk');
const was=(()=>{try{return JSON.parse(fs.readFileSync(path.join(OUT,'alias.json')))}catch(_){return{}}})();
fs.rmSync(OUT,{recursive:true,force:true});const bi={};for(const[c,qs]of Object.entries(out)){const f=path.join(OUT,c+'.json');fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,JSON.stringify(qs));bi[c]={n:qs.length,pyq:qs.filter(q=>q.x).length}}
for(const[c,l]of Object.entries(cards)){fs.mkdirSync(path.dirname(path.join(OUT,c)),{recursive:true});fs.writeFileSync(path.join(OUT,c+'.cards.json'),JSON.stringify(l));(bi[c]??={n:0,pyq:0}).c=l.length}
fs.writeFileSync(path.join(OUT,'index.json'),JSON.stringify(bi));fs.writeFileSync(path.join(OUT,'alias.json'),JSON.stringify(alias));
fs.writeFileSync(path.join(__dirname,'report.json'),JSON.stringify({collected:all.length,skipped:skip,inBooks:dupBook,duplicatesBetweenTools:dupTools,added:Object.values(out).flat().length,noKey,guessedKey:guess,disputedKey:disp,tools:stat,errorRate:rate,cards:Object.values(cards).flat().length,chapters:bi,conflicts},null,1));
console.log({inBooks:dupBook,dupTools,added:Object.values(out).flat().length,noKey,guess,disp,cards:Object.values(cards).flat().length,bookConflicts:conflicts.filter(c=>c.type=='book-vs-tool').length});
// question or card id -> chapter (questions without a key are left out), so revision can find an item without loading every chapter
{const IXF=path.join(OUT,'..','index.json'),ix=JSON.parse(fs.readFileSync(IXF)),map={};
for(const v of ix.vols)for(const p of v.parts)for(const c of p.ch){const rd=f=>{try{return JSON.parse(fs.readFileSync(f))}catch(_){return null}};
 const d=rd(path.join(OUT,'..','v'+c.id+'.json')),k=rd(path.join(OUT,'..','v'+c.id+'.cards.json'))||[],b=rd(path.join(OUT,c.id+'.json'))||[],bc=rd(path.join(OUT,c.id+'.cards.json'))||[];
 map[c.id]=[d.q.map(q=>q.id).join(' '),b.filter(q=>q.u!==3).map(q=>q.id).join(' '),[...k,...bc].map(q=>q.id).join(' ')]}
fs.writeFileSync(path.join(OUT,'..','qindex.json'),JSON.stringify(map));
// a bank question that the books now contain: its saved answers follow it to the book's copy
const live=new Set(Object.values(map).flatMap(m=>(m[0]+' '+m[1]).split(' '))),mv=ix.moved||{},bank=new Set(Object.values(out).flat().map(q=>q.id));
for(const m in was)for(const r in was[m]){const a=was[m][r],b=alias[m]?.[r];if(a!==b&&!live.has(a)&&!bank.has(a))mv[a]=b||''}
for(const a in mv){if(live.has(a)||bank.has(a))delete mv[a];else{let t=mv[a]||(live.has(a.replace(/-\d+$/,''))?a.replace(/-\d+$/,''):'');for(let n=0;n<9&&t&&t in mv;n++)t=mv[t];mv[a]=t}}
ix.moved=mv;fs.writeFileSync(IXF,JSON.stringify(ix));console.log('moved ids',mv)}

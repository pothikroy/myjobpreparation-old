/* CONTENT_INVENTORY.md from the catalog and tools/legacy/report.json. Run after build_bank.cjs. */
const fs=require('fs'),path=require('path'),vm=require('vm'),R=path.join(__dirname,'..','..'),J=f=>JSON.parse(fs.readFileSync(path.join(R,f),'utf8'));
const b={window:{}};vm.runInNewContext(fs.readFileSync(path.join(R,'study-catalog.js'),'utf8'),b);const cat=b.window.STUDY_CATALOG,r=J('tools/legacy/report.json'),ix=J('content/index.json'),bank=J('content/bank/index.json');
const why={'exam-simulator':'৪৪–৫০তম বিসিএসের পূর্ণ সেট, নিজস্ব টাইমার ও ইতিহাস। প্রশ্নগুলো লাইব্রেরিতেও আছে।','vocab-mastery-bcs':'শব্দভান্ডারের নিজস্ব রিভিশন ধাপ; বইয়ে এত শব্দ নেই।','budget-2026-27':'বাজেটের বিস্তারিত ড্যাশবোর্ড; বইয়ে সারাংশ আছে।','bangladesh-constitution-master':'অনুচ্ছেদ ধরে সংবিধান; বইয়ে শুধু পরীক্ষার অংশ।','math-short-technique':'শর্টকাট কৌশলের আলাদা সংগ্রহ।','prelim-master-tracker':'ব্যক্তিগত প্রস্তুতির হিসাব।','written-syllabus-intelligence':'লিখিত সিলেবাস ও নিজের অগ্রগতি।','word-smart-vocabulary':'IBA ও ব্যাংকের জন্য Word Smart শব্দ।','khairul-advanced-math':'ব্যাংক গণিতের বিস্তারিত সমাধান।','gre-big-book':'২৭টি পূর্ণ GRE টেস্ট; বইয়ে নেই।','senior-officer-study':'সিনিয়র অফিসার সমাধান ও টেস্ট; চাবিসহ প্রশ্ন লাইব্রেরিতেও আছে।','mod-ad-study':'MoD এডির নিজস্ব গাইড ও মক টেস্ট।','petrobangla-am-study':'পেট্রোবাংলা এএম গাইড ও মক টেস্ট।','bcs50-eligibility':'৫০তম বিসিএসের যোগ্যতা যাচাই; সময় পেরিয়ে গেছে।'};
const act={hub:'নতুন',tool:'রাখা',archive:'মেশানো',course:'আলাদা'},n=x=>x==null?'–':x.toLocaleString('en-US');
const rows=cat.filter(m=>m.role!=='hub').map(m=>{const t=r.tools[m.id]||{},e=r.errorRate[m.id];return`| ${m.bn} | \`${m.id}\` | ${m.subject} | ${n(t.n)} | ${n(t.inBook)} | ${n(t.unique)} | ${e?`${e.bad}/${e.n}`:'–'} | ${m.id==='bcs50-eligibility'?'আর্কাইভ':act[m.role]} | ${why[m.id]||(m.role==='archive'?'প্রশ্ন ও ফ্ল্যাশকার্ড লাইব্রেরির অধ্যায়ে গেছে; পুরোনো পাতা, নোট ও রেকর্ড আগের ঠিকানায় আছে।':'পরীক্ষার প্রস্তুতির বাইরে; মূল লাইব্রেরি থেকে সরিয়ে ছোট লিংকে।')} |`});
const q=ix.vols.reduce((a,v)=>a+v.parts.reduce((x,p)=>x+p.ch.reduce((y,c)=>y+c.nq,0),0),0),c=k=>cat.filter(m=>m.role===k).length;
fs.writeFileSync(path.join(R,'CONTENT_INVENTORY.md'),`# Content inventory

What the site held before the five-book library, and where each part is now. Written by \`node tools/legacy/inventory.cjs\`; do not edit by hand.

## Decision

The five books cannot replace the repository completely. They cover every syllabus line, but the older tools hold ${n(r.added)} questions that are not in the books, and some tools do a job a book cannot do (GRE tests, trackers, vocabulary drills). So the books are the backbone, the unique questions sit under the matching chapter, and only tools with their own job stay on the shelf.

- Books: ${ix.vols.length} volumes, ${ix.vols.reduce((a,v)=>a+v.parts.reduce((x,p)=>x+p.ch.length,0),0)} chapters, ${n(q)} questions.
- Older tools: ${n(r.collected)} questions read. ${n(r.inBooks)} were already in the books, ${n(r.duplicatesBetweenTools)} repeated between tools, ${n(r.added)} added to the library's question bank.
- Flashcards carried over: ${n(r.cards)}.
- Kept as tools: ${c('tool')}. Merged: ${cat.filter(m=>m.mergedInto).length}. TFP coursework moved to a small separate link: ${c('course')}. Archived: ${cat.filter(m=>m.role==='archive'&&!m.mergedInto).length}.

## Removed

Nothing. No file, question or saved record was deleted. Merged tools still open at their old addresses, on the "Earlier apps" shelf.

What moved is questions and flashcards. The merged tools' own notes and tables were not copied; the book chapters cover the same subjects, and the old pages can still be read.

## Answer keys

- ${n(r.noKey)} questions have no answer in any tool. They are shown without marking and never used in a test.
- ${n(r.disputedKey)} have tools disagreeing with each other, and ${n(r.guessedKey)} come from tools with a higher error rate. Both are marked "মিলিয়ে নিন" and are left out of custom tests.
- "Wrong keys" below counts the questions a tool shares with the books where its key differs from the book's (${r.conflicts.filter(c=>c.type==='book-vs-tool').length} conflicts in all, listed in \`tools/legacy/report.json\`).

## Tool by tool

| Tool | Module ID | Subject | Questions | Also in books | Only here | Wrong keys / compared | Now | Why |
|---|---|---|---:|---:|---:|---:|---|---|
${rows.join('\n')}
`);console.log('CONTENT_INVENTORY.md',rows.length,'tools');
console.log('content version',require('../books/rev.cjs').stamp());

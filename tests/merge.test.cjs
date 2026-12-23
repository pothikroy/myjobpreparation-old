const test=require('node:test'),assert=require('node:assert/strict');const {merge}=require('../progress-merge.js');
const J=JSON.stringify,rec=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[k,J(v)])),un=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[k,JSON.parse(v)]));
test('answers given on two devices are both kept',()=>{
 const base=rec({jp_lib_rows:{a:[1,1,1,5,4,1,0]}}),mine=rec({jp_lib_rows:{a:[1,1,1,5,4,1,0],b:[1,0,1,8,7,0,0]}}),theirs=rec({jp_lib_rows:{a:[2,2,2,9,6,1,0],c:[1,1,1,7,6,1,0]}});
 assert.deepEqual(un(merge(mine,base,theirs)).jp_lib_rows,{a:[2,2,2,9,6,1,0],b:[1,0,1,8,7,0,0],c:[1,1,1,7,6,1,0]})});
test('the later answer wins when one question was answered on both, and a bookmark survives',()=>{
 const m=un(merge(rec({jp_lib_rows:{a:[3,1,1,9,8,0,0]}}),{},rec({jp_lib_rows:{a:[2,2,2,9,6,1,1]}}))).jp_lib_rows.a;assert.deepEqual(m,[3,2,1,9,8,0,1])});
test('a note deleted here stays deleted; without a shared copy nothing is dropped',()=>{
 const n={x:{t:'এক',d:1},y:{t:'দুই',d:2}},base=rec({jp_lib_notes:n});
 assert.deepEqual(un(merge(rec({jp_lib_notes:{y:n.y}}),base,rec({jp_lib_notes:{...n,z:{t:'তিন',d:3}}}))).jp_lib_notes,{y:n.y,z:{t:'তিন',d:3}});
 assert.deepEqual(un(merge(rec({jp_lib_notes:{y:n.y}}),null,base)).jp_lib_notes,n)});
test('finished tests are joined in order, study minutes take the larger count, a running exam is never mixed',()=>{
 const t=at=>({id:'bcs1',at});assert.deepEqual(un(merge(rec({jp_lib_tests:[t(1),t(3)]}),rec({jp_lib_tests:[t(1)]}),rec({jp_lib_tests:[t(1),t(2)]}))).jp_lib_tests.map(x=>x.at),[1,2,3]);
 const h=un(merge(rec({studyHub_v1:{goal:30,days:{d1:{a:50}}}}),{},rec({studyHub_v1:{goal:30,days:{d1:{a:20,b:5},d0:{a:1}}}}))).studyHub_v1;assert.deepEqual(un(merge(rec({studyHub_v1:{goal:30,examDate:''}}),{},rec({studyHub_v1:{goal:20,examDate:'2027-01-01'}}))).studyHub_v1,{goal:20,examDate:'2027-01-01'});assert.deepEqual(h.days,{d1:{a:50,b:5},d0:{a:1}});
 assert.equal(un(merge(rec({jp_lib_run:{id:'mine'}}),{},rec({jp_lib_run:{id:'theirs',x:1}}))).jp_lib_run.id,'mine')});
test('a key only one side has is kept, damaged text never throws',()=>{
 assert.deepEqual(merge({a:'1'},{}, {b:'2'}),{b:'2',a:'1'});assert.equal(merge({jp_lib_rows:'{bad'},{}, {jp_lib_rows:'{}'}).jp_lib_rows,'{bad')});

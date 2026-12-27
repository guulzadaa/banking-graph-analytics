const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const {stripTypeScriptTypes}=require('node:module');
const code=fs.readFileSync(process.argv[2] || require('node:path').resolve(__dirname,'../../prototype/app.ts'),'utf8').replace(/^\uFEFF/,'').replace(/^export \{\};\s*/,'');
class Element{}
class HTMLInputElement extends Element{}
class HTMLSelectElement extends Element{}
class HTMLFormElement extends Element{constructor(data){super();this.data=data;this.dataset={form:data.form}}reportValidity(){return true}}
const listeners={};
const app={innerHTML:'',addEventListener:(type,fn)=>listeners[type]=fn};
const toast={textContent:'',classList:{add(){},remove(){}}};
const context={console,assert,Element,HTMLInputElement,HTMLSelectElement,HTMLFormElement,FormData:class {constructor(f){this.f=f}get(k){return this.f.data[k]}},document:{getElementById:id=>id==='app'?app:toast},location:{hash:''},window:{clearTimeout(){},setTimeout(){return 1},addEventListener(){},scrollTo(){}},confirm:()=>true,appMock:app,listeners};
let testCode=`
let pass=0,fail=0;
function test(name,fn){try{fn();console.log('PASS '+name);pass++}catch(e){console.log('FAIL '+name+' '+e.message);fail++}}
function action(name,value=''){const element=new Element();element.closest=()=>({dataset:{action:name,value}});listeners.click({target:element})}
function submit(form,data){listeners.submit({preventDefault(){},target:new HTMLFormElement({form,...data})})}
test('all 15 routes render',()=>{for (const page of Object.keys(titles)){location.hash='#'+page;render();assert.ok(appMock.innerHTML.length>100,page)}});
test('initial sample totals',()=>{assert.equal(totals(filteredRows()).income,48000000);assert.equal(totals(filteredRows()).expenses,15500000);assert.equal(totals(filteredRows()).net,32500000);assert.equal(filteredRows().length,8)});
test('duplicate decision changes total',()=>{action('separate');assert.equal(totals(filteredRows()).expenses,17300000);action('merge');assert.equal(totals(filteredRows()).expenses,15500000)});
test('transfer toggle changes gross totals',()=>{action('reject');assert.equal(totals(filteredRows()).income,53000000);assert.equal(totals(filteredRows()).expenses,20500000);action('confirm');assert.equal(totals(filteredRows()).income,48000000)});
test('sample import is idempotent',()=>{action('sample');action('sample');assert.equal(transactions.length,8);action('merge');action('confirm')});
test('period filter',()=>{state.period='half';assert.equal(filteredRows().length,6);resetFilters()});
test('manual create',()=>{submit('transaction',{amount:'123.45',name:'Test',account:'cash',date:'2026-10-20',type:'expense',category:'Other'});assert.equal(transactions.length,9);assert.equal(totals(filteredRows()).expenses,15512345)});
test('manual edit',()=>{let t=transactions.find(item=>item.name==='Test');state.editId=t.id;submit('transaction',{amount:'200.00',name:'Test',account:'cash',date:'2026-10-20',type:'expense',category:'Other'});assert.equal(transactions.length,9);assert.equal(totals(filteredRows()).expenses,15520000)});
test('manual delete',()=>{let t=transactions.find(item=>item.name==='Test');action('delete',t.id);assert.equal(transactions.length,8)});
test('chat calculation & evidence',()=>{location.hash='#chat';ask('groceries');assert.match(state.answer.text,/30,000 KZT/);action('evidence');assert.equal(state.category,'Groceries');assert.equal(state.type,'expense');resetFilters()});
test('graph supporting rows',()=>{state.connection='market';assert.match(graphPage(),/30,000 KZT/);assert.match(graphPage(),/Fresh Market/)});
test('USD account isolated by currency',()=>{submit('account',{name:'USD test',currency:'USD'});let a=accounts[accounts.length-1];submit('transaction',{amount:'25',name:'Dollar test',account:a.id,date:'2026-10-20',type:'income',category:'Income'});assert.equal(state.currency,'USD');assert.equal(totals(filteredRows()).income,2500);resetFilters();assert.equal(totals(filteredRows()).income,48000000)});
console.log(pass+' passed, '+fail+' failed (mock DOM; not browser E2E)');
`;
vm.runInNewContext(stripTypeScriptTypes(code+'\n'+testCode),context);


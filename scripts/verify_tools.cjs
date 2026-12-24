const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const data=JSON.parse(fs.readFileSync('tools.json','utf8'));
const sharedStore=new Map();
function setup(slug, store=sharedStore, blocked=false){
 const html=fs.readFileSync(slug+'.html','utf8');
 const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
 function node(dataset={}){return {dataset,hidden:true,checked:false,textContent:'',attrs:{},events:{},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this.events[k]=f},closest(){return this.label??this}}}
 const ids=new Map(['storage-note','theme-toggle','update-count','progress'].map(id=>[id,node()]));
 const updates=data[slug].updates.map(u=>node({kind:u.kind}));
 const filters=['all','major','navigation','fix'].map(filter=>node({filter}));
 const boxes=data[slug].lessons.map(l=>{const box=node({lesson:l.id});box.label=node();return box;});
 const filterGroup=node(),root={dataset:{}};
 const doc={documentElement:root,body:{dataset:{tool:slug}},getElementById:id=>ids.get(id)??null,
 querySelector:()=>filterGroup,querySelectorAll:q=>q==='[data-kind]'?updates:q==='[data-filter]'?filters:boxes};
 const context={document:doc,window:{addEventListener(){}},location:{hash:''},matchMedia:()=>({matches:false}),localStorage:{
 getItem:key=>{if(blocked)throw Error('blocked');return store.get(key)??null},
 setItem:(key,value)=>{if(blocked)throw Error('blocked');store.set(key,value)}
 }};
 vm.runInNewContext(script,context);
 return {ids,updates,filters,boxes,root,store};
}
for(const slug of Object.keys(data)){
 const t=setup(slug);
 assert.equal(t.updates.filter(u=>!u.hidden).length,data[slug].updates.length);
 for(const filter of t.filters){
  filter.events.click();
  const kind=filter.dataset.filter;
  assert.equal(t.updates.filter(u=>!u.hidden).length,data[slug].updates.filter(u=>kind==='all'||u.kind===kind).length);
  assert.equal(filter.attrs['aria-pressed'],'true');
 }
 t.boxes[0].checked=true;t.boxes[0].events.change();
 assert.ok(t.ids.get('progress').textContent.startsWith('1 van '));
 assert.equal(setup(slug).boxes[0].checked,true);
 t.boxes[0].checked=false;t.boxes[0].events.change();
 assert.equal(setup(slug).boxes[0].checked,false);
 const nextTheme=t.root.dataset.theme==='dark'?'light':'dark';
 t.ids.get('theme-toggle').events.click();
 assert.equal(t.root.dataset.theme,nextTheme);
 assert.equal(setup(slug).root.dataset.theme,nextTheme);
 const corrupt=setup(slug,new Map([['reader-course-'+slug+'-v1','{"bad":1}']]));
 assert.equal(corrupt.boxes.filter(b=>b.checked).length,0);
 const denied=setup(slug,new Map(),true);
 denied.boxes[0].checked=true;denied.boxes[0].events.change();
 assert.match(denied.ids.get('storage-note').textContent,/zolang deze pagina open is/);
 assert.ok(denied.ids.get('progress').textContent.startsWith('1 van '));
}
const isolated=new Map([['reader-course-readwise-v1','["bewust-lezen"]']]);
assert.equal(setup('readwise',isolated).boxes[0].checked,true);
assert.equal(setup('drafts',isolated).boxes[0].checked,false);
console.log('Passed: filters on all tool pages, progress save/remove, corrupt and blocked storage, shared theme and isolated course progress.');

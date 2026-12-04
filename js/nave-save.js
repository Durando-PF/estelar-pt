/* Estelar — Nave: the ship's own save (never any game's save).
   Key estelar_ship_pt_v1 (+ '_dev' with ?dev). Any format change needs a version bump, a migration and a test.
   v1: {v:1, put:{'<room id>.<spot 0-5>':'<thing id>'}, t}: fixed spots.
   v2: {v:2, items:[{id, room, thing, x, y}], t: last change (ms)}: things anywhere; x, y = the thing's middle, in % of the
       room's box. id is unique, so two open tabs can be combined. old: v1 entries with no known spot, kept as they were.
   v3: v2 + crew:{<crew id>:{name, head}}: what the player changed (name, head; content/nave.js CREW / HEADS); empty = as
       they start. v1 / v2 become v3 with crew {}.
   An older save is copied first, then rewritten at the first change. Room / thing ids this version doesn't know stay in the
   save (they are just not drawn). A save that can't be read or is newer is copied, kept, and never overwritten (readonly).
   The progress export file carries it as `ship` (js/save.js ignores it). → window.EstelarShip */
(function(){
'use strict';
const KEY='estelar_ship_pt_v1'+(window.ESTELAR_DEV?'_dev':''),CURRENT=3,KEEP=2;
const obj=o=>!!o&&typeof o==='object'&&!Array.isArray(o);
const fresh=()=>({v:CURRENT,items:[],crew:{},t:0});
const parse=raw=>{try{return JSON.parse(raw)}catch(e){return null}};
// where v1's spots were (% of the room's box); frozen, only for old saves
const FIVE=[[17,28],[50,28],[83,28],[33,72],[67,72]];
const SPOTS1={garden:[[20,24],[50,30],[80,24],[20,74],[50,68],[80,74]],bedroom:FIVE,free1:FIVE};
const okItem=q=>obj(q)&&['id','room','thing'].every(k=>typeof q[k]==='string')&&Number.isFinite(q.x)&&Number.isFinite(q.y);
const okCrew=c=>obj(c)&&Object.values(c).every(m=>obj(m)&&(m.name===undefined||typeof m.name==='string')&&(m.head===undefined||typeof m.head==='string'));
// a parsed save of any known version → v3, or null when it can't be read (or is newer)
function upgrade(s){
  if(!obj(s))return null;
  if(s.v===3)return Array.isArray(s.items)&&s.items.every(okItem)&&okCrew(s.crew)?s:null;
  const two=upTo2(s);
  return two?{...two,v:3,crew:{}}:null;
}
function upTo2(s){
  if(s.v===1){
    if(!obj(s.put)||!Object.values(s.put).every(x=>typeof x==='string'))return null;
    const n={v:2,items:[],t:+s.t||0},old={};
    for(const k in s.put){
      const i=k.lastIndexOf('.'),room=k.slice(0,i),p=SPOTS1[room]&&SPOTS1[room][+k.slice(i+1)];
      if(p)n.items.push({id:k,room,thing:s.put[k],x:p[0],y:p[1]});else old[k]=s.put[k];
    }
    if(Object.keys(old).length)n.old=old;
    return n;
  }
  return s.v===2&&Array.isArray(s.items)&&s.items.every(okItem)?s:null;
}
// a copy under KEY_backup_<ms>; the newest KEEP are kept. true when written.
function backup(st,raw){
  const pre=KEY+'_backup_',old=[];
  try{
    for(let i=0;i<st.length;i++){const k=st.key(i);if(k&&k.startsWith(pre))old.push(k)}
    if(old.some(k=>st.getItem(k)===raw))return true; // already kept
    old.sort((a,b)=>+a.slice(pre.length)-+b.slice(pre.length)).slice(0,Math.max(0,old.length-KEEP+1)).forEach(k=>st.removeItem(k));
    st.setItem(pre+Date.now(),raw);return true;
  }catch(e){return false}
}
// {state, readonly, notice}
function load(st){
  let raw=null;
  try{raw=st.getItem(KEY)}catch(e){return {state:fresh(),readonly:true,notice:'This browser is not saving. Changes will be lost.'}}
  if(raw==null)return {state:fresh(),readonly:false,notice:null};
  const s=parse(raw),up=upgrade(s);
  if(up)return {state:up,readonly:false,notice:null,raw:up===s?null:raw}; // raw: an old version, copied before it is rewritten
  backup(st,raw);
  return {state:fresh(),readonly:true,notice:obj(s)&&s.v>CURRENT?'Your ship was saved by a newer version. It is safe. Changes here are not saved.':'Your ship could not be read. It is kept safe. Changes here are not saved.'};
}
// Two tabs: read the stored ship again and change only this thing. Returns the new state, or null when it couldn't be saved.
function change(st,f){
  const r=load(st);if(r.readonly)return null;
  if(r.raw&&!backup(st,r.raw))return null;
  const s=r.state;f(s);s.t=Date.now();
  try{st.setItem(KEY,JSON.stringify(s));return s}catch(e){return null}
}
// add a thing, or move the one with this id
const place=(st,item)=>change(st,s=>{const i=s.items.findIndex(q=>q.id===item.id);if(i<0)s.items.push({...item});else s.items[i]={...s.items[i],...item}});
const remove=(st,id)=>change(st,s=>{s.items=s.items.filter(q=>q.id!==id)});
// a crew member's new name and / or head: crew(st, 'davi', {name:'Bia'})
const crew=(st,id,look)=>change(st,s=>{s.crew[id]={...s.crew[id],...look}});
// for the export file: the stored ship (current format), or null
function forExport(st){try{return upgrade(parse(st.getItem(KEY)))}catch(e){return null}}
// from an import file: the newer ship wins; the present one is copied first. 'none' | 'kept' | 'taken' | 'failed'
function fromImport(st,text){
  const o=parse(text),n=obj(o)?upgrade(o.ship):null;if(!n)return 'none';
  const r=load(st);if(r.readonly)return 'kept';
  if((+n.t||0)<=(+r.state.t||0))return 'kept';
  try{const raw=st.getItem(KEY);if(raw!=null&&!backup(st,raw))return 'failed';st.setItem(KEY,JSON.stringify(n));return 'taken'}catch(e){return 'failed'}
}
window.EstelarShip={KEY,CURRENT,load,place,remove,crew,forExport,fromImport};
})();

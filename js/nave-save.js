/* Estelar — Nave: the ship's own save (never any game's save).
   Key estelar_ship_pt_v1 (+ '_dev' with ?dev). Format v1: {v:1, put:{'<room id>.<spot index>':'<thing id>'}, t: last change (ms)}.
   Room / thing ids this version doesn't know stay in the save (they are just not drawn). Any format change needs a version
   bump, a migration and a test. A save that can't be read or is newer is copied, kept, and never overwritten (readonly).
   The progress export file carries it as `ship` (js/save.js ignores it). → window.EstelarShip */
(function(){
'use strict';
const KEY='estelar_ship_pt_v1'+(window.ESTELAR_DEV?'_dev':''),CURRENT=1,KEEP=2;
const obj=o=>!!o&&typeof o==='object'&&!Array.isArray(o);
const fresh=()=>({v:CURRENT,put:{},t:0});
const valid=s=>obj(s)&&s.v===CURRENT&&obj(s.put)&&Object.values(s.put).every(x=>typeof x==='string');
const parse=raw=>{try{return JSON.parse(raw)}catch(e){return null}};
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
  const s=parse(raw);
  if(valid(s))return {state:s,readonly:false,notice:null};
  backup(st,raw);
  return {state:fresh(),readonly:true,notice:obj(s)&&s.v>CURRENT?'Your ship was saved by a newer version. It is safe. Changes here are not saved.':'Your ship could not be read. It is kept safe. Changes here are not saved.'};
}
// Two tabs: read the stored ship again and change only this spot. Returns the new state, or null when it couldn't be saved.
function place(st,spot,thing){
  const r=load(st);if(r.readonly)return null;
  const s=r.state;if(thing)s.put[spot]=thing;else delete s.put[spot];
  s.t=Date.now();
  try{st.setItem(KEY,JSON.stringify(s));return s}catch(e){return null}
}
// for the export file: the stored ship, or null
function forExport(st){try{const s=parse(st.getItem(KEY));return valid(s)?s:null}catch(e){return null}}
// from an import file: the newer ship wins; the present one is copied first. 'none' | 'kept' | 'taken' | 'failed'
function fromImport(st,text){
  const o=parse(text),n=obj(o)?o.ship:null;if(!valid(n))return 'none';
  const r=load(st);if(r.readonly)return 'kept';
  if((+n.t||0)<=(+r.state.t||0))return 'kept';
  try{const raw=st.getItem(KEY);if(raw!=null&&!backup(st,raw))return 'failed';st.setItem(KEY,JSON.stringify(n));return 'taken'}catch(e){return 'failed'}
}
window.EstelarShip={KEY,CURRENT,load,place,forExport,fromImport};
})();

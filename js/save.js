/* Estelar: Português — versioned save data.
   One profile in localStorage under KEY. Every format change bumps CURRENT and adds
   a step to MIGRATIONS (from version n to n+1). Saves are never wiped: anything that
   can't be read or is from a newer version is copied to a backup key first.

   Save format v2 (adds to v1):
     log     [] bounded list of attempt events (see LOG_FIELDS below)
     events  {aim, timeout, skip, action} counters of non-language events
     modes   {} per-mode data (shooter:{} for now)
     player  {} player progression (filled in a later milestone)
     meta    {created, migrations:[...]}
   Log entry: {t: ms timestamp, m: mode, f: form, k: item key, qt: 'comp'|'instr',
               mod: 'text'|'audio'|'both', r: 'ok'|'language'|'action'|'aim'|'timeout'|'skip',
               rt: seconds, ch: chosen word or null} */
(function(){
'use strict';
const KEY='estelar_pt_v1';      // key kept from v1 so old saves are found
const CURRENT=2;
const LOG_MAX=3000;

function fresh(defSettings){
  return {v:CURRENT,settings:{...defSettings},forms:{},conf:{},time:0,answered:0,correct:0,rtSum:0,rtN:0,
    daily:{},highs:[],unlocked:1,custom:['essa','nessa','dessa'],
    log:[],events:{aim:0,timeout:0,skip:0,action:0},modes:{shooter:{}},player:{},
    meta:{created:Date.now(),migrations:[]}};
}

const MIGRATIONS={
  // v1 -> v2: keep everything, add log/events/modes/player/meta.
  1:s=>{
    s.log=[];s.events={aim:0,timeout:0,skip:0,action:0};s.modes={shooter:{}};s.player={};
    s.meta={created:null,migrations:[]};
    s.v=2;return s;
  }
};

function migrate(s){
  while(s.v<CURRENT){
    const step=MIGRATIONS[s.v];
    if(!step)throw new Error('no migration from v'+s.v);
    const from=s.v;s=step(s);
    (s.meta.migrations||(s.meta.migrations=[])).push(from+'->'+s.v+'@'+new Date().toISOString());
  }
  return s;
}

// Fill any field missing from a (migrated) save with its default, without overwriting data.
function complete(s,defSettings){
  const f=fresh(defSettings);
  for(const k in f)if(s[k]===undefined)s[k]=f[k];
  s.settings={...defSettings,...s.settings};
  s.events={...f.events,...s.events};
  return s;
}

function backup(storage,label,raw){
  const k=KEY+'_backup_'+label+'_'+Date.now();
  try{storage.setItem(k,raw);return k}catch(e){return null}
}

// Returns {state, notice}. notice is null or a short English message for the player.
function load(storage,defSettings){
  let raw=null;
  try{raw=storage.getItem(KEY)}catch(e){return {state:fresh(defSettings),notice:'Browser storage is unavailable; progress will not be saved.'}}
  if(raw==null)return {state:fresh(defSettings),notice:null};
  let s;
  try{s=JSON.parse(raw)}catch(e){s=null}
  if(!s||typeof s!=='object'||typeof s.v!=='number'){
    const k=backup(storage,'unreadable',raw);
    return {state:fresh(defSettings),notice:'Saved progress could not be read. A copy was kept'+(k?' ('+k+')':'')+'.'};
  }
  if(s.v>CURRENT){
    const k=backup(storage,'v'+s.v,raw);
    return {state:fresh(defSettings),notice:'Saved progress is from a newer version of the game. A copy was kept'+(k?' ('+k+')':'')+'.'};
  }
  let migrated=false;
  if(s.v<CURRENT){
    backup(storage,'v'+s.v,raw);   // keep the original before migrating
    try{s=migrate(s);migrated=true}catch(e){
      return {state:fresh(defSettings),notice:'Saved progress could not be upgraded. A copy was kept.'};
    }
  }
  return {state:complete(s,defSettings),notice:null,migrated};
}

function pushLog(s,entry){
  s.log.push(entry);
  if(s.log.length>LOG_MAX)s.log.splice(0,s.log.length-LOG_MAX);
}

window.EstelarSave={KEY,CURRENT,LOG_MAX,fresh,migrate,load,pushLog};
})();

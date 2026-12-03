/* Estelar: Português — versioned save data.
   One profile in localStorage under KEY. Every format change bumps CURRENT and adds
   a step to MIGRATIONS (from version n to n+1). Saves are never wiped: anything that
   can't be read or is from a newer version is copied to a backup key first.

   Save format v2 (adds to v1):
     log     [] bounded list of attempt events (see LOG_FIELDS below)
     events  {aim, timeout, skip, action, destroy, verb} counters of events (verb: K1, right Carga object, wrong verb)
     modes   {} per-mode data (shooter:{} for now)
     player  {} player progression (filled in a later milestone)
     meta    {created, migrations:[...]}; optional, added without a version bump: touchHinted, missTips, lastExport (ms), ouvirTold
   Save format v3 (adds to v2):
     trail   {steps:{[stepId]:{stars 0-3, best % first-try, plays, last ms}}}  (stepId from content/trail.js)
     player  {xp}  player progression; rank is derived from xp (content/trail.js RANKS)
   Save format v4 (adds to v3):
     forms[k].m  spaced-repetition memory for each word / form {ivl, due, streak, lapses, last, relearn}
                 (js/memory.js). v3 -> v4 seeds it from the old box / accuracy, so known items start a
                 few days out and shaky ones are due now.
   Log entry: {t: ms timestamp, m: mode, f: form, k: item key, qt: 'comp'|'instr',
               mod: 'text'|'audio'|'both', r: 'ok'|'variant'|'language'|'action'|'aim'|'timeout'|'skip',
               rt: seconds, ch: chosen word or null, s: trail step id (optional, v3)}
   Unidade 0 (objects, no format change): m:'objects', f:'v:<word>', qt:'obj' or 'write' (mod 'typed'|'tiles'),
   r:'destroy' = the right bubble was shot (not a Portuguese error; S.events.destroy counts them).
   r:'variant' = este <-> esse swapped (E12, 2026-11-29): right for the run, no memory change, ch = the word chosen. */
(function(){
'use strict';
// key kept from v1 so old saves are found. Direction 'en' (js/direction.js) has its own save under its own key,
// so the Portuguese save is never read or written while playing English.
// ?dev (developer mode) plays a separate test save: estelar_pt_v1_dev / estelar_en_v1_dev.
const KEY=(window.ESTELAR_DIR==='en'?'estelar_en_v1':'estelar_pt_v1')+(window.ESTELAR_DEV?'_dev':'');
const CURRENT=4;
const LOG_MAX=3000;

function fresh(defSettings){
  return {v:CURRENT,settings:{...defSettings},forms:{},conf:{},time:0,answered:0,correct:0,rtSum:0,rtN:0,
    daily:{},highs:[],unlocked:1,custom:['essa','nessa','dessa'],
    log:[],events:{aim:0,timeout:0,skip:0,action:0,destroy:0},modes:{shooter:{}},player:{xp:0},trail:{steps:{}},
    meta:{created:Date.now(),migrations:[]}};
}

const MIGRATIONS={
  // v1 -> v2: keep everything, add log/events/modes/player/meta.
  1:s=>{
    s.log=[];s.events={aim:0,timeout:0,skip:0,action:0};s.modes={shooter:{}};s.player={};
    s.meta={created:null,migrations:[]};
    s.v=2;return s;
  },
  // v2 -> v3: keep everything, add trail progress and XP. Past work counts:
  // 5 XP per first-try correct answer already given.
  2:s=>{
    s.trail={steps:{}};
    const p=(s.player&&typeof s.player==='object')?s.player:{};
    if(typeof p.xp!=='number')p.xp=Math.max(0,Math.round((+s.correct||0)*5));
    s.player=p;
    s.v=3;return s;
  },
  // v3 -> v4: keep everything, give every practised word / form a starting memory.
  3:s=>{
    const M=window.EstelarMemory,t=Date.now();
    if(!M)throw new Error('js/memory.js missing');
    for(const k in (s.forms||{})){const r=s.forms[k];if(r&&typeof r==='object'&&!r.m){const m=M.seed(r,t);if(m)r.m=m}}
    s.v=4;return s;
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
  if(!s.player||typeof s.player!=='object')s.player={xp:0};
  if(typeof s.player.xp!=='number')s.player.xp=0;
  if(!s.trail||typeof s.trail!=='object')s.trail={steps:{}};
  if(!s.trail.steps||typeof s.trail.steps!=='object')s.trail.steps={};
  return s;
}

// A full copy under KEY_backup_<label>_<ms>. Returns its key, or null when it couldn't be written (storage full).
// Only the newest BACKUP_KEEP copies per label are kept (each is a whole save; Safari gives a site ~5 MB): the older
// ones of that label are removed first, so a full storage still has room for the new copy. (AUDIT_2026-12-02 A2)
const BACKUP_KEEP=2;
function backupKeys(storage,label){
  const pre=KEY+'_backup_'+label+'_',out=[];
  try{for(let i=0;i<storage.length;i++){const k=storage.key(i);if(k&&k.startsWith(pre)&&/^\d+$/.test(k.slice(pre.length)))out.push(k)}}catch(e){}
  return out.sort((a,b)=>+a.slice(pre.length)-+b.slice(pre.length)); // oldest first
}
function backup(storage,label,raw){
  const k=KEY+'_backup_'+label+'_'+Date.now();
  const old=backupKeys(storage,label);
  for(const o of old.slice(0,Math.max(0,old.length-(BACKUP_KEEP-1))))try{storage.removeItem(o)}catch(e){}
  try{storage.setItem(k,raw);return k}catch(e){return null}
}

// Turn a parsed save object into a current-version state. Returns {state} or {error:'unreadable'|'newer'|'upgrade'}.
function upgrade(s,defSettings){
  if(!s||typeof s!=='object'||typeof s.v!=='number')return {error:'unreadable'};
  if(s.v>CURRENT)return {error:'newer'};
  let migrated=false;
  if(s.v<CURRENT){try{s=migrate(s);migrated=true}catch(e){return {error:'upgrade'}}}
  return {state:complete(s,defSettings),migrated};
}

// Export file: {app, format, exported, save}. Import accepts that, or a bare save object.
const APP='estelar-pt';
// dir (L6): the course the save belongs to ('pt' | 'en'); files without one are pt (made before L6).
const DIR=window.ESTELAR_DIR||'pt';
// ship: the Nave save (js/nave-save.js), an optional extra part; readers of the progress ignore it.
function exportText(s,ship){return JSON.stringify({app:APP,format:1,dir:DIR,exported:new Date().toISOString(),save:s,...(ship?{ship}:{})})}
function parseImport(text,defSettings){
  let o;try{o=JSON.parse(text)}catch(e){return {error:'unreadable'}}
  if(o&&typeof o==='object'&&o.app===APP&&o.save){if((o.dir||'pt')!==DIR)return {error:'otherdir',dir:o.dir||'pt'};o=o.save}
  else if(!(o&&typeof o==='object'&&typeof o.v==='number'&&o.forms))return {error:'unreadable'};
  return upgrade(o,defSettings);
}

// Returns {state, notice, migrated, readonly}. notice is null or a short English message for the player.
// readonly (AUDIT_2026-12-02 A3): the stored save was refused (unreadable, from a newer version, or its upgrade
// failed). It stays untouched under KEY (a backup copy is kept too): the game plays on a fresh profile but must not
// save it over the player's real progress. Import or Apagar progresso end it.
function load(storage,defSettings){
  let raw=null;
  try{raw=storage.getItem(KEY)}catch(e){return {state:fresh(defSettings),notice:'Browser storage is unavailable; progress will not be saved.'}}
  if(raw==null)return {state:fresh(defSettings),notice:null};
  let s;
  try{s=JSON.parse(raw)}catch(e){s=null}
  if(!s||typeof s!=='object'||typeof s.v!=='number'){
    const k=backup(storage,'unreadable',raw);
    return {state:fresh(defSettings),notice:'Saved progress could not be read. A copy was kept'+(k?' ('+k+')':'')+'.',readonly:true};
  }
  if(s.v>CURRENT){
    const k=backup(storage,'v'+s.v,raw);
    return {state:fresh(defSettings),notice:'Saved progress is from a newer version of the game. A copy was kept'+(k?' ('+k+')':'')+'.',readonly:true};
  }
  let migrated=false;
  if(s.v<CURRENT){
    backup(storage,'v'+s.v,raw);   // keep the original before migrating
    try{s=migrate(s);migrated=true}catch(e){
      return {state:fresh(defSettings),notice:'Saved progress could not be upgraded. A copy was kept.',readonly:true};
    }
  }
  return {state:complete(s,defSettings),notice:null,migrated};
}

function pushLog(s,entry){
  s.log.push(entry);
  if(s.log.length>LOG_MAX)s.log.splice(0,s.log.length-LOG_MAX);
}

window.EstelarSave={KEY,CURRENT,LOG_MAX,BACKUP_KEEP,backupKeys,fresh,migrate,load,pushLog,backup:(st,label,raw)=>backup(st,label,raw),exportText,parseImport};
})();

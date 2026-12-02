/* Estelar: Português — game script, part: STORAGE (load / save / per-form stats) and LEARNER (boxes, weights, pickForm, record, unlocking).
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= STORAGE ================= */
// Versioning, migration and backups live in js/save.js (window.EstelarSave).
const SV=window.EstelarSave,SKEY=SV.KEY;
const DEF_SETTINGS={mode:'both',voice:'',rec:1,rate:0.9,readFull:1,adv:'space',gs:1,timed:'off',mix:0.4,len:20,sfx:0.7,music:0.3,quality:'high',touch:'drag'};
const freshState=()=>SV.fresh(DEF_SETTINGS);
const LOADED=(()=>{try{return SV.load(localStorage,DEF_SETTINGS)}catch(e){return SV.load({getItem(){throw e}},DEF_SETTINGS)}})();
let S=LOADED.state;
const ST=S.settings;
let lastSave=0,saveFailTold=false;
// A3 (AUDIT_2026-12-02): the stored save was refused (unreadable / newer version / upgrade failed). It stays as it is:
// this session plays on a fresh profile and saves nothing over it (said once). Import or Apagar progresso end it.
let saveRO=!!LOADED.readonly,saveROTold=false;
const RO_MSG='Progresso não salvo: o progresso guardado neste navegador é de outra versão do jogo ou não pôde ser lido, e fica intacto. Atualize a página, ou importe um backup (Painel).';
// a failed write (storage full or blocked) never stops play, but the player hears about it once per page session
function save(){if(saveRO){if(!saveROTold){saveROTold=true;toast(RO_MSG)}lastSave=now();return}try{localStorage.setItem(SKEY,JSON.stringify(S))}catch(e){if(!saveFailTold){saveFailTold=true;toast('Progresso não salvo neste navegador (armazenamento cheio ou bloqueado). Use Exportar progresso para guardar uma cópia.')}}lastSave=now()}
const fs=f=>S.forms[f]||(S.forms[f]={att:0,cor:0,box:0,hist:[],rtSum:0,rtN:0});
const recentAcc=(r,n)=>{const h=r.hist.slice(-n);return h.length?h.reduce((a,b)=>a+b,0)/h.length:0};
const isMastered=f=>{const r=fs(f);return r.box>=4&&r.att>=8&&recentAcc(r,8)>=0.85};
const dayRec=()=>{const k=today();return S.daily[k]||(S.daily[k]={q:0,c:0,t:0})};

/* ================= LEARNER ================= */
const ready=f=>{const r=fs(f);return r.box>=3&&r.att>=5};
function activeForms(level){ // forms of the level, introduced batch by batch
  const L=LEVELS[level-1];if(level===8)return ALLFORMS.slice();
  const out=[];
  for(const b of L.batches){out.push(...b);if(!b.every(f=>fs(f).box>=2))break}
  return out;
}
function campaignPool(){
  const u=S.unlocked;if(u>=8)return ALLFORMS.slice();
  let out=[];for(let n=1;n<u;n++)out.push(...levelForms(n));
  out.push(...activeForms(u));return out;
}
function checkUnlock(){
  // new batch inside current level
  if(S.unlocked<8&&!GAPS){ // the level campaign is the pt engine's (Prática livre); engine 'gaps' plays only the trail
    const before=sess&&sess.mode==='campaign'?sess.lastActive:null;
    const L=S.unlocked;
    if(levelForms(L).every(ready)){
      S.unlocked++;
      toast('Nível '+S.unlocked+' desbloqueado: '+LEVELS[S.unlocked-1].name,'gold');sfx('unlock');
    } else if(sess&&sess.mode==='campaign'){
      const a=activeForms(L).length;
      if(before!=null&&a>before){toast('Novas estruturas: '+activeForms(L).slice(before).join(', '),'gold');sfx('unlock')}
      sess.lastActive=a;
    }
  }
}
function confCount(f){let n=0;for(const k in S.conf)if(k.startsWith(f+'>'))n+=S.conf[k];return n}
function weight(f){
  const r=fs(f);
  if(r.m&&r.m.ivl>0)return Math.max(0.05,(isMastered(f)?0.35:1+(5-r.box)*0.6)*MEM.factor(r.m,Date.now())); // in memory: due -> often, not due -> rarely
  if(isMastered(f))return 0.35;
  const wrongs=r.hist.slice(-5).filter(x=>!x).length;
  let w=1+(5-r.box)*1.2+wrongs*1.5+Math.min(2,confCount(f)/4);
  if(r.att===0)w+=2.5;
  return w;
}
/* Variety in a round (owner, 2026-12-01: "a whole round of get the car and get the house"). Weights alone let a
   missed word (box 0, recent wrongs: weight ~10) crowd out words already in memory (not due: ~0.05-0.35), and the
   retest queue added it again. So within one run: never the same item twice in a row; at most roundCap(n) times
   (a retest counts); in a step whose pool fits in the run every item comes at least once; weights choose among the rest. */
function roundCap(n,N){return n<=1?Infinity:Math.max(2,Math.ceil(N/n)+1)}
function pickForm(pool){
  const cnt=sess.cnt||(sess.cnt={}),N=sess.N||8,cap=roundCap(pool.length,N);
  const unseen=pool.filter(f=>!cnt[f]),left=N-sess.qi+1; // questions left, this one included
  const cover=sess.mode==='step'&&pool.length<=N&&unseen.length>0&&unseen.length>=left; // must cover now
  const ok=f=>(pool.length<2||f!==sess.lastF)&&(cnt[f]||0)<cap&&(!cover||!cnt[f]);
  const take=(f,avoid)=>{cnt[f]=(cnt[f]||0)+1;return avoid?{f,avoid}:{f}};
  // re-introduce a missed structure (different sentence) after a few questions, when the caps allow it
  for(let i=0;i<sess.retest.length;i++){const t=sess.retest[i];if(t.due<=sess.qi&&pool.includes(t.f)&&ok(t.f)){sess.retest.splice(i,1);return take(t.f,t.avoid)}}
  sess.retest=sess.retest.filter(t=>(cnt[t.f]||0)<cap); // a word at its cap isn't asked again this run
  let c=pool.filter(ok);
  if(sess.mode==='step'&&pool.length<=N){const u=c.filter(f=>!cnt[f]);if(u.length)c=u} // each word once first
  if(!c.length)c=pool.filter(f=>pool.length<2||f!==sess.lastF);
  if(!c.length)c=pool.slice();
  const ws=c.map(weight);
  let x=rnd()*ws.reduce((a,b)=>a+b,0);
  for(let i=0;i<c.length;i++){x-=ws[i];if(x<=0)return take(c[i])}
  return take(c[c.length-1]);
}
const MEM=window.EstelarMemory;
const memDue=f=>MEM.isDue(fs(f).m,Date.now());
function record(f,ok,rt,chosen,hinted){
  const r=fs(f),wasK=knownForm(f);
  r.m=MEM.review(r.m,ok,Date.now(),hinted); // spaced repetition: only Portuguese answers get here; a hinted right answer doesn't count
  r.att++;r.hist.push(ok?1:0);if(r.hist.length>20)r.hist.shift();
  r.rtSum+=rt;r.rtN++;
  if(ok){r.cor++;r.box=Math.min(5,r.box+1)}
  else{r.box=Math.max(0,r.box-2);if(chosen&&chosen!==f)S.conf[f+'>'+chosen]=(S.conf[f+'>'+chosen]||0)+1}
  S.answered++;S.correct+=ok?1:0;S.rtSum+=rt;S.rtN++;
  const d=dayRec();d.q++;d.c+=ok?1:0;
  if(!wasK&&knownForm(f)){toast('Dominado: '+cap(formLabel(f))+' ✓','gold')} // known = memory (N2), same as the Memória column
  checkUnlock();save();
}
/* K1: a Carga order's verb (grab = fly into it, shoot = ATIRAR) is its own memory item 'cmd:<act>', recorded once per
   order when the step tests verbs (q.verbs). It never touches the noun, the global totals or the daily count. */
const VERB_KEY=act=>'cmd:'+act;
function recordVerb(q,ok,rt){
  if(!q||!q.verbs||q.verbDone)return;q.verbDone=true;recordItem(VERB_KEY(q.act),ok,rt);
}
/* K2: a colour order's colour: its own item 'cor:<colour>' (pt: the masculine form; en: the English word), once. */
function recordColor(q,ok,rt){
  if(!q||!q.col||q.colDone)return;q.colDone=true;recordItem('cor:'+q.col,ok,rt);
}
function recordItem(key,ok,rt){
  const r=fs(key);
  r.m=MEM.review(r.m,ok,Date.now(),false); // the verb is never hinted (the hint is the noun's English)
  r.att++;r.hist.push(ok?1:0);if(r.hist.length>20)r.hist.shift();r.rtSum+=rt||0;r.rtN++;
  if(ok){r.cor++;r.box=Math.min(5,r.box+1)}else r.box=Math.max(0,r.box-2);
  save();
}

/* Estelar: Português — game script, part: TRAIL: units / steps, recommend, nextStep, stepPool, completeStep, ranks, per-run CFG() / MODE().
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= TRAIL ================= */
// Units and steps come from content/trail.js. Progress per step: S.trail.steps[id] = {stars,best,plays,last}.
const TRAILC=window.ESTELAR_CONTENT&&window.ESTELAR_CONTENT.trail;
if(!TRAILC){document.body.innerHTML='<p style="color:#fff;font:20px sans-serif;padding:40px">Could not load content/trail.js — keep the content folder next to index.html.</p>';throw new Error('trail content missing')}
const {STEP_TYPES,STARS,XP,RANKS}=TRAILC,RECO=TRAILC.RECOMMEND||{reviewDue:5};
const UNITS=TRAILC.UNITS.map((u,i)=>{
  const game=u.game||'shooter',num=u.num!=null?u.num:/^u\d+$/.test(u.id)?+u.id.slice(1):i+1,key=w=>game==='objects'?'v:'+w:w;
  const unit={id:u.id,i,n:i+1,num,game,look:u.look||null,cefr:u.cefr||null,title:u.title||'Unidade '+num,level:u.level,name:u.name||(u.level?LEVELS[u.level-1].name:u.id),
    forms:u.forms?u.forms.map(key):game==='objects'?u.steps.flatMap(st=>(st.forms||[]).map(key)):levelForms(u.level)};
  unit.steps=u.steps.map((st,j)=>{const T=STEP_TYPES[st.type];return {write:0,...T,...st,T,unit,j,forms:st.forms?st.forms.map(key):unit.forms.slice()}});
  return unit;
});
// Side stations (CS): a cargo unit with `side` sits beside that grammar unit on the Atirador trail.
// unit.host = the grammar unit it sits beside (or null); unit.sides = the side stations beside this unit.
UNITS.forEach(u=>{const sd=TRAILC.UNITS[u.i].side;u.host=sd&&UNITS.find(h=>h.id===sd&&!TRAILC.UNITS[h.i].side)||null;u.sides=[]});
UNITS.forEach(u=>{if(u.host)u.host.sides.push(u)});
// Worlds (W): the Atirador's grammar worlds from trail.js WORLDS, in picker order. world.units = its grammar units
// (UNITS order); unit.world = its world (a side station: its host's); unit.group = its group name in the world, or ''.
// A grammar unit no world lists (shouldn't happen: test_content checks) gets an extra world so it stays reachable.
const WORLDS=(TRAILC.WORLDS||[]).map((w,i)=>({id:w.id,i,name:w.name,line:w.line||'',soon:!!w.soon,cefr:w.cefr||'',
  units:(w.units||[]).map(id=>UNITS.find(u=>u.id===id&&!u.host)).filter(Boolean),groups:w.groups||[]}));
{const lost=UNITS.filter(u=>!u.host&&u.game==='shooter'&&!WORLDS.some(w=>w.units.includes(u)));
 if(lost.length||!WORLDS.length)WORLDS.push({id:'w-other',i:WORLDS.length,name:'Mais',line:'',soon:false,cefr:'',units:lost,groups:[]})}
WORLDS.forEach(w=>{w.units.sort((a,b)=>a.i-b.i);w.units.forEach(u=>{u.world=w;const g=w.groups.find(g=>g.units.includes(u.id));u.group=g?g.name:''})});
UNITS.forEach(u=>{if(u.host){u.world=u.host.world||null;u.group=u.host.group||''}else if(!u.world){u.world=null;u.group=''}});
// a world's level range from its units' badges ('A1–A2'), else its own cefr (a future world)
const LV=['A1','A2','B1','B2'];
WORLDS.forEach(w=>{const ls=w.units.map(u=>LV.indexOf(u.cefr)).filter(x=>x>=0);
  if(ls.length){const a=LV[Math.min(...ls)],b=LV[Math.max(...ls)];w.cefr=a===b?a:a+'–'+b}});
const worldOf=u=>u&&u.world||null;
const STEPS=UNITS.flatMap(u=>u.steps);
const STEP={};STEPS.forEach(st=>STEP[st.id]=st);
const srec=st=>S.trail.steps[st.id]||null;
const starsOf=st=>{const r=srec(st);return r?r.stars:0};
const stepDone=st=>{const r=srec(st);return !!(r&&r.plays>0)};
// Nothing is locked (H1): every unit and step is open. Pacing comes from recommend() and the level badges.
// A form is known when spaced-repetition memory says so: it survived at least one real review a day or more
// later (MEM.known). Memory is the one source of truth for "known" and "due"; the box only drives hint tiers
// and the campaign. Reads S.forms without adding entries.
const knownForm=f=>{const r=S.forms[f];return !!r&&MEM.known(r.m)};
const unitKnown=u=>u.forms.length>0&&u.forms.every(knownForm);
// The unit played most recently: the newest step answer in the log, or the newest finished step.
// game (optional): only that game's units (a game's map, H3a).
function lastUnit(game){
  let u=null,t=-1;const ok=id=>STEP[id]&&(!game||STEP[id].unit.game===game);
  for(const e of S.log||[])if(e&&e.s&&ok(e.s)&&e.t>t){t=e.t;u=STEP[e.s].unit}
  for(const id in S.trail.steps){const r=S.trail.steps[id];if(ok(id)&&r&&r.last>t){t=r.last;u=STEP[id].unit}}
  return u;
}
const gameUnits=game=>game?UNITS.filter(u=>u.game===game):UNITS;
// The step to play next: 2) the next unplayed step of the unit played most recently (a side station too);
// 2b) (overall only, CS3) a side turn: sideTurn(); 3) else the first step without a star in a unit that isn't all
// known, looking first at the units after the one played most recently (learning order), then wrapping round to
// earlier ones; else the step with the fewest stars. Overall, 3) walks the grammar units only (side stations come
// from 2b); a side station played last counts as its grammar unit.
// game (optional): the same rules within one game's units (a game's map, H3a; no side turn).
const MAIN_UNITS=UNITS.filter(u=>!u.host);
function nextStep(game){
  const US=game?gameUnits(game):MAIN_UNITS,SS=US.flatMap(u=>u.steps);
  const L=lastUnit(game),inL=L&&L.steps.find(st=>!stepDone(st));if(inL)return inL;
  if(!game){const s=sideTurn();if(s)return s}
  // after a side station, start from its own grammar unit (it may be unfinished); else from the unit after the last one
  const own=L&&US.includes(L),at=L&&(own?L:L.host),from=at?US.indexOf(at)+(own?1:0):0,order=US.slice(from).concat(US.slice(0,from));
  for(const u of order){if(unitKnown(u))continue;const st=u.steps.find(st=>starsOf(st)<1);if(st)return st}
  return SS.reduce((a,st)=>starsOf(st)<starsOf(a)?st:a,SS[0]);
}
// Side turn (CS3): after RECO.sideEvery grammar step runs since the last side-station (Carga) step run, the first side
// station beside a grammar unit at or before the furthest one played that has a step without a star (and isn't all
// known) gets its first unstarred step. Counted from the saved per-step times (each grammar step finished after the
// last Carga step counts once), so nothing new is saved. null = no side turn now.
function sideTurn(){
  const every=RECO.sideEvery||3,sides=UNITS.filter(u=>u.host);if(!sides.length)return null;
  let lastC=0,runs=0,far=-1;
  for(const u of sides)for(const st of u.steps){const r=srec(st);if(r&&r.last>lastC)lastC=r.last}
  MAIN_UNITS.forEach((u,i)=>{for(const st of u.steps){const r=srec(st);if(r&&r.plays){far=i;if(r.last>lastC)runs++}}});
  if(runs<every)return null;
  for(const s of sides){if(MAIN_UNITS.indexOf(s.host)>far||unitKnown(s))continue;const st=s.steps.find(st=>starsOf(st)<1);if(st)return st}
  return null;
}
// What Jogar starts: 1) Revisão de hoje when at least RECO.reviewDue items are due across both games (one Revisão
// is one game: the one with more due; a tie goes to the game played most recently), else nextStep().
// game (optional, a game's map): only that game: its Revisão when it alone has RECO.reviewDue due, else its next step.
function recommend(game){
  const n={objects:dueForms('objects').length,shooter:dueForms('shooter').length},L=lastUnit();
  if(game){const step=nextStep(game);return n[game]>=RECO.reviewDue?{kind:'review',game,n:n[game],step}:{kind:'step',step}}
  const g=n.objects!==n.shooter?(n.objects>n.shooter?'objects':'shooter'):(L?L.game:'objects');
  const step=nextStep();
  return n.objects+n.shooter>=RECO.reviewDue?{kind:'review',game:g,n:n[g],step}:{kind:'step',step};
}
const curStep=nextStep;
// The end screen's "Próximo" (B4, owner 2026-12-02: "Same world"): it walks the units the trail's ‹ › walk, never into
// another world. A grammar unit: its world's units (world order); a Carga side station: only itself (it is a stop
// beside one grammar unit; the next station sits beside another unit, maybe in another world); a unit in no world:
// its game's units. nextStepOf(st): the step after st there, or null at the end (the world's or the station's).
const runUnits=u=>{if(u.host)return [u];const w=worldOf(u);return w&&w.units.includes(u)?w.units:gameUnits(u.game)};
function nextStepOf(st){const SS=runUnits(st.unit).flatMap(u=>u.steps);return SS[SS.indexOf(st)+1]||null}
const starsFor=acc=>STARS.filter(t=>acc>=t).length;
function rankOf(xp){let i=0;while(i+1<RANKS.length&&xp>=RANKS[i+1].xp)i++;return {i,r:RANKS[i],next:RANKS[i+1]||null}}
function gainXP(n){
  if(!n)return;const before=rankOf(S.player.xp).i;S.player.xp+=n;if(sess)sess.xp=(sess.xp||0)+n;
  const R=rankOf(S.player.xp);if(R.i>before){toast('Nova patente: '+R.r.name+'!','gold');sfx('unlock')}
}
// earlier units' forms; w (optional): only units of that world (V: a verb Chefe never pulls nessa, u8 never pulls falo)
const unitForms=(n,game,w)=>UNITS.slice(0,n).filter(u=>u.game===game&&(!w||worldOf(u)===w)).flatMap(u=>u.forms).filter((f,i,a)=>a.indexOf(f)===i);
const weakScore=f=>{const r=fs(f);return recentAcc(r,10)*0.7+r.box/5*0.3-Math.min(0.3,confCount(f)/20)};
// The forms a step's run draws from (fixed for the run).
function stepPool(st){
  if(st.pool==='review'){
    const mine=st.unit.forms.slice().sort((a,b)=>weakScore(a)-weakScore(b));
    const out=mine.slice(0,2);
    unitForms(st.unit.n,st.unit.game,st.unit.game==='shooter'&&worldOf(st.unit)).filter(f=>!out.includes(f)&&(fs(f).att>0||mine.includes(f))).sort((a,b)=>weakScore(a)-weakScore(b)).forEach(f=>{if(out.length<6)out.push(f)});
    return out;
  }
  if(st.pool==='boss'){
    const own=st.forms.slice();
    const earlier=unitForms(st.unit.i,st.unit.game,st.unit.game==='shooter'&&worldOf(st.unit)).filter(f=>!own.includes(f)&&fs(f).att>0&&!knownForm(f)).sort((a,b)=>weakScore(a)-weakScore(b)).slice(0,3);
    return own.concat(earlier);
  }
  if(st.unit.game==='objects'&&st.type!=='aprender'){ // due words from earlier cargo units ride along
    const due=unitForms(st.unit.i,'objects').filter(f=>!st.forms.includes(f)&&memDue(f)).slice(0,4);
    return st.forms.concat(due);
  }
  return st.forms.slice();
}
// Record a finished step. Returns what changed (for the summary). Pure on S, so tests can call it.
function completeStep(st,correct,answered){
  const acc=answered?Math.round(correct/answered*100):0,stars=starsFor(acc);
  const r=S.trail.steps[st.id]||(S.trail.steps[st.id]={stars:0,best:0,plays:0,last:0});
  const newStars=Math.max(0,stars-r.stars);
  r.stars=Math.max(r.stars,stars);r.best=Math.max(r.best,acc);r.plays++;r.last=Date.now();
  gainXP(newStars*XP.star);
  save();
  return {acc,stars,newStars,best:r.stars,passed:!st.boss||stars>=1};
}
// Settings for this run only: never written to ST.
const CFG=()=>sess&&sess.cfg||null;
const MODE=()=>{const c=CFG();return c&&c.mode&&(G.state==='play'||G.state==='paused')?c.mode:ST.mode};

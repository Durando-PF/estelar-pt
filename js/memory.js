/* Estelar: Português — spaced repetition ("memory") for every word and grammar form.
   Pure functions on a small record m = {ivl, due, streak, lapses, last, relearn}:
     ivl     days until the next review (0 = still learning: new or just missed)
     due     ms timestamp when the item should come back (0 while learning)
     streak  right answers in a row
     lapses  times it was forgotten after reaching memory
     last    ms of the last Portuguese answer
     relearn interval to return to after relearning a lapsed item (days)
   Rules (spacing and testing effects): an item leaves "learning" after GRADUATE right answers in a row
   (first interval 1 day); a right answer when due multiplies the interval by GROWTH (more if it was
   overdue and still remembered); a right answer before it is due barely counts (no growth); a miss
   sends it back to learning and shortens its interval (it is not reset to zero).
   Only Portuguese answers reach review(): aim, bumps, destroyed bubbles and timeouts never do.
   A right answer given while a hint showed the answer (hinted) is not a test of memory: it changes nothing
   but `last` (no streak, no growth). A wrong answer counts the same, hinted or not.
   known(m): the item survived at least one real spaced review (interval over 1 day). This is the one
   rule for "known" everywhere (Jogar, Dominado toast, Painel, weak points). */
(function(){
'use strict';
const DAY=864e5,GRADUATE=2,GROWTH=2.5,LONG=21,MAXIVL=365,LAPSE_KEEP=0.3;
const blank=()=>({ivl:0,due:0,streak:0,lapses:0,last:0,relearn:0});
// is an item in memory due (or overdue) at time t?
const isDue=(m,t)=>!!(m&&m.ivl>0&&t>=m.due);
function review(m0,ok,t,hinted){
  const m={...blank(),...(m0||{})};
  if(ok&&hinted){m.last=t;return m}
  if(!ok){
    if(m.ivl>0){m.lapses++;m.relearn=Math.max(1,Math.round(m.ivl*LAPSE_KEEP*10)/10)}
    m.ivl=0;m.due=0;m.streak=0;m.last=t;return m;
  }
  m.streak++;
  if(m.ivl===0){ // learning: graduate after GRADUATE in a row
    if(m.streak>=GRADUATE){m.ivl=m.relearn||1;m.due=t+m.ivl*DAY;m.relearn=0}
  } else if(t>=m.due){ // a real review: the gap grows (an overdue item still remembered grows a bit more)
    const late=Math.max(0,(t-m.due)/DAY);
    m.ivl=Math.min(MAXIVL,Math.round((m.ivl+late*0.5)*GROWTH*10)/10);
    m.due=t+m.ivl*DAY;
  } // early review: no growth, keep the due date
  m.last=t;return m;
}
const known=m=>!!(m&&m.ivl>1);
// state for the dashboard: 'new' | 'learning' | 'memory' | 'long'
function state(m,att){if(!att)return 'new';if(!m||m.ivl===0)return 'learning';return m.ivl>=LONG?'long':'memory'}
// how much more often (or less) an item should appear now, relative to its normal weight
function factor(m,t){
  if(!m||m.ivl===0)return 1;           // learning: normal
  if(t>=m.due)return 1.5+Math.min(2,(t-m.due)/DAY/m.ivl); // due: preferred, more if long overdue
  return 0.12;                          // safely in memory: rarely
}
// A starting memory for items learned before this system existed (save v3 -> v4).
function seed(r,t){
  if(!r||!r.att)return null;
  const h=r.hist||[],recent=h.slice(-8),acc=recent.length?recent.reduce((a,b)=>a+b,0)/recent.length:0;
  if(r.box>=4&&r.att>=8&&acc>=0.85)return {...blank(),ivl:4,due:t+(1+r.att%4)*DAY,streak:2};
  if(r.box>=3)return {...blank(),ivl:1,due:t,streak:2};
  return {...blank(),streak:Math.min(1,r.box)};
}
window.EstelarMemory={DAY,GRADUATE,GROWTH,LONG,blank,review,isDue,known,state,factor,seed};
})();

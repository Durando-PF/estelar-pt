/* Estelar: Português — stutter probe (dev tool). Does nothing unless the address has ?perf
   (e.g. https://patrickcharlesflynn.com/estelar-pt/?perf), or the hidden switch is on (tap the Configurações
   title 5 times; the Home Screen app always opens without ?perf). The switch is a localStorage flag. Loaded before the game script so its wrappers
   are in place first; with ?perf it changes no gameplay, only measures:
   - every frame's gap, split into game script time (the requestAnimationFrame callback) and the rest
     (rendering, garbage collection, the browser);
   - what happened since the previous frame: saves (JSON.stringify + localStorage.setItem: ms, KB),
     speech (speechSynthesis.cancel / speak: ms), viewport resizes, canvas size changes, pointer moves,
     panel/toast DOM changes, answers recorded, particle count, game phase.
   Frames over 50 ms are kept (the worst 12 shown); "Copiar" copies a text report to paste to the developer. */
(function(){
'use strict';
const FLAG='estelar_perf';
let on=false;try{on=new URLSearchParams(location.search).has('perf')||localStorage.getItem(FLAG)==='1'}catch(e){}
// the hidden switch (index.html, Configurações title) calls this; it works with the probe off too
window.EstelarPerfSwitch=()=>{let was=false;try{was=localStorage.getItem(FLAG)==='1';if(was)localStorage.removeItem(FLAG);else localStorage.setItem(FLAG,'1')}catch(e){}return !was};
if(!on)return;
const now=()=>performance.now();
const cur={js:0,save:0,saveKB:0,saves:0,str:0,speak:0,cancel:0,resize:0,vv:0,ptr:0,dom:0,cw:0,scr:0,tstart:0};
let lastDown=-1e9,lastDownOn='-';
const zero=()=>{for(const k in cur)cur[k]=0};
const P={frames:0,over50:0,over100:0,worst:[],gaps:[],start:now()};
window.__perf=P;
// --- wrappers (only with ?perf) ---
const js=JSON.stringify;
JSON.stringify=function(){const t=now(),r=js.apply(this,arguments);cur.str+=now()-t;return r};
const si=Storage.prototype.setItem;
Storage.prototype.setItem=function(k,v){const t=now();try{return si.apply(this,arguments)}finally{cur.save+=now()-t;cur.saves++;cur.saveKB+=String(v).length/1024}};
if(window.speechSynthesis){
  const ss=window.speechSynthesis,sp=ss.speak.bind(ss),ca=ss.cancel.bind(ss);
  try{ss.speak=function(u){const t=now();try{return sp(u)}finally{cur.speak+=now()-t}};
      ss.cancel=function(){const t=now();try{return ca()}finally{cur.cancel+=now()-t}}}catch(e){}
}
const raf=window.requestAnimationFrame.bind(window);
window.requestAnimationFrame=function(cb){return raf(t=>{const s=now();try{cb(t)}finally{cur.js+=now()-s}})};
addEventListener('resize',()=>cur.resize++);
if(window.visualViewport)visualViewport.addEventListener('resize',()=>cur.vv++);
addEventListener('pointermove',()=>cur.ptr++,{passive:true,capture:true});
addEventListener('scroll',()=>cur.scr++,{passive:true,capture:true});
// where the finger came down: stage (steering layer), bar (page beside the stage), ui (panel, buttons), other
addEventListener('touchstart',e=>{cur.tstart++;lastDown=now();const t=e.target,id=t&&t.id;
  lastDownOn=id==='touch'?'stage':(t===document.body||t===document.documentElement)?'bar':t&&t.closest&&t.closest('button,#panel,#tbtns')?'ui':(id||(t&&t.tagName)||'-').toLowerCase()},{passive:true,capture:true});
// --- per frame ---
let last=0,lastCW=0,lastAns=null,ui=0;
function tick(t){
  raf(tick);
  const E=window.__estelar,G=E&&E.G,S=E&&E.save;
  const cv=document.getElementById('cv');if(cv&&cv.width!==lastCW){if(lastCW)cur.cw++;lastCW=cv.width}
  const ans=S?S.answered:null,dAns=lastAns==null||ans==null?0:ans-lastAns;lastAns=ans;
  if(last){
    const gap=t-last;P.frames++;
    if(P.gaps.length<20000)P.gaps.push(Math.round(gap*10)/10);
    if(gap>50){
      P.over50++;if(gap>100)P.over100++;
      const h={at:Math.round((t-P.start)/100)/10,gap:Math.round(gap),js:Math.round(cur.js),
        save:Math.round(cur.save+cur.str),saves:cur.saves,saveKB:Math.round(cur.saveKB),speak:Math.round(cur.speak+cur.cancel),
        vv:cur.vv+cur.resize,cw:cur.cw,ptr:cur.ptr,dom:cur.dom,ans:dAns,parts:G&&G.parts?G.parts.length:0,phase:G?G.phase:'-',
        scr:cur.scr,ts:cur.tstart,down:Math.round(t-gap-lastDown),on:lastDownOn,
        playing:document.documentElement.classList.contains('playing')};
      P.worst.push(h);P.worst.sort((a,b)=>b.gap-a.gap);if(P.worst.length>12)P.worst.length=12;
    }
  }
  last=t;zero();
  if(!box||t-ui>1000){ui=t;draw()}
}
raf(tick);
// --- overlay ---
let box=null,list=null;
function med(a){if(!a.length)return 0;const s=a.slice().sort((x,y)=>x-y);return s[Math.floor(s.length/2)]}
// toque = ms between the last finger-down and the start of the slow frame (where: stage / bar / ui)
function line(h){return `${h.gap}ms @${h.at}s · js ${h.js} · save ${h.save}${h.saves?' ('+h.saveKB+'KB)':''} · fala ${h.speak} · vp ${h.vv} · canvas ${h.cw} · dedo ${h.ptr} · dom ${h.dom} · resp ${h.ans} · part ${h.parts} · scroll ${h.scr} · toque ${h.down<60000?h.down+'ms '+h.on:'-'}${h.ts?' (novo)':''} · ${h.phase}${h.playing?'':' · sem modo jogo'}`}
function report(){
  const E=window.__estelar,S=E&&E.save;let kb=0;try{kb=Math.round((localStorage.getItem((window.EstelarSave||{}).KEY)||'').length/1024)}catch(e){}
  const st=!!(navigator.standalone||matchMedia('(display-mode: standalone)').matches||matchMedia('(display-mode: fullscreen)').matches);
  const cv=document.getElementById('cv');
  return ['Estelar perf — '+new Date().toISOString(),
    navigator.userAgent,'app (ícone): '+st+' · tela '+innerWidth+'x'+innerHeight+' @'+devicePixelRatio+' · canvas '+(cv?cv.width+'x'+cv.height:'-'),
    'save '+kb+' KB · log '+(S&&S.log?S.log.length:0)+' · gráficos '+(E&&E.ST?E.ST.quality:'-')+' · ligado por '+(new URLSearchParams(location.search).has('perf')?'?perf':'botão escondido'),
    `frames ${P.frames} · mediana ${med(P.gaps)} ms · >50ms ${P.over50} · >100ms ${P.over100} · ${Math.round((now()-P.start)/1000)} s`,
    ...P.worst.map(line)].join('\n');
}
function draw(){
  if(!box){
    if(!document.body)return;
    box=document.createElement('div');
    box.style.cssText='position:fixed;left:4px;bottom:4px;z-index:99999;max-width:46vw;font:10px/1.3 monospace;color:#cfe;background:rgba(0,0,0,.78);border:1px solid #3ff0ff;border-radius:6px;padding:4px 6px;pointer-events:none'; // touches pass through to the game, except on the buttons
    list=document.createElement('div');list.style.cssText='white-space:pre-wrap;max-height:24vh;overflow:hidden';list.dataset.more='0';
    const b=(txt,fn)=>{const x=document.createElement('button');x.textContent=txt;x.style.cssText='font:11px sans-serif;margin:3px 4px 0 0;padding:3px 8px;pointer-events:auto';
      x.addEventListener('pointerdown',e=>e.stopPropagation());x.addEventListener('click',e=>{e.stopPropagation();fn(x)});return x};
    const row=document.createElement('div');
    row.append(b('Copiar',x=>{const r=report();const done=()=>{x.textContent='Copiado ✓';setTimeout(()=>x.textContent='Copiar',1500)};
      if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(r).then(done,()=>fallback(r,done));else fallback(r,done)}),
      b('Zerar',()=>{P.frames=P.over50=P.over100=0;P.worst=[];P.gaps=[];P.start=now();draw()}),
      b('+',x=>{const more=list.dataset.more!=='1';list.dataset.more=more?'1':'0';x.textContent=more?'–':'+';draw()}));
    box.append(list,row);document.body.appendChild(box);
    // DOM changes in the question panel and toasts (feedback, Por quê?, toasts) count as "dom"
    const mo=new MutationObserver(ms=>{cur.dom+=ms.length});
    ['panel','toasts','hud'].forEach(id=>{const el=document.getElementById(id);if(el)mo.observe(el,{childList:true,subtree:true,characterData:true,attributes:true})});
  }
  // compact by default (one line, small corner); "+" shows the 4 worst frames. "Copiar" always has everything.
  list.textContent=`perf ${P.frames} quadros · mediana ${med(P.gaps)} ms · >50ms ${P.over50} · >100ms ${P.over100}`+(list.dataset.more==='1'?'\n'+P.worst.slice(0,4).map(line).join('\n'):'');
}
function fallback(r,done){const t=document.createElement('textarea');t.value=r;t.style.cssText='position:fixed;left:0;top:0;width:90vw;height:40vh;z-index:100000';
  document.body.appendChild(t);t.focus();t.select();try{document.execCommand('copy');done()}catch(e){}setTimeout(()=>t.remove(),8000)}
P.report=report;
})();

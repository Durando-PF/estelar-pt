/* Estelar — which direction this page plays (plan: docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md).
     'pt' = English speakers learning Portuguese (the original game; content/shooter-pt.js, objects-pt.js, trail.js, hub.js)
     'en' = Portuguese speakers learning English (content/en.js)
   Loaded after the content files and before js/save.js. Sets:
     window.ESTELAR_DIR      'pt' | 'en'
     window.ESTELAR_CONTENT  the pack the game reads (pt: unchanged; en: the en pack, missing parts borrowed from pt)
     window.ESTELAR_PACKS.pt the original content, for tests and tools
   Choice: ?lang=pt|en in the address (not remembered), else the saved choice (localStorage 'estelar_dir': the
   first-launch picker or Configurações → Curso), else 'pt'. Unknown values → 'pt'. A new player with no save in
   either direction is asked once (ESTELAR_PICK → #s-lang); an existing save means pt with no question. Each direction has its own save key (js/save.js), so they never touch each other. */
(function(){
'use strict';
const PACKS=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};
const pt=window.ESTELAR_CONTENT||{};
pt.meta=pt.meta||{dir:'pt',title:'Estelar: Português',htmlLang:'pt-BR',speech:'pt-BR',help:'en'};
PACKS.pt=pt;

const DIRS=['pt','en'];
let want=null,stored=null;
try{want=new URLSearchParams(location.search).get('lang')}catch(e){}
try{stored=localStorage.getItem('estelar_dir')}catch(e){}
if(!DIRS.includes(want))want=DIRS.includes(stored)?stored:null;
const dir=DIRS.includes(want)&&PACKS[want]?want:'pt';
// L6: a brand-new player (no choice, no ?lang, no save in either direction) picks a course once (#s-lang).
// Anyone with a save keeps playing as before: the owner's pt save means pt, no question.
let anySave=true;
try{anySave=DIRS.some(d=>localStorage.getItem('estelar_'+d+'_v1')!=null)}catch(e){}
window.ESTELAR_PICK=!want&&!anySave;
// switching course: remember it, drop any ?lang, reload (both saves are kept, each under its own key)
window.ESTELAR_SETDIR=d=>{if(!DIRS.includes(d))return;try{localStorage.setItem('estelar_dir',d)}catch(e){}
  if(d===dir&&!/[?&]lang=/.test(location.search)){return false}
  location.replace(location.pathname+location.hash);return true};

window.ESTELAR_DIR=dir;
// Developer mode: ?dev in the address (not remembered). Its own save key (js/save.js), so real progress is never touched.
let dev=false;try{dev=new URLSearchParams(location.search).has('dev')}catch(e){}
window.ESTELAR_DEV=dev;
if(!dev&&pt.hub)pt.hub.PLACES=pt.hub.PLACES.filter(p=>!p.dev); // hub places only for ?dev (Nave)
window.ESTELAR_CONTENT=dir==='pt'?pt:Object.assign({},pt,PACKS[dir]);
if(dir!=='pt'){
  const m=window.ESTELAR_CONTENT.meta;
  try{document.title=m.title;document.documentElement.lang=m.htmlLang}catch(e){}
}

/* ---------- interface text (L2) ----------
   The code and index.html keep the original (pt-direction) interface text. In another direction, the pack's
   `ui` table translates it as it appears on screen: every text node and the title / aria-label / placeholder
   attributes, in index.html and in anything the code adds later (a MutationObserver). Direction pt runs
   none of this: its text is exactly as written.
   ui table: { 'exact original text': 'translation', ... }. A key may hold {n} (a number, e.g. "12" or "85 %"
   parts) or {s} (any text); the same names in the translation are filled in: '{n} para revisar': '{n} to review'.
   Keys match a whole text node (trimmed); surrounding spaces are kept.
   window.__uiMiss (direction != pt only): text that had letters but no entry — for tests and translators.
   Canvas text and content data (sentences, place / step names) are not interface text: content comes from the pack. */
// uiKeep: texts already in the right language (e.g. technical help that the pt game already gives in Portuguese)
const UI=dir==='pt'?null:Object.assign({},...(window.ESTELAR_CONTENT.uiKeep||[]).map(k=>({[k]:k})),window.ESTELAR_CONTENT.ui||{});
const exact=new Map(),pats=[];
if(UI)for(const k in UI){
  if(/\{[ns]\}/.test(k)){
    const names=[];
    const re=new RegExp('^'+k.replace(/[.*+?^$()|[\]\\]/g,'\\$&').replace(/\\?\{([ns])\}/g,(_,t)=>{names.push(t);return t==='n'?'([\\d.,:]+)':'(.+?)'})+'$');
    pats.push({re,names,out:UI[k]});
  }else exact.set(k,UI[k]);
}
// translation of one trimmed text, or undefined. A {s} part is itself translated when it has an entry
// ('Último backup {s}' + 'ontem' → 'Last backup yesterday'); patterns are tried in the table's order.
function core(t,depth){
  let out=exact.get(t);
  if(out===undefined)for(const p of pats){const mm=t.match(p.re);if(mm){let i=0;const vs=mm.slice(1);
    out=p.out.replace(/\{([ns])\}/g,()=>{const v=vs[i++]??'';const x=depth<2&&/\p{L}/u.test(v)?core(v,depth+1):undefined;return x===undefined?v:x});break}}
  return out;
}
const made=new Set(UI?Object.values(UI):[]); // texts that are already translations (ours): left alone, never a miss
function tr(s){
  if(!UI)return s;
  const t=s.trim();if(!t||!/\p{L}\p{L}/u.test(t)||made.has(t))return s;
  const out=core(t,0);
  if(out===undefined){if(window.__uiMiss)window.__uiMiss.add(t);return s}
  made.add(out);
  const lead=s.match(/^\s*/)[0],trail=s.match(/\s*$/)[0];
  return lead+out+trail;
}
window.ESTELAR_UI=tr; // for code that needs a string outside the DOM (none yet)
if(UI){
  window.__uiMiss=new Set();
  const done=new WeakMap(); // node -> text we wrote, so our own change is not translated again
  const ATTRS=['title','aria-label','placeholder'];
  const fixText=n=>{const v=n.nodeValue;if(done.get(n)===v)return;const o=tr(v);if(o!==v){n.nodeValue=o}done.set(n,n.nodeValue)};
  const fixEl=el=>{for(const a of ATTRS){const v=el.getAttribute&&el.getAttribute(a);if(v){const o=tr(v);if(o!==v)el.setAttribute(a,o)}}};
  // skip: scripts, styles and blocks already written in the right language (uiHtml, marked data-ui-final)
  const skip=el=>el.tagName==='SCRIPT'||el.tagName==='STYLE'||el.hasAttribute('data-ui-final');
  const walk=root=>{
    if(root.nodeType===3){if(!(root.parentElement&&root.parentElement.closest('[data-ui-final]')))fixText(root);return}
    if(root.nodeType!==1||skip(root)||root.closest('[data-ui-final]'))return;
    fixEl(root);
    const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT|NodeFilter.SHOW_ELEMENT,
      {acceptNode:n=>n.nodeType===1&&skip(n)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
    let n;while((n=w.nextNode())){if(n.nodeType===3)fixText(n);else fixEl(n)}
  };
  // whole blocks of help that read better rewritten than translated piece by piece: {selector: html}
  const H=window.ESTELAR_CONTENT.uiHtml||{};
  {const L=document.querySelector('#s-lang');if(L)L.setAttribute('data-ui-final','')} // the course picker is written in both languages
  for(const sel in H){const el=document.querySelector(sel);if(el){el.innerHTML=H[sel];el.setAttribute('data-ui-final','')}}
  walk(document.body);
  new MutationObserver(list=>{for(const r of list){
    if(r.type==='characterData')fixText(r.target);
    else if(r.type==='attributes')fixEl(r.target);
    else r.addedNodes.forEach(walk);
  }}).observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:ATTRS});
}
})();

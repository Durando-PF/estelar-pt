/* Estelar — which direction this page plays (plan: docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md).
     'pt' = English speakers learning Portuguese (the original game; content/shooter-pt.js, objects-pt.js, trail.js, hub.js)
     'en' = Portuguese speakers learning English (content/en.js)
   Loaded after the content files and before js/save.js. Sets:
     window.ESTELAR_DIR      'pt' | 'en'
     window.ESTELAR_CONTENT  the pack the game reads (pt: unchanged; en: the en pack, missing parts borrowed from pt)
     window.ESTELAR_PACKS.pt the original content, for tests and tools
   Choice: ?lang=pt|en in the address (dev flag until release, L6), else the saved choice (localStorage
   'estelar_dir', written from L6 on), else 'pt'. Unknown values → 'pt'. The owner's game is always 'pt'
   unless asked otherwise. Each direction has its own save key (js/save.js), so they never touch each other. */
(function(){
'use strict';
const PACKS=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};
const pt=window.ESTELAR_CONTENT||{};
pt.meta=pt.meta||{dir:'pt',title:'Estelar: Português',htmlLang:'pt-BR',speech:'pt-BR',help:'en'};
PACKS.pt=pt;

const DIRS=['pt','en'];
let want=null;
try{want=new URLSearchParams(location.search).get('lang')}catch(e){}
if(!DIRS.includes(want)){want=null;try{want=localStorage.getItem('estelar_dir')}catch(e){}}
const dir=DIRS.includes(want)&&PACKS[want]?want:'pt';

window.ESTELAR_DIR=dir;
window.ESTELAR_CONTENT=dir==='pt'?pt:Object.assign({},pt,PACKS[dir]);
if(dir!=='pt'){
  const m=window.ESTELAR_CONTENT.meta;
  try{document.title=m.title;document.documentElement.lang=m.htmlLang}catch(e){}
}
})();

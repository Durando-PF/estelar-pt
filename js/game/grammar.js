/* Estelar: Português — game script, part: GRAMMAR DATA: reads the content tables; contraction function C, derived FORMS.
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= GRAMMAR DATA ================= */
const CONTENT=window.ESTELAR_CONTENT&&window.ESTELAR_CONTENT.shooter;
if(!CONTENT){document.body.innerHTML='<p style="color:#fff;font:20px sans-serif;padding:40px">Could not load content/shooter-pt.js — keep the content folder next to index.html.</p>';throw new Error('content missing')}
const {BASES,FAMS,ZONEFAM,PREP_EN,PREPGLOSS,LEVELS,NOUNS,FRAMES,NEUTRAL,PREPITEMS,COLORS,INSTR_DEM,INSTR_NEU,CARGO,SHOOTNOUNS,INSTR_ART,FAMTIP,PREPTIP,ACTION}=CONTENT; // content/shooter-pt.js
const C=(p,b)=>!p?b:p==='em'?'n'+b:p==='de'?'d'+b:p==='por'?'pel'+b:null;
const baseFor=(fam,g)=>Object.keys(BASES).find(b=>BASES[b].fam===fam&&BASES[b].g===g);

/* engine 'gaps' (direction en, LEARNING_DESIGN_EN.md): written gap sentences instead of the pt generators.
   A form is topic + answer word ('place:in', 'art:-'); its label is the word ('-' = no article, shown as —). */
const GAPS=CONTENT.engine==='gaps';
const GAPLABEL=w=>w==='-'?'—':w;
const FORMS={};
if(GAPS)for(const tid in CONTENT.TOPICS){const T=CONTENT.TOPICS[tid];T.words.forEach(w=>{FORMS[tid+':'+w]={kind:'gap',topic:tid,w,label:GAPLABEL(w),lvl:T.lvl}})}
else LEVELS.forEach(L=>L.batches.flat().forEach(f=>{
  if(['em','de','por','para'].includes(f)){FORMS[f]={kind:'prep',p:f,b:null,lvl:L.n};return}
  for(const p of ['','em','de','por'])for(const b in BASES)if(C(p,b)===f&&!FORMS[f])FORMS[f]={kind:'word',p,b,lvl:L.n};
}));
const ALLFORMS=Object.keys(FORMS); // the small-word forms (u8, the campaign, Prática livre); verbs are VFORMS

/* Verbos (V, content/verbs-pt.js; pt engine only: the en pack borrows pt's content but not its verbs).
   A form is what memory tracks: a regular verb 'vb:<ar|er|ir>:<person>' (the ending rule), an irregular verb
   'vb:<verb>:<person>' (each form its own fact), ser or estar 'se:<use>'. Only forms that have sentences exist. */
const VC=!GAPS&&window.ESTELAR_CONTENT.verbs||null;
const VERBDATA=VC||{PERSONS:{},ORDER:[],RULES:{},VERBS:{},USES:{},ITEMS:[]};
const vGroup=v=>VERBDATA.VERBS[v]&&VERBDATA.VERBS[v].irr?null:v.slice(-2); // 'ar' | 'er' | 'ir', or null (irregular)
// conj(v,p): the present-tense form of verb v for person p ('eu' | 'ele' | 'nos' | 'eles')
function conj(v,p){const V=VERBDATA.VERBS[v],i=VERBDATA.ORDER.indexOf(p);if(!V||i<0)return null;
  return V.irr?V.irr[i]:v.slice(0,-2)+VERBDATA.RULES[vGroup(v)].end[i]}
// memory item: the ending group for a regular verb, the verb itself for an irregular one; the irregular verb ir is
// 'verbo-ir', since 'vb:ir:<person>' is the regular -ir group (V1, saved)
// a ser / estar sentence (V4): 'se:<use>', the question is which verb
const vFormOf=it=>{if(it.use)return 'se:'+it.use;const g=vGroup(it.v);return 'vb:'+(g||(VERBDATA.RULES[it.v]?'verbo-'+it.v:it.v))+':'+it.p};
const VFORMS=[];
VERBDATA.ITEMS.forEach(it=>{const f=vFormOf(it);if(FORMS[f])return;
  if(it.use){const U=VERBDATA.USES[it.use];FORMS[f]={kind:'verb',se:it.use,v:U.v,g:null,p:null,lvl:0,tag:'V',label:U.label};VFORMS.push(f);return}
  const g=vGroup(it.v),P=VERBDATA.PERSONS[it.p],i=VERBDATA.ORDER.indexOf(it.p);
  FORMS[f]={kind:'verb',v:g?null:it.v,g,p:it.p,lvl:0,tag:'V',
    label:g?'-'+g+' · '+P.label+' → -'+VERBDATA.RULES[g].end[i]:it.v+' · '+P.label+' → '+conj(it.v,it.p)};
  VFORMS.push(f)});
const isVerbForm=f=>!!(FORMS[f]&&FORMS[f].kind==='verb');

/* Coisas (N, content/nouns-pt.js; pt engine only): nouns you can't picture, in gap sentences. A form is one noun
   'sb:<noun>' (meaning and gender questions both record on it). Only nouns that have sentences exist. */
const NOUNDATA=!GAPS&&window.ESTELAR_CONTENT.nouns||{NOUNS:{},TWINS:[],ITEMS:[]};
const NART={m:'o',f:'a',c:'o / a'};
const NFORMS=[];
NOUNDATA.ITEMS.forEach(it=>{const f='sb:'+it.n;if(FORMS[f])return;const N=NOUNDATA.NOUNS[it.n];
  FORMS[f]={kind:'noun',n:it.n,g:N.g,en:N.en,lvl:0,tag:'N',label:NART[N.g]+' '+it.n};NFORMS.push(f)});
const isNounForm=f=>!!(FORMS[f]&&FORMS[f].kind==='noun');
/* De quem é? (PO, content/possess-pt.js; pt engine only): possessives and pronouns. The memory item is written on each
   sentence (f): po: the word agrees (owner × agreement) or dele / dela, pd: before or after?, pq: which owner?, pr: pronouns. */
const POSS=!GAPS&&window.ESTELAR_CONTENT.poss||{AGR:[],OWN:{},AFTER:[],SAFE:{},FAM:{},EN:{},LABELS:{},HINTS:{},HINT2:{},THINGS:{},ITEMS:[]};
const PFORMS=[];
// the right tile of a sentence: written (kinds D, E) or read from its memory item (po:meu:f → minha, po:dela, pd:sua)
const possAns=it=>{if(it.a)return it.a;const [,w,g]=it.f.split(':');return g?POSS.OWN[w][POSS.AGR.indexOf(g)]:w};
POSS.ITEMS.forEach(it=>{const f=it.f;if(FORMS[f])return;
  FORMS[f]={kind:'poss',lvl:0,tag:'P',label:POSS.LABELS[f]||possAns(it)};PFORMS.push(f)});
const isPossForm=f=>!!(FORMS[f]&&FORMS[f].kind==='poss');
// twinOf(w): the other-gender form of a gender word ('na' → 'no'), with its row of TWINS
function twinOf(w){w=w.toLowerCase();for(const r of NOUNDATA.TWINS){if(r[0]===w)return {w:r[1],row:r};if(r[1]===w)return {w:r[0],row:r}}return null}
const levelForms=n=>n===8?ALLFORMS.slice():LEVELS[n-1].batches.flat();

/* Everyday objects (Unidade 0): keys 'v:<word>' share the learner (boxes, weights, confusions) with grammar forms. */
const OBJC=(window.ESTELAR_CONTENT&&window.ESTELAR_CONTENT.objects)||{OBJECTS:{},ORDERS:[{t:'Pegue {X}!',en:'Grab the {n}!'}],GENDER_TIP:''};
// en = the word's meaning in the player's own language (English in pt; the en pack writes it as `mean`, in Portuguese)
const OBJ={};for(const w in OBJC.OBJECTS){const O=OBJC.OBJECTS[w];OBJ['v:'+w]={w,...O,en:O.mean!=null?O.mean:O.en}}
// the article written before an object's name, by gender (pt: o / a). {} = none (English: just the word)
const OBJART=OBJC.ARTICLES||{m:'o',f:'a'},HASART=Object.keys(OBJART).length>0;
/* K2: Carga colours (OCOL; the shooter has its own COLORS). objG(k) = the noun's gender (pt: g; en: from the Portuguese meaning's article); colWord(c,k) = the colour
   word as it goes with that noun (pt: agrees; en: the English word); colPhrase(c,k) = the noun with its colour as the
   order says it (o carro vermelho / red car). */
const OCOL=OBJC.COLORS||{};
const objG=k=>{const O=OBJ[k];return O.g||(/^a /.test(O.en)?'f':'m')};
const colWord=(c,k)=>HASART?OCOL[c][objG(k)]:OCOL[c].en;
const colPhrase=(c,k)=>HASART?objName(k)+' '+colWord(c,k):OCOL[c].en+' '+objName(k);
const isObj=k=>!!OBJ[k];
const objName=k=>(HASART?(OBJ[k].g==='f'?OBJART.f:OBJART.m)+' ':'')+OBJ[k].w;
const formLabel=k=>isObj(k)?objName(k):FORMS[k]&&(FORMS[k].kind==='gap'||FORMS[k].kind==='verb'||FORMS[k].kind==='noun'||FORMS[k].kind==='poss')?FORMS[k].label:k;
const NEUTRALCOL='#c9c4ee';
const adj=(c,g,pl)=>COLORS[c][g+(pl?'p':'')];

function explain(f){
  const F=FORMS[f];
  if(!F) return {eq:cap(f),txt:''};
  if(F.kind==='gap') return {eq:F.label,txt:CONTENT.TOPICS[F.topic].name};
  if(F.kind==='verb') return {eq:F.label,txt:'present tense'};
  if(F.kind==='poss') return {eq:F.label,txt:'whose?'};
  if(F.kind==='noun') return {eq:F.label,txt:F.en};
  if(F.kind==='prep') return {eq:cap(f),txt:PREPGLOSS[f]};
  const B=BASES[F.b],fam=FAMS[B.fam];
  let m;
  if(B.fam==='art') m='the ('+(B.g==='m'?'masc.':'fem.')+(B.pl?' plural':'')+')';
  else m=fam.en+' ('+(B.g==='n'?'thing / idea, no noun':(B.g==='m'?'masc.':'fem.'))+', '+fam.desc+')';
  if(!F.p) return {eq:cap(f),txt:m+' — no preposition'};
  return {eq:cap(f)+' = '+F.p+' + '+F.b,txt:PREP_EN[F.p]+' + '+m};
}
// any label (may be a bare article like "o")
function explainLabel(w){
  if(FORMS[w]) return explain(w);
  if(BASES[w]){const B=BASES[w];return {eq:cap(w),txt:B.fam==='art'?'the — no preposition':FAMS[B.fam].en+' — no preposition'}}
  for(const p of ['em','de','por'])for(const b in BASES)if(C(p,b)===w){return {eq:cap(w)+' = '+p+' + '+b,txt:PREP_EN[p]}}
  return {eq:cap(w),txt:''};
}

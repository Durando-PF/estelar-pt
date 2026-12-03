/* Estelar: Português — game script, part: QUESTION GENERATION: genComp, genDem / genColor / genPara, genObj, makeQuestion.
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= QUESTION GENERATION ================= */
const tierOf=f=>{const b=fs(f).box;return b<2?0:b<4?1:2};
/* Only tiles that are wrong for sure: another preposition (bad), or (with a noun) another gender. Without a noun,
   isso / isto and aquilo both fit unless something in the sentence settles it: `cue` (NEUTRAL) names the words it rules
   out. este <-> esse stays a tile: isVariant counts it as right. */
function distractors(f,bad,nounCtx,n,cue){
  const F=FORMS[f],fam=BASES[F.b].fam;
  const others=Object.keys(BASES).filter(b=>BASES[b].fam===fam&&b!==F.b);
  const A=bad.filter(q=>q!==F.p).map(q=>C(q,F.b));
  const Bv=nounCtx?others.map(b=>C(F.p,b)):[];
  const D=(nounCtx?others:['isso','isto','aquilo'].filter(b=>b!==F.b)).flatMap(b=>bad.filter(q=>q!==F.p).map(q=>C(q,b)));
  const Cn=!nounCtx?['isso','isto','aquilo'].filter(b=>b!==F.b&&(fam!=='aq'&&BASES[b].fam!=='aq'||(cue||[]).includes(b))).map(b=>C(F.p,b)):[];
  let order=[...shuffle(A),...shuffle(Bv),...shuffle(Cn),...shuffle(D)];
  // words the learner confuses with this one go first
  const conf=order.filter(w=>S.conf[f+'>'+w]).sort((a,b)=>S.conf[f+'>'+b]-S.conf[f+'>'+a]);
  order=[...conf,...order];
  const out=[];for(const w of order)if(w&&w!==f&&!out.includes(w))out.push(w);
  // keep a mix: at most 2 from the same bucket when possible
  return out.slice(0,n);
}
function hintFor(f,tier){
  const F=FORMS[f];
  if(F.kind==='prep')return null;
  const B=BASES[F.b];
  if(tier===0)return F.p?F.p+' + '+F.b:F.b;
  if(tier===1)return '? + '+F.b;
  return FAMS[B.fam].list;
}
function genComp(f){
  const F=FORMS[f],cf=CFG();let tier=tierOf(f);
  if(cf&&cf.hint==='easy')tier=Math.min(tier,1);else if(cf&&cf.hint==='none')tier=2;
  const nOpt=cf&&cf.opts?cf.opts-1:(tier===2?3:2);
  let parts,en,note,key,opts,hint,extra={};
  if(F.kind==='prep'){
    const it=pick(PREPITEMS.filter(i=>i.a===f));
    parts=it.t.split('___');en=it.en;key='P:'+it.t;extra.gl=it.gl;note=f+' = '+PREPGLOSS[f];
    opts=shuffle(it.bad).slice(0,nOpt);
    hint=tier===0?it.gl:'em · de · por · para';
  } else if(BASES[F.b].g==='n'){
    const it=pick(NEUTRAL.filter(i=>i.a===f));
    parts=it.t.split('___');en=it.en;key='N:'+it.t;note=it.note||'isso / isto / aquilo stand alone — no noun after them';
    opts=distractors(f,it.bad,false,nOpt,it.cue);hint=hintFor(f,tier);
  } else {
    const B=BASES[F.b],pl=!!B.pl;
    const frames=FRAMES.filter(fr=>fr.p===F.p&&!(pl&&fr.noPl)&&fr.nouns.some(n=>NOUNS[n].g===B.g&&(!pl||NOUNS[n].pl)));
    const fr=pick(frames);
    const noun=pick(fr.nouns.filter(n=>NOUNS[n].g===B.g&&(!pl||NOUNS[n].pl)));
    const N=NOUNS[noun],word=pl?N.pl:noun,fam=FAMS[B.fam];extra={noun,pl};
    parts=fr.t.replace('{N}',word).split('{X}');
    en=cap(fr.en.replace('{in}',N.in||'in').replace('{D}',fam.en).replace('{n}',(pl?N.enp:N.en)+fam.suf));
    key=fr.id+':'+noun+':'+f;note=fr.note;
    opts=distractors(f,fr.bad,true,nOpt);hint=hintFor(f,tier);
  }
  if(cf&&cf.hint==='none')hint=null;
  const options=shuffle([f,...opts]);
  const xs=options.length===3?[330,640,950]:[250,505,775,1030];
  // always word pods: fill the gap is "shoot the missing word", so the answers never look like objects in the sentence
  const objs=options.map((w,i)=>({kind:'pod',color:NEUTRALCOL,x:xs[i],zone:'ai',label:parts[0]===''?cap(w):w,word:w,isT:w===f,fit:w,desc:cap(w),y:340+(i%2)*26}));
  // hinted: the hint shows the answer's parts / gloss (tier 0), or the step gives hints (Aprender). Such a right
  // answer updates stats but doesn't count toward memory (js/memory.js).
  const hinted=!!(cf&&cf.hint==='easy')||(!!hint&&tier===0);
  return {...extra,type:'comp',f,parts,ans:f,en,note,key,hint,hinted,scene:{act:'shoot',zones:false,objs,need:1}};
}
function zonesAvail(pool){const z=new Set();pool.forEach(x=>{const F=FORMS[x];if(F.b&&BASES[F.b].fam!=='art')z.add(FAMS[BASES[F.b].fam].zone)});return z}
function canInstr(f,pool){const F=FORMS[f];if(F.kind==='verb'||F.kind==='noun'||F.kind==='poss')return false;if(F.kind==='prep')return f==='para';if(BASES[F.b].g==='n')return zonesAvail(pool).size>=2;return true}


function genDem(f,pool){
  const F=FORMS[f],B=BASES[F.b],fam=B.fam,zone=FAMS[fam].zone,avail=zonesAvail(pool);avail.add(zone);
  const neutral=B.g==='n';
  const objs=[];let parts,en,note,key,act,nounOut=null;
  if(neutral){
    const T=INSTR_NEU[F.p];if(!T)return null;act=T.act;
    parts=T.t.split('{X}');en=T.en.replace('{D}',FAMS[fam].en+FAMS[fam].suf);note=T.note;key='IN:'+f;
    for(const z of avail){
      const fz=ZONEFAM[z],w=C(F.p,baseFor(fz,'n'));
      const o={kind:'anomaly',color:NEUTRALCOL,zone:z,isT:z===zone,fit:w,desc:baseFor(fz,'n')+' ('+(z==='ai'?'aí':z==='la'?'lá':'aqui')+')',hit:T.act==='shoot'};
      objs.push(o);if(T.orb)objs.push({kind:'orb',color:'#7dffb0',parent:o,zone:z,isT:z===zone,fit:w,desc:'a energia '+C('de',baseFor(fz,'n')),touch:true});
    }
  } else {
    const T=pick(INSTR_DEM[F.p]);act=T.act;
    const noun=pick(T.nouns[B.g]);const N=NOUNS[noun];nounOut=noun;
    let t=T.t,e=T.en;
    let cargo=null;if(T.cargo){cargo=pick(Object.keys(CARGO));t=t.replace('{C}',cargo);e=e.replace('{c}',CARGO[cargo].en)}
    parts=t.replace('{N}',noun).split('{X}');
    en=e.replace('{D}',FAMS[fam].en).replace('{n}',N.en+FAMS[fam].suf);note=T.note;key='ID:'+f+':'+T.t+':'+noun;
    const zl=z=>' ('+(z==='ai'?'aí':z==='la'?'lá':'aqui')+')';
    const mk=(nn,z,isT,fit,bz)=>{const NN=NOUNS[nn];const o={kind:NN.k,noun:nn,color:NEUTRALCOL,zone:z,isT,fit,desc:bz+' '+nn+zl(z),cargo:T.cargo?CARGO[cargo].icon:null,touch:T.act==='touch'&&!T.orb};objs.push(o);
      if(T.orb)objs.push({kind:'orb',color:'#7dffb0',parent:o,zone:z,isT,fit,desc:'a energia '+C('de',bz)+' '+nn+zl(z),touch:true});};
    for(const z of avail){
      const bz=baseFor(ZONEFAM[z],B.g);
      mk(noun,z,z===zone,C(F.p,bz),bz);
    }
    // extra objects with a different noun, so the noun matters too
    const extraPool=(T.act==='shoot'?SHOOTNOUNS:T.orb?['nave','estação','satélite']:T.cargo?['nave','asteroide']:['estação','base','planeta']).filter(n=>n!==noun&&NOUNS[n].k!==N.k);
    const nExtra=avail.size===1?2:1;
    for(let i=0;i<nExtra&&extraPool.length;i++){
      const nn=extraPool.splice(Math.floor(rnd()*extraPool.length),1)[0];
      const z=pick([...avail]);const bz=baseFor(ZONEFAM[z],NOUNS[nn].g);
      if(T.cargo){objs.push({kind:NOUNS[nn].k,noun:nn,color:NEUTRALCOL,zone:z,isT:false,fit:null,desc:bz+' '+nn+zl(z),touch:true})}
      else mk(nn,z,false,null,bz);
    }
  }
  // zone labels in the target's gender: essa / esta / aquela for a feminine noun, isso / isto / aquilo for neutral
  const zl=[['la','LÁ'],['ai','AÍ'],['aqui','AQUI']].map(([z,n])=>[z,n+' · '+baseFor(ZONEFAM[z],B.g)]);
  return {type:'instr',noun:nounOut,zone,f,parts,ans:f,en,note,key,hint:null,scene:{act,zones:true,zl,objs,need:1}};
}
function genColor(f){
  const F=FORMS[f],B=BASES[F.b],pl=!!B.pl;
  const T=pick(INSTR_ART[F.p]);
  const noun=pick(T.nouns[B.g]);const N=NOUNS[noun];
  const cols=shuffle(Object.keys(COLORS)),c=cols[0];
  const word=pl?N.pl:noun;
  let cargo=null,K='';if(T.cargo){cargo=pick(Object.keys(CARGO));K=cargo==='cristal'?(pl?'os cristais':'o cristal'):'o combustível'}
  const t=T.t.replace('{N}',word).replace('{A}',adj(c,B.g,pl)).replace('{K}',K);
  const parts=t.split('{X}');
  const en=T.en.replace('{c}',COLORS[c].en).replace('{n}',pl?N.enp:N.en).replace('{k}',cargo?(cargo==='cristal'&&pl?'crystals':CARGO[cargo].en):'');
  const objs=[];const need=pl?2:1;
  const kindOf=nn=>nn==='objeto'?pick(['ship','asteroid','sat','box']):NOUNS[nn].k;
  const add=(nn,col,isT,desc)=>{const o={kind:kindOf(nn),noun:nn,color:COLORS[col].hex,isT,fit:null,desc,cargo:cargo?CARGO[cargo].icon:null,touch:T.act==='touch'&&!T.orb,hit:true};objs.push(o);
    if(T.orb)objs.push({kind:'orb',color:'#7dffb0',parent:o,isT,fit:null,desc:'a energia '+desc.replace(/^o /,'do ').replace(/^a /,'da '),touch:true})};
  const art=B.g==='m'?'o':'a';
  for(let i=0;i<need;i++)add(noun,c,true,art+' '+noun+' '+adj(c,B.g,0));
  // same noun, other colours
  cols.slice(1,pl?3:4).forEach(col=>add(noun,col,false,art+' '+noun+' '+adj(col,B.g,0)));
  // other noun in the target colour (noun must matter)
  const pool=Object.values(T.nouns).flat().filter(n=>n!==noun&&!(noun==='objeto'||n==='objeto'));
  if(noun!=='objeto'&&pool.length){const nn=pick(pool);add(nn,c,false,(NOUNS[nn].g==='m'?'o ':'a ')+nn+' '+adj(c,NOUNS[nn].g,0))}
  // por scenes get a station of the same colour (confuse "passar por" vs "ir para")
  if(F.p==='por'){objs.push({kind:'station',noun:'estação',color:COLORS[c].hex,isT:false,fit:'para',desc:'a estação '+adj(c,'f',0)+' (that would be "vá para")',touch:true,hit:true})}
  return {type:'instr',noun,pl,color:c,f,parts,ans:f,en,note:T.note,key:'IA:'+f+':'+T.t+':'+noun+':'+c,hint:null,scene:{act:T.act,zones:false,objs,need}};
}
function genPara(){
  const noun=pick(['estação','base','planeta']);const N=NOUNS[noun];
  const cols=shuffle(Object.keys(COLORS)),c=cols[0];
  const art=N.g==='m'?'o':'a';
  const parts=['Vá ',' '+art+' '+noun+' '+adj(c,N.g,0)+'.'];
  const objs=[{kind:N.k,noun,color:COLORS[c].hex,isT:true,desc:art+' '+noun+' '+adj(c,N.g,0),touch:true,hit:true}];
  cols.slice(1,3).forEach(col=>objs.push({kind:N.k,noun,color:COLORS[col].hex,isT:false,desc:art+' '+noun+' '+adj(col,N.g,0),touch:true,hit:true}));
  objs.push({kind:'ring',noun:'anel',color:COLORS[c].hex,isT:false,fit:'pelo',desc:'o anel '+adj(c,'m',0)+' (that would be "passe pelo")',touch:true,hit:true});
  return {type:'instr',noun,color:c,f:'para',parts,ans:'para',en:'Go to the '+COLORS[c].en+' '+N.en+'.',note:'ir para = to go to (destination)',key:'IP:'+noun+':'+c,hint:null,scene:{act:'touch',zones:false,objs,need:1}};
}
function genInstr(f,pool){
  if(f==='para')return genPara();
  const F=FORMS[f];
  if(BASES[F.b].fam==='art')return genColor(f);
  return genDem(f,pool);
}
/* Cargo question: "Pegue o carro!" — fly into a car bubble in the stream; other bubbles may be shot freely.
   The bubbles themselves come from the continuous stream (see STREAM in GAME STATE). */
/* K1: each order is a grab (fly into it) or a shoot (ATIRAR at it). Steps with verbs (CFG().verbs: not Aprender)
   mix them half and half; act forces one (tests, voice lines). */
/* K2: steps with colours (CFG().colors) name a colour in about one order in three (col forces one: tests, voice). */
function genObj(f,act,col){
  const cf=CFG(),tier=tierOf(f),verbs=!!(cf&&cf.verbs);
  if(!act)act=verbs&&rnd()<0.5?'shoot':'grab';
  if(col===undefined)col=cf&&cf.colors&&rnd()<1/3?pick(Object.keys(OCOL)):null;
  if(col&&(!OCOL[col]||OBJ[f].nocol))col=null; // nocol: people (no colour word next to a person)
  const rows=OBJC.ORDERS.map((T,i)=>i).filter(i=>(OBJC.ORDERS[i].act||'grab')===act&&(!col||OBJC.ORDERS[i].c));
  const ti=rows.length?pick(rows):0,T=OBJC.ORDERS[ti],O=OBJ[f];act=T.act||'grab';
  // never the meaning before the answer, Aprender included (owner, iPhone, 2026-12-01: "the english below it before
  // getting it correct"): the picture is the help; the meaning shows in the feedback after you answer
  const hint=null;
  // hinted: the step gives hints (Aprender)
  const parts=T.t.split('{X}');let en=T.en.replace('{n}',O.en);
  if(col){ // pt: the colour after the noun (o carro vermelho); en: before it (the red car)
    if(HASART)parts[1]=' '+colWord(col,f)+parts[1];else parts[0]=parts[0]+OCOL[col].en+' ';
    en=T.en.replace('{n}',HASART?OCOL[col].en+' '+O.en:O.en+' '+OCOL[col][objG(f)]);
  }
  return {type:'obj',f,parts,ans:objName(f),en,note:null,key:'O:'+f+':'+ti+(col?':'+col:''),hint,hinted:!!hint||!!(cf&&cf.hint==='easy'),
    col,colAns:col?colPhrase(col,f):null, // K2: the asked colour; the target is this noun in this colour
    act,verb:T.v||T.t.split(' ')[0],verbs, // verbs: the verb is being tested (its own memory item cmd:<act>)
    scene:{act:act==='shoot'?'shoot':'touch',zones:false,stream:true,objs:[],need:1}};
}
/* engine 'gaps': one written sentence with one gap ({_}); the pods hold the answer, the item's own wrong options
   (the mistakes Portuguese speakers make) and, when the step wants more, the topic's other words.
   en = the Portuguese translation; why = the Portuguese explanation (Por quê?). */
function genGap(f){
  const F=FORMS[f],T=CONTENT.TOPICS[F.topic],cf=CFG();let tier=tierOf(f);
  if(cf&&cf.hint==='easy')tier=Math.min(tier,1);else if(cf&&cf.hint==='none')tier=2;
  const nOpt=cf&&cf.opts?cf.opts-1:(tier===2?3:2);
  const items=CONTENT.ITEMS.filter(i=>i.t===F.topic&&i.a===F.w);
  const it=pick(items);
  const parts=it.s.split('{_}');
  const opts=shuffle(it.opts.slice()).slice(0,nOpt); // only the item's own wrong options: another topic word may be right here
  const L=GAPLABEL,options=shuffle([F.w,...opts]);
  const xs=options.length===2?[450,830]:options.length===3?[330,640,950]:[250,505,775,1030];
  const objs=options.map((w,i)=>({kind:'pod',color:NEUTRALCOL,x:xs[i],zone:'ai',label:parts[0]===''&&w!=='-'?cap(w):L(w),word:L(w),isT:w===F.w,fit:L(w),desc:L(w),y:340+(i%2)*26}));
  let hint=tier===0?it.pt:T.words.map(L).join(' · ');
  if(cf&&cf.hint==='none')hint=null;
  const hinted=!!(cf&&cf.hint==='easy')||(!!hint&&tier===0);
  const ans=L(F.w),full=cap((parts[0]+(F.w==='-'?'':F.w)+parts[1]).replace(/\s+/g,' ').trim());
  return {type:'comp',gap:it,f,parts,ans,en:it.pt,note:it.note||it.why.split(/[.(]/)[0].trim(),key:'G:'+it.id,hint,hinted,full,
    scene:{act:'shoot',zones:false,objs,need:1}};
}
/* engine 'gaps', topics with a scene (direction en): an order to act on, like the pt instruction scenes.
   zones  — this / that / these / those: near = the bottom row (this / these), far = the top row (that / those).
   owners — his / her / their: objects carry their owners' name tags ("Fly to her ship.").
   The topic's scene table gives the nouns, orders (with Portuguese), zone labels and the Portuguese why per word. */
function genScene(f){
  const F=FORMS[f],T=CONTENT.TOPICS[F.topic],SC=T.scene,w=F.w,cf=CFG();
  const O=pick(SC.orders),others=SC.nouns.slice();
  const N=others.splice(Math.floor(rnd()*others.length),1)[0];
  const objs=[];let need=1,pl=false,sub;
  const add=(n,o)=>objs.push({kind:n.k,noun:n.w,color:NEUTRALCOL,touch:O.act==='touch',hit:true,...o});
  if(SC.type==='zones'){
    const W=SC.words[w];pl=!!W.pl;need=pl?2:1;
    const nm=n=>pl?n.pl:n.w,zl={near:'aqui',far:'la'},zone=zl[W.zone],oz=W.zone==='near'?'la':'aqui';
    for(let i=0;i<need;i++)add(N,{zone,isT:true,fit:w,desc:w+' '+nm(N)+' ('+SC.zoneName[W.zone]+')'});
    for(let i=0;i<need;i++)add(N,{zone:oz,isT:false,fit:W.other,desc:W.other+' '+nm(N)+' ('+SC.zoneName[W.zone==='near'?'far':'near']+')'});
    const X=pick(others);add(X,{zone,isT:false,fit:null,desc:w+' '+nm(X)});
    sub={N:nm(N),D:W.pt[N.g],n:pl?N.ptpl:N.pt};
  } else {
    const own=SC.owners,f1=pick(own.f),m1=pick(own.m),pair=pick(own.pair);
    const tag={her:f1.tag,his:m1.tag,their:pair.tag};
    for(const k of ['her','his','their'])add(N,{zone:'ai',isT:k===w,fit:k,label:tag[k],desc:tag[k].replace(/^\S+ /,'')+"'s "+N.w});
    const X=pick(others);add(X,{zone:'ai',isT:false,fit:null,label:tag[w],desc:tag[w].replace(/^\S+ /,'')+"'s "+X.w});
    sub={N:N.w,D:SC.words[w].pt,n:N.pt,A:N.g==='f'?'a':'o'};
  }
  const parts=O.t.replace('{N}',sub.N).split('{X}');
  const en=O.pt[N.g].replace('{D}',sub.D).replace('{n}',sub.n).replace('{A}',sub.A||'');
  const tier=Math.min(tierOf(f),cf&&cf.hint==='easy'?1:2);
  const hint=cf&&cf.hint==='none'?null:tier===0?en:null;
  return {type:'instr',scn:SC.type,f,parts,ans:w,en,note:SC.why[w].split(/[.(:]/)[0].trim(),key:'S:'+F.topic+':'+w+':'+O.t+':'+N.w,
    hint,hinted:!!hint,full:cap(parts[0]+w+parts[1]),noun:N.w,pl,zone:SC.type==='zones'?objs[0].zone:null,
    scene:{act:O.act,zones:true,zl:SC.zoneLabels||[],objs,need}}; // owners: one row (zone 'ai'), no zone lines
}
/* Sentence generators (Verbos, Coisas, De quem é?): a step prefers its own unit's sentences; word tiles in a row. */
const ownUnit=items=>{const uid=sess&&sess.step&&sess.step.unit.id,own=items.filter(it=>it.u===uid);return own.length?own:items};
function wordTiles(options,ans){const xs=options.length===2?[450,830]:options.length===3?[330,640,950]:[250,505,775,1030];
  return options.map((w,i)=>({kind:'pod',color:NEUTRALCOL,x:xs[i],zone:'ai',label:w,word:w,isT:w===ans,fit:w,desc:w,y:340+(i%2)*26}))}
/* Verbos (V): a gap sentence whose subject decides the form; the tiles are the same verb in the other persons, all
   computed from the verb table (conj), so exactly one tile fits the subject. A step prefers its own unit's sentences
   and avoids the verb of the last question. Hint: tier 0 the person's ending / form (hinted), tier 1 the endings
   (regular) or who the subject is (irregular), tier 2 nothing. */
function genVerb(f){
  const F=FORMS[f],cf=CFG(),VD=VERBDATA;let tier=tierOf(f);
  if(cf&&cf.hint==='easy')tier=Math.min(tier,1);else if(cf&&cf.hint==='none')tier=2;
  const nOpt=cf&&cf.opts?cf.opts-1:(tier===2?3:2);
  let items=VD.ITEMS.filter(it=>vFormOf(it)===f);
  items=ownUnit(items);
  const fresh=items.filter(it=>!sess||it.v!==sess.lastVerb);if(fresh.length)items=fresh;
  const it=pick(items),ans=conj(it.v,it.p);
  const others=VD.ORDER.filter(p=>p!==it.p),first=it.ag?'nos':it.p==='eu'?'ele':it.p==='ele'?'eu':null; // the likeliest slip first
  const rest=shuffle(others.filter(p=>p!==first)),wrongP=(first?[first]:[]).concat(rest).slice(0,nOpt);
  // ser ou estar? (se:<use>): the other verb in the same person, then the right verb and the other verb in another person
  const o=F.se&&(it.v==='ser'?'estar':'ser');
  const wrong=F.se?[conj(o,it.p),conj(it.v,wrongP[0]),conj(o,wrongP[0])].slice(0,nOpt):wrongP.map(p=>conj(it.v,p));
  const options=shuffle([ans,...wrong]);
  const parts=it.s.split('{_}');
  const objs=wordTiles(options,ans);
  const who=it.ag?'a gente':VD.PERSONS[it.p].label,i=VD.ORDER.indexOf(it.p),R=F.g&&VD.RULES[F.g];
  const U=F.se&&VD.USES[F.se];
  let hint=U?(tier===0?U.cue:tier===1?'ser = o que é · estar = como / onde está agora':null)
    :tier===0?who+' → '+(R?'-'+R.end[i]:ans):tier===1?(R?VD.ORDER.map((p,j)=>(p==='nos'?'nós':p)+': -'+R.end[j]).join(' · '):'quem? → '+(it.ag?'a gente = ele':who)):null;
  if(cf&&cf.hint==='none')hint=null;
  const hinted=!!(cf&&cf.hint==='easy')||(!!hint&&tier===0);
  const full=cap((parts[0]+ans+parts[1]).replace(/\s+/g,' ').trim());
  return {type:'comp',vb:{it,ans,v:it.v,p:it.p,g:F.g},f,parts,ans,en:it.en,note:U?U.label+' → '+ans:who+' → '+(R?'-'+R.end[i]+' ('+ans+')':ans),
    key:'V:'+it.id,hint,hinted,full,scene:{act:'shoot',zones:false,objs,need:1}};
}
/* Coisas (N): a gap sentence written for one noun. Meaning (about 2 in 3): the noun is the gap; the tiles are the noun
   and 2 or 3 of the item's hand-picked wrong nouns (same gender, can't fit). Gender (about 1 in 3, only when the
   sentence marks its gender word [w] and the noun isn't o / a): that word is the gap, the tiles are it and its twin
   (na / no). Hint: tier 0 the noun's English (meaning) or the noun with its article (gender), both hinted; then none. */
function genNoun(f){
  const F=FORMS[f],cf=CFG(),ND=NOUNDATA;let tier=tierOf(f);
  if(cf&&cf.hint==='easy')tier=Math.min(tier,1);else if(cf&&cf.hint==='none')tier=2;
  const nOpt=cf&&cf.opts?cf.opts-1:(tier===2?3:2);
  let items=ND.ITEMS.filter(it=>'sb:'+it.n===f);
  items=ownUnit(items);
  const fresh=items.filter(it=>!sess||it.id!==sess.lastNounItem);if(fresh.length)items=fresh;
  const it=pick(items),m=it.s.match(/\[([^\]]+)\]/);
  const gender=!!m&&F.g!=='c'&&rnd()<1/3;
  let parts,ans,wrong,hint,note;
  if(gender){
    const w=m[1].toLowerCase(),tw=twinOf(w);
    parts=it.s.replace('{_}',it.n).split(m[0]);ans=w;wrong=[tw.w];
    hint=tier===0?F.label:null;note=F.label+' → '+w;
  }else{
    parts=it.s.replace(/\[([^\]]+)\]/,'$1').split('{_}');ans=it.n;wrong=shuffle(it.x).slice(0,nOpt);
    hint=tier===0?'= '+F.en:null;note=F.label+' = '+F.en;
  }
  if(cf&&cf.hint==='none')hint=null;
  const options=shuffle([ans,...wrong]);
  const objs=wordTiles(options,ans);
  const hinted=!!(cf&&cf.hint==='easy')||(!!hint&&tier===0);
  const full=cap((parts[0]+ans+parts[1]).replace(/\s+/g,' ').trim());
  return {type:'comp',nb:{it,kind:gender?'g':'m',n:it.n,g:F.g},f,parts,ans,en:it.en,note,
    key:'N:'+it.id+(gender?':g':''),hint,hinted,full,scene:{act:'shoot',zones:false,objs,need:1}};
}
/* De quem é? (PO): the sentence's kind says which wrong tiles can't also be right (rules in content/possess-pt.js).
   possWrong(it) lists them, the likeliest slip first. Hint: tier 0 the rule with its answer (hinted), tier 1 the
   question to ask yourself, then none. */
const possThing=it=>it.s.split('{_}')[1].trim().split(/[ .,!?]/)[0]; // the word right after the gap
function possWrong(it){
  const PD=POSS,a=possAns(it),k=it.k,fam=k==='A'?PD.OWN[it.f.split(':')[1]]:PD.AFTER,i=fam.indexOf(a);
  if(k==='A'||k==='B'){const sw=fam[i^1];return [sw].concat(shuffle(fam.filter(w=>w!==a&&w!==sw)))} // m / f swapped first
  if(k==='C')return [PD.OWN.seu[a==='seu'?1:0]].concat(shuffle(['dele','dela']));
  if(k==='E'){const w=PD.FAM[a];return [w[0]].concat(shuffle(w.slice(1)))}
  const o=it.f.split(':')[1],w=PD.SAFE[o].map(x=>PD.OWN[x]?PD.OWN[x][PD.AGR.indexOf(it.g)]:x); // D: agrees with the thing
  return shuffle(o==='ele'?w.concat(fam.filter(x=>x!==a)):w);
}
function genPoss(f){
  const F=FORMS[f],cf=CFG();let tier=tierOf(f);
  if(cf&&cf.hint==='easy')tier=Math.min(tier,1);else if(cf&&cf.hint==='none')tier=2;
  const nOpt=cf&&cf.opts?cf.opts-1:(tier===2?3:2);
  let items=ownUnit(POSS.ITEMS.filter(it=>it.f===f));
  const fresh=items.filter(it=>!sess||it.id!==sess.lastPossItem);if(fresh.length)items=fresh;
  const it=pick(items),ans=possAns(it),parts=it.s.split('{_}');
  const objs=wordTiles(shuffle([ans,...possWrong(it).slice(0,nOpt)]),ans);
  let hint=tier===0?(it.k==='A'?'→ '+ans+' '+possThing(it):POSS.HINTS[f]):tier===1?POSS.HINT2[it.k]:null;
  if(cf&&cf.hint==='none')hint=null;
  const hinted=!!(cf&&cf.hint==='easy')||(!!hint&&tier===0);
  const full=cap((parts[0]+ans+parts[1]).replace(/\s+/g,' ').trim());
  return {type:'comp',ps:{it,k:it.k},f,parts,ans,en:it.en,note:F.label,key:'P:'+it.id,hint,hinted,full,
    scene:{act:'shoot',zones:false,objs,need:1}};
}
/* The Atirador is a word game: every question is "shoot the right word" in a gap (owner, 2026-12-01). The order
   generators (genInstr: genDem / genColor / genPara; genScene) are kept, unused, for Estação, the orders game. */
function makeQuestion(f,pool,avoid){
  if((GAPS||isVerbForm(f)||isNounForm(f)||isPossForm(f))&&!isObj(f)){let q;const gen=isVerbForm(f)?genVerb:isNounForm(f)?genNoun:isPossForm(f)?genPoss:genGap;
    for(let i=0;i<8;i++){q=gen(f);if(q.key!==avoid&&!sess.recentKeys.includes(q.key))break}
    sess.recentKeys.push(q.key);if(sess.recentKeys.length>30)sess.recentKeys.shift();
    {const cf=CFG();if(cf&&cf.hint==='easy')q.hinted=true}
    if(q.vb)sess.lastVerb=q.vb.v;
    if(q.ps)sess.lastPossItem=q.ps.it.id;
    if(q.nb)sess.lastNounItem=q.nb.it.id;
    return q}
  if(isObj(f)){let q;for(let i=0;i<6;i++){q=genObj(f);if(q.key!==avoid&&!sess.recentKeys.includes(q.key))break}
    sess.recentKeys.push(q.key);if(sess.recentKeys.length>30)sess.recentKeys.shift();q.full=cap(q.parts[0]+q.ans+q.parts[1]);return q}
  let q=null;
  for(let tries=0;tries<8;tries++){
    q=genComp(f);
    if(q.key!==avoid&&!sess.recentKeys.includes(q.key))break;
  }
  sess.recentKeys.push(q.key);if(sess.recentKeys.length>30)sess.recentKeys.shift();
  {const cf=CFG();if(cf&&cf.hint==='easy')q.hinted=true} // Aprender: every question gives hints
  q.full=cap(q.parts[0]+q.ans+q.parts[1]);
  return q;
}

/* Estelar: Português — game script, part: PANEL / HUD: question panel, Por quê? explainer, HUD, toasts.
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= PANEL / HUD ================= */
function hl(q,cls){if(q.gap&&q.ans==='—')return `<b class="${cls||''}">—</b> `+esc(q.full); // no article: the sentence as said
  return esc(q.parts[0])+`<b class="${cls||''}">${esc(q.parts[0]===''?cap(q.ans):q.ans)}</b>`+esc(q.parts[1])}
/* ---------- friendly English explanation ---------- */
const GNAME={m:'masculine',f:'feminine'};
function splitWord(w){
  if(FORMS[w]&&FORMS[w].kind==='prep')return {prep:w};
  if(BASES[w])return {p:'',b:w};
  for(const p of ['em','de','por'])for(const b in BASES)if(C(p,b)===w)return {p,b};
  return null;
}
function whyWrong(w,q){
  const A=FORMS[q.ans];
  if(A.kind==='prep')return `<b>${esc(cap(w))}</b> means ${esc(PREPGLOSS[w]||'')}, which isn't the idea here.`;
  const x=splitWord(w);if(!x)return `<b>${esc(cap(w))}</b> doesn't fit here.`;
  const B=BASES[x.b],B0=BASES[A.b],why=[];
  if(x.p!==A.p){
    if(!A.p)why.push(`it adds the preposition <b>${x.p}</b>, but this sentence doesn't need one`);
    else if(!x.p)why.push(`it's missing the <b>${A.p}</b> that the verb needs`);
    else why.push(`it has <b>${x.p}</b> (${PREP_EN[x.p]}) inside, but here you need <b>${A.p}</b>`);
  }
  // isso / aquilo with the wrong preposition: the preposition is the reason (the other word is no mistake by itself)
  if(x.b!==A.b&&!(x.p!==A.p&&B.g==='n'&&B0.g==='n')){
    if(B.fam!==B0.fam&&B0.fam!=='art'&&B.fam!=='aq'&&B0.fam!=='aq'&&x.p===A.p&&B.g===B0.g)return `<b>${esc(cap(w))}</b>${x.p?` (${x.p} + ${x.b})`:''}: also fine. In everyday Brazilian speech <i>${B.fam==='est'?'este':'esse'}</i> and <i>${B0.fam==='est'?'este':'esse'}</i> are used for the same thing, so the game counts it as right.`;
    if(B.fam!==B0.fam&&B0.fam!=='art'&&(B.fam==='aq'||B0.fam==='aq'))why.push(`it's an ${B.fam==='est'?'est-':B.fam==='ess'?'ess-':'aquel-'} word, a different distance (aquele = far from both of you)`);
    else if(B.g==='n'&&B0.g!=='n')why.push(`it's the neutral form, and neutral words (isso, isto, aquilo) can never go in front of a noun`);
    else if(B.g!==B0.g&&q.noun)why.push(`it's ${GNAME[B.g]}, but <i>${esc(q.noun)}</i> is ${GNAME[B0.g]}`);
    else if(B.g!==B0.g)why.push(`it's ${GNAME[B.g]||'neutral'}, but you need the ${GNAME[B0.g]||'neutral'} form`);
    if(B.fam==='art'&&!!B.pl!==!!B0.pl)why.push(`it's ${B.pl?'plural':'singular'}, but there is ${B0.pl?'more than one':'only one'}`);
  }
  const eq=x.p?` (${x.p} + ${x.b})`:'';
  return `<b>${esc(cap(w))}</b>${eq}: ${why.join('; ')||'doesn\'t fit here'}.`;
}
function verbLine(q,p){
  const n=q.note||'';const i=n.indexOf(' = ');
  if(i<0)return esc(cap(n))+'.';
  const lhs=n.slice(0,i),rhs=n.slice(i+3);
  if(lhs===p)return `Here <b>${p}</b> means <i>${esc(rhs)}</i>.`;
  if(lhs.endsWith(' '+p))return `The verb <i>${esc(lhs.slice(0,-p.length-1))}</i> goes with <b>${p}</b> here: <i>${esc(lhs)}</i> = ${esc(rhs)}. That pairing is just how Portuguese builds it, so it's worth learning the verb and its preposition together as one chunk.`;
  return esc(n)+'.';
}
/* K1: the verb feedback lines from the pack ({v} = the order's verb) */
const VB=OBJC.VERBS||null;
const verbFill=(t,q)=>String(t||'').replace(/\{v\}/g,q.verb||'');
const verbTip=q=>VB?verbFill(VB.tip[q.act||'grab'],q):'';
/* K2: colour help: how the colour goes with this noun */
function colorWhy(q){
  const T=OBJC.COLOR_TIP,C=OCOL[q.col];if(!T||!C)return '';
  const f={m:C.m,f:C.f,en:C.en,phrase:esc(q.colAns),g:objG(q.f)==='f'?'feminine':'masculine'},fill=t=>t.replace(/\{(\w+)\}/g,(m,k)=>f[k]!=null?f[k]:m);
  return (q.colMiss?fill(T.why)+' ':'')+fill(C.m===C.f?T.same:T.agree);
}
function friendly(q){
  if(q.type==='obj'){const O=OBJ[q.f],todo=(q.col?colorWhy(q)+'</p><p>':'')+(VB?(q.verbMiss?verbFill(VB.why[q.act||'grab'],q)+' ':'')+verbFill(VB.todo[q.act||'grab'],q):''); // K1: what the verb asks; K2: the colour
    if(OBJC.WHY){const f={icon:O.icon,ans:esc(cap(q.ans)),full:esc(q.full),order:esc(q.en),w:esc(O.w),mean:esc(O.en),todo}; // the pack's own explanation
      return OBJC.WHY.replace(/\{(\w+)\}/g,(m,k)=>f[k]!=null?f[k]:m)}
    return `<h2>${O.icon} <span style="color:var(--ink)">${esc(cap(q.ans))}</span></h2><p class="ex-s"><b>${esc(q.full)}</b> · <i>${esc(q.en)}</i></p>
      <p><b>${esc(O.w)}</b> = ${esc(O.en)}. It's ${O.g==='f'?'feminine':'masculine'}, so “the ${esc(O.en)}” is <b>${esc(q.ans)}</b>.</p><p>${OBJC.GENDER_TIP}</p>
      <p>${todo||'<b>What to do:</b> fly into it to collect it. You can shoot the other bubbles, but shooting this one destroys it.'}</p><p class="sum">${esc(q.ans)} · ${esc(O.en)}</p>`}
  if(q.gap||q.scn)return gapWhy(q);
  if(q.vb)return verbWhy(q);
  if(q.nb)return nounWhy(q);
  if(q.ps)return possWhy(q);
  const a=q.ans,F=FORMS[a],out=[];
  out.push(`<h2>Por que <span style="color:var(--ink)">${esc(cap(a))}</span>?</h2><p class="ex-s"><b>${esc(q.full)}</b> · <i>${esc(q.en)}</i></p>`);
  if(q.type==='instr'){const v=q.full.split(' ')[0];if(ACTION[v])out.push(`<p><b>What to do:</b> ${ACTION[v]}</p>`)}
  if(F.kind==='prep'){
    out.push(`<p><b>Why ${a}?</b> In this sentence <b>${a}</b> means <i>${esc(q.gl||PREPGLOSS[a])}</i>.</p><p>${PREPTIP[a]}</p>`);
    if(a==='por'||a==='para')out.push(`<p><b>Handy trick:</b> <i>por</i> looks back at a cause or a route; <i>para</i> looks forward to a goal or a destination.</p>`);
  } else {
    const B=BASES[F.b];
    if(F.p)out.push(`<p><b>Why ${F.p}?</b> ${verbLine(q,F.p)}</p>`);
    else if(q.type==='instr'&&a!=='para'&&q.full.startsWith('Vá'))out.push(`<p><b>Why no contraction?</b> The preposition here is <i>para</i>, and <i>para</i> never merges with the next word: <i>para aquela</i>, not one word.</p>`);
    else out.push(`<p><b>Why no preposition?</b> ${q.note?esc(cap(q.note))+'. ':''}The word goes straight in, with nothing glued to the front.</p>`);
    if(B.fam==='art'){
      out.push(`<p><b>Why ${F.b}?</b> ${q.noun?`<i>${esc(q.noun)}</i> is ${GNAME[B.g]}`:`The noun is ${GNAME[B.g]}`}${B.pl?' and plural (there is more than one)':' and singular'}, so "the" is <b>${F.b}</b>.${q.color?` The colour word agrees with it too: <i>${esc(adj(q.color,B.g,B.pl))}</i>.`:''}</p>`);
    } else if(B.g==='n'){
      out.push(`<p><b>Why ${F.b}?</b> No noun comes after it. You're pointing at a thing or an idea without naming it, so you use the neutral form <b>${F.b}</b>. Neutral forms never go in front of a noun.</p><p>${FAMTIP[B.fam]}</p>`);
    } else {
      out.push(`<p><b>Why ${F.b}?</b> ${q.noun?`<i>${esc(q.noun)}</i> is ${GNAME[B.g]} (${B.g==='f'?'a':'o'} ${esc(q.noun)})`:`The noun is ${GNAME[B.g]}`}, so you need the ${GNAME[B.g]} form.</p><p>${FAMTIP[B.fam]}${q.zone?` In the game, that's the <b>${q.zone==='ai'?'AÍ':q.zone==='la'?'LÁ':'AQUI'}</b> zone.`:''}</p>`);
    }
    if(F.p)out.push(`<p><b>The glue:</b> <i>${F.p} + ${F.b}</i> always join into one word: <b>${a}</b>. You'd never write "${F.p} ${F.b}" as two words.</p>`);
  }
  if(q.type==='comp'){
    const others=q.scene.objs.map(o=>o.word).filter(w=>w!==a);
    if(others.length)out.push(`<p><b>Why not the others?</b></p><ul>${others.map(w=>'<li>'+whyWrong(w,q)+'</li>').join('')}</ul>`);
  }
  const x=explain(a);out.push(`<p class="sum">${esc(x.eq)}${x.txt?` <span style="font-family:'Exo 2',sans-serif;font-size:16px;color:var(--dim)">· ${esc(x.txt)}</span>`:''}</p>`);
  return out.join('');
}
/* Verbos (V): who the subject is, the ending rule (regular) or the verb's note (irregular), its four forms, and what
   each other tile goes with. Built from content/verbs-pt.js, in English like the rest of the pt course. */
function verbWhy(q){
  const VD=VERBDATA,{it,ans,v,p,g}=q.vb,P=VD.PERSONS[p],V=VD.VERBS[v]||{},R=g&&VD.RULES[g],i=VD.ORDER.indexOf(p);
  const sub=it.subj||P.pron.find(w=>new RegExp('(^|[^\\p{L}])'+w+'(?![\\p{L}])','iu').test(it.s.split('{_}')[0]))||P.label;
  const who=it.ag?`The subject is <b>a gente</b>: it means <i>we</i>, but grammatically it's like <i>ele</i>, so it takes the <b>você / ele / ela</b> form. Brazilians say it more than <i>nós</i> in conversation. <i>Nós ${esc(conj(v,'nos'))}</i> is correct too, but this sentence says <i>a gente</i>.`
    :`The subject is <b>${esc(sub)}</b>`+(VD.PRON_EN[sub.toLowerCase()]?` (${esc(VD.PRON_EN[sub.toLowerCase()])}).`:` → <b>${esc(P.label)}</b>.`);
  const out=[`<h2>Por que <span style="color:var(--ink)">${esc(ans)}</span>?</h2><p class="ex-s"><b>${esc(q.full)}</b> · <i>${esc(q.en)}</i></p>`,
    `<p><b>Who?</b> ${who}</p>`];
  const U=FORMS[q.f].se&&VD.USES[FORMS[q.f].se];
  if(U){const o=v==='ser'?'estar':'ser';  // Verbos 7: which verb, then the person
    out.push(`<p><b>Ser or estar?</b> This is ${esc(U.en)} → <b>${esc(v)}</b>.</p>`,
      v==='ser'?`<p>How or where someone is <i>right now</i> would be <b>estar</b> (<i>${esc(conj(o,p))}</i>).</p>`
               :`<p>What someone <i>is</i> (name, job, origin, personality) would be <b>ser</b> (<i>${esc(conj(o,p))}</i>).</p>`)}
  else if(R)out.push(`<p><b>The rule:</b> regular <b>${R.name}</b> verbs drop <i>${R.name}</i> (<i>${esc(v.slice(0,-2))}-</i>) and add the person's ending: ${esc(P.label)} <b>-${R.end[i]}</b> → <b>${esc(ans)}</b>.</p>`);
  else out.push(`<p><b>The rule:</b> <b>${esc(v)}</b> (${esc(V.en||'')}) is irregular: learn its forms by heart.</p>`);
  if(V.note&&!U)out.push(`<p>${esc(V.note)}</p>`);
  if(it.why)out.push(`<p>${esc(it.why)}</p>`);
  out.push(`<p>${VD.ORDER.map(x=>`${esc(VD.PERSONS[x].label)} <b${x===p?' style="color:var(--ink)"':''}>${esc(conj(v,x))}</b>`).join(' · ')}</p>`);
  const others=q.scene.objs.map(o=>o.word).filter(w=>w!==ans);
  if(others.length)out.push(`<p><b>Why not the others?</b></p><ul>${others.map(w=>{const x=VD.ORDER.find(y=>conj(v,y)===w);if(!x&&U){const o=v==='ser'?'estar':'ser',y=VD.ORDER.find(z=>conj(o,z)===w);
      if(it.also&&y===p)return `<li><b>${esc(w)}</b> (<b>${o}</b>): also fine here, so the game counts it as right.</li>`;
      return `<li><b>${esc(w)}</b> is <b>${o}</b>${y&&y!==p?`, and it goes with ${esc(VD.PERSONS[y].label)}`:''}.</li>`}
    return `<li><b>${esc(w)}</b> goes with ${esc(x?VD.PERSONS[x].label:'another person')}.</li>`}).join('')}</ul>`);
  if(p==='ele'&&!it.ag)out.push(`<p class="ex-s">In parts of Brazil you'll hear <i>tu</i>; in everyday speech it usually takes this same form (<i>tu ${esc(ans)}</i>). The game uses <i>você</i>.</p>`);
  out.push(`<p class="sum">${esc(FORMS[q.f].label)} <span style="font-family:'Exo 2',sans-serif;font-size:16px;color:var(--dim)">· ${esc(v)}, present tense</span></p>`);
  return out.join('');
}
/* Coisas (N): what the noun means and its gender; a gender question: which word goes with it and what it is made of;
   a meaning question: what each other tile means. Built from content/nouns-pt.js, in English like the rest of the pt course. */
function nounWhy(q){
  const ND=NOUNDATA,{n,g,kind}=q.nb,N=ND.NOUNS[n],F=FORMS[q.f],GN={m:'masculine',f:'feminine'};
  const out=[`<h2>Por que <span style="color:var(--ink)">${esc(q.ans)}</span>?</h2><p class="ex-s"><b>${esc(q.full)}</b> · <i>${esc(q.en)}</i></p>`,
    `<p><b>${esc(n)}</b> = ${esc(N.en)}. `+(g==='c'?`It takes <b>o</b> for a man and <b>a</b> for a woman: <i>o ${esc(n)} / a ${esc(n)}</i>.</p>`:`It's ${GN[g]}: <b>${esc(F.label)}</b>.</p>`)];
  if(N.note)out.push(`<p>${esc(N.note)}</p>`);
  if(kind==='g'){const tw=twinOf(q.ans),r=tw&&tw.row;
    if(r)out.push(`<p><b>${esc(r[0])} / ${esc(r[1])}</b> (${esc(r[2])}): <b>${esc(r[0])}</b> goes with masculine nouns, <b>${esc(r[1])}</b> with feminine ones. <i>${esc(n)}</i> is ${GN[g]}, so <b>${esc(q.ans)}</b>.</p>`);
    out.push(`<p>Words ending in <b>-o</b> are usually masculine and words ending in <b>-a</b> usually feminine; the others (and the exceptions, like <i>o dia</i>) you learn with their article.</p>`)}
  else{const others=q.scene.objs.map(o=>o.word).filter(w=>w!==q.ans);
    if(others.length)out.push(`<p><b>Why not the others?</b></p><ul>${others.map(w=>{const M=ND.NOUNS[w];return `<li><b>${esc(w)}</b>${M?' = '+esc(M.en):''}: doesn't fit this sentence.</li>`}).join('')}</ul>`)}
  out.push(`<p class="sum">${esc(F.label)} <span style="font-family:'Exo 2',sans-serif;font-size:16px;color:var(--dim)">· ${esc(N.en)}</span></p>`);
  return out.join('');
}
/* De quem é? (PO): what settles the answer (the thing, the owner, the word order or the preposition), then each other
   tile. Built from content/possess-pt.js, in English like the rest of the pt course. */
function possWhy(q){
  const PD=POSS,{it,k}=q.ps,a=q.ans,b=w=>`<b>${esc(w)}</b>`;
  const own=w=>Object.keys(PD.OWN).find(o=>PD.OWN[o].includes(w)),en=w=>PD.EN[own(w)||w]||'';
  const GN={m:'masculine, one',f:'feminine, one',mp:'masculine, more than one',fp:'feminine, more than one'};
  const out=[`<h2>Por que <span style="color:var(--ink)">${esc(a)}</span>?</h2><p class="ex-s"><b>${esc(q.full)}</b> · <i>${esc(q.en)}</i></p>`];
  const g=it.g||it.f.split(':')[2]||({seu:'m',sua:'f'})[a];
  if(k==='A'){const w=possThing(it);
    out.push(`<p>${b('The thing:')} <i>${esc(w)}</i> is ${GN[g]} → ${b(a)} (${esc(en(a))}). It doesn't matter if the owner is a man or a woman.</p>`,
      `<p>With the article it's also right: <i>${({m:'o',f:'a',mp:'os',fp:'as'})[g]} ${esc(a)} ${esc(w)}</i>.</p>`)}
  else if(k==='B')out.push(`<p>${b('The owner:')} <i>${esc(it.own)}</i> → ${b(a)} (${esc(en(a))}). It matches the owner, not the thing, and it comes after the thing.</p>`);
  else if(k==='C')out.push(`<p>${b('Before the thing:')} <i>seu / sua</i> goes there. <i>${esc(it.n)}</i> is ${GN[g]} → ${b(a)}.</p>`,
    `<p><i>dele / dela</i> (his / her) come after the thing: <i>${g==='f'?'a':'o'} ${esc(it.n)} dele</i>.</p>`);
  else if(k==='D')out.push(`<p>${b('Whose?')} The question tells you. ${b(a)} = ${esc(en(a))}.</p>`,
    own(a)?`<p>It also matches the thing, which is ${GN[g]}.</p>`:`<p>It doesn't change with the thing.</p>`);
  else out.push(`<p>${b(a)} = ${esc(en(a))}.</p>`,
    a==='comigo'?`<p><i>com</i> joins the pronoun: com + eu = ${b('comigo')}. For us, people say <i>com a gente</i>.</p>`
    :a==='mim'?`<p>After <i>para, de, por, sem…</i> the word for me is ${b('mim')}. Before a verb it's <i>eu</i>: <i>para eu fazer</i>. With <i>com</i> it's ${b('comigo')}.</p>`
    :a==='a gente'?`<p>In everyday Brazil, us after a preposition is ${b('a gente')}: <i>com a gente, para a gente</i> (de + a gente = <i>da gente</i>, por + a gente = <i>pela gente</i>). <i>Conosco</i> (with us) and <i>para nós</i> (for us) are correct too, but <i>conosco</i> already has <i>com</i> inside.</p>`
    :`<p>It matches the person: man or woman, one or more. After <i>com, para, de…</i> it doesn't change.</p>`);
  if(k==='C'||k==='B'||it.f==='pq:ele')out.push(`<p>In everyday Brazil <i>seu</i> usually means your, so for his / her people say ${b('dele / dela')}. In formal writing <i>seu</i> can also mean his / her.</p>`);
  const others=q.scene.objs.map(o=>o.word).filter(w=>w!==a),AG=['one masculine thing','one feminine thing','masculine things','feminine things'];
  out.push(`<p><b>Why not the others?</b></p><ul>${others.map(w=>{const same=own(w)&&own(w)===own(a);
    return `<li>${b(w)}${same?' goes with '+AG[PD.OWN[own(w)].indexOf(w)]:en(w)?' = '+esc(en(w)):''}${k==='C'&&PD.AFTER.includes(w)?'; it goes after the thing':''}.</li>`}).join('')}</ul>`);
  out.push(`<p class="sum">${esc(FORMS[q.f].label)}</p>`);
  return out.join('');
}
/* engine 'gaps': the explanation is written in the item (why) and the topic (gloss per word, tip), in the player's
   own language; marked data-ui-final so the on-screen translation leaves it alone. */
function gapWhy(q){
  const T=CONTENT.TOPICS[FORMS[q.f].topic],G2=T.gloss||{},none=T.noneName||'—',SC=T.scene;
  const why=q.gap?q.gap.why:SC.why[q.ans];
  const nm=w=>w==='—'?none:w,gl=w=>G2[w==='—'?'-':w];
  const others=[...new Set(q.scene.objs.map(o=>o.fit).filter(w=>w&&w!==q.ans))];
  const out=[`<div data-ui-final><h2>${esc(T.whyTitle||'Por quê?')} <span style="color:var(--ink)">${esc(nm(q.ans))}</span></h2>`,
    `<p class="ex-s"><b>${esc(q.full)}</b> · <i>${esc(q.en)}</i></p>`];
  if(q.type==='instr'&&SC.act)out.push(`<p><b>O que fazer:</b> ${esc(SC.act[q.scene.act])}</p>`);
  out.push(`<p>${esc(why)}</p>`);
  if(others.length&&Object.keys(G2).length)out.push(`<p><b>${esc(T.othersTitle||'E as outras?')}</b></p><ul>${others.map(w=>`<li><b>${esc(nm(w))}</b>${gl(w)?': '+esc(gl(w)):''}</li>`).join('')}</ul>`);
  if(T.tip)out.push(`<p>${esc(T.tip)}</p>`);
  out.push(`<p class="sum">${esc(nm(q.ans))} <span style="font-family:'Exo 2',sans-serif;font-size:16px;color:var(--dim)">· ${esc(T.name)}</span></p></div>`);
  return out.join('');
}
/* Guard (2026-12-01): on the owner's iPhone (landscape, Home Screen app) "Got it" closed the box and a second one
   opened. Not reproduced in Chromium or WebKit, so: no reopening while open or within 400 ms of a close, and the
   closing tap / click stops there (it never reaches Por quê? or the page handlers). */
const EX_REOPEN_MS=400;
function openExplain(){if(!canExplain()||G.explainOpen||now()-(G.exClosedAt||-1e9)<EX_REOPEN_MS)return;$('#exbody').innerHTML=friendly(G.q);$('#explain').classList.remove('hidden');G.explainOpen=true;sfx('ui');setTimeout(()=>{if(G.explainOpen)$('#exclose').focus({preventScroll:true})},20)}
function closeExplain(e){if(e&&e.cancelable)e.preventDefault();if(e)e.stopPropagation();
  if(G.explainOpen)G.exClosedAt=now();$('#explain').classList.add('hidden');G.explainOpen=false;
  const a=document.activeElement;if(a&&a.blur&&$('#explain').contains(a))a.blur()}
$('#whyb').onclick=openExplain;
$('#cont').onclick=()=>advance();$('#skipb').onclick=()=>skipRetry();
$('#tb-pause').onclick=()=>pauseGame();$('#tb-say').onclick=()=>replay();$('#tb-slow').onclick=()=>replay(true);$('#showtxt').onclick=()=>revealText();$('#tb-fs').onclick=()=>toggleFS();$('#exclose').onclick=closeExplain;
function renderPanel(kind){
  const q=G.q,p=$('#panel'),qt=$('#qtext'),qh=$('#qhint'),fb=$('#fb');
  p.className='';fb.innerHTML='';
  const hideText=MODE()==='audio'&&kind==='ask'&&!q.shown;
  if(kind==='ask'){
    const again=IS_TOUCH?'Toque 🔊 para ouvir de novo':'R / Y para repetir';
    if(hideText){qt.innerHTML='<span style="color:var(--cy)">Ouça a instrução</span> <span style="font-size:20px;color:var(--dim)">— '+again+'</span>';}
    else if(q.type==='comp')qt.innerHTML=esc(q.parts[0])+'<span class="blank">&nbsp;</span>'+esc(q.parts[1]);
    else qt.innerHTML=esc(cap(q.full));
    qh.textContent=q.hint?'('+q.hint+')':'';
    if(q.cue&&VB&&!hideText)qh.innerHTML='<span class="qtag" style="color:var(--cy)">'+esc(VB.intro)+'</span>'+(q.hint?' <span>'+esc('('+q.hint+')')+'</span>':''); // K1: first shoot order
    // fill the gap: say what to do, so the sentence's own verb is never taken as the order
    // instruction: what the order makes you do (shoot / fly to it), so the action is clear before you act; the
    // choice (which object) is still yours. Not in steps without hints (Chefe).
    {const cf=CFG();if(!hideText&&q.type==='instr'&&!(cf&&cf.hint==='none')){
      const cue=q.scene.act==='shoot'?'🎯 Atire no alvo':q.scene.objs.some(o=>o.kind==='orb'&&o.isT)?'🚀 Voe até a energia':'🚀 Voe até o alvo';
      qh.innerHTML='<span class="qtag" style="color:var(--cy)">'+cue+'</span>'+(q.hint?' <span>'+esc('('+q.hint+')')+'</span>':'')}}
    if(!hideText&&q.type==='comp')qh.innerHTML='<span class="qtag" style="color:var(--cy)">🎯 Complete a frase: atire na palavra</span>'+(q.hint?' <span>'+esc('('+q.hint+')')+'</span>':'');
    if(hideText&&q.type==='comp'){qt.innerHTML='<span style="color:var(--cy)">Ouça a frase</span> <span style="font-size:20px;color:var(--dim)">— complete a lacuna · '+again+'</span>'}
    if(hideText&&sess&&sess.ouvirTip&&sess.qi===1)qh.innerHTML='<span style="color:var(--ink)">'+(q.type==='obj'?'Ouça e voe até o que pedirem':q.type==='comp'?'Ouça e atire na palavra que falta':'Ouça e faça o que pedirem')+'</span>';
  } else if(kind==='writing'){
    qt.innerHTML='<span style="color:var(--cy)">✍️ Escreva o nome do objeto</span>';qh.textContent='';
  } else if(kind==='collect'){
    qt.innerHTML=hl(q);qh.textContent='';fb.innerHTML=`<div class="en">${esc(q.en)}</div>`;
  } else if(kind==='variant'){ // est- / ess- swapped: right for the run (E12)
    const w=G.variantObj?G.variantObj.fit:'';p.className='ok';qt.innerHTML=hl(q);qh.textContent='';
    fb.innerHTML=`<div class="eq g">✔ ${esc(cap(w))} também vale <span class="en">· a frase usa ${esc(q.ans)}</span></div><div class="en">${esc(q.en)}</div>`;
  } else if(kind==='ok'||kind==='retryok'){
    p.className='ok';qt.innerHTML=hl(q);qh.textContent='';
    fb.innerHTML=q.type==='obj'?`<div class="eq g">✔ ${esc(q.colAns||q.ans)} <span class="en">· ${esc(OBJ[q.f].en)}</span></div><div class="en">${esc(q.en)}</div>`:`<div class="eq g">✔ ${esc(q.vb||q.nb?cap(q.ans)+' · '+q.note:explain(q.ans).eq)}</div><div class="en">${esc(q.en)}</div>`; // the sentence stays above; here the word and the whole sentence's translation
  } else if(kind==='bad'){
    p.className='bad';qt.innerHTML=hl(q);qh.textContent='';
    // one line: what went wrong and what is right (details live in "Por quê?")
    const o=G.wrongObj,right=`<span class="g">✔ ${esc(q.colAns||q.ans)}</span>`,rule=q.note?` <span class="rule">· ${esc(q.note)}</span>`:'';let line;
    if(!o)line=`<span class="r">⏱ Tempo esgotado</span> &nbsp;${right}`;
    else if(G.wrongKind==='verb')line=`<span class="r">✘ ${esc(verbTip(q))}</span> &nbsp;${right}`; // K1: right object, wrong action
    else if(G.wrongKind==='action')line=`<span class="r">✘ Não atire — ${q.scene.objs.some(c=>c.kind==='orb'&&c.isT)?'voe até a energia':'voe até o alvo'}.</span>`;
    else line=`<span class="r">✘ ${esc(q.type==='comp'?o.word:(o.desc||o.word||''))}</span> &nbsp;${right}${rule}`;
    // how to continue: shown only for the first few misses
    const n=S.meta.missTips||0,tip=n<3?`<div class="tip">${IS_TOUCH?'Acerte o alvo marcado, ou toque em Pular.':'Acerte o alvo marcado para continuar.'}</div>`:'';
    if(n<3)S.meta.missTips=n+1;
    fb.innerHTML=`<div>${line}</div><div class="en">${esc(q.en)}</div>${tip}`;
    if(MODE()!=='text')speak([q.full]);
  }
  $('#tbar').classList.toggle('hidden',!(isFinite(q.limit)&&kind==='ask'));
  $('#showk').textContent=lastPad?'LB':'T';$('#showtxt').classList.toggle('hidden',!hideText);
}
function updHud(){
  if(!sess)return;
  $('#score').textContent=sess.score;
  const mult=1+Math.min(3,Math.floor(sess.combo/3)*0.5);
  $('#combo').textContent='x'+mult.toFixed(1)+' · '+sess.combo;
  $('#qn').textContent=Math.min(sess.qi,sess.N)+'/'+sess.N;
  // the run label wraps only after a ' · ' (each part stays whole), so it fits beside the question panel
  $('#mlab').textContent=sess.label().split(' · ').map(t=>t.replace(/ /g,' ')).join(' · ');
}
function toast(msg,cls){const t=document.createElement('div');t.className='toast '+(cls||'');t.textContent=msg;$('#toasts').appendChild(t);setTimeout(()=>t.remove(),3800)}

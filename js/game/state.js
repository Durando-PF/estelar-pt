/* Estelar: Português — game script, part: GAME STATE: run lifecycle, cargo bubble stream, answers, miss classification, write screen.
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= GAME STATE ================= */
const cv=$('#cv'),ctx=cv.getContext('2d');let K=1;
const G={state:'menu',q:null,trail:[],objs:[],bullets:[],parts:[],pops:[],player:{x:640,y:640},shake:0,cd:0,phase:'',pt:0,warp:0};
let sess=null;
const ZY={la:232,ai:362,aqui:492},ZSC={la:0.66,ai:0.92,aqui:1.18};
/* ---------- STREAM: cargo bubbles flow down continuously; orders follow each other without pauses ---------- */
const STREAM_SPEED=70,STREAM_TARGET_GAP=1.6; // px/s (x game speed); seconds before another target may be sent
function streamWords(pool){ // what floats by: the run's words plus other objects for variety
  const extra=shuffle(Object.keys(OBJ).filter(k=>!pool.includes(k)));
  return pool.concat(extra.slice(0,Math.max(0,16-pool.length)));
}
/* K2: in colour steps every bubble is filled with a colour (o.cname). For a colour order the same object comes in the
   asked colour (the target) and at least once in another (the decoy), so the colour word matters. */
const colorsOn=()=>{const cf=CFG();return !!(cf&&cf.colors)&&Object.keys(OCOL).length>1};
const isTarget=(o,q)=>!!q&&o.fit===q.f&&(!q.col||o.cname===q.col);
function bubbleColor(k){
  if(!colorsOn())return null;
  const q=G.q,cs=Object.keys(OCOL);
  if(q&&q.col&&k===q.f){
    const same=G.objs.filter(o=>o.kind==='bubble'&&!o.dead&&!o.done&&o.fit===k);
    if(!same.some(o=>o.cname===q.col))return q.col;              // the target first
    if(!same.some(o=>o.cname&&o.cname!==q.col))return pick(cs.filter(c=>c!==q.col)); // then a decoy
  }
  return pick(cs);
}
function spawnBubble(k,y,cname){
  const near=G.objs.filter(o=>o.kind==='bubble'&&!o.dead&&o.y<y+110&&o.y>y-110);
  let x=0;for(let i=0;i<12;i++){x=110+rnd()*1060;if(near.every(o=>Math.abs(o.x0-x)>105))break}
  const cn=cname!==undefined?cname:bubbleColor(k);
  const o={kind:'bubble',icon:OBJ[k].icon,color:cn?OCOL[cn].hex:'#7fd8ff',cname:cn,x,x0:x,y,ty:y,vy:STREAM_SPEED*(0.85+rnd()*0.3),fit:k,word:objName(k),desc:cn?colPhrase(cn,k):objName(k),
    isT:false,touch:true,ph:rnd()*6.28,sc:1,r:BASER.bubble,ang:0,spin:0,bob:rnd()*6.28,dead:false,done:false,dim:false,flash:0,alpha:1,zone:'ai'};
  o.isT=isTarget(o,G.q);
  G.objs.push(o);if(o.isT)G.stream.lastTarget=G.stream.t;return o;
}
function streamStart(){
  const cf=CFG();
  G.stream={t:0,next:0,lastTarget:-99,max:(cf&&cf.bubbles)||12,words:streamWords(sess.poolFn())};
  G.objs=[];
  const n=Math.round(G.stream.max*0.6);
  for(let i=0;i<n;i++)spawnBubble(i===0||(i===1&&G.q.col)?G.q.f:pick(G.stream.words.filter(k=>k!==G.q.f)),-40+i*(420/n));
}
function streamTick(dt){
  const S_=G.stream,q=G.q;S_.t+=dt;
  const alive=G.objs.filter(o=>!o.dead&&!o.done);
  const transit=(H+120)/(STREAM_SPEED*ST.gs);
  if(alive.length<S_.max&&S_.t>=S_.next){
    const hasT=alive.some(o=>o.isT&&o.y<520);
    let k;
    const decoy=q.col&&!alive.some(o=>o.fit===q.f&&!o.isT&&o.y<520); // K2: the same object in another colour
    if(!hasT&&S_.t-S_.lastTarget>STREAM_TARGET_GAP)k=q.f;
    else if(decoy)k=q.f;
    else{const n=w=>alive.filter(o=>o.fit===w).length,ws=S_.words.filter(w=>w!==q.f&&n(w)<2); // at most 2 of a word on screen
      k=ws.length?pick(ws.concat(ws.filter(memDue))):q.f} // due words float by more often
    spawnBubble(k,-50);
    S_.next=S_.t+transit/S_.max*(0.6+rnd()*0.8);
  }
  G.objs=G.objs.filter(o=>o.y<H+70&&!(o.dead&&o.flash<=0));
}
function streamOrder(q){ // a new order: bubbles already on screen may now be targets
  for(const o of G.objs)if(o.kind==='bubble'){o.isT=isTarget(o,q);o.dim=false;o.touch=true}
  if(!G.objs.some(o=>o.isT&&!o.dead&&o.y<520))G.stream.lastTarget=-99; // send one soon
}
function bounce(o){ // a bubble touched the ship by accident: it bounces off the shield, nothing is counted
  o.ghost=true;o.flash=0.2;o.x0+=o.x<G.player.x?-60:60;sfx('ping');
}
const BASER={bubble:42,ship:34,asteroid:34,station:44,base:44,box:30,container:34,sat:30,ring:40,portal:42,nebula:50,planet:44,anomaly:32,orb:13,pod:38};
// fxAuto (B3, AUDIT_2026-12-02): Leves switched on by perfCheck (render.js) on a slow device, for this session only and
// never saved; ST.quality is only ever the player's own choice. HQ() is what the graphics actually use.
let fxAuto=false;
const HQ=()=>ST.quality!=='low'&&!fxAuto;

// Ouvir needs a voice: the recordings (B1, AUDIT_2026-12-02: a phone with no system voice in the course's language, or
// an iPhone whose voice list is still empty right after launch, still has them), else a device voice
const hasVoice=()=>recOn()||(TTS.ok&&TTS.voices.length>0);
// E12 (owner, 2026-11-29): este/esta/isto and esse/essa/isso are interchangeable in everyday Brazilian speech.
// A swap (same preposition, same gender, same noun) is a variant: right for the run, logged 'variant'. Pure.
// also: 1 on a Verbos 7 sentence: the other of ser / estar is right too (same person), counted the same way.
function isVariant(q,o){
  if(!q||!o||!o.fit||o.isT||(q.type!=='comp'&&q.type!=='instr'))return false;
  if(q.vb)return !!q.vb.it.also&&o.fit===conj(q.vb.v==='ser'?'estar':'ser',q.vb.p);
  const A=FORMS[q.ans],X=FORMS[o.fit];if(!A||!X||A.kind!=='word'||X.kind!=='word')return false;
  const fa=BASES[A.b].fam,fx=BASES[X.b].fam;
  if(!((fa==='est'&&fx==='ess')||(fa==='ess'&&fx==='est')))return false;
  if(A.p!==X.p||BASES[A.b].g!==BASES[X.b].g)return false;
  return q.type!=='instr'||!q.noun||o.noun===q.noun||(!o.noun&&o.parent&&o.parent.noun===q.noun);
}
function startRun(mode,arg){
  let poolFn,label,cfg=null,step=null;
  if(mode==='step'){
    step=STEP[arg];mapUnit=step.unit.id;const p=stepPool(step);poolFn=()=>p;label=()=>gameTag(step.unit.game)+step.unit.title+' · '+step.name;
    cfg={n:step.n,hint:step.hint,opts:step.opts,mode:step.mode,write:step.write||0,bubbles:step.bubbles||null,
      verbs:step.unit.game==='objects'&&step.type!=='aprender'&&!((step.write||0)>=1)}; // K1: Carga orders mix grab / shoot after Aprender (Escrever: write, then grab)
    cfg.colors=cfg.verbs; // K2: coloured bubbles and colour orders on the same steps
    if(cfg.mode==='audio'&&!hasVoice()){cfg.mode=null;setTimeout(()=>toast('Sem voz em português neste aparelho: o texto fica visível. Veja Configurações → Voz.'),300)}
  }
  else if(mode==='review'){
    const p=reviewPool(arg);poolFn=()=>p;label=()=>gameTag(arg)+'Revisão de hoje · '+GAME_NAME[arg];
    cfg={n:Math.min(15,Math.max(6,p.length+2)),hint:'auto',opts:null,mode:null,write:arg==='objects'?0.2:0,verbs:arg==='objects',colors:arg==='objects'};
  }
  else if(mode==='campaign'){poolFn=campaignPool;label=()=>'Campanha · Nível '+S.unlocked}
  else if(mode==='level'){const p=levelForms(arg);poolFn=()=>p;label=()=>'Nível '+arg+(arg===8?' · misturado':'')}
  else if(mode==='custom'){const p=S.custom.slice();poolFn=()=>p;label=()=>'Seleção · '+p.length+' estruturas'}
  else {const p=weakest();poolFn=()=>p;label=()=>'Pontos fracos · '+p.slice(0,4).join(', ')+(p.length>4?'…':'')}
  const ouvirTip=!!(cfg&&cfg.mode==='audio'&&!S.meta.ouvirTold); // the first Ouvir run explains the task once
  sess={mode,arg,poolFn,label,cfg,step,xp:0,qi:0,N:cfg?cfg.n:+ST.len,score:0,combo:0,maxCombo:0,correct:0,answered:0,rts:[],hist:[],missed:{},retest:[],recentKeys:[],lastF:null,time:0,lastActive:mode==='campaign'?activeForms(Math.min(S.unlocked,7)).length:null,ouvirTip};
  if(ouvirTip){S.meta.ouvirTold=1;save()}
  G.state='play';G.objs=[];G.stream=null;G.bullets=[];G.parts=[];G.pops=[];G.player={x:640,y:640};G.sel=null;placePlayer();
  showScreen(null);$('#hud').classList.remove('hidden');updHud();
  TTS.spoke=false;TTS.recSpoke=false;nextQuestion();if(TTS.spoke&&!TTS.recSpoke)TTS.primed=true;else if(TTS.spoke)primeSpeech();else primeVoice();updRotate();showHint(); // B2: a recorded first line still unlocks the device voice (its fallback)
}
function weakest(){
  const tried=ALLFORMS.filter(f=>fs(f).att>0);
  const score=f=>{const r=fs(f);return recentAcc(r,10)*0.7+r.box/5*0.3-Math.min(0.3,confCount(f)/20)};
  let out=tried.sort((a,b)=>score(a)-score(b)).filter(f=>!knownForm(f)).slice(0,6);
  if(out.length<3)out=campaignPool().sort((a,b)=>fs(a).box-fs(b).box).slice(0,6);
  return out;
}
function nextQuestion(){
  if(sess.qi>=sess.N){endRun();return}
  if(sess.qi>0)hideHint();
  sess.qi++;
  const pool=sess.poolFn();
  const pk=pickForm(pool);
  const q=makeQuestion(pk.f,pool,pk.avoid);sess.lastF=pk.f;
  q.hits=0;q.firstRt=null;q.limit=computeLimit(q);
  G.q=q;G.trail=[];G.fireTap=false;G.phase='arrive';G.pt=0;G.warp=1;$('#cont').classList.add('hidden');$('#whyb').classList.add('hidden');$('#skipb').classList.add('hidden');$('#showtxt').classList.add('hidden');$('#tfill').style.width='100%';
  const cw=CFG()&&CFG().write;if(q.type==='obj'&&q.act!=='shoot'&&cw&&rnd()<cw)q.writeFirst=true; // write first, then grab it
  if(q.type==='obj'&&q.act==='shoot'&&!S.meta.shootTold&&OBJC.VERBS){q.cue=true;S.meta.shootTold=1;save()} // K1: the first shoot order, once
  if(q.scene.stream){if(G.stream)streamOrder(q);else streamStart()}
  else{G.stream=null;buildObjs(q)}
  renderPanel(q.writeFirst?'writing':'ask');updHud();
  if(!q.writeFirst)speakQ(q);
}
function computeLimit(q){
  if(ST.timed!=='adaptive')return Infinity;
  const r=fs(q.f),h=sess.hist.slice(-10),acc=h.length?h.reduce((a,b)=>a+b,0)/h.length:0.5;
  const avgRt=sess.rts.length?sess.rts.slice(-10).reduce((a,b)=>a+b,0)/Math.min(10,sess.rts.length):10;
  let L=34-r.box*3-acc*9-(avgRt<4?3:0);
  if(q.type==='instr')L+=4;if(MODE()==='audio')L+=4;
  return clamp(L,8,34)/ST.gs;
}
function buildObjs(q){
  const sc=q.scene;const slots={la:shuffle([220,480,740,1000]),ai:shuffle([220,480,740,1000]),aqui:shuffle([220,480,740,1000])};
  const zlist=['la','ai','aqui'];
  G.objs=[];
  const main=sc.objs.filter(o=>o.kind!=='orb');
  if(!sc.zones&&q.type==='instr'){ // colour scenes: spread over all rows
    const all=shuffle(zlist.flatMap(z=>[220,480,740,1000].map(x=>({z,x}))));
    main.forEach((o,i)=>{o.zone=all[i].z;o.x=all[i].x});
  }
  main.forEach(o=>{
    if(q.type==='instr'){if(sc.zones){o.x=slots[o.zone].pop()}o.x+=(rnd()-0.5)*40}
    o.ty=q.type==='comp'?o.y:ZY[o.zone]+(rnd()-0.5)*16;
    o.sc=q.type==='comp'?1:sc.zones?ZSC[o.zone]:0.95;
  });
  sc.objs.forEach((o,i)=>{
    if(o.kind==='orb'){o.sc=o.parent.sc;o.dx=(BASER[o.parent.kind]*o.parent.sc+22);o.x=o.parent.x+o.dx;o.ty=o.parent.ty}
    o.r=BASER[o.kind]*o.sc;if(o.kind==='pod')o.rw=tileW(o)/2;o.y=-90-i*30;o.vy=0;o.ang=rnd()*6.28;o.spin=(rnd()-0.5)*1.2;o.bob=rnd()*6.28;
    o.dead=false;o.done=false;o.dim=false;o.flash=0;o.alpha=1;
    if(o.kind==='asteroid'){o.verts=[];const n=10;for(let k=0;k<n;k++)o.verts.push(0.75+rnd()*0.3)}
    G.objs.push(o);
  });
  G.sel=null;
  if(q.type==='comp')G.objs.forEach((o,i)=>{if(o.kind==='pod'){o.lx=o.x;o.lty=o.ty;o.lrw=o.rw;o.ord=i}}); // sideways places (UP: placeTiles)
  placeTiles(); // upright: one column between the panel and the ship
  prepPics(G.objs); // painted pictures: bake this question's sprites now, not mid-flight
}
/* ---------- was a miss a Portuguese choice, or just aim / a collision? ----------
   Pure function so it can be tested. Returns 'language' | 'action' | 'aim'.
   - Shooting when the order was to fly in (or collect) = 'action' (misread the verb).
   - A shot that hit something with the real target directly behind it = 'aim' (blocked).
   - Touching something while not moving (it landed on you) = 'aim'.
   - Touching something you were not heading for (passing over it) = 'aim'.
   - Otherwise the player chose it = 'language'. */
function classifyMiss(m){
  if(m.how==='shot'){
    if(m.act!=='shoot')return 'action';
    if(m.targets.some(t=>Math.abs(t.x-m.bulletX)<t.r&&t.y<m.o.y))return 'aim';
    return 'language';
  }
  const dx=m.p.x-m.p0.x,dy=m.p.y-m.p0.y,len=Math.hypot(dx,dy);
  if(len<8)return 'aim';
  let best=null,bestA=Infinity;
  for(const c of m.candidates){
    const cx=c.x-m.p0.x,cy=c.y-m.p0.y,cl=Math.hypot(cx,cy)||1;
    const a=Math.acos(clamp((dx*cx+dy*cy)/(len*cl),-1,1));
    if(a<bestA){bestA=a;best=c.id}
  }
  return best===m.oid?'language':'aim';
}
function missInfo(o,how,bx){
  const q=G.q,p={x:G.player.x,y:G.player.y},t=now();
  let p0=p;for(const e of G.trail){if(t-e.t<=350){p0=e;break}}
  return {how,act:q.scene.act,bulletX:bx,o:{x:o.x,y:o.y},p0,p,oid:G.objs.indexOf(o),
    targets:G.objs.filter(c=>c.isT&&!c.done&&!c.dead&&c.kind!=='orb').map(c=>({x:c.x,y:c.y,r:c.r})),
    candidates:G.objs.map((c,i)=>({c,i})).filter(({c})=>c.touch&&!c.dead&&!c.done&&!c.dim).map(({c,i})=>({x:c.x,y:c.y,id:i}))};
}
function logAttempt(q,r,o){
  const rt=q.t0?(now()-q.t0)/1000:0;
  SV.pushLog(S,{t:Date.now(),m:q.type==='obj'?'objects':'shooter',f:q.f,k:q.key,qt:q.type,mod:MODE(),r,rt:Math.round(rt*100)/100,ch:o?(o.fit||o.word||null):null,s:sess&&sess.step?sess.step.id:undefined});
}
function aimMiss(o,how){
  logAttempt(G.q,'aim',o);S.events.aim++;
  o.flash=0.35;if(how==='touch')o.ghost=true;
  pop(o.x,o.y-30,'desvio','#9a9cc8');sfx('ping');
  if(!sess.aimTold){sess.aimTold=true;toast("Bumps and blocked shots don't count as Portuguese mistakes.")}
}
function answer(o,how,bx){
  if(!(G.phase==='active'||G.phase==='retry'))return;
  const q=G.q,rt=(now()-q.t0)/1000;
  if(q.type==='obj'&&how==='shot'&&q.act!=='shoot'){objShot(o);return}
  if(q.type==='obj'&&q.act==='shoot'){ // K1 shoot order: ATIRAR at the target; flying into it is the wrong verb
    if(how==='shot'&&!o.isT&&G.phase==='retry'){o.dead=true;boom(o.x,o.y,'#7fd8ff',o.r*0.8);sfx('boom');return} // retry: clear freely
    if(how==='touch'){
      if(!o.isT||G.phase==='retry'||classifyMiss(missInfo(o,'touch'))==='aim'){bounce(o);return}
      if(q.firstRt==null)q.firstRt=rt;
      bounce(o);wrong(o,how,'verb');return;
    }
  }
  if(q.scene.stream&&how==='touch'&&!o.isT){ // many bubbles pass the ship: only flying at a wrong one is a choice
    if(G.phase==='retry'){bounce(o);return}
    if(classifyMiss(missInfo(o,'touch'))==='aim'){bounce(o);return}
  }
  const actOk=how==='shot'?q.scene.act==='shoot':q.scene.act==='touch';
  if(!(o.isT&&actOk)){
    let kind='language';
    if(G.phase==='active'&&(q.type==='instr'||q.type==='obj')){kind=classifyMiss(missInfo(o,how,bx));if(kind==='aim'){aimMiss(o,how);return}}
    if(kind==='language'&&q.type==='obj'&&q.col&&o.fit===q.f)kind='color'; // K2: right object, wrong colour
    if(q.firstRt==null)q.firstRt=rt;
    if(actOk&&isVariant(q,o)){ // este <-> esse: right for the run, no memory either way (E12)
      o.done=true;if(how==='shot'){boom(o.x,o.y,o.color,o.r);sfx('boom')}else{sparkle(o.x,o.y,o.color);sfx('get')}
      if(o.parent)o.parent.done=true;G.variantObj=o;resolve(true);return}
    wrong(o,how,kind);return;
  }
  if(q.firstRt==null)q.firstRt=rt;
  {
    o.done=true;
    if(how==='shot'){boom(o.x,o.y,o.color,o.r);sfx('boom')}else{sparkle(o.x,o.y,o.color);sfx('get')}
    if(o.parent){o.parent.done=true}
    if(sess.gold&&G.phase==='active'&&!q.recorded)goldShot(o);
    q.hits++;
    if(q.hits<q.scene.need){pop(o.x,o.y-30,'1/'+q.scene.need,'#fff');return}
    resolve();
  }
}
function resolve(variant){
  const q=G.q,first=G.phase==='active'&&!q.recorded;
  chargeSeen(q);
  if(first){
    q.recorded=true;const rt=q.firstRt;
    logAttempt(q,variant?'variant':'ok',variant?G.variantObj:null);
    const wasM=knownForm(q.f);
    if(!variant)record(q.f,true,rt,null,q.hinted);else save(); // a variant changes no memory, stats or confusions
    if(q.type==='obj'){recordVerb(q,true,rt);recordColor(q,true,rt)}
    gainXP(wasM?XP.mastered:XP.correct);
    sess.correct++;sess.answered++;sess.combo++;sess.maxCombo=Math.max(sess.maxCombo,sess.combo);sess.rts.push(rt);sess.hist.push(1);
    const mult=1+Math.min(3,Math.floor(sess.combo/3)*0.5);
    const pts=Math.round((100+Math.max(0,Math.round(60*(1-rt/8))))*mult);
    sess.score+=pts;pop(G.player.x,G.player.y-50,'+'+pts,'#4dff9a');
  }
  sfx('ok');
  G.phase='resolved';G.pt=0;G.resDelay=(first?1.9:1.2)/Math.sqrt(ST.gs);
  renderPanel(variant?'variant':first?'ok':'retryok');updHud();showWhy();$('#cont').classList.toggle('hidden',ST.adv!=='space');
  if(ST.readFull)speak([q.full]); // the whole sentence again (Carga too: the stream waits for it, render.js)
  if(q.scene.stream)$('#cont').classList.add('hidden');
}
function wrong(o,how,kind){
  const q=G.q;kind=o?(kind||'language'):'timeout';
  if(o){
    if(o.isT){o.flash=0.6}
    else if(how==='shot'){o.dead=true;boom(o.x,o.y,'#777',o.r*0.7);G.objs.forEach(c=>{if(c.parent===o){c.parent=null}})}
    else{o.dim=true;o.touch=false}
  }
  G.shake=0.35;sfx('bad');
  if(G.phase==='active'){
   if(!q.recorded){ // a question's Portuguese result is recorded once
    q.recorded=true;
    const rt=q.firstRt||((now()-q.t0)/1000);
    logAttempt(q,kind,o);
    // only Portuguese errors (wrong form, or wrong action = misread verb) affect mastery
    if(kind==='timeout'){S.events.timeout++;save()}
    else if(kind==='color'){q.colMiss=true;S.events.color=(S.events.color||0)+1;recordColor(q,false,rt)} // K2: never on the noun or the verb
    else if(kind==='verb'){q.verbMiss=true;S.events.verb=(S.events.verb||0)+1;recordVerb(q,false,rt)} // K1: right object, wrong verb: never on the noun
    else{if(kind==='action')S.events.action++;record(q.f,false,rt,kind==='language'&&o?o.fit||o.word:null)}
    sess.answered++;sess.combo=0;sess.rts.push(rt);sess.hist.push(0);
    sess.score=Math.max(0,sess.score-25);
    if(kind!=='verb'&&kind!=='color')sess.missed[q.f]=(sess.missed[q.f]||0)+1; // a verb miss: the word itself was right
    sess.retest.push({f:q.f,due:sess.qi+2+Math.floor(rnd()*3),avoid:q.key});
    pop(o?o.x:640,(o?o.y:400)-30,'-25','#ff5a6e');
   }
    G.phase='retry';G.wrongObj=o;G.wrongHow=how;G.wrongKind=kind;
    renderPanel('bad');updHud();showWhy();
  }
}
/* ---------- Unidade 0: shooting bubbles, writing the object's name ---------- */
function objShot(o){
  const q=G.q,b=G.lastBullet;
  if(!o.isT){o.dead=true;boom(o.x,o.y,'#7fd8ff',o.r*0.8);sfx('boom');return} // other bubbles: free to clear
  if(b&&b.aim!==o){aimMiss(o,'shot');return} // it drifted into a shot aimed elsewhere: not your fault
  o.dead=true;o.flash=0;boom(o.x,o.y,'#ff5a6e',o.r*1.2);sfx('bad');G.shake=0.4;
  logAttempt(q,'destroy',o);S.events.destroy=(S.events.destroy||0)+1;
  if(q.verbs&&G.phase==='active'&&!q.recorded){q.verbMiss=true;recordVerb(q,false,(now()-q.t0)/1000)} // K1: a grab order shot = the wrong verb (the noun is still written)
  sess.score=Math.max(0,sess.score-25);sess.combo=0;pop(o.x,o.y-30,'-25','#ff5a6e');updHud();
  if(q.firstRt==null)q.firstRt=(now()-q.t0)/1000;
  openWrite('destroy');
}
const normW=s=>String(s).toLowerCase().replace(/[.!?,;:"]+/g,' ').replace(/\s+/g,' ').trim();
const plainW=s=>normW(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'');
// Grade a written object name. Returns {ok, accent?, why?, chosen?}. Pure, so tests can call it.
function gradeWrite(typed,k){
  const want=objName(k),O=OBJ[k],t=normW(typed);
  if(t===want)return {ok:true};
  if(plainW(t)===plainW(want))return {ok:true,accent:true};
  if(!HASART){ // no articles to learn (English): the word alone; a leading the / a / an is fine
    const w=normW(t.replace(/^(the|an?) /,''));if(w===want)return {ok:true};
    const other=Object.keys(OBJ).find(x=>x!==k&&plainW(OBJ[x].w)===plainW(w));
    return {ok:false,chosen:other||null,why:other?`${OBJ[other].w} = ${OBJ[other].en}`:''};
  }
  const sp=t.split(' '),art=sp.length>1?sp[0]:'',noun=sp.length>1?sp.slice(1).join(' '):t;
  const gender=O.g==='f'?'feminine':'masculine';
  if(plainW(noun)===plainW(O.w))return {ok:false,why:art?`${O.w} is ${gender}: ${want}`:`Don't forget the article: ${want}`};
  const other=Object.keys(OBJ).find(x=>x!==k&&plainW(OBJ[x].w)===plainW(noun));
  return {ok:false,chosen:other||null,why:other?`${objName(other)} = ${OBJ[other].en}`:''};
}
function openWrite(reason){
  const q=G.q;
  G.writeOpen=true;G.writeAt=now();G.write={reason,typed:[],tiles:IS_TOUCH||lastPad,res:null};
  $('#write').classList.toggle('boom',reason==='destroy');
  $('#wr-title').textContent=reason==='destroy'?'💥 Você destruiu a carga!':'✍️ Escreva o nome';
  $('#wr-icon').textContent=OBJ[q.f].icon;
  const WH=OBJC.WRITE_HINT||{destroy:'escreva o nome para reconstruir, com o ou a',write:'com o ou a'}; // the pack's (English: no article)
  $('#wr-sub').textContent='('+OBJ[q.f].en+') — '+(reason==='destroy'?WH.destroy:WH.write);
  if(q.verbMiss)$('#wr-sub').textContent=verbTip(q)+' · '+$('#wr-sub').textContent; // K1: what the verb meant
  $('#qtext').innerHTML='<span style="color:var(--cy)">✍️</span>';$('#qhint').textContent='';$('#fb').innerHTML='';
  $('#whyb').classList.add('hidden');$('#skipb').classList.add('hidden');
  $('#write').classList.remove('hidden');renderWrite();
}
function writeTiles(k){
  const pool=sess.poolFn().filter(x=>x!==k&&isObj(x));
  const nouns=shuffle([k,...shuffle(pool).slice(0,3)]);
  return {arts:HASART?[OBJART.m,OBJART.f]:[],nouns:nouns.map(x=>OBJ[x].w)};
}
function renderWrite(){
  const W_=G.write,area=$('#wr-area');$('#wr-res').classList.add('hidden');area.classList.remove('hidden');
  if(W_.tiles){
    if(!W_.set)W_.set=writeTiles(G.q.f);
    area.innerHTML=`<div id="wr-shown">${esc(W_.typed.join(' '))||'&nbsp;'}</div>
      <div class="tiles">${W_.set.arts.map(t=>`<button class="tile art" data-tile="${t}">${t}</button>`).join('')}</div>
      <div class="tiles">${W_.set.nouns.map(t=>`<button class="tile" data-tile="${esc(t)}">${esc(t)}</button>`).join('')}</div>
      <div class="row"><button class="btn" id="wr-back">⌫ Apagar</button><button class="btn main" id="wr-ok">✔ Confirmar</button>${IS_TOUCH?'':'<button class="btn" id="wr-mode">⌨ Digitar</button>'}</div>`;
    $$('#wr-area [data-tile]').forEach(b=>b.onclick=()=>{sfx('ui');W_.typed.push(b.dataset.tile);$('#wr-shown').textContent=W_.typed.join(' ')});
    $('#wr-back').onclick=writeBack;
    if(!IS_TOUCH)setTimeout(()=>{const f=$('#wr-area .tile');f&&f.focus({preventScroll:true})},20);
  } else {
    area.innerHTML=`<input id="wr-in" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="o … / a …" value="${esc(W_.typed.join(' '))}">
      <div class="row"><button class="btn main" id="wr-ok">✔ Confirmar <span class="khint"><span class="kbd">Enter</span></span></button><button class="btn" id="wr-mode">▦ Usar blocos</button></div>`;
    setTimeout(()=>{const i=$('#wr-in');i&&i.focus({preventScroll:true})},20);
  }
  $('#wr-ok').onclick=writeSubmit;
  const m=$('#wr-mode');if(m)m.onclick=()=>{W_.typed=W_.tiles?W_.typed:normW(($('#wr-in')||{}).value||'').split(' ').filter(Boolean);W_.tiles=!W_.tiles;renderWrite()};
}
function writeBack(){const W_=G.write;if(!W_||W_.res)return;if(W_.tiles){W_.typed.pop();const e=$('#wr-shown');if(e)e.textContent=W_.typed.join(' ')}}
function writeSubmit(){
  const W_=G.write,q=G.q;if(!W_||W_.res)return;
  const typed=W_.tiles?W_.typed.join(' '):(($('#wr-in')||{}).value||'');
  if(!normW(typed)){sfx('ping');return}
  const g=gradeWrite(typed,q.f);W_.res=g;
  // the written answer is this question's Portuguese result (recorded once)
  if(!q.recorded){
    q.recorded=true;const rt=Math.round((q.firstRt!=null?q.firstRt:(now()-q.t0)/1000)*100)/100;
    SV.pushLog(S,{t:Date.now(),m:'objects',f:q.f,k:q.key,qt:'write',mod:W_.tiles?'tiles':'typed',r:g.ok?'ok':'language',rt,ch:normW(typed),s:sess.step?sess.step.id:undefined});
    const wasM=knownForm(q.f);record(q.f,g.ok,rt,g.ok?null:(g.chosen||null)); // writing is recall: never hinted
    const good=g.ok&&!q.verbMiss; // K1: a written name after the wrong verb is right for the noun, a miss for the run
    sess.answered++;sess.rts.push(rt);sess.hist.push(good?1:0);
    if(good){gainXP(wasM?XP.mastered:XP.correct);sess.correct++;sess.combo++;sess.maxCombo=Math.max(sess.maxCombo,sess.combo)}
    else{if(g.ok)gainXP(XP.correct);sess.combo=0;sess.missed[q.f]=(sess.missed[q.f]||0)+1;sess.retest.push({f:q.f,due:sess.qi+2+Math.floor(rnd()*3),avoid:q.key})}
    updHud();
  }
  sfx(g.ok?'ok':'bad');
  const want=objName(q.f);
  $('#wr-area').classList.add('hidden');
  $('#wr-res').innerHTML=(g.ok?`<div class="g">✔ ${esc(want)}</div>${g.accent?`<div class="n">Watch the accent: <b>${esc(want)}</b></div>`:''}`
    :`<div class="r">✘ ${esc(normW(typed))}</div><div class="g">✔ ${esc(want)}</div>${g.why?`<div class="n">${esc(g.why)}</div>`:''}`)
    +`<div class="row"><button class="btn main" id="wr-cont">${W_.reason==='destroy'?'Reconstruir e pegar ▸':'Pegar ▸'}</button></div>`;
  $('#wr-res').classList.remove('hidden');
  $('#wr-cont').onclick=closeWrite;
  $('#wr-cont').focus({preventScroll:true}); // at once (was 20 ms later): controller A / Tab land on it straight away
  speak([want]);
}
function closeWrite(){
  const W_=G.write,q=G.q;if(!W_||!W_.res)return;
  G.writeOpen=false;$('#write').classList.add('hidden');
  if(q.t0)q.t0+=now()-G.writeAt; // writing time doesn't count against a timer
  if(W_.reason==='destroy'){spawnBubble(q.f,-50).x0=640;G.phase='retry'}
  renderPanel('collect');showWhy();
  G.write=null;
}
function skipRetry(){if(G.phase==='retry'){logAttempt(G.q,'skip',null);S.events.skip++;G.phase='resolved';G.pt=0;G.resDelay=0.3;$('#skipb').classList.add('hidden');$('#cont').classList.toggle('hidden',ST.adv!=='space')}}
function canExplain(){return G.q&&(G.phase==='resolved'||G.phase==='retry')}
function showWhy(){$('#whyk').textContent=lastPad?'X':'E';$('#skipk').textContent=lastPad?'B':'Enter';$('#whyb').classList.toggle('hidden',!canExplain());$('#skipb').classList.toggle('hidden',G.phase!=='retry')}
function advance(){if(G.explainOpen)return;if(G.phase==='resolved'&&ST.adv==='space'&&G.pt>0.35){G.phase='leave';G.pt=0;G.warp=1.6;$('#cont').classList.add('hidden')}}
function endRun(){
  G.stream=null;
  G.state='summary';$('#hud').classList.add('hidden');stopVoice();
  const acc=sess.answered?Math.round(sess.correct/sess.answered*100):0;
  const avg=sess.rts.length?(sess.rts.reduce((a,b)=>a+b,0)/sess.rts.length).toFixed(1):'—';
  S.highs.push({score:sess.score,acc,date:today(),mode:sess.label()});S.highs.sort((a,b)=>b.score-a.score);S.highs=S.highs.slice(0,10);
  const isHigh=S.highs[0]&&S.highs[0].score===sess.score&&sess.score>0;
  save();
  const missed=Object.keys(sess.missed);
  const st=sess.step,xpStart=S.player.xp-(sess.xp||0);
  let nxt=null,kind='free',head=sess.mode==='review'?'Revisão feita!':'Rodada completa!',starRow='',line='',first='',best='',pic='',wait='';
  if(st){
    const wasOpen=st.unit.steps.some(x=>!stepDone(x)),had=starsOf(st);
    // P2: what this run is a first for (read before completeStep records it)
    const starsBefore=STEPS.reduce((a,x)=>a+starsOf(x),0),had3=STEPS.some(x=>starsOf(x)>=3);
    const res=completeStep(st,sess.correct,sess.answered);
    nxt=nextStepOf(st); // the next step in the same world (B4), or in the same Carga station
    // "Unidade completa!" (here, and once on the trail): this run played the unit's last unplayed step and got a star. A last
    // step without a star is a plain "Quase!"; the party comes with the star that leaves every step of the unit starred.
    const unitDone=res.stars>0&&st.unit.steps.every(x=>stepDone(x))&&(wasOpen||(!had&&st.unit.steps.every(x=>starsOf(x)>0)));
    if(unitDone){unitCelebrate=st.unit.id;setTimeout(()=>sfx('unlock'),350)}
    kind=unitDone?'unit':res.stars?'pass':'fail';
    head=unitDone?'Unidade completa!':!res.stars?'Quase!':st.boss?'Chefe vencido!':'Muito bem!';
    starRow=`<div class="sumstars pop">${[0,1,2].map(i=>i<res.stars?`<i style="--d:${250+i*300}ms">★</i>`:'<span class="off">★</span>').join('')}</div>`;
    const u=st.unit;
    line=unitDone?`<span>${esc(u.title)}</span> · <span>${u.steps.reduce((a,x)=>a+starsOf(x),0)} de ${u.steps.length*3} estrelas</span>`
      :res.stars?`<span>${esc(u.title)}</span> · <span>${esc(st.name)}</span>`:`<span>${acc}% · você precisa de ${STARS[0]}%</span>`;
    if(starsBefore===0&&res.stars>0)first='Sua primeira estrela!';else if(!had3&&res.stars>=3)first='Primeiro ★★★!';
    if(res.best>res.stars)best=`<span>Melhor: ${'★'.repeat(res.best)}</span>`;
    if(unitDone){
      pic=`<div class="sumpic"><span class="ud-burst" aria-hidden="true">${[...Array(14)].map((_,i)=>`<i style="--a:${i*26}deg;--d:${(i%4)*80}ms">★</i>`).join('')}</span><span class="udplanet">${planetPic(u)}</span><img class="udmascot" src="art/map/mascot_cheer.webp" alt="" onerror="this.remove()"></div>`;
      const w=!u.host&&u.sides.find(s=>s.steps.some(x=>!stepDone(x)));if(w)wait=`<p>📦 ${esc(w.title)} ao lado está esperando</p>`;
    }
    for(let i=0;i<res.stars;i++)setTimeout(()=>sfx('get'),250+i*300);
    lastReward={first,stars:res.stars,unitDone};
  }
  const R0=rankOf(xpStart),R1=rankOf(S.player.xp);
  if(R1.i>R0.i)first='Nova patente: '+R1.r.name+'!';
  if(st)Object.assign(lastReward,{first,gained:S.player.xp-xpStart});
  // at the end of a world: back to the world picker; at the end of a Carga station: back to its grammar unit (B4)
  const endGo=!st||nxt?'':st.unit.host?'host':WORLDS.length&&worldOf(st.unit)&&st.unit.game===SIDE_GAME?'worlds':'';
  const canNext=!!(nxt||endGo);
  $('#next').dataset.step=nxt?nxt.id:'';$('#next').dataset.end=endGo;
  $('#next').textContent=nxt?(nxt.unit!==st.unit?'Próxima unidade: '+nxt.unit.title+' ▸':'Próximo: '+nxt.name+' ▸'):endGo==='host'?'Voltar: '+st.unit.host.title+' ▸':'Mundos ▸';
  $('#again').textContent=st?'Repetir':'Jogar de novo';
  // the one big button (#sumgo) presses one of the others: #next, #again or #totrail; that one is not shown a second time
  const go=kind==='fail'?'again':kind==='free'?(sess.mode==='review'?'totrail':'again'):canNext?'next':'totrail';
  $('#sumgo').dataset.for=go;$('#sumgo').textContent=kind==='fail'?'Tentar de novo':go==='again'?'Jogar de novo':'Continuar';
  $('#next').classList.toggle('hidden',!canNext||go==='next');$('#again').classList.toggle('hidden',go==='again');$('#totrail').classList.toggle('hidden',go==='totrail');
  $('#tomenu').classList.toggle('hidden',!(FREE_OK&&FREE_MODES.includes(sess.mode))); // H4: only after a Prática livre run
  const label=f=>isObj(f)?objName(f):formLabel(f),chips=missed.slice().sort((a,b)=>sess.missed[b]-sess.missed[a]).slice(0,3);
  $('#s-summary').dataset.kind=kind;
  $('#sumbody').innerHTML=`<div class="sumA">${pic}<h2>${head}</h2>${first?`<p class="sumfirst">${esc(first)}</p>`:''}${starRow}${line?`<p class="sumline">${line}</p>`:''}</div>
   <div class="sumB">${rewardXP(xpStart,R0,R1,st?lastReward.stars:0)}
   <div class="sumnums"><div><b>${sess.correct}/${sess.answered}</b><span>acertos de primeira</span></div><div><b>x${sess.maxCombo}</b><span>maior combo</span></div></div>
   ${chips.length?`<div class="sumchips">${chips.map(f=>`<span>${esc(label(f))}</span>`).join('')}</div>`:''}</div>`;
  $('#sumdet').innerHTML=`${st?`<p><span>${esc(st.unit.title)}</span> · <span>${esc(st.name)}</span> ${best}</p>`:''}${wait}
   <p><b>${esc(R1.r.name)}</b> ${R1.next?`<span>${S.player.xp} / ${R1.next.xp} XP → ${esc(R1.next.name)}</span>`:`<span>${S.player.xp} XP · patente máxima</span>`}</p>
   <p><b>${sess.score}</b> <span>pontos</span>${isHigh?' · <span>novo recorde!</span>':''}</p>
   ${sess.rts.length?`<p><b>${avg}s</b> <span>tempo médio de resposta</span></p>`:''}
   ${missed.length?`<h3>Para revisar</h3><ul>${missed.map(f=>`<li><b>${esc(isObj(f)?objName(f):explain(f).eq)}</b> <span>${esc(isObj(f)?OBJ[f].en:explain(f).txt)}</span></li>`).join('')}</ul>`:'<p>Nenhum erro nesta rodada. Excelente!</p>'}`;
  sumDetails(false);showScreen('summary');countXP();
  setTimeout(()=>$('#sumgo').focus({preventScroll:true}),30); // touch too: a controller on the phone starts on the big button
}
// "Ver detalhes" on the end screen: the numbers, the missed words and the less common buttons (never remembered)
function sumDetails(open){
  $('#sumbody').classList.toggle('hidden',open);$('#sumdetbox').classList.toggle('hidden',!open);
  $('#sumdetb').textContent=open?'Fechar detalhes':'Ver detalhes';$('#sumdetb').setAttribute('aria-expanded',open?'true':'false');
  if(open)$('#sumdetbox').scrollTop=0;
}
// P2: the XP part of the reward: "+N XP" (counts up) and the rank bar filling from where the run started
let lastReward=null; // the last step run's reward (tests)
function rewardXP(xpStart,R0,R1,stars){
  const pct=(xp,R)=>R.next?Math.round((xp-R.r.xp)/(R.next.xp-R.r.xp)*100):100,gained=S.player.xp-xpStart;
  const from=R1.i>R0.i?0:pct(xpStart,R0),to=pct(S.player.xp,R1);
  return `<div class="sumxp"><b class="xpgain" data-n="${gained}" data-d="${250+stars*300}">+${gained} XP</b><div class="xpbar"><i style="width:${from}%" data-to="${to}"></i></div></div>`;
}
function countXP(){
  const el=$('#sumbody .xpgain'),bar=$('#sumbody .xpbar i');if(!el)return;
  const n=+el.dataset.n,still=!HQ()||REDUCED();
  if(still){if(bar)bar.style.width=bar.dataset.to+'%';return}
  el.textContent='+0 XP';const t0=performance.now()+(+el.dataset.d);
  const tick=t=>{if(!el.isConnected)return;const k=Math.min(1,Math.max(0,(t-t0)/700));el.textContent='+'+Math.round(n*k)+' XP';
    if(k>0&&bar&&!bar.dataset.go){bar.dataset.go=1;bar.style.width=bar.dataset.to+'%'}if(k<1)requestAnimationFrame(tick)};
  requestAnimationFrame(tick);
}
function pauseGame(){if(G.state!=='play')return;G.state='paused';G.pausedAt=now();showScreen('pause');chargeShow(false);stopVoice()}
function resumeGame(){if(G.state!=='paused')return;G.state='play';showScreen(null);chargeShow(true);if(G.q&&G.q.t0)G.q.t0+=now()-G.pausedAt;}
function quitRun(){G.state='menu';closeCharge();$('#hud').classList.add('hidden');G.objs=[];G.q=null;stopVoice();save();const g=runGame();if(g)openMap(g);else showScreen('menu')}
// The game a trail run belongs to (a step's unit, or a Revisão's game); null for Prática livre runs.
const runGame=()=>!sess?null:sess.step?sess.step.unit.game:sess.mode==='review'?sess.arg:null;

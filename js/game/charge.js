/* Estelar: Português — game script, part: CHARGE: weapon charging between questions (CH; only with ?dev, pt only).
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= CHARGE =================
   The English of a sentence shot earlier in the run; the player types, dictates (the device's own dictation) or builds
   the Portuguese. Right first try without Help → sess.gold: the next right answer is a gold shot (looks, +50 points).
   Memory 'say:<id>' is its own: nothing here touches accuracy, stars, XP or any other memory. */
const CH=window.EstelarCharge,CHD=window.ESTELAR_CONTENT.charge;
const CH_ON=!!window.ESTELAR_DEV&&(window.ESTELAR_DIR||'pt')==='pt'&&!!CHD&&!!CH;
const CH_GOLD=50;
const sayRec=it=>S.forms['say:'+it.id];
const sayDays=it=>(sayRec(it)&&sayRec(it).days)||0;
function chargeForms(it){const right=conj(it.v,it.p);return {right,others:VERBDATA.ORDER.map(p=>conj(it.v,p)).concat(it.v).filter(x=>x!==right)}}
const chargeCheck=(it,typed)=>CH.check(it,typed,chargeForms(it));
function chargeSeen(q){ // a sentence was shot (called by resolve): it can be charged later in this run
  if(!CH_ON||!sess||!sess.step||!q.vb)return;
  const L=sess.chSeen||(sess.chSeen=[]);if(!L.some(x=>x.id===q.vb.it.id))L.push({id:q.vb.it.id,qi:sess.qi});
}
// what can be charged now: sentences shot at least two questions ago, each once a run; a changed sentence takes its
// base's place from the day after the base was right
function chargePool(){
  const used=sess.chUsed||[],out=[],d=today();
  for(const s of sess.chSeen||[]){
    if(sess.qi-s.qi<2||used.includes(s.id))continue;
    const base=CHD.ITEMS.find(x=>x.id===s.id);if(!base)continue;
    const r=sayRec(base),alt=CHD.ITEMS.find(x=>x.base===s.id),ar=alt&&sayRec(alt);
    out.push({it:alt&&r&&r.firstDay&&r.firstDay<d&&!(ar&&ar.day===d)?alt:base,base:s.id});
  }
  return out;
}
function chargeBreak(){ // after a question: true when a charge opened
  if(!CH_ON||!sess||!sess.step||!CHD.STEPS.includes(sess.step.id)||!CHD.AT.includes(sess.qi)||sess.qi>=sess.N)return false;
  const pool=chargePool();if(!pool.length)return false;
  const w=x=>{const r=sayRec(x.it);return MEM.factor(r&&r.m,Date.now())*(x.it.base?3:1)};
  const best=Math.max(...pool.map(w)),pk=pick(pool.filter(x=>w(x)===best));
  (sess.chUsed||(sess.chUsed=[])).push(pk.base);
  openCharge(pk.it);return true;
}
function buildCharge(){ // made the first time it is needed: without ?dev it never exists
  const d=document.createElement('div');d.id='charge';d.className='hidden';
  d.innerHTML=`<div class="chbox" role="dialog" aria-label="Carregue a arma"><button class="btn ibtn" id="ch-pause" aria-label="Pausa">⏸</button>
    <div id="ch-t">⚡ Carregue a arma</div><div id="ch-en"></div>
    <div id="ch-area"><input id="ch-in" lang="pt-BR" aria-label="Em português" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="send" placeholder="Em português…">
      <div class="tiles" id="ch-tiles"></div>
      <div class="row"><button class="btn" id="ch-mic">🎤 Ditar</button><button class="btn main" id="ch-ok">Enviar</button></div>
      <div class="row"><button class="btn" id="ch-help">Ajuda</button><button class="btn" id="ch-skip">Pular</button></div></div>
    <div id="ch-msg" aria-live="polite"></div></div>`;
  $('#write').after(d);
  $('#ch-ok').onclick=chargeSubmit;$('#ch-help').onclick=chargeHelp;$('#ch-skip').onclick=chargeSkip;$('#ch-mic').onclick=chargeMic;
  $('#ch-pause').onclick=pauseGame;
  $('#ch-in').onblur=()=>setTimeout(fit,150); // the phone keyboard closed
}
function openCharge(it){
  if(!$('#charge'))buildCharge();
  keys.clear();G.objs=[];G.pops=[];G.bullets=[];TP.id=null;TP.tx=null;stopVoice();
  G.charge={it,help:0,tries:0,recorded:false,wait:false,helped:false,tiles:false,t0:now(),w:innerWidth};
  $('#panel').classList.add('hidden');
  $('#ch-en').innerHTML='“'+esc(it.en)+'”'+(it.cue?` <small>(${esc(it.cue)})</small>`:'');
  $('#ch-in').value='';$('#ch-tiles').innerHTML='';chargeMsg('');
  $('#ch-area').classList.remove('hidden');$('#charge').classList.remove('hidden');
  if(lastPad)chargeTiles();
  else if(!IS_TOUCH)$('#ch-in').focus({preventScroll:true}); // a phone opens its keyboard only on the player's own tap
}
// the phone keyboard shrinks the window: that is not a turn, so fit() leaves the stage alone while typing
function chargeTyping(){return !!G.charge&&!!document.activeElement&&document.activeElement.id==='ch-in'&&innerWidth===G.charge.w}
function chargeShow(on){if(!G.charge)return;$('#charge').classList.toggle('hidden',!on);if(on)G.charge.w=innerWidth} // pause / resume
function closeCharge(){if(!G.charge)return;G.charge=null;const e=$('#charge');if(e)e.classList.add('hidden');$('#panel').classList.remove('hidden')}
function chargeMsg(html){$('#ch-msg').innerHTML=html}
function chargeWait(html,btn,fn){ // a result: the box goes away, one button goes on
  G.charge.wait=true;$('#ch-in').blur();$('#ch-area').classList.add('hidden');
  chargeMsg(html+`<div class="row"><button class="btn main" id="ch-next">${btn}</button></div>`);
  $('#ch-next').onclick=()=>{sfx('ui');fn()};$('#ch-next').focus({preventScroll:true});
}
function chargeNext(){stopVoice();closeCharge();nextQuestion()}
function chargeRetry(){
  const C_=G.charge;C_.wait=false;chargeMsg('');stopVoice();$('#ch-in').value='';$('#ch-area').classList.remove('hidden');
  if(C_.tiles)chargeTiles();else $('#ch-in').focus({preventScroll:true});
}
function chargeTiles(){
  const C_=G.charge;C_.tiles=true;C_.helped=true;
  const ws=shuffle(CH.words(C_.it.pt).map((w,i)=>i?w:w.toLowerCase()).concat(C_.it.x||[]));
  $('#ch-tiles').innerHTML=ws.map(w=>`<button class="tile" data-w="${esc(w)}">${esc(w)}</button>`).join('')+'<button class="tile" id="ch-back" aria-label="Apagar">⌫</button>';
  $$('#ch-tiles [data-w]').forEach(b=>b.onclick=()=>{sfx('ui');const i=$('#ch-in');i.value=(i.value.trim()+' '+b.dataset.w).trim()});
  $('#ch-back').onclick=chargeBack;
  chargeMsg(lastPad?'🎮 A pick · X remove · Y send · B skip':'');
  if(!IS_TOUCH||lastPad)$('#ch-tiles .tile').focus({preventScroll:true});
}
function chargeBack(){const i=$('#ch-in');i.value=i.value.trim().split(/\s+/).slice(0,-1).join(' ')}
function chargeHelp(){
  const C_=G.charge;if(!C_||C_.wait)return;C_.help++;C_.helped=true;sfx('ui');
  if(C_.help>=2&&sayDays(C_.it)<2){if(!C_.tiles)chargeTiles()}
  else chargeMsg('<span class="chl">'+esc(CH.letters(C_.it.pt))+'</span>');
}
// dictation follows the device's own language setting: what to do on each device (checked against the makers' help pages 2026-12-03)
const DITAR={
  iphone:{tip:'Tap the 🎤 on your keyboard.',name:'iPhone / iPad',set:['Open <b>Settings → General → Keyboard → Keyboards → Add New Keyboard</b>.','Choose <b>Portuguese (Brazil)</b>.','Back here: hold 🌐 or the emoji key and pick <b>Português</b>.','Tap the 🎤 on the keyboard.']},
  android:{tip:'Tap the 🎤 on your keyboard.',name:'Android (Gboard)',set:['Open Gboard\'s <b>Settings → Languages → Add keyboard</b>.','Choose <b>Portuguese (Brazil)</b>.','Back here: hold the space bar and pick <b>Português</b>.','Tap the 🎤 on the keyboard.']},
  mac:{tip:'Use your dictation shortcut.',name:'Mac',set:['Open <b>System Settings → Keyboard → Dictation</b>.','Turn it on. Next to <b>Languages</b>, click <b>Edit</b> and add <b>Portuguese (Brazil)</b>.','Back here: press your dictation shortcut.','Click the language by the cursor and pick <b>Português</b>.']},
  windows:{tip:'Press Win + H.',name:'Windows',set:['Open <b>Settings → Time &amp; language → Language &amp; region</b>.','Click <b>Add a language</b> and choose <b>Portuguese (Brazil)</b>.','Back here: press <b>Win + Space</b> until it says <b>Português</b>.','Press <b>Win + H</b> and speak.']},
  other:{tip:'Start your device\'s dictation.',name:'This device',set:['Set your keyboard or dictation to <b>Portuguese (Brazil)</b>.','Click the box, then start your device\'s dictation.']}
};
function ditarDevice(){
  const ua=navigator.userAgent;
  return /iPhone|iPad|iPod/.test(ua)||(/Mac/.test(ua)&&IS_TOUCH)?'iphone':/Android/.test(ua)?'android':/Mac/.test(ua)?'mac':/Win/.test(ua)?'windows':'other';
}
function chargeMic(){ // the first time: how to set it up; after that one short tip, with the way back to the steps
  if(!G.charge||G.charge.wait)return;
  if(!S.meta.ditarTold){ditarHelp();return}
  ditarTip();
}
function ditarTip(){
  chargeMsg(`${DITAR[ditarDevice()].tip} <button class="btn" id="ch-lang">Wrong language?</button>`);
  $('#ch-lang').onclick=ditarHelp;$('#ch-in').focus({preventScroll:true});
}
function ditarHelp(){
  const D=DITAR[ditarDevice()];sfx('ui');
  if(!S.meta.ditarTold){S.meta.ditarTold=1;save()}
  chargeWait(`<div class="chsteps"><div class="chm">Dictate in Portuguese · ${D.name}</div><ol>${D.set.map(x=>`<li>${x}</li>`).join('')}</ol></div>`,'Entendi ▸',()=>{
    G.charge.wait=false;$('#ch-area').classList.remove('hidden');ditarTip()});
}
function chargeLog(r,typed){
  const C_=G.charge;
  SV.pushLog(S,{t:Date.now(),m:'shooter',f:'say:'+C_.it.id,k:'S:'+C_.it.id,qt:'charge',mod:C_.tiles?'tiles':C_.helped?'helped':'typed',r,
    rt:Math.round((now()-C_.t0)/10)/100,ch:typed?String(typed).slice(0,80):null,s:sess.step?sess.step.id:undefined});
}
// the sentence's own memory: a right first try without Help counts once per real day; a known mistake brings it back
function chargeRecord(ok){
  const C_=G.charge;if(C_.recorded||C_.helped)return;
  const k='say:'+C_.it.id,d=today(),r=S.forms[k]||(S.forms[k]={att:0,cor:0,box:0,hist:[],rtSum:0,rtN:0,days:0});
  r.att++;if(ok)r.cor++;
  if(!ok)r.m=MEM.review(r.m,false,Date.now());
  else if(r.day!==d){r.m=MEM.review(r.m,true,Date.now());r.day=d;r.days++;if(!r.firstDay)r.firstDay=d}
}
function chargeSubmit(){
  const C_=G.charge;if(!C_||C_.wait)return;
  const typed=$('#ch-in').value;if(!CH.norm(typed)){sfx('ping');return}
  const g=chargeCheck(C_.it,typed),pt=`<b>${esc(C_.it.pt)}</b>`;C_.tries++;
  chargeLog(g.r==='ok'?'ok':g.r==='mistake'?'language':'unknown',typed);
  if(g.r==='ok'){
    const gold=C_.tries===1&&!C_.helped;
    chargeRecord(true);if(gold)sess.gold=true;
    save();sfx(gold?'unlock':'ok');speak([C_.it.pt]);
    chargeWait('✔ '+pt+(gold?'<div class="chg">⚡ Gold shot ready!</div>':'<div>Normal shot.</div>'),gold?'Atirar ▸':'Continuar ▸',chargeNext);return;
  }
  if(g.r==='mistake')chargeRecord(false);
  C_.recorded=true; // only the first try can count
  save();sfx(g.r==='mistake'?'bad':'ping');
  const why=g.why?`<div class="chm">${g.why}</div>`:'';
  if(C_.tries>1){speak([C_.it.pt]);chargeWait(why+pt+'<div>Hear it, say it back. Normal shot.</div>','Continuar ▸',chargeNext)}
  else if(g.why){speak([C_.it.pt]);chargeWait(why+pt,'Tentar de novo ▸',chargeRetry)}
  else{chargeMsg('I don\'t know that answer. Check the spelling or try another way.');if(!C_.tiles)$('#ch-in').select()}
}
function chargeSkip(){const C_=G.charge;if(!C_||C_.wait)return;chargeLog('skip',null);save();chargeNext()}
function chargeKey(e){ // the charge screen owns the keyboard
  const k=e.key,C_=G.charge;
  if(e.isComposing)return;
  if(k==='Escape'){e.preventDefault();pauseGame();return}
  const el=document.activeElement,typing=!!el&&el.id==='ch-in';
  if(k==='Enter'){
    if(e.repeat){e.preventDefault();return}
    if(C_.wait){e.preventDefault();$('#ch-next').click()}
    else if(typing||!el||!$('#charge').contains(el)){e.preventDefault();chargeSubmit()}
  }
  else if(!typing&&['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(k)){e.preventDefault();menuNav($('#charge'),k==='ArrowUp'||k==='ArrowLeft'?-1:1,0)}
}
function chargePad(pressed,ax,ay,dt){
  const C_=G.charge;
  if(pressed(9)){pauseGame();return}
  if(C_.wait){if(pressed(0)||pressed(3))$('#ch-next').click();return}
  const dir=ay<-0.5||ax<-0.5?-1:ay>0.5||ax>0.5?1:0;
  if(!C_.tiles){if(dir||[0,2,3].some(pressed)){lastPad=true;chargeTiles();pad.navT=0.25}else if(pressed(1))chargeSkip();return} // controller: word tiles
  pad.navT-=dt;if(dir&&pad.navT<=0){pad.navT=0.2;menuNav($('#charge'),dir,0)}if(!dir)pad.navT=0;
  if(pressed(0)){const a=document.activeElement;if(a&&$('#charge').contains(a)&&a.tagName==='BUTTON')a.click();else $('#ch-tiles .tile').focus({preventScroll:true})}
  else if(pressed(2))chargeBack();else if(pressed(3))chargeSubmit();else if(pressed(1))chargeSkip();
}
// the gold shot: the next answer that is right first time (a wrong tile doesn't use it up); looks and points only
function goldShot(o){
  sess.gold=false;sess.score+=CH_GOLD;
  const r=o.r||40;boom(o.x,o.y,'#ffd23f',r*2.6);boom(o.x,o.y,'#fff3b0',r*1.5);
  for(const k of [3,4.5,6])G.parts.push({x:o.x,y:o.y,vx:0,vy:0,ring:1,life:0.35+k*0.1,max:0.35+k*0.1,col:'#ffd23f',r:r*k});
  G.shake=0.5;pop(o.x,o.y-60,'⚡ +'+CH_GOLD,'#ffd23f');sfx('unlock');
}

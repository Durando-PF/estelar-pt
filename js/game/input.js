/* Estelar: Português — game script, part: INPUT: keyboard, touch steering, ATIRAR, gamepad, menu navigation.
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= INPUT ================= */
const keys=new Set();
const pad={btn:[],ax:[0,0],has:false,navT:0};
let lastPad=false;
addEventListener('keydown',e=>{
  audioInit();lastPad=false;
  const k=e.key;
  if(G.charge&&G.state==='play'){chargeKey(e);return}
  if(G.writeOpen){ // the write screen owns the keyboard (letters must not move the ship or toggle full screen)
    const inInput=document.activeElement&&document.activeElement.id==='wr-in';
    if(k==='Enter'&&inInput){e.preventDefault();writeSubmit()}
    // result shown: Enter continues wherever the focus is (it used to need focus on the button, which arrived 20 ms
    // late, so a quick second Enter was lost). A held Enter (repeat) doesn't skip the result.
    else if(k==='Enter'&&G.write&&G.write.res){e.preventDefault();if(!e.repeat)closeWrite()}
    else if(!inInput&&['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(k)){e.preventDefault();menuNav($('#write'),k==='ArrowUp'||k==='ArrowLeft'?-1:1,0)}
    else if(!inInput&&k==='Backspace'){e.preventDefault();writeBack()}
    return;
  }
  if(G.state==='play'&&['ArrowUp','ArrowDown','ArrowLeft','ArrowRight',' '].includes(k))e.preventDefault();
  if(e.repeat&&!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(k))return;
  keys.add(k.toLowerCase());
  if(k==='f'||k==='F'){toggleFS();return}
  if(G.state==='play'&&G.explainOpen){
    if(k===' '||k==='Escape'||k==='e'||k==='E'||k==='Enter'){closeExplain();if(k===' ')advance()}
    return;
  }
  if(G.state==='play'){
    if(k==='e'||k==='E')openExplain();
    else if(k==='Escape'||k==='p'||k==='P')pauseGame();
    else if(k==='r'||k==='R')replay();
    else if(k==='v'||k==='V')replay(true); // devagar
    else if(k==='t'||k==='T')revealText();
    else if(k==='Enter'){if(G.phase==='retry')skipRetry();else advance()}
    else if(k===' ')advance();
    else if(UP()&&G.q&&G.q.type==='comp'&&['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','w','W','s','S','a','A','d','D'].includes(k))
      upSel(['ArrowUp','ArrowLeft','w','W','a','A'].includes(k)?-1:1); // upright: move the highlight between the words
  } else if(G.state==='paused'&&(k==='Escape'||k==='p'||k==='P'))resumeGame();
  else if(['ArrowLeft','ArrowRight','PageUp','PageDown'].includes(k)&&visScreen()&&visScreen().id==='s-trail'){
    e.preventDefault();stepUnit(k==='ArrowLeft'||k==='PageUp'?-1:1)}
  else if(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(k)&&visScreen()&&['s-hub','s-welcome','s-worlds','s-trail','s-step','s-import','s-menu','s-summary'].includes(visScreen().id)){
    e.preventDefault();menuNav(visScreen(),k==='ArrowUp'||k==='ArrowLeft'?-1:1,0)}
  else if(k==='Escape'){const b=visScreen()&&visScreen().querySelector('[data-back]');if(b)b.click()}
});
addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));
addEventListener('blur',()=>keys.clear());
addEventListener('pointerdown',audioInit);
addEventListener('touchend',audioInit,{passive:true});
/* ---- touch controls: drag anywhere to steer, hold ATIRAR to shoot ---- */
const TP={id:null,fx:0,fy:0,px:0,py:0,tx:null,ty:null};
const toStage=e=>({x:(e.clientX-STG.x)/STG.s,y:(e.clientY-STG.y)/STG.s});
const touchEl=$('#touch');
// Drag start: on the steering layer, or (during play) on the page itself, i.e. the black bars beside the stage.
function startDrag(e){
  if(G.state!=='play')return;e.preventDefault();
  if(G.explainOpen){closeExplain();return}
  if(G.phase==='resolved'){advance();return}
  const p=toStage(e);
  if(tapShoot(p)){hideHint();return} // a word tile under the finger: shoot it (render.js)
  if(UP()&&G.q&&G.q.type==='comp')return; // upright: tap only, the ship doesn't move (UP)
  Object.assign(TP,{id:e.pointerId,fx:p.x,fy:p.y,px:G.player.x,py:G.player.y,tx:G.player.x,ty:G.player.y,cx:p.x,cy:p.y});
  if(ST.touch==='follow'){TP.tx=p.x;TP.ty=p.y-70} // fly to just above the finger, so the finger doesn't hide the ship
  hideHint();
  try{touchEl.setPointerCapture(e.pointerId)}catch(_){}
}
// Drag move / end are idempotent (they set targets from the finger's position), so they also run at page level:
// a drag keeps steering when the finger started in a black bar or slides over the panel.
function moveDrag(e){if(e.pointerId!==TP.id)return;const p=toStage(e);TP.cx=p.x;TP.cy=p.y;
  if(ST.touch==='follow'){TP.tx=p.x;TP.ty=p.y-70}else{TP.tx=TP.px+(p.x-TP.fx)*1.6;TP.ty=TP.py+(p.y-TP.fy)*1.6}}
touchEl.addEventListener('pointerdown',startDrag);
touchEl.addEventListener('pointermove',moveDrag);
document.addEventListener('pointerdown',e=>{if(IS_TOUCH&&(e.target===document.body||e.target===document.documentElement))startDrag(e)});
document.addEventListener('pointermove',moveDrag);
function showHint(){if(!IS_TOUCH||S.meta.touchHinted)return;$('#hint').textContent=UP()&&G.q&&G.q.type==='comp'?'👆 Toque na palavra certa':ST.touch==='follow'?'👆 Toque onde a nave deve ir':G.q&&G.q.type==='obj'?'👆 Arraste para mover · ATIRAR para atirar':'👆 Toque numa palavra para atirar · arraste para mover'; // Carga: no word tiles
  $('#hint').classList.remove('hidden')}
function hideHint(){if($('#hint').classList.contains('hidden'))return;$('#hint').classList.add('hidden');S.meta.touchHinted=true;save()}
const endDrag=e=>{if(e.pointerId===TP.id){TP.id=null;TP.tx=null}};
touchEl.addEventListener('pointerup',endDrag);touchEl.addEventListener('pointercancel',endDrag);
document.addEventListener('pointerup',endDrag);document.addEventListener('pointercancel',endDrag);
const fireEl=$('#fire');
const fireOn=e=>{e.preventDefault();if(G.state!=='play')return;fireEl.classList.add('on');
  if(G.explainOpen){closeExplain();advance();return}keys.add(' ');G.fireTap=true;advance()};
const fireOff=()=>{fireEl.classList.remove('on');keys.delete(' ')};
fireEl.addEventListener('pointerdown',fireOn);['pointerup','pointercancel','pointerleave'].forEach(t=>fireEl.addEventListener(t,fireOff));
fireEl.addEventListener('contextmenu',e=>e.preventDefault());
function visScreen(){return $$('.screen').find(s=>!s.classList.contains('hidden'))}
function pollPad(dt){
  const gps=navigator.getGamepads?navigator.getGamepads():[];let gp=null;for(const g of gps)if(g&&g.connected){gp=g;break}
  pad.has=!!gp;if(!gp){pad.ax=[0,0];return}
  const prev=pad.btn;const cur=gp.buttons.map(b=>b.pressed);pad.btn=cur;
  const pressed=i=>cur[i]&&!prev[i];
  let ax=gp.axes[0]||0,ay=gp.axes[1]||0;if(Math.hypot(ax,ay)<0.22){ax=0;ay=0}
  if(cur[14])ax=-1;if(cur[15])ax=1;if(cur[12])ay=-1;if(cur[13])ay=1;
  pad.ax=[ax,ay];
  if(cur.some((b,i)=>b&&!prev[i])){audioInit();lastPad=true}
  if(G.state==='play'&&G.charge){chargePad(pressed,ax,ay,dt);return}
  if(G.state==='play'&&G.writeOpen){
    if(!G.write.tiles&&!G.write.res){G.write.tiles=true;renderWrite()} // controller: switch to tiles
    pad.navT-=dt;let dir=0;if(ay<-0.5||ax<-0.5)dir=-1;else if(ay>0.5||ax>0.5)dir=1;
    if(dir&&pad.navT<=0){pad.navT=0.2;menuNav($('#write'),dir,0)}if(!dir)pad.navT=0;
    if(pressed(0)){const a=document.activeElement;if(a&&$('#write').contains(a)&&a.tagName==='BUTTON')a.click();else menuNav($('#write'),1,0)}
    if(pressed(1))writeBack();
    return;
  }
  if(G.state==='play'){
    if(G.explainOpen){if(pressed(2)||pressed(1)||pressed(0)){closeExplain();if(pressed(0))advance()}return}
    if(pressed(2)){openExplain();return}
    if(UP()&&G.q&&G.q.type==='comp'){ // upright: D-pad / stick move the highlight between the words (A fires: render.js)
      pad.navT-=dt;const d=(ay<-0.5||ax<-0.5)?-1:(ay>0.5||ax>0.5)?1:0;
      if(d&&pad.navT<=0){pad.navT=0.22;upSel(d)}if(!d)pad.navT=0}
    if(pressed(9))pauseGame();if(pressed(3))replay();if(pressed(8))replay(true);if(pressed(4))revealText();if(pressed(1)){if(G.phase==='retry')skipRetry();else advance()}if(pressed(0))advance();
  } else {
    if(G.state==='paused'&&pressed(9)){resumeGame();return}
    const scr=visScreen();if(!scr)return;
    pad.navT-=dt;
    let dir=0;if(ay<-0.5)dir=-1;else if(ay>0.5)dir=1;let hz=0;if(ax<-0.5)hz=-1;else if(ax>0.5)hz=1;
    if(scr.id==='s-trail'){if(pressed(4))stepUnit(-1);if(pressed(5))stepUnit(1);
      if(hz&&!dir){if(pad.navT<=0){pad.navT=0.35;stepUnit(hz)}hz=0}} // LB / RB / D-pad ← → change unit
    if((dir||hz)&&pad.navT<=0){pad.navT=0.2;menuNav(scr,dir,hz)}
    if(!dir&&!hz&&!(scr.id==='s-trail'&&Math.abs(ax)>0.5))pad.navT=0;
    if(pressed(0)){const a=document.activeElement;if(a&&scr.contains(a)){if(a.tagName==='SELECT'){a.selectedIndex=(a.selectedIndex+1)%a.options.length;a.dispatchEvent(new Event('change'))}else a.click()}else menuNav(scr,1,0)}
    if(pressed(1)){const b=scr.querySelector('[data-back]');if(b)b.click();else if(G.state==='paused')resumeGame()}
  }
}
function menuNav(scr,dir,hz){
  const els=[...scr.querySelectorAll('button,input,select')].filter(e=>e.offsetParent!==null&&!e.disabled);
  if(!els.length)return;const a=document.activeElement;let i=els.indexOf(a);
  if(i>=0&&hz){
    if(a.type==='range'){const st=+a.step||0.1;a.value=clamp(+a.value+hz*st,+a.min,+a.max);a.dispatchEvent(new Event('input'));return}
    if(a.tagName==='SELECT'){a.selectedIndex=clamp(a.selectedIndex+hz,0,a.options.length-1);a.dispatchEvent(new Event('change'));return}
  }
  const d=dir||hz;i=i<0?0:clamp(i+d,0,els.length-1);els[i].focus();els[i].scrollIntoView({block:'nearest'});sfx('ui');
}

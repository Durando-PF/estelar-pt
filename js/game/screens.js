/* Estelar: Português — game script, part: LAYOUT / SCREENS: fit, hub, trail map, menus, dashboard, settings, export / import; starts the game.
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= LAYOUT / SCREENS ================= */
/* Fit the stage to the window. Landscape: the 1280x720 stage, letterboxed.
   Portrait: a narrow stage (PW wide, as tall as the screen, at least PH_MIN) for the menus and, since UP (2026-12-01),
   for upright Atirador play too: W x H become PW x that height, the canvas follows, the HUD re-flows (css .portrait).
   Carga still needs landscape (updRotate). SAFE: the iPhone's status bar / home bar in stage pixels (upright only). */
const PW=560,PH_MIN=900;let STG={s:1,x:0,y:0},PORTRAIT=false,SAFE={t:0,b:0};
const UP=()=>PORTRAIT; // upright play layout (tiles in a column, ship fixed, tap only)
const STANDALONE=()=>!!(navigator.standalone||matchMedia('(display-mode: standalone)').matches||matchMedia('(display-mode: fullscreen)').matches||document.fullscreenElement);
function viewSize(){ // the area the browser really shows: smallest of the layout and (unzoomed) visual viewport
  const d=document.documentElement,v=window.visualViewport;
  let w=Math.min(innerWidth,d.clientWidth||innerWidth),h=Math.min(innerHeight,d.clientHeight||innerHeight);
  if(v&&Math.abs(v.scale-1)<0.01){w=Math.min(w,v.width);h=Math.min(h,v.height)}
  return [w,h];
}
const safeProbe=(()=>{const e=document.createElement('div');e.style.cssText='position:fixed;left:0;top:0;width:0;height:0;visibility:hidden;pointer-events:none;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)';document.body.appendChild(e);return e})();
/* iPhone Home Screen app, upright (owner's report 2026-12-03: 402x812 on a 402x874 screen): iOS can report a height short
   by exactly the status bar while it draws the page from the very top, which leaves a black strip at the bottom. Only then
   (installed iOS app, full width, missing height = top inset) the stage takes the whole screen; otherwise null. */
const HOMEBAR=34; // upright home bar (CSS px): the strip holds it, whatever bottom inset iOS reports meanwhile
function strippedHeight(vw,vh,st){
  return navigator.standalone===true&&st>=20&&vw<vh&&Math.abs(vw-screen.width)<=1&&Math.abs(screen.height-vh-st)<=2?screen.height:null;
}
function fit(){
  if(chargeTyping())return; // the phone keyboard is open: not a turn
  const [vw,vh0]=viewSize(),was=PORTRAIT;
  const cs=getComputedStyle(safeProbe),st=parseFloat(cs.paddingTop)||0,full=strippedHeight(vw,vh0,st),vh=full||vh0;
  const sb=Math.max(parseFloat(cs.paddingBottom)||0,full?HOMEBAR:0);
  for(const e of [document.documentElement,document.body])e.style.height=full?full+'px':''; // so iOS has page to paint there
  PORTRAIT=vh>vw;
  document.body.classList.toggle('portrait',PORTRAIT);
  document.body.classList.toggle('touch',IS_TOUCH);
  const bw=PORTRAIT?PW:1280,bh=PORTRAIT?Math.max(PH_MIN,Math.round(PW*vh/vw)):720;
  const s=Math.min(vw/bw,vh/bh);
  STG={s,x:(vw-bw*s)/2,y:(vh-bh*s)/2};
  const box=$('#box');box.style.width=bw+'px';box.style.height=bh+'px';
  box.style.transform=`translate(${STG.x}px,${STG.y}px) scale(${s})`;
  SAFE=PORTRAIT?{t:Math.round(Math.max(0,st-STG.y)/s),b:Math.round(Math.max(0,sb-STG.y)/s)}:{t:0,b:0}; // the part of the inset the stage really covers
  box.style.setProperty('--sat',SAFE.t+'px');box.style.setProperty('--sab',SAFE.b+'px');
  const resized=W!==bw||H!==bh;W=bw;H=bh;
  cv.style.width=W+'px';cv.style.height=H+'px';
  K=Math.min(Math.min(vw/W,vh/H)*(devicePixelRatio||1),HQ()?1.5:0.8);
  if(cv.width!==Math.round(W*K)||cv.height!==Math.round(H*K)){cv.width=Math.round(W*K);cv.height=Math.round(H*K)}
  if(resized)respreadStars();
  if(scrollX||scrollY)scrollTo(0,0);
  if(resized&&(G.state==='play'||G.state==='paused'))relayoutRun(was!==PORTRAIT);
  updRotate();
}
/* The phone turned (or the screen changed size) during a run: an Atirador run pauses on a real turn (pause screen;
   resumeGame keeps the pause out of the decision time); the current question's tiles and the ship are re-placed for
   the new stage, and a shot in flight is dropped (it answers nothing). Carga upright: updRotate's Gire o celular. */
function relayoutRun(turned){
  G.bullets=G.bullets.filter(b=>!b.to);TP.id=null;TP.tx=null;G.sel=null;
  placePlayer();placeTiles();
  if(turned&&G.state==='play'&&!needLandscape())pauseGame();
}
// Only Carga (and any non-gap scene) needs the phone sideways; the Atirador's gap questions play upright (UP).
const needLandscape=()=>!!(G.q&&G.q.type!=='comp');
function updRotate(){
  const need=PORTRAIT&&(G.state==='play'||G.state==='paused')&&needLandscape();
  $('#rotate').classList.toggle('hidden',!need);
  if(need&&G.state==='play')pauseGame();
}
addEventListener('resize',fit);
// "Gire o celular" (Carga upright) has a way out: Voltar ends the run and goes back to its map (CS3)
$('#rotback').onclick=()=>{sfx('ui');if(G.state==='play'||G.state==='paused')quitRun()};
addEventListener('orientationchange',()=>{setTimeout(fit,250);setTimeout(fit,800)});
// no pinch / double-tap zoom inside the game (iOS ignores user-scalable=no)
['gesturestart','gesturechange'].forEach(t=>document.addEventListener(t,e=>e.preventDefault(),{passive:false}));
// Hidden dev switch: 5 taps on the Configurações title within 3 s turn the stutter probe (js/perf.js) on or off,
// for the Home Screen app, which always opens without ?perf. Takes effect the next time the game opens.
{let taps=[];$('#settitle').addEventListener('click',()=>{const t=now();taps=taps.filter(x=>t-x<3000);taps.push(t);
  if(taps.length<5||!window.EstelarPerfSwitch)return;taps=[];
  toast(window.EstelarPerfSwitch()?'Medição de travadas LIGADA — feche e abra o jogo.':'Medição de travadas desligada — feche e abra o jogo.')})}
const noPinch=e=>{if(e.touches.length>1)e.preventDefault()};
document.addEventListener('touchmove',noPinch,{passive:false});
// During play: no browser gestures anywhere (touch-action:none on the whole page, black bars included) and no
// page-wide non-passive touchmove listener, so iOS never waits to decide whether a drag is its own scroll / zoom /
// double-tap (owner's ?perf report: ~0.32 s stalls during drags with no script work). Pinch stays blocked by the
// gesturestart handler above. Menus keep normal scrolling.
function setPlaying(on){
  if(document.documentElement.classList.contains('playing')===on)return;
  document.documentElement.classList.toggle('playing',on);
  if(on)document.removeEventListener('touchmove',noPinch,{passive:false});
  else document.addEventListener('touchmove',noPinch,{passive:false});
}
addEventListener('scroll',()=>{if(scrollX||scrollY)scrollTo(0,0)});
if(window.visualViewport)visualViewport.addEventListener('resize',fit);
const CAN_FS=!!(document.documentElement.requestFullscreen);
function toggleFS(){
  if(!CAN_FS){if(IS_IOS)toast('iPhone: tap Share → Add to Home Screen to play full screen.');return}
  try{if(document.fullscreenElement)document.exitFullscreen();
  else document.documentElement.requestFullscreen().catch(()=>toast('Fullscreen was blocked by the viewer — open the page in its own tab.'))}catch(e){}
}
function showScreen(id){
  $$('.screen').forEach(s=>s.classList.add('hidden'));
  setPlaying(!id&&G.state==='play');
  if(!id)return;
  const el=$('#s-'+id);el.classList.remove('hidden');el.scrollTop=0;
  if(id==='hub'){renderHub();backupNudge()}if(id==='welcome')renderWelcome(1);if(id==='trail'){renderTrail();backupNudge()}if(id==='worlds')renderWorlds();if(id==='review')renderReview();
  if(id==='menu')renderMenu();if(id==='levels')renderLevels();if(id==='custom')renderCustom();if(id==='dash')renderDash();if(id==='settings')renderSettings();
  if(!IS_TOUCH){const f=(id==='trail'&&shipAt&&shipAt.startsWith('side:')&&el.querySelector(`[data-side="${shipAt.slice(5)}"]`))||el.querySelector('.node.cur,#wlist .wcard.cur')||el.querySelector('#wlist .wcard:not(.soon)')||el.querySelector('#sc-go,#im-go,#hubplay')||[...el.querySelectorAll('button,select,input')].find(e=>e.offsetParent!==null);if(f)setTimeout(()=>f.focus({preventScroll:true}),30)}
  updRotate();
}
// Voltar: a button's data-back names its target; empty = the screen you came from.
let backTo='hub';
document.addEventListener('click',e=>{
  const go=e.target.closest('[data-go]');const back=e.target.closest('[data-back]');const act=e.target.closest('[data-act]');
  if(back&&back.id==='homebtn'&&mapSide){sfx('ui');closeSide();return} // inside a side station: back to its unit first
  if(go){sfx('ui');const g=go.dataset.go;
    if(g==='campaign')startRun('campaign');else if(g==='weak')startRun('weak');
    else{const cur=visScreen()&&visScreen().id.slice(2);if(cur&&cur!==g&&cur!=='step'&&cur!=='import')backTo=cur;showScreen(g)}}
  if(back){sfx('ui');showScreen(back.dataset.back||backTo)}
  if(act){sfx('ui');if(act.dataset.act==='export')exportProgress();else if(act.dataset.act==='import')$('#impfile').click()}
});
/* ---------- Revisão de hoje: everything due (all units are open) ---------- */
const openForms=game=>UNITS.filter(u=>u.game===game).flatMap(u=>u.forms).filter((f,i,a)=>a.indexOf(f)===i);
const dueForms=game=>openForms(game).filter(memDue).sort((a,b)=>fs(a).m.due-fs(b).m.due);
function reviewPool(game){
  const due=dueForms(game).slice(0,12);
  if(due.length>=4)return due;
  const learning=openForms(game).filter(f=>fs(f).att>0&&!(fs(f).m&&fs(f).m.ivl>0)&&!due.includes(f)).sort((a,b)=>weakScore(a)-weakScore(b));
  return due.concat(learning).slice(0,8);
}
const GAME_NAME={objects:'Palavras (cargas)',shooter:'Gramática'};
function renderReview(){
  $('#rv-btns').innerHTML=['objects','shooter'].map(g=>{const n=dueForms(g).length,p=reviewPool(g).length;
    return p?`<button class="btn main" data-rev="${g}">${GAME_NAME[g]} ▸<small>${n?n+' para revisar hoje':'nada vencido — praticar as que você está aprendendo'}</small></button>`
            :`<button class="btn" disabled style="opacity:.55">${GAME_NAME[g]}<small>nada para revisar ✓</small></button>`}).join('');
  $$('#rv-btns [data-rev]').forEach(b=>b.onclick=()=>startRun('review',b.dataset.rev));
}
$('#ranktoggle').onclick=()=>{
  const toggle=$('#ranktoggle');
  toggle.setAttribute('aria-expanded',String(toggle.getAttribute('aria-expanded')!=='true'));
};
$('#revbtn').onclick=()=>{sfx('ui');showScreen('review')};
/* ---------- hub (home screen, H3a): one place per game; data content/hub.js, markup js/hub.js ---------- */
const HUB=window.EstelarHub||null,PLACES=(window.ESTELAR_CONTENT&&window.ESTELAR_CONTENT.hub&&window.ESTELAR_CONTENT.hub.PLACES)||[];
const placeOf=game=>HUB?HUB.placeFor(PLACES,game):null;
const gameTag=game=>{const p=placeOf(game);return p?p.name+' · ':''};
let mapGame=null; // the game whose map is open (each place opens the map showing only its game's units)
// CS2: Carga has no trail of its own: its units are side stations on the Atirador trail. openMap('objects') (a Carga
// run's Mapa / quit) opens that trail: inside the station the run came from, else beside the recommended Carga unit's
// grammar unit with that station focused.
const mapOf=game=>game==='objects'?SIDE_GAME:game;
let sideFocus=null; // a station to focus once when the trail opens (session only)
function openMap(game){
  if(game==='objects'){
    const u=sess&&sess.step&&sess.step.unit,r=recommend('objects').step,s=u&&u.host?u:r&&r.unit.host?r.unit:null;
    if(s){mapUnit=s.host.id;mapSide=u===s?s.id:null;sideFocus=u===s?null:s.id}
    mapGame=SIDE_GAME;showScreen('trail');return;
  }
  if(game&&game!==mapGame){mapSide=null;if(!UNITS.some(u=>u.id===mapUnit&&u.game===game))mapUnit=null} // keep a unit of this game (a run's)
  mapGame=game||mapGame;showScreen('trail')}
const recText=rec=>rec.kind==='review'?'Revisão · '+rec.n+' '+(rec.game==='objects'?'palavras':'estruturas'):rec.step.unit.title+' · '+rec.step.name;
const recGame=rec=>rec.kind==='review'?rec.game:rec.step.unit.game;
function renderHub(){
  const el=$('#s-hub');if(!HUB){el.innerHTML='<p class="sub">Could not load js/hub.js.</p>';return}
  const rec=recommend(),stars={};
  for(const st of STEPS){const a=stars[st.unit.game]||(stars[st.unit.game]=[0,0]);a[0]+=starsOf(st);a[1]+=3}
  el.innerHTML=HUB.html(PLACES,{stars,play:recText(rec),playPlace:placeOf(recGame(rec))});
  document.body.classList.toggle('lowfx',!HQ());
  $('#hubplay').onclick=()=>playRecommended();
  $$('#s-hub [data-place]').forEach(b=>b.onclick=()=>{const p=PLACES.find(x=>x.id===b.dataset.place);if(!p)return;sfx('ui');
    if(p.url&&HUB.playable(p)){location.href=p.url;return} // a separate game (Estelar Vida)
    if(!HUB.playable(p)||!gameUnits(p.game).length){toast(p.soonText||p.name+': em breve.');return}
    mapUnit=null;mapSide=null;if(p.game===SIDE_GAME&&WORLDS.length)showScreen('worlds');else openMap(p.game)});
  // the welcome: only while Nave is on the hub (?dev, pt); by itself once, then from the ? button
  if(WEL&&PLACES.some(p=>p.id==='nave')){
    $('#s-hub .hub-icons').insertAdjacentHTML('afterbegin','<button class="btn hub-ico wl-help" data-go="welcome" aria-label="Como funciona / How it works">?</button>');
    if(!WEL.seen()){WEL.mark();queueMicrotask(()=>showScreen('welcome'))}
  }
}
const WEL=window.EstelarWelcome||null;
function renderWelcome(page){
  const el=$('#s-welcome');el.innerHTML=WEL.html(page,PLACES,(window.ESTELAR_NAVE||{}).THINGS);el.scrollTop=0;
  const n=$('#wl-next'),s=$('#wl-ship');
  if(n)n.onclick=()=>{sfx('ui');renderWelcome(2)};
  if(s)s.onclick=()=>{sfx('ui');location.href='nave.html?dev'};
  if(page===2)giftSound(el.querySelectorAll('.wl-gift li').length,WEL.AT,WEL.GAP);
  const f=n||s;if(f&&!IS_TOUCH)setTimeout(()=>f.focus({preventScroll:true}),40); // after showScreen's own focus
}
/* ---------- world picker (W2): the Atirador's grammar worlds (trail.js WORLDS) ---------- */
/* Hub → Atirador opens this screen: one card per world (its units' planets, name, examples, level range, stars of its
   grammar units and their Carga stations, progress), the world of the recommended step marked with the ship and
   "Continuar". A card opens that world's unit screen (openWorld); a future world ("em breve") starts nothing.
   ◂ / Esc / B → hub; the trail's ◂ comes back here. Drawn once per visit; the pulse is CSS (off in Leves). */
function worldStats(w){const SS=w.units.flatMap(u=>u.steps.concat(...u.sides.map(s=>s.steps)));
  return {got:SS.reduce((a,st)=>a+starsOf(st),0),all:SS.length*3,played:SS.filter(stepDone).length,n:SS.length,cargas:w.units.reduce((a,u)=>a+u.sides.length,0)}}
// a world's picture: its units' planets round the first one (art we have); a future world: a dim vector planet
function worldPic(w){
  if(!w.units.length)return `<span class="w-art"><span class="w-main"><span class="u-art noimg"><svg viewBox="0 0 160 120" aria-hidden="true">${planetVector({game:'shooter',look:{color:'#4a4880',shade:'#2e2c5e',light:'#7a78b0'}},80,60)}</svg></span></span></span>`;
  const us=w.units.slice(0,8),n=us.length-1;
  return `<span class="w-art">`+us.map((u,i)=>{if(!i)return `<span class="w-main">${planetPic(u)}</span>`;
    const a=-Math.PI/2+(i-1)/Math.max(1,n)*Math.PI*2;
    return `<span class="w-moon" style="left:${(50+Math.cos(a)*42).toFixed(1)}%;top:${(50+Math.sin(a)*40).toFixed(1)}%">${planetPic(u)}</span>`}).join('')+`</span>`;
}
const plural=(n,one,many)=>n+' '+(n===1?one:many);
function renderWorlds(){
  const pl=placeOf(SIDE_GAME),rec=recommend(),ru=rec.step&&(rec.step.unit.host||rec.step.unit),cw=ru&&worldOf(ru);
  $('#wname').textContent=pl?`${pl.icon||''} ${pl.name.toUpperCase()}`:'ATIRADOR';
  document.body.classList.toggle('lowfx',!HQ());
  $('#wlist').innerHTML=WORLDS.map(w=>{
    const soon=w.soon||!w.units.length,head=`${worldPic(w)}<b class="w-name">${esc(w.name.toUpperCase())}</b><span class="w-line">${esc(w.line)}</span>`;
    if(soon)return `<button class="wcard soon" data-world="${w.id}" aria-label="${esc(w.name+', em breve')}">${head}<span class="w-meta"><span class="w-lv">${esc(w.cefr)}</span><span>em breve</span></span></button>`;
    const s=worldStats(w),done=s.played===s.n,cur=w===cw;
    return `<button class="wcard${cur?' cur':''}${done?' done':''}" data-world="${w.id}" aria-label="${esc(w.name+', '+s.got+' de '+s.all+' estrelas'+(cur?', você está aqui':''))}">${head}`+
      (cur?'<img class="w-ship" src="art/map/ship.webp" alt="" onerror="this.style.display=\'none\'">':'')+
      `<span class="w-meta"><span class="w-lv">${esc(w.cefr)}</span><span class="st">★ ${s.got} / ${s.all}</span>${done?'<em class="ok">✓</em>':''}<span class="w-n">${plural(w.units.length,'unidade','unidades')}</span><span class="w-n">${plural(s.cargas,'carga','cargas')}</span>`+
      `<span class="meter"><i style="width:${Math.round(s.played/Math.max(1,s.n)*100)}%"></i></span>`+
      (cur&&rec.step?`<span class="w-here">▸ Continuar: ${esc(rec.step.unit.title+' · '+rec.step.name)}</span>`:'')+`</span></button>`;
  }).join('');
  $$('#wlist [data-world]').forEach(b=>b.onclick=()=>{const w=WORLDS.find(x=>x.id===b.dataset.world);if(!w)return;sfx('ui');
    if(w.soon||!w.units.length){toast(w.name+': em breve.');return}openWorld(w.id)});
}
/* ---------- trail screen (H2: one unit at a time) ---------- */
/* Each game's trail shows one unit: a card (planet, title, level, stars, progress bar, ‹ ›) and the unit's steps going
   down the screen in a gentle zigzag, the next one glowing with your ship beside it, then a Próxima card for the next
   unit (a preview, never a lock). Nothing is locked. Drawn once per unit view; only the ship and the glow move. */
const ROW=150,PATH_W=360,PATH_MID=180,PATH_TOP=84; // ROW: a step's picture + label never touch the next one
let mapUnit=null; // the unit on screen (this session only, never saved)
let mapSide=null; // CS: the side station (cargo unit) opened on the Atirador trail, or null (session only, never saved)
const SIDE_GAME='shooter'; // the trail whose units carry the side stations
const sideLabel=u=>'📦 '+u.title;
let unitCelebrate=null; // H2 slice 3: a unit a run just completed; its trail card celebrates once (session only)
function mapRand(seed){let x=seed;return()=>{x=(x*16807)%2147483647;return (x-1)/2147483646}}
// a unit's step positions (dot centres) in the 360-px step column
// P1: each unit has its own road shape (by its place in its game: wave, zigzag, swing, arc, then round again) and the
// unit's planet sits on the road after the last step (L.planet). x stays within 80..280 so step buttons fit the column.
const ROAD_SHAPES=['wave','zig','swing','arc'];
function unitLayout(u){
  const L={nodes:{},route:[]},n=u.steps.length,k=Math.max(0,(u.world&&!u.host&&u.world.units.includes(u)?u.world.units:gameUnits(u.game)).indexOf(u)),shape=ROAD_SHAPES[k%ROAD_SHAPES.length];
  const fx=i=>shape==='zig'?PATH_MID+(i%2?100:-100):shape==='swing'?PATH_MID+Math.sin(i*0.75+1.2)*100:shape==='arc'?PATH_MID+Math.cos(i*Math.PI/Math.max(1,n-1))*100:PATH_MID+Math.sin(i*1.05)*90;
  const cx=x=>Math.round(Math.min(280,Math.max(80,x)));
  u.steps.forEach((st,i)=>{const x=cx(fx(i)),y=PATH_TOP+i*ROW;L.nodes[st.id]={x,y};L.route.push([x,y])});
  const py=PATH_TOP+n*ROW+16;L.planet={x:shape==='zig'||shape==='arc'?PATH_MID:Math.round(Math.min(250,Math.max(110,fx(n)))),y:py};
  L.shape=shape;L.H=py+120;return L;
}
// the road between two points: a smooth curve (zigzag: straight), as an SVG path piece
function roadPiece(L,i){
  const P=L.route.concat([[L.planet.x,L.planet.y]]),a=P[i],b=P[i+1];if(!b)return '';
  if(L.shape==='zig')return `M${a[0]} ${a[1]} L${b[0]} ${b[1]}`;
  const p0=P[i-1]||a,p3=P[i+2]||b,t=1/6;
  return `M${a[0]} ${a[1]} C${(a[0]+(b[0]-p0[0])*t).toFixed(1)} ${(a[1]+(b[1]-p0[1])*t).toFixed(1)} ${(b[0]-(p3[0]-a[0])*t).toFixed(1)} ${(b[1]-(p3[1]-a[1])*t).toFixed(1)} ${b[0]} ${b[1]}`;
}
// the unit's planet on the road: plays the unit's next step; glows once every step is played
function planetHTML(u,P,complete){
  return `<button class="uplanet${complete?' done':''}" data-planet="${u.id}" style="left:${P.x-80}px;top:${P.y-62}px" aria-label="${esc(u.title+(complete?', completa':', jogar o próximo passo'))}">${planetPic(u)}<b>${esc(u.host?sideLabel(u):'Planeta · '+u.title)}</b><small>${complete?'completa ✓':'toque para jogar'}</small></button>`;
}
// a unit's picture (look.img) with its vector drawing as the fallback (shows if the picture is missing or fails)
function planetPic(u){
  const vec=`<svg viewBox="0 0 160 120" aria-hidden="true">${planetVector(u,80,60)}</svg>`,L=u.look;
  if(!L||!L.img)return `<span class="u-art noimg">${vec}</span>`;
  return `<span class="u-art"><img src="${esc(L.img)}" alt="" onerror="this.parentNode.classList.add('noimg')">${vec}</span>`;
}
function planetVector(u,x,y){
  const o='';
  if(u.game==='objects')return `<g transform="translate(${x-46} ${y-30})"${o}><rect x="2" y="26" width="30" height="16" rx="2" fill="#3d7bd9"/><rect x="60" y="26" width="30" height="16" rx="2" fill="#3d7bd9"/><rect x="30" y="32" width="32" height="5" fill="#c6d4ee"/><polygon points="34,12 58,12 68,32 58,52 34,52 24,32" fill="#dfe6f5"/><polygon points="34,12 58,12 63,22 29,22" fill="#ffffff"/><circle cx="46" cy="34" r="8" fill="#ff9d3c"/><rect x="44" y="0" width="4" height="12" fill="#c6d4ee"/><circle cx="46" cy="1" r="3.5" fill="#ffd23f"/></g>`;
  const L=u.look||{color:'#7a7ab8',shade:'#55558a',light:'#c8c8ee'};
  const ring=L.ring?`<ellipse cx="${x}" cy="${y+3}" rx="72" ry="15" fill="none" stroke="${L.ring}" stroke-width="6" opacity=".9"/>`:'';
  const front=L.ring?`<path d="M${x-72} ${y+3} A72 15 0 0 0 ${x+72} ${y+3}" fill="none" stroke="${L.ring}" stroke-width="6"/>`:'';
  return `<g${o}>${ring}<circle cx="${x}" cy="${y}" r="46" fill="${L.color}"/><path d="M${x} ${y-46} A46 46 0 0 1 ${x} ${y+46} A32 46 0 0 0 ${x} ${y-46} Z" fill="${L.shade}"/><circle cx="${x-15}" cy="${y-15}" r="10" fill="${L.light}"/><circle cx="${x+14}" cy="${y+18}" r="6" fill="${L.shade}"/><circle cx="${x-20}" cy="${y+20}" r="3.5" fill="${L.shade}"/>${front}</g>`;
}
// the step that glows in a unit: the game's recommended step when it is in this unit, else the unit's first unplayed step
function focalStep(u,rec){return rec.step&&rec.step.unit===u?rec.step:u.steps.find(st=>!stepDone(st))||null}
function renderTrail(dir){
  const R=rankOf(S.player.xp);
  $('#rankname').textContent=R.r.name;
  $('#ranktoggle').textContent=R.r.name;
  $('#rankbar').style.width=(R.next?Math.round((S.player.xp-R.r.xp)/(R.next.xp-R.r.xp)*100):100)+'%';
  $('#rankxp').textContent=R.next?S.player.xp+' / '+R.next.xp+' XP → '+R.next.name:S.player.xp+' XP · patente máxima';
  const due=dueForms('objects').length+dueForms('shooter').length;
  $('#revinfo').textContent=due?due+' para revisar':'em dia ✓';$('#revn').textContent=due||'✓';$('#revbtn').classList.toggle('main',due>0);
  $('#revbtn').setAttribute('aria-label','Revisão de hoje: '+(due?due+' para revisar':'em dia'));
  // one game's trail (H3a): only its units; the header names the game
  if(!mapGame||!gameUnits(mapGame).length)mapGame=mapOf(recommend().step.unit.game);
  // the Atirador trail also counts its side stations' stars (CS2)
  const US=gameUnits(mapGame),SS=US.flatMap(u=>u.steps.concat(...u.sides.map(s=>s.steps))),pl=placeOf(mapGame);
  $('#starsum').textContent=SS.reduce((a,st)=>a+starsOf(st),0)+' / '+SS.length*3;
  const rec=recommend(mapGame===SIDE_GAME?undefined:mapGame),low=!HQ(); // the Atirador trail: both games (its stations)
  $('#revbtn').classList.toggle('reco',rec.kind==='review');
  document.body.classList.toggle('lowfx',low);
  // which unit: the one already on screen; else the unit of the game's recommended step
  if(!US.some(u=>u.id===mapUnit)){const ru=rec.step&&(rec.step.unit.host||rec.step.unit);mapUnit=ru&&ru.game===mapGame?ru.id:US[0].id}
  const host=US.find(u=>u.id===mapUnit),WU=trailUnits(host),ui=WU.indexOf(host),wd=mapGame===SIDE_GAME?worldOf(host):null;
  // W: the Atirador trail shows one world; the header names it (its game's icon), the arrows and the count stay in it
  const hn=wd?wd.name:pl?pl.name:'';
  {const hb=$('#homebtn'),toW=mapGame===SIDE_GAME&&WORLDS.length>0;hb.dataset.back=toW?'worlds':'hub';hb.setAttribute('aria-label',toW?'Mundos':'Início')}
  $('#mapname').innerHTML=hn?`${esc(pl&&pl.icon||'')} ${esc(hn.toUpperCase())}`:'ESTELAR<span>//</span>PT';$('#mapname').title=pl?pl.rule||'':'';$('#mapname').classList.toggle('long',hn.length>12);
  if(mapSide&&(mapGame!==SIDE_GAME||!host.sides.some(x=>x.id===mapSide)))mapSide=null;
  const side=mapSide?host.sides.find(x=>x.id===mapSide):null,u=side||host,L=unitLayout(u);
  // the recommendation is this unit's side station: it glows instead of a step, and the ship waits at it (CS2)
  const recSide=!side&&rec.step&&rec.step.unit.host===u?rec.step.unit:null,cur=recSide?null:focalStep(u,rec);
  // CS1: a grammar unit's side station sits beside the step column, level with the first step from the 3rd on that
  // swings away from the middle, on the side the path leaves free
  const st0=!side&&mapGame===SIDE_GAME&&u.sides[0]||null;let SP=null;
  if(st0){let k=u.steps.findIndex((st,i)=>i>=2&&Math.abs(L.nodes[st.id].x-PATH_MID)>40);if(k<0)k=Math.min(2,u.steps.length-1);
    const N=L.nodes[u.steps[k].id];SP={at:u.steps[k].id,x:N.x>PATH_MID?70:290,y:N.y,from:N};L.nodes['side:'+st0.id]={x:SP.x,y:SP.y}}
  // the unit card
  const got=u.steps.reduce((a,st)=>a+starsOf(st),0),played=u.steps.filter(st=>stepDone(st)).length;
  $('#upic').innerHTML=planetPic(u);$('#upic').dataset.unit=u.id;
  $('#map').style.setProperty('--trail-planet',!side && u.look && u.look.img?'url("'+new URL(u.look.img,document.baseURI).href+'")':'none');
  $('#utitle').textContent=(side?sideLabel(u):u.title).toUpperCase()+(u.cefr?' · '+u.cefr:'');
  // the header names the world; the card names the group in it
  const gl=wd?host.group||'':'';$('#ugroup').textContent=gl.toUpperCase();$('#ugroup').classList.toggle('hidden',!gl);
  $('#uname').textContent=side?u.name+' · ao lado da '+host.title:u.name;
  $('#ustars').textContent='★ '+got+' / '+u.steps.length*3;
  $('#ubar').style.width=Math.round(played/u.steps.length*100)+'%';
  const complete=played===u.steps.length,party=complete&&unitCelebrate===u.id;if(party)unitCelebrate=null;
  $('#unitcard').classList.toggle('complete',complete);$('#unitcard').classList.toggle('party',party);
  $('#utitle').textContent+=complete?' · ✓':'';
  $('#ucount').textContent=side?'':(ui+1)+' / '+WU.length;
  $('#uprev').disabled=ui===0;$('#unext').disabled=ui===WU.length-1;
  $('#uprev').classList.toggle('hidden',!!side);$('#unext').classList.toggle('hidden',!!side);$('#uback').classList.toggle('hidden',!side);
  if(side)$('#uback').setAttribute('aria-label','Voltar à '+host.title);
  // Próxima: the next unit in this world; at a world's last unit, the next world that has units (W)
  const nx=!side&&WU[ui+1],nw=!side&&!nx&&wd?nextWorld(wd):null,nb=$('#nextunit');nb.classList.toggle('hidden',!nx&&!nw);
  nb.innerHTML=nx?`<small>PRÓXIMA · ${esc(nx.title.toUpperCase())}${nx.cefr?' · '+nx.cefr:''}</small><span>${esc(nx.name)}</span><i>›</i>`
    :nw?`<small>PRÓXIMO MUNDO · ${esc(nw.cefr)}</small><span>${esc(nw.name)}</span><i>›</i>`:'';
  nb.setAttribute('aria-label',nx?'Próxima unidade: '+nx.title+', '+nx.name:nw?'Próximo mundo: '+nw.name:'');nb.classList.toggle('hl',complete);
  // the step column: a few stars, the route (bright where played), a glow under the next step
  const W=PATH_W,H=L.H,g=[],rnd_=mapRand(7+ui*13);
  for(let i=0;i<16;i++){const r=rnd_()<.2?1.8:1;g.push(`<circle cx="${(rnd_()*W).toFixed(0)}" cy="${(rnd_()*H).toFixed(0)}" r="${r}" fill="#fff" opacity="${(.3+rnd_()*.5).toFixed(2)}"${!low&&i%5===0?' class="twinkle"':''}/>`)}
  // P1: the road in the unit's own colour and shape, bright where played, a dotted centre line, on to the planet
  const lk=u.look||{},rc=lk.color||'#6b6bd0',rl=lk.light||'#c8c8ee',road=u.steps.map((_,i)=>roadPiece(L,i)).join(' ');
  g.push(`<path class="road" d="${road}" fill="none" stroke="${rc}" stroke-opacity=".22" stroke-width="28" stroke-linejoin="round" stroke-linecap="round"/>`);
  g.push(`<path d="${road}" fill="none" stroke="${rc}" stroke-opacity=".6" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/>`);
  u.steps.forEach((st,i)=>{if(stepDone(st))g.push(`<path class="played" d="${roadPiece(L,i)}" fill="none" stroke="${rl}" stroke-width="6" stroke-linecap="round" opacity=".9"/>`)});
  g.push(`<path d="${road}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2.5" stroke-dasharray="2 12" stroke-linecap="round"/>`);
  if(cur){const N=L.nodes[cur.id];g.push(`<circle class="glow" cx="${N.x}" cy="${N.y}" r="54" fill="#9fe8ff" opacity=".14"/>`)}
  if(SP)g.push(`<path d="M${SP.from.x} ${SP.from.y} Q ${(SP.from.x+SP.x)/2} ${SP.y-44} ${SP.x} ${SP.y}" fill="none" stroke="#ffd23f" stroke-width="3" stroke-dasharray="6 6" opacity=".75"/>`);
  // the steps: real buttons in path order, so keyboard / controller / screen readers walk the path
  const html=[];
  for(const st of u.steps){
    const N=L.nodes[st.id],dn=stepDone(st),r=srec(st);
    const cls=['node','open',dn?'done':'',st===cur?'cur':'',st.boss?'boss':''].join(' ');
    const stars=dn?'★'.repeat(r.stars)+'<span style="color:#3b3890">'+'★'.repeat(3-r.stars)+'</span>':'';
    const ok=dn?'<em class="ok">✓</em>':'';
    html.push(`<button class="${cls}" style="left:${N.x-60}px;top:${N.y-(st.boss?36:32)}px" data-step="${st.id}" aria-label="${esc(u.title+', '+st.name+(dn?' (feito)':'')+(st===cur?' (próximo)':''))}">${st.img?`<span class="dot pic${st.imgIcon?' ico':''}"><img src="${esc(st.img)}" alt="" onerror="this.parentNode.classList.add('noimg')"><i>${st.icon}</i>${ok}</span>`:`<span class="dot">${st.icon}${ok}</span>`}<span class="lab"><b>${esc(st.name)}</b>${stars?`<span class="st">${stars}</span>`:`<small>${st===cur?'próximo':'aberto'}</small>`}</span></button>`);
    if(SP&&SP.at===st.id)html.push(sideHTML(st0,SP,rec)); // right after the step it sits beside: ↑ ↓ / D-pad reach it in order
  }
  html.push(planetHTML(u,L.planet,complete)); // P1: the unit's planet on the road, after the last step
  // a few asteroids beside the road (seeded per unit), between steps, away from the mascot and the side station
  {const ar=mapRand(31+ui*17+(side?7:0)),near=SP?u.steps.findIndex(st=>st.id===SP.at):-9;
   const R=L.route.concat([[L.planet.x,L.planet.y]]);let put=0;
   for(let i=1;i<R.length-1&&put<3;i++){if(i===near||i+1===near)continue;put++;
     const a=R[i],b=R[i+1],mx=(a[0]+b[0])/2,sz=26+Math.round(ar()*24),x=mx>PATH_MID?14:PATH_W-14-sz;
     html.push(`<img class="aster" src="art/map/asteroid_${1+Math.floor(ar()*3)}.webp" alt="" onerror="this.remove()" style="left:${x}px;top:${Math.round((a[1]+b[1])/2-sz/2)}px;width:${sz}px">`)}}
  // the astronaut floats beside the first steps (thumbs up; cheering once the unit is finished); a missing picture just goes
  // (on the side the road leaves free between the first two steps)
  // (first step off to one side: level with it on the free side; else between the first two steps, away from the road)
  {const n0=L.route[0],n1=L.route[1]||n0,off=Math.abs(n0[0]-PATH_MID)>=60,right=off?n0[0]<PATH_MID:(n0[0]+n1[0])/2<PATH_MID-20;
   const top=off||SP&&SP.x<PATH_MID&&!right?PATH_TOP-64:PATH_TOP+Math.round(ROW*0.9);
   html.push(`<img class="mascot${complete?' cheer':''}${right?' right':''}" src="art/map/mascot_${complete?'cheer':'idle'}.webp" alt="" onerror="this.remove()" style="top:${top}px">`)}
  html.push(`<div id="ship"><img src="art/map/ship.webp" alt="" onerror="this.parentNode.classList.add('noimg')"><svg viewBox="0 0 40 40" width="40" height="40"><polygon points="20,2 36,34 20,28 4,34" fill="#3ff0ff"/><polygon points="20,2 20,28 4,34" fill="#1fb3c4"/><polygon points="14,31 20,40 26,31" fill="#ff4fd8"/><circle cx="20" cy="17" r="4" fill="#fff"/></svg></div>`);
  const path=$('#path');path.style.height=H+'px';
  path.innerHTML=`<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${g.join('')}</svg>`+html.join('');
  path.classList.remove('slide-l','slide-r');
  if(dir&&!low&&!REDUCED()){path.offsetWidth;path.classList.add(dir>0?'slide-l':'slide-r')}
  mapLayout=L;$('#map').scrollTop=0;
  const fs_=st0&&(sideFocus===st0.id||recSide===st0);sideFocus=null; // landing beside a Carga station: the ship waits at it
  moveShip(fs_?'side:'+st0.id:(cur||u.steps[u.steps.length-1]).id,true);
  $$('#path [data-step]').forEach(b=>{b.onclick=()=>openStep(STEP[b.dataset.step]);b.addEventListener('pointerdown',()=>{mapPress=true});b.addEventListener('focus',()=>moveShip(b.dataset.step,false,mapPress))});
  $$('#path [data-planet]').forEach(b=>{b.onclick=()=>openUnit(b.dataset.planet)});
  $$('#path [data-side]').forEach(b=>{b.onclick=()=>openSide(b.dataset.side);b.addEventListener('pointerdown',()=>{mapPress=true});b.addEventListener('focus',()=>moveShip('side:'+b.dataset.side,false,mapPress))});
  $('#ship').onclick=()=>{if(!shipAt)return;if(shipAt.startsWith('side:'))openSide(shipAt.slice(5));else openStep(STEP[shipAt])};
}
// a side station's button: the cargo station picture (vector fallback), its title, stars and ✓ when every step is played
function sideHTML(s,P,rec){
  const got=s.steps.reduce((a,st)=>a+starsOf(st),0),all=s.steps.length*3,done=s.steps.every(stepDone),reco=rec.step&&rec.step.unit===s;
  return `<button class="sidest${reco?' cur':''}${done?' done':''}" data-side="${s.id}" style="left:${P.x-56}px;top:${P.y-44}px" aria-label="${esc(s.title+', '+s.name+', estação lateral, '+got+' de '+all+' estrelas')}"><span class="sdot"><img src="${esc(s.look&&s.look.img||'art/map/station.webp')}" alt="" onerror="this.parentNode.classList.add('noimg')"><svg viewBox="0 0 160 120" aria-hidden="true">${planetVector(s,80,60)}</svg></span><b>${esc(sideLabel(s).toUpperCase())}</b><span class="st">★ ${got} / ${all}${done?' <em class="ok">✓</em>':''}</span></button>`;
}
// open / close a side station (the trail then shows that cargo unit's steps; ◂, Esc, B, ← / LB, a swipe go back)
function openSide(id){const s=UNITS.find(u=>u.id===id&&u.host);if(!s)return;sfx('ui');mapUnit=s.host.id;mapSide=id;renderTrail(1);
  if(!IS_TOUCH){const f=$('#path .node.cur')||$('#path [data-step]');if(f)f.focus({preventScroll:true})}}
function closeSide(){const id=mapSide;if(!id)return;mapSide=null;renderTrail(-1);
  const b=$(`#path [data-side="${id}"]`);if(b){if(!IS_TOUCH)b.focus({preventScroll:true});moveShip('side:'+id,true)}}
// W: the units the trail's arrows walk: on the Atirador trail, the shown unit's world; else the game's units
function trailUnits(host){const w=mapGame===SIDE_GAME&&worldOf(host);return w&&w.units.length?w.units:gameUnits(mapGame)}
// the next world after w (picker order) that has units, or null
function nextWorld(w){return WORLDS.slice(w.i+1).find(x=>!x.soon&&x.units.length)||null}
// open a world's unit screen on its unit of the recommended step, else the last unit played there, else its first
function openWorld(id){const w=WORLDS.find(x=>x.id===id);if(!w||w.soon||!w.units.length)return false;
  const r=recommend().step,ru=r&&(r.unit.host||r.unit),L=lastUnit('shooter');
  const u=ru&&ru.world===w?ru:L&&L.world===w?L:w.units[0];
  mapGame=SIDE_GAME;mapUnit=u.id;mapSide=null;showScreen('trail');return true}
// change the unit on screen: d = -1 / +1 (‹ ›, ← →, LB / RB, a sideways swipe, Próxima); false at either end
function showUnit(id,dir){
  mapUnit=id;mapSide=null;renderTrail(dir);
  if(!IS_TOUCH){const f=$('#path .node.cur')||$('#path [data-step]');if(f)f.focus({preventScroll:true})}
}
function stepUnit(d){
  if($('#s-trail').classList.contains('hidden'))return false;
  if(mapSide){if(d<0){sfx('ui');closeSide();return true}return false} // inside a side station: ← / LB / swipe go back
  const US=trailUnits(UNITS.find(u=>u.id===mapUnit)),i=US.findIndex(u=>u.id===mapUnit),j=i+d;
  if(i<0||j<0||j>=US.length)return false;
  sfx('ui');showUnit(US[j].id,d);return true;
}
$('#uprev').onclick=()=>stepUnit(-1);$('#uback').onclick=()=>{sfx('ui');closeSide()};$('#unext').onclick=()=>stepUnit(1);$('#nextunit').onclick=()=>{if(stepUnit(1))return;const h=UNITS.find(u=>u.id===mapUnit),w=h&&worldOf(h),nw=w&&nextWorld(w);if(nw&&!mapSide){sfx('ui');openWorld(nw.id)}};
$('#upic').onclick=()=>{if(mapUnit)openUnit(mapSide||mapUnit)};
// touch: a sideways swipe on the trail changes unit (the step column only scrolls up and down)
(()=>{let sw=null;const el=$('#tbody');
  el.addEventListener('pointerdown',e=>{sw=e.pointerType==='mouse'?null:{x:e.clientX,y:e.clientY,id:e.pointerId}});
  el.addEventListener('pointercancel',()=>{sw=null});
  el.addEventListener('pointerup',e=>{const d=sw;sw=null;if(!d||e.pointerId!==d.id)return;
    const dx=e.clientX-d.x,dy=e.clientY-d.y;if(Math.abs(dx)>50&&Math.abs(dx)>1.5*Math.abs(dy))stepUnit(dx<0?1:-1)});
})();
// A unit's next step: the first one not played yet, else its first step.
function openUnit(id){const u=UNITS.find(x=>x.id===id);if(u)openStep(u.steps.find(st=>!stepDone(st))||u.steps[0])}
let shipAt=null; // the step the ship marker sits on (tapping the ship opens it)
let mapLayout=null;
// a mouse / finger press on a step focuses it before the click lands: the map must not scroll under the pointer then
// (an instant scroll moved another node under it and the click was lost); keyboard / controller focus still scrolls
let mapPress=false;addEventListener('pointerup',()=>setTimeout(()=>{mapPress=false},0),true);addEventListener('pointercancel',()=>{mapPress=false},true);
// Touch tap tolerance on the map: a short touch tap within 24 px of a step circle opens that step (resolved from the
// finger's position against the buttons' on-screen boxes), and the button's own click is then ignored so a step never
// opens twice. Swipes (> 10 px) and long presses don't count; controls outside the map keep their normal behaviour;
// mouse, keyboard and controller are unchanged. NOTE: added 2026-11-29 on a wrong diagnosis (an "iPhone hit-test
// bug"); the real problem was that the unit picture / label weren't tappable (see DEVELOPMENT_LOG). Kept as tolerance.
let mapTap=null,mapGhost=null;
function stepAt(x,y){
  const m=$('#map').getBoundingClientRect();if(x<m.left||x>m.right||y<m.top||y>m.bottom)return null;
  let best=null,bd=1e9;
  for(const b of $$('#path [data-step]')){const r=b.getBoundingClientRect();
    const d=Math.hypot(Math.max(r.left-x,0,x-r.right),Math.max(r.top-y,0,y-r.bottom));if(d<bd){bd=d;best=b}}
  return best&&bd<=24?best:null; // within a finger's width of a button
}
document.addEventListener('pointerdown',e=>{
  mapTap=null;
  if(e.pointerType==='mouse'||$('#s-trail').classList.contains('hidden'))return;
  const t=e.target;if(t&&t.closest&&t.closest('button,a,select,input,label')&&!t.closest('#path'))return; // a control outside the map
  if(t&&t.closest&&t.closest('#path .sidest'))return; // the side station takes its own taps
  mapTap={x:e.clientX,y:e.clientY,t:now(),id:e.pointerId};
},true);
document.addEventListener('pointercancel',()=>{mapTap=null},true);
document.addEventListener('pointerup',e=>{
  const d=mapTap;mapTap=null;if(!d||e.pointerId!==d.id)return;
  if(Math.hypot(e.clientX-d.x,e.clientY-d.y)>10||now()-d.t>600)return;
  const b=stepAt(e.clientX,e.clientY);if(!b)return;
  mapGhost={x:e.clientX,y:e.clientY,until:now()+400};openStep(STEP[b.dataset.step]);
},true);
// the browser's own click follows that finger-up at the same spot: swallow that one click (so it can't open the step
// a second time or hit the card that just opened); any other tap is untouched
document.addEventListener('click',e=>{const g=mapGhost;if(!g)return;mapGhost=null;
  if(now()<g.until&&Math.hypot(e.clientX-g.x,e.clientY-g.y)<=12){e.stopPropagation();e.preventDefault()}},true);
const REDUCED=()=>!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
// the ship flies beside the focused step and the step column scrolls to keep it in view
function moveShip(id,instant,noScroll){
  const N=id&&mapLayout&&mapLayout.nodes[id],sh=$('#ship');if(!N||!sh)return;shipAt=id;
  if(instant)sh.style.transition='none';
  const off=id.startsWith('side:')?62:42; // a side station is wider than a step: the ship waits just past its edge
  sh.style.left=(N.x<=PATH_MID?N.x+off:N.x-off-52)+'px';sh.style.top=(N.y-26)+'px';
  if(instant){sh.offsetWidth;sh.style.transition=''}
  if(noScroll)return;
  const m=$('#map');m.scrollTo({top:Math.max(0,$('#path').offsetTop+N.y-m.clientHeight/2),behavior:instant||!HQ()||REDUCED()?'auto':'smooth'});
}
let cardStep=null;
function openStep(st){
  sfx('ui');
  cardStep=st;const r=srec(st),pl=placeOf(st.unit.game);
  $('#sc-game').innerHTML=pl?`<b>${esc((pl.icon?pl.icon+' ':'')+pl.name)}</b> · ${esc(pl.rule||'')}`:''; // every step card names its game
  $('#sc-ico').textContent=st.icon;
  $('#sc-title').textContent=st.unit.title+' · '+st.name;
  $('#sc-desc').textContent=st.desc;
  $('#sc-turn').classList.toggle('hidden',!(PORTRAIT&&st.unit.game==='objects')); // CS3: Carga plays in landscape
  const forms=stepPool(st);
  $('#sc-info').innerHTML=`${st.n} perguntas · ${esc(forms.slice(0,6).map(formLabel).join(', '))}${forms.length>6?'…':''}<br>`+(r&&r.plays?`<span class="st">${'★'.repeat(r.stars)}<span style="color:#3b3890">${'★'.repeat(3-r.stars)}</span></span> &nbsp;melhor: ${r.best}% · jogado ${r.plays}×`:`<span style="color:var(--dim)">★ ${STARS[0]} % · ★★ ${STARS[1]} % · ★★★ ${STARS[2]} % de acertos de primeira</span>`);
  showScreen('step');
}
$('#sc-go').onclick=()=>{if(cardStep)startRun('step',cardStep.id)};
// Developer mode (?dev in the address, not remembered; js/direction.js): a separate test save (js/save.js), so the real
// progress is never touched. The step card can mark the step, or its whole unit, done with 3 stars without playing (to
// check the trail, Jogar and side turns quickly) and wipe the test save. Memory (known / due words) is not touched.
const DEV=!!window.ESTELAR_DEV;
if(DEV){$('#sc-dev').classList.remove('hidden');$('#devbadge').classList.remove('hidden')}
// A dev "run": every answer right, nothing played, then the real end of a run (reward screen; Unidade completa when it
// finishes the unit). Only star XP is given (answers give their XP while playing).
function devRun(st){if(!DEV)return;const n=st.n||10;mapUnit=(st.unit.host||st.unit).id;
  sess={mode:'step',arg:st.id,step:st,cfg:{n},label:()=>gameTag(st.unit.game)+st.unit.title+' · '+st.name,xp:0,qi:n,N:n,score:0,combo:0,maxCombo:0,correct:n,answered:n,rts:[],hist:[],missed:{},retest:[],recentKeys:[],time:0};
  endRun()}
$('#sc-devstep').onclick=()=>{if(cardStep)devRun(cardStep)};
// the whole unit: its other steps done quietly, then its last open step as a dev run (so Unidade completa shows)
$('#sc-devunit').onclick=()=>{if(!cardStep||!DEV)return;const todo=cardStep.unit.steps.filter(st=>!stepDone(st)||starsOf(st)<3),last=todo.pop()||cardStep;
  todo.forEach(st=>completeStep(st,st.n||10,st.n||10));devRun(last)};
$('#sc-devreset').onclick=()=>{if(!DEV||!confirm('Apagar o progresso de teste? O progresso real não muda.'))return;
  try{localStorage.removeItem(EstelarSave.KEY)}catch(e){}location.reload()};
// Jogar: one tap starts the recommendation
// game (optional): a game's map plays that game's recommendation; the hub's Jogar plays the overall one
function playRecommended(game){const r=recommend(game);sfx('ui');if(r.kind==='review')startRun('review',r.game);else startRun('step',r.step.id)}
function fmtTime(s){s=Math.round(s);const h=Math.floor(s/3600),m=Math.floor(s%3600/60);return h?h+'h '+m+'min':m+'min '+(s%60)+'s'}
function renderMenu(){
  const u=S.unlocked,L=LEVELS[u-1];
  const lf=levelForms(u),rd=lf.filter(ready).length;
  $('#campinfo').textContent='Nível '+u+' — '+L.name+(u<8?' · '+rd+'/'+lf.length+' prontas para o próximo':'');
  const acc=S.answered?Math.round(S.correct/S.answered*100):0;
  $('#mobhint').textContent=IS_TOUCH&&!STANDALONE()?(IS_IOS?'📱 Jogue pelo ícone (Compartilhar → Adicionar à Tela de Início): tela cheia, e o progresso fica guardado. Numa aba do Safari ele pode sumir após 7 dias sem abrir o jogo. Safari e o ícone têm progresso separado: use Exportar / Importar para levar.':'📱 Toque em ⛶ durante o jogo para tela cheia, ou instale: menu ⋮ → Adicionar à tela inicial.'):'';
  $('#menustats').textContent=S.answered?`${S.answered} respostas · ${acc}% de acerto · ${fmtTime(S.time)} de prática · recorde ${S.highs[0]?S.highs[0].score:0}`:'Primeira vez? Comece pela trilha — ela começa devagar, com dicas e sem limite de tempo.';
}
function boxDots(b){return '●'.repeat(b)+'○'.repeat(5-b)}
function renderLevels(){
  $('#lvlgrid').innerHTML=LEVELS.map(L=>{
    const lf=levelForms(L.n),m=lf.filter(isMastered).length,prog=Math.round(lf.reduce((a,f)=>a+fs(f).box,0)/(lf.length*5)*100);
    return `<button class="btn lvl" data-lvl="${L.n}"><span style="font-family:Orbitron;font-size:15px;color:var(--cy)">NÍVEL ${L.n}</span><span>${esc(L.name)}</span><div class="meter"><i style="width:${prog}%"></i></div><small>${m}/${lf.length} dominadas</small></button>`}).join('');
  $$('#lvlgrid [data-lvl]').forEach(b=>b.onclick=()=>startRun('level',+b.dataset.lvl));
}
function renderCustom(){
  $('#customlist').innerHTML=LEVELS.slice(0,7).map(L=>`<h3>Nível ${L.n} · ${esc(L.name)}</h3><div class="row">${levelForms(L.n).map(f=>{const r=fs(f);const cls=isMastered(f)?'st-m':r.att?'st-l':'st-n';return `<label class="chk"><input type="checkbox" value="${f}" ${S.custom.includes(f)?'checked':''}><span class="${cls}">${esc(f)}</span></label>`}).join('')}</div>`).join('');
  $('#customwarn').textContent='';
}
$('#customgo').onclick=()=>{const sel=$$('#customlist input:checked').map(i=>i.value);if(!sel.length){$('#customwarn').textContent='Escolha pelo menos uma estrutura.';return}S.custom=sel;save();startRun('custom')};
$('#customall').onclick=()=>$$('#customlist input').forEach(i=>i.checked=true);
$('#customnone').onclick=()=>$$('#customlist input').forEach(i=>i.checked=false);
function memLabel(f){
  const r=S.forms[f],st=MEM.state(r&&r.m,r?r.att:0);
  if(st==='new')return '<span class="st-n">nova</span>';
  if(st==='learning')return '<span class="st-l">aprendendo</span>';
  const d=Math.ceil((r.m.due-Date.now())/MEM.DAY);
  const when=d<=0?'<b style="color:var(--yl)">revisar hoje</b>':'próxima em '+d+(d===1?' dia':' dias');
  // "em memória" = known (MEM.known), the same rule as the Dominado toast; before its first real review an
  // item waits as "1ª revisão"
  if(!MEM.known(r.m))return `<span class="st-l">1ª revisão</span> · ${when}`;
  return `<span class="st-m">${st==='long'?'memória longa':'em memória'}</span> · ${when}`;
}
// Last export (backup): days since, or null when never. A gentle reminder after BACKUP_DAYS (N3).
const BACKUP_DAYS=7;
const backupAge=()=>S.meta&&S.meta.lastExport?Math.floor((Date.now()-S.meta.lastExport)/864e5):null;
const backupDue=()=>{const d=backupAge();return d==null?S.answered>=30:d>=BACKUP_DAYS};
function backupLine(){const d=backupAge();return d==null?'nunca':d===0?'hoje':d===1?'ontem':'há '+d+' dias'}
let backupTold=false;
function backupNudge(){ // once per page session, when the map opens and a backup is due
  if(backupTold||!backupDue())return;backupTold=true;
  toast(backupAge()==null?'Seu progresso ainda não tem backup — Painel › Exportar progresso.':'Último backup '+backupLine()+' — Painel › Exportar progresso.');
}
function renderDash(){
  const acc=S.answered?Math.round(S.correct/S.answered*100):0;
  const avg=S.rtN?(S.rtSum/S.rtN).toFixed(1)+'s':'—';
  const mastered=ALLFORMS.concat(VFORMS,NFORMS,PFORMS).filter(knownForm);
  const conf=Object.entries(S.conf).sort((a,b)=>b[1]-a[1]).slice(0,10);
  const days=[];for(let i=13;i>=0;i--){const d=new Date();d.setDate(d.getDate()-i);const k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');days.push([k,S.daily[k]||{q:0,c:0,t:0}])}
  const maxQ=Math.max(1,...days.map(d=>d[1].q));
  // grammar forms this direction's trail teaches (pt: all of them; en has no grammar units yet, L4)
  const rows=ALLFORMS.concat(VFORMS,NFORMS,PFORMS).filter(f=>STEPS.some(st=>st.forms.includes(f))).map(f=>{const r=fs(f),a=r.att?Math.round(r.cor/r.att*100):0,ra=r.hist.length?Math.round(recentAcc(r,10)*100):0;
    const st=memLabel(f);
    return `<tr><td><b>${esc(formLabel(f))}</b> <span style="color:#6f70a3">${FORMS[f].tag||'N'+FORMS[f].lvl}</span></td><td class="n">${r.att}</td><td style="width:22%"><div class="meter"><i style="width:${a}%"></i></div></td><td class="n">${r.att?a+'%':'—'}</td><td class="n">${r.hist.length?ra+'%':'—'}</td><td class="n">${r.rtN?(r.rtSum/r.rtN).toFixed(1)+'s':'—'}</td><td style="color:var(--mg);letter-spacing:2px">${boxDots(r.box)}</td><td>${st}</td></tr>`}).join('');
  $('#dash').innerHTML=`<p id="bkline" class="${backupDue()?'bkdue':'sub'}">💾 Último backup: ${backupLine()}${backupDue()?' — exporte para não perder o progresso.':''}</p><div class="grid">
    <div class="card"><div class="big">${fmtTime(S.time)}</div><div class="lab">tempo total de prática</div></div>
    <div class="card"><div class="big">${S.answered}</div><div class="lab">perguntas respondidas · ${acc}% de primeira</div></div>
    <div class="card"><div class="big">${avg}</div><div class="lab">tempo médio de resposta</div></div>
    <div class="card"><div class="big">${dueForms('objects').length+dueForms('shooter').length}</div><div class="lab">para revisar hoje · ${Object.keys(S.forms).filter(f=>(f in FORMS||f in OBJ)&&MEM.known(S.forms[f].m)).length} em memória</div></div></div>
   <p class="sub" style="margin:8px 0 0">Não contam como erro de português: ${S.events.aim} desvios de mira · ${S.events.timeout} tempos esgotados</p>
   <div class="two" style="margin-top:6px">
    <div><h3>Últimos 14 dias</h3><div class="bars">${days.map(([k,d])=>`<div title="${k}: ${d.q} perguntas, ${Math.round(d.t/60)} min"><span>${d.q||''}</span><i style="height:${d.q/maxQ*90}%"></i>${k.slice(8)}</div>`).join('')}</div>
     <h3>Palavras que você mais confunde</h3>${conf.length?`<table>${conf.map(([k,n])=>{const [a,b]=k.split('>');return `<tr><td>esperado <b>${esc(formLabel(a))}</b></td><td>você escolheu <b style="color:var(--bad)">${esc(formLabel(b))}</b></td><td class="n">×${n}</td></tr>`}).join('')}</table>`:'<p class="sub">Nada ainda.</p>'}</div>
    <div><h3>Recordes</h3>${S.highs.length?`<table>${S.highs.map((h,i)=>`<tr><td class="n">${i+1}.</td><td class="n"><b>${h.score}</b></td><td class="n">${h.acc}%</td><td>${esc(h.mode)}</td><td class="n">${esc(h.date)}</td></tr>`).join('')}</table>`:'<p class="sub">Jogue uma rodada para registrar.</p>'}
     <h3>Dominadas</h3><p>${mastered.length?mastered.map(f=>esc(formLabel(f))).join(', '):'<span class="sub">Ainda nenhuma — uma estrutura fica dominada quando você acerta de novo numa revisão, um dia ou mais depois.</span>'}</p></div>
   </div>
   ${rows?`<h3>Precisão por estrutura</h3>
   <table><tr><th>Estrutura</th><th class="n">Tentativas</th><th>Precisão</th><th class="n">Total</th><th class="n">Últimas 10</th><th class="n">Tempo médio</th><th>Nível de memória</th><th>Memória</th></tr>${rows}</table>`:''}
   <h3>Palavras das cargas</h3>
   <table><tr><th>Objeto</th><th class="n">Tentativas</th><th>Precisão</th><th class="n">Total</th><th>Nível de memória</th><th>Memória</th></tr>${Object.keys(OBJ).map(k=>{const r=S.forms[k]||{att:0,cor:0,box:0,hist:[]},a=r.att?Math.round(r.cor/r.att*100):0;
     const st=memLabel(k);
     return `<tr><td>${OBJ[k].icon} <b>${esc(objName(k))}</b> <span style="color:#6f70a3">${esc(OBJ[k].en)}</span></td><td class="n">${r.att}</td><td style="width:22%"><div class="meter"><i style="width:${a}%"></i></div></td><td class="n">${r.att?a+'%':'—'}</td><td style="color:var(--mg);letter-spacing:2px">${boxDots(r.box)}</td><td>${st}</td></tr>`}).join('')}</table>`;
}
let resetArm=false;
$('#reset').onclick=()=>{if(!resetArm){resetArm=true;$('#reset').textContent='Tem certeza? Clique de novo';setTimeout(()=>{resetArm=false;$('#reset').textContent='Apagar progresso'},4000);return}
  // A1 (AUDIT_2026-12-02): a copy first (a refused save: the stored one itself); no copy, no reset
  let raw=null;try{raw=saveRO?localStorage.getItem(SKEY):JSON.stringify(S)}catch(e){}
  if(raw!=null&&!SV.backup(localStorage,'beforereset',raw)){toast(BACKUP_FAIL);return}
  const st={...S.settings};S=freshState();S.settings=st;saveRO=false;save();location.reload()};
// a full copy of the current progress couldn't be written (storage full): nothing is replaced
const BACKUP_FAIL='Não foi possível guardar uma cópia do progresso atual (armazenamento cheio). Nada foi alterado: use Exportar progresso primeiro.';
/* ---------- export / import progress (backup, moving between devices) ---------- */
function exportProgress(){
  const prev=S.meta.lastExport;S.meta.lastExport=Date.now();save(); // optional field: old saves simply have none
  try{
    const blob=new Blob([SV.exportText(S,SHIP_ON?SHIP.forExport(localStorage):null)],{type:'application/json'});
    const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=(window.ESTELAR_DIR==='en'?'estelar-english-progress-':'estelar-progresso-')+today()+'.json';
    document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},2000);
    toast('Progresso exportado: '+a.download);
  }catch(e){S.meta.lastExport=prev;save();toast('Não foi possível exportar neste navegador.')}
}
let pendingImport=null,pendingText='';
const SHIP=window.EstelarShip,SHIP_ON=!!SHIP&&window.ESTELAR_DIR!=='en'; // Nave: the export file carries the ship
const profLine=x=>`${x.answered} respostas · ${x.answered?Math.round(x.correct/x.answered*100):0}% de acerto · ${fmtTime(x.time)} · ${esc(rankOf(x.player.xp).r.name)} (${x.player.xp} XP) · ${Object.values(x.trail.steps).reduce((a,r)=>a+r.stars,0)} ★`;
function importText(text){
  const res=SV.parseImport(text,DEF_SETTINGS);
  if(res.error==='otherdir'){pendingImport=null;toast('Este arquivo é do outro curso. Mude o curso em Configurações e importe de novo.');return false}
  if(res.error){pendingImport=null;toast(res.error==='newer'?'Este arquivo é de uma versão mais nova do jogo. Atualize a página e tente de novo.':'Este arquivo não é um progresso do Estelar.');return false}
  pendingImport=res.state;pendingText=text;
  $('#im-body').innerHTML=`<p><b>Do arquivo:</b> ${profLine(res.state)}</p><p><b>Neste navegador agora:</b> ${profLine(S)}</p><p style="color:var(--dim)">O progresso deste navegador será substituído pelo do arquivo. Uma cópia do atual fica guardada no navegador.</p>`;
  showScreen('import');return true;
}
$('#impfile').addEventListener('change',e=>{const f=e.target.files&&e.target.files[0];e.target.value='';if(!f)return;
  const rd=new FileReader();rd.onload=()=>importText(String(rd.result));rd.onerror=()=>toast('Não foi possível ler o arquivo.');rd.readAsText(f)});
$('#im-go').onclick=()=>{
  if(!pendingImport)return;if(!saveRO)save();
  // A2 (AUDIT_2026-12-02): the screen promises a copy of the current progress; without one, nothing is replaced
  // (a refused save: the stored one itself is kept)
  let raw=null;try{raw=saveRO?localStorage.getItem(SKEY):JSON.stringify(S)}catch(e){}
  if(raw!=null&&!SV.backup(localStorage,'beforeimport',raw)){toast(BACKUP_FAIL);return}
  try{localStorage.setItem(SKEY,JSON.stringify(pendingImport))}catch(e){toast('Não foi possível salvar o progresso importado.');return}
  if(SHIP_ON)SHIP.fromImport(localStorage,pendingText);
  location.reload();
};
function renderSettings(){
  const set=(id,v)=>{const e=$('#o-'+id);e.value=v};
  set('mode',ST.mode);set('rate',ST.rate);set('readfull',ST.readFull?'1':'0');set('gs',ST.gs);set('timed',ST.timed);set('len',String(ST.len));set('adv',ST.adv);set('sfx',ST.sfx);set('music',ST.music);set('q',HQ()?ST.quality:'low');set('touch',ST.touch);
  loadVoices();outs();setMore(false);
}
function outs(){$('#v-rate').textContent=(+ST.rate).toFixed(2)+'×';$('#v-gs').textContent=(+ST.gs).toFixed(2)+'×';$('#v-sfx').textContent=Math.round(ST.sfx*100)+'%';$('#v-music').textContent=Math.round(ST.music*100)+'%'}
// the player's own choice of Gráficos ends the automatic Leves (perfCheck, B3)
const bind=(id,key,conv)=>{const e=$('#o-'+id);const h=()=>{ST[key]=conv(e.value);outs();setVols();save();if(key==='quality'){fxAuto=false;PERF.windows=PERF_WINDOWS;fit()}};e.addEventListener('input',h);e.addEventListener('change',h)};
bind('mode','mode',String);bind('rate','rate',Number);bind('readfull','readFull',v=>+v);bind('gs','gs',Number);bind('timed','timed',String);bind('len','len',Number);bind('adv','adv',String);bind('sfx','sfx',Number);bind('music','music',Number);bind('q','quality',String);bind('touch','touch',String);
$('#o-voice').addEventListener('change',e=>{const v=e.target.value;if(v==='@rec')ST.rec=1;else{ST.rec=0;ST.voice=v}loadVoices();save()});
$('#testvoice').onclick=()=>{const m=ST.mode;ST.mode='both';speak([TEST_LINE]);ST.mode=m};
$('#fsbtn').onclick=toggleFS;$('#pfs').onclick=()=>{sfx('ui');toggleFS()};
$('#resume').onclick=resumeGame;$('#preplay').onclick=()=>{if(G.q)speakQ(G.q)};$('#pslow').onclick=()=>{if(G.q)speakQ(G.q,SLOW)};$('#pquit').onclick=quitRun;
// Prática livre is the pt grammar's free practice: hidden where the trail has no grammar units (en until L4)
const FREE_OK=!(GAPS||!UNITS.some(u=>u.game==='shooter')),FREE_MODES=['custom','weak','campaign','level'];
if(!FREE_OK)['#freebtn','#tomenu'].forEach(id=>$(id).classList.add('hidden'));
// H4: the level campaign, level select and round length are hidden (code and saved values kept); ?dev shows them
if(!DEV)$$('.devset').forEach(e=>e.classList.add('hidden'));
// H4: Mais opções (open state for this visit only, never saved); opening moves focus to its first setting
function setMore(open,focus){const b=$('#moreopts');$('#set-more').classList.toggle('hidden',!open);b.setAttribute('aria-expanded',open?'true':'false');
  b.textContent=open?'Menos opções ▴':'Mais opções ▾';
  if(open&&focus){const f=[...$$('#set-more select,#set-more input')].find(e=>e.offsetParent!==null);if(f){f.focus({preventScroll:true});f.scrollIntoView({block:'nearest'})}}}
$('#moreopts').onclick=()=>{sfx('ui');setMore($('#set-more').classList.contains('hidden'),true)};
$('#again').onclick=()=>startRun(sess.mode,sess.arg);$('#tomenu').onclick=()=>showScreen('menu');$('#totrail').onclick=()=>openMap(runGame());
$('#sumgo').onclick=()=>$('#'+$('#sumgo').dataset.for).click();$('#sumdetb').onclick=()=>{sfx('ui');sumDetails($('#sumdetbox').classList.contains('hidden'))};
$('#next').onclick=()=>{const b=$('#next'),id=b.dataset.step;if(id){startRun('step',id);return}
  if(b.dataset.end==='worlds'){sfx('ui');mapUnit=null;mapSide=null;showScreen('worlds')} // the world's last step was played (B4)
  else if(b.dataset.end==='host'){const u=sess&&sess.step&&sess.step.unit;if(u&&u.host){sfx('ui');mapGame=SIDE_GAME;mapUnit=u.host.id;mapSide=null;showScreen('trail')}}}; // a Carga station's last step: its grammar unit

if(IS_TOUCH)$('#cont').textContent='Toque para continuar ▸';
if(!CAN_FS){$('#tb-fs').style.display='none';$('#pfs').classList.add('hidden')}
// L6: course picker (new players only, js/direction.js) and Configurações → Curso; both saves are kept
document.querySelectorAll('#s-lang [data-dir]').forEach(b=>b.onclick=()=>{sfx('ui');if(!window.ESTELAR_SETDIR(b.dataset.dir))showScreen('hub')});
$('#o-dir').value=window.ESTELAR_DIR||'pt';
$('#o-dir').addEventListener('change',e=>{if(e.target.value!==(window.ESTELAR_DIR||'pt'))window.ESTELAR_SETDIR(e.target.value)});
fit();showScreen(window.ESTELAR_PICK?'lang':'hub');requestAnimationFrame(loop);
setTimeout(loadPlayArt,600); // play-screen pictures load in the background; objects use the vector drawing until then
if(LOADED.notice)setTimeout(()=>toast(LOADED.notice),400);
if(LOADED.migrated)save(); // persist the upgraded format
window.__estelar={classifyMiss,SV,get save(){return S},friendly,G,S,FORMS,FRAMES,makeQuestion,genComp,genInstr,startRun,campaignPool,get sess(){return sess},
  OBJ,MEM,reviewPool,dueForms,memLabel,pickForm,record,gradeWrite,openWrite,writeSubmit,closeWrite,isObj,genObj,OBJC,
  UNITS,STEPS,STEP,stepPool,completeStep,rankOf,recommend,nextStep,playRecommended,answer,showScreen,quitRun,importText,
  PLACES,openMap,get mapGame(){return mapGame},showUnit,stepUnit,WORLDS,worldOf,openWorld,nextWorld,renderWorlds,get mapUnit(){return mapUnit},get mapSide(){return mapSide},openSide,closeSide,starsOf,runGame,get ST(){return ST},TTS,REC,recPlan,voiceKey,vHash,stopVoice,loadVoices,revealText,isVariant,renderPanel,replay,pauseGame,resumeGame,
  PLAYART,PICS,BASER,pic,picSrc,sprite,loadPlayArt,drawObj,get ctx(){return ctx},UP,placeTiles,get SAFE(){return SAFE},get W(){return W},get H(){return H},
  CH_ON,CHD,chargeCheck,chargePool,
  genVerb,VERBDATA,VFORMS,ALLFORMS,conj,vFormOf,genNoun,NOUNDATA,NFORMS,genPoss,POSS,PFORMS,possAns,possWrong,twinOf,
  get simSpeed(){return SIMX},set simSpeed(v){SIMX=Math.max(1,Math.min(20,v|0))}};

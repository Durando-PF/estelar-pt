/* Estelar — Nave page (nave.html; only with ?dev): the roof fades off by itself when the page opens. Crew: tap a face in
   the list (or the person), then a room: they walk there (doors slide open for them and shut behind them, js/nave-walk.js;
   tap a door to hold it open). Nobody is chosen at first, so tapping a room alone only picks it (for Decorate).
   Just for fun (owner, 2026-12-04): no Portuguese here.
   Decorate opens the room: drag things in from the strip and around the floor (js/nave-room.js). Looks only: nothing here teaches, scores or pays. Frames run only while someone walks.
   Keyboard: Tab / arrows, Enter, Esc = back, 1-4 = a crew member. Controller: D-pad / stick, A, B = back, LB / RB = the crew one by one.
   In a room, Enter / A picks up a placed thing: arrows move it, Enter / A / Esc / B puts it down, Delete takes it away. */
(function(){
'use strict';
if(!window.ESTELAR_DEV){location.replace('index.html');return}
const D=window.ESTELAR_NAVE,SH=window.EstelarShip,app=document.getElementById('nave');
const room=id=>D.ROOMS.find(r=>r.id===id),thing=id=>D.THINGS.find(t=>t.id===id);
const pic=id=>{const t=thing(id);return t?`<svg viewBox="0 0 100 100" aria-hidden="true">${t.svg}</svg>`:''};
const first=SH.load(localStorage);
let items=first.state.items,note=first.notice||'',view=null,left=null,up=null,sel=null,who=null; // sel: the room tapped last · who: the crew member chosen (nobody at first)
const W=window.EstelarWalk;
// the ship goes home to the games (a house), a room goes back to the ship (◂)
const HOME='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11 12 3l9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/></svg>';
const head=(t,lab,home)=>`<header><button class="nv-back${home?' home':''}" data-a="back" aria-label="${lab}">${home?HOME:'◂'}</button><h1>${t}</h1>   ${home?'<button data-a="navigation">Navegação</button>':''}<span class="nv-dev">TEST</span></header>`;
const says=()=>`<p class="nv-note" role="status">${note}</p>`;

function shipView(){
  const pct=(v,t)=>v/t*100+'%',at=([x,y,X,Y])=>`left:${pct(x,D.W)};top:${pct(y,D.H)};width:${pct(X-x,D.W)};height:${pct(Y-y,D.H)}`;
  const areas=D.ROOMS.map(r=>{
    return `<button class="nv-area${r.open?'':' later'}" data-a="room:${r.id}" aria-label="Go to: ${r.name}" style="${at(r.box)}${r.shape?`;clip-path:polygon(${r.shape})`:''}">`+
      R.pics(r)+(r.hall||R.inRoom(r).length?'':`<b>${r.name}${r.open?'':'<small>Later</small>'}</b>`)+'</button>'}).join('');
  return head('Nave','Home: back to the games',1)+`<div class="nv-map" id="nvmap"><div class="nv-pan"><img src="art/ship/inside.webp" alt=""><img class="nv-roof" src="art/ship/outside.webp" alt="">${areas}${W.html(at,who)}</div></div>${crewList()}<div id="nvbar">${bar()}</div>`+says();
}
// the crew, like a ship game's crew list: a face to tap (1-4 on a keyboard, LB / RB on a controller)
const crewList=()=>'<div class="nv-crew" role="group" aria-label="Crew">'+D.CREW.map((c,i)=>`<button class="nv-face${c.id===who?' on':''}" data-a="crew:${c.id}" aria-pressed="${c.id===who}" aria-label="${c.name}${c.boss?', commander':''} (${i+1})"><i style="background-image:url(art/ship/${c.art});--f:${c.frames}"></i><span>${c.boss?'★ ':''}${c.name}</span></button>`).join('')+'</div>';
function choose(id){
  who=who===id?null:id;
  app.querySelectorAll('[data-a^="crew:"]').forEach(b=>{const on=b.dataset.a==='crew:'+who;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
  const n=document.getElementById('nvbar');if(n)n.innerHTML=bar();
}
// under the ship: who is chosen, the room chosen last
function bar(){const r=room(sel),c=D.CREW.find(x=>x.id===who);
  if(!r)return c?`<p><b>${c.name}</b>: tap a room to send them there.</p>`:'<p>Tap a crew member, then a room.</p>';
  return `<b>${r.name}</b>`+(r.open?`<button class="nv-go" data-a="enter:${r.id}">Decorate</button>`:r.hall?'':'<span>Decorating comes later</span>')+(c?'':'<span class="nv-hint">Tap a crew member to send them.</span>')}
const R=window.EstelarRoom({D,app,pic,thing,items:()=>items,view:()=>view,note:t=>{note=t;const p=app.querySelector('.nv-note');if(p)p.textContent=t},
  // keep a change on screen even when it can't be saved
  place:q=>{const n=SH.place(localStorage,q);if(n){items=n.items;return true}const i=items.findIndex(o=>o.id===q.id);items=i<0?[...items,q]:items.map(o=>o.id===q.id?q:o);return false},
  remove:id=>{const n=SH.remove(localStorage,id);items=n?n.items:items.filter(q=>q.id!==id);return !!n}});
const roomView=()=>head(room(view).name,'Back to the ship')+R.html(room(view))+says();
function draw(focus){
  const m=document.getElementById('nvmap');if(m){left=m.scrollLeft;up=m.scrollTop}
  app.innerHTML=view?roomView():shipView();
  const n=document.getElementById('nvmap');
  if(n)W.mount(n.firstChild);else W.unmount();
  if(n){n.scrollLeft=left==null?(n.firstChild.offsetWidth-n.clientWidth)/2:left;n.scrollTop=up==null?(n.firstChild.offsetHeight-n.clientHeight)/2:up}
  if(focus){const f=app.querySelector(`[data-a="${focus}"]`);if(f)f.focus({preventScroll:true})}
}
function back(){
  note='';
  if(view&&R.drop())return;
  if(view){const v=view;view=null;return draw('enter:'+v)}
  location.href='index.html?dev';
}
function act(a,b){
  const i=a.indexOf(':'),k=i<0?a:a.slice(0,i),v=i<0?'':a.slice(i+1);
  if(k==='back'){if(view)R.drop();return back()} // the ◂ button leaves the room even with a thing chosen
  note='';
  if(k==='crew')return choose(v);
  if(k==='room'){sel=v;if(who)W.go(who,v);document.getElementById('nvbar').innerHTML=bar();const p=app.querySelector('.nv-note');if(p)p.textContent='';return}
  if(k==='navigation'){location.href='nave-sector.html'+location.search;return}
  if(k==='door')return W.toggle(+v);
  if(k==='enter'){view=v;return draw('back')}
  if(view)R.act(k,b);
}
app.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b)act(b.dataset.a,b)});
function move(d){const els=[...app.querySelectorAll('button')];let i=els.indexOf(document.activeElement);
  i=i<0?0:Math.max(0,Math.min(els.length-1,i+d));els[i].focus();els[i].scrollIntoView({block:'nearest',inline:'center'})}
addEventListener('keydown',e=>{
  if(view&&R.key(e.key)){e.preventDefault();return}
  if(!view&&/^[1-9]$/.test(e.key)&&D.CREW[e.key-1]){e.preventDefault();choose(D.CREW[e.key-1].id);return}
  if(e.key==='Escape'){e.preventDefault();back()}
  else if(e.key==='ArrowDown'||e.key==='ArrowRight'){e.preventDefault();move(1)}
  else if(e.key==='ArrowUp'||e.key==='ArrowLeft'){e.preventDefault();move(-1)}
});
// controller: polled only while one is connected
let was=[],next=0,polling=false;
function poll(t){
  const g=[...navigator.getGamepads()].find(p=>p&&p.connected);if(!g){polling=false;return}
  const b=g.buttons.map(x=>x.pressed),hit=i=>b[i]&&!was[i];
  const ax=g.axes[0]||0,ay=g.axes[1]||0,d=b[12]||b[14]||ay<-.5||ax<-.5?-1:b[13]||b[15]||ay>.5||ax>.5?1:0;
  if(!d)next=0;else if(t>=next){const hold=view&&R.holding();next=t+(hold?60:200);
    if(hold)R.nudge(b[14]||ax<-.5?-1:b[15]||ax>.5?1:0,b[12]||ay<-.5?-1:b[13]||ay>.5?1:0);else move(d)}
  if(hit(0)&&!(view&&R.drop())){const a=document.activeElement;if(a&&app.contains(a))a.click();else move(0)}
  if(hit(1))back();
  if(hit(2)&&view)R.act('take'); // X
  if(!view&&(hit(4)||hit(5))){const n=D.CREW.length,i=D.CREW.findIndex(c=>c.id===who);choose(D.CREW[hit(5)?(i+1)%n:i<0?n-1:(i-1+n)%n].id)} // LB / RB: the crew one by one
  was=b;requestAnimationFrame(poll);
}
const padOn=()=>{if(!polling&&navigator.getGamepads&&[...navigator.getGamepads()].some(p=>p&&p.connected)){polling=true;was=new Array(17).fill(true);requestAnimationFrame(poll)}};
addEventListener('gamepadconnected',padOn);
draw();padOn();
// opening the page only: the roof is on (nave.html class roofon), then fades away, whatever the device's reduced-motion setting (the owner's choice); rooms can be tapped at once
const roof=app.querySelector('.nv-roof');
const lift=()=>setTimeout(()=>app.classList.remove('roofon'),500);
roof.decode?roof.decode().then(lift,lift):lift();
})();

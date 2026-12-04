/* Estelar — Nave page (nave.html; only with ?dev): the roof fades off by itself when the page opens. Crew: tap a face in
   the list (or the person), then a room: they walk there (doors slide open for them and shut behind them, js/nave-walk.js;
   tap a door to hold it open). Nobody is chosen at first, so tapping a room alone only picks it (for Decorate).
   Just for fun (owner, 2026-12-04): no Portuguese here.
   Decorate opens the room: drag things in from the strip and around the floor (js/nave-room.js). Looks only: nothing here teaches, scores or pays. Frames run only while someone walks.
   The chosen one's chip under the ship (✎) opens their page: a new name and a head (saved, js/nave-save.js v3).
   Keyboard: Tab / arrows, Enter, Esc = back, 1-9 = a crew member. Controller: D-pad / stick, A, B = back, LB / RB = the crew one by one.
   In a room, Enter / A picks up a placed thing: arrows move it, Enter / A / Esc / B puts it down, Delete takes it away. */
(function(){
'use strict';
if(!window.ESTELAR_DEV){location.replace('index.html');return}
const D=window.ESTELAR_NAVE,SH=window.EstelarShip,app=document.getElementById('nave');
const room=id=>D.ROOMS.find(r=>r.id===id),thing=id=>D.THINGS.find(t=>t.id===id);
const pic=id=>{const t=thing(id);return t?`<svg viewBox="0 0 100 100" aria-hidden="true">${t.svg}</svg>`:''};
const first=SH.load(localStorage);
let items=first.state.items,note=first.notice||'',view=null,edit=null,left=null,up=null,sel=null,who=null; // sel: the room tapped last · who: the crew member chosen (nobody at first) · edit: whose page is open
const esc=t=>String(t).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const mate=id=>D.CREW.find(c=>c.id===id);
// the player's names and heads (unknown heads are ignored, the save keeps them)
for(const c of D.CREW){const m=(first.state.crew||{})[c.id];if(!m)continue;if(m.name&&m.name.trim())c.name=m.name.trim().slice(0,12);if(D.HEADS.some(h=>h.id===m.head))c.head=m.head;D.dress(c)}
const W=window.EstelarWalk;
// the ship goes home to the games (a house), a room goes back to the ship (◂)
const HOME='<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11 12 3l9 8"/><path d="M5 10v10h5v-6h4v6h5V10"/></svg>';
const head=(t,lab,home)=>`<header><button class="nv-back${home?' home':''}" data-a="back" aria-label="${lab}">${home?HOME:'◂'}</button><h1>${esc(t)}<span class="nv-dev">TEST</span></h1>${home?'<button class="nv-nav" data-a="navigation">Navegação</button>':''}</header>`;
const says=()=>`<p class="nv-note" role="status">${note}</p>`;

function shipView(){
  const pct=(v,t)=>v/t*100+'%',at=([x,y,X,Y])=>`left:${pct(x,D.W)};top:${pct(y,D.H)};width:${pct(X-x,D.W)};height:${pct(Y-y,D.H)}`;
  const areas=D.ROOMS.map(r=>{
    // the name shows only when the room is picked or has the keyboard focus (css), so it never covers the crew
    return `<button class="nv-area${r.open?'':' later'}${r.id===sel?' sel':''}" data-a="room:${r.id}" aria-label="${r.name}${r.open?'':', later'}" style="${at(r.box)}${r.shape?`;clip-path:polygon(${r.shape})`:''}">`+
      R.pics(r)+`<b>${r.name}</b></button>`}).join('');
  return head('Nave','Home: back to the games',1)+`<div class="nv-map" id="nvmap"><div class="nv-bay"><img class="nv-bayimg" src="art/ship/bay.webp" alt="" onerror="this.remove()"><div class="nv-pan"><img src="art/ship/inside.webp" alt=""><img class="nv-roof" src="art/ship/outside.webp" alt="">${areas}${W.html(at,who)}</div></div></div>${crewList()}<div id="nvbar">${bar()}</div>`+says();
}
// the crew: compact portraits to tap (1-9 on a keyboard, LB / RB on a controller); one row on computers, wrapping on phones
const face=c=>`<i class="nv-pic" style="background-image:url(${c.art});--f:${c.frames}"></i>`;
const crewList=()=>'<div class="nv-crew" role="group" aria-label="Crew">'+D.CREW.map((c,i)=>`<button class="nv-face${c.id===who?' on':''}${c.boss?' boss':''}" data-a="crew:${c.id}" aria-pressed="${c.id===who}" aria-label="${esc(c.name)}${c.boss?', commander':''} (${i+1})">${face(c)}<span>${esc(c.name)}</span></button>`).join('')+'</div>';
// a crew member's page: their look, a new name, a head (each head shown on their suit)
function editView(){
  const c=mate(edit);
  const heads=D.HEADS.map((h,i)=>`<button class="nv-head${h.id===c.head?' on':''}" data-a="head:${h.id}" aria-pressed="${h.id===c.head}" aria-label="Head ${i+1}">${face({art:D.doll(c.suit,h.id),frames:12})}</button>`).join('');
  return head(c.name,'Back to the ship')+`<div class="nv-edit"><div class="nv-doll" aria-hidden="true"><i style="background-image:url(${c.art})"></i></div>`+
    `<label class="nv-name">Nome <input id="nvname" maxlength="12" value="${esc(c.name)}" autocomplete="off" spellcheck="false"></label>`+
    `<div class="nv-heads" role="group" aria-label="Head">${heads}</div><button class="nv-go" data-a="back">Pronto</button></div>`+says();
}
function save(id,look){if(!SH.crew(localStorage,id,look)){note='Not saved: this browser is not saving the ship.';const p=app.querySelector('.nv-note');if(p)p.textContent=note}}
app.addEventListener('input',e=>{
  if(e.target.id!=='nvname'||!edit)return;
  const c=mate(edit),t=e.target.value.trim();if(!t)return; // an empty name keeps the last one
  c.name=t;save(c.id,{name:t});const h=app.querySelector('h1');if(h)h.firstChild.textContent=t;
});
function choose(id){
  who=who===id?null:id;
  app.querySelectorAll('[data-a^="crew:"]').forEach(b=>{const on=b.dataset.a==='crew:'+who;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
  const n=document.getElementById('nvbar');if(n)n.innerHTML=bar();
}
// one compact strip under the ship: who is chosen › the room picked last (Later when it can't be decorated yet) · Decorate
function bar(){const r=room(sel),c=mate(who);
  const chip=c&&`<button class="nv-who" data-a="edit:${c.id}" aria-label="${esc(c.name)}: change name and head">${face(c)}<b>${esc(c.name)}</b><span class="nv-pen" aria-hidden="true">✎</span></button>`;
  if(!r)return c?chip+`<span class="nv-dim">${TOUCH?'Toque':'Clique'} em uma sala</span>`:'<span class="nv-dim">Escolha alguém da tripulação</span>';
  const w=c?chip+`<span class="nv-sep" aria-hidden="true">›</span>`:'';
  return w+`<span class="nv-where"><b>${r.name}</b>${r.open||r.hall?'':'<em>Later</em>'}</span>`+(r.open?`<button class="nv-go" data-a="enter:${r.id}">Decorate</button>`:'')}
const TOUCH=matchMedia('(pointer:coarse)').matches; // "Toque" where a finger is the main input, "Clique" with a mouse
const R=window.EstelarRoom({D,app,pic,thing,items:()=>items,view:()=>view,note:t=>{note=t;const p=app.querySelector('.nv-note');if(p)p.textContent=t},
  // keep a change on screen even when it can't be saved
  place:q=>{const n=SH.place(localStorage,q);if(n){items=n.items;return true}const i=items.findIndex(o=>o.id===q.id);items=i<0?[...items,q]:items.map(o=>o.id===q.id?q:o);return false},
  remove:id=>{const n=SH.remove(localStorage,id);items=n?n.items:items.filter(q=>q.id!==id);return !!n}});
const roomView=()=>head(room(view).name,'Back to the ship')+R.html(room(view))+says();
function draw(focus){
  const m=document.getElementById('nvmap');if(m){left=m.scrollLeft;up=m.scrollTop}
  app.innerHTML=edit?editView():view?roomView():shipView();
  const n=document.getElementById('nvmap');
  if(n&&zoom)n.style.setProperty('--pw',zoom+'px');
  if(n)W.mount(n.querySelector('.nv-pan'));else W.unmount();
  const mid=()=>{n.scrollLeft=(n.firstChild.offsetWidth-n.clientWidth)/2;n.scrollTop=(n.firstChild.offsetHeight-n.clientHeight)/2}; // the berth's middle
  if(n){if(left==null){mid();requestAnimationFrame(mid)}else{n.scrollLeft=left;n.scrollTop=up}}
  if(focus){const f=app.querySelector(`[data-a="${focus}"]`);if(f)f.focus({preventScroll:true})}
}
// pinch with two fingers on the ship: zoom out to see it whole, or in (this visit only). The ship's width --pw goes from
// the map's width (the whole ship) to 1700 px; the point between the fingers stays where it is.
let zoom=null,pinch=null;
const gap=t=>Math.hypot(t[0].clientX-t[1].clientX,t[0].clientY-t[1].clientY);
app.addEventListener('touchstart',e=>{
  const n=e.target.closest&&e.target.closest('#nvmap');if(!n||e.touches.length!==2){pinch=null;return}
  pinch={d:gap(e.touches),pw:n.querySelector('.nv-pan').offsetWidth};
},{passive:true});
app.addEventListener('touchmove',e=>{
  const n=document.getElementById('nvmap');if(!pinch||!n||e.touches.length!==2)return;
  const old=n.querySelector('.nv-pan').offsetWidth,lo=Math.min(pinch.pw,n.clientWidth*.92),pw=Math.max(lo,Math.min(1700,pinch.pw*gap(e.touches)/pinch.d));
  if(Math.abs(pw-old)<1)return;
  const b=n.getBoundingClientRect(),mx=(e.touches[0].clientX+e.touches[1].clientX)/2-b.left,my=(e.touches[0].clientY+e.touches[1].clientY)/2-b.top,k=pw/old;
  const x=n.scrollLeft+mx,y=n.scrollTop+my;
  zoom=pw;n.style.setProperty('--pw',pw+'px');
  n.scrollLeft=x*k-mx;n.scrollTop=y*k-my;
},{passive:true});
app.addEventListener('touchend',e=>{if(e.touches.length<2)pinch=null},{passive:true});
function back(){
  note='';
  if(view&&R.drop())return;
  if(edit){const e=edit;edit=null;return draw('edit:'+e)}
  if(view){const v=view;view=null;return draw('enter:'+v)}
  location.href='index.html?dev';
}
function act(a,b){
  const i=a.indexOf(':'),k=i<0?a:a.slice(0,i),v=i<0?'':a.slice(i+1);
  if(k==='back'){if(view)R.drop();return back()} // the ◂ button leaves the room even with a thing chosen
  note='';
  if(k==='crew')return choose(v);
  if(k==='room'){sel=v;if(who)W.go(who,v);app.querySelectorAll('.nv-area').forEach(e=>e.classList.toggle('sel',e.dataset.a===a));document.getElementById('nvbar').innerHTML=bar();const p=app.querySelector('.nv-note');if(p)p.textContent='';return}
  if(k==='navigation'){location.href='nave-sector.html'+location.search;return}
  if(k==='door')return W.toggle(+v);
  if(k==='enter'){view=v;return draw('back')}
  if(k==='edit'){edit=v;return draw('head:'+mate(v).head)}
  if(k==='head'){const c=mate(edit);c.head=v;D.dress(c);save(c.id,{head:v});return draw('head:'+v)}
  if(view)R.act(k,b);
}
app.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b)act(b.dataset.a,b)});
function move(d){const els=[...app.querySelectorAll('button,input')];let i=els.indexOf(document.activeElement);
  i=i<0?0:Math.max(0,Math.min(els.length-1,i+d));els[i].focus();els[i].scrollIntoView({block:'nearest',inline:'center'})}
addEventListener('keydown',e=>{
  if(e.target.id==='nvname'){ // typing a name: only Enter (done) and Esc (back) are ours
    if(e.key==='Enter'){e.preventDefault();e.target.blur();const h=app.querySelector('.nv-head.on');if(h)h.focus()}
    else if(e.key==='Escape'){e.preventDefault();back()}
    return}
  if(view&&R.key(e.key)){e.preventDefault();return}
  if(!view&&!edit&&/^[1-9]$/.test(e.key)&&D.CREW[e.key-1]){e.preventDefault();choose(D.CREW[e.key-1].id);return}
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
  if(!view&&!edit&&(hit(4)||hit(5))){const n=D.CREW.length,i=D.CREW.findIndex(c=>c.id===who);choose(D.CREW[hit(5)?(i+1)%n:i<0?n-1:(i-1+n)%n].id)} // LB / RB: the crew one by one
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

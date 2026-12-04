/* Estelar — Nave page (nave.html; only with ?dev): the roof fades off by itself when the page opens; tap a room and the crew
   member walks there (doors slide open for them and shut behind them, js/nave-walk.js; tap a door to hold it open);
   Decorate opens the room, tap a spot to put a thing there. Looks only: nothing here teaches, scores or pays. Frames run only while someone walks.
   Keyboard: Tab / arrows, Enter, Esc = back. Controller: D-pad / stick, A, B = back. */
(function(){
'use strict';
if(!window.ESTELAR_DEV){location.replace('index.html');return}
const D=window.ESTELAR_NAVE,SH=window.EstelarShip,app=document.getElementById('nave');
const room=id=>D.ROOMS.find(r=>r.id===id),thing=id=>D.THINGS.find(t=>t.id===id);
const pic=id=>{const t=thing(id);return t?`<svg viewBox="0 0 100 100" aria-hidden="true">${t.svg}</svg>`:''};
const first=SH.load(localStorage);
let put=first.state.put,note=first.notice||'',view=null,spot=null,left=null,sel=null;
const W=window.EstelarWalk;
const head=(t,lab)=>`<header><button class="nv-back" data-a="back" aria-label="${lab}">◂</button><h1>${t}</h1><span class="nv-dev">TEST</span></header>`;
const says=()=>`<p class="nv-note" role="status">${note}</p>`;

function shipView(){
  const pct=(v,t)=>v/t*100+'%',at=([x,y,X,Y])=>`left:${pct(x,D.W)};top:${pct(y,D.H)};width:${pct(X-x,D.W)};height:${pct(Y-y,D.H)}`;
  const areas=D.ROOMS.map(r=>{const [x,,X]=r.box;
    return `<button class="nv-area${r.open?'':' later'}" data-a="room:${r.id}" aria-label="Go to: ${r.name}" style="${at(r.box)}${r.shape?`;clip-path:polygon(${r.shape})`:''}">`+
      (r.open?r.spots.map(([a,b],i)=>{const p=put[r.id+'.'+i];return p?`<i style="left:${a}%;top:${b}%;width:${62/(X-x)*100}%">${pic(p)}</i>`:''}).join(''):'')+(r.open&&r.spots.some((q,i)=>thing(put[r.id+'.'+i]))||r.hall?'':`<b>${r.name}${r.open?'':'<small>Later</small>'}</b>`)+'</button>'}).join('');
  return head('Nave','Back to the games')+`<div class="nv-map" id="nvmap"><div class="nv-pan"><img src="art/ship/inside.webp" alt=""><img class="nv-roof" src="art/ship/outside.webp" alt="">${areas}${W.html(at)}</div></div><div id="nvbar">${bar()}</div>`+says();
}
// under the ship: the room chosen last
function bar(){const r=room(sel);return !r?'<p>Tap a room to walk there. Tap a door to hold it open.</p>':`<b>${r.name}</b>`+(r.open?`<button class="nv-go" data-a="enter:${r.id}">Decorate</button>`:r.hall?'':'<span>Decorating comes later</span>')}
function roomView(){
  const r=room(view),[x,y,X,Y]=r.box,w=X-x,h=Y-y,here=spot==null?null:put[view+'.'+spot];
  const bg=`background-size:${D.W/w*100}% ${D.H/h*100}%;background-position:${x/(D.W-w)*100}% ${y/(D.H-h)*100}%;aspect-ratio:${w}/${h};--ar:${w/h}`;
  return head(r.name,'Back to the ship')+`<div class="nv-two"><div class="nv-room" style="${bg}">`+
    r.spots.map(([a,b],i)=>{const t=thing(put[view+'.'+i]);return `<button class="nv-spot${t?' full':''}" aria-pressed="${spot===i}" data-a="spot:${i}" aria-label="Spot ${i+1}: ${t?t.name:'empty'}" style="left:${a}%;top:${b}%">${t?pic(t.id):'+'}</button>`}).join('')+'</div><div class="nv-side">'+
    (spot==null?'<p>Tap a spot to decorate it.</p>':'<p><b>What goes here?</b></p><div class="nv-pick">'+D.THINGS.map(t=>`<button data-a="put:${t.id}" aria-pressed="${here===t.id}">${pic(t.id)}<span>${t.name}</span></button>`).join('')+'</div>'+(here?'<button class="nv-take" data-a="put:">Take it away</button>':''))+says()+'</div></div>';
}
function draw(focus){
  const m=document.getElementById('nvmap');if(m)left=m.scrollLeft;
  app.innerHTML=view?roomView():shipView();
  const n=document.getElementById('nvmap');
  if(n)W.mount(n.firstChild);else W.unmount();
  if(n)n.scrollLeft=left==null?(n.firstChild.offsetWidth-n.clientWidth)/2:left;
  if(focus){const f=app.querySelector(`[data-a="${focus}"]`);if(f)f.focus({preventScroll:true})}
}
function back(){
  note='';
  if(spot!=null){const s=spot;spot=null;return draw('spot:'+s)}
  if(view){const v=view;view=null;return draw('enter:'+v)}
  location.href='index.html?dev';
}
function act(a){
  const i=a.indexOf(':'),k=i<0?a:a.slice(0,i),v=i<0?'':a.slice(i+1);
  if(k==='back'){if(view)spot=null;return back()} // the ◂ button leaves the room even with a spot chosen
  note='';
  if(k==='room'){sel=v;W.go(v);document.getElementById('nvbar').innerHTML=bar();const p=app.querySelector('.nv-note');if(p)p.textContent='';return}
  if(k==='door')return W.toggle(+v);
  if(k==='enter'){view=v;spot=null;return draw('spot:0')}
  if(k==='spot'){spot=spot===+v?null:+v;return draw(a)}
  if(k==='put'){
    const s=spot,key=view+'.'+s,n=SH.place(localStorage,key,v);
    if(n)put=n.put;else{if(v)put[key]=v;else delete put[key];note='This change was not saved.'}
    spot=null;draw('spot:'+s);
  }
}
app.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b)act(b.dataset.a)});
function move(d){const els=[...app.querySelectorAll('button')];let i=els.indexOf(document.activeElement);
  i=i<0?0:Math.max(0,Math.min(els.length-1,i+d));els[i].focus();els[i].scrollIntoView({block:'nearest',inline:'center'})}
addEventListener('keydown',e=>{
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
  if(!d)next=0;else if(t>=next){next=t+200;move(d)}
  if(hit(0)){const a=document.activeElement;if(a&&app.contains(a))a.click();else move(0)}
  if(hit(1))back();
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

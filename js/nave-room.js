/* Estelar — Nave: decorating a room (the room view of js/nave.js). Drag a thing from the strip into the room, or tap it to
   put it in the middle; drag a placed thing anywhere on the floor; tap it to choose it (then Take it away).
   Positions: the thing's middle in % of the room's box; they are kept inside the walls. → window.EstelarRoom */
(function(){
'use strict';
const MAX=24,MOVE=6; // things in a room · px before a press becomes a drag
window.EstelarRoom=function(N){
  const {D,app,pic,thing}=N;
  let chosen=null,drag=null,quiet=0;
  const room=()=>D.ROOMS.find(r=>r.id===N.view());
  const inRoom=r=>r.open?N.items().filter(q=>q.room===r.id&&thing(q.thing)):[];
  const wide=(r,t)=>t.size/(r.box[2]-r.box[0])*100,tall=(r,t)=>t.size/(r.box[3]-r.box[1])*100;
  const hold=(v,half)=>Math.max(half+1,Math.min(99-half,v));
  const fit=(r,t,x,y)=>[hold(x,wide(r,t)/2),hold(y,tall(r,t)/2)].map(v=>Math.round(v*10)/10);
  const css=(r,q)=>{const t=thing(q.thing),[x,y]=fit(r,t,q.x,q.y);return `left:${x}%;top:${y}%;width:${wide(r,t)}%;z-index:${t.flat?1:Math.round(y)+2}`};
  const pics=r=>inRoom(r).map(q=>`<i style="${css(r,q)}">${pic(q.thing)}</i>`).join('');
  const el=id=>[...app.querySelectorAll('.nv-thing')].find(e=>e.dataset.id===id);
  const things=r=>inRoom(r).map(q=>`<button class="nv-thing" data-a="thing" data-id="${q.id.replace(/[^\w.-]/g,'')}" aria-pressed="${q.id===chosen}" aria-label="${thing(q.thing).name}" style="${css(r,q)}">${pic(q.thing)}</button>`).join('');
  function tip(){
    const q=N.items().find(o=>o.id===chosen),t=q&&thing(q.thing);
    return t?`<b>${t.name}</b><button class="nv-take" data-a="take">Take it away</button>`:'Drag things into the room.';
  }
  function html(r){
    const [x,y,X,Y]=r.box,w=X-x,h=Y-y;
    const bg=`background-size:${D.W/w*100}% ${D.H/h*100}%;background-position:${x/(D.W-w)*100}% ${y/(D.H-h)*100}%;aspect-ratio:${w}/${h};--ar:${w/h}`;
    return `<div class="nv-two"><div class="nv-room" style="${bg}">${things(r)}</div><div class="nv-side"><div class="nv-tip">${tip()}</div><div class="nv-pick">`+
      D.THINGS.map(t=>`<button data-a="add" data-thing="${t.id}" aria-label="Add: ${t.name}">${pic(t.id)}<span>${t.name}</span></button>`).join('')+'</div></div></div>';
  }
  // redraw the things only: the strip keeps its scroll, the focus stays
  function paint(){
    const box=app.querySelector('.nv-room');if(!box)return;
    const a=document.activeElement,f=a&&a.dataset&&a.classList.contains('nv-thing')?a.dataset.id:null;
    box.innerHTML=things(room());app.querySelector('.nv-tip').innerHTML=tip();
    const e=f&&el(f);if(e)e.focus({preventScroll:true});
  }
  const said=ok=>N.note(ok?'':'This change was not saved.');
  function put(q){const t=thing(q.thing),[x,y]=fit(room(),t,q.x,q.y);said(N.place({...q,x,y}))}
  function add(id,x,y){
    const r=room();
    if(inRoom(r).length>=MAX)return N.note('This room is full. Take something away first.');
    if(x==null){ // a tap: the middle, or beside what already stands there
      const t=thing(id),free=[[50,55],[30,55],[70,55],[50,35],[30,35],[70,35],[50,75],[30,75],[70,75]].map(p=>fit(r,t,...p));
      [x,y]=free.find(p=>!inRoom(r).some(q=>Math.hypot(q.x-p[0],q.y-p[1])<9))||free[0];
    }
    const nid=Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,8);
    chosen=nid;put({id:nid,room:r.id,thing:id,x,y});paint();
    const e=el(nid);if(e)e.focus({preventScroll:true}); // Enter / A then puts it down
  }
  function choose(id){chosen=chosen===id?null:id;paint();const e=el(id);if(e)e.focus({preventScroll:true})}
  function take(){if(!chosen)return;const id=chosen;chosen=null;said(N.remove(id));paint()}
  function drop(){if(!chosen)return false;chosen=null;paint();return true}
  function nudge(dx,dy){
    const q=N.items().find(o=>o.id===chosen);if(!q||(!dx&&!dy))return;
    put({...q,x:q.x+dx*2.5,y:q.y+dy*4});paint();
  }
  const ARROWS={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]};
  // true when the key was for the thing that is picked up
  function key(k){
    if(!chosen)return false;
    if(ARROWS[k]){nudge(...ARROWS[k]);return true}
    if(k==='Delete'||k==='Backspace'){take();return true}
    if(k==='Escape')return drop();
    return false;
  }
  function act(k,b){
    if(Date.now()<quiet)return; // the click that ends a drag
    if(k==='add')add(b.dataset.thing);
    else if(k==='thing')choose(b.dataset.id);
    else if(k==='take')take();
  }
  // ---- dragging (mouse, finger, pen)
  function spotAt(e,d){const b=d.box;return [(e.clientX-d.ox-b.left)/b.width*100,(e.clientY-d.oy-b.top)/b.height*100]}
  app.addEventListener('pointerdown',e=>{
    if(!N.view()||drag||e.button>0)return;
    const p=e.target.closest('.nv-thing,.nv-pick button');if(!p)return;
    p.focus({preventScroll:true}); // Safari does not focus a tapped button
    const old=p.classList.contains('nv-thing'),b=p.getBoundingClientRect(),q=old?N.items().find(o=>o.id===p.dataset.id):null;
    if(old&&!q)return;
    drag={pid:e.pointerId,e:p,q,x0:e.clientX,y0:e.clientY,ox:old?e.clientX-(b.left+b.right)/2:0,oy:old?e.clientY-(b.top+b.bottom)/2:0,on:false,
      box:app.querySelector('.nv-room').getBoundingClientRect()};
    if(old)try{p.setPointerCapture(e.pointerId)}catch(x){}
  });
  addEventListener('pointermove',e=>{
    const d=drag;if(!d||e.pointerId!==d.pid)return;
    if(!d.on){
      if(Math.hypot(e.clientX-d.x0,e.clientY-d.y0)<MOVE)return;
      d.on=true;d.box=app.querySelector('.nv-room').getBoundingClientRect();
      if(d.q)d.e.classList.add('drag');
      else{const t=thing(d.e.dataset.thing),g=d.ghost=document.createElement('div');g.className='nv-ghost';g.innerHTML=pic(t.id);g.style.width=d.box.width*wide(room(),t)/100+'px';document.body.append(g)}
    }
    if(d.q){const r=room(),[x,y]=fit(r,thing(d.q.thing),...spotAt(e,d));d.e.style.left=x+'%';d.e.style.top=y+'%'}
    else{d.ghost.style.left=e.clientX+'px';d.ghost.style.top=e.clientY+'px'}
  });
  function end(e,cancel){
    const d=drag;if(!d||e.pointerId!==d.pid)return;
    drag=null;if(d.ghost)d.ghost.remove();
    if(!d.on)return; // a tap: the click does it
    quiet=Date.now()+80;
    if(!N.view())return;
    const [x,y]=spotAt(e,d);
    if(cancel)paint();
    else if(d.q){chosen=d.q.id;put({...d.q,x,y});paint()}
    else if(x>=0&&x<=100&&y>=0&&y<=100)add(d.e.dataset.thing,x,y);
  }
  addEventListener('pointerup',e=>end(e,false));
  addEventListener('pointercancel',e=>end(e,true));
  return {html,pics,inRoom,act,drop,nudge,key,holding:()=>!!chosen};
};
})();

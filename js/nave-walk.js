/* Estelar — Nave: the crew and the doors (the ship view of js/nave.js). Several crew members (content/nave.js CREW);
   the player picks who moves (js/nave.js), go(id, room) sends that one. In a room each stands on a spot of their own.
   Doors work like a spaceship's: they slide open for whoever walks through and shut behind them; a tap holds one open
   or lets it shut (this visit only, never saved). Where the crew are is not saved either.
   Positions are in ship-picture units (content/nave.js); a spot is where the feet are. The way is the shortest through the
   doors; inside a room people walk in straight lines. requestAnimationFrame runs only while someone walks.
   It ignores the device's reduced-motion setting on purpose, like Vida (the owner's choice: their Windows has it on). → window.EstelarWalk */
(function(){
'use strict';
const D=window.ESTELAR_NAVE,SPEED=300,NEAR=70,STEP=130; // units a second · a door opens this close · ms per step picture
const room=id=>D.ROOMS.find(r=>r.id===id);
const DOORS=D.DOORS.map(([a,b,x,y,X,Y],i)=>{
  const up=Y-y>X-x,cx=(x+X)/2,cy=(y+Y)/2;
  return {i,up,box:[x,y,X,Y],side:up?{[a]:[x-22,cy+14],[b]:[X+22,cy+14]}:{[a]:[cx,y-12],[b]:[cx,Y+20]},rooms:[a,b]};
});
const dist=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);
// the way from a point in one room to `end` (default: the room's stand) in another: [{to:[x,y], room, door?}]; door = this leg crosses that door
function way(from,inRoom,target,end){
  end=end||room(target).stand;
  if(inRoom===target)return [{to:end,room:target}];
  // nodes: "standing on side r of door i"; Dijkstra over about 60 of them
  const best=new Map(),todo=[];
  const add=(d,r,cost,prev)=>{const k=d.i+r,o=best.get(k);if(!o||cost<o.cost){const n={d,r,cost,prev,k};best.set(k,n);todo.push(n)}};
  for(const d of DOORS)if(d.side[inRoom])add(d,inRoom,dist(from,d.side[inRoom]),null);
  let fin=null;
  while(todo.length){
    todo.sort((p,q)=>p.cost-q.cost);const n=todo.shift();if(best.get(n.k)!==n)continue;
    if(fin&&n.cost>=fin.cost)break;
    const far=n.d.rooms.find(r=>r!==n.r),p=n.d.side[far],c=n.cost+dist(n.d.side[n.r],p);
    const step={n,far,p};
    if(far===target){const t=c+dist(p,end);if(!fin||t<fin.cost)fin={cost:t,step};continue}
    for(const d of DOORS)if(d!==n.d&&d.side[far])add(d,far,c+dist(p,d.side[far]),step);
  }
  if(!fin)return [];
  const out=[{to:end,room:target}];
  for(let s=fin.step;s;s=s.n.prev)out.unshift({to:s.n.d.side[s.n.r],room:s.n.r},{to:s.p,room:s.far,door:s.n.d});
  return out;
}
// spots in a room: the stand, then beside it; kept inside the walls
const SPOTS=[[0,0],[-52,0],[52,0],[-26,34],[26,34],[-78,34],[78,34]];
function spot(id,k){
  const r=room(id),[x0,y0,x1,y1]=r.box,[sx,sy]=r.stand,[dx,dy]=SPOTS[k%SPOTS.length];
  const fit=(v,lo,hi,c)=>lo>hi?c:Math.max(lo,Math.min(hi,v));
  return [fit(sx+dx,x0+32,x1-32,sx),fit(sy+dy,y0+70,y1-10,sy)];
}
let pan=null,raf=0,last=0;
const held=new Set(),shown=new Set();
const FRAMES={front:[0,4,0,5],back:[1,6,1,7],left:[2,8,2,9],right:[3,10,3,11]},N=12;
// one walker per crew member
const crew=D.CREW.map(c=>({c,id:c.id,el:null,pos:null,inRoom:c.room,path:[],face:'front',goal:null,k:0,t0:0,back:null,from:null}));
const who=id=>crew.find(w=>w.id===id);
// a free spot in room `id` for walker w (not one another crew member stands on or is walking to)
function free(id,w){
  const used=new Set(crew.filter(o=>o!==w&&(o.goal||o.inRoom)===id).map(o=>o.k));
  let k=0;while(used.has(k))k++;return k;
}
crew.forEach(w=>{w.k=free(w.inRoom,w);w.pos=spot(w.inRoom,w.k)});

// doors (each half is a piece of the ship picture, so a shut door looks like the picture) and the people (buttons: tap to choose)
function html(at,chosen){
  return DOORS.map(d=>{
    const [x,y,X,Y]=d.box,w=X-x,h=Y-y,[a,b]=d.rooms.map(r=>room(r).floor);
    const half=k=>{const hw=d.up?w:w/2,hh=d.up?h/2:h,hx=x+(d.up?0:k*hw),hy=y+(d.up?k*hh:0);
      return `<i class="nv-leaf l${k}" style="background-size:${D.W/hw*100}% ${D.H/hh*100}%;background-position:${hx/(D.W-hw)*100}% ${hy/(D.H-hh)*100}%"></i>`};
    return `<button class="nv-door ${d.up?'up':'flat'}${held.has(d.i)?' open held':''}" data-a="door:${d.i}" aria-pressed="${held.has(d.i)}" aria-label="Door: ${d.rooms.map(r=>room(r).name).join(' and ')}" style="${at(d.box)}"><span style="background:linear-gradient(${d.up?'90deg':'180deg'},${a} 46%,#2c2547 46%,#2c2547 54%,${b} 54%)">${half(0)}${half(1)}</span></button>`;
  }).join('')+crew.map(w=>`<button class="nv-man${w.id===chosen?' on':''}${w.c.frames<N?' one':''}" data-a="crew:${w.id}" aria-pressed="${w.id===chosen}" aria-label="${w.c.name}${w.c.boss?', commander':''}"><i style="background-image:url(art/ship/${w.c.art});background-size:${w.c.frames*100}% 100%"></i></button>`).join('');
}
const el=i=>pan&&pan.querySelector(`[data-a="door:${i}"]`);
function paint(w,t){
  if(!w.el)return;
  w.el.style.left=w.pos[0]/D.W*100+'%';w.el.style.top=w.pos[1]/D.H*100+'%';w.el.style.zIndex=Math.round(w.pos[1]/10)+10;
  w.el.classList.toggle('walk',w.path.length>0); // a one-picture person bobs instead (css)
  if(w.c.frames<N)return;
  const f=FRAMES[w.face],k=f[w.path.length?Math.floor((t-w.t0)/STEP)%4:0];
  w.el.firstChild.style.backgroundPosition=k/(N-1)*100+'% 0';
}
function doors(){ // open: held by a tap, being crossed by someone, or the next one on someone's way and close
  const want=new Set(held);
  for(const w of crew){
    const i=w.path.findIndex(p=>p.door);
    if(i>=0){const d=w.path[i].door;if(i===0||(i===1&&dist(w.pos,w.path[0].to)<NEAR))want.add(d.i)}
    if(w.back!=null){if(dist(w.pos,w.from)<NEAR*.6&&w.path.length)want.add(w.back);else w.back=null}
  }
  for(const k of want)if(!shown.has(k)){shown.add(k);const e=el(k);if(e)e.classList.add('open')}
  for(const k of [...shown])if(!want.has(k)){shown.delete(k);const e=el(k);if(e)e.classList.remove('open')}
}
function arrive(w,leg){w.pos=[...leg.to];w.inRoom=leg.room;if(leg.door){w.back=leg.door.i;w.from=[...leg.to]}}
function tick(t){
  raf=0;if(!pan)return;
  const dt=Math.min(.05,(t-last)/1000);last=t;
  for(const w of crew){
    let go=SPEED*dt;
    while(w.path.length&&go>0){
      const leg=w.path[0],d=dist(w.pos,leg.to);
      if(d>.5){const dx=leg.to[0]-w.pos[0],dy=leg.to[1]-w.pos[1];w.face=Math.abs(dx)>=Math.abs(dy)?(dx<0?'left':'right'):(dy<0?'back':'front')}
      if(d<=go){go-=d;arrive(w,leg);w.path.shift()}
      else{w.pos=[w.pos[0]+(leg.to[0]-w.pos[0])/d*go,w.pos[1]+(leg.to[1]-w.pos[1])/d*go];go=0}
    }
    if(!w.path.length&&w.goal){w.goal=null;w.face='front'}
  }
  doors();crew.forEach(w=>paint(w,t));
  if(crew.some(w=>w.path.length))raf=requestAnimationFrame(tick);
}
function go(id,target){
  const w=who(id);if(!w||target===(w.goal||(!w.path.length&&w.inRoom)))return;
  w.goal=target;w.k=free(target,w);const end=spot(target,w.k);
  if(w.path.length&&w.path[0].door)w.path=[w.path[0],...way(w.path[0].to,w.path[0].room,target,end)]; // in a doorway: step through first
  else w.path=way(w.pos,w.inRoom,target,end);
  if(!w.path.length){w.goal=null;return}
  w.t0=performance.now();
  if(!raf){last=performance.now();raf=requestAnimationFrame(tick)}
}
function finish(w){if(w.path.length)arrive(w,w.path[w.path.length-1]);w.path=[];w.goal=null;w.face='front';w.back=null}
function toggle(i){if(held.has(i))held.delete(i);else held.add(i);const e=el(i);if(e){e.classList.toggle('held',held.has(i));e.setAttribute('aria-pressed',held.has(i))}doors()}
function mount(p){
  pan=p;shown.clear();held.forEach(i=>shown.add(i));
  crew.forEach(w=>{w.el=p.querySelector(`[data-a="crew:${w.id}"]`);paint(w,0)});doors();
}
function unmount(){pan=null;if(raf)cancelAnimationFrame(raf);raf=0;crew.forEach(w=>{w.el=null;finish(w)})} // leaving the ship view: they are already there
function where(id){const w=who(id||crew[0].id);return {pos:[...w.pos],room:w.inRoom,walking:w.path.length>0}}
window.EstelarWalk={html,mount,unmount,go,toggle,way,where,DOORS,CREW:D.CREW};
})();

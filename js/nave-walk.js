/* Estelar — Nave: the crew member and the doors (the ship view of js/nave.js). Doors work like a spaceship's: they slide
   open for whoever walks through and shut behind them; a tap holds one open or lets it shut (this visit only, never saved).
   Positions are in ship-picture units (content/nave.js); a spot is where the feet are. The way is the shortest through the
   doors; inside a room people walk in straight lines. requestAnimationFrame runs only while walking. → window.EstelarWalk */
(function(){
'use strict';
const D=window.ESTELAR_NAVE,SPEED=300,NEAR=70,STEP=130; // units a second · a door opens this close · ms per step picture
const room=id=>D.ROOMS.find(r=>r.id===id);
const DOORS=D.DOORS.map(([a,b,x,y,X,Y],i)=>{
  const up=Y-y>X-x,cx=(x+X)/2,cy=(y+Y)/2;
  return {i,up,box:[x,y,X,Y],side:up?{[a]:[x-22,cy+14],[b]:[X+22,cy+14]}:{[a]:[cx,y-12],[b]:[cx,Y+20]},rooms:[a,b]};
});
const dist=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);
// the way from a point in one room to the stand of another: [{to:[x,y], room, door?}]; door = this leg crosses that door
function way(from,inRoom,target){
  if(inRoom===target)return [{to:room(target).stand,room:target}];
  // nodes: "standing on side r of door i"; Dijkstra over about 60 of them
  const best=new Map(),todo=[];
  const add=(d,r,cost,prev)=>{const k=d.i+r,o=best.get(k);if(!o||cost<o.cost){const n={d,r,cost,prev,k};best.set(k,n);todo.push(n)}};
  for(const d of DOORS)if(d.side[inRoom])add(d,inRoom,dist(from,d.side[inRoom]),null);
  let end=null;
  while(todo.length){
    todo.sort((p,q)=>p.cost-q.cost);const n=todo.shift();if(best.get(n.k)!==n)continue;
    if(end&&n.cost>=end.cost)break;
    const far=n.d.rooms.find(r=>r!==n.r),p=n.d.side[far],c=n.cost+dist(n.d.side[n.r],p);
    const step={n,far,p};
    if(far===target){const t=c+dist(p,room(target).stand);if(!end||t<end.cost)end={cost:t,step};continue}
    for(const d of DOORS)if(d!==n.d&&d.side[far])add(d,far,c+dist(p,d.side[far]),step);
  }
  if(!end)return [];
  const out=[{to:room(target).stand,room:target}];
  for(let s=end.step;s;s=s.n.prev)out.unshift({to:s.n.d.side[s.n.r],room:s.n.r},{to:s.p,room:s.far,door:s.n.d});
  return out;
}
let pan=null,man=null,raf=0,last=0,t0=0;
let pos=[...room('hall').stand],inRoom='hall',path=[],face='front',goal=null;
const held=new Set(),shown=new Set();
const FRAMES={front:[0,4,0,5],back:[1,6,1,7],left:[2,8,2,9],right:[3,10,3,11]},N=12;
const still=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;

// doors (each half is a piece of the ship picture, so a shut door looks like the picture) and the person
function html(at){
  return DOORS.map(d=>{
    const [x,y,X,Y]=d.box,w=X-x,h=Y-y,[a,b]=d.rooms.map(r=>room(r).floor);
    const half=k=>{const hw=d.up?w:w/2,hh=d.up?h/2:h,hx=x+(d.up?0:k*hw),hy=y+(d.up?k*hh:0);
      return `<i class="nv-leaf l${k}" style="background-size:${D.W/hw*100}% ${D.H/hh*100}%;background-position:${hx/(D.W-hw)*100}% ${hy/(D.H-hh)*100}%"></i>`};
    return `<button class="nv-door ${d.up?'up':'flat'}${held.has(d.i)?' open held':''}" data-a="door:${d.i}" aria-pressed="${held.has(d.i)}" aria-label="Door: ${d.rooms.map(r=>room(r).name).join(' and ')}" style="${at(d.box)}"><span style="background:linear-gradient(${d.up?'90deg':'180deg'},${a} 46%,#2c2547 46%,#2c2547 54%,${b} 54%)">${half(0)}${half(1)}</span></button>`;
  }).join('')+'<div class="nv-man" aria-hidden="true"><i></i></div>';
}
const el=i=>pan&&pan.querySelector(`[data-a="door:${i}"]`);
function paint(moving,t){
  if(!man)return;
  man.style.left=pos[0]/D.W*100+'%';man.style.top=pos[1]/D.H*100+'%';
  const f=FRAMES[face],k=f[moving?Math.floor((t-t0)/STEP)%4:0];
  man.firstChild.style.backgroundPosition=k/(N-1)*100+'% 0';
}
function doors(){ // open: held by a tap, being crossed, or the next one on the way and close
  const want=new Set(held),i=path.findIndex(p=>p.door);
  if(i>=0){const d=path[i].door;if(i===0||(i===1&&dist(pos,path[0].to)<NEAR))want.add(d.i)}
  if(doors.back!=null){if(dist(pos,doors.from)<NEAR*.6&&path.length)want.add(doors.back);else doors.back=null}
  for(const k of want)if(!shown.has(k)){shown.add(k);const e=el(k);if(e)e.classList.add('open')}
  for(const k of [...shown])if(!want.has(k)){shown.delete(k);const e=el(k);if(e)e.classList.remove('open')}
}
function arrive(leg){pos=[...leg.to];inRoom=leg.room;if(leg.door){doors.back=leg.door.i;doors.from=[...leg.to]}}
function tick(t){
  raf=0;if(!pan)return;
  let go=SPEED*Math.min(.05,(t-last)/1000);last=t;
  while(path.length&&go>0){
    const leg=path[0],d=dist(pos,leg.to);
    if(d>.5){const dx=leg.to[0]-pos[0],dy=leg.to[1]-pos[1];face=Math.abs(dx)>=Math.abs(dy)?(dx<0?'left':'right'):(dy<0?'back':'front')}
    if(d<=go){go-=d;arrive(leg);path.shift()}
    else{pos=[pos[0]+(leg.to[0]-pos[0])/d*go,pos[1]+(leg.to[1]-pos[1])/d*go];go=0}
  }
  if(!path.length){goal=null;face='front'}
  doors();paint(path.length>0,t);
  if(path.length)raf=requestAnimationFrame(tick);
}
function go(id){
  if(id===goal)return;
  goal=id;
  if(path.length&&path[0].door)path=[path[0],...way(path[0].to,path[0].room,id)]; // in a doorway: step through first
  else path=way(pos,inRoom,id);
  if(still()){finish();doors();paint(false);return}
  if(!raf){last=t0=performance.now();raf=requestAnimationFrame(tick)}
}
function finish(){if(path.length)arrive(path[path.length-1]);path=[];goal=null;face='front';doors.back=null}
function toggle(i){if(held.has(i))held.delete(i);else held.add(i);const e=el(i);if(e){e.classList.toggle('held',held.has(i));e.setAttribute('aria-pressed',held.has(i))}doors()}
function mount(p){pan=p;man=p.querySelector('.nv-man');shown.clear();held.forEach(i=>shown.add(i));doors();paint(false)}
function unmount(){pan=man=null;if(raf)cancelAnimationFrame(raf);raf=0;finish()} // leaving the ship view: they are already there
window.EstelarWalk={html,mount,unmount,go,toggle,way,DOORS,where:()=>({pos:[...pos],room:inRoom,walking:path.length>0})};
})();

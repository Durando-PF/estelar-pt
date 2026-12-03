/* Estelar: Português — game script, part: UPDATE and RENDER: per-frame logic, canvas drawing, main loop.
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= UPDATE ================= */
/* Tap to shoot (2026-12-01, touch): a tap on a word tile fires a shot straight at it from where the ship is, so you
   answer by tapping the word; dragging elsewhere still steers and ATIRAR still fires. Only word tiles (o.rw), only
   while a gap question can be answered; a tile's hit area is its plate plus a finger's margin. Atirador only: Carga
   (objects, q.type 'obj') keeps steering and ATIRAR exactly as before. */
function tileAt(p){
  const q=G.q;if(!q||q.type==='obj'||!q.scene||q.scene.act!=='shoot'||!(G.phase==='active'||G.phase==='retry'))return null;
  let best=null,bd=1e9;
  for(const o of G.objs){if(o.kind!=='pod'||!o.rw||o.dead||o.done||o.dim||o.y<20)continue;
    if(Math.abs(p.x-o.x)<o.rw+14&&Math.abs(p.y-o.y)<o.r+18){const d=Math.hypot(p.x-o.x,p.y-o.y);if(d<bd){bd=d;best=o}}}
  return best;
}
function tapShoot(p){
  const o=tileAt(p);if(!o)return false;
  shootAt(o);return true;
}
function shootAt(o){
  if(G.cd>0||G.bullets.some(b=>b.to))return; // one tapped shot at a time (a double tap is not two answers)
  const P=G.player;G.cd=0.2/ST.gs;P.tilt=clamp((o.x-P.x)/300,-1,1);
  // upright the shot flies further (ship at the bottom): it goes faster so it lands in the same ~0.2 s as sideways,
  // and decision times (measured when it lands) stay comparable
  const d=Math.hypot(o.x-P.x,o.y-P.y+30),v=UP()?Math.max(1400,d/0.21):1400;
  G.bullets.push({x:P.x,y:P.y-30,v:v*ST.gs,to:o,aim:o});sfx('laser');
}
/* ---------- UP (2026-12-01): the Atirador upright ----------
   The stage is PW wide x the screen's height (fit). A gap question's word tiles stand in one column, all the same
   width, in the band between the question panel's real bottom and the ship (so feedback that grows the panel pushes
   them down, never under it); the ship sits fixed at the bottom, above the home bar. Tap a word to shoot it; keyboard
   / controller move a highlight (G.sel) between the tiles and fire at it. Hit areas stay BASER / o.rw. Sideways: each
   tile goes back to the place its question gave it (o.lx / o.lty / o.lrw). */
const UPT={h:72,gapMax:22,gapMin:10,wMin:300};
function upShipY(){return H-SAFE.b-96}
function placePlayer(){const P=G.player;if(!P)return;if(UP()){P.x=W/2;P.y=upShipY()}else{P.x=640;P.y=640}P.tilt=0}
function upTiles(){return G.objs.filter(o=>o.kind==='pod'&&o.lx!=null)}
function placeTiles(){
  const q=G.q,ts=upTiles();if(!q||q.type!=='comp'||!ts.length)return;
  if(!UP()){for(const o of ts){o.x=o.lx;o.ty=o.lty;o.rw=o.lrw}return}
  const pn=$('#panel'),pb=pn&&pn.offsetHeight?pn.offsetTop+pn.offsetHeight:SAFE.t+300;
  const top=pb+28,bot=upShipY()-70,n=ts.length,h=UPT.h;
  const gap=clamp((bot-top-n*h)/Math.max(1,n-1),UPT.gapMin,UPT.gapMax),tot=n*h+(n-1)*gap;
  const y0=Math.max(top,(top+bot-tot)/2);
  const hw=Math.min(W/2-24,Math.max(UPT.wMin/2,...ts.map(o=>o.lrw))); // one width for all: the widest word
  ts.slice().sort((a,b)=>a.ord-b.ord).forEach((o,i)=>{o.x=W/2;o.ty=y0+h/2+i*(h+gap);o.rw=hw});
}
function upSel(d){ // keyboard / controller upright: move the highlight between the tiles (top to bottom)
  const ts=upTiles().filter(o=>!o.dead&&!o.done&&!o.dim).sort((a,b)=>a.ty-b.ty);if(!ts.length)return;
  const i=ts.indexOf(G.sel);G.sel=i<0?ts[d>0?0:ts.length-1]:ts[clamp(i+d,0,ts.length-1)];sfx('ui');
}
function respreadStars(){for(const s of stars){s.x=rnd()*W;s.y=rnd()*H}}
let saveT=0;
function update(dt){
  const gs=ST.gs,q=G.q;
  sess.time+=dt;S.time+=dt;dayRec().t+=dt;saveT+=dt;if(saveT>10){saveT=0;save()}
  if(G.explainOpen||G.writeOpen||G.charge)return;
  // player
  let mx=0,my=0;
  if(keys.has('arrowleft')||keys.has('a'))mx-=1;if(keys.has('arrowright')||keys.has('d'))mx+=1;
  if(keys.has('arrowup')||keys.has('w'))my-=1;if(keys.has('arrowdown')||keys.has('s'))my+=1;
  if(pad.has&&(pad.ax[0]||pad.ax[1])){mx=pad.ax[0];my=pad.ax[1]}
  const m=Math.hypot(mx,my);if(m>1){mx/=m;my/=m}
  const P=G.player,sp=470*gs;
  if(UP()){P.x=W/2;P.y=upShipY();P.tilt*=Math.max(0,1-dt*4); // upright: the ship stays put (tap only)
    if(q.type==='comp'){const h=$('#panel').offsetHeight;if(h!==G.pnH){G.pnH=h;placeTiles()}}} // the panel grew or shrank: tiles follow
  else if(TP.tx!=null){ // finger steering: fly toward the finger's target, with a top speed
    const dx=clamp(TP.tx,40,1240)-P.x,dy=clamp(TP.ty,190,690)-P.y,d=Math.hypot(dx,dy),st=Math.min(d,1300*gs*dt);
    if(d>0.5){P.x+=dx/d*st;P.y+=dy/d*st}P.tilt=clamp(dx/60,-1,1);
  } else {P.x=clamp(P.x+mx*sp*dt,40,1240);P.y=clamp(P.y+my*sp*dt,190,690);P.tilt=mx}
  {const t=now();G.trail.push({x:P.x,y:P.y,t});while(G.trail.length&&t-G.trail[0].t>600)G.trail.shift()}
  // shooting
  G.cd-=dt;
  const shoot=keys.has(' ')||keys.has('j')||keys.has('z')||G.fireTap||(pad.has&&(pad.btn[0]||pad.btn[7]));
  if(UP()&&q.type==='comp'){ // upright: Space / A fire at the highlighted tile (the first press picks the top one)
    if(shoot&&G.cd<=0&&(G.phase==='active'||G.phase==='retry')){
      const ok=G.sel&&!G.sel.dead&&!G.sel.done&&!G.sel.dim;if(ok)shootAt(G.sel);else{upSel(1);G.cd=0.25/gs}}
    G.fireTap=false;
  }
  else if(shoot&&G.cd<=0&&G.phase!=='arrive'&&G.phase!=='resolved'&&G.phase!=='leave'){G.cd=0.2/gs;G.fireTap=false;
    const aim=G.objs.filter(o=>!o.dead&&!o.done&&!o.dim&&Math.abs(o.x-P.x)<(o.rw||o.r)&&o.y<P.y).sort((a,b)=>b.y-a.y)[0]||null; // first thing in the line of fire
    G.bullets.push({x:P.x,y:P.y-30,v:1150*gs,aim});sfx('laser')}
  for(const b of G.bullets){
    if(b.to){ // a tapped word tile's shot: homes in on that tile only, never hits one in between
      const o=b.to;if(o.dead||o.done||o.dim||!(G.phase==='active'||G.phase==='retry')){b.y=-99;continue}
      const dx=o.x-b.x,dy=o.y-b.y,d=Math.hypot(dx,dy),st=b.v*dt;
      if(d<=st+8){b.y=-99;G.lastBullet=b;answer(o,'shot',o.x)}else{b.dx=dx/d;b.dy=dy/d;b.x+=b.dx*st;b.y+=b.dy*st}
      continue}
    b.y-=b.v*dt;
    if(G.phase==='active'||G.phase==='retry')for(const o of G.objs){if(o.dead||o.done||o.dim||o.y<20)continue;
      if(Math.abs(b.x-o.x)<(o.rw||o.r)&&Math.abs(b.y-o.y)<o.r){b.y=-99;G.lastBullet=b;answer(o,'shot',b.x);break}}} // o.rw: a word tile's half width
  G.bullets=G.bullets.filter(b=>b.y>-50);
  // touch
  if((G.phase==='active'||G.phase==='retry')&&q.scene.act==='touch'){
    for(const o of G.objs){if(!o.touch||o.dead||o.done||o.dim)continue;
      const d=Math.hypot(P.x-o.x,P.y-o.y),th=o.kind==='orb'?o.r+22:Math.max(o.r*0.7,24);
      if(o.ghost){if(d>th+14)o.ghost=false;continue} // bumped by accident: ignore until you fly clear
      if(d<th){answer(o,'touch');break}}
  }
  // objects
  G.pt+=dt;
  for(const o of G.objs){
    o.ang+=o.spin*dt;o.bob+=dt*1.6;o.flash=Math.max(0,o.flash-dt);
    if(q.scene.stream){o.y+=o.vy*gs*dt;o.x=o.x0+Math.sin(o.bob*0.4+o.ph)*26}
    else if(G.phase==='arrive'||G.phase==='active'||G.phase==='retry'||G.phase==='resolved'){o.y+=(o.ty-o.y)*Math.min(1,dt*4.5*gs)}
    else {o.vy+=1400*dt;o.y+=o.vy*dt}
    if(o.parent){o.x=o.parent.x+o.dx}
  }
  if(G.stream)streamTick(dt);
  if(G.phase==='arrive'&&G.pt>(q.scene.stream?0.25:1.0)/gs){G.phase='active';q.t0=now();G.pt=0;if(q.writeFirst&&!q.recorded)openWrite('ask')}
  if(G.phase==='active'&&isFinite(q.limit)){const el=(now()-q.t0)/1000;$('#tfill').style.width=clamp(100-el/q.limit*100,0,100)+'%';if(el>q.limit)wrong(null,'time')}
  if(G.phase==='resolved'&&q.scene.stream&&G.pt>(ST.readFull&&MODE()!=='text'?2:0.9)/Math.sqrt(gs)){nextQuestion();return} // orders follow each other (time to hear the sentence)
  if(G.phase==='resolved'&&ST.adv!=='space'&&G.pt>G.resDelay){G.phase='leave';G.pt=0;G.warp=1.6}
  if(G.phase==='leave'&&G.pt>0.55){if(!chargeBreak())nextQuestion()}
  // fx
  for(const p of G.parts){p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=0.98;p.vy*=0.98;p.life-=dt}
  G.parts=G.parts.filter(p=>p.life>0);
  for(const p of G.pops){p.y-=40*dt;p.life-=dt}G.pops=G.pops.filter(p=>p.life>0);
  G.shake=Math.max(0,G.shake-dt);
}
function boom(x,y,col,r){const n=HQ()?36:14;for(let i=0;i<n;i++){const a=rnd()*6.28,s=60+rnd()*280;G.parts.push({x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s,life:0.4+rnd()*0.5,max:0.9,col:i%3?col:'#fff',sz:2+rnd()*3})}G.parts.push({x,y,ring:1,life:0.35,max:0.35,col,r})}
function sparkle(x,y,col){const n=HQ()?24:10;for(let i=0;i<n;i++){const a=rnd()*6.28,s=40+rnd()*160;G.parts.push({x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s-60,life:0.5+rnd()*0.4,max:0.9,col:i%2?col:'#fff',sz:2+rnd()*2})}}
function pop(x,y,txt,col){G.pops.push({x,y,txt,col,life:1.1})}

/* ================= RENDER ================= */
const stars=[];for(let l=0;l<3;l++)for(let i=0;i<(l===0?90:l===1?50:22);i++)stars.push({x:rnd()*W,y:rnd()*H,l,s:l+1});
let bgCanvas=null;
function makeBg(w,h){ // the space backdrop, baked once (bakeBg adds the painted nebula and planet when they have loaded)
  w=w||640;h=h||360;const fx=w/640,fy=h/360,fr=Math.max(fx,fy);
  bgCanvas=document.createElement('canvas');bgCanvas.width=w;bgCanvas.height=h;const b=bgCanvas.getContext('2d');
  const g=b.createLinearGradient(0,0,0,h);g.addColorStop(0,'#0a0626');g.addColorStop(1,'#03020b');b.fillStyle=g;b.fillRect(0,0,w,h);
  [[120,90,170,'rgba(255,63,210,.13)'],[520,60,200,'rgba(63,140,255,.12)'],[430,300,160,'rgba(63,240,255,.07)'],[60,300,120,'rgba(140,60,255,.10)']].forEach(([x,y,r,c])=>{x*=fx;y*=fy;r*=fr;const rg=b.createRadialGradient(x,y,0,x,y,r);rg.addColorStop(0,c);rg.addColorStop(1,'rgba(0,0,0,0)');b.fillStyle=rg;b.fillRect(0,0,w,h)});
}
makeBg();
function glow(col,w,a){ // stroke current path with fake glow
  ctx.strokeStyle=col;
  if(HQ()){ctx.globalAlpha=0.22*(a??1);ctx.lineWidth=w*3.4;ctx.stroke()}
  ctx.globalAlpha=a??1;ctx.lineWidth=w;ctx.stroke();ctx.globalAlpha=1;
}
function fillA(col,a){ctx.globalAlpha=a;ctx.fillStyle=col;ctx.fill();ctx.globalAlpha=1}
function poly(pts){ctx.beginPath();pts.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]));ctx.closePath()}
/* ---------- PLAY PICTURES: painted pictures for play objects (art/play/, made by tools/make_play_art.py) ----------
   PLAYART: the picture for each object kind; a noun's own `img` in the content wins. Pictures load in the background
   (loadPlayArt) and an object keeps its vector drawing until its picture has loaded (or for good, if it fails).
   Each picture is baked once into a small canvas per colour (colour words: tint + glow; Leves: smaller, thin outline
   instead of the glow), so a frame does one drawImage per object and never a filter or shadow. Hit radii stay BASER. */
const PA='art/play/',AM='art/map/';
const PLAYART={ship:PA+'enemy_ship.webp',asteroid:[AM+'asteroid_1.webp',AM+'asteroid_2.webp',AM+'asteroid_3.webp'],station:PA+'space_station.webp',
  base:PA+'landing_base.webp',box:PA+'crate.webp',container:PA+'crate_large.webp',sat:PA+'satellite.webp',ring:PA+'ring.webp',portal:PA+'portal.webp',
  nebula:PA+'nebula.webp',planet:[AM+'planet_mars.webp',AM+'planet_earth.webp',AM+'planet_ice.webp',AM+'planet_lava.webp',AM+'planet_purple_ringed.webp'],
  anomaly:PA+'anomaly.webp',orb:PA+'orb.webp',crystal:PA+'crystal.webp',fuel:PA+'fuel.webp',player:AM+'ship.webp',
  bgNebula:PA+'bg_nebula.webp',bgPlanet:AM+'planet_purple_ringed.webp',
  frames:[PA+'frame_cyan.webp',PA+'frame_gold.webp',PA+'frame_pink.webp',PA+'frame_grey.webp']}; // word tiles: one colour per word (no meaning)
// 9-slice corner size of each frame picture, in its own pixels
const FRAMECUT={[PA+'frame_cyan.webp']:32,[PA+'frame_gold.webp']:32,[PA+'frame_pink.webp']:30,[PA+'frame_grey.webp']:24};
const PICFIT={ship:2.5,asteroid:2.3,station:2.3,base:2.4,box:2.2,container:2.6,sat:2.9,ring:2.2,portal:2.2,nebula:2.3,planet:2.4,anomaly:2.3,orb:2.6}; // longer side ÷ BASER
const PICS={};
const TINTS=new Set(Object.values(COLORS||{}).map(c=>c.hex)); // colour-word colours; other colours (neutral, energy) show the picture as painted
function pic(src){let p=PICS[src];if(!p){const img=new Image();p=PICS[src]={img,ok:false,bad:false,spr:{}};img.onload=()=>{p.ok=img.naturalWidth>0};img.onerror=()=>{p.bad=true};img.src=src}return p}
function loadPlayArt(){for(const v of Object.values(PLAYART))[].concat(v).forEach(pic);for(const n of Object.values(NOUNS||{}))if(n&&n.img)pic(n.img)}
/* Painted backdrop: the soft nebula and a far ringed planet, baked under the stars once (both qualities; Leves at
   half size). Only things that can't be mistaken for targets: no rocks, no ships. */
let bgKey='';const BGS={}; // baked backdrops by key (quality, pictures, upright 'P'), so turning the phone never re-bakes
function bakeBg(){
  const n=pic(PLAYART.bgNebula),p=pic(PLAYART.bgPlanet),up=H>W,key=(HQ()?'H':'L')+(n.ok?1:0)+(p.ok?1:0)+(up?'P':'');if(key===bgKey)return;bgKey=key;
  if(BGS[key]){bgCanvas=BGS[key];return}
  const bw=up?360:640,bh=up?640:360;
  makeBg(bw,bh);if(!n.ok&&!p.ok){BGS[key]=bgCanvas;return}
  const s=HQ()?2:1,c=document.createElement('canvas');c.width=bw*s;c.height=bh*s;const b=c.getContext('2d');
  b.drawImage(bgCanvas,0,0,c.width,c.height);b.scale(s,s);
  if(n.ok){b.globalAlpha=0.7;if(up){const nh=bh+20,nw=nh*n.img.naturalWidth/n.img.naturalHeight;b.drawImage(n.img,(bw-nw)/2,-10,nw,nh)}else b.drawImage(n.img,-20,-10,680,380);b.globalAlpha=1}
  if(p.ok){const w=up?200:230,h=w*p.img.naturalHeight/p.img.naturalWidth;b.globalAlpha=0.8;if(up)b.drawImage(p.img,bw-130,bh*0.6-h/2,w,h);else b.drawImage(p.img,640-175,360-h*0.8,w,h);b.globalAlpha=1}
  b.fillStyle='rgba(4,3,16,.25)';b.fillRect(0,0,bw,bh); // keep it quiet behind the words
  bgCanvas=BGS[key]=c;
}
function picSrc(o){
  if(o.pic)return o.pic;const N=o.noun&&NOUNS&&NOUNS[o.noun],v=PLAYART[o.kind];
  return o.pic=N&&N.img?N.img:Array.isArray(v)?v[Math.floor(rnd()*v.length)]:v;
}
function sprite(p,col,flash){ // baked once per picture × colour × quality; c.box = the picture's longer side inside it
  const lo=!HQ(),key=(col||'-')+(lo?'L':'H')+(flash?'f':'');if(p.spr[key])return p.spr[key];
  const img=p.img,B=lo?96:192,pad=col?(lo?4:22):2,s=B/Math.max(img.naturalWidth,img.naturalHeight),w=Math.round(img.naturalWidth*s),h=Math.round(img.naturalHeight*s);
  const c=document.createElement('canvas');c.width=w+pad*2;c.height=h+pad*2;c.box=B;const x=c.getContext('2d');
  let src=img;
  if(col){
    const mk=()=>{const t=document.createElement('canvas');t.width=w;t.height=h;const y=t.getContext('2d');y.drawImage(img,0,0,w,h);return [t,y]};
    const [t,y]=mk(); // tint: the 'color' blend keeps the painting's light and shade, then cut back to the picture's shape
    y.globalCompositeOperation='color';y.globalAlpha=0.6;y.fillStyle=col;y.fillRect(0,0,w,h);
    y.globalCompositeOperation='destination-in';y.globalAlpha=1;y.drawImage(img,0,0,w,h);src=t;
    const [o,z]=mk();z.globalCompositeOperation='source-in';z.fillStyle=col;z.fillRect(0,0,w,h); // silhouette in the colour
    if(lo){for(let i=0;i<8;i++){const an=i*0.785;x.drawImage(o,pad+Math.cos(an)*2.5,pad+Math.sin(an)*2.5)}} // thin outline
    else{x.shadowColor=col;x.shadowBlur=20;x.drawImage(o,pad,pad);x.drawImage(o,pad,pad);x.shadowBlur=0} // soft glow
  }
  x.drawImage(src,pad,pad,w,h);
  if(flash){x.globalCompositeOperation='source-atop';x.globalAlpha=0.7;x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height)}
  return p.spr[key]=c;
}
function prepPics(objs){markRoots(objs);const fr=shuffle([0,1,2,3]);let k=0;for(const o of objs){if(o.kind==='pod'){o.tf=fr[k++%4];frameTile(o);continue}if(o.kind==='bubble')continue;const p=pic(picSrc(o));if(p.ok)sprite(p,TINTS.has(o.color)?o.color:null,false)}} // bake before the objects fly in
function drawPic(o,t,a,fl){ // inside drawObj's transform; false = no picture yet, draw the vector
  const src=picSrc(o),p=pic(src);if(!p.ok)return false;
  const c=sprite(p,TINTS.has(o.color)?o.color:null,fl),k=BASER[o.kind]*(PICFIT[o.kind]||2.2)/c.box;
  if(o.kind==='asteroid'&&src.indexOf('asteroid_')>=0)ctx.rotate(o.ang); // rocks tumble; the comet keeps its tail
  else if(o.kind==='sat')ctx.rotate(Math.sin(o.ang)*0.2);
  else if(o.kind==='anomaly'){ctx.rotate(Math.sin(t*1.5)*0.15);const s=1+Math.sin(t*5)*0.05;ctx.scale(s,s)}
  else if(o.kind==='orb'){const s=1+Math.sin(t*6+o.bob)*0.12;ctx.scale(s,s)}
  ctx.globalAlpha=a;ctx.drawImage(c,-c.width*k/2,-c.height*k/2,c.width*k,c.height*k);
  if(o.cargo){const q=pic(PLAYART[o.cargo]);if(q.ok){const s=sprite(q,null,false),kk=30/s.box;ctx.drawImage(s,-s.width*kk/2,-s.height*kk/2-4,s.width*kk,s.height*kk)}}
  ctx.globalAlpha=1;return true;
}
/* Word tiles: a gap question's answers are the words themselves (no object), each a glowing plate to shoot.
   Its hit box is as wide as the plate (o.rw, set in buildObjs) and as tall as BASER.pod. */
const TILEFONT='700 34px "Exo 2",sans-serif';
function tileW(o){ctx.save();ctx.font=TILEFONT;const w=ctx.measureText(o.label).width;ctx.restore();return Math.max(2*BASER.pod,w+56)}
function frameTile(o){ // the painted frame for a word tile, baked once per tile (9-slice: corners kept, edges stretched)
  const src=PLAYART.frames[(o.tf||0)%PLAYART.frames.length],p=pic(src);if(!p.ok)return null;
  const tw=o.rw?o.rw*2:tileW(o),s=HQ()?1.5:1,key=src+s+'/'+Math.round(tw);if(o.tcv&&o.tcv.key===key)return o.tcv;
  const w=Math.round(tw*s),h=Math.round(72*s),img=p.img,iw=img.naturalWidth,ih=img.naturalHeight,m=FRAMECUT[src]||28,d=Math.round(m*h/ih);
  const c=document.createElement('canvas');c.width=w;c.height=h;c.key=key;const x=c.getContext('2d');
  const sx=[0,m,iw-m,iw],sy=[0,m,ih-m,ih],dx=[0,d,w-d,w],dy=[0,d,h-d,h];
  for(let i=0;i<3;i++)for(let j=0;j<3;j++)x.drawImage(img,sx[i],sy[j],sx[i+1]-sx[i],sy[j+1]-sy[j],dx[i],dy[j],dx[i+1]-dx[i],dy[j+1]-dy[j]);
  return o.tcv=c;
}
/* Look-alike words (2026-12-01, owner: nessa / essa / esse look the same at a glance): the letters every word tile
   of the question shares (longest common run, 2+ letters, any case) are drawn dull and the letters that differ bright,
   in the tile's own colour, so the difference jumps out. A word that is only the shared part (um next to uma) and
   questions with nothing shared stay plain white. o.seg = [before, shared, after] of o.label. */
const TILEHI=['#6ff8ff','#ffd54a','#ff86dc','#9dffb8'],TILEROOT='#9a93c4'; // per frame colour (cyan, gold, pink, grey)
function commonRun(ws){
  const a=ws[0];for(let n=a.length;n>=2;n--)for(let i=0;i+n<=a.length;i++){const r=a.slice(i,i+n);if(ws.every(w=>w.includes(r)))return r}
  return '';
}
function markRoots(objs){
  const tiles=objs.filter(o=>o.kind==='pod'&&o.label);for(const o of tiles)o.seg=null;
  if(tiles.length<2)return;
  const r=commonRun(tiles.map(o=>o.label.toLowerCase()));if(!r)return;
  for(const o of tiles){const i=o.label.toLowerCase().indexOf(r);
    if(o.label.length>r.length)o.seg=[o.label.slice(0,i),o.label.slice(i,i+r.length),o.label.slice(i+r.length)]}
}
function tileText(o,a,fl){ // the word, centred at (0,2): plain, or dull shared part + bright differing letters
  ctx.globalAlpha=a;ctx.font=TILEFONT;ctx.textBaseline='middle';ctx.lineWidth=5;ctx.strokeStyle='rgba(10,6,30,.8)';
  if(fl||!o.seg){ctx.textAlign='center';ctx.strokeText(o.label,0,2);ctx.fillStyle=fl?'#140f33':'#fff';ctx.fillText(o.label,0,2);ctx.globalAlpha=1;return}
  const hi=TILEHI[(o.tf||0)%TILEHI.length],ws=o.seg.map(t=>ctx.measureText(t).width);let x=-(ws[0]+ws[1]+ws[2])/2;
  ctx.textAlign='left';
  o.seg.forEach((t,i)=>{if(t){ctx.strokeText(t,x,2);ctx.fillStyle=i===1?TILEROOT:hi;ctx.fillText(t,x,2)}x+=ws[i]});
  ctx.globalAlpha=1;
}
function drawTile(o,a,fl){
  const f=frameTile(o);
  if(f){const w=f.width/(HQ()?1.5:1),h=f.height/(HQ()?1.5:1);ctx.globalAlpha=a;ctx.drawImage(f,-w/2,-h/2,w,h);ctx.globalAlpha=1;
    if(fl){ctx.beginPath();ctx.roundRect?ctx.roundRect(-w/2+8,-h/2+8,w-16,h-16,10):ctx.rect(-w/2+8,-h/2+8,w-16,h-16);fillA('#ffffff',0.75*a)}
    tileText(o,a,fl);return}
  const w=o.rw?o.rw*2:tileW(o),h=62,x=-w/2,y=-h/2; // fallback until the frames load
  ctx.beginPath();ctx.roundRect?ctx.roundRect(x,y,w,h,16):ctx.rect(x,y,w,h);
  if(fl){fillA('#ffffff',0.85*a)}
  else{const g=ctx.createLinearGradient(0,y,0,y+h);g.addColorStop(0,'#3a2a7a');g.addColorStop(1,'#171035');ctx.globalAlpha=0.95*a;ctx.fillStyle=g;ctx.fill();ctx.globalAlpha=1}
  glow(fl?'#ffffff':'#a99bff',2.5,a);
  ctx.beginPath();ctx.moveTo(x+16,y+5);ctx.lineTo(x+w-16,y+5);glow('#3ff0ff',1.5,0.55*a); // light strip on top
  tileText(o,a,fl);
}
function drawObj(o,t){
  const a=o.dim?0.3:o.alpha;
  ctx.save();ctx.translate(o.x,o.y+Math.sin(o.bob)*3);ctx.scale(o.sc,o.sc);
  const fl=o.flash>0&&Math.floor(o.flash*12)%2,c=fl?'#fff':o.color;
  if(o.kind==='pod'){drawTile(o,a,fl);ctx.restore();return}
  if(o.kind!=='bubble'&&drawPic(o,t,a,fl)){ctx.restore();return}
  switch(o.kind){
    case 'ship':
      poly([[0,30],[12,10],[34,-2],[28,-22],[10,-12],[0,-28],[-10,-12],[-28,-22],[-34,-2],[-12,10]]);fillA(c,0.18*a);glow(c,2.5,a);
      ctx.beginPath();ctx.arc(0,2,6,0,6.28);fillA(c,0.8*a);
      ctx.beginPath();ctx.moveTo(-6,-26);ctx.lineTo(0,-36-Math.random()*6);ctx.lineTo(6,-26);glow('#ff9a3d',2,a);break;
    case 'asteroid':{
      ctx.rotate(o.ang);const v=o.verts||[1,1,1,1,1,1,1,1];ctx.beginPath();v.forEach((r,i)=>{const an=i/v.length*6.283;const R=34*r;i?ctx.lineTo(Math.cos(an)*R,Math.sin(an)*R):ctx.moveTo(Math.cos(an)*R,Math.sin(an)*R)});ctx.closePath();fillA(c,0.14*a);glow(c,2.5,a);
      ctx.beginPath();ctx.arc(-8,-6,6,0,6.28);ctx.moveTo(14,8);ctx.arc(10,8,4,0,6.28);glow(c,1.2,a*0.7);break;}
    case 'station':
      ctx.beginPath();ctx.arc(0,0,40,0,6.28);fillA(c,0.10*a);glow(c,3,a);
      ctx.beginPath();ctx.arc(0,0,13,0,6.28);fillA(c,0.35*a);glow(c,2,a);
      ctx.rotate(o.ang*0.6);ctx.beginPath();for(let i=0;i<4;i++){const an=i*1.5708;ctx.moveTo(Math.cos(an)*13,Math.sin(an)*13);ctx.lineTo(Math.cos(an)*40,Math.sin(an)*40)}glow(c,2,a*0.8);
      ctx.beginPath();for(let i=0;i<4;i++){const an=i*1.5708+0.785;ctx.rect(Math.cos(an)*30-4,Math.sin(an)*30-4,8,8)}fillA(c,0.8*a);break;
    case 'base':{ // landing base: dome on a platform with legs and landing lights (not the round station)
      ctx.beginPath();ctx.arc(0,-2,24,Math.PI,0);ctx.closePath();fillA(c,0.16*a);glow(c,2.5,a);
      ctx.beginPath();ctx.arc(0,-2,14,Math.PI,0);glow(c,1,a*0.5);
      ctx.beginPath();ctx.rect(-44,-2,88,12);fillA(c,0.22*a);glow(c,2.2,a);
      ctx.beginPath();ctx.moveTo(-34,10);ctx.lineTo(-42,28);ctx.moveTo(34,10);ctx.lineTo(42,28);ctx.moveTo(-48,28);ctx.lineTo(-36,28);ctx.moveTo(36,28);ctx.lineTo(48,28);glow(c,1.8,a*0.9);
      const bl=0.5+0.5*Math.sin(t*4);ctx.beginPath();ctx.arc(-38,4,3,0,6.28);ctx.arc(38,4,3,0,6.28);fillA('#ffd93d',(0.4+0.6*bl)*a);
      ctx.beginPath();ctx.moveTo(0,-26);ctx.lineTo(0,-38);glow(c,1.5,a);ctx.beginPath();ctx.arc(0,-40,3,0,6.28);fillA(c,a);break;}
    case 'box':case 'container':{
      const w=o.kind==='box'?28:42,h=o.kind==='box'?28:20;
      ctx.beginPath();ctx.rect(-w,-h,w*2,h*2);fillA(c,0.14*a);glow(c,2.5,a);
      ctx.beginPath();if(o.kind==='box'){ctx.moveTo(-w,-h);ctx.lineTo(-w+8,-h+8);ctx.moveTo(w,-h);ctx.lineTo(w-8,-h+8);ctx.moveTo(-w,h);ctx.lineTo(-w+8,h-8);ctx.moveTo(w,h);ctx.lineTo(w-8,h-8)}else{for(let x=-w+10;x<w;x+=10){ctx.moveTo(x,-h);ctx.lineTo(x,-h+6);ctx.moveTo(x,h);ctx.lineTo(x,h-6)}}
      glow(c,1.2,a*0.7);
      if(o.cargo==='crystal'){poly([[0,-14],[9,0],[0,14],[-9,0]]);fillA('#9ff7ff',0.85*a);glow('#e8ffff',1.5,a)}
      else if(o.cargo==='fuel'){ctx.beginPath();ctx.moveTo(0,-14);ctx.quadraticCurveTo(11,2,0,12);ctx.quadraticCurveTo(-11,2,0,-14);fillA('#ffb13d',0.9*a);glow('#ffe0a0',1.5,a)}
      break;}
    case 'sat':
      ctx.rotate(Math.sin(o.ang)*0.3);ctx.beginPath();ctx.rect(-10,-12,20,24);fillA(c,0.3*a);glow(c,2.2,a);
      ctx.beginPath();ctx.rect(-40,-8,26,16);ctx.rect(14,-8,26,16);fillA(c,0.12*a);glow(c,1.8,a);
      ctx.beginPath();ctx.moveTo(-27,-8);ctx.lineTo(-27,8);ctx.moveTo(27,-8);ctx.lineTo(27,8);ctx.moveTo(-14,0);ctx.lineTo(-10,0);ctx.moveTo(10,0);ctx.lineTo(14,0);ctx.moveTo(0,-12);ctx.lineTo(0,-24);glow(c,1.2,a);
      ctx.beginPath();ctx.arc(0,-26,3,0,6.28);fillA(c,a);break;
    case 'ring':
      ctx.beginPath();ctx.arc(0,0,38,0,6.28);glow(c,7,a);ctx.beginPath();ctx.arc(0,0,28+Math.sin(t*4)*2,0,6.28);glow(c,1.2,a*0.6);
      ctx.rotate(o.ang*2);ctx.beginPath();for(let i=0;i<6;i++){const an=i*1.047;ctx.moveTo(Math.cos(an)*44,Math.sin(an)*44);ctx.lineTo(Math.cos(an)*48,Math.sin(an)*48)}glow(c,2,a);break;
    case 'portal':
      ctx.beginPath();ctx.arc(0,0,40,0,6.28);fillA(c,0.10*a);
      ctx.rotate(o.ang*2.5);ctx.setLineDash([14,10]);ctx.beginPath();ctx.arc(0,0,40,0,6.28);glow(c,3,a);ctx.rotate(-o.ang*5);ctx.beginPath();ctx.arc(0,0,27,0,6.28);glow(c,2,a*0.8);ctx.setLineDash([]);
      ctx.beginPath();for(let i=0;i<3;i++){const an=i*2.09;ctx.moveTo(0,0);ctx.quadraticCurveTo(Math.cos(an+0.8)*20,Math.sin(an+0.8)*20,Math.cos(an)*26,Math.sin(an)*26)}glow(c,1.5,a*0.7);break;
    case 'nebula':
      for(let i=0;i<5;i++){const an=i*1.256+o.ang*0.3;ctx.beginPath();ctx.arc(Math.cos(an)*18,Math.sin(an)*14,26+i*2,0,6.28);fillA(c,0.13*a)}
      ctx.beginPath();ctx.ellipse(0,0,50,40,0,0,6.28);ctx.setLineDash([4,8]);glow(c,1.5,a*0.8);ctx.setLineDash([]);break;
    case 'planet':
      ctx.beginPath();ctx.arc(0,0,40,0,6.28);fillA(c,0.28*a);glow(c,2.5,a);
      ctx.beginPath();ctx.arc(-10,-8,40,-0.2,1.9);glow(c,1,a*0.5);
      ctx.beginPath();ctx.ellipse(0,0,62,14,-0.3,0,6.28);glow(c,2,a*0.9);break;
    case 'anomaly':{
      ctx.rotate(o.ang);const p=1+Math.sin(t*5)*0.08;ctx.scale(p,p);
      poly([[0,-32],[28,0],[0,32],[-28,0]]);fillA('#b48cff',0.18*a);glow('#d7b8ff',2.5,a);
      ctx.beginPath();ctx.moveTo(0,-32);ctx.lineTo(0,32);ctx.moveTo(-28,0);ctx.lineTo(28,0);glow('#d7b8ff',1,a*0.6);
      ctx.rotate(-o.ang);ctx.fillStyle='#fff';ctx.globalAlpha=a;ctx.font='800 26px Orbitron,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText('?',0,1);ctx.globalAlpha=1;break;}
    case 'orb':{
      const p=1+Math.sin(t*6+o.bob)*0.15;ctx.beginPath();ctx.arc(0,0,13*p,0,6.28);fillA(c,0.55*a);glow('#e6fff0',2,a);
      ctx.beginPath();ctx.arc(0,0,20*p,0,6.28);glow(c,1,a*0.4);break;}
    case 'bubble':{
      const p=1+Math.sin(t*2+o.ph)*0.03;ctx.scale(p,p);
      ctx.beginPath();ctx.arc(0,0,42,0,6.28);fillA(c,(o.cname?0.5:0.10)*a);glow(c,2.2,a); // K2: a colour bubble is filled
      ctx.beginPath();ctx.arc(0,0,30,3.7,4.9);glow('#ffffff',2,a*0.5);
      ctx.globalAlpha=a;ctx.drawImage(emojiSprite(o.icon),-30,-27,60,60);ctx.globalAlpha=1;break;}
    case 'pod':
      poly([[-34,-20],[-20,-34],[20,-34],[34,-20],[34,20],[20,34],[-20,34],[-34,20]]);fillA(c,0.12*a);glow(c,2.5,a);
      ctx.beginPath();ctx.moveTo(-34,0);ctx.lineTo(-24,0);ctx.moveTo(34,0);ctx.lineTo(24,0);ctx.moveTo(0,-34);ctx.lineTo(0,-24);ctx.moveTo(0,34);ctx.lineTo(0,24);glow(c,1.5,a*0.7);
      ctx.beginPath();ctx.arc(0,0,10,0,6.28);fillA('#ff3fd2',0.6*a);break;
  }
  ctx.restore();
}
const EMOJI={};
function emojiSprite(ic){ // each emoji is drawn once into a small canvas, then reused (cheap on slow PCs)
  if(EMOJI[ic])return EMOJI[ic];
  const c=document.createElement('canvas');c.width=c.height=96;const x=c.getContext('2d');
  x.font='72px "Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText(ic,48,54);
  return EMOJI[ic]=c;
}
function drawLabel(o,px){
  ctx.save();ctx.font='700 '+(px||30)+'px "Exo 2",sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
  const w=ctx.measureText(o.label).width+28,y=o.y+Math.sin(o.bob)*3+o.r+30;
  ctx.globalAlpha=o.dim?0.35:1;ctx.fillStyle='rgba(8,6,26,.9)';ctx.strokeStyle=o.dim?'#444':'#6a64ff';ctx.lineWidth=2;
  ctx.beginPath();ctx.roundRect?ctx.roundRect(o.x-w/2,y-22,w,44,8):ctx.rect(o.x-w/2,y-22,w,44);ctx.fill();ctx.stroke();
  ctx.fillStyle='#fff';ctx.fillText(o.label,o.x,y+1);ctx.restore();
}
function drawPlayer(t){
  const P=G.player;ctx.save();ctx.translate(P.x,P.y);ctx.rotate((P.tilt||0)*0.12);
  const fl=14+Math.random()*10;
  ctx.beginPath();ctx.moveTo(-8,18);ctx.lineTo(0,18+fl);ctx.lineTo(8,18);glow('#ff3fd2',3);
  const sp=pic(PLAYART.player);
  if(sp.ok){const s=sprite(sp,null,false),k=64/s.box;ctx.drawImage(s,-s.width*k/2,-s.height*k/2-4,s.width*k,s.height*k);ctx.restore();return} // the trail's painted ship
  poly([[0,-30],[9,-8],[26,10],[26,20],[8,14],[0,20],[-8,14],[-26,20],[-26,10],[-9,-8]]);fillA('#3ff0ff',0.18);glow('#3ff0ff',2.6);
  ctx.beginPath();ctx.moveTo(0,-18);ctx.lineTo(4,-4);ctx.lineTo(-4,-4);ctx.closePath();fillA('#fff',0.9);
  ctx.restore();
}
let lastT=0;
let SIMX=1; // tests only (window.__estelar.simSpeed): game steps per frame, so a run's game time passes faster; always 1 in play
function render(dt,t){
  ctx.setTransform(K,0,0,K,0,0);
  const sh=G.shake>0?G.shake*14:0;
  if(sh)ctx.translate((rnd()-0.5)*sh,(rnd()-0.5)*sh);
  bakeBg(); // no-op unless the backdrop's pictures or the quality changed
  ctx.drawImage(bgCanvas,-20,-20,W+40,H+40);
  // stars (forward motion)
  G.warp=Math.max(1,G.warp-dt*1.5);
  const base=(G.state==='play'?60:25)*ST.gs*G.warp;
  for(const s of stars){s.y+=base*s.s*dt;if(s.y>H){s.y-=H;s.x=rnd()*W}
    ctx.globalAlpha=0.35+s.l*0.25;ctx.fillStyle=s.l===2?'#bff':'#fff';
    const len=G.warp>1.05&&s.l>0?s.s*G.warp*4:s.s;ctx.fillRect(s.x,s.y,s.l===2?2:1.4,len)}
  ctx.globalAlpha=1;
  if(G.state!=='menu'&&G.q){
    const q=G.q;
    if(q.scene.zones){
      ctx.save();ctx.font='700 16px Orbitron,sans-serif';ctx.textBaseline='middle';
      (q.scene.zl||[['la','LÁ · aquele'],['ai','AÍ · esse'],['aqui','AQUI · este']]).forEach(([z,lab])=>{
        const y=ZY[z];ctx.strokeStyle='rgba(120,110,255,.18)';ctx.setLineDash([6,10]);ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(110,y+62*ZSC[z]);ctx.lineTo(1260,y+62*ZSC[z]);ctx.stroke();
        ctx.setLineDash([]);ctx.fillStyle='rgba(160,150,255,.55)';ctx.fillText(lab,14,y)});
      ctx.restore();
    }
    // tethers
    for(const o of G.objs)if(o.kind==='orb'&&o.parent&&!o.dead&&!o.done){ctx.beginPath();ctx.moveTo(o.parent.x+o.parent.r*0.8,o.parent.y);ctx.lineTo(o.x,o.y);ctx.strokeStyle='rgba(125,255,176,.35)';ctx.lineWidth=1.5;ctx.stroke()}
    for(const o of G.objs)if(!o.dead&&!o.done)drawObj(o,t);
    if(q.scn==='owners')for(const o of G.objs)if(!o.dead&&!o.done&&o.label)drawLabel(o,22); // name tags (en his / her)
    // retry markers
    if(UP()&&q.type==='comp'){ // upright: rounded rings (a circle as wide as a tile would cover the others)
      const ring=(o,col,dash)=>{ctx.beginPath();const w=o.rw*2+20,h=UPT.h+20;ctx.roundRect?ctx.roundRect(o.x-w/2,o.y-h/2,w,h,18):ctx.rect(o.x-w/2,o.y-h/2,w,h);if(dash)ctx.setLineDash([10,8]);glow(col,3);ctx.setLineDash([])};
      if(G.sel&&!G.sel.dead&&!G.sel.done&&!G.sel.dim&&(G.phase==='active'||G.phase==='retry'))ring(G.sel,'#ffd23f',true);
      if(G.phase==='retry')for(const o of G.objs)if(o.isT&&!o.done&&!o.dead){ring(o,'#4dff9a',false);
        ctx.fillStyle='#4dff9a';ctx.font='800 26px Orbitron,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText('▶',o.x-o.rw-34+Math.sin(t*6)*4,o.y)}
    }
    else if(G.phase==='retry'){for(const o of G.objs)if(o.isT&&!o.done&&!o.dead&&(q.scene.act==='shoot'?o.kind!=='orb':o.touch)){
      const p=1+Math.sin(t*8)*0.1;ctx.beginPath();ctx.arc(o.x,o.y,((o.rw||o.r)+14)*p,0,6.28);glow('#4dff9a',2.5);
      ctx.fillStyle='#4dff9a';ctx.font='800 22px Orbitron,sans-serif';ctx.textAlign='center';ctx.fillText('▼',o.x,o.y-o.r-26+Math.sin(t*6)*4)}}
  }
  // bullets
  ctx.globalCompositeOperation='lighter';
  for(const b of G.bullets){const ux=b.dx||0,uy=b.dy||-1;ctx.beginPath();ctx.moveTo(b.x,b.y);ctx.lineTo(b.x-ux*22,b.y-uy*22);glow(sess&&sess.gold?'#ffd23f':'#ff3fd2',sess&&sess.gold?9:3)}
  for(const p of G.parts){const a=clamp(p.life/p.max,0,1);if(p.ring){ctx.beginPath();ctx.arc(p.x,p.y,p.r*(1.8-a),0,6.28);glow(p.col,3*a+0.5,a)}else{ctx.globalAlpha=a;ctx.fillStyle=p.col;ctx.fillRect(p.x-p.sz/2,p.y-p.sz/2,p.sz,p.sz)}}
  ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';
  if(G.state==='play'&&TP.id!=null&&TP.cx!=null){ctx.beginPath();ctx.arc(TP.cx,TP.cy,26,0,6.28);glow('#3ff0ff',2,0.55);ctx.beginPath();ctx.arc(TP.cx,TP.cy,6,0,6.28);fillA('#3ff0ff',0.5)}
  if(sess&&sess.gold&&G.state==='play'){ctx.beginPath();ctx.arc(G.player.x,G.player.y,46+Math.sin(t*5)*4,0,6.28);glow('#ffd23f',4)} // charged (CH)
  if(G.state==='play'||G.state==='paused')drawPlayer(t);
  for(const p of G.pops){ctx.globalAlpha=clamp(p.life,0,1);ctx.fillStyle=p.col;ctx.font='800 24px Orbitron,sans-serif';ctx.textAlign='center';ctx.fillText(p.txt,p.x,p.y)}
  ctx.globalAlpha=1;
}
// During the first minutes of play, a device that stays slow switches to light graphics once, for this session only
// (fxAuto, state.js): nothing is saved, so the next visit starts on the player's own choice again (B3, AUDIT_2026-12-02).
// Off under browser automation (navigator.webdriver): a busy test machine must not change a test's graphics.
const PERF_WINDOWS=30,PERF={n:0,sum:0,windows:0,off:!!navigator.webdriver};
function perfCheck(raw){
  if(PERF.off||PERF.windows>=PERF_WINDOWS||G.state!=='play'||!HQ()||raw>0.25)return;
  PERF.n++;PERF.sum+=raw;
  if(PERF.n>=90){const avg=PERF.sum/PERF.n;PERF.n=0;PERF.sum=0;PERF.windows++;
    if(avg>0.028){fxAuto=true;fit();toast(PERF_MSG)}}
}
const PERF_MSG='Gráficos leves ativados nesta sessão para o jogo ficar mais suave (Configurações → Gráficos para escolher).';
function loop(ts){
  const raw=(ts-lastT)/1000;perfCheck(raw);
  const dt=Math.min(0.05,raw||0.016);lastT=ts;
  pollPad(dt);
  for(let i=0;i<SIMX&&G.state==='play';i++)update(dt);
  render(dt,ts/1000);
  requestAnimationFrame(loop);
}

/* Estelar — Nave (the player's ship): rooms, spots and things to place. Pure data, read by js/nave.js.
   Room: box = [x0,y0,x1,y1] in the 1448 × 1086 ship picture (art/ship/inside.webp); spots = [x %, y %] inside the box.
   open: false = "coming later". Never rename a room or thing id, or reorder a room's spots: they are saved (js/nave-save.js).
   Thing: svg = drawing seen from above, 100 × 100 (no words, no learning: looks only). → window.ESTELAR_NAVE */
(function(){
'use strict';
const ROOMS=[
 {id:'garden',name:'Garden',open:true,box:[580,165,862,458],spots:[[20,24],[50,30],[80,24],[20,74],[50,68],[80,74]]},
 {id:'bedroom',name:'Bedroom',open:true,box:[885,570,1143,702],spots:[[17,28],[50,28],[83,28],[33,72],[67,72]]},
 {id:'free1',name:'Free room',open:true,box:[295,568,555,702],spots:[[17,28],[50,28],[83,28],[33,72],[67,72]]},
 {id:'bridge',name:'Bridge',box:[1165,215,1370,820]},
 {id:'weapons',name:'Weapons',box:[580,570,862,870]},
 {id:'engine',name:'Engine',box:[130,200,275,830]},
 {id:'cargo',name:'Cargo',box:[298,730,433,870]},
 {id:'shields',name:'Shields',box:[295,165,555,300]},
 {id:'life',name:'Life support',box:[295,320,555,458]},
 {id:'medical',name:'Medical',box:[885,165,1143,300]},
 {id:'kitchen',name:'Kitchen',box:[885,320,1143,458]},
 {id:'free2',name:'Free room',box:[885,730,1143,870]},
 {id:'airlock',name:'Airlock',box:[455,730,556,870]}
];
const L='stroke="#2a1f4d" stroke-width="3" stroke-linejoin="round"';
const leaf=(a,c)=>`<ellipse cx="50" cy="26" rx="11" ry="22" fill="${c}" ${L} transform="rotate(${a} 50 50)"/>`;
const THINGS=[
 {id:'plant',name:'Plant',svg:`<circle cx="50" cy="50" r="22" fill="#b5653f" ${L}/>`+[0,72,144,216,288].map(a=>leaf(a,'#4fb36b')).join('')+[36,108,180,252,324].map(a=>`<g transform="translate(17 17) scale(.66)">${leaf(a,'#7ad98f')}</g>`).join('')},
 {id:'flower',name:'Flowers',svg:`<rect x="10" y="26" width="80" height="48" rx="10" fill="#8a5a3c" ${L}/><rect x="17" y="33" width="66" height="34" rx="6" fill="#4b3326"/>`+[[30,50,'#ff8fc7'],[52,43,'#ffe07a'],[70,56,'#b79bff']].map(([x,y,c])=>[0,72,144,216,288].map(a=>`<circle cx="${x}" cy="${y-9}" r="7" fill="${c}" transform="rotate(${a} ${x} ${y})"/>`).join('')+`<circle cx="${x}" cy="${y}" r="5" fill="#fff6d0"/>`).join('')},
 {id:'tree',name:'Small tree',svg:`<circle cx="50" cy="50" r="42" fill="#2f7d52" ${L}/><circle cx="40" cy="40" r="25" fill="#48a56a"/><circle cx="62" cy="58" r="20" fill="#3b9160"/><circle cx="36" cy="34" r="11" fill="#79cf8e"/>`+[[66,36],[34,66],[70,66]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="6" fill="#ff8a4d" ${L}/>`).join('')},
 {id:'bed',name:'Bed',svg:`<rect x="20" y="6" width="60" height="88" rx="10" fill="#6b4fa8" ${L}/><rect x="26" y="12" width="48" height="76" rx="8" fill="#efe9ff"/><rect x="32" y="16" width="36" height="20" rx="8" fill="#fff" ${L}/><path d="M26 46h48v34q0 8-8 8H34q-8 0-8-8z" fill="#5fb8e8" ${L}/><path d="M26 46h48v10H26z" fill="#9ddcff"/>`},
 {id:'sofa',name:'Sofa',svg:`<rect x="6" y="22" width="88" height="58" rx="14" fill="#8f5fd0" ${L}/><rect x="20" y="40" width="29" height="34" rx="7" fill="#b48cf0" ${L}/><rect x="51" y="40" width="29" height="34" rx="7" fill="#b48cf0" ${L}/><rect x="14" y="26" width="72" height="10" rx="5" fill="#a678e6"/>`},
 {id:'table',name:'Table',svg:`<circle cx="50" cy="50" r="36" fill="#c98b55" ${L}/><circle cx="50" cy="50" r="28" fill="#dda56d"/><circle cx="40" cy="44" r="9" fill="#fff" ${L}/><circle cx="40" cy="44" r="5" fill="#6b3f25"/><rect x="52" y="50" width="18" height="13" rx="2" fill="#6fd3ff" ${L} transform="rotate(14 60 56)"/>`},
 {id:'lamp',name:'Lamp',svg:`<circle cx="50" cy="50" r="46" fill="#ffe28a" opacity=".28"/><circle cx="50" cy="50" r="32" fill="#ffe28a" opacity=".4"/><circle cx="50" cy="50" r="21" fill="#ffd45c" ${L}/><circle cx="50" cy="50" r="11" fill="#fffbe6"/>`},
 {id:'rug',name:'Rug',svg:`<rect x="4" y="18" width="92" height="64" rx="8" fill="#d0567f" ${L}/><rect x="13" y="27" width="74" height="46" rx="5" fill="none" stroke="#ffd45c" stroke-width="4"/><path d="M50 32l20 18-20 18-20-18z" fill="#ffd45c"/><path d="M50 41l10 9-10 9-10-9z" fill="#7a2c50"/>`},
 {id:'crate',name:'Crate',svg:`<rect x="16" y="16" width="68" height="68" rx="8" fill="#e0902f" ${L}/><rect x="26" y="26" width="48" height="48" rx="4" fill="#f5b25a"/><path d="M28 28l44 44M72 28L28 72" stroke="#b86c1c" stroke-width="7"/>`},
 {id:'shelf',name:'Bookshelf',svg:`<rect x="6" y="30" width="88" height="40" rx="5" fill="#7a4d34" ${L}/>`+['#ff6b6b','#63e6ff','#ffd45c','#7ad98f','#b79bff','#ff9d5c','#6fa8ff'].map((c,i)=>`<rect x="${12+i*11}" y="36" width="9" height="28" rx="2" fill="${c}"/>`).join('')},
 {id:'screen',name:'Computer',svg:`<rect x="10" y="34" width="80" height="46" rx="8" fill="#4a4278" ${L}/><path d="M18 22h64l-6 22H24z" fill="#37e0ff" ${L}/><path d="M28 28h30M28 35h20" stroke="#dffaff" stroke-width="3"/><rect x="28" y="54" width="44" height="18" rx="4" fill="#8a80c8"/><path d="M33 60h34M33 66h34" stroke="#4a4278" stroke-width="3" stroke-dasharray="5 3"/>`},
 {id:'tank',name:'Fish tank',svg:`<rect x="6" y="22" width="88" height="56" rx="10" fill="#d9e2f5" ${L}/><rect x="13" y="29" width="74" height="42" rx="6" fill="#2f9fd6"/><path d="M28 46q10-10 20 0q-10 10-20 0zM28 46l-8-6v12z" fill="#ff9d3c"/><path d="M58 59q8-8 16 0q-8 8-16 0zM74 59l7-5v10z" fill="#ffe14d"/><circle cx="72" cy="37" r="3" fill="#bfeaff"/><circle cx="24" cy="63" r="3" fill="#bfeaff"/>`}
];
window.ESTELAR_NAVE={W:1448,H:1086,ROOMS,THINGS};
})();

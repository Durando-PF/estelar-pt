/* Estelar — Nave (the player's ship): rooms, doors and things to place. Pure data, read by js/nave.js (and the welcome in index.html).
   Room: box = [x0,y0,x1,y1] in the 1448 × 1086 ship picture (art/ship/inside.webp). Rooms with open:true can be decorated: things stand anywhere in them.
   floor = its colour (seen through an open door), stand = where the crew member stands (feet).
   shape = corners inside the box, for rooms with slanted walls (only that part can be tapped).
   open: false = "coming later". Never rename a room or thing id: they are saved (js/nave-save.js).
   Thing: size = how wide in ship-picture units, flat = lies under the others, svg = drawing seen from above, 100 × 100 (no words, no learning: looks only). → window.ESTELAR_NAVE */
(function(){
'use strict';
const ROOMS=[
 {id:'garden',floor:'#629c6c',stand:[721,330],name:'Garden',open:true,box:[580,165,862,458]},
 {id:'bedroom',floor:'#7d5aa6',stand:[1015,660],name:'Bedroom',open:true,box:[885,570,1143,702]},
 {id:'free1',floor:'#5486b8',stand:[425,660],name:'Free room',open:true,box:[295,568,555,702]},
 {id:'bridge',floor:'#4166ae',stand:[1240,520],name:'Bridge',shape:'0 0,22% 4%,100% 37%,100% 62%,22% 96%,0 100%',box:[1165,215,1368,820]},
 {id:'weapons',floor:'#925a77',stand:[721,740],name:'Weapons',box:[580,570,862,870]},
 {id:'engine',floor:'#6a4fa0',stand:[210,520],name:'Engine',shape:'100% 0,100% 100%,0 81%,0 23%',box:[130,170,273,865]},
 {id:'cargo',floor:'#947460',stand:[365,815],name:'Cargo',box:[298,730,433,870]},
 {id:'shields',floor:'#5b5fb0',stand:[425,265],name:'Shields',box:[295,165,555,300]},
 {id:'life',floor:'#55a0a8',stand:[425,425],name:'Life support',box:[295,320,555,458]},
 {id:'medical',floor:'#6b90bd',stand:[1015,265],name:'Medical',box:[885,165,1143,300]},
 {id:'kitchen',floor:'#a98a6c',stand:[1015,425],name:'Kitchen',box:[885,320,1143,458]},
 {id:'free2',floor:'#a98a6c',stand:[1015,815],name:'Free room',box:[885,730,1143,870]},
 {id:'airlock',floor:'#7276ad',stand:[505,815],name:'Airlock',box:[455,730,556,870]},
 {id:'hall',floor:'#edb87c',stand:[721,522],name:'Hallway',hall:true,box:[297,482,1141,545]}
];
// Doors: [room on the left / above, room on the right / below, x0, y0, x1, y1]; taller than wide = in an upright wall.
const V=(a,b,x0,x1,y0,y1)=>[a,b,x0,y0,x1,y1],DOORS=[
 V('engine','shields',273,297,213,273),V('engine','life',273,297,366,428),V('engine','hall',271,295,488,540),V('engine','free1',273,297,606,667),V('engine','cargo',273,297,758,818),
 V('shields','garden',554,583,213,273),V('life','garden',554,583,367,428),V('free1','weapons',554,583,606,667),V('cargo','airlock',431,457,754,817),V('airlock','weapons',554,583,758,818),
 V('garden','medical',857,888,213,273),V('garden','kitchen',857,888,367,428),V('weapons','bedroom',857,888,606,667),V('weapons','free2',857,888,758,818),
 V('medical','bridge',1141,1167,215,274),V('kitchen','bridge',1141,1167,367,428),V('hall','bridge',1144,1168,488,538),V('bedroom','bridge',1141,1167,609,669),V('free2','bridge',1141,1167,758,818),
 V('shields','life',455,502,302,332),V('life','hall',393,451,457,482),V('garden','hall',689,747,457,482),V('medical','kitchen',922,971,302,332),V('kitchen','hall',983,1041,457,482),
 V('hall','free1',393,451,545,580),V('hall','weapons',689,747,545,580),V('hall','bedroom',983,1041,545,580),V('free1','cargo',350,403,702,733),V('free1','airlock',476,529,702,733),V('bedroom','free2',926,977,702,733)
];
const L='stroke="#2a1f4d" stroke-width="3" stroke-linejoin="round"';
const leaf=(a,c)=>`<ellipse cx="50" cy="26" rx="11" ry="22" fill="${c}" ${L} transform="rotate(${a} 50 50)"/>`;
const THINGS=[
 {id:'plant',size:46,name:'Plant',svg:`<circle cx="50" cy="50" r="22" fill="#b5653f" ${L}/>`+[0,72,144,216,288].map(a=>leaf(a,'#4fb36b')).join('')+[36,108,180,252,324].map(a=>`<g transform="translate(17 17) scale(.66)">${leaf(a,'#7ad98f')}</g>`).join('')},
 {id:'flower',size:50,name:'Flowers',svg:`<rect x="10" y="26" width="80" height="48" rx="10" fill="#8a5a3c" ${L}/><rect x="17" y="33" width="66" height="34" rx="6" fill="#4b3326"/>`+[[30,50,'#ff8fc7'],[52,43,'#ffe07a'],[70,56,'#b79bff']].map(([x,y,c])=>[0,72,144,216,288].map(a=>`<circle cx="${x}" cy="${y-9}" r="7" fill="${c}" transform="rotate(${a} ${x} ${y})"/>`).join('')+`<circle cx="${x}" cy="${y}" r="5" fill="#fff6d0"/>`).join('')},
 {id:'tree',size:64,name:'Small tree',svg:`<circle cx="50" cy="50" r="42" fill="#2f7d52" ${L}/><circle cx="40" cy="40" r="25" fill="#48a56a"/><circle cx="62" cy="58" r="20" fill="#3b9160"/><circle cx="36" cy="34" r="11" fill="#79cf8e"/>`+[[66,36],[34,66],[70,66]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="6" fill="#ff8a4d" ${L}/>`).join('')},
 {id:'bed',size:66,name:'Bed',svg:`<rect x="20" y="6" width="60" height="88" rx="10" fill="#6b4fa8" ${L}/><rect x="26" y="12" width="48" height="76" rx="8" fill="#efe9ff"/><rect x="32" y="16" width="36" height="20" rx="8" fill="#fff" ${L}/><path d="M26 46h48v34q0 8-8 8H34q-8 0-8-8z" fill="#5fb8e8" ${L}/><path d="M26 46h48v10H26z" fill="#9ddcff"/>`},
 {id:'sofa',size:66,name:'Sofa',svg:`<rect x="6" y="22" width="88" height="58" rx="14" fill="#8f5fd0" ${L}/><rect x="20" y="40" width="29" height="34" rx="7" fill="#b48cf0" ${L}/><rect x="51" y="40" width="29" height="34" rx="7" fill="#b48cf0" ${L}/><rect x="14" y="26" width="72" height="10" rx="5" fill="#a678e6"/>`},
 {id:'table',size:56,name:'Table',svg:`<circle cx="50" cy="50" r="36" fill="#c98b55" ${L}/><circle cx="50" cy="50" r="28" fill="#dda56d"/><circle cx="40" cy="44" r="9" fill="#fff" ${L}/><circle cx="40" cy="44" r="5" fill="#6b3f25"/><rect x="52" y="50" width="18" height="13" rx="2" fill="#6fd3ff" ${L} transform="rotate(14 60 56)"/>`},
 {id:'lamp',size:42,name:'Lamp',svg:`<circle cx="50" cy="50" r="46" fill="#ffe28a" opacity=".28"/><circle cx="50" cy="50" r="32" fill="#ffe28a" opacity=".4"/><circle cx="50" cy="50" r="21" fill="#ffd45c" ${L}/><circle cx="50" cy="50" r="11" fill="#fffbe6"/>`},
 {id:'rug',size:78,flat:true,name:'Rug',svg:`<rect x="4" y="18" width="92" height="64" rx="8" fill="#d0567f" ${L}/><rect x="13" y="27" width="74" height="46" rx="5" fill="none" stroke="#ffd45c" stroke-width="4"/><path d="M50 32l20 18-20 18-20-18z" fill="#ffd45c"/><path d="M50 41l10 9-10 9-10-9z" fill="#7a2c50"/>`},
 {id:'crate',size:46,name:'Crate',svg:`<rect x="16" y="16" width="68" height="68" rx="8" fill="#e0902f" ${L}/><rect x="26" y="26" width="48" height="48" rx="4" fill="#f5b25a"/><path d="M28 28l44 44M72 28L28 72" stroke="#b86c1c" stroke-width="7"/>`},
 {id:'shelf',size:62,name:'Bookshelf',svg:`<rect x="6" y="30" width="88" height="40" rx="5" fill="#7a4d34" ${L}/>`+['#ff6b6b','#63e6ff','#ffd45c','#7ad98f','#b79bff','#ff9d5c','#6fa8ff'].map((c,i)=>`<rect x="${12+i*11}" y="36" width="9" height="28" rx="2" fill="${c}"/>`).join('')},
 {id:'screen',size:50,name:'Computer',svg:`<rect x="10" y="34" width="80" height="46" rx="8" fill="#4a4278" ${L}/><path d="M18 22h64l-6 22H24z" fill="#37e0ff" ${L}/><path d="M28 28h30M28 35h20" stroke="#dffaff" stroke-width="3"/><rect x="28" y="54" width="44" height="18" rx="4" fill="#8a80c8"/><path d="M33 60h34M33 66h34" stroke="#4a4278" stroke-width="3" stroke-dasharray="5 3"/>`},
 {id:'tank',size:62,name:'Fish tank',svg:`<rect x="6" y="22" width="88" height="56" rx="10" fill="#d9e2f5" ${L}/><rect x="13" y="29" width="74" height="42" rx="6" fill="#2f9fd6"/><path d="M28 46q10-10 20 0q-10 10-20 0zM28 46l-8-6v12z" fill="#ff9d3c"/><path d="M58 59q8-8 16 0q-8 8-16 0zM74 59l7-5v10z" fill="#ffe14d"/><circle cx="72" cy="37" r="3" fill="#bfeaff"/><circle cx="24" cy="63" r="3" fill="#bfeaff"/>`}
];
// Crew: paper dolls (tools/crew_doll.py): a suit (a walking body) with a head on it → art/ship/crew/<suit>-<head>.webp
// 12 walking frames. Heads with turn:1 have all 4 views; the others show their front every way until the owner's
// turnaround pictures come (../ship-plan/crew-walk-prompt.md). Head and suit ids are saved (js/nave-save.js): never rename.
const HEADS=['patrick','beto','davi','lia','ken','ayo','rafa','mei','omar','zuri'].map(id=>({id,turn:['patrick','beto','lia','ken','ayo'].includes(id)}));
const SUITS=['purple','teal'];
// the crew at the start: the commander and two more (more join later). Name and head can be changed (saved); room = where
// they start (where they are is not saved). ids are saved: never rename.
const CREW=[
 {id:'leo',name:'Patrick',head:'patrick',suit:'purple',room:'hall',boss:true},
 {id:'davi',name:'Davi',head:'davi',suit:'teal',room:'garden'},
 {id:'lia',name:'Lia',head:'lia',suit:'teal',room:'bedroom'}
];
const doll=(suit,head)=>`art/ship/crew/${suit}-${head}.webp`;
const dress=c=>{c.art=doll(c.suit,c.head);c.frames=12;return c}; // the picture for a crew member's look
CREW.forEach(dress);
window.ESTELAR_NAVE={W:1448,H:1086,ROOMS,DOORS,THINGS,CREW,HEADS,SUITS,dress,doll};
})();

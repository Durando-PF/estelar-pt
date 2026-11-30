/* Estelar: English — the hub for direction 'en'. Pure data → window.ESTELAR_PACKS.en.hub. Same rules as content/hub.js.
   L3: only Cargo plays; the English grammar Shooter arrives in L4, the Station later. */
(function(){
'use strict';
const PLACES=[
 {id:'atirador',game:'shooter',status:'soon',icon:'🎯',name:'Shooter',rule:'Grammar: shoot the right word.',art:'ship',img:'art/hub/rocket.webp',accent:'cyan',
  soonText:'Shooter: coming soon — English grammar is on its way.'},
 {id:'carga',game:'objects',icon:'📦',name:'Cargo',rule:'Words: fly to the object they ask for.',art:'cargo',img:'art/hub/cargo.webp',accent:'gold'},
 {id:'estacao',game:null,status:'soon',icon:'🛰️',name:'Station',rule:"Follow the crew's orders.",art:'station',img:'art/hub/station.webp',
  soonText:'Station: coming soon — still being built.'}
];
const P=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};
(P.en=P.en||{}).hub={PLACES};
})();

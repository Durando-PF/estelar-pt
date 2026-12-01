/* Estelar: English — the hub for direction 'en'. Pure data → window.ESTELAR_PACKS.en.hub. Same rules as content/hub.js.
   Shooter (grammar gap sentences, L4) and Cargo play; the Station comes later. */
(function(){
'use strict';
const PLACES=[
 {id:'atirador',game:'shooter',icon:'🎯',name:'Shooter',rule:'Grammar: shoot the right word · word cargo on the side.',art:'ship',img:'art/hub/rocket.webp',accent:'cyan'},
 {id:'carga',game:'objects',side:'atirador',icon:'📦',name:'Cargo',rule:'Words: fly to the object they ask for.',art:'cargo',img:'art/hub/cargo.webp',accent:'gold'},
 {id:'estacao',game:null,status:'soon',icon:'🛰️',name:'Station',rule:"Follow the crew's orders.",art:'station',img:'art/hub/station.webp',
  soonText:'Station: coming soon — still being built.'}
];
const P=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};
(P.en=P.en||{}).hub={PLACES};
})();

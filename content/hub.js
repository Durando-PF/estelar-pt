/* Estelar: Português — the hub (home screen): one place per game.
   Pure data, read by js/hub.js and index.html as window.ESTELAR_CONTENT.hub.
   Rules:
   - Places are shown in this order (landscape: side by side in space; portrait: a list).
   - game: the `game` of the trail units it opens ('shooter' = units without a game in trail.js,
     'objects' = cargo units). Tapping the place opens the map showing only that game's units, and every
     step card and run of that game names the place (icon, name, rule).
   - status: 'soon' = not playable yet: tapping says so (soonText) and starts nothing. Omit when playable.
   - art: drawing for landscape, one of js/hub.js ART ('ship' | 'cargo' | 'station'); anything else, or none,
     draws a plain planet. Adding a place needs only a row here. */
(function(){
'use strict';
const PLACES=[
 {id:'atirador',game:'shooter',icon:'🎯',name:'Atirador',rule:'Gramática: atire na palavra certa.',art:'ship'},
 {id:'carga',game:'objects',icon:'📦',name:'Carga',rule:'Palavras: voe até o objeto que pedirem.',art:'cargo'},
 {id:'estacao',game:null,status:'soon',icon:'🛰️',name:'Estação',rule:'Siga as ordens da tripulação.',art:'station',
  soonText:'Estação: em breve — ainda em construção.'}
];
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.hub={PLACES};
})();

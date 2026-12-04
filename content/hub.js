/* Estelar: Português — the hub (home screen): one place per game.
   Pure data, read by js/hub.js and index.html as window.ESTELAR_CONTENT.hub.
   Rules:
   - Places are shown in this order (landscape: side by side in space; portrait: a list).
   - game: the `game` of the trail units it opens ('shooter' = units without a game in trail.js,
     'objects' = cargo units). Tapping the place opens the map showing only that game's units, and every
     step card and run of that game names the place (icon, name, rule).
   - status: 'soon' = not playable yet: tapping says so (soonText) and starts nothing. Omit when playable.
   - art: vector drawing, one of js/hub.js ART ('ship' | 'cargo' | 'station'); anything else, or none,
     draws a plain planet. Shown when there is no img, or the img fails to load.
   - side: '<place id>': a side game inside that place (CS, 2026-12-01: Carga lives beside the Atirador trail). Not drawn on
     the hub; still names its steps and runs; its stars count in that place.
   - img: optional picture (art/hub/…) standing on a pedestal (lit under the game Jogar starts); pedestal: false = no
     pedestal, 'lit' = always the lit one (Nave); accent: optional card colour 'cyan' | 'gold'.
     spin: true = the picture (round) turns slowly instead of bobbing.
   - url: a separate game on its own page (Estelar Vida): tapping the place goes there; no units, stars or saves here.
     badge: optional small label under its rule.
   dev:true = shown only with ?dev (js/direction.js drops the row otherwise).
   Adding a place needs only a row here. */
(function(){
'use strict';
const PLACES=[
 {id:'atirador',game:'shooter',icon:'🎯',name:'Atirador',rule:'Gramática: atire na palavra certa · cargas de palavras ao lado.',art:'ship',img:'art/hub/target.webp',pedestal:false,accent:'cyan'},
 {id:'carga',game:'objects',side:'atirador',icon:'📦',name:'Carga',rule:'Palavras: voe até o objeto que pedirem.',art:'cargo',img:'art/hub/cargo.webp',accent:'gold'},
 {id:'vida',game:null,url:'https://patrickcharlesflynn.com/estelar-vida/',badge:'Beta',icon:'🥖',name:'Estelar Vida',rule:'Um dia em São Paulo: trabalhe e converse.',img:'art/hub/warp.webp',pedestal:false,spin:true,accent:'gold'},
 {id:'nave',dev:true,game:null,url:'nave.html?dev',badge:'Teste',icon:'🚀',name:'Nave',rule:'Entre na sua nave e decore.',img:'art/hub/rocket.webp',pedestal:'lit',accent:'cyan'},
 {id:'estacao',game:null,status:'soon',icon:'🛰️',name:'Estação',rule:'Siga as ordens da tripulação.',img:'art/map/planet_earth.webp',pedestal:false,
  soonText:'Estação: em breve — ainda em construção.'}
];
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.hub={PLACES};
})();

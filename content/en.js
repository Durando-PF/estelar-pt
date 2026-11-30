/* Estelar: English — content pack for direction 'en' (Portuguese speakers learning English).
   Pure data → window.ESTELAR_PACKS.en. Plan: docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md; learning design: LEARNING_DESIGN_EN.md.
   The game speaks English; help (translations, "Por quê?", tips) is in Brazilian Portuguese.
   L1 (now): only the pack's facts. Any part not given here (shooter, objects, trail, hub) is borrowed from the pt
   pack by js/direction.js, so ?lang=en still plays — with its own save. L3+ fills the parts in. */
(function(){
'use strict';
const P=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};
P.en={
 meta:{dir:'en',title:'Estelar: English',htmlLang:'en',speech:'en-US',help:'pt-BR'}
};
})();

/* Estelar — the welcome (#s-welcome; only with ?dev, pt only, while Nave is in test): page 1 says in one line what each
   game is (simple Portuguese, English under it); page 2 hands over the ship's 12 decorations as a gift (they pop in one by
   one, whatever the device's reduced-motion setting: the owner's choice, like Nave). Shown by itself once, on the first
   hub visit; the hub's ? button opens it again. It only remembers that it was seen (KEY, not progress: losing it just
   shows the welcome again). Nothing here is owned or saved: every decoration is free today (content/nave.js THINGS);
   later ones will cost energy (../ship-plan/REWARDS.md). → window.EstelarWelcome */
(function(){
'use strict';
const KEY='estelar_welcome_pt_v1'+(window.ESTELAR_DEV?'_dev':'');
let mem=false; // storage that can't be written: shown once per visit, not on every hub visit
const seen=()=>{if(mem)return true;try{return localStorage.getItem(KEY)==='1'}catch(e){return true}};
function mark(){mem=true;try{localStorage.setItem(KEY,'1')}catch(e){}}
// one short line per game: place id → [Portuguese, English]
const SAYS={
 atirador:['Atire na palavra certa.','Shoot the right word.'],
 carga:['Ache o objeto.','Find the object.'],
 vida:['Converse em São Paulo.','Talk in São Paulo.'],
 nave:['Decore a sua nave.','Decorate your ship.']
};
const GAP=.09,AT=.25; // the gift: first pop, then one every GAP s (css animation-delay; js/game/audio.js giftSound)
const esc=window.EstelarHub.esc; // js/hub.js loads first
const two=(pt,en)=>`<span class="wl-pt">${pt}</span><span class="wl-en">${en}</span>`;
// page 1 or 2; places: content/hub.js PLACES; things: content/nave.js THINGS (none: page 2 has no pictures)
function html(page,places,things){
  const close='<button class="btn wl-x" data-back="hub" aria-label="Fechar / Close">✕</button>';
  if(page!==2){
    const rows=(places||[]).filter(p=>SAYS[p.id]).map(p=>`<li><span class="wl-ico" aria-hidden="true">${esc(p.icon||'')}</span><span><b>${esc(p.name)}</b>${two(...SAYS[p.id])}</span></li>`).join('');
    return close+`<h2>${two('Boas-vindas!','Welcome!')}</h2>`+
      `<ul class="wl-games">${rows}</ul><div class="wl-go"><button class="btn main" id="wl-next" aria-label="Continuar / Continue">Continuar ▸</button></div>`;
  }
  const n=(things||[]).length;
  const pics=(things||[]).map((t,i)=>`<li style="animation-delay:${(AT+i*GAP).toFixed(2)}s" aria-label="${esc(t.name)}"><svg viewBox="0 0 100 100" aria-hidden="true">${t.svg}</svg></li>`).join('');
  return close+`<h2>🎁 ${two('Um presente!','A gift for your ship!')}</h2><ul class="wl-gift" aria-label="${n} decorações / decorations">${pics}</ul>`+
    `<div class="wl-go"><button class="btn main" id="wl-ship" aria-label="Ir para a nave / Go to the ship">🚀 Ir para a nave</button><button class="btn" data-back="hub" aria-label="Depois / Later">Depois</button></div>`;
}
window.EstelarWelcome={KEY,SAYS,GAP,AT,seen,mark,html};
})();

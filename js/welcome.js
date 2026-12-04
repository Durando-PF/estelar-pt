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
// one line per game: place id → [Portuguese, English]
const SAYS={
 atirador:['Atire na palavra certa e aprenda gramática.','Shoot the right word: learn grammar.'],
 carga:['Voe até o objeto que pedirem.','Fly to the object they ask for: learn words.'],
 vida:['Um dia em São Paulo: trabalhe e converse.','A day in São Paulo: work and talk.'],
 nave:['Sua nave: decore os cômodos.','Your ship: decorate the rooms.']
};
const esc=window.EstelarHub.esc; // js/hub.js loads first
const two=(pt,en)=>`<span class="wl-pt">${pt}</span><span class="wl-en">${en}</span>`;
// page 1 or 2; places: content/hub.js PLACES; things: content/nave.js THINGS (none: page 2 has no pictures)
function html(page,places,things){
  const close='<button class="btn wl-x" data-back="hub" aria-label="Fechar / Close">✕</button>';
  if(page!==2){
    const rows=(places||[]).filter(p=>SAYS[p.id]).map(p=>`<li><span class="wl-ico" aria-hidden="true">${esc(p.icon||'')}</span><span><b>${esc(p.name)}</b>${two(...SAYS[p.id])}</span></li>`).join('');
    return `<h2>${two('Bem-vindo à Estelar!','Welcome to Estelar!')}</h2><p class="wl-sub">${two('Quatro jogos, um só objetivo: falar português.','Four games, one goal: speak Portuguese.')}</p>`+
      `<ul class="wl-games">${rows}</ul><div class="wl-go"><button class="btn main" id="wl-next">Continuar ▸<small>Continue</small></button></div>`+close;
  }
  const n=(things||[]).length;
  const pics=(things||[]).map((t,i)=>`<li style="animation-delay:${(.25+i*.09).toFixed(2)}s" aria-label="${esc(t.name)}"><svg viewBox="0 0 100 100" aria-hidden="true">${t.svg}</svg></li>`).join('');
  return `<h2>🎁 ${two('Um presente para a sua nave!','A gift for your ship!')}</h2>`+
    `<p class="wl-sub">${two(`${n} decorações agora são suas.`,`${n} decorations are now yours.`)}</p><ul class="wl-gift">${pics}</ul>`+
    `<div class="wl-go"><button class="btn main" id="wl-ship">🚀 Ir para a nave<small>Go to the ship</small></button><button class="btn" data-back="hub">Depois<small>Later</small></button></div>`+close;
}
window.EstelarWelcome={KEY,SAYS,seen,mark,html};
})();

/* Estelar: Português — hub home screen (H3a): one place per game, a big Jogar, Painel and Configurações.
   Pure: builds the screen's markup from content/hub.js and the numbers index.html passes in; index.html wires
   the clicks (open a game's map, Jogar, "em breve") and decides when to draw. Drawn once per visit, no per-frame
   work; the gentle animations are CSS only and are switched off by `.lowfx` (Gráficos: Leves) and
   prefers-reduced-motion (index.html styles).  → window.EstelarHub */
(function(){
'use strict';
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
// Landscape drawings (vector, the game's palette). Unknown or missing art → planet.
const ART={
 ship:`<svg viewBox="0 0 200 170" width="200" height="170">
  <ellipse cx="100" cy="146" rx="84" ry="20" fill="#0d0b2a" stroke="#3ff0ff" stroke-width="2"/>
  <ellipse cx="100" cy="146" rx="58" ry="11" fill="none" stroke="#3ff0ff" stroke-opacity=".5" stroke-dasharray="5 5"/>
  <ellipse class="hub-shadow" cx="100" cy="146" rx="34" ry="7" fill="#000" opacity=".6"/>
  <g class="hub-float">
   <path d="M88 118 Q100 146 112 118 Z" fill="#ff3fd2" opacity=".85"/>
   <path d="M100 30 L93 70 L46 104 L50 112 L90 102 L110 102 L150 112 L154 104 L107 70 Z" fill="#2c2a8a" stroke="#3ff0ff" stroke-width="2" stroke-linejoin="round"/>
   <path d="M100 14 Q112 46 112 80 L108 114 L92 114 L88 80 Q88 46 100 14 Z" fill="#cfe0ff" stroke="#fff" stroke-opacity=".7"/>
   <path d="M100 14 Q112 46 112 80 L108 114 L100 114 Z" fill="#8aa0e6"/>
   <ellipse cx="100" cy="58" rx="6" ry="13" fill="#3ff0ff"/>
   <path d="M46 104 L50 112 M154 104 L150 112" stroke="#ff3fd2" stroke-width="4" stroke-linecap="round"/>
  </g></svg>`,
 cargo:`<svg viewBox="0 0 200 170" width="200" height="170">
  <circle cx="100" cy="82" r="62" fill="none" stroke="#ffe14d" stroke-opacity=".25" stroke-width="2" stroke-dasharray="4 8"/>
  <g class="hub-float">
   <rect x="22" y="72" width="50" height="22" rx="3" fill="#3d7bd9"/><rect x="128" y="72" width="50" height="22" rx="3" fill="#3d7bd9"/>
   <rect x="66" y="79" width="68" height="7" fill="#c6d4ee"/>
   <polygon points="80,46 120,46 136,82 120,118 80,118 64,82" fill="#dfe6f5"/>
   <polygon points="80,46 120,46 128,62 72,62" fill="#fff"/>
   <circle cx="100" cy="86" r="13" fill="#ff9d3c"/>
   <rect x="97" y="24" width="6" height="22" fill="#c6d4ee"/><circle cx="100" cy="24" r="6" fill="#ffd23f"/>
  </g>
  <g class="hub-bob"><circle cx="40" cy="138" r="15" fill="#3ff0ff" fill-opacity=".12" stroke="#3ff0ff" stroke-width="2"/><rect x="33" y="131" width="14" height="14" rx="2" fill="#a87b58"/></g>
  <g class="hub-bob2"><circle cx="160" cy="132" r="13" fill="#ff3fd2" fill-opacity=".12" stroke="#ff3fd2" stroke-width="2"/><circle cx="160" cy="132" r="6" fill="#ffe14d"/></g>
  </svg>`,
 station:`<svg viewBox="0 0 200 170" width="200" height="170">
  <path d="M18 92 A84 24 -10 0 1 182 78" fill="none" stroke="#9fe8ff" stroke-width="5" opacity=".45"/>
  <circle cx="100" cy="84" r="54" fill="#1f7a62"/>
  <path d="M100 30 A54 54 0 0 1 100 138 A36 54 0 0 0 100 30 Z" fill="#0f4a40"/>
  <circle cx="82" cy="66" r="11" fill="#7fe0b4"/>
  <path d="M182 78 A84 24 -10 0 1 18 92" fill="none" stroke="#9fe8ff" stroke-width="6"/>
  <g transform="translate(150 112) rotate(-10)"><rect x="-18" y="-7" width="36" height="14" rx="7" fill="#141046" stroke="#bffaff" stroke-width="1.5"/><rect x="-30" y="-3" width="12" height="6" fill="#3ff0ff"/><rect x="18" y="-3" width="12" height="6" fill="#3ff0ff"/></g>
  </svg>`,
 planet:`<svg viewBox="0 0 200 170" width="200" height="170">
  <circle cx="100" cy="84" r="54" fill="#7a7ab8"/><path d="M100 30 A54 54 0 0 1 100 138 A36 54 0 0 0 100 30 Z" fill="#55558a"/>
  <circle cx="82" cy="66" r="11" fill="#c8c8ee"/></svg>`
};
const placeFor=(places,game)=>(places||[]).find(p=>p.game===game&&p.status!=='soon')||null;
const playable=p=>p.status!=='soon'&&!!(p.game||p.url);
const ICON_DASH='<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>';
const ICON_SET='<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/></svg>';
// info: {stars:{<game>:[got,max]}, play:'what Jogar starts' (text), playPlace: place or null}
// A place with side:'<place id>' (Carga, CS2) is a side game inside that place: not drawn, its stars count there, and
// when Jogar plays it, that place's pedestal is lit (the Jogar line still names the side game).
function html(places,info){
  info=info||{};const stars0=info.stars||{},stars={};
  const shown=(places||[]).filter(p=>!p.side);
  for(const p of shown){if(!p.game)continue;const a=[0,0];for(const q of places)if(q===p||q.side===p.id){const s=q.game&&stars0[q.game];if(s){a[0]+=s[0];a[1]+=s[1]}}stars[p.game]=a}
  const pp0=info.playPlace,pp=pp0&&pp0.side?shown.find(p=>p.id===pp0.side)||pp0:pp0;
  // picture on a pedestal (the recommended game's pedestal is lit); the vector drawing stays as the fallback
  // and shows on its own when there is no img, or the img fails to load (onerror adds .noimg)
  const art=p=>p.img?`<span class="pl-art pl-pic${p.pedestal===false?' pl-floating':''}">${ART[p.art]||ART.planet}`+
    (p.pedestal===false?'':`<img class="pl-ped" src="art/hub/${p.pedestal==='lit'||pp&&pp.id===p.id?'pedestal_active':'pedestal'}.webp" alt="" onerror="this.parentNode.classList.add('noimg')">`)+
    `<img class="pl-hero ${p.spin?'hub-spin':'hub-float'}" src="${esc(p.img)}" alt="" onerror="this.parentNode.classList.add('noimg')"></span>`
    :`<span class="pl-art">${ART[p.art]||ART.planet}</span>`;
  const card=p=>{
    const soon=!playable(p),st=p.game&&stars[p.game];
    const meta=soon?'<span class="pl-soon">Em breve</span>':p.badge?`<span class="pl-soon">${esc(p.badge)}</span>`:st&&st[1]?`<span class="pl-stars">★ ${st[0]} / ${st[1]}</span>`:'';
    return `<button class="place${soon?' soon':''}${p.accent?' acc-'+esc(p.accent):''}" data-place="${esc(p.id)}" aria-label="${esc(p.name+': '+(soon?'em breve':p.rule))}">`+
      art(p).replace('<span class="pl-art','<span aria-hidden="true" class="pl-art')+
      `<span class="pl-txt"><b>${esc(p.name)}</b><span class="pl-rule">${esc(p.rule||'')}</span>${meta}</span></button>`;
  };
  const fb=`onerror="this.parentNode.classList.add('noimg')"`; // picture missing → the text / vector icon shows
  return `<div class="hub-top"><h1 class="hub-logo"><img src="art/hub/logo.webp" alt="" ${fb}><span class="hub-logo-t">ESTELAR<span>//</span>PT</span></h1>`+
    `<div class="hub-icons"><button class="btn hub-ico art" data-go="dash" aria-label="Painel de progresso"><img src="art/hub/ico_stats.webp" alt="" ${fb}>${ICON_DASH}</button>`+
    `<button class="btn hub-ico art" data-go="settings" aria-label="Configurações"><img src="art/hub/ico_settings.webp" alt="" ${fb}>${ICON_SET}</button></div></div>`+
    `<div class="hub-play"><button class="btn main" id="hubplay">▶ JOGAR<small id="hubinfo">${pp0?esc((pp0.icon?pp0.icon+' ':'')+pp0.name)+' · ':''}${esc(info.play||'')}</small></button></div>`+
    `<div class="hub-label">Escolha o jogo</div>`+
    `<div class="hub-places">${shown.map(card).join('')}</div>`;
}
window.EstelarHub={ART,html,placeFor,playable,esc};
})();

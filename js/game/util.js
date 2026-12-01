/* Estelar: Português — game script, part: helpers shared by every part: stage size, DOM shortcuts, random, escape, device flags.
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
let W=1280,H=720; // the play stage: 1280x720 sideways; upright (UP) 560 wide x the screen's height (fit() in screens.js)
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const rnd=Math.random,pick=a=>a[Math.floor(rnd()*a.length)],clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const shuffle=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const cap=s=>s?s[0].toUpperCase()+s.slice(1):s;
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const today=()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
const now=()=>performance.now();
// device: touch screen (phone/tablet) and iOS, used for controls and hints
const IS_TOUCH=matchMedia('(pointer:coarse)').matches||('ontouchstart' in window&&navigator.maxTouchPoints>0);
const IS_IOS=/iPad|iPhone|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);

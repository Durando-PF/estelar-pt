/* Estelar: Português — answer checker for weapon charging (content/charge-pt.js). Pure, no game state.
   check(item, typed, forms) → {r:'ok'} | {r:'mistake', why} | {r:'unknown'}
     forms = {right, others}: the verb's right form and its other forms (the game's conj), for the wrong-person mistake.
   "unknown" = the game doesn't know the answer: never a mistake. → window.EstelarCharge */
(function(){
'use strict';
const PRE=['oi','ola','com licenca','por favor','por gentileza','desculpa','desculpe','moco','moca','bom dia','boa tarde','boa noite','entao','ah','e ai'];
const POST=['por favor','por gentileza','obrigado','obrigada','valeu','moco','moca','senhor','senhora'];
function norm(s){
  let t=String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
  t=t.replace(/\b6\s?h?\b/g,'seis ').replace(/\s+/g,' ').trim(); // dictation may write 6 or 6h
  t=t.replace(/\bnum\b/g,'em um').replace(/\bnuma\b/g,'em uma').replace(/\bdum\b/g,'de um').replace(/\bduma\b/g,'de uma').replace(/\bpra\b/g,'para').replace(/\bpro\b/g,'para o');
  for(let again=true;again;){
    again=false;
    for(const p of PRE)if(t.startsWith(p+' ')){t=t.slice(p.length+1);again=true}
    for(const p of POST)if(t.endsWith(' '+p)){t=t.slice(0,-p.length-1);again=true}
  }
  return t.replace(/^eu /,'');
}
// 'a {b|c}' → ['a b','a c']; every pattern is normalised like an answer
function expand(p){
  const m=p.match(/\{([^{}]*)\}/);if(!m)return [norm(p)];
  return m[1].split('|').flatMap(x=>expand(p.slice(0,m.index)+x+p.slice(m.index+m[0].length)));
}
function check(it,typed,forms){
  const t=norm(typed),ok=it.ok.flatMap(expand);
  if(ok.includes(t))return {r:'ok'};
  for(const [p,why] of it.bad||[])if(expand(p).includes(t))return {r:'mistake',why};
  if(forms){
    const w=new RegExp('(^| )'+norm(forms.right)+'(?= |$)');
    for(const o of forms.others)if(ok.some(a=>w.test(a)&&a.replace(w,'$1'+norm(o))===t))
      return {r:'mistake',why:`The verb here is <b>${forms.right}</b>.`};
  }
  return {r:'unknown'};
}
const words=s=>s.replace(/[.,!?]/g,'').split(/\s+/).filter(Boolean);
const letters=s=>words(s).map(w=>w[0]+'…').join(' ');
window.EstelarCharge={norm,expand,check,words,letters};
})();

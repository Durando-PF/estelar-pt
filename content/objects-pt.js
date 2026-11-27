/* Estelar: Português — content for Unidade 0 "Carga perdida" (everyday objects in bubbles).
   Pure data, read by index.html as window.ESTELAR_CONTENT.objects.
   Add a word: one line in OBJECTS (g: 'm' or 'f' — the article is o / a; en: English; icon: one emoji),
   then list it in a step of unit u0 in content/trail.js (or it is only used as a distractor).
   Keep everyday Brazilian Portuguese; flag anything regional in a comment. */
(function(){
'use strict';
const OBJECTS={
 carro:{g:'m',en:'car',icon:'🚗'},
 casa:{g:'f',en:'house',icon:'🏠'},
 dinheiro:{g:'m',en:'money',icon:'💵'},
 roupa:{g:'f',en:'clothes',icon:'👕'},       // a roupa = clothes (singular in Portuguese)
 celular:{g:'m',en:'phone',icon:'📱'},
 chave:{g:'f',en:'key',icon:'🔑'},
 livro:{g:'m',en:'book',icon:'📖'},
 cadeira:{g:'f',en:'chair',icon:'🪑'},
 sapato:{g:'m',en:'shoe',icon:'👟'},
 'relógio':{g:'m',en:'watch',icon:'⌚'},
 mochila:{g:'f',en:'backpack',icon:'🎒'},
 bicicleta:{g:'f',en:'bicycle',icon:'🚲'},
 computador:{g:'m',en:'computer',icon:'💻'},
 cama:{g:'f',en:'bed',icon:'🛏️'},
 bolsa:{g:'f',en:'bag',icon:'👜'},
 copo:{g:'m',en:'glass / cup',icon:'🥤'}
};
/* The order shown / spoken. {X} = the object with its article (o carro). */
const ORDERS=[
 {t:'Pegue {X}!',en:'Grab the {n}!'},
 {t:'Busque {X}!',en:'Go get the {n}!'},
 {t:'Recupere {X}!',en:'Recover the {n}!'}
];
/* Shown in "Por quê?" for the article. */
const GENDER_TIP='Every Portuguese noun is masculine (<b>o</b>) or feminine (<b>a</b>). Words ending in <b>-o</b> are usually masculine (o carro, o livro) and words ending in <b>-a</b> usually feminine (a casa, a mochila). Others, like <i>a chave</i> or <i>o celular</i>, you just learn together with their article.';
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.objects={OBJECTS,ORDERS,GENDER_TIP};
})();

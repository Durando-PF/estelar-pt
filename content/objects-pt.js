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
 copo:{g:'m',en:'glass / cup',icon:'🥤'},
 // --- Carga 2: em casa ---
 porta:{g:'f',en:'door',icon:'🚪'},
 'sofá':{g:'m',en:'sofa',icon:'🛋️'},
 'televisão':{g:'f',en:'TV',icon:'📺'},
 'lâmpada':{g:'f',en:'light bulb',icon:'💡'},
 chuveiro:{g:'m',en:'shower',icon:'🚿'},
 banheira:{g:'f',en:'bathtub',icon:'🛁'},
 vela:{g:'f',en:'candle',icon:'🕯️'},
 vassoura:{g:'f',en:'broom',icon:'🧹'},
 presente:{g:'m',en:'present',icon:'🎁'},
 tesoura:{g:'f',en:'scissors',icon:'✂️'},      // a tesoura = scissors (singular in Portuguese)
 'guarda-chuva':{g:'m',en:'umbrella',icon:'☂️'},
 // --- Carga 2: comida e bebida ---
 'maçã':{g:'f',en:'apple',icon:'🍎'},
 'pão':{g:'m',en:'bread',icon:'🍞'},
 'café':{g:'m',en:'coffee',icon:'☕'},
 queijo:{g:'m',en:'cheese',icon:'🧀'},
 ovo:{g:'m',en:'egg',icon:'🥚'},
 banana:{g:'f',en:'banana',icon:'🍌'},
 bolo:{g:'m',en:'cake',icon:'🎂'},
 pizza:{g:'f',en:'pizza',icon:'🍕'},
 sorvete:{g:'m',en:'ice cream',icon:'🍦'},
 cenoura:{g:'f',en:'carrot',icon:'🥕'},
 tomate:{g:'m',en:'tomato',icon:'🍅'},
 uva:{g:'f',en:'grape',icon:'🍇'},
 leite:{g:'m',en:'milk',icon:'🥛'},
 laranja:{g:'f',en:'orange',icon:'🍊'},
 morango:{g:'m',en:'strawberry',icon:'🍓'},
 // --- Carga 3: roupa ---
 vestido:{g:'m',en:'dress',icon:'👗'},
 'calça':{g:'f',en:'trousers',icon:'👖'},      // a calça = trousers (singular in Brazil)
 'chapéu':{g:'m',en:'hat',icon:'🎩'},
 meia:{g:'f',en:'sock',icon:'🧦'},
 casaco:{g:'m',en:'coat',icon:'🧥'},
 'boné':{g:'m',en:'cap',icon:'🧢'},
 luva:{g:'f',en:'glove',icon:'🧤'},
 gravata:{g:'f',en:'tie',icon:'👔'},
 bota:{g:'f',en:'boot',icon:'👢'},
 // --- Carga 3: transporte ---
 'ônibus':{g:'m',en:'bus',icon:'🚌'},
 'avião':{g:'m',en:'plane',icon:'✈️'},
 barco:{g:'m',en:'boat',icon:'⛵'},
 trem:{g:'m',en:'train',icon:'🚆'},
 moto:{g:'f',en:'motorbike',icon:'🏍️'},
 'caminhão':{g:'m',en:'truck',icon:'🚚'},
 'táxi':{g:'m',en:'taxi',icon:'🚕'},
 'helicóptero':{g:'m',en:'helicopter',icon:'🚁'},
 // --- Carga 3: lugares e natureza ---
 'árvore':{g:'f',en:'tree',icon:'🌳'},
 flor:{g:'f',en:'flower',icon:'🌸'},
 sol:{g:'m',en:'sun',icon:'☀️'},
 lua:{g:'f',en:'moon',icon:'🌙'},
 estrela:{g:'f',en:'star',icon:'⭐'},
 montanha:{g:'f',en:'mountain',icon:'⛰️'},
 praia:{g:'f',en:'beach',icon:'🏖️'},
 mar:{g:'m',en:'sea',icon:'🌊'},
 nuvem:{g:'f',en:'cloud',icon:'☁️'},
 // --- Carga 4: o corpo ---
 olho:{g:'m',en:'eye',icon:'👁️'},
 nariz:{g:'m',en:'nose',icon:'👃'},
 orelha:{g:'f',en:'ear',icon:'👂'},
 boca:{g:'f',en:'mouth',icon:'👄'},
 dente:{g:'m',en:'tooth',icon:'🦷'},
 'língua':{g:'f',en:'tongue',icon:'👅'},
 'mão':{g:'f',en:'hand',icon:'✋'},              // a mão: feminine although it ends in -ão
 'pé':{g:'m',en:'foot',icon:'🦶'},
 perna:{g:'f',en:'leg',icon:'🦵'},
 'braço':{g:'m',en:'arm',icon:'💪'},
 dedo:{g:'m',en:'finger',icon:'👆'},
 unha:{g:'f',en:'nail',icon:'💅'},
 cabelo:{g:'m',en:'hair',icon:'💇'},             // o cabelo = the hair (singular in Portuguese)
 barba:{g:'f',en:'beard',icon:'🧔'},
 'cérebro':{g:'m',en:'brain',icon:'🧠'},
 'coração':{g:'m',en:'heart',icon:'❤️'},
 'pulmão':{g:'m',en:'lung',icon:'🫁'},
 osso:{g:'m',en:'bone',icon:'🦴'},
 sangue:{g:'m',en:'blood',icon:'🩸'},
 // --- Carga 5: animais ---
 cachorro:{g:'m',en:'dog',icon:'🐕'},           // Brazil; Portugal: cão
 gato:{g:'m',en:'cat',icon:'🐈'},
 cavalo:{g:'m',en:'horse',icon:'🐎'},
 vaca:{g:'f',en:'cow',icon:'🐄'},
 porco:{g:'m',en:'pig',icon:'🐖'},
 galinha:{g:'f',en:'chicken',icon:'🐔'},
 pato:{g:'m',en:'duck',icon:'🦆'},
 peixe:{g:'m',en:'fish',icon:'🐟'},
 'pássaro':{g:'m',en:'bird',icon:'🐦'},
 rato:{g:'m',en:'mouse',icon:'🐁'},
 coelho:{g:'m',en:'rabbit',icon:'🐇'},
 ovelha:{g:'f',en:'sheep',icon:'🐑'},
 cobra:{g:'f',en:'snake',icon:'🐍'},
 aranha:{g:'f',en:'spider',icon:'🕷️'},
 'leão':{g:'m',en:'lion',icon:'🦁'},
 girafa:{g:'f',en:'giraffe',icon:'🦒'},
 macaco:{g:'m',en:'monkey',icon:'🐒'},
 elefante:{g:'m',en:'elephant',icon:'🐘'},
 borboleta:{g:'f',en:'butterfly',icon:'🦋'},
 abelha:{g:'f',en:'bee',icon:'🐝'},
 // --- Carga 6: pessoas e profissões (pairs: o médico / a médica). nocol: no colour orders for people
 //     (a colour word next to a person can read as a remark about them).
 'médico':{g:'m',en:'male doctor',icon:'👨‍⚕️',nocol:1},
 'médica':{g:'f',en:'female doctor',icon:'👩‍⚕️',nocol:1},
 professor:{g:'m',en:'male teacher',icon:'👨‍🏫',nocol:1},
 professora:{g:'f',en:'female teacher',icon:'👩‍🏫',nocol:1},
 cozinheiro:{g:'m',en:'male cook',icon:'👨‍🍳',nocol:1},
 cozinheira:{g:'f',en:'female cook',icon:'👩‍🍳',nocol:1},
 aluno:{g:'m',en:'male student',icon:'👨‍🎓',nocol:1},
 aluna:{g:'f',en:'female student',icon:'👩‍🎓',nocol:1},
 cantor:{g:'m',en:'male singer',icon:'👨‍🎤',nocol:1},
 cantora:{g:'f',en:'female singer',icon:'👩‍🎤',nocol:1},
 menino:{g:'m',en:'boy',icon:'👦',nocol:1},
 menina:{g:'f',en:'girl',icon:'👧',nocol:1},
 homem:{g:'m',en:'man',icon:'👨',nocol:1},
 mulher:{g:'f',en:'woman',icon:'👩',nocol:1},
 'avô':{g:'m',en:'grandfather',icon:'👴',nocol:1},   // avô / avó: only the accent differs
 'avó':{g:'f',en:'grandmother',icon:'👵',nocol:1},
 'bebê':{g:'m',en:'baby',icon:'👶',nocol:1},          // o bebê (also for a baby girl)
 bombeiro:{g:'m',en:'firefighter',icon:'👨‍🚒',nocol:1},
 piloto:{g:'m',en:'pilot',icon:'👨‍✈️',nocol:1},
 'mecânico':{g:'m',en:'mechanic',icon:'👨‍🔧',nocol:1}
};
/* The order shown / spoken. {X} = the object with its article (o carro).
   act (K1): 'grab' = fly into it, 'shoot' = ATIRAR at it; v = the verb as shown in feedback.
   Aprender steps use grab orders only; later steps mix both (CFG().verbs). Keep row order: keys use the index.
   'Atire n{X}': em + o / a = no / na (the article contracts). */
const ORDERS=[
 {t:'Pegue {X}!',en:'Grab the {n}!',act:'grab',v:'Pegue',c:1},
 {t:'Busque {X}!',en:'Go get the {n}!',act:'grab',v:'Busque'},
 {t:'Recupere {X}!',en:'Recover the {n}!',act:'grab',v:'Recupere'},
 {t:'Colete {X}!',en:'Collect the {n}!',act:'grab',v:'Colete'},
 {t:'Destrua {X}!',en:'Destroy the {n}!',act:'shoot',v:'Destrua'},
 {t:'Atire n{X}!',en:'Shoot the {n}!',act:'shoot',v:'Atire',c:1},
 {t:'Exploda {X}!',en:'Blast the {n}!',act:'shoot',v:'Exploda'}
];
/* K2: colours. The bubbles are filled with one of these from Praticar on; about one order in three names one
   (Pegue o carro vermelho! / Atire na casa amarela!), with the same object in another colour on screen.
   m / f = the word after a masculine / feminine noun (azul doesn't change); en = English; hex = the bubble's colour
   (they differ in lightness too, not only hue). Colour orders use the rows with c:1 (one verb per act). */
const COLORS={
 vermelho:{m:'vermelho',f:'vermelha',en:'red',hex:'#ff4d4d'},
 amarelo:{m:'amarelo',f:'amarela',en:'yellow',hex:'#ffd23f'},
 roxo:{m:'roxo',f:'roxa',en:'purple',hex:'#a35bff'},
 azul:{m:'azul',f:'azul',en:'blue',hex:'#3fa9ff'}
};
/* Por quê? for a colour order (English help). {m} {f} {en} {phrase} = the noun with its colour, {g} = masculine / feminine */
const COLOR_TIP={
 agree:'<b>{m} / {f}</b> = {en}. Colour words come <i>after</i> the noun and agree with it: <i>{phrase}</i> ({g}). <i>o carro vermelho</i>, <i>a casa vermelha</i>.',
 same:'<b>azul</b> = blue, the same after <i>o</i> and <i>a</i> words: <i>o carro azul</i>, <i>a casa azul</i>. Colour words come after the noun: <i>{phrase}</i>.',
 why:'Right object, wrong colour: the order said <b>{phrase}</b>.'
};
/* K1: verb feedback ({v} = the order's verb). Help is English. */
const VERBS={
 intro:'Novo: Atire / Destrua / Exploda = use ATIRAR 🎯',
 tip:{grab:'{v} = grab it: fly into it, don\'t shoot',shoot:'{v} = shoot it: use ATIRAR, don\'t fly into it'},
 todo:{grab:'<b>What to do:</b> <i>{v}</i> means grab / get it: fly into the bubble to collect it. You can shoot the other bubbles, but shooting this one destroys it — then you write its name to rebuild it.',
  shoot:'<b>What to do:</b> <i>{v}</i> means shoot / destroy it: hit this bubble with ATIRAR. Flying into it doesn\'t count. <i>Atire em</i> + o / a = <b>no / na</b>.'},
 why:{grab:'Right object, wrong action: <i>{v}</i> means grab it (fly into it).',shoot:'Right object, wrong action: <i>{v}</i> means shoot it.'}
};
/* Shown in "Por quê?" for the article. */
const GENDER_TIP='Every Portuguese noun is masculine (<b>o</b>) or feminine (<b>a</b>). Words ending in <b>-o</b> are usually masculine (o carro, o livro) and words ending in <b>-a</b> usually feminine (a casa, a mochila). Others, like <i>a chave</i> or <i>o celular</i>, you just learn together with their article.';
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.objects={OBJECTS,ORDERS,GENDER_TIP,VERBS,COLORS,COLOR_TIP};
})();

/* Estelar: English — Carga (everyday objects in bubbles) for direction 'en'. Pure data → window.ESTELAR_PACKS.en.objects.
   Same shape as content/objects-pt.js, with these differences:
   - The key is the English word (US English), written alone: no article to learn here (a / an is Atirador unit 1).
   - mean: the meaning in Portuguese, with its article (o carro). Shown after the answer (never before it), in the order's translation and
     in "Por quê?".
   - No g (gender). ARTICLES:{} tells the game not to write an article.
   Add a word: one line in OBJECTS, then list it in a step of a cargo unit in content/trail-en.js. */
(function(){
'use strict';
const OBJECTS={
 // --- Cargo 1: first things ---
 car:{mean:'o carro',icon:'🚗'},
 house:{mean:'a casa',icon:'🏠'},
 money:{mean:'o dinheiro',icon:'💵'},
 clothes:{mean:'a roupa',icon:'👕'},          // always plural in English
 phone:{mean:'o celular',icon:'📱'},
 key:{mean:'a chave',icon:'🔑'},
 book:{mean:'o livro',icon:'📖'},
 chair:{mean:'a cadeira',icon:'🪑'},
 shoe:{mean:'o sapato',icon:'👟'},
 watch:{mean:'o relógio',icon:'⌚'},
 backpack:{mean:'a mochila',icon:'🎒'},
 bike:{mean:'a bicicleta',icon:'🚲'},
 computer:{mean:'o computador',icon:'💻'},
 bed:{mean:'a cama',icon:'🛏️'},
 bag:{mean:'a bolsa',icon:'👜'},
 cup:{mean:'o copo',icon:'🥤'},
 // --- Cargo 2: at home ---
 door:{mean:'a porta',icon:'🚪'},
 couch:{mean:'o sofá',icon:'🛋️'},             // US; UK sofa
 TV:{mean:'a televisão',icon:'📺'},
 'light bulb':{mean:'a lâmpada',icon:'💡'},
 shower:{mean:'o chuveiro',icon:'🚿'},
 bathtub:{mean:'a banheira',icon:'🛁'},
 candle:{mean:'a vela',icon:'🕯️'},
 broom:{mean:'a vassoura',icon:'🧹'},
 gift:{mean:'o presente',icon:'🎁'},
 scissors:{mean:'a tesoura',icon:'✂️'},       // always plural in English
 umbrella:{mean:'o guarda-chuva',icon:'☂️'},
 // --- Cargo 2: food ---
 apple:{mean:'a maçã',icon:'🍎'},
 bread:{mean:'o pão',icon:'🍞'},
 coffee:{mean:'o café',icon:'☕'},
 cheese:{mean:'o queijo',icon:'🧀'},
 egg:{mean:'o ovo',icon:'🥚'},
 banana:{mean:'a banana',icon:'🍌'},
 cake:{mean:'o bolo',icon:'🎂'},
 pizza:{mean:'a pizza',icon:'🍕'},
 'ice cream':{mean:'o sorvete',icon:'🍦'},
 carrot:{mean:'a cenoura',icon:'🥕'},
 tomato:{mean:'o tomate',icon:'🍅'},
 grapes:{mean:'a uva',icon:'🍇'},              // a bunch: grapes
 milk:{mean:'o leite',icon:'🥛'},
 orange:{mean:'a laranja',icon:'🍊'},
 strawberry:{mean:'o morango',icon:'🍓'},
 // --- Cargo 3: clothes ---
 dress:{mean:'o vestido',icon:'👗'},
 pants:{mean:'a calça',icon:'👖'},             // US; UK trousers
 hat:{mean:'o chapéu',icon:'🎩'},
 sock:{mean:'a meia',icon:'🧦'},
 coat:{mean:'o casaco',icon:'🧥'},
 cap:{mean:'o boné',icon:'🧢'},
 glove:{mean:'a luva',icon:'🧤'},
 tie:{mean:'a gravata',icon:'👔'},
 boot:{mean:'a bota',icon:'👢'},
 // --- Cargo 3: getting around ---
 bus:{mean:'o ônibus',icon:'🚌'},
 plane:{mean:'o avião',icon:'✈️'},
 boat:{mean:'o barco',icon:'⛵'},
 train:{mean:'o trem',icon:'🚆'},
 motorcycle:{mean:'a moto',icon:'🏍️'},
 truck:{mean:'o caminhão',icon:'🚚'},
 taxi:{mean:'o táxi',icon:'🚕'},
 helicopter:{mean:'o helicóptero',icon:'🚁'},
 // --- Cargo 3: nature ---
 tree:{mean:'a árvore',icon:'🌳'},
 flower:{mean:'a flor',icon:'🌸'},
 sun:{mean:'o sol',icon:'☀️'},
 moon:{mean:'a lua',icon:'🌙'},
 star:{mean:'a estrela',icon:'⭐'},
 mountain:{mean:'a montanha',icon:'⛰️'},
 beach:{mean:'a praia',icon:'🏖️'},
 ocean:{mean:'o mar',icon:'🌊'},
 cloud:{mean:'a nuvem',icon:'☁️'},
 // --- Cargo 4: the body ---
 eye:{mean:'o olho',icon:'👁️'},
 nose:{mean:'o nariz',icon:'👃'},
 ear:{mean:'a orelha',icon:'👂'},
 mouth:{mean:'a boca',icon:'👄'},
 tooth:{mean:'o dente',icon:'🦷'},             // plural teeth
 tongue:{mean:'a língua',icon:'👅'},
 hand:{mean:'a mão',icon:'✋'},
 foot:{mean:'o pé',icon:'🦶'},                 // plural feet
 leg:{mean:'a perna',icon:'🦵'},
 arm:{mean:'o braço',icon:'💪'},
 finger:{mean:'o dedo',icon:'👆'},
 nail:{mean:'a unha',icon:'💅'},
 hair:{mean:'o cabelo',icon:'💇'},
 beard:{mean:'a barba',icon:'🧔'},
 brain:{mean:'o cérebro',icon:'🧠'},
 heart:{mean:'o coração',icon:'❤️'},
 lung:{mean:'o pulmão',icon:'🫁'},
 bone:{mean:'o osso',icon:'🦴'},
 blood:{mean:'o sangue',icon:'🩸'},
 // --- Cargo 5: animals ---
 dog:{mean:'o cachorro',icon:'🐕'},
 cat:{mean:'o gato',icon:'🐈'},
 horse:{mean:'o cavalo',icon:'🐎'},
 cow:{mean:'a vaca',icon:'🐄'},
 pig:{mean:'o porco',icon:'🐖'},
 chicken:{mean:'a galinha',icon:'🐔'},
 duck:{mean:'o pato',icon:'🦆'},
 fish:{mean:'o peixe',icon:'🐟'},
 bird:{mean:'o pássaro',icon:'🐦'},
 mouse:{mean:'o rato',icon:'🐁'},              // plural mice
 rabbit:{mean:'o coelho',icon:'🐇'},
 sheep:{mean:'a ovelha',icon:'🐑'},            // plural sheep
 snake:{mean:'a cobra',icon:'🐍'},
 spider:{mean:'a aranha',icon:'🕷️'},
 lion:{mean:'o leão',icon:'🦁'},
 giraffe:{mean:'a girafa',icon:'🦒'},
 monkey:{mean:'o macaco',icon:'🐒'},
 elephant:{mean:'o elefante',icon:'🐘'},
 butterfly:{mean:'a borboleta',icon:'🦋'},
 bee:{mean:'a abelha',icon:'🐝'},
 // --- Cargo 6: people and jobs (English job words don't change for a man or a woman). nocol: no colour orders
 //     for people (a colour word next to a person can read as a remark about them).
 doctor:{mean:'o médico / a médica',icon:'🧑‍⚕️',nocol:1},
 nurse:{mean:'o enfermeiro / a enfermeira',icon:'👩‍⚕️',nocol:1},
 teacher:{mean:'o professor / a professora',icon:'🧑‍🏫',nocol:1},
 cook:{mean:'o cozinheiro / a cozinheira',icon:'🧑‍🍳',nocol:1},
 student:{mean:'o aluno / a aluna',icon:'🧑‍🎓',nocol:1},
 singer:{mean:'o cantor / a cantora',icon:'🧑‍🎤',nocol:1},
 firefighter:{mean:'o bombeiro / a bombeira',icon:'🧑‍🚒',nocol:1},
 pilot:{mean:'o piloto / a piloto',icon:'🧑‍✈️',nocol:1},
 farmer:{mean:'o agricultor / a agricultora',icon:'🧑‍🌾',nocol:1},
 scientist:{mean:'o cientista / a cientista',icon:'🧑‍🔬',nocol:1},
 boy:{mean:'o menino',icon:'👦',nocol:1},
 girl:{mean:'a menina',icon:'👧',nocol:1},
 man:{mean:'o homem',icon:'👨',nocol:1},          // plural men
 woman:{mean:'a mulher',icon:'👩',nocol:1},       // plural women
 grandfather:{mean:'o avô',icon:'👴',nocol:1},
 grandmother:{mean:'a avó',icon:'👵',nocol:1},
 baby:{mean:'o bebê',icon:'👶',nocol:1},
 'police officer':{mean:'o policial / a policial',icon:'👮',nocol:1},
 mechanic:{mean:'o mecânico / a mecânica',icon:'🧑‍🔧',nocol:1},
 friend:{mean:'o amigo / a amiga',icon:'🧑‍🤝‍🧑',nocol:1}
};
/* The order shown / spoken. {X} = the object's English word; en = its Portuguese translation, {n} = mean. */
/* act (K1): 'grab' = fly into it, 'shoot' = SHOOT at it; v = the verb as shown in feedback. Keep row order. */
const ORDERS=[
 {t:'Grab the {X}!',en:'Pegue {n}!',act:'grab',v:'Grab',c:1},
 {t:'Go get the {X}!',en:'Vá buscar {n}!',act:'grab',v:'Go get'},
 {t:'Find the {X}!',en:'Encontre {n}!',act:'grab',v:'Find'},
 {t:'Collect the {X}!',en:'Colete {n}!',act:'grab',v:'Collect'},
 {t:'Destroy the {X}!',en:'Destrua {n}!',act:'shoot',v:'Destroy'},
 {t:'Shoot the {X}!',en:'Atire n{n}!',act:'shoot',v:'Shoot',c:1},
 {t:'Blast the {X}!',en:'Exploda {n}!',act:'shoot',v:'Blast'}
];
/* K2: colours (the colour comes before the noun and never changes). m / f = the Portuguese word for the help line. */
const COLORS={
 red:{m:'vermelho',f:'vermelha',en:'red',hex:'#ff4d4d'},
 yellow:{m:'amarelo',f:'amarela',en:'yellow',hex:'#ffd23f'},
 purple:{m:'roxo',f:'roxa',en:'purple',hex:'#a35bff'},
 blue:{m:'azul',f:'azul',en:'blue',hex:'#3fa9ff'}
};
const COLOR_TIP={
 agree:'<b>{en}</b> = {m} / {f}. Em inglês a cor vem <i>antes</i> do objeto e nunca muda: <i>the {en} car</i>, <i>the {en} house</i>.',
 same:'<b>{en}</b> = {m}. Em inglês a cor vem <i>antes</i> do objeto e nunca muda: <i>the {en} car</i>, <i>the {en} house</i>.',
 why:'Objeto certo, cor errada: a ordem dizia <b>{phrase}</b>.'
};
/* K1: verb feedback ({v} = the order's verb). Help is Portuguese. */
const VERBS={
 intro:'Novo: Shoot / Destroy / Blast = use o SHOOT 🎯',
 tip:{grab:'{v} = pegue: voe até ela, sem atirar',shoot:'{v} = atire: use o SHOOT, não voe até ela'},
 todo:{grab:'<b>O que fazer:</b> <i>{v}</i> = pegar: voe até a bolha para pegar o objeto. Você pode atirar nas outras bolhas, mas atirar nesta a destrói — aí você escreve o nome em inglês para reconstruí-la.',
  shoot:'<b>O que fazer:</b> <i>{v}</i> = atirar / destruir: acerte esta bolha com o SHOOT. Voar até ela não conta.'},
 why:{grab:'Objeto certo, ação errada: <i>{v}</i> = pegar (voe até ela).',shoot:'Objeto certo, ação errada: <i>{v}</i> = atirar.'}
};
const ARTICLES={}; // English: the word alone
/* The writing screen's line under the picture (game interface: English). */
const WRITE_HINT={destroy:'write its name to rebuild it',write:'write its name'};
/* "Por quê?" for a cargo question (help: Portuguese). {icon} {ans} {full} {order} {w} {mean} */
const WHY='<h2>{icon} <span style="color:var(--ink)">{ans}</span></h2><p class="ex-s"><b>{full}</b> · <i>{order}</i></p>'+
 '<p><b>{w}</b> = {mean}.</p>'+
 '<p>{todo}</p>'+
 '<p class="sum">{w} · {mean}</p>';
const P=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};
(P.en=P.en||{}).objects={OBJECTS,ORDERS,ARTICLES,WRITE_HINT,WHY,GENDER_TIP:'',VERBS,COLORS,COLOR_TIP};
})();

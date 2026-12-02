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
 sapato:{g:'m',en:'shoe',icon:'👞'},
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
 'mecânico':{g:'m',en:'mechanic',icon:'👨‍🔧',nocol:1},
 // --- N1 (docs/plans/N_NOUNS_PLAN.md): nouns from the frequency list with a clear emoji, plus everyday ones near it ---
 // --- Carga 8: à mesa ---
 'água':{g:'f',en:'water',icon:'💧'},
 suco:{g:'m',en:'juice',icon:'🧃'},
 cerveja:{g:'f',en:'beer',icon:'🍺'},
 vinho:{g:'m',en:'wine',icon:'🍷'},
 garrafa:{g:'f',en:'bottle',icon:'🍾'},
 gelo:{g:'m',en:'ice',icon:'🧊'},
 carne:{g:'f',en:'meat',icon:'🥩'},
 frango:{g:'m',en:'chicken (food)',icon:'🍗'},  // the meat; the live bird is a galinha (Carga 5)
 arroz:{g:'m',en:'rice',icon:'🍚'},
 batata:{g:'f',en:'potato',icon:'🥔'},
 sal:{g:'m',en:'salt',icon:'🧂'},
 'sanduíche':{g:'m',en:'sandwich',icon:'🥪'},
 chocolate:{g:'m',en:'chocolate',icon:'🍫'},
 biscoito:{g:'m',en:'biscuit',icon:'🍪'},
 bala:{g:'f',en:'sweet (candy)',icon:'🍬'},     // Brazil: a bala = a sweet (also a bullet; the picture says which)
 mel:{g:'m',en:'honey',icon:'🍯'},
 'limão':{g:'m',en:'lime / lemon',icon:'🍋'},   // limão: the green lime Brazilians use; the emoji is yellow
 abacaxi:{g:'m',en:'pineapple',icon:'🍍'},
 prato:{g:'m',en:'plate',icon:'🍽️'},
 colher:{g:'f',en:'spoon',icon:'🥄'},
 faca:{g:'f',en:'knife',icon:'🔪'},
 // --- Carga 10: na cidade ---
 escola:{g:'f',en:'school',icon:'🏫'},
 hospital:{g:'m',en:'hospital',icon:'🏥'},
 hotel:{g:'m',en:'hotel',icon:'🏨'},
 'prédio':{g:'m',en:'building',icon:'🏢'},
 igreja:{g:'f',en:'church',icon:'⛪'},
 castelo:{g:'m',en:'castle',icon:'🏰'},
 banco:{g:'m',en:'bank',icon:'🏦'},
 loja:{g:'f',en:'shop',icon:'🏪'},
 ponte:{g:'f',en:'bridge',icon:'🌉'},
 torre:{g:'f',en:'tower',icon:'🗼'},
 'estátua':{g:'f',en:'statue',icon:'🗽'},
 fonte:{g:'f',en:'fountain',icon:'⛲'},
 'estádio':{g:'m',en:'stadium',icon:'🏟️'},
 barraca:{g:'f',en:'tent',icon:'⛺'},
 'ambulância':{g:'f',en:'ambulance',icon:'🚑'},
 'metrô':{g:'m',en:'underground (metro)',icon:'🚇'},
 'semáforo':{g:'m',en:'traffic light',icon:'🚦'},
 posto:{g:'m',en:'petrol station',icon:'⛽'},   // o posto (de gasolina)
 'roda-gigante':{g:'f',en:'Ferris wheel',icon:'🎡'},
 navio:{g:'m',en:'ship',icon:'🚢'},
 // --- Carga 11: o tempo e o céu ---
 chuva:{g:'f',en:'rain',icon:'🌧️'},
 neve:{g:'f',en:'snow',icon:'❄️'},
 vento:{g:'m',en:'wind',icon:'🌬️'},
 raio:{g:'m',en:'lightning',icon:'⚡'},
 tempestade:{g:'f',en:'storm',icon:'⛈️'},
 'arco-íris':{g:'m',en:'rainbow',icon:'🌈'},
 fogo:{g:'m',en:'fire',icon:'🔥'},
 'fumaça':{g:'f',en:'smoke',icon:'💨'},
 'vulcão':{g:'m',en:'volcano',icon:'🌋'},
 ilha:{g:'f',en:'island',icon:'🏝️'},
 deserto:{g:'m',en:'desert',icon:'🏜️'},
 folha:{g:'f',en:'leaf',icon:'🍃'},
 cacto:{g:'m',en:'cactus',icon:'🌵'},
 mundo:{g:'m',en:'world',icon:'🌍'},
 planeta:{g:'m',en:'planet',icon:'🪐'},         // o planeta: masculine although it ends in -a
 'galáxia':{g:'f',en:'galaxy',icon:'🌌'},
 'satélite':{g:'m',en:'satellite',icon:'🛰️'},
 nave:{g:'f',en:'spaceship',icon:'🚀'},          // a nave (espacial)
 cometa:{g:'m',en:'comet',icon:'☄️'},            // o cometa: masculine although it ends in -a
 // --- Carga 7: escola e escritório ---
 papel:{g:'m',en:'paper',icon:'📄'},
 caneta:{g:'f',en:'pen',icon:'🖊️'},
 'lápis':{g:'m',en:'pencil',icon:'✏️'},
 caderno:{g:'m',en:'notebook',icon:'📓'},
 'régua':{g:'f',en:'ruler',icon:'📏'},
 clipe:{g:'m',en:'paper clip',icon:'📎'},
 pasta:{g:'f',en:'folder',icon:'📁'},
 mapa:{g:'m',en:'map',icon:'🗺️'},               // o mapa: masculine although it ends in -a
 'calendário':{g:'m',en:'calendar',icon:'📅'},
 carta:{g:'f',en:'letter',icon:'✉️'},
 'cartão':{g:'m',en:'card',icon:'💳'},
 jornal:{g:'m',en:'newspaper',icon:'📰'},
 caixa:{g:'f',en:'box',icon:'📦'},
 lixeira:{g:'f',en:'bin',icon:'🗑️'},
 telefone:{g:'m',en:'telephone',icon:'☎️'},
 'câmera':{g:'f',en:'camera',icon:'📷'},
 teclado:{g:'m',en:'keyboard',icon:'⌨️'},
 bateria:{g:'f',en:'battery',icon:'🔋'},
 lanterna:{g:'f',en:'torch',icon:'🔦'},
 cadeado:{g:'m',en:'padlock',icon:'🔒'},
 // --- Carga 9: música e diversão ---
 'música':{g:'f',en:'music',icon:'🎵'},
 filme:{g:'m',en:'film',icon:'🎬'},
 festa:{g:'f',en:'party',icon:'🎉'},
 ingresso:{g:'m',en:'ticket',icon:'🎟️'},
 'balão':{g:'m',en:'balloon',icon:'🎈'},
 piano:{g:'m',en:'piano',icon:'🎹'},
 guitarra:{g:'f',en:'electric guitar',icon:'🎸'},  // the acoustic guitar is o violão
 violino:{g:'m',en:'violin',icon:'🎻'},
 tambor:{g:'m',en:'drum',icon:'🥁'},
 trompete:{g:'m',en:'trumpet',icon:'🎺'},
 microfone:{g:'m',en:'microphone',icon:'🎤'},
 'rádio':{g:'m',en:'radio',icon:'📻'},
 bola:{g:'f',en:'ball',icon:'🏐'},
 dado:{g:'m',en:'dice',icon:'🎲'},
 xadrez:{g:'m',en:'chess',icon:'♟️'},
 videogame:{g:'m',en:'video game',icon:'🎮'},
 pipa:{g:'f',en:'kite',icon:'🪁'},               // a pipa (São Paulo and most of Brazil); also papagaio in some regions
 brinquedo:{g:'m',en:'toy',icon:'🧸'},
 'troféu':{g:'m',en:'trophy',icon:'🏆'},
 medalha:{g:'f',en:'medal',icon:'🏅'},
 // --- Carga 13: aventuras (nocol: people and creatures drawn as people get no colour orders) ---
 fantasma:{g:'m',en:'ghost',icon:'👻'},
 'robô':{g:'m',en:'robot',icon:'🤖'},
 coroa:{g:'f',en:'crown',icon:'👑'},
 espada:{g:'f',en:'sword',icon:'🗡️'},
 'dragão':{g:'m',en:'dragon',icon:'🐉'},
 monstro:{g:'m',en:'monster',icon:'👾'},
 anjo:{g:'m',en:'angel',icon:'👼',nocol:1},
 princesa:{g:'f',en:'princess',icon:'👸',nocol:1},
 bruxa:{g:'f',en:'witch',icon:'🧙‍♀️',nocol:1},
 sereia:{g:'f',en:'mermaid',icon:'🧜‍♀️',nocol:1},
 vampiro:{g:'m',en:'vampire',icon:'🧛',nocol:1},
 zumbi:{g:'m',en:'zombie',icon:'🧟',nocol:1},
 'unicórnio':{g:'m',en:'unicorn',icon:'🦄'},
 diamante:{g:'m',en:'diamond',icon:'💎'},
 escudo:{g:'m',en:'shield',icon:'🛡️'},
 arco:{g:'m',en:'bow (for arrows)',icon:'🏹'},
 caveira:{g:'f',en:'skull',icon:'💀'},
 bomba:{g:'f',en:'bomb',icon:'💣'},
 lobo:{g:'m',en:'wolf',icon:'🐺'},
 dinossauro:{g:'m',en:'dinosaur',icon:'🦕'},
 // --- Carga 12: ferramentas e coisas de casa ---
 martelo:{g:'m',en:'hammer',icon:'🔨'},
 serrote:{g:'m',en:'saw',icon:'🪚'},
 machado:{g:'m',en:'axe',icon:'🪓'},
 parafuso:{g:'m',en:'screw; bolt',icon:'🔩'},
 ferramenta:{g:'f',en:'tool',icon:'🛠️'},
 'ímã':{g:'m',en:'magnet',icon:'🧲'},
 balde:{g:'m',en:'bucket',icon:'🪣'},
 esponja:{g:'f',en:'sponge',icon:'🧽'},
 sabonete:{g:'m',en:'soap (a bar)',icon:'🧼'},
 frigideira:{g:'f',en:'frying pan',icon:'🍳'},
 bule:{g:'m',en:'teapot',icon:'🫖'},
 tigela:{g:'f',en:'bowl',icon:'🥣'},
 agulha:{g:'f',en:'needle',icon:'🪡'},
 'lã':{g:'f',en:'wool, yarn',icon:'🧶'},
 cesta:{g:'f',en:'basket',icon:'🧺'},
 extintor:{g:'m',en:'fire extinguisher',icon:'🧯'},
 ratoeira:{g:'f',en:'mousetrap',icon:'🪤'},
 tijolo:{g:'m',en:'brick',icon:'🧱'},
 lupa:{g:'f',en:'magnifying glass',icon:'🔍'},
 'termômetro':{g:'m',en:'thermometer',icon:'🌡️'}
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

/* Estelar: Português — the Verbos world's content (Atirador, ROADMAP V; plan docs/plans/V_VERBOS_PLAN.md).
   Pure data → window.ESTELAR_CONTENT.verbs. Read by js/game/grammar.js (forms) and questions.js (genVerb).
   Present tense only. Persons: eu · você / ele / ela · nós · vocês / eles / elas (keys eu, ele, nos, eles).
   Tu and vós are not taught. A gente takes the ele form (item field ag:1).
   VERBS: infinitive → en (English), irr (an irregular verb's four forms, in PERSONS order), note (English, Por quê?).
     A verb without irr is regular: its group is its ending (-ar / -er / -ir) and RULES gives its endings.
   ITEMS: one gap sentence each:
     id    saved in the attempt log (question key 'V:'+id): never rename or reuse one
     u     the unit it was written for (a step prefers its own unit's sentences)
     v, p  the verb and the person; the answer and the tiles are computed (the same verb's other persons)
     s     the sentence; {_} = the gap. The subject is written before the gap, in the same clause (content-tested)
     subj  the subject as written, when it isn't a plain pronoun (names, nouns, a gente, a Ana e eu…)
     ag    1 = the subject is a gente (ele form; the nós form is the likeliest wrong tile)
     en    a natural English translation
     why   optional extra English line for Por quê?
   Memory items (forms): a regular verb 'vb:<ar|er|ir>:<person>' (the ending rule); an irregular verb
   'vb:<verb>:<person>' (each form its own fact). */
(function(){
'use strict';
const PERSONS={
 eu:{label:'eu',en:'I',pron:['eu']},
 ele:{label:'você / ele / ela',en:'you / he / she',pron:['você','ele','ela']},
 nos:{label:'nós',en:'we',pron:['nós']},
 eles:{label:'vocês / eles / elas',en:'you all / they',pron:['vocês','eles','elas']}
};
const ORDER=['eu','ele','nos','eles'];
const PRON_EN={eu:'I','você':'you',ele:'he',ela:'she','nós':'we','vocês':'you, plural',eles:'they',elas:'they, all women'};
const RULES={
 ar:{name:'-ar',end:['o','a','amos','am']},
 er:{name:'-er',end:['o','e','emos','em']},
 ir:{name:'-ir',end:['o','e','imos','em']}
};
const VERBS={
 falar:{en:'to speak'},morar:{en:'to live (somewhere)'},trabalhar:{en:'to work'},
 gostar:{en:'to like',note:'Gostar always takes de: gostar de café, gostar de você.'},
 estudar:{en:'to study'},precisar:{en:'to need',note:'Before a noun, precisar takes de: preciso de ajuda.'},
 comprar:{en:'to buy'},chegar:{en:'to arrive'},tomar:{en:'to drink / to take'},jogar:{en:'to play (a game or sport)'},
 cozinhar:{en:'to cook'},ajudar:{en:'to help'},acordar:{en:'to wake up'},jantar:{en:'to have dinner'},
 comer:{en:'to eat'},beber:{en:'to drink'},viver:{en:'to live'},aprender:{en:'to learn'},escrever:{en:'to write'},
 correr:{en:'to run'},vender:{en:'to sell'},
 abrir:{en:'to open'},assistir:{en:'to watch',note:'In everyday Brazilian speech: assistir TV, assistir o jogo. Careful writing adds a: assistir à TV.'},
 decidir:{en:'to decide'},dividir:{en:'to split / to share'},discutir:{en:'to argue / to discuss'},
 partir:{en:'to cut (a cake) / to leave',note:'Partir o bolo = cut the cake. Partir also means "to leave", a bit formal (people usually say sair).'}
};
const ITEMS=[
 // Verbos 1 · -ar · eu
 {id:'v1-falar-eu-1',u:'v1',v:'falar',p:'eu',s:'Eu {_} português em casa.',en:'I speak Portuguese at home.'},
 {id:'v1-comprar-eu-1',u:'v1',v:'comprar',p:'eu',s:'Eu {_} pão todo dia.',en:'I buy bread every day.'},
 {id:'v1-cozinhar-eu-1',u:'v1',v:'cozinhar',p:'eu',s:'Eu {_} o jantar hoje.',en:"I'm cooking dinner tonight."},
 {id:'v1-gostar-eu-1',u:'v1',v:'gostar',p:'eu',s:'Eu {_} de música brasileira.',en:'I like Brazilian music.'},
 {id:'v1-morar-eu-1',u:'v1',v:'morar',p:'eu',s:'Eu {_} num apartamento pequeno.',en:'I live in a small apartment.'},
 {id:'v1-trabalhar-eu-1',u:'v1',v:'trabalhar',p:'eu',s:'Eu {_} de segunda a sexta.',en:'I work Monday to Friday.'},
 {id:'v1-estudar-eu-1',u:'v1',v:'estudar',p:'eu',s:'Eu {_} português com um aplicativo.',en:'I study Portuguese with an app.'},
 {id:'v1-acordar-eu-1',u:'v1',v:'acordar',p:'eu',s:'Eu {_} às seis da manhã.',en:'I wake up at six in the morning.'},
 {id:'v1-precisar-eu-1',u:'v1',v:'precisar',p:'eu',s:'Eu {_} de um café.',en:'I need a coffee.'},
 // Verbos 1 · -ar · você / ele / ela
 {id:'v1-morar-ele-1',u:'v1',v:'morar',p:'ele',s:'Você {_} perto daqui?',en:'Do you live near here?'},
 {id:'v1-trabalhar-ele-1',u:'v1',v:'trabalhar',p:'ele',s:'Ela {_} num hospital.',en:'She works at a hospital.'},
 {id:'v1-chegar-ele-1',u:'v1',v:'chegar',p:'ele',s:'Ele sempre {_} atrasado.',en:'He always arrives late.'},
 {id:'v1-ajudar-ele-1',u:'v1',v:'ajudar',p:'ele',s:'Você me {_}?',en:'Can you help me?'},
 {id:'v1-cozinhar-ele-1',u:'v1',v:'cozinhar',p:'ele',s:'Ela {_} muito bem.',en:'She cooks really well.'},
 {id:'v1-jogar-ele-1',u:'v1',v:'jogar',p:'ele',s:'Ele {_} futebol com os amigos.',en:'He plays football with his friends.'},
 {id:'v1-gostar-ele-1',u:'v1',v:'gostar',p:'ele',s:'Você {_} de chocolate?',en:'Do you like chocolate?'},
 {id:'v1-falar-ele-1',u:'v1',v:'falar',p:'ele',s:'Ela {_} inglês e espanhol.',en:'She speaks English and Spanish.'},
 {id:'v1-tomar-ele-1',u:'v1',v:'tomar',p:'ele',s:'Ele {_} café sem açúcar.',en:'He drinks coffee without sugar.'},
 // Verbos 1 · -ar · nós
 {id:'v1-gostar-nos-1',u:'v1',v:'gostar',p:'nos',s:'Nós {_} muito de café.',en:'We really like coffee.'},
 {id:'v1-tomar-nos-1',u:'v1',v:'tomar',p:'nos',s:'Nós {_} café da manhã juntos.',en:'We have breakfast together.'},
 {id:'v1-morar-nos-1',u:'v1',v:'morar',p:'nos',s:'Nós {_} no centro da cidade.',en:'We live downtown.'},
 {id:'v1-jantar-nos-1',u:'v1',v:'jantar',p:'nos',s:'Nós {_} às oito.',en:'We have dinner at eight.'},
 {id:'v1-precisar-nos-1',u:'v1',v:'precisar',p:'nos',s:'Nós {_} de mais tempo.',en:'We need more time.'},
 {id:'v1-jogar-nos-1',u:'v1',v:'jogar',p:'nos',s:'Nós {_} vôlei na praia.',en:'We play volleyball on the beach.'},
 {id:'v1-estudar-nos-1',u:'v1',v:'estudar',p:'nos',s:'Nós {_} juntos na biblioteca.',en:'We study together in the library.'},
 {id:'v1-trabalhar-nos-1',u:'v1',v:'trabalhar',p:'nos',s:'Nós {_} em casa hoje.',en:"We're working from home today."},
 {id:'v1-comprar-nos-1',u:'v1',v:'comprar',p:'nos',s:'Nós {_} frutas na feira.',en:'We buy fruit at the street market.'},
 // Verbos 1 · -ar · vocês / eles / elas
 {id:'v1-estudar-eles-1',u:'v1',v:'estudar',p:'eles',s:'Eles {_} inglês à noite.',en:'They study English at night.'},
 {id:'v1-precisar-eles-1',u:'v1',v:'precisar',p:'eles',s:'Vocês {_} de ajuda?',en:'Do you need help?'},
 {id:'v1-jogar-eles-1',u:'v1',v:'jogar',p:'eles',s:'Elas {_} futebol no sábado.',en:'They play football on Saturdays.'},
 {id:'v1-morar-eles-1',u:'v1',v:'morar',p:'eles',s:'Eles {_} no Rio.',en:'They live in Rio.'},
 {id:'v1-falar-eles-1',u:'v1',v:'falar',p:'eles',s:'Vocês {_} muito rápido!',en:'You speak really fast!'},
 {id:'v1-acordar-eles-1',u:'v1',v:'acordar',p:'eles',s:'Elas {_} cedo para trabalhar.',en:'They wake up early for work.'},
 {id:'v1-ajudar-eles-1',u:'v1',v:'ajudar',p:'eles',s:'Eles {_} a mãe em casa.',en:'They help their mother at home.'},
 {id:'v1-trabalhar-eles-1',u:'v1',v:'trabalhar',p:'eles',s:'Vocês {_} aqui perto?',en:'Do you work near here?'},
 {id:'v1-chegar-eles-1',u:'v1',v:'chegar',p:'eles',s:'Elas {_} amanhã de manhã.',en:'They arrive tomorrow morning.'},
 // Verbos 2 · -er · eu
 {id:'v2-comer-eu-1',u:'v2',v:'comer',p:'eu',s:'Eu {_} arroz e feijão todo dia.',en:'I eat rice and beans every day.'},
 {id:'v2-correr-eu-1',u:'v2',v:'correr',p:'eu',s:'Eu {_} no parque de manhã.',en:'I run in the park in the morning.'},
 {id:'v2-aprender-eu-1',u:'v2',v:'aprender',p:'eu',s:'Eu {_} uma palavra nova por dia.',en:'I learn a new word a day.'},
 {id:'v2-beber-eu-1',u:'v2',v:'beber',p:'eu',s:'Eu {_} muita água.',en:'I drink a lot of water.'},
 {id:'v2-escrever-eu-1',u:'v2',v:'escrever',p:'eu',s:'Eu {_} no meu caderno.',en:'I write in my notebook.'},
 {id:'v2-vender-eu-1',u:'v2',v:'vender',p:'eu',s:'Eu {_} bolos em casa.',en:'I sell cakes from home.'},
 // Verbos 2 · -er · você / ele / ela
 {id:'v2-beber-ele-1',u:'v2',v:'beber',p:'ele',s:'Você {_} café?',en:'Do you drink coffee?'},
 {id:'v2-escrever-ele-1',u:'v2',v:'escrever',p:'ele',s:'Ela {_} cartas para a avó.',en:'She writes letters to her grandma.'},
 {id:'v2-correr-ele-1',u:'v2',v:'correr',p:'ele',s:'Ele {_} muito rápido.',en:'He runs really fast.'},
 {id:'v2-comer-ele-1',u:'v2',v:'comer',p:'ele',s:'Você {_} carne?',en:'Do you eat meat?'},
 {id:'v2-vender-ele-1',u:'v2',v:'vender',p:'ele',s:'Ela {_} roupas na internet.',en:'She sells clothes online.'},
 {id:'v2-viver-ele-1',u:'v2',v:'viver',p:'ele',s:'Ele {_} sozinho.',en:'He lives alone.'},
 // Verbos 2 · -er · nós
 {id:'v2-viver-nos-1',u:'v2',v:'viver',p:'nos',s:'Nós {_} em Salvador.',en:'We live in Salvador.'},
 {id:'v2-beber-nos-1',u:'v2',v:'beber',p:'nos',s:'Nós {_} água com gás.',en:'We drink sparkling water.'},
 {id:'v2-comer-nos-1',u:'v2',v:'comer',p:'nos',s:'Nós {_} pizza no domingo.',en:'We eat pizza on Sundays.'},
 {id:'v2-aprender-nos-1',u:'v2',v:'aprender',p:'nos',s:'Nós {_} muito nessa aula.',en:'We learn a lot in this class.'},
 {id:'v2-correr-nos-1',u:'v2',v:'correr',p:'nos',s:'Nós {_} juntos na praia.',en:'We run together on the beach.'},
 // Verbos 2 · -er · vocês / eles / elas
 {id:'v2-aprender-eles-1',u:'v2',v:'aprender',p:'eles',s:'Eles {_} rápido.',en:'They learn fast.'},
 {id:'v2-vender-eles-1',u:'v2',v:'vender',p:'eles',s:'Vocês {_} frutas na feira?',en:'Do you sell fruit at the street market?'},
 {id:'v2-escrever-eles-1',u:'v2',v:'escrever',p:'eles',s:'Elas {_} e-mails o dia todo.',en:'They write emails all day.'},
 {id:'v2-viver-eles-1',u:'v2',v:'viver',p:'eles',s:'Eles {_} no interior.',en:'They live in the countryside.'},
 {id:'v2-beber-eles-1',u:'v2',v:'beber',p:'eles',s:'Vocês {_} cerveja?',en:'Do you drink beer?'},
 {id:'v2-comer-eles-1',u:'v2',v:'comer',p:'eles',s:'Elas {_} salada no almoço.',en:'They eat salad for lunch.'},
 // Verbos 2 · -ir · eu
 {id:'v2-assistir-eu-1',u:'v2',v:'assistir',p:'eu',s:'Eu {_} TV à noite.',en:'I watch TV at night.'},
 {id:'v2-decidir-eu-1',u:'v2',v:'decidir',p:'eu',s:'Eu {_} tudo sozinho.',en:'I decide everything on my own.'},
 {id:'v2-abrir-eu-1',u:'v2',v:'abrir',p:'eu',s:'Eu {_} a janela de manhã.',en:'I open the window in the morning.'},
 {id:'v2-dividir-eu-1',u:'v2',v:'dividir',p:'eu',s:'Eu {_} o meu lanche com você.',en:"I'll share my snack with you."},
 {id:'v2-discutir-eu-1',u:'v2',v:'discutir',p:'eu',s:'Eu nunca {_} com ninguém.',en:'I never argue with anybody.'},
 // Verbos 2 · -ir · você / ele / ela
 {id:'v2-abrir-ele-1',u:'v2',v:'abrir',p:'ele',s:'Ele {_} a janela.',en:'He opens the window.'},
 {id:'v2-abrir-ele-2',u:'v2',v:'abrir',p:'ele',s:'Ela {_} a porta para mim.',en:'She opens the door for me.'},
 {id:'v2-assistir-ele-1',u:'v2',v:'assistir',p:'ele',s:'Você {_} futebol na TV?',en:'Do you watch football on TV?'},
 {id:'v2-decidir-ele-1',u:'v2',v:'decidir',p:'ele',s:'Ela {_} rápido.',en:'She decides fast.'},
 {id:'v2-dividir-ele-1',u:'v2',v:'dividir',p:'ele',s:'Ele {_} o quarto com o irmão.',en:'He shares a room with his brother.'},
 {id:'v2-partir-ele-1',u:'v2',v:'partir',p:'ele',s:'Você {_} o bolo?',en:'Will you cut the cake?'},
 // Verbos 2 · -ir · nós
 {id:'v2-partir-nos-1',u:'v2',v:'partir',p:'nos',s:'Nós {_} o bolo agora.',en:"We're cutting the cake now."},
 {id:'v2-dividir-nos-1',u:'v2',v:'dividir',p:'nos',s:'Nós {_} a conta.',en:'We split the bill.'},
 {id:'v2-abrir-nos-1',u:'v2',v:'abrir',p:'nos',s:'Nós {_} as janelas de manhã.',en:'We open the windows in the morning.'},
 {id:'v2-assistir-nos-1',u:'v2',v:'assistir',p:'nos',s:'Nós {_} um filme toda sexta.',en:'We watch a film every Friday.'},
 {id:'v2-decidir-nos-1',u:'v2',v:'decidir',p:'nos',s:'Nós {_} juntos.',en:'We decide together.'},
 // Verbos 2 · -ir · vocês / eles / elas
 {id:'v2-dividir-eles-1',u:'v2',v:'dividir',p:'eles',s:'Vocês {_} a conta?',en:'Do you split the bill?'},
 {id:'v2-discutir-eles-1',u:'v2',v:'discutir',p:'eles',s:'Eles sempre {_} sobre futebol.',en:'They always argue about football.'},
 {id:'v2-abrir-eles-1',u:'v2',v:'abrir',p:'eles',s:'Elas {_} a loja às nove.',en:'They open the shop at nine.'},
 {id:'v2-assistir-eles-1',u:'v2',v:'assistir',p:'eles',s:'Vocês {_} séries juntos?',en:'Do you watch series together?'},
 {id:'v2-decidir-eles-1',u:'v2',v:'decidir',p:'eles',s:'Eles {_} na hora.',en:'They decide on the spot.'},
 // Verbos 3 · Quem faz? · -ar
 {id:'v3-acordar-eu-1',u:'v3',v:'acordar',p:'eu',s:'No sábado, eu {_} tarde.',en:'On Saturdays I wake up late.'},
 {id:'v3-comprar-eu-1',u:'v3',v:'comprar',p:'eu',s:'Depois da aula, eu {_} pão na padaria.',en:'After class I buy bread at the bakery.'},
 {id:'v3-falar-eu-1',u:'v3',v:'falar',p:'eu',s:'Com os meus amigos, eu {_} inglês.',en:'With my friends I speak English.'},
 {id:'v3-falar-ele-1',u:'v3',v:'falar',p:'ele',subj:'A gente',ag:1,s:'A gente {_} português em casa.',en:'We speak Portuguese at home.'},
 {id:'v3-falar-ele-2',u:'v3',v:'falar',p:'ele',subj:'A professora',s:'A professora {_} devagar.',en:'The teacher speaks slowly.'},
 {id:'v3-gostar-ele-1',u:'v3',v:'gostar',p:'ele',subj:'Todo mundo',s:'Todo mundo {_} de pizza.',en:'Everybody likes pizza.'},
 {id:'v3-jantar-ele-1',u:'v3',v:'jantar',p:'ele',subj:'A gente',ag:1,s:'A gente {_} às sete.',en:'We have dinner at seven.'},
 {id:'v3-trabalhar-ele-1',u:'v3',v:'trabalhar',p:'ele',subj:'O meu chefe',s:'O meu chefe {_} muito.',en:'My boss works a lot.'},
 {id:'v3-morar-nos-1',u:'v3',v:'morar',p:'nos',subj:'A Ana e eu',s:'A Ana e eu {_} juntas.',en:'Ana and I live together.'},
 {id:'v3-trabalhar-nos-1',u:'v3',v:'trabalhar',p:'nos',subj:'Eu e você',s:'Eu e você {_} bem juntos.',en:'You and I work well together.'},
 {id:'v3-jogar-nos-1',u:'v3',v:'jogar',p:'nos',subj:'O Pedro e eu',s:'O Pedro e eu {_} no mesmo time.',en:'Pedro and I play on the same team.'},
 {id:'v3-morar-eles-1',u:'v3',v:'morar',p:'eles',subj:'Meus pais',s:'Meus pais {_} no interior.',en:'My parents live in the countryside.'},
 {id:'v3-acordar-eles-1',u:'v3',v:'acordar',p:'eles',subj:'Você e o Pedro',s:'Você e o Pedro {_} cedo?',en:'Do you and Pedro wake up early?'},
 {id:'v3-jogar-eles-1',u:'v3',v:'jogar',p:'eles',subj:'Os meninos',s:'Os meninos {_} bola na rua.',en:'The boys play ball in the street.'},
 {id:'v3-estudar-eles-1',u:'v3',v:'estudar',p:'eles',subj:'O João e a Maria',s:'O João e a Maria {_} na mesma escola.',en:'João and Maria go to the same school.'},
 // Verbos 3 · Quem faz? · -er
 {id:'v3-comer-eu-1',u:'v3',v:'comer',p:'eu',s:'De manhã, eu {_} pão com manteiga.',en:'In the morning I eat bread and butter.'},
 {id:'v3-beber-eu-1',u:'v3',v:'beber',p:'eu',s:'Em casa, eu só {_} água.',en:'At home I only drink water.'},
 {id:'v3-aprender-eu-1',u:'v3',v:'aprender',p:'eu',s:'No Brasil, eu {_} muito.',en:'In Brazil I learn a lot.'},
 {id:'v3-comer-ele-1',u:'v3',v:'comer',p:'ele',subj:'Meu cachorro',s:'Meu cachorro {_} tudo!',en:'My dog eats everything!'},
 {id:'v3-viver-ele-1',u:'v3',v:'viver',p:'ele',subj:'Minha irmã',s:'Minha irmã {_} em São Paulo.',en:'My sister lives in São Paulo.'},
 {id:'v3-beber-ele-1',u:'v3',v:'beber',p:'ele',subj:'A gente',ag:1,s:'A gente {_} pouco café.',en:"We don't drink much coffee."},
 {id:'v3-vender-ele-1',u:'v3',v:'vender',p:'ele',subj:'O padeiro',s:'O padeiro {_} pão quentinho.',en:'The baker sells warm bread.'},
 {id:'v3-correr-nos-1',u:'v3',v:'correr',p:'nos',subj:'A Bia e eu',s:'A Bia e eu {_} na praia.',en:'Bia and I run on the beach.'},
 {id:'v3-viver-nos-1',u:'v3',v:'viver',p:'nos',subj:'Minha família e eu',s:'Minha família e eu {_} em Recife.',en:'My family and I live in Recife.'},
 {id:'v3-aprender-nos-1',u:'v3',v:'aprender',p:'nos',subj:'Você e eu',s:'Você e eu {_} rápido!',en:'You and I learn fast!'},
 {id:'v3-escrever-eles-1',u:'v3',v:'escrever',p:'eles',subj:'Minhas amigas',s:'Minhas amigas me {_} todo dia.',en:'My friends write to me every day.'},
 {id:'v3-aprender-eles-1',u:'v3',v:'aprender',p:'eles',subj:'Os alunos',s:'Os alunos {_} muito.',en:'The students learn a lot.'},
 {id:'v3-viver-eles-1',u:'v3',v:'viver',p:'eles',subj:'Meus avós',s:'Meus avós {_} numa fazenda.',en:'My grandparents live on a farm.'},
 // Verbos 3 · Quem faz? · -ir
 {id:'v3-assistir-eu-1',u:'v3',v:'assistir',p:'eu',s:'À noite, eu {_} um filme.',en:'At night I watch a film.'},
 {id:'v3-decidir-eu-1',u:'v3',v:'decidir',p:'eu',s:'Na minha casa, eu {_} o jantar.',en:'In my house I decide what we have for dinner.'},
 {id:'v3-abrir-eu-1',u:'v3',v:'abrir',p:'eu',s:'Toda manhã, eu {_} as janelas.',en:'Every morning I open the windows.'},
 {id:'v3-abrir-ele-1',u:'v3',v:'abrir',p:'ele',subj:'A gente',ag:1,s:'A gente {_} a janela à noite.',en:'We open the window at night.'},
 {id:'v3-abrir-ele-2',u:'v3',v:'abrir',p:'ele',subj:'O mercado',s:'O mercado {_} às oito.',en:'The market opens at eight.'},
 {id:'v3-dividir-ele-1',u:'v3',v:'dividir',p:'ele',subj:'A gente',ag:1,s:'A gente {_} a conta.',en:'We split the bill.'},
 {id:'v3-assistir-ele-1',u:'v3',v:'assistir',p:'ele',subj:'Todo mundo',s:'Todo mundo {_} o jogo na TV.',en:'Everybody watches the game on TV.'},
 {id:'v3-dividir-nos-1',u:'v3',v:'dividir',p:'nos',subj:'Eu e você',s:'Eu e você {_} a conta.',en:'You and I split the bill.'},
 {id:'v3-assistir-nos-1',u:'v3',v:'assistir',p:'nos',subj:'A Ana e eu',s:'A Ana e eu {_} séries juntas.',en:'Ana and I watch series together.'},
 {id:'v3-discutir-nos-1',u:'v3',v:'discutir',p:'nos',subj:'Meu irmão e eu',s:'Meu irmão e eu {_} sobre tudo.',en:'My brother and I argue about everything.'},
 {id:'v3-discutir-eles-1',u:'v3',v:'discutir',p:'eles',subj:'Os meus vizinhos',s:'Os meus vizinhos {_} muito.',en:'My neighbours argue a lot.'},
 {id:'v3-abrir-eles-1',u:'v3',v:'abrir',p:'eles',subj:'As lojas',s:'As lojas {_} às dez.',en:'The shops open at ten.'},
 {id:'v3-partir-eles-1',u:'v3',v:'partir',p:'eles',subj:'Você e a Bia',s:'Você e a Bia {_} o bolo?',en:'Are you and Bia cutting the cake?'}
];
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.verbs={PERSONS,ORDER,PRON_EN,RULES,VERBS,ITEMS};
})();

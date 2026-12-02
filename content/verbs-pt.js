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
 cozinhar:{en:'to cook'},ajudar:{en:'to help'},acordar:{en:'to wake up'},jantar:{en:'to have dinner'}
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
 {id:'v1-chegar-eles-1',u:'v1',v:'chegar',p:'eles',s:'Elas {_} amanhã de manhã.',en:'They arrive tomorrow morning.'}
];
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.verbs={PERSONS,ORDER,PRON_EN,RULES,VERBS,ITEMS};
})();

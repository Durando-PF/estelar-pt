/* Estelar: Português — weapon charging (CH, plan docs/plans/CH_WEAPON_CHARGE_PLAN.md): see the English, write the Portuguese.
   Pure data → window.ESTELAR_CONTENT.charge. Read by js/charge.js (checker) and js/game/charge.js. Only with ?dev for now.
   STEPS: the steps that charge; AT: after which questions of the run.
   ITEMS: id  the Verbos sentence it belongs to (a verbs-pt.js item) or its own id; memory 'say:<id>': never rename or reuse
     base   a changed sentence: the Verbos sentence it changes (asked from the next real day)
     v, p   verb and person: the verb's other forms, put into the accepted answers, are known mistakes
     en     shown · cue a short extra (who) · pt the sentence shown and read aloud
     ok     accepted answers as patterns, without eu: {a|b|} = one of these. Case, accents and punctuation don't matter;
            num = em um, pra = para, pro = para o, dum = de um; polite words before / after are ignored
     bad    [pattern, why]: known mistakes. Anything else is "not understood", never called wrong
     x      extra word tiles
   NOT checked by a native speaker yet: docs/CARREGAR_FRASES.md. */
(function(){
'use strict';
const DE='precisar and gostar need <b>de</b> here.';
const ITEMS=[
 {id:'v1-falar-eu-1',v:'falar',p:'eu',en:'I speak Portuguese at home.',pt:'Eu falo português em casa.',ok:['falo portugues em casa','em casa {eu |}falo portugues'],bad:[['falo portugues na casa','At home is <b>em casa</b>, without <i>a</i>.']],x:['na','fala']},
 {id:'v1-comprar-eu-1',v:'comprar',p:'eu',en:'I buy bread every day.',pt:'Eu compro pão todo dia.',ok:['compro pao {todo dia|todos os dias}'],x:['compra','dias']},
 {id:'v1-gostar-eu-1',v:'gostar',p:'eu',en:'I like Brazilian music.',pt:'Eu gosto de música brasileira.',ok:['gosto de musica brasileira'],bad:[['gosto musica brasileira',DE],['gosto {de |}musica brasileiro','Música is feminine: <b>brasileira</b>.']],x:['gosta','brasileiro']},
 {id:'v1-morar-eu-1',v:'morar',p:'eu',en:'I live in a small apartment.',pt:'Eu moro num apartamento pequeno.',ok:['moro em um {apartamento pequeno|pequeno apartamento}'],bad:[['moro em uma apartamento {pequeno|pequena}','Apartamento is masculine: <b>num</b>.'],['moro um apartamento pequeno','Morar needs <b>em</b>: em + um = num.']],x:['numa','mora']},
 {id:'v1-trabalhar-eu-1',v:'trabalhar',p:'eu',en:'I work Monday to Friday.',pt:'Eu trabalho de segunda a sexta.',ok:['trabalho de segunda {a|ate} sexta'],x:['trabalha','em']},
 {id:'v1-estudar-eu-1',v:'estudar',p:'eu',en:'I study Portuguese with an app.',pt:'Eu estudo português com um aplicativo.',ok:['estudo portugues {com um|em um|por um} {aplicativo|app}'],bad:[['estudo portugues {com|em|por} uma {aplicativo|app}','Aplicativo is masculine: <b>um</b>.']],x:['uma','estuda']},
 {id:'v1-acordar-eu-1',v:'acordar',p:'eu',en:'I wake up at six in the morning.',pt:'Eu acordo às seis da manhã.',ok:['{acordo|me levanto} {as|a} seis {horas |}da manha'],bad:[['acordo em seis {da|na} manha','At six is <b>às seis</b>.'],['acordo {as|a} seis {horas |}na manha','After a time: <b>da manhã</b>.']],x:['na','em']},
 {id:'v1-precisar-eu-1',v:'precisar',p:'eu',en:'I need a coffee.',pt:'Eu preciso de um café.',ok:['preciso de um cafe'],bad:[['preciso um cafe',DE],['preciso {de |}uma cafe','Café is masculine: <b>um</b> café.']],x:['uma','precisa']},
 {id:'v1-morar-ele-1',v:'morar',p:'ele',en:'Do you live near here?',cue:'one person',pt:'Você mora perto daqui?',ok:['{voce |}mora {perto daqui|aqui perto}'],bad:[['{voce |}mora perto {aqui|de aqui}','Near here: <b>perto daqui</b> (de + aqui).']],x:['moro','de']},
 {id:'v1-trabalhar-ele-1',v:'trabalhar',p:'ele',en:'She works at a hospital.',pt:'Ela trabalha num hospital.',ok:['ela trabalha {em um|no} hospital'],bad:[['ela trabalha em uma hospital','Hospital is masculine: <b>num</b>.'],['ela trabalha a um hospital','Place = <b>em</b>: em + um = num.']],x:['numa','trabalho']},
 {id:'v1-chegar-ele-1',v:'chegar',p:'ele',en:'He always arrives late.',pt:'Ele sempre chega atrasado.',ok:['ele {sempre chega|chega sempre} {atrasado|tarde}'],bad:[['ele {sempre chega|chega sempre} atrasada','Ele → <b>atrasado</b>.']],x:['atrasada','chego']},
 {id:'v1-ajudar-ele-1',v:'ajudar',p:'ele',en:'Can you help me?',cue:'one person',pt:'Você me ajuda?',ok:['{voce |}me ajuda','{voce |}pode me ajudar'],x:['ajudo','eu']},
 {id:'v1-cozinhar-ele-1',v:'cozinhar',p:'ele',en:'She cooks really well.',pt:'Ela cozinha muito bem.',ok:['ela cozinha {muito bem|bem demais|super bem}'],bad:[['ela cozinha muito {bom|boa}','How she cooks: <b>bem</b>.']],x:['boa','cozinho']},
 {id:'v1-jogar-ele-1',v:'jogar',p:'ele',en:'He plays football with his friends.',pt:'Ele joga futebol com os amigos.',ok:['ele joga {futebol|bola} com {os amigos|os amigos dele|seus amigos|os seus amigos}'],bad:[['ele {brinca|toca} futebol com {os|seus} amigos','Play a sport: <b>jogar</b>.']],x:['toca','jogo']},
 {id:'v1-gostar-ele-1',v:'gostar',p:'ele',en:'Do you like chocolate?',cue:'one person',pt:'Você gosta de chocolate?',ok:['{voce |}gosta de chocolate'],bad:[['{voce |}gosta chocolate',DE]],x:['gosto','um']},
 {id:'v1-falar-ele-1',v:'falar',p:'ele',en:'She speaks English and Spanish.',pt:'Ela fala inglês e espanhol.',ok:['ela fala {ingles e espanhol|espanhol e ingles}'],x:['falo','em']},
 {id:'v1-tomar-ele-1',v:'tomar',p:'ele',en:'He drinks coffee without sugar.',pt:'Ele toma café sem açúcar.',ok:['ele {toma|bebe} {um |}cafe sem acucar'],bad:[['ele {toma|bebe} {um |}cafe com acucar','Without = <b>sem</b>.']],x:['com','tomo']},
 {id:'v1-estudar-eles-1',v:'estudar',p:'eles',en:'They study English at night.',pt:'Eles estudam inglês à noite.',ok:['{eles|elas} estudam ingles {a|de} noite'],bad:[['{eles|elas} estudam ingles na noite','At night: <b>à noite</b>.']],x:['na','estuda']},
 {id:'v1-morar-eles-1',v:'morar',p:'eles',en:'They live in Rio.',pt:'Eles moram no Rio.',ok:['{eles|elas} moram no rio{ de janeiro|}'],bad:[['{eles|elas} moram em rio{ de janeiro|}','O Rio: em + o = <b>no</b> Rio.']],x:['em','mora']},
 {id:'v1-acordar-eles-1',v:'acordar',p:'eles',en:'They wake up early for work.',cue:'women',pt:'Elas acordam cedo para trabalhar.',ok:['elas acordam cedo {para trabalhar|para o trabalho}'],bad:[['elas acordam cedo por trabalhar','For a purpose: <b>para</b>.']],x:['por','acorda']},
 {id:'say-precisar-1',base:'v1-precisar-eu-1',v:'precisar',p:'eu',en:'I need help.',pt:'Eu preciso de ajuda.',ok:['preciso de ajuda'],bad:[['preciso ajuda',DE]],x:['um','precisa']},
 {id:'say-gostar-1',base:'v1-gostar-eu-1',v:'gostar',p:'eu',en:'I like chocolate.',pt:'Eu gosto de chocolate.',ok:['gosto de chocolate'],bad:[['gosto chocolate',DE]],x:['gosta','um']},
 {id:'say-morar-1',base:'v1-morar-ele-1',v:'morar',p:'ele',en:'She lives near here.',pt:'Ela mora perto daqui.',ok:['ela mora {perto daqui|aqui perto}'],bad:[['ela mora perto {aqui|de aqui}','Near here: <b>perto daqui</b> (de + aqui).']],x:['moro','de']},
 {id:'say-falar-1',base:'v1-falar-ele-1',v:'falar',p:'ele',en:'Do you speak English?',cue:'one person',pt:'Você fala inglês?',ok:['{voce |}fala ingles'],x:['falo','em']},
 {id:'say-trabalhar-1',base:'v1-trabalhar-ele-1',v:'trabalhar',p:'eles',en:'They work at a hospital.',pt:'Eles trabalham num hospital.',ok:['{eles|elas} trabalham {em um|no} hospital'],bad:[['{eles|elas} trabalham em uma hospital','Hospital is masculine: <b>num</b>.']],x:['numa','trabalha']},
 {id:'say-tomar-1',base:'v1-tomar-ele-1',v:'tomar',p:'ele',en:'He drinks coffee with sugar.',pt:'Ele toma café com açúcar.',ok:['ele {toma|bebe} {um |}cafe com acucar'],bad:[['ele {toma|bebe} {um |}cafe sem acucar','With = <b>com</b>.']],x:['sem','tomo']}
];
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.charge={STEPS:['v1-praticar','v1-revisar'],AT:[4,6,8],ITEMS};
})();

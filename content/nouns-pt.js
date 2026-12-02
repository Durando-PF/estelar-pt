/* Estelar: Português — the Coisas world's content (Atirador, ROADMAP N; plan docs/plans/N_NOUNS_PLAN.md).
   Nouns you can't picture (o dia, a semana, o problema, a ideia), practised in sentences: meaning from context and
   gender (o / a). Pure data → window.ESTELAR_CONTENT.nouns. Read by js/game/grammar.js (forms) and questions.js (genNoun).
   pt only. Nouns with a clear picture go to Carga instead (content/objects-pt.js); a word is in one of the two, never both.
   NOUNS: noun → g ('m' = o, 'f' = a, 'c' = o / a: a person noun with both, never asked for its gender), en (English),
     note (optional English line for Por quê?: a gender that breaks the -o / -a pattern, a second meaning).
   ITEMS: one gap sentence each:
     id   saved in the attempt log (question key 'N:'+id, a gender question 'N:'+id+':g'): never rename or reuse one
     u    the unit it was written for (a step prefers its own unit's sentences)
     n    the noun; s the sentence: {_} = where the noun goes; [w] = the one word that shows the noun's gender (an article,
          a contraction, todo / toda…): a gender question asks for it (its twin in TWINS is the wrong tile). Without [w]
          the sentence is a meaning question only. In a gender sentence no other word may show the gender (no boa, novo,
          primeira…), or the question gives itself away (content-tested for common words; the native check covers the rest)
     x    wrong tiles for a meaning question: nouns of the same gender (so the article gives nothing away) that can't fit
     en   a natural English translation
   Memory items (forms): 'sb:<noun>' — meaning and gender questions record on the same item (a wrong gender is a mistake
   about that noun). Every sentence for a native check: docs/N_SUBSTANTIVOS_FRASES.md (tools/make_nouns_frases.py). */
(function(){
'use strict';
const NOUNS={
 // --- Coisas 1: o tempo ---
 dia:{g:'m',en:'day',note:'o dia: masculine although it ends in -a.'},
 vez:{g:'f',en:'time (once, twice; a turn)',note:'uma vez = once, duas vezes = twice; a vez de alguém = someone\'s turn. Time on the clock is tempo or hora.'},
 tempo:{g:'m',en:'time; weather',note:'o tempo is both time (não tenho tempo) and the weather (como está o tempo?).'},
 ano:{g:'m',en:'year'},
 noite:{g:'f',en:'night; evening'},
 hora:{g:'f',en:'hour; time (o\'clock)',note:'Está na hora = it\'s time (to do something).'},
 semana:{g:'f',en:'week'},
 minuto:{g:'m',en:'minute'},
 'mês':{g:'m',en:'month'},
 'manhã':{g:'f',en:'morning'},
 tarde:{g:'f',en:'afternoon',note:'a tarde = the afternoon; tarde without an article = late.'},
 momento:{g:'m',en:'moment'},
 fim:{g:'m',en:'end',note:'o fim de semana = the weekend.'},
 segundo:{g:'m',en:'second (of time)'},
 'começo':{g:'m',en:'beginning'},
 data:{g:'f',en:'date (on the calendar)'},
 'época':{g:'f',en:'time, period, season'},
 'século':{g:'m',en:'century'},
 feriado:{g:'m',en:'public holiday'},
 'aniversário':{g:'m',en:'birthday'}
};
/* The words that show a noun's gender, masculine first; en = what it is (Por quê?). A gender question offers the
   bracketed word and its twin. */
const TWINS=[
 ['o','a','the'],['um','uma','a / one'],['no','na','em + o / a: in, on'],['do','da','de + o / a: of, from'],
 ['ao','à','a + o / a: to, at'],['pelo','pela','por + o / a'],['todo','toda','every'],
 ['este','esta','this'],['esse','essa','this / that'],['aquele','aquela','that'],
 ['neste','nesta','em + este / esta'],['nesse','nessa','em + esse / essa'],['naquele','naquela','em + aquele / aquela: back then, in that'],
 ['deste','desta','de + este / esta'],['desse','dessa','de + esse / essa'],['daquele','daquela','de + aquele / aquela'],
 ['meu','minha','my'],['seu','sua','your'],['nosso','nossa','our']
];
const ITEMS=[
 // Coisas 1 · o tempo
 {id:'n1-dia-1',u:'n1',n:'dia',s:'Hoje é [um] {_} de sol.',x:['mês','século','ano'],en:'Today is a sunny day.'},
 {id:'n1-dia-2',u:'n1',n:'dia',s:'Ela liga para a mãe [todo] {_}.',x:['século','começo','fim'],en:'She calls her mum every day.'},
 {id:'n1-vez-1',u:'n1',n:'vez',s:'Agora é [a] {_} do Pedro jogar.',x:['data','manhã','tarde'],en:'Now it\'s Pedro\'s turn to play.'},
 {id:'n1-vez-2',u:'n1',n:'vez',s:'[Desta] {_} eu pago o jantar.',x:['data','época','manhã'],en:'This time I\'m paying for dinner.'},
 {id:'n1-tempo-1',u:'n1',n:'tempo',s:'Como está [o] {_} aí? Está chovendo?',x:['ano','fim','minuto'],en:'How\'s the weather there? Is it raining?'},
 {id:'n1-tempo-2',u:'n1',n:'tempo',s:'Eu não tenho {_} para cozinhar hoje.',x:['século','feriado','começo'],en:'I don\'t have time to cook today.'},
 {id:'n1-ano-1',u:'n1',n:'ano',s:'[O] {_} que vem eu vou para o Brasil.',x:['minuto','segundo','século'],en:'Next year I\'m going to Brazil.'},
 {id:'n1-ano-2',u:'n1',n:'ano',s:'Feliz {_} novo!',x:['feriado','minuto','momento'],en:'Happy New Year!'},
 {id:'n1-noite-1',u:'n1',n:'noite',s:'Boa {_}! Durma bem.',x:['data','época','vez'],en:'Good night! Sleep well.'},
 {id:'n1-noite-2',u:'n1',n:'noite',s:'Eu sempre leio um pouco [à] {_}, antes de dormir.',x:['data','vez','época'],en:'I always read a bit in the evening, before bed.'},
 {id:'n1-hora-1',u:'n1',n:'hora',s:'Está [na] {_} de ir embora.',x:['noite','semana','data'],en:'It\'s time to go.'},
 {id:'n1-hora-2',u:'n1',n:'hora',s:'O filme tem uma {_} e meia.',x:['data','época','vez'],en:'The film is an hour and a half long.'},
 {id:'n1-semana-1',u:'n1',n:'semana',s:'Vou viajar [na] {_} que vem.',x:['hora','vez','data'],en:'I\'m travelling next week.'},
 {id:'n1-semana-2',u:'n1',n:'semana',s:'Eu trabalho de segunda a sexta: cinco dias por {_}.',x:['noite','tarde','manhã'],en:'I work Monday to Friday: five days a week.'},
 {id:'n1-minuto-1',u:'n1',n:'minuto',s:'Espere [um] {_}, já volto!',x:['ano','século','feriado'],en:'Wait a minute, I\'ll be right back!'},
 {id:'n1-minuto-2',u:'n1',n:'minuto',s:'Você pode falar comigo [um] {_}?',x:['ano','século','aniversário'],en:'Can you talk to me for a minute?'},
 {id:'n1-mes-1',u:'n1',n:'mês',s:'Eu pago o aluguel [todo] {_}.',x:['minuto','segundo','momento'],en:'I pay the rent every month.'},
 {id:'n1-mes-2',u:'n1',n:'mês',s:'Janeiro é o primeiro {_} do ano.',x:['minuto','século','feriado'],en:'January is the first month of the year.'},
 {id:'n1-manha-1',u:'n1',n:'manhã',s:'Eu acordo às sete [da] {_}.',x:['semana','época','data'],en:'I wake up at seven in the morning.'},
 {id:'n1-manha-2',u:'n1',n:'manhã',s:'Eu prefiro estudar de {_}, quando a casa está calma.',x:['semana','data','época'],en:'I prefer to study in the morning, when the house is quiet.'},
 {id:'n1-tarde-1',u:'n1',n:'tarde',s:'Boa {_}! Tudo bem?',x:['semana','data','época'],en:'Good afternoon! How are you?'},
 {id:'n1-tarde-2',u:'n1',n:'tarde',s:'O médico só atende [à] {_}, depois do almoço.',x:['semana','data','vez'],en:'The doctor only sees patients in the afternoon, after lunch.'},
 {id:'n1-momento-1',u:'n1',n:'momento',s:'Só [um] {_}, por favor!',x:['ano','século','feriado'],en:'Just a moment, please!'},
 {id:'n1-momento-2',u:'n1',n:'momento',s:'Agora não é um bom {_} para falar.',x:['ano','século','aniversário'],en:'Now isn\'t a good moment to talk.'},
 {id:'n1-fim-1',u:'n1',n:'fim',s:'Vou visitar meus pais [no] {_} de semana.',x:['ano','século','minuto'],en:'I\'m visiting my parents at the weekend.'},
 {id:'n1-fim-2',u:'n1',n:'fim',s:'Eu não gostei [do] {_} do filme.',x:['século','feriado','aniversário'],en:'I didn\'t like the end of the film.'},
 {id:'n1-segundo-1',u:'n1',n:'segundo',s:'Só [um] {_}! Já vou.',x:['ano','século','mês'],en:'Just a second! I\'m coming.'},
 {id:'n1-segundo-2',u:'n1',n:'segundo',s:'Ela respondeu no mesmo {_}.',x:['século','feriado','aniversário'],en:'She answered in the same second.'},
 {id:'n1-comeco-1',u:'n1',n:'começo',s:'O trabalho era difícil [no] {_}, mas agora está fácil.',x:['século','feriado','aniversário'],en:'The work was hard at the beginning, but now it\'s easy.'},
 {id:'n1-comeco-2',u:'n1',n:'começo',s:'Vamos ler a história [do] {_}.',x:['século','feriado','mês'],en:'Let\'s read the story from the beginning.'},
 {id:'n1-data-1',u:'n1',n:'data',s:'Qual é [a] {_} da festa?',x:['vez','manhã','tarde'],en:'What\'s the date of the party?'},
 {id:'n1-data-2',u:'n1',n:'data',s:'Escreva o nome e [a] {_} de nascimento.',x:['vez','noite','época'],en:'Write your name and date of birth.'},
 {id:'n1-epoca-1',u:'n1',n:'época',s:'Dezembro é [a] {_} das chuvas aqui.',x:['vez','manhã','tarde'],en:'December is the rainy season here.'},
 {id:'n1-epoca-2',u:'n1',n:'época',s:'Não existia celular [naquela] {_}.',x:['vez','manhã','data'],en:'There were no mobile phones back then.'},
 {id:'n1-seculo-1',u:'n1',n:'século',s:'Essa casa é do {_} passado.',x:['minuto','feriado','aniversário'],en:'This house is from the last century.'},
 {id:'n1-seculo-2',u:'n1',n:'século',s:'Cem anos são [um] {_}.',x:['mês','feriado','minuto'],en:'A hundred years make a century.'},
 {id:'n1-feriado-1',u:'n1',n:'feriado',s:'Amanhã é {_}, não tem aula.',x:['século','minuto','momento'],en:'Tomorrow is a holiday, there\'s no school.'},
 {id:'n1-feriado-2',u:'n1',n:'feriado',s:'Vamos para a praia [no] {_} da Páscoa.',x:['século','minuto','segundo'],en:'We\'re going to the beach over the Easter holiday.'},
 {id:'n1-aniversario-1',u:'n1',n:'aniversário',s:'Feliz {_}!',x:['século','minuto','segundo'],en:'Happy birthday!'},
 {id:'n1-aniversario-2',u:'n1',n:'aniversário',s:'Amanhã é [o] {_} da minha mãe.',x:['século','minuto','segundo'],en:'Tomorrow is my mum\'s birthday.'}
];
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.nouns={NOUNS,TWINS,ITEMS};
})();

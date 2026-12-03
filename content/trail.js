/* Estelar: Português — the trail (home screen): units of short steps.
   Pure data, read by index.html as window.ESTELAR_CONTENT.trail.
   Rules:
   - Step ids are saved in players' progress: never rename or reuse an id. Adding, removing
     or reordering steps is safe.
   - forms: word forms from content/shooter-pt.js (LEVELS). A unit's forms default to
     its level's forms; a step's forms default to its unit's forms.
   - type: one of STEP_TYPES below. A step may override any field of its type (n, hint, opts, mode, pool, write).
   - game: 'objects' units (cargo units) use content/objects-pt.js words (forms = object words, e.g. 'carro')
     and the bubble stream; other units use the shooter grammar forms.
   - side: cargo units only: the grammar unit they sit beside on the Atirador trail (CS, owner 2026-12-01: Carga is the
     Atirador's side game). A side station is optional, blocks nothing and keeps its own stars; at most one per grammar unit.
     Keep cargo units where they are in UNITS (earlier-unit pools use this order).
   - title: optional heading (default "Unidade N").
   - cefr: the unit's level badge, 'A1' | 'A2' | 'B1' (see LEARNING_DESIGN.md, coverage map).
   Nothing is locked: every unit and step is open. Pacing comes from the recommendation (RECOMMEND) and the badges.
   Step type fields:
     n     questions in the run
     hint  'auto' (normal adaptive hints), 'easy' (hints never fade past "? + essa"),
           'none' (no hint shown)
     opts  number of answer pods in fill-the-gap questions (null = adaptive: 3, then 4 when the form is well known)
     bubbles  cargo units: most bubbles on screen at once in the stream (default 12)
     mode  'audio' forces listening only for this run (the player's saved setting is not changed); null = player's setting
     pool  'step' (the step's forms), 'review' (weakest forms of this and earlier units),
           'boss' (unit forms + up to 3 weak forms from earlier units)
     write chance (0-1) that a bubble question starts by writing the pictured object's name (objects units)
     boss  true: the unit's boss (no hints); gives stars and XP like any step, opens nothing
   Worlds (W, owner 2026-12-01: worlds by kind of grammar, each A1 → A2 → B1 inside): WORLDS are the Atirador's
   worlds, in picker order. id (never saved, so it may change), name, line (a few example words), units (grammar unit
   ids, in UNITS order), groups (optional: named runs of a world's units, shown on the unit card), soon:true + cefr
   (a future world: shown dimmed, "em breve", no units). Every grammar unit is in exactly one world; cargo units are not
   listed: a side station belongs to its host's world. The level range comes from the units' cefr.
   A unit's look: {color, shade, light, ring} for a planet (grammar units); cargo units (game 'objects') are drawn as
   space stations. Pictures (art pass): img on a step type (its map node; imgIcon: also draw the step's icon on it) and
   on a unit's look (its planet / station). Missing or unknown pictures fall back to the vector drawing. */
(function(){
'use strict';
const STEP_TYPES={
 aprender:{name:'Aprender',icon:'📖',n:8,hint:'easy',opts:3,bubbles:8,mode:null,pool:'step',desc:'Primeiro contato, com dicas.',img:'art/map/node_aprender.webp'},
 praticar:{name:'Praticar',icon:'🎯',n:10,hint:'auto',opts:null,mode:null,pool:'step',desc:'Prática normal; as dicas diminuem quando você acerta.',img:'art/map/node_praticar.webp'},
 ouvir:{name:'Ouvir',icon:'🎧',n:10,hint:'auto',opts:null,mode:'audio',pool:'step',desc:'Só áudio: ouça e responda. O texto aparece depois.',img:'art/map/node_ouvir.webp'},
 revisar:{name:'Revisar',icon:'🔁',n:10,hint:'auto',opts:null,mode:null,pool:'review',desc:'Suas palavras mais fracas, também de unidades anteriores.',img:'art/map/node_revisar.webp'},
 escrever:{name:'Escrever',icon:'✍️',n:8,hint:'auto',opts:3,mode:null,pool:'step',write:1,desc:'Escreva o nome de cada objeto (com o ou a), depois pegue-o.',img:'art/map/node_escrever.webp'},
 chefe:{name:'Chefe',icon:'👾',n:12,hint:'none',opts:4,mode:null,pool:'boss',boss:true,desc:'Sem dicas, quatro opções. O teste da unidade.',img:'art/map/node_chefe.webp'}
};
const STARS=[70,85,95];            // first-try accuracy (%) for 1, 2, 3 stars
// What Jogar starts (index.html recommend()):
//   1) Revisão de hoje when at least reviewDue items are due across both games (words + grammar);
//      the review is for the game with more due (a tie: the game played most recently);
//   2) else the next unplayed step of the unit played most recently (a Carga side station too);
//   2b) else, after sideEvery grammar step runs since the last Carga step run, a Carga side station beside a unit
//      already reached with a step without a star (CS3: Carga is the Atirador's optional side game);
//   3) else the first step without a star, looking at the grammar units after the one played most recently
//      first (learning order), then wrapping round to earlier ones; units whose forms are all known
//      (survived a real spaced review) are skipped.
const RECOMMEND={reviewDue:5,sideEvery:3};
const XP={correct:10,mastered:3,star:15}; // per first-try correct answer; if the form was already mastered; per newly earned star
const RANKS=[
 {name:'Cadete',xp:0},{name:'Aspirante',xp:250},{name:'Piloto',xp:600},
 {name:'Tenente',xp:1200},{name:'Capitão',xp:2000},{name:'Comandante',xp:3200}
];
const std=u=>[
 {id:u+'-praticar',type:'praticar'},{id:u+'-ouvir',type:'ouvir'},
 {id:u+'-revisar',type:'revisar'},{id:u+'-chefe',type:'chefe'}
];
const UNITS=[
 {id:'u0',cefr:'A1',num:0,game:'objects',side:'u1',title:'Carga 1',name:'Carga perdida · primeiras coisas',steps:[
   {id:'u0-aprender-1',type:'aprender',forms:['carro','casa','dinheiro','roupa','celular']},
   {id:'u0-aprender-2',type:'aprender',forms:['chave','livro','cadeira','sapato','relógio']},
   {id:'u0-aprender-3',type:'aprender',forms:['mochila','bicicleta','computador','cama','bolsa','copo']},
   {id:'u0-praticar',type:'praticar',n:12},{id:'u0-ouvir',type:'ouvir'},
   {id:'u0-escrever',type:'escrever'},{id:'u0-chefe',type:'chefe',write:0.3}]},
 {id:'u1',cefr:'A1',level:1,steps:[{id:'u1-aprender',type:'aprender'},...std('u1')]},
 {id:'u2',cefr:'A1',level:2,steps:[{id:'u2-aprender',type:'aprender'},...std('u2')]},
 {id:'c2',cefr:'A1',game:'objects',side:'u2',title:'Carga 2',name:'Em casa e comida',steps:[
   {id:'c2-aprender-1',type:'aprender',forms:['porta','sofá','televisão','lâmpada','chuveiro','banheira']},
   {id:'c2-aprender-2',type:'aprender',forms:['vela','vassoura','presente','tesoura','guarda-chuva']},
   {id:'c2-aprender-3',type:'aprender',forms:['maçã','pão','café','queijo','ovo','banana','bolo']},
   {id:'c2-aprender-4',type:'aprender',forms:['pizza','sorvete','cenoura','tomate','uva','leite','laranja','morango']},
   {id:'c2-praticar',type:'praticar',n:12},{id:'c2-ouvir',type:'ouvir'},
   {id:'c2-escrever',type:'escrever'},{id:'c2-chefe',type:'chefe',write:0.3}]},
 {id:'u3',cefr:'A1',level:3,steps:[{id:'u3-aprender',type:'aprender'},...std('u3')]},
 {id:'u4',cefr:'A1',level:4,steps:[
   {id:'u4-aprender-1',type:'aprender',forms:['esta','nesta','desta']},
   {id:'u4-aprender-2',type:'aprender',forms:['este','neste','deste']},
   {id:'u4-aprender-3',type:'aprender',forms:['isto','nisto','disto']},...std('u4')]},
 {id:'c3',cefr:'A1',game:'objects',side:'u4',title:'Carga 3',name:'Roupa, transporte e natureza',steps:[
   {id:'c3-aprender-1',type:'aprender',forms:['vestido','calça','chapéu','meia','casaco']},
   {id:'c3-aprender-2',type:'aprender',forms:['boné','luva','gravata','bota']},
   {id:'c3-aprender-3',type:'aprender',forms:['ônibus','avião','barco','trem','moto','caminhão','táxi','helicóptero']},
   {id:'c3-aprender-4',type:'aprender',forms:['árvore','flor','sol','lua','estrela','montanha','praia','mar','nuvem']},
   {id:'c3-praticar',type:'praticar',n:12},{id:'c3-ouvir',type:'ouvir'},
   {id:'c3-escrever',type:'escrever'},{id:'c3-chefe',type:'chefe',write:0.3}]},
 {id:'u5',cefr:'A1',level:5,steps:[
   {id:'u5-aprender-1',type:'aprender',forms:['aquela','naquela','daquela']},
   {id:'u5-aprender-2',type:'aprender',forms:['aquele','naquele','daquele']},
   {id:'u5-aprender-3',type:'aprender',forms:['aquilo','naquilo','daquilo']},...std('u5')]},
 {id:'c4',cefr:'A1',game:'objects',side:'u5',title:'Carga 4',name:'O corpo',steps:[
   {id:'c4-aprender-1',type:'aprender',forms:['olho','nariz','orelha','boca','dente','língua']},
   {id:'c4-aprender-2',type:'aprender',forms:['mão','pé','perna','braço','dedo','unha']},
   {id:'c4-aprender-3',type:'aprender',forms:['cabelo','barba','cérebro','coração','pulmão','osso','sangue']},
   {id:'c4-praticar',type:'praticar',n:12},{id:'c4-ouvir',type:'ouvir'},
   {id:'c4-escrever',type:'escrever'},{id:'c4-chefe',type:'chefe',write:0.3}]},
 {id:'u6',cefr:'A1',level:6,steps:[
   {id:'u6-aprender-1',type:'aprender',forms:['no','na','do','da']},
   {id:'u6-aprender-2',type:'aprender',forms:['nos','nas','dos','das']},...std('u6')]},
 {id:'c5',cefr:'A1',game:'objects',side:'u6',title:'Carga 5',name:'Animais',steps:[
   {id:'c5-aprender-1',type:'aprender',forms:['cachorro','gato','cavalo','vaca','porco','galinha','pato']},
   {id:'c5-aprender-2',type:'aprender',forms:['peixe','pássaro','rato','coelho','ovelha','cobra','aranha']},
   {id:'c5-aprender-3',type:'aprender',forms:['leão','girafa','macaco','elefante','borboleta','abelha']},
   {id:'c5-praticar',type:'praticar',n:12},{id:'c5-ouvir',type:'ouvir'},
   {id:'c5-escrever',type:'escrever'},{id:'c5-chefe',type:'chefe',write:0.3}]},
 // Verbos world (V): A1 verb units after world 1's A1 part, A2 ones after u8, so Jogar mixes the worlds by level
 // and the level badges never go down along UNITS. forms: content/verbs-pt.js memory items ('vb:ar:eu'…).
 {id:'v1',cefr:'A1',title:'Verbos 1',name:'Verbos em -ar',forms:['vb:ar:eu','vb:ar:ele','vb:ar:gente','vb:ar:eles'],steps:[
   {id:'v1-aprender-1',type:'aprender',forms:['vb:ar:eu','vb:ar:ele']},
   {id:'v1-aprender-2',type:'aprender',forms:['vb:ar:gente','vb:ar:eles']},...std('v1')]},
 {id:'c7',cefr:'A1',game:'objects',side:'v1',title:'Carga 7',name:'Escola e escritório',steps:[
   {id:'c7-aprender-1',type:'aprender',forms:['papel','caneta','lápis','caderno','régua','clipe','pasta']},
   {id:'c7-aprender-2',type:'aprender',forms:['mapa','calendário','carta','cartão','jornal','caixa','lixeira']},
   {id:'c7-aprender-3',type:'aprender',forms:['telefone','câmera','teclado','bateria','lanterna','cadeado']},
   {id:'c7-praticar',type:'praticar',n:12},{id:'c7-ouvir',type:'ouvir'},
   {id:'c7-escrever',type:'escrever'},{id:'c7-chefe',type:'chefe',write:0.3}]},
 {id:'v2',cefr:'A1',title:'Verbos 2',name:'Verbos em -er e -ir',forms:['vb:er:eu','vb:er:ele','vb:er:gente','vb:er:eles','vb:ir:eu','vb:ir:ele','vb:ir:gente','vb:ir:eles'],steps:[
   {id:'v2-aprender-1',type:'aprender',forms:['vb:er:eu','vb:er:ele','vb:er:gente','vb:er:eles']},
   {id:'v2-aprender-2',type:'aprender',forms:['vb:ir:eu','vb:ir:ele','vb:ir:gente','vb:ir:eles']},...std('v2')]},
 {id:'c8',cefr:'A1',game:'objects',side:'v2',title:'Carga 8',name:'À mesa',steps:[
   {id:'c8-aprender-1',type:'aprender',forms:['água','suco','cerveja','vinho','garrafa','gelo']},
   {id:'c8-aprender-2',type:'aprender',forms:['carne','frango','arroz','batata','sal','sanduíche']},
   {id:'c8-aprender-3',type:'aprender',forms:['chocolate','biscoito','bala','mel','limão','abacaxi']},
   {id:'c8-aprender-4',type:'aprender',forms:['prato','colher','faca']},
   {id:'c8-praticar',type:'praticar',n:12},{id:'c8-ouvir',type:'ouvir'},
   {id:'c8-escrever',type:'escrever'},{id:'c8-chefe',type:'chefe',write:0.3}]},
 {id:'v3',cefr:'A1',title:'Verbos 3',name:'Quem faz? · a gente e nomes',forms:['vb:ar:eu','vb:ar:ele','vb:ar:gente','vb:ar:eles','vb:er:eu','vb:er:ele','vb:er:gente','vb:er:eles','vb:ir:eu','vb:ir:ele','vb:ir:gente','vb:ir:eles'],steps:[
   {id:'v3-aprender',type:'aprender',forms:['vb:ar:ele','vb:ar:gente','vb:ar:eles','vb:er:ele','vb:er:gente','vb:er:eles','vb:ir:ele','vb:ir:gente']},...std('v3')]},
 {id:'c9',cefr:'A1',game:'objects',side:'v3',title:'Carga 9',name:'Música e diversão',steps:[
   {id:'c9-aprender-1',type:'aprender',forms:['música','filme','festa','ingresso','balão']},
   {id:'c9-aprender-2',type:'aprender',forms:['piano','guitarra','violino','tambor','trompete','microfone','rádio']},
   {id:'c9-aprender-3',type:'aprender',forms:['bola','dado','xadrez','videogame','pipa','brinquedo','troféu','medalha']},
   {id:'c9-praticar',type:'praticar',n:12},{id:'c9-ouvir',type:'ouvir'},
   {id:'c9-escrever',type:'escrever'},{id:'c9-chefe',type:'chefe',write:0.3}]},
 {id:'v4',cefr:'A1',title:'Verbos 4',name:'Ser, estar, ter, ir',forms:['vb:ser:eu','vb:ser:ele','vb:ser:gente','vb:ser:eles','vb:estar:eu','vb:estar:ele','vb:estar:gente','vb:estar:eles','vb:ter:eu','vb:ter:ele','vb:ter:gente','vb:ter:eles','vb:verbo-ir:eu','vb:verbo-ir:ele','vb:verbo-ir:gente','vb:verbo-ir:eles'],steps:[
   {id:'v4-aprender-1',type:'aprender',forms:['vb:ser:eu','vb:ser:ele','vb:ser:gente','vb:ser:eles','vb:estar:eu','vb:estar:ele','vb:estar:gente','vb:estar:eles']},
   {id:'v4-aprender-2',type:'aprender',forms:['vb:ter:eu','vb:ter:ele','vb:ter:gente','vb:ter:eles','vb:verbo-ir:eu','vb:verbo-ir:ele','vb:verbo-ir:gente','vb:verbo-ir:eles']},...std('v4')]},
 {id:'c10',cefr:'A1',game:'objects',side:'v4',title:'Carga 10',name:'Na cidade',steps:[
   {id:'c10-aprender-1',type:'aprender',forms:['escola','hospital','hotel','prédio','igreja','castelo','banco','loja']},
   {id:'c10-aprender-2',type:'aprender',forms:['ponte','torre','estátua','fonte','estádio','barraca']},
   {id:'c10-aprender-3',type:'aprender',forms:['ambulância','metrô','semáforo','posto','roda-gigante','navio']},
   {id:'c10-praticar',type:'praticar',n:12},{id:'c10-ouvir',type:'ouvir'},
   {id:'c10-escrever',type:'escrever'},{id:'c10-chefe',type:'chefe',write:0.3}]},
 {id:'v5',cefr:'A1',title:'Verbos 5',name:'Fazer, poder, querer, dizer',forms:['vb:fazer:eu','vb:fazer:ele','vb:fazer:gente','vb:fazer:eles','vb:poder:eu','vb:poder:ele','vb:poder:gente','vb:poder:eles','vb:querer:eu','vb:querer:ele','vb:querer:gente','vb:querer:eles','vb:dizer:eu','vb:dizer:ele','vb:dizer:gente','vb:dizer:eles'],steps:[
   {id:'v5-aprender-1',type:'aprender',forms:['vb:fazer:eu','vb:fazer:ele','vb:fazer:gente','vb:fazer:eles','vb:poder:eu','vb:poder:ele','vb:poder:gente','vb:poder:eles']},
   {id:'v5-aprender-2',type:'aprender',forms:['vb:querer:eu','vb:querer:ele','vb:querer:gente','vb:querer:eles','vb:dizer:eu','vb:dizer:ele','vb:dizer:gente','vb:dizer:eles']},...std('v5')]},
 {id:'c11',cefr:'A1',game:'objects',side:'v5',title:'Carga 11',name:'O tempo e o céu',steps:[
   {id:'c11-aprender-1',type:'aprender',forms:['chuva','neve','vento','raio','tempestade','arco-íris']},
   {id:'c11-aprender-2',type:'aprender',forms:['fogo','fumaça','vulcão','ilha','deserto','folha','cacto']},
   {id:'c11-aprender-3',type:'aprender',forms:['mundo','planeta','galáxia','satélite','nave','cometa']},
   {id:'c11-praticar',type:'praticar',n:12},{id:'c11-ouvir',type:'ouvir'},
   {id:'c11-escrever',type:'escrever'},{id:'c11-chefe',type:'chefe',write:0.3}]},
 // Coisas world (N): nouns you can't picture, in sentences (meaning and o / a). forms: content/nouns-pt.js 'sb:<noun>'.
 {id:'n1',cefr:'A1',title:'Coisas 1',name:'O tempo · o dia, a semana, a hora',forms:['sb:dia','sb:vez','sb:tempo','sb:ano','sb:noite','sb:hora','sb:semana','sb:minuto','sb:mês','sb:manhã','sb:tarde','sb:momento','sb:fim','sb:segundo','sb:começo','sb:data','sb:época','sb:século','sb:feriado','sb:aniversário'],steps:[
   {id:'n1-aprender-1',type:'aprender',n:10,forms:['sb:dia','sb:vez','sb:tempo','sb:ano','sb:noite','sb:hora','sb:semana','sb:minuto','sb:mês','sb:manhã']},
   {id:'n1-aprender-2',type:'aprender',n:10,forms:['sb:tarde','sb:momento','sb:fim','sb:segundo','sb:começo','sb:data','sb:época','sb:século','sb:feriado','sb:aniversário']},...std('n1')]},
 {id:'n2',cefr:'A1',title:'Coisas 2',name:'Pessoas e família · o pai, a mãe, a pessoa',forms:['sb:pai','sb:mãe','sb:filho','sb:filha','sb:irmão','sb:irmã','sb:marido','sb:esposa','sb:tio','sb:tia','sb:primo','sb:prima','sb:amigo','sb:amiga','sb:vizinho','sb:família','sb:pessoa','sb:criança','sb:senhor','sb:senhora'],steps:[
   {id:'n2-aprender-1',type:'aprender',n:10,forms:['sb:pai','sb:mãe','sb:filho','sb:filha','sb:irmão','sb:irmã','sb:marido','sb:esposa','sb:tio','sb:tia']},
   {id:'n2-aprender-2',type:'aprender',n:10,forms:['sb:primo','sb:prima','sb:amigo','sb:amiga','sb:vizinho','sb:família','sb:pessoa','sb:criança','sb:senhor','sb:senhora']},...std('n2')]},
 {id:'n3',cefr:'A1',title:'Coisas 3',name:'Lugares · a cidade, o lugar, a viagem',forms:['sb:lugar','sb:cidade','sb:país','sb:bairro','sb:centro','sb:região','sb:área','sb:lado','sb:caminho','sb:fundo','sb:endereço','sb:viagem','sb:estação','sb:praça','sb:mercado','sb:restaurante','sb:escritório','sb:sala','sb:esquina','sb:fila'],steps:[
   {id:'n3-aprender-1',type:'aprender',n:10,forms:['sb:lugar','sb:cidade','sb:país','sb:bairro','sb:centro','sb:região','sb:área','sb:lado','sb:caminho','sb:fundo']},
   {id:'n3-aprender-2',type:'aprender',n:10,forms:['sb:endereço','sb:viagem','sb:estação','sb:praça','sb:mercado','sb:restaurante','sb:escritório','sb:sala','sb:esquina','sb:fila']},...std('n3')]},
 // De quem é? world (PO): possessives and pronouns. forms: content/possess-pt.js (the f of its sentences).
 {id:'p1',cefr:'A1',title:'De quem é? 1',name:'Meu, minha',forms:['po:meu:m','po:meu:f','po:meu:mp','po:meu:fp'],steps:[
   {id:'p1-aprender-1',type:'aprender',forms:['po:meu:m','po:meu:f']},
   {id:'p1-aprender-2',type:'aprender',forms:['po:meu:mp','po:meu:fp']},...std('p1')]},
 {id:'p2',cefr:'A1',title:'De quem é? 2',name:'Seu, sua (você)',forms:['po:seu:m','po:seu:f','po:seu:mp','po:seu:fp'],steps:[
   {id:'p2-aprender-1',type:'aprender',forms:['po:seu:m','po:seu:f']},
   {id:'p2-aprender-2',type:'aprender',forms:['po:seu:mp','po:seu:fp']},...std('p2')]},
 {id:'p3',cefr:'A1',title:'De quem é? 3',name:'Nosso, nossa',forms:['po:nosso:m','po:nosso:f','po:nosso:mp','po:nosso:fp'],steps:[
   {id:'p3-aprender-1',type:'aprender',forms:['po:nosso:m','po:nosso:f']},
   {id:'p3-aprender-2',type:'aprender',forms:['po:nosso:mp','po:nosso:fp']},...std('p3')]},
 {id:'p4',cefr:'A1',title:'De quem é? 4',name:'Dele, dela',forms:['po:dele','po:dela','po:deles','po:delas'],steps:[
   {id:'p4-aprender-1',type:'aprender',forms:['po:dele','po:dela']},
   {id:'p4-aprender-2',type:'aprender',forms:['po:deles','po:delas']},...std('p4')]},
 {id:'u7',cefr:'A2',level:7,steps:[
   {id:'u7-aprender-1',type:'aprender',forms:['pelo','pela','pelos','pelas']},
   {id:'u7-aprender-2',type:'aprender',forms:['por','para','em','de']},...std('u7')]},
 {id:'c6',cefr:'A2',game:'objects',side:'u7',title:'Carga 6',name:'Pessoas e profissões',steps:[
   {id:'c6-aprender-1',type:'aprender',forms:['menino','menina','homem','mulher','avô','avó','bebê']},
   {id:'c6-aprender-2',type:'aprender',forms:['médico','médica','professor','professora','cozinheiro','cozinheira']},
   {id:'c6-aprender-3',type:'aprender',forms:['aluno','aluna','cantor','cantora','bombeiro','piloto','mecânico']},
   {id:'c6-praticar',type:'praticar',n:12},{id:'c6-ouvir',type:'ouvir'},
   {id:'c6-escrever',type:'escrever'},{id:'c6-chefe',type:'chefe',write:0.3}]},
 {id:'u8',cefr:'A2',level:8,name:'Tudo junto',steps:std('u8')},
 {id:'v6',cefr:'A2',title:'Verbos 6',name:'Vir, ver, dar, saber',forms:['vb:vir:eu','vb:vir:ele','vb:vir:gente','vb:vir:eles','vb:ver:eu','vb:ver:ele','vb:ver:gente','vb:ver:eles','vb:dar:eu','vb:dar:ele','vb:dar:gente','vb:dar:eles','vb:saber:eu','vb:saber:ele','vb:saber:gente','vb:saber:eles'],steps:[
   {id:'v6-aprender-1',type:'aprender',forms:['vb:vir:eu','vb:vir:ele','vb:vir:gente','vb:vir:eles','vb:ver:eu','vb:ver:ele','vb:ver:gente','vb:ver:eles']},
   {id:'v6-aprender-2',type:'aprender',forms:['vb:dar:eu','vb:dar:ele','vb:dar:gente','vb:dar:eles','vb:saber:eu','vb:saber:ele','vb:saber:gente','vb:saber:eles']},...std('v6')]},
 {id:'c12',cefr:'A2',game:'objects',side:'v6',title:'Carga 12',name:'Ferramentas e coisas de casa',steps:[
   {id:'c12-aprender-1',type:'aprender',forms:['martelo','serrote','machado','parafuso','ferramenta','ímã','balde']},
   {id:'c12-aprender-2',type:'aprender',forms:['esponja','sabonete','frigideira','bule','tigela','agulha','lã']},
   {id:'c12-aprender-3',type:'aprender',forms:['cesta','extintor','ratoeira','tijolo','lupa','termômetro']},
   {id:'c12-praticar',type:'praticar',n:12},{id:'c12-ouvir',type:'ouvir'},
   {id:'c12-escrever',type:'escrever'},{id:'c12-chefe',type:'chefe',write:0.3}]},
 {id:'v7',cefr:'A2',title:'Verbos 7',name:'Ser ou estar? · a tripulação',forms:['se:quem','se:jeito','se:humor','se:lugar'],steps:[
   {id:'v7-aprender-1',type:'aprender',forms:['se:quem','se:jeito']},
   {id:'v7-aprender-2',type:'aprender',forms:['se:humor','se:lugar']},...std('v7')]},
 {id:'c13',cefr:'A2',game:'objects',side:'v7',title:'Carga 13',name:'Aventuras',steps:[
   {id:'c13-aprender-1',type:'aprender',forms:['fantasma','robô','coroa','espada','dragão','monstro','anjo']},
   {id:'c13-aprender-2',type:'aprender',forms:['princesa','bruxa','sereia','vampiro','zumbi','unicórnio','diamante']},
   {id:'c13-aprender-3',type:'aprender',forms:['escudo','arco','caveira','bomba','lobo','dinossauro']},
   {id:'c13-praticar',type:'praticar',n:12},{id:'c13-ouvir',type:'ouvir'},
   {id:'c13-escrever',type:'escrever'},{id:'c13-chefe',type:'chefe',write:0.3}]},
 {id:'v8',cefr:'A2',title:'Verbos 8',name:'Tudo junto',forms:['vb:ar:eu','vb:ar:ele','vb:ar:gente','vb:ar:eles','vb:er:eu','vb:er:ele','vb:er:gente','vb:er:eles','vb:ir:eu','vb:ir:ele','vb:ir:gente','vb:ir:eles','vb:ser:eu','vb:ser:ele','vb:ser:gente','vb:ser:eles','vb:estar:eu','vb:estar:ele','vb:estar:gente','vb:estar:eles','vb:ter:eu','vb:ter:ele','vb:ter:gente','vb:ter:eles','vb:verbo-ir:eu','vb:verbo-ir:ele','vb:verbo-ir:gente','vb:verbo-ir:eles','vb:fazer:eu','vb:fazer:ele','vb:fazer:gente','vb:fazer:eles','vb:poder:eu','vb:poder:ele','vb:poder:gente','vb:poder:eles','vb:querer:eu','vb:querer:ele','vb:querer:gente','vb:querer:eles','vb:dizer:eu','vb:dizer:ele','vb:dizer:gente','vb:dizer:eles','vb:vir:eu','vb:vir:ele','vb:vir:gente','vb:vir:eles','vb:ver:eu','vb:ver:ele','vb:ver:gente','vb:ver:eles','vb:dar:eu','vb:dar:ele','vb:dar:gente','vb:dar:eles','vb:saber:eu','vb:saber:ele','vb:saber:gente','vb:saber:eles','se:quem','se:jeito','se:humor','se:lugar'],steps:std('v8')},
 {id:'p5',cefr:'A2',title:'De quem é? 5',name:'Seu ou dele?',forms:['pd:seu','pd:sua','pd:dele','pd:dela'],steps:[
   {id:'p5-aprender-1',type:'aprender',forms:['pd:seu','pd:sua']},
   {id:'p5-aprender-2',type:'aprender',forms:['pd:dele','pd:dela']},...std('p5')]},
 {id:'p6',cefr:'A2',title:'De quem é? 6',name:'Meu, seu, nosso ou dele?',forms:['pq:eu','pq:voce','pq:ele','pq:nos','pq:voces'],steps:[
   {id:'p6-aprender-1',type:'aprender',forms:['pq:eu','pq:voce','pq:ele']},
   {id:'p6-aprender-2',type:'aprender',forms:['pq:nos','pq:voces']},...std('p6')]},
 {id:'p7',cefr:'A2',title:'De quem é? 7',name:'Comigo, para mim',forms:['pr:mim','pr:comigo','pr:ele','pr:gente','pr:comgente'],steps:[
   {id:'p7-aprender-1',type:'aprender',forms:['pr:mim','pr:comigo','pr:ele']},
   {id:'p7-aprender-2',type:'aprender',forms:['pr:gente','pr:comgente']},...std('p7')]},
 {id:'p8',cefr:'A2',title:'De quem é? 8',name:'Tudo junto',forms:['po:meu:m','po:meu:f','po:meu:mp','po:meu:fp','po:seu:m','po:seu:f','po:seu:mp','po:seu:fp','po:nosso:m','po:nosso:f','po:nosso:mp','po:nosso:fp','po:dele','po:dela','po:deles','po:delas','pd:seu','pd:sua','pd:dele','pd:dela','pq:eu','pq:voce','pq:ele','pq:nos','pq:voces','pr:mim','pr:comigo','pr:ele','pr:gente','pr:comgente'],steps:std('p8')},
 {id:'n4',cefr:'A2',title:'Coisas 4',name:'Conversa · a coisa, o problema, a ideia',forms:['sb:coisa','sb:problema','sb:ideia','sb:verdade','sb:pergunta','sb:resposta','sb:palavra','sb:nome','sb:história','sb:notícia','sb:mensagem','sb:assunto','sb:favor','sb:desculpa','sb:certeza','sb:dúvida','sb:razão','sb:motivo','sb:exemplo','sb:conversa'],steps:[
   {id:'n4-aprender-1',type:'aprender',n:10,forms:['sb:coisa','sb:problema','sb:ideia','sb:verdade','sb:pergunta','sb:resposta','sb:palavra','sb:nome','sb:história','sb:notícia']},
   {id:'n4-aprender-2',type:'aprender',n:10,forms:['sb:mensagem','sb:assunto','sb:favor','sb:desculpa','sb:certeza','sb:dúvida','sb:razão','sb:motivo','sb:exemplo','sb:conversa']},...std('n4')]},
 {id:'n5',cefr:'A2',title:'Coisas 5',name:'Trabalho e dinheiro · o trabalho, a conta',forms:['sb:trabalho','sb:emprego','sb:empresa','sb:chefe','sb:colega','sb:cliente','sb:gerente','sb:reunião','sb:conta','sb:preço','sb:salário','sb:negócio','sb:contrato','sb:equipe','sb:horário','sb:serviço','sb:compra','sb:troco','sb:dívida','sb:aluguel'],steps:[
   {id:'n5-aprender-1',type:'aprender',n:10,forms:['sb:trabalho','sb:emprego','sb:empresa','sb:chefe','sb:colega','sb:cliente','sb:gerente','sb:reunião','sb:conta','sb:preço']},
   {id:'n5-aprender-2',type:'aprender',n:10,forms:['sb:salário','sb:negócio','sb:contrato','sb:equipe','sb:horário','sb:serviço','sb:compra','sb:troco','sb:dívida','sb:aluguel']},...std('n5')]},
 {id:'n6',cefr:'A2',title:'Coisas 6',name:'Sentimentos · o amor, o medo, a vontade',forms:['sb:amor','sb:medo','sb:raiva','sb:vergonha','sb:orgulho','sb:dor','sb:sorte','sb:calma','sb:paz','sb:sonho','sb:vontade','sb:surpresa','sb:respeito','sb:coragem','sb:esperança','sb:culpa','sb:pressa','sb:confiança','sb:fome','sb:perdão'],steps:[
   {id:'n6-aprender-1',type:'aprender',n:10,forms:['sb:amor','sb:medo','sb:raiva','sb:vergonha','sb:orgulho','sb:dor','sb:sorte','sb:calma','sb:paz','sb:sonho']},
   {id:'n6-aprender-2',type:'aprender',n:10,forms:['sb:vontade','sb:surpresa','sb:respeito','sb:coragem','sb:esperança','sb:culpa','sb:pressa','sb:confiança','sb:fome','sb:perdão']},...std('n6')]},
 {id:'n7',cefr:'A2',title:'Coisas 7',name:'Corpo e rotina · a vida, o banho, a saúde',forms:['sb:vida','sb:corpo','sb:voz','sb:pele','sb:rosto','sb:saúde','sb:doença','sb:cirurgia','sb:exame','sb:banho','sb:almoço','sb:jantar','sb:idade','sb:peso','sb:altura','sb:cheiro','sb:acidente','sb:emergência','sb:morte','sb:paciente'],steps:[
   {id:'n7-aprender-1',type:'aprender',n:10,forms:['sb:vida','sb:corpo','sb:voz','sb:pele','sb:rosto','sb:saúde','sb:doença','sb:cirurgia','sb:exame','sb:banho']},
   {id:'n7-aprender-2',type:'aprender',n:10,forms:['sb:almoço','sb:jantar','sb:idade','sb:peso','sb:altura','sb:cheiro','sb:acidente','sb:emergência','sb:morte','sb:paciente']},...std('n7')]},
 {id:'n8',cefr:'A2',title:'Coisas 8',name:'Acontecimentos · o jogo, o encontro, a escolha',forms:['sb:jogo','sb:ajuda','sb:escolha','sb:decisão','sb:plano','sb:encontro','sb:visita','sb:entrevista','sb:mudança','sb:casamento','sb:beijo','sb:briga','sb:corrida','sb:aula','sb:prova','sb:erro','sb:mentira','sb:segredo','sb:piada','sb:show'],steps:[
   {id:'n8-aprender-1',type:'aprender',n:10,forms:['sb:jogo','sb:ajuda','sb:escolha','sb:decisão','sb:plano','sb:encontro','sb:visita','sb:entrevista','sb:mudança','sb:casamento']},
   {id:'n8-aprender-2',type:'aprender',n:10,forms:['sb:beijo','sb:briga','sb:corrida','sb:aula','sb:prova','sb:erro','sb:mentira','sb:segredo','sb:piada','sb:show']},...std('n8')]},
 {id:'n9',cefr:'A2',title:'Coisas 9',name:'Informação · o número, a lista, o jeito',forms:['sb:número','sb:informação','sb:lista','sb:página','sb:nota','sb:resultado','sb:detalhe','sb:diferença','sb:opinião','sb:experiência','sb:memória','sb:regra','sb:lei','sb:direito','sb:caso','sb:jeito','sb:ponto','sb:tipo','sb:parte','sb:metade'],steps:[
   {id:'n9-aprender-1',type:'aprender',n:10,forms:['sb:número','sb:informação','sb:lista','sb:página','sb:nota','sb:resultado','sb:detalhe','sb:diferença','sb:opinião','sb:experiência']},
   {id:'n9-aprender-2',type:'aprender',n:10,forms:['sb:memória','sb:regra','sb:lei','sb:direito','sb:caso','sb:jeito','sb:ponto','sb:tipo','sb:parte','sb:metade']},...std('n9')]},
 {id:'n10',cefr:'A2',title:'Coisas 10',name:'Sociedade · o povo, a polícia, o perigo',forms:['sb:governo','sb:presidente','sb:guerra','sb:polícia','sb:crime','sb:prisão','sb:advogado','sb:ladrão','sb:voto','sb:povo','sb:grupo','sb:sociedade','sb:segurança','sb:vítima','sb:perigo','sb:liberdade','sb:natureza','sb:energia','sb:campo','sb:ar'],steps:[
   {id:'n10-aprender-1',type:'aprender',n:10,forms:['sb:governo','sb:presidente','sb:guerra','sb:polícia','sb:crime','sb:prisão','sb:advogado','sb:ladrão','sb:voto','sb:povo']},
   {id:'n10-aprender-2',type:'aprender',n:10,forms:['sb:grupo','sb:sociedade','sb:segurança','sb:vítima','sb:perigo','sb:liberdade','sb:natureza','sb:energia','sb:campo','sb:ar']},...std('n10')]}
];
const WORLDS=[
 {id:'w-pequenas',name:'Palavras pequenas',line:'esse, este, aquele · no, na, do, da · por, para',
  units:['u1','u2','u3','u4','u5','u6','u7','u8'],
  groups:[{name:'Esse · este · aquele',units:['u1','u2','u3','u4','u5']},{name:'No · na · do · da',units:['u6']},
          {name:'Por · para · pelo',units:['u7']},{name:'Tudo junto',units:['u8']}]},
 {id:'w-verbos',name:'Verbos',line:'eu falo, você come, ele vai · ser e estar',
  units:['v1','v2','v3','v4','v5','v6','v7','v8'],
  groups:[{name:'Regulares',units:['v1','v2','v3']},{name:'Irregulares',units:['v4','v5','v6']},
          {name:'Ser ou estar?',units:['v7']},{name:'Tudo junto',units:['v8']}]},
 {id:'w-coisas',name:'Coisas',line:'o dia, a semana, o problema, a ideia',
  units:['n1','n2','n3','n4','n5','n6','n7','n8','n9','n10'],
  groups:[{name:'O tempo',units:['n1']},{name:'Pessoas e lugares',units:['n2','n3']},
          {name:'Conversa e trabalho',units:['n4','n5']},
          {name:'Sentimentos e rotina',units:['n6','n7']},{name:'Acontecimentos e ideias',units:['n8','n9']},{name:'Sociedade',units:['n10']}]},
 {id:'w-dequem',name:'De quem é?',line:'meu, seu, dele, dela',
  units:['p1','p2','p3','p4','p5','p6','p7','p8'],
  groups:[{name:'Meu, seu, nosso',units:['p1','p2','p3']},{name:'Dele, dela',units:['p4','p5']},
          {name:'De quem?',units:['p6']},{name:'Pronomes',units:['p7']},{name:'Tudo junto',units:['p8']}]}
];
const LOOKS={
 u1:{color:'#2ec4a6',shade:'#1f8f79',light:'#a6f0e0',img:'art/map/planet_earth.webp'},
 u2:{color:'#f08a3c',shade:'#c0621f',light:'#ffd0a6',ring:'#ffe08a',img:'art/map/planet_purple_ringed.webp'},
 u3:{color:'#ef5b6b',shade:'#b83a49',light:'#ffc0c7',img:'art/map/planet_mars.webp'},
 u4:{color:'#f2c14e',shade:'#c39223',light:'#fff0bf',img:'art/map/planet_ice.webp'},
 u5:{color:'#4aa3f0',shade:'#2a73b8',light:'#c4e3ff',img:'art/map/planet_moon.webp'},
 u6:{color:'#8fd14f',shade:'#5f9c2a',light:'#dcf5bf',ring:'#ffb3ef',img:'art/map/planet_green_ringed.webp'},
 u7:{color:'#e0603a',shade:'#a83f20',light:'#ffc3a8',img:'art/map/planet_lava.webp'},
 u8:{color:'#9b6cff',shade:'#6a42c9',light:'#dccbff',ring:'#ffd23f',img:'art/map/planet_pink.webp'},
 v1:{color:'#ff7a59',shade:'#c4502f',light:'#ffd2c2',img:'art/map/planet_lava.webp'},
 v2:{color:'#5fd0ff',shade:'#2f95c4',light:'#c9f0ff',img:'art/map/planet_ice.webp'},
 v3:{color:'#c08bff',shade:'#8a55cf',light:'#ead8ff',ring:'#7dffb0',img:'art/map/planet_green_ringed.webp'},
 v4:{color:'#ffd23f',shade:'#c9a00f',light:'#fff2b8',img:'art/map/planet_moon.webp'},
 v5:{color:'#ff6fb5',shade:'#c43f83',light:'#ffd0e8',ring:'#9fe8ff',img:'art/map/planet_purple_ringed.webp'},
 v6:{color:'#4fe0a0',shade:'#22a86e',light:'#c4f7df',img:'art/map/planet_earth.webp'},
 v7:{color:'#ff9f43',shade:'#c46f17',light:'#ffe0bd',img:'art/map/planet_mars.webp'},
 n1:{color:'#3fd0c9',shade:'#1f9690',light:'#c2f5f2',ring:'#ffb86b',img:'art/map/planet_purple_ringed.webp'},
 n2:{color:'#ff8fa3',shade:'#c4576b',light:'#ffd6de',img:'art/map/planet_earth.webp'},
 n3:{color:'#a3e635',shade:'#6f9e1c',light:'#e3f7c0',img:'art/map/planet_mars.webp'},
 v8:{color:'#7d8cff',shade:'#4b58c9',light:'#d3d8ff',ring:'#ffd23f',img:'art/map/planet_pink.webp'},
 n4:{color:'#38bdf8',shade:'#1e7fb0',light:'#c6ecfd',ring:'#ffd23f',img:'art/map/planet_ice.webp'},
 n5:{color:'#fbbf24',shade:'#b8860b',light:'#fdecb8',img:'art/map/planet_moon.webp'},
 n6:{color:'#ff6fb5',shade:'#c43f83',light:'#ffd0e8',img:'art/map/planet_pink.webp'},
 n7:{color:'#4fe0a0',shade:'#22a86e',light:'#c4f7df',img:'art/map/planet_green_ringed.webp'},
 n8:{color:'#ff9f43',shade:'#c46f17',light:'#ffe0bd',img:'art/map/planet_lava.webp'},
 n9:{color:'#7d8cff',shade:'#4b58c9',light:'#d3d8ff',img:'art/map/planet_ice.webp'},
 n10:{color:'#5fd0ff',shade:'#2f95c4',light:'#c9f0ff',img:'art/map/planet_earth.webp'},
 p1:{color:'#f472b6',shade:'#b83f7f',light:'#ffd3ea',img:'art/map/planet_moon.webp'},
 p2:{color:'#34d399',shade:'#1b9468',light:'#c3f5e0',img:'art/map/planet_earth.webp'},
 p3:{color:'#60a5fa',shade:'#2f6fc4',light:'#cfe3ff',img:'art/map/planet_ice.webp'},
 p4:{color:'#f59e0b',shade:'#b07207',light:'#fde6b8',img:'art/map/planet_mars.webp'},
 p5:{color:'#a78bfa',shade:'#6f52c4',light:'#e3daff',img:'art/map/planet_purple_ringed.webp'},
 p6:{color:'#f87171',shade:'#b84444',light:'#ffd5d5',img:'art/map/planet_lava.webp'},
 p7:{color:'#a3e635',shade:'#6f9e1c',light:'#e3f7c0',img:'art/map/planet_green_ringed.webp'},
 p8:{color:'#e879f9',shade:'#a63fb8',light:'#f8d4ff',img:'art/map/planet_pink.webp'}
};
// cargo units (game 'objects') are drawn as the cargo satellite
const STATION={color:'#3d7bd9',shade:'#2a5aa8',light:'#9fe8ff',img:'art/map/station.webp'};
UNITS.forEach(u=>{if(LOOKS[u.id])u.look=LOOKS[u.id];else if(u.game==='objects')u.look=STATION});
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.trail={STEP_TYPES,STARS,XP,RANKS,UNITS,WORLDS,RECOMMEND};
})();

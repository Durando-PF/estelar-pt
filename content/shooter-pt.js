/* Estelar: Português — content for Mode 1 (Arcade Shooter).
   Pure data: sentences, nouns, frames, instruction templates and English explanations.
   Add or edit content here; gameplay code in index.html reads window.ESTELAR_CONTENT.shooter.
   Rules: every noun used in a frame or template must exist in NOUNS; keep sentences
   everyday Brazilian Portuguese with a natural English translation. */
(function(){
'use strict';
const BASES={
 essa:{fam:'ess',g:'f'},esse:{fam:'ess',g:'m'},isso:{fam:'ess',g:'n'},
 esta:{fam:'est',g:'f'},este:{fam:'est',g:'m'},isto:{fam:'est',g:'n'},
 aquela:{fam:'aq',g:'f'},aquele:{fam:'aq',g:'m'},aquilo:{fam:'aq',g:'n'},
 o:{fam:'art',g:'m',pl:0},a:{fam:'art',g:'f',pl:0},os:{fam:'art',g:'m',pl:1},as:{fam:'art',g:'f',pl:1}
};
const FAMS={
 ess:{zone:'ai',en:'that',suf:'',list:'esse · essa · isso',desc:'near you — aí'},
 est:{zone:'aqui',en:'this',suf:'',list:'este · esta · isto',desc:'right here — aqui'},
 aq:{zone:'la',en:'that',suf:' over there',list:'aquele · aquela · aquilo',desc:'far away — lá'},
 art:{en:'the',suf:'',list:'o · a · os · as'}
};
const ZONEFAM={ai:'ess',aqui:'est',la:'aq'};

const PREP_EN={em:'in / on / at',de:'of / from',por:'through / by / for'};
const PREPGLOSS={em:'in / on / at (place, time)',de:'of / from (origin, material, belonging)',por:'through / by / for (reason, exchange, thanks)',para:'to / for (recipient, purpose, deadline)'};

const LEVELS=[
 {n:1,name:'Essa · nessa · dessa',batches:[['essa','nessa','dessa']]},
 {n:2,name:'Esse · nesse · desse',batches:[['esse','nesse','desse']]},
 {n:3,name:'Isso · nisso · disso',batches:[['isso','nisso','disso']]},
 {n:4,name:'Este · esta · isto + contrações',batches:[['esta','nesta','desta'],['este','neste','deste'],['isto','nisto','disto']]},
 {n:5,name:'Aquele · aquela · aquilo + contrações',batches:[['aquela','naquela','daquela'],['aquele','naquele','daquele'],['aquilo','naquilo','daquilo']]},
 {n:6,name:'No · na · do · da (+ plurais)',batches:[['no','na','do','da'],['nos','nas','dos','das']]},
 {n:7,name:'Pelo · pela · por · para (+ em, de)',batches:[['pelo','pela','pelos','pelas'],['por','para','em','de']]},
 {n:8,name:'Misturado — tudo junto',batches:[]}
];

const NOUNS={
 nave:{g:'f',pl:'naves',en:'ship',enp:'ships',in:'on',k:'ship'},
 'estação':{g:'f',pl:'estações',en:'station',enp:'stations',in:'on',k:'station'},
 base:{g:'f',pl:'bases',en:'base',enp:'bases',in:'at',k:'station'},
 caixa:{g:'f',pl:'caixas',en:'box',enp:'boxes',in:'in',k:'box'},
 'cápsula':{g:'f',pl:'cápsulas',en:'capsule',enp:'capsules',in:'in',k:'box'},
 sonda:{g:'f',pl:'sondas',en:'probe',enp:'probes',in:'on',k:'sat'},
 lua:{g:'f',pl:'luas',en:'moon',enp:'moons',in:'on',k:'planet'},
 nebulosa:{g:'f',pl:'nebulosas',en:'nebula',enp:'nebulae',in:'in',k:'nebula'},
 ajuda:{g:'f',pl:null,en:'help'},
 'informação':{g:'f',pl:'informações',en:'information',enp:'information'},
 asteroide:{g:'m',pl:'asteroides',en:'asteroid',enp:'asteroids',in:'on',k:'asteroid'},
 planeta:{g:'m',pl:'planetas',en:'planet',enp:'planets',in:'on',k:'planet'},
 'satélite':{g:'m',pl:'satélites',en:'satellite',enp:'satellites',in:'on',k:'sat'},
 foguete:{g:'m',pl:'foguetes',en:'rocket',enp:'rockets',in:'in',k:'ship'},
 cometa:{g:'m',pl:'cometas',en:'comet',enp:'comets',in:'on',k:'asteroid'},
 'contêiner':{g:'m',pl:'contêineres',en:'container',enp:'containers',in:'in',k:'container'},
 anel:{g:'m',pl:'anéis',en:'ring',enp:'rings',in:'in',k:'ring'},
 portal:{g:'m',pl:'portais',en:'portal',enp:'portals',in:'in',k:'portal'},
 'túnel':{g:'m',pl:'túneis',en:'tunnel',enp:'tunnels',in:'in',k:'portal'},
 mapa:{g:'m',pl:'mapas',en:'map',enp:'maps',in:'on'},
 aviso:{g:'m',pl:'avisos',en:'warning',enp:'warnings'},
 objeto:{g:'m',pl:'objetos',en:'object',enp:'objects'}
};

/* Sentence frames. {X} = answer slot, {N} = noun.
   bad = which other prepositions ('' = none) are safely WRONG here and may be offered as distractors.
   Add new frames here; nouns must exist in NOUNS. */
const FRAMES=[
 {id:'E1',p:'em',t:'O inimigo está {X} {N}.',en:'The enemy is {in} {D} {n}.',nouns:['nave','estação','base','cápsula','lua','planeta','asteroide','satélite','foguete','túnel','contêiner'],bad:['de',''],note:'estar em = to be in / on / at'},
 {id:'E2',p:'em',t:'Atire {X} {N}!',en:'Shoot at {D} {n}!',nouns:['nave','sonda','caixa','cápsula','asteroide','satélite','cometa','foguete','contêiner'],bad:[],note:'atirar em = to shoot at'},
 {id:'E3',p:'em',t:'O piloto entrou {X} {N}.',en:'The pilot went into {D} {n}.',nouns:['nave','estação','base','cápsula','nebulosa','foguete','túnel','portal'],bad:['de',''],note:'entrar em = to go into'},
 {id:'E4',p:'em',t:'Vamos pousar {X} {N}.',en:"Let's land on {D} {n}.",nouns:['lua','base','estação','planeta','asteroide','cometa'],bad:['de',''],note:'pousar em = to land on'},
 {id:'E5',p:'em',t:'Não toque {X} {N}!',en:"Don't touch {D} {n}!",nouns:['caixa','cápsula','sonda','satélite','contêiner','anel','portal'],bad:['de'],note:'tocar em = to touch'},
 {id:'E6',p:'em',t:'Eu confio {X} {N}.',en:'I trust {D} {n}.',nouns:['nave','sonda','cápsula','foguete','satélite'],bad:['de',''],note:'confiar em = to trust'},
 {id:'E7',p:'em',t:'Eu moro {X} {N}.',en:'I live {in} {D} {n}.',nouns:['estação','base','lua','nave','planeta'],bad:['de',''],note:'morar em = to live in / on',noPl:1},
 {id:'E8',p:'em',t:'Ele está pensando {X} {N}.',en:'He is thinking about {D} {n}.',nouns:['nave','lua','estação','planeta','cometa','portal','foguete'],bad:['de',''],note:'pensar em = to think about',noPl:1},
 {id:'E9',p:'em',t:'Coloque o cristal {X} {N}.',en:'Put the crystal in {D} {n}.',nouns:['caixa','cápsula','contêiner','foguete'],bad:[''],note:'colocar em = to put in'},
 {id:'D1',p:'de',t:'Eu gosto {X} {N}.',en:'I like {D} {n}.',nouns:['nave','lua','estação','nebulosa','planeta','foguete','cometa','anel','portal'],bad:['em',''],note:'gostar de = to like'},
 {id:'D2',p:'de',t:'Saia {X} {N}!',en:'Get out of {D} {n}!',nouns:['nave','estação','cápsula','nebulosa','base','foguete','túnel'],bad:[''],note:'sair de = to leave / get out of'},
 {id:'D3',p:'de',t:'Precisamos {X} {N}.',en:'We need {D} {n}.',nouns:['nave','caixa','cápsula','sonda','foguete','satélite','mapa'],bad:['em'],note:'precisar de = to need'},
 {id:'D4',p:'de',t:'Se afaste {X} {N}!',en:'Stay away from {D} {n}!',nouns:['nave','nebulosa','sonda','asteroide','cometa','planeta','portal'],bad:['em',''],note:'se afastar de = to move away from (formal / written: Afaste-se)'},
 {id:'D5',p:'de',t:'Tenho medo {X} {N}.',en:"I'm afraid of {D} {n}.",nouns:['nave','nebulosa','asteroide','cometa','portal','planeta'],bad:[''],note:'ter medo de = to be afraid of'},
 {id:'D6',p:'de',t:'O motor {X} {N} quebrou.',en:'The engine of {D} {n} broke.',nouns:['nave','sonda','cápsula','foguete','satélite'],bad:[''],note:'de = of (belonging to)'},
 {id:'D7',p:'de',t:'Cuide {X} {N}!',en:'Take care of {D} {n}!',nouns:['nave','estação','base','sonda','caixa','satélite'],bad:['em',''],note:'cuidar de = to take care of'},
 {id:'D8',p:'de',t:'Eu me lembro {X} {N}.',en:'I remember {D} {n}.',nouns:['lua','estação','nave','planeta','cometa','portal'],bad:['em',''],note:'lembrar-se de = to remember'},
 {id:'D9',p:'de',t:'A energia {X} {N} está baixa.',en:'The energy of {D} {n} is low.',nouns:['nave','estação','base','sonda','satélite','foguete'],bad:[''],note:'de = of (belonging to)'},
 {id:'B1',p:'',t:'{X} {N} é enorme.',en:'{D} {n} is huge.',nouns:['nave','estação','lua','nebulosa','asteroide','planeta','cometa','portal'],bad:['em','de'],note:'subject of the sentence → no preposition'},
 {id:'B2',p:'',t:'Destrua {X} {N}!',en:'Destroy {D} {n}!',nouns:['nave','sonda','caixa','asteroide','satélite','cometa','contêiner'],bad:['em','de'],note:'destruir takes a direct object → no preposition'},
 {id:'B3',p:'',t:'Você vê {X} {N}?',en:'Do you see {D} {n}?',nouns:['nave','estação','lua','nebulosa','planeta','cometa','anel','portal'],bad:['em','de'],note:'ver takes a direct object → no preposition'},
 {id:'B4',p:'',t:'Proteja {X} {N}!',en:'Protect {D} {n}!',nouns:['nave','estação','base','sonda','satélite','planeta'],bad:['em','de'],note:'proteger takes a direct object → no preposition'},
 {id:'B5',p:'',t:'Eu quero {X} {N}.',en:'I want {D} {n}.',nouns:['nave','caixa','cápsula','foguete','mapa'],bad:['em'],note:'querer takes a direct object → no preposition'},
 {id:'P1',p:'por',t:'Passe {X} {N}!',en:'Go through {D} {n}!',nouns:['nebulosa','anel','portal','túnel'],bad:[],note:'passar por = to go through / past'},
 {id:'P2',p:'por',t:'A nave voou {X} {N}.',en:'The ship flew through {D} {n}.',nouns:['nebulosa','anel','portal','túnel'],bad:[],note:'por = through'},
 {id:'P3',p:'por',t:'O cometa passou {X} {N}.',en:'The comet passed by {D} {n}.',nouns:['lua','estação','base','planeta','satélite'],bad:[],note:'passar por = to pass by'},
 {id:'P4',p:'por',t:'Obrigado {X} {N}!',en:'Thanks for {D} {n}!',nouns:['ajuda','informação','aviso','mapa'],bad:[],note:'obrigado por = thanks for'}
];
/* Neutral demonstratives (no noun follows). ___ = answer slot. */
const NEUTRAL=[
 {a:'isso',t:'___ é perigoso!',en:'That is dangerous!',bad:['em','de']},
 {a:'isso',t:'O que é ___?',en:'What is that?',bad:['em','de']},
 {a:'isso',t:'Não faça ___!',en:"Don't do that!",bad:['em','de']},
 {a:'isso',t:'Repita ___, por favor.',en:'Repeat that, please.',bad:['em','de']},
 {a:'nisso',t:'Eu não acredito ___.',en:"I don't believe that.",bad:['de',''],note:'acreditar em = to believe (a claim) / believe in'},
 {a:'nisso',t:'Não confio ___.',en:"I don't trust that.",bad:['de',''],note:'confiar em = to trust'},
 {a:'nisso',t:'Ele insistiu ___.',en:'He insisted on that.',bad:['de',''],note:'insistir em = to insist on'},
 {a:'nisso',t:'Pense ___ com calma.',en:'Think about that calmly.',bad:['de'],note:'pensar em = to think about'},
 {a:'disso',t:'Eu gosto ___.',en:'I like that.',bad:['em',''],note:'gostar de = to like'},
 {a:'disso',t:'Eu preciso ___.',en:'I need that.',bad:['em'],note:'precisar de = to need'},
 {a:'disso',t:'Tenho medo ___.',en:"I'm afraid of that.",bad:['em',''],note:'ter medo de = to be afraid of'},
 {a:'disso',t:'Não sei nada ___.',en:"I don't know anything about that.",bad:['em',''],note:'saber de = to know about'},
 {a:'disso',t:'Cuide ___ para mim.',en:'Take care of that for me.',bad:['em',''],note:'cuidar de = to take care of'},
 {a:'isto',t:'O que é ___ aqui?',en:'What is this here?',bad:['em','de']},
 {a:'isto',t:'Leia ___.',en:'Read this.',bad:['em','de']},
 {a:'isto',t:'___ é meu.',en:'This is mine.',bad:['em','de']},
 {a:'nisto',t:'Eu acredito ___.',en:'I believe this.',bad:['de',''],note:'acreditar em = to believe (a claim) / believe in'},
 {a:'nisto',t:'Clique ___ aqui.',en:'Click on this here.',bad:['de',''],note:'clicar em = to click on'},
 {a:'nisto',t:'Não toque ___!',en:"Don't touch this!",bad:['de'],note:'tocar em = to touch'},
 {a:'disto',t:'Eu preciso ___ aqui.',en:'I need this here.',bad:['em'],note:'precisar de = to need'},
 {a:'disto',t:'Gosto muito ___.',en:'I really like this.',bad:['em',''],note:'gostar de = to like'},
 {a:'disto',t:'Cuide ___.',en:'Take care of this.',bad:['em',''],note:'cuidar de = to take care of'},
 {a:'aquilo',t:'O que é ___ lá longe?',en:'What is that over there?',bad:['em','de']},
 {a:'aquilo',t:'Você viu ___?',en:'Did you see that?',bad:['em','de']},
 {a:'aquilo',t:'Destrua ___!',en:'Destroy that thing over there!',bad:['em','de']},
 {a:'naquilo',t:'Eu não acredito ___ que ele disse.',en:"I don't believe what he said.",bad:['de',''],note:'acreditar em = to believe (a claim) / believe in'},
 {a:'naquilo',t:'Ninguém confia ___.',en:'Nobody trusts that.',bad:['de',''],note:'confiar em = to trust'},
 {a:'naquilo',t:'Pense ___ que eu falei.',en:'Think about what I said.',bad:['de'],note:'pensar em = to think about'},
 {a:'daquilo',t:'Você se lembra ___?',en:'Do you remember that?',bad:['em',''],note:'lembrar-se de = to remember'},
 {a:'daquilo',t:'Tenho medo ___ lá.',en:"I'm afraid of that thing over there.",bad:['em',''],note:'ter medo de = to be afraid of'},
 {a:'daquilo',t:'Se afaste ___!',en:'Stay away from that!',bad:['em',''],note:'se afastar de = to move away from (formal / written: Afaste-se)'}
];
/* Bare prepositions. gl = gloss shown as the easy hint. */
const PREPITEMS=[
 {a:'em',t:'Eu moro ___ Curitiba.',en:'I live in Curitiba.',gl:'in (a city)'},
 {a:'em',t:'Ela está ___ casa.',en:'She is at home.',gl:'at'},
 {a:'em',t:'O filme começa ___ cinco minutos.',en:'The movie starts in five minutes.',gl:'in (time)'},
 {a:'em',t:'Eu nasci ___ 1995.',en:'I was born in 1995.',gl:'in (a year)'},
 {a:'de',t:'Eu sou ___ Salvador.',en:"I'm from Salvador.",gl:'from'},
 {a:'de',t:'Um copo ___ água, por favor.',en:'A glass of water, please.',gl:'of'},
 {a:'de',t:'A camisa é ___ algodão.',en:'The shirt is made of cotton.',gl:'made of'},
 {a:'de',t:'Ela precisa ___ ajuda.',en:'She needs help.',gl:'precisar ___'},
 {a:'de',t:'Tenho medo ___ altura.',en:"I'm afraid of heights.",gl:'of'},
 {a:'por',t:'Obrigado ___ tudo!',en:'Thanks for everything!',gl:'for (thanks)'},
 {a:'por',t:'Eu corro duas vezes ___ semana.',en:'I run twice a week.',gl:'per'},
 {a:'por',t:'O livro foi escrito ___ Machado de Assis.',en:'The book was written by Machado de Assis.',gl:'by (author)'},
 {a:'por',t:'Ela fez isso ___ amor.',en:'She did it out of love.',gl:'for / out of (reason)'},
 {a:'por',t:'Paguei vinte reais ___ esse livro.',en:'I paid twenty reais for this book.',gl:'for (exchange)'},
 {a:'para',t:'Este presente é ___ você.',en:'This gift is for you.',gl:'for (recipient)'},
 {a:'para',t:'Eu economizo dinheiro ___ comprar uma casa.',en:'I save money to buy a house.',gl:'in order to'},
 {a:'para',t:'Ligue ___ mim amanhã.',en:'Call me tomorrow.',gl:'to (call someone)'},
 {a:'para',t:'Precisamos terminar isso ___ sexta-feira.',en:'We need to finish this by Friday.',gl:'by (deadline)'},
 {a:'para',t:'Vamos ___ a praia!',en:"Let's go to the beach!",gl:'to (destination)'}
];
const COLORS={
 vermelho:{m:'vermelho',f:'vermelha',mp:'vermelhos',fp:'vermelhas',en:'red',hex:'#ff4a4a'},
 azul:{m:'azul',f:'azul',mp:'azuis',fp:'azuis',en:'blue',hex:'#3f8cff'},
 verde:{m:'verde',f:'verde',mp:'verdes',fp:'verdes',en:'green',hex:'#3dff7a'},
 amarelo:{m:'amarelo',f:'amarela',mp:'amarelos',fp:'amarelas',en:'yellow',hex:'#ffd93d'}
};

const INSTR_DEM={
 '':[{t:'Destrua {X} {N}.',en:'Destroy {D} {n}.',act:'shoot',nouns:{f:['nave','caixa'],m:['asteroide','satélite']},note:'destruir + direct object (no preposition)'},
     {t:'Vá para {X} {N}.',en:'Go to {D} {n}.',act:'touch',nouns:{f:['estação','base'],m:['planeta']},note:'ir para = to go to (fly into it)'}],
 em:[{t:'Atire {X} {N}.',en:'Shoot {D} {n}.',act:'shoot',nouns:{f:['nave','caixa'],m:['asteroide','satélite']},note:'atirar em = to shoot at'},
     {t:'Pegue o {C} {X} {N}.',en:'Take the {c} in {D} {n}.',act:'touch',cargo:1,nouns:{f:['caixa'],m:['contêiner']},note:'em = in → fly into the container to take what is inside'}],
 de:[{t:'Pegue a energia {X} {N}.',en:'Take the energy from {D} {n}.',act:'touch',orb:1,nouns:{f:['nave','estação'],m:['satélite']},note:'de = from → collect the energy orb next to it'}]
};
const INSTR_NEU={
 '':{t:'Destrua {X}!',en:'Destroy {D}!',act:'shoot',note:'isso / isto / aquilo = an unnamed thing'},
 em:{t:'Atire {X}!',en:'Shoot at {D}!',act:'shoot',note:'atirar em = to shoot at'},
 de:{t:'Pegue a energia {X}!',en:'Take the energy from {D}!',act:'touch',orb:1,note:'de = from → collect the orb next to it'}
};
const CARGO={'cristal':{en:'crystal',icon:'crystal'},'combustível':{en:'fuel',icon:'fuel'}};
const SHOOTNOUNS=['nave','asteroide','satélite','caixa'];

const INSTR_ART={
 em:[{t:'Atire {X} {N} {A}.',en:'Shoot the {c} {n}.',act:'shoot',nouns:{f:['nave','caixa'],m:['asteroide','satélite','objeto']},note:'atirar em = to shoot at'},
     {t:'Pegue {K} {X} {N} {A}.',en:'Take the {k} in the {c} {n}.',act:'touch',cargo:1,nouns:{f:['caixa'],m:['contêiner']},note:'em = in → fly into the container'}],
 de:[{t:'Pegue a energia {X} {N} {A}.',en:'Take the energy from the {c} {n}.',act:'touch',orb:1,nouns:{f:['nave','estação'],m:['satélite']},note:'de = from → collect the orb next to it'}],
 por:[{t:'Passe {X} {N} {A}.',en:'Fly through the {c} {n}.',act:'touch',nouns:{f:['nebulosa'],m:['anel','portal']},note:'passar por = to go through'}]
};

const FAMTIP={
 est:'The <span class="k">est-</span> words (este, esta, isto) mean <i>this</i>: something right here, next to the speaker (<b>aqui</b>). In everyday Brazilian speech, <i>esse / essa / isso</i> are used for this too, so the game counts either one as right; only the exact word counts toward memory. What it does check is <i>aquele</i>: far from both of you.',
 ess:'The <span class="k">ess-</span> words (esse, essa, isso) mean <i>that</i>: something near the person you are talking to, or something just mentioned (<b>aí</b>). In everyday Brazilian speech they are also the usual word for <i>this</i>, so the game counts <i>este</i> or <i>esse</i> as right; only the exact word counts toward memory. What it does check is <i>aquele</i>: far from both of you.',
 aq:'The <span class="k">aquel-</span> words (aquele, aquela, aquilo) mean <i>that over there</i>: something far from both of you (<b>lá</b>).'
};
const PREPTIP={
 em:'<b>Em</b> is about <i>where</i> or <i>when</i>: em casa, em Curitiba, em 1995, em cinco minutos.',
 de:'<b>De</b> is about where something comes from, what it is made of, or what belongs to what: sou de Salvador, um copo de água. Some verbs also always need it: precisar de, gostar de, ter medo de.',
 por:'<b>Por</b> covers reasons (por amor), exchanges (vinte reais por isso), "per" (por semana), who did something (escrito por) and thanks (obrigado por).',
 para:'<b>Para</b> points <i>forward</i> to a goal: who gets something (para você), where you are going (para a praia), why you do something (para comprar) or a deadline (para sexta).'
};
const ACTION={Atire:'<i>Atire</i> means "shoot", so you fire at it.',Destrua:'<i>Destrua</i> means "destroy", so you shoot it.',Pegue:'<i>Pegue</i> means "take / grab", so you fly into it to collect it (shooting it would destroy it).',Passe:'<i>Passe</i> means "go / pass", and <i>passar por</i> is "go through", so you fly through it.','Vá':'<i>Vá</i> means "go", and <i>ir para</i> is "go to", so you fly to it.'};
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.shooter={BASES,FAMS,ZONEFAM,PREP_EN,PREPGLOSS,LEVELS,NOUNS,FRAMES,NEUTRAL,PREPITEMS,COLORS,INSTR_DEM,INSTR_NEU,CARGO,SHOOTNOUNS,INSTR_ART,FAMTIP,PREPTIP,ACTION};
})();

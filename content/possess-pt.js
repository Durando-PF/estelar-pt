/* Estelar: Português — the De quem é? world's content (Atirador, ROADMAP PO; plan docs/plans/PO_DE_QUEM_PLAN.md).
   Possessives (meu, seu, nosso, dele) and pronouns after a preposition (para mim, comigo). Pure data →
   window.ESTELAR_CONTENT.poss. Read by js/game/grammar.js (forms) and questions.js (genPoss). pt only.
   Exactly one right tile per gap: a sentence's kind k says what settles it and which wrong tiles are allowed (the
   generator builds them; tests/test_possess.py checks every sentence):
     A  agreement: gap right before the thing n; tiles = the same owner's four forms, so the owner is never in doubt.
        No article or em / de / a / por before the gap (o meu carro = meu carro).
     B  after the thing n: own = the only he / she / they in the text; tiles = the dele family. Never seu.
     C  before the thing n, spoken to one person with another named: tiles = seu / sua / dele / dela (dele can't go there).
     D  question and answer: g = the thing's agreement (m f mp fp); the question names the owner; tiles from SAFE only.
     E  after com / para… : the grammar settles it (FAM). The gap ends its clause (para eu fazer would be right).
   ITEMS: id (saved in the attempt log as 'P:'+id: never rename or reuse), u unit, k kind, f memory item, s sentence
   ({_} = the gap), a the answer (D, E; in A–C it follows from f), en English.
   Memory items f: po:<owner>:<agreement>, po:dele…, pd: (before or after?), pq: (which owner?), pr: (pronouns).
   Never tiles anywhere: ti, contigo, teu, com nós. Us is a gente (AG, 2026-12-03): nós is never a tile
   with it (para nós is also right); no de / por before it (da gente, pela gente). pr:nos, pr:conosco: retired, never reuse. Friend check: docs/PO_DE_QUEM_FRASES.md. */
(function(){
'use strict';
const AGR=['m','f','mp','fp'];
// the four forms of each owner word, in AGR order
const OWN={meu:['meu','minha','meus','minhas'],seu:['seu','sua','seus','suas'],nosso:['nosso','nossa','nossos','nossas']};
const AFTER=['dele','dela','deles','delas'];
// D: wrong owners that can't also be right (meu / seu / nosso agree with the thing; ele also gets the other dele words)
const SAFE={eu:['seu','dele','dela'],voce:['meu','dele','dela'],nos:['dele','dela','deles','seu'],voces:['dele','dela','deles','meu'],ele:['meu','nosso']};
// E: the other tiles of each answer
const FAM={mim:['eu','me','comigo'],comigo:['mim','eu','me'],'a gente':['conosco','nos','nosso'],
 ele:['ela','eles','dele'],ela:['ele','elas','dela'],eles:['elas','ele','deles'],elas:['eles','ela','delas']};
// English of each owner word (by its first form) and pronoun, for Por quê?
const EN={meu:'my, mine',seu:'your, yours (você)',nosso:'our, ours','de vocês':'yours (more than one of you)',
 dele:'his',dela:'her, hers',deles:'their, theirs (men, or men and women)',delas:'their, theirs (women only)',
 mim:'me, after a preposition',comigo:'with me',eu:'I (the one who does it)',me:'me, with a verb, never after a preposition',
 'a gente':'we, us',conosco:'with us (com is already inside it)',nos:'us, with a verb (also em + os), never after a preposition',
 ele:'he, him',ela:'she, her',eles:'they, them (men, or men and women)',elas:'they, them (women only)'};
const LABELS={'pd:seu':'seu … (seu ou dele?)','pd:sua':'sua … (seu ou dele?)','pd:dele':'… dele (seu ou dele?)','pd:dela':'… dela (seu ou dele?)',
 'pq:eu':'de quem? · eu → meu','pq:voce':'de quem? · você → seu','pq:nos':'de quem? · nós → nosso','pq:voces':'de quem? · vocês → de vocês','pq:ele':'de quem? · ele / ela → dele / dela',
 'pr:mim':'para mim','pr:comigo':'comigo','pr:gente':'para a gente','pr:comgente':'com a gente','pr:ele':'com ele / ela'};
// first hint (Aprender; hinted) and, per kind, the second one (no answer in it)
const HINTS={'po:dele':'um homem → dele','po:dela':'uma mulher → dela','po:deles':'eles → deles','po:delas':'só mulheres → delas',
 'pd:seu':'antes: seu · depois: dele','pd:sua':'antes: sua · depois: dele','pd:dele':'o Rui → dele','pd:dela':'a Ana → dela',
 'pq:eu':'eu → meu','pq:voce':'você → seu','pq:nos':'nós → nosso','pq:voces':'vocês → de vocês','pq:ele':'do Rui → dele · da Ana → dela',
 'pr:mim':'para + eu → para mim','pr:comigo':'com + eu → comigo','pr:gente':'nós = a gente → para a gente','pr:comgente':'nós = a gente → com a gente','pr:ele':'o Rui → ele · a Ana → ela'};
const HINT2={A:'o ou a? um ou mais?',B:'quem é o dono?',C:'antes ou depois?',D:'de quem é?',E:'o que vem antes?'};
// things that are not in NOUNS (nouns-pt.js) or OBJECTS (objects-pt.js): gender
const THINGS={mala:'f',foto:'f',documento:'m',quarto:'m',passaporte:'m',voo:'m',apartamento:'m',time:'m',mesa:'f',sorriso:'m',banda:'f',comida:'f',carteira:'f'};
const ITEMS=[
 // A · p1 meu m
 {id:'p1-m-1',u:'p1',k:'A',f:'po:meu:m',n:'carro',s:'{_} carro é velho, mas funciona.',en:'My car is old, but it works.'},
 {id:'p1-m-2',u:'p1',k:'A',f:'po:meu:m',n:'aniversário',s:'Hoje é {_} aniversário!',en:'Today is my birthday!'},
 {id:'p1-m-3',u:'p1',k:'A',f:'po:meu:m',n:'primo',s:'Este é {_} primo, o Caio.',en:'This is my cousin, Caio.'},
 {id:'p1-m-4',u:'p1',k:'A',f:'po:meu:m',n:'celular',s:'Você viu {_} celular?',en:'Have you seen my phone?'},
 {id:'p1-m-5',u:'p1',k:'A',f:'po:meu:m',n:'pai',s:'{_} pai trabalha num banco.',en:'My father works in a bank.'},
 {id:'p1-m-6',u:'p1',k:'A',f:'po:meu:m',n:'cachorro',s:'{_} cachorro dorme no sofá.',en:'My dog sleeps on the sofa.'},
 {id:'p1-m-7',u:'p1',k:'A',f:'po:meu:m',n:'casaco',s:'Esqueci {_} casaco no trem.',en:'I left my coat on the train.'},
 {id:'p1-m-8',u:'p1',k:'A',f:'po:meu:m',n:'nome',s:'{_} nome é Pedro.',en:'My name is Pedro.'},
 // A · p1 meu f
 {id:'p1-f-1',u:'p1',k:'A',f:'po:meu:f',n:'chave',s:'Você viu {_} chave?',en:'Have you seen my key?'},
 {id:'p1-f-2',u:'p1',k:'A',f:'po:meu:f',n:'mãe',s:'Moro com {_} mãe.',en:'I live with my mother.'},
 {id:'p1-f-3',u:'p1',k:'A',f:'po:meu:f',n:'mão',s:'{_} mão está fria.',en:'My hand is cold.'},
 {id:'p1-f-4',u:'p1',k:'A',f:'po:meu:f',n:'casa',s:'{_} casa fica perto da praia.',en:'My house is near the beach.'},
 {id:'p1-f-5',u:'p1',k:'A',f:'po:meu:f',n:'bicicleta',s:'Vou vender {_} bicicleta.',en:'I\'m going to sell my bicycle.'},
 {id:'p1-f-6',u:'p1',k:'A',f:'po:meu:f',n:'irmã',s:'{_} irmã estuda em Salvador.',en:'My sister studies in Salvador.'},
 {id:'p1-f-7',u:'p1',k:'A',f:'po:meu:f',n:'viagem',s:'{_} viagem começa amanhã.',en:'My trip starts tomorrow.'},
 {id:'p1-f-8',u:'p1',k:'A',f:'po:meu:f',n:'mochila',s:'Deixei {_} mochila no carro.',en:'I left my backpack in the car.'},
 // A · p1 meu mp
 {id:'p1-mp-1',u:'p1',k:'A',f:'po:meu:mp',n:'pai',s:'{_} pais moram em Recife.',en:'My parents live in Recife.'},
 {id:'p1-mp-2',u:'p1',k:'A',f:'po:meu:mp',n:'sapato',s:'{_} sapatos estão molhados.',en:'My shoes are wet.'},
 {id:'p1-mp-3',u:'p1',k:'A',f:'po:meu:mp',n:'livro',s:'Quem pegou {_} livros?',en:'Who took my books?'},
 {id:'p1-mp-4',u:'p1',k:'A',f:'po:meu:mp',n:'amigo',s:'Vou viajar com {_} amigos.',en:'I\'m going to travel with my friends.'},
 {id:'p1-mp-5',u:'p1',k:'A',f:'po:meu:mp',n:'filho',s:'{_} filhos adoram pizza.',en:'My children love pizza.'},
 {id:'p1-mp-6',u:'p1',k:'A',f:'po:meu:mp',n:'olho',s:'{_} olhos são verdes.',en:'My eyes are green.'},
 {id:'p1-mp-7',u:'p1',k:'A',f:'po:meu:mp',n:'documento',s:'Perdi {_} documentos.',en:'I lost my documents.'},
 {id:'p1-mp-8',u:'p1',k:'A',f:'po:meu:mp',n:'tio',s:'{_} tios chegam hoje.',en:'My aunt and uncle arrive today.'},
 // A · p1 meu fp
 {id:'p1-fp-1',u:'p1',k:'A',f:'po:meu:fp',n:'amiga',s:'Vou jantar com {_} amigas.',en:'I\'m having dinner with my friends.'},
 {id:'p1-fp-2',u:'p1',k:'A',f:'po:meu:fp',n:'mala',s:'Perdi {_} malas no aeroporto.',en:'I lost my suitcases at the airport.'},
 {id:'p1-fp-3',u:'p1',k:'A',f:'po:meu:fp',n:'chave',s:'Onde estão {_} chaves?',en:'Where are my keys?'},
 {id:'p1-fp-4',u:'p1',k:'A',f:'po:meu:fp',n:'meia',s:'{_} meias estão sujas.',en:'My socks are dirty.'},
 {id:'p1-fp-5',u:'p1',k:'A',f:'po:meu:fp',n:'prima',s:'{_} primas moram no Rio.',en:'My cousins live in Rio.'},
 {id:'p1-fp-6',u:'p1',k:'A',f:'po:meu:fp',n:'foto',s:'Você quer ver {_} fotos?',en:'Do you want to see my photos?'},
 {id:'p1-fp-7',u:'p1',k:'A',f:'po:meu:fp',n:'aula',s:'{_} aulas são de manhã.',en:'My classes are in the morning.'},
 {id:'p1-fp-8',u:'p1',k:'A',f:'po:meu:fp',n:'nota',s:'{_} notas são boas este ano.',en:'My grades are good this year.'},
 // A · p2 seu m
 {id:'p2-m-1',u:'p2',k:'A',f:'po:seu:m',n:'nome',s:'Qual é {_} nome?',en:'What\'s your name?'},
 {id:'p2-m-2',u:'p2',k:'A',f:'po:seu:m',n:'café',s:'{_} café está pronto.',en:'Your coffee is ready.'},
 {id:'p2-m-3',u:'p2',k:'A',f:'po:seu:m',n:'irmão',s:'Como se chama {_} irmão?',en:'What\'s your brother\'s name?'},
 {id:'p2-m-4',u:'p2',k:'A',f:'po:seu:m',n:'quarto',s:'{_} quarto fica no segundo andar.',en:'Your room is on the second floor.'},
 {id:'p2-m-5',u:'p2',k:'A',f:'po:seu:m',n:'número',s:'Qual é {_} número de telefone?',en:'What\'s your phone number?'},
 {id:'p2-m-6',u:'p2',k:'A',f:'po:seu:m',n:'passaporte',s:'Posso ver {_} passaporte?',en:'Can I see your passport?'},
 {id:'p2-m-7',u:'p2',k:'A',f:'po:seu:m',n:'trabalho',s:'{_} trabalho é longe daqui?',en:'Is your work far from here?'},
 {id:'p2-m-8',u:'p2',k:'A',f:'po:seu:m',n:'bolo',s:'{_} bolo ficou ótimo!',en:'Your cake turned out great!'},
 // A · p2 seu f
 {id:'p2-f-1',u:'p2',k:'A',f:'po:seu:f',n:'casa',s:'Onde fica {_} casa?',en:'Where is your house?'},
 {id:'p2-f-2',u:'p2',k:'A',f:'po:seu:f',n:'ideia',s:'Adorei {_} ideia!',en:'I loved your idea!'},
 {id:'p2-f-3',u:'p2',k:'A',f:'po:seu:f',n:'mãe',s:'{_} mãe está bem?',en:'Is your mother well?'},
 {id:'p2-f-4',u:'p2',k:'A',f:'po:seu:f',n:'conta',s:'{_} conta, por favor.',en:'Your bill, please.'},
 {id:'p2-f-5',u:'p2',k:'A',f:'po:seu:f',n:'idade',s:'Qual é {_} idade?',en:'What\'s your age?'},
 {id:'p2-f-6',u:'p2',k:'A',f:'po:seu:f',n:'opinião',s:'Quero ouvir {_} opinião.',en:'I want to hear your opinion.'},
 {id:'p2-f-7',u:'p2',k:'A',f:'po:seu:f',n:'família',s:'{_} família mora aqui?',en:'Does your family live here?'},
 {id:'p2-f-8',u:'p2',k:'A',f:'po:seu:f',n:'mensagem',s:'Recebi {_} mensagem ontem.',en:'I got your message yesterday.'},
 // A · p2 seu mp
 {id:'p2-mp-1',u:'p2',k:'A',f:'po:seu:mp',n:'filho',s:'{_} filhos estudam aqui?',en:'Do your children study here?'},
 {id:'p2-mp-2',u:'p2',k:'A',f:'po:seu:mp',n:'pai',s:'Quero conhecer {_} pais.',en:'I want to meet your parents.'},
 {id:'p2-mp-3',u:'p2',k:'A',f:'po:seu:mp',n:'plano',s:'Quais são {_} planos para hoje?',en:'What are your plans for today?'},
 {id:'p2-mp-4',u:'p2',k:'A',f:'po:seu:mp',n:'sapato',s:'Onde você comprou {_} sapatos?',en:'Where did you buy your shoes?'},
 {id:'p2-mp-5',u:'p2',k:'A',f:'po:seu:mp',n:'livro',s:'{_} livros estão na mesa.',en:'Your books are on the table.'},
 {id:'p2-mp-6',u:'p2',k:'A',f:'po:seu:mp',n:'amigo',s:'{_} amigos são muito legais.',en:'Your friends are very nice.'},
 {id:'p2-mp-7',u:'p2',k:'A',f:'po:seu:mp',n:'cachorro',s:'{_} cachorros mordem?',en:'Do your dogs bite?'},
 {id:'p2-mp-8',u:'p2',k:'A',f:'po:seu:mp',n:'vizinho',s:'{_} vizinhos fazem barulho?',en:'Do your neighbours make noise?'},
 // A · p2 seu fp
 {id:'p2-fp-1',u:'p2',k:'A',f:'po:seu:fp',n:'caneta',s:'Posso usar {_} canetas?',en:'Can I use your pens?'},
 {id:'p2-fp-2',u:'p2',k:'A',f:'po:seu:fp',n:'amiga',s:'Pode trazer {_} amigas.',en:'You can bring your friends.'},
 {id:'p2-fp-3',u:'p2',k:'A',f:'po:seu:fp',n:'chave',s:'{_} chaves estão na porta.',en:'Your keys are in the door.'},
 {id:'p2-fp-4',u:'p2',k:'A',f:'po:seu:fp',n:'foto',s:'{_} fotos são lindas!',en:'Your photos are beautiful!'},
 {id:'p2-fp-5',u:'p2',k:'A',f:'po:seu:fp',n:'mala',s:'Onde estão {_} malas?',en:'Where are your suitcases?'},
 {id:'p2-fp-6',u:'p2',k:'A',f:'po:seu:fp',n:'mão',s:'Lave {_} mãos antes do jantar.',en:'Wash your hands before dinner.'},
 {id:'p2-fp-7',u:'p2',k:'A',f:'po:seu:fp',n:'aula',s:'Quando começam {_} aulas?',en:'When do your classes start?'},
 {id:'p2-fp-8',u:'p2',k:'A',f:'po:seu:fp',n:'luva',s:'Você esqueceu {_} luvas.',en:'You forgot your gloves.'},
 // A · p3 nosso m
 {id:'p3-m-1',u:'p3',k:'A',f:'po:nosso:m',n:'voo',s:'{_} voo sai às nove.',en:'Our flight leaves at nine.'},
 {id:'p3-m-2',u:'p3',k:'A',f:'po:nosso:m',n:'hotel',s:'Este é {_} hotel.',en:'This is our hotel.'},
 {id:'p3-m-3',u:'p3',k:'A',f:'po:nosso:m',n:'carro',s:'{_} carro está na garagem.',en:'Our car is in the garage.'},
 {id:'p3-m-4',u:'p3',k:'A',f:'po:nosso:m',n:'apartamento',s:'{_} apartamento é pequeno.',en:'Our flat is small.'},
 {id:'p3-m-5',u:'p3',k:'A',f:'po:nosso:m',n:'filho',s:'{_} filho tem dois anos.',en:'Our son is two years old.'},
 {id:'p3-m-6',u:'p3',k:'A',f:'po:nosso:m',n:'time',s:'{_} time ganhou o jogo!',en:'Our team won the game!'},
 {id:'p3-m-7',u:'p3',k:'A',f:'po:nosso:m',n:'professor',s:'Você conhece {_} professor?',en:'Do you know our teacher?'},
 {id:'p3-m-8',u:'p3',k:'A',f:'po:nosso:m',n:'cachorro',s:'Vamos passear com {_} cachorro.',en:'We\'re going for a walk with our dog.'},
 // A · p3 nosso f
 {id:'p3-f-1',u:'p3',k:'A',f:'po:nosso:f',n:'família',s:'{_} família é grande.',en:'Our family is big.'},
 {id:'p3-f-2',u:'p3',k:'A',f:'po:nosso:f',n:'reunião',s:'{_} reunião é às dez.',en:'Our meeting is at ten.'},
 {id:'p3-f-3',u:'p3',k:'A',f:'po:nosso:f',n:'casa',s:'Vamos pintar {_} casa.',en:'We\'re going to paint our house.'},
 {id:'p3-f-4',u:'p3',k:'A',f:'po:nosso:f',n:'filha',s:'{_} filha já sabe ler.',en:'Our daughter can already read.'},
 {id:'p3-f-5',u:'p3',k:'A',f:'po:nosso:f',n:'cidade',s:'{_} cidade tem praia.',en:'Our city has a beach.'},
 {id:'p3-f-6',u:'p3',k:'A',f:'po:nosso:f',n:'mesa',s:'Esta é {_} mesa.',en:'This is our table.'},
 {id:'p3-f-7',u:'p3',k:'A',f:'po:nosso:f',n:'escola',s:'{_} escola fecha às seis.',en:'Our school closes at six.'},
 {id:'p3-f-8',u:'p3',k:'A',f:'po:nosso:f',n:'viagem',s:'{_} viagem foi ótima.',en:'Our trip was great.'},
 // A · p3 nosso mp
 {id:'p3-mp-1',u:'p3',k:'A',f:'po:nosso:mp',n:'vizinho',s:'{_} vizinhos são legais.',en:'Our neighbours are nice.'},
 {id:'p3-mp-2',u:'p3',k:'A',f:'po:nosso:mp',n:'filho',s:'{_} filhos estão na escola.',en:'Our children are at school.'},
 {id:'p3-mp-3',u:'p3',k:'A',f:'po:nosso:mp',n:'ingresso',s:'Comprei {_} ingressos.',en:'I bought our tickets.'},
 {id:'p3-mp-4',u:'p3',k:'A',f:'po:nosso:mp',n:'primo',s:'{_} primos moram no campo.',en:'Our cousins live in the countryside.'},
 {id:'p3-mp-5',u:'p3',k:'A',f:'po:nosso:mp',n:'amigo',s:'Estes são {_} amigos.',en:'These are our friends.'},
 {id:'p3-mp-6',u:'p3',k:'A',f:'po:nosso:mp',n:'plano',s:'{_} planos mudaram.',en:'Our plans have changed.'},
 {id:'p3-mp-7',u:'p3',k:'A',f:'po:nosso:mp',n:'passaporte',s:'Onde estão {_} passaportes?',en:'Where are our passports?'},
 {id:'p3-mp-8',u:'p3',k:'A',f:'po:nosso:mp',n:'gato',s:'{_} gatos dormem o dia todo.',en:'Our cats sleep all day.'},
 // A · p3 nosso fp
 {id:'p3-fp-1',u:'p3',k:'A',f:'po:nosso:fp',n:'mala',s:'Estas são {_} malas.',en:'These are our suitcases.'},
 {id:'p3-fp-2',u:'p3',k:'A',f:'po:nosso:fp',n:'amiga',s:'Vamos convidar {_} amigas.',en:'We\'re going to invite our friends.'},
 {id:'p3-fp-3',u:'p3',k:'A',f:'po:nosso:fp',n:'bicicleta',s:'{_} bicicletas são novas.',en:'Our bicycles are new.'},
 {id:'p3-fp-4',u:'p3',k:'A',f:'po:nosso:fp',n:'filha',s:'{_} filhas são gêmeas.',en:'Our daughters are twins.'},
 {id:'p3-fp-5',u:'p3',k:'A',f:'po:nosso:fp',n:'aula',s:'{_} aulas são à noite.',en:'Our classes are in the evening.'},
 {id:'p3-fp-6',u:'p3',k:'A',f:'po:nosso:fp',n:'roupa',s:'{_} roupas estão secas.',en:'Our clothes are dry.'},
 {id:'p3-fp-7',u:'p3',k:'A',f:'po:nosso:fp',n:'cadeira',s:'Alguém pegou {_} cadeiras!',en:'Somebody took our chairs!'},
 {id:'p3-fp-8',u:'p3',k:'A',f:'po:nosso:fp',n:'tia',s:'Vamos visitar {_} tias.',en:'We\'re going to visit our aunts.'},
 // B · p4 dele
 {id:'p4-dele-1',u:'p4',k:'B',f:'po:dele',n:'irmã',own:'O Rui',s:'O Rui tem uma irmã. A irmã {_} mora em Natal.',en:'Rui has a sister. His sister lives in Natal.'},
 {id:'p4-dele-2',u:'p4',k:'B',f:'po:dele',n:'casa',own:'o Téo',s:'Este é o Téo, e esta é a casa {_}.',en:'This is Téo, and this is his house.'},
 {id:'p4-dele-3',u:'p4',k:'B',f:'po:dele',n:'moto',own:'O Pedro',s:'O Pedro tem uma moto. A moto {_} é vermelha.',en:'Pedro has a motorbike. His motorbike is red.'},
 {id:'p4-dele-4',u:'p4',k:'B',f:'po:dele',n:'mãe',own:'o Caio',s:'Você conhece o Caio? A mãe {_} é médica.',en:'Do you know Caio? His mother is a doctor.'},
 {id:'p4-dele-5',u:'p4',k:'B',f:'po:dele',n:'cachorro',own:'Meu irmão',s:'Meu irmão tem um cachorro. O cachorro {_} é enorme.',en:'My brother has a dog. His dog is huge.'},
 {id:'p4-dele-6',u:'p4',k:'B',f:'po:dele',n:'guitarra',own:'Meu primo',s:'Meu primo tem uma guitarra. A guitarra {_} é azul.',en:'My cousin has a guitar. His guitar is blue.'},
 {id:'p4-dele-7',u:'p4',k:'B',f:'po:dele',n:'filho',own:'o João',s:'Aquele é o João, e aquele é o filho {_}.',en:'That\'s João, and that\'s his son.'},
 {id:'p4-dele-8',u:'p4',k:'B',f:'po:dele',n:'voz',own:'O cantor',s:'O cantor é ótimo: a voz {_} é linda.',en:'The singer is great: his voice is beautiful.'},
 // B · p4 dela
 {id:'p4-dela-1',u:'p4',k:'B',f:'po:dela',n:'carro',own:'A Ana',s:'A Ana tem um carro novo. O carro {_} é azul.',en:'Ana has a new car. Her car is blue.'},
 {id:'p4-dela-2',u:'p4',k:'B',f:'po:dela',n:'pai',own:'a Bia',s:'Você conhece a Bia? O pai {_} é médico.',en:'Do you know Bia? Her father is a doctor.'},
 {id:'p4-dela-3',u:'p4',k:'B',f:'po:dela',n:'quarto',own:'a Lia',s:'Esta é a Lia, e este é o quarto {_}.',en:'This is Lia, and this is her room.'},
 {id:'p4-dela-4',u:'p4',k:'B',f:'po:dela',n:'gato',own:'Minha tia',s:'Minha tia tem um gato. O gato {_} se chama Nino.',en:'My aunt has a cat. Her cat is called Nino.'},
 {id:'p4-dela-5',u:'p4',k:'B',f:'po:dela',n:'bicicleta',own:'A Júlia',s:'A Júlia tem uma bicicleta. A bicicleta {_} é verde.',en:'Júlia has a bicycle. Her bicycle is green.'},
 {id:'p4-dela-6',u:'p4',k:'B',f:'po:dela',n:'time',own:'Minha irmã',s:'Minha irmã está feliz: o time {_} ganhou.',en:'My sister is happy: her team won.'},
 {id:'p4-dela-7',u:'p4',k:'B',f:'po:dela',n:'vestido',own:'a Maria',s:'Olha a Maria! O vestido {_} é lindo.',en:'Look at Maria! Her dress is lovely.'},
 {id:'p4-dela-8',u:'p4',k:'B',f:'po:dela',n:'sorriso',own:'a menina',s:'Olha a menina! O sorriso {_} é lindo.',en:'Look at the girl! Her smile is lovely.'},
 // B · p4 deles
 {id:'p4-deles-1',u:'p4',k:'B',f:'po:deles',n:'filho',own:'A Ana e o Rui',s:'A Ana e o Rui têm dois filhos. Os filhos {_} estudam aqui.',en:'Ana and Rui have two children. Their children study here.'},
 {id:'p4-deles-2',u:'p4',k:'B',f:'po:deles',n:'casa',own:'Meus avós',s:'Meus avós têm uma casa na praia. A casa {_} é linda.',en:'My grandparents have a beach house. Their house is lovely.'},
 {id:'p4-deles-3',u:'p4',k:'B',f:'po:deles',n:'loja',own:'Meus tios',s:'Meus tios têm uma loja. A loja {_} abre cedo.',en:'My aunt and uncle have a shop. Their shop opens early.'},
 {id:'p4-deles-4',u:'p4',k:'B',f:'po:deles',n:'carro',own:'O Pedro e o Caio',s:'O Pedro e o Caio têm um carro. O carro {_} é velho.',en:'Pedro and Caio have a car. Their car is old.'},
 {id:'p4-deles-5',u:'p4',k:'B',f:'po:deles',n:'filha',own:'o Téo e a Lia',s:'Estes são o Téo e a Lia, e esta é a filha {_}.',en:'These are Téo and Lia, and this is their daughter.'},
 {id:'p4-deles-6',u:'p4',k:'B',f:'po:deles',n:'cachorro',own:'Meus vizinhos',s:'Meus vizinhos têm um cachorro. O cachorro {_} late muito.',en:'My neighbours have a dog. Their dog barks a lot.'},
 {id:'p4-deles-7',u:'p4',k:'B',f:'po:deles',n:'professora',own:'Os meninos',s:'Os meninos estão felizes: a professora {_} voltou.',en:'The boys are happy: their teacher is back.'},
 {id:'p4-deles-8',u:'p4',k:'B',f:'po:deles',n:'banda',own:'Meus primos',s:'Meus primos têm uma banda. A banda {_} toca samba.',en:'My cousins have a band. Their band plays samba.'},
 // B · p4 delas
 {id:'p4-delas-1',u:'p4',k:'B',f:'po:delas',n:'restaurante',own:'A Bia e a Lia',s:'A Bia e a Lia têm um restaurante. O restaurante {_} é ótimo.',en:'Bia and Lia have a restaurant. Their restaurant is great.'},
 {id:'p4-delas-2',u:'p4',k:'B',f:'po:delas',n:'banda',own:'Minhas primas',s:'Minhas primas têm uma banda. A banda {_} é famosa.',en:'My cousins have a band. Their band is famous.'},
 {id:'p4-delas-3',u:'p4',k:'B',f:'po:delas',n:'apartamento',own:'A Ana e a Maria',s:'A Ana e a Maria têm um apartamento. O apartamento {_} é grande.',en:'Ana and Maria have a flat. Their flat is big.'},
 {id:'p4-delas-4',u:'p4',k:'B',f:'po:delas',n:'carro',own:'Minhas tias',s:'Minhas tias têm um carro. O carro {_} é amarelo.',en:'My aunts have a car. Their car is yellow.'},
 {id:'p4-delas-5',u:'p4',k:'B',f:'po:delas',n:'time',own:'As meninas',s:'As meninas estão felizes: o time {_} ganhou!',en:'The girls are happy: their team won!'},
 {id:'p4-delas-6',u:'p4',k:'B',f:'po:delas',n:'pai',own:'a Júlia e a Bia',s:'Estas são a Júlia e a Bia, e este é o pai {_}.',en:'These are Júlia and Bia, and this is their father.'},
 {id:'p4-delas-7',u:'p4',k:'B',f:'po:delas',n:'gato',own:'Minhas irmãs',s:'Minhas irmãs têm um gato. O gato {_} é preto.',en:'My sisters have a cat. Their cat is black.'},
 {id:'p4-delas-8',u:'p4',k:'B',f:'po:delas',n:'casa',own:'Minhas amigas',s:'Minhas amigas têm uma casa no campo. A casa {_} é antiga.',en:'My friends have a house in the country. Their house is old.'},
 // B · p5 dele
 {id:'p5-dele-1',u:'p5',k:'B',f:'pd:dele',n:'carro',own:'o Téo',s:'Ana, o Téo chegou. O carro {_} está lá fora.',en:'Ana, Téo is here. His car is outside.'},
 {id:'p5-dele-2',u:'p5',k:'B',f:'pd:dele',n:'mochila',own:'o Rui',s:'Bia, o Rui saiu, mas a mochila {_} ficou aqui.',en:'Bia, Rui left, but his backpack is still here.'},
 {id:'p5-dele-3',u:'p5',k:'B',f:'pd:dele',n:'chave',own:'o Pedro',s:'Lia, o Pedro já foi, mas a chave {_} ficou na mesa.',en:'Lia, Pedro has gone, but his key is still on the table.'},
 {id:'p5-dele-4',u:'p5',k:'B',f:'pd:dele',n:'celular',own:'o Caio',s:'Maria, você viu o Caio? O celular {_} está tocando.',en:'Maria, have you seen Caio? His phone is ringing.'},
 {id:'p5-dele-5',u:'p5',k:'B',f:'pd:dele',n:'bolsa',own:'o João',s:'Júlia, o João voltou. A bolsa {_} está no sofá.',en:'Júlia, João is back. His bag is on the sofa.'},
 {id:'p5-dele-6',u:'p5',k:'B',f:'pd:dele',n:'comida',own:'o Rui',s:'Ana, você chamou o Rui? A comida {_} está pronta.',en:'Ana, did you call Rui? His food is ready.'},
 {id:'p5-dele-7',u:'p5',k:'B',f:'pd:dele',n:'casa',own:'o Téo',s:'Bia, o Téo se mudou. A casa {_} é perto daqui.',en:'Bia, Téo has moved. His house is near here.'},
 {id:'p5-dele-8',u:'p5',k:'B',f:'pd:dele',n:'voo',own:'o Pedro',s:'Lia, o Pedro ligou. O voo {_} atrasou.',en:'Lia, Pedro called. His flight is late.'},
 // B · p5 dela
 {id:'p5-dela-1',u:'p5',k:'B',f:'pd:dela',n:'casaco',own:'a Bia',s:'Rui, você viu a Bia? O casaco {_} está aqui.',en:'Rui, have you seen Bia? Her coat is here.'},
 {id:'p5-dela-2',u:'p5',k:'B',f:'pd:dela',n:'voo',own:'a Lia',s:'Téo, a Lia ligou. O voo {_} atrasou.',en:'Téo, Lia called. Her flight is late.'},
 {id:'p5-dela-3',u:'p5',k:'B',f:'pd:dela',n:'carro',own:'a Ana',s:'Pedro, a Ana chegou. O carro {_} está na rua.',en:'Pedro, Ana is here. Her car is in the street.'},
 {id:'p5-dela-4',u:'p5',k:'B',f:'pd:dela',n:'café',own:'a Maria',s:'Caio, você chamou a Maria? O café {_} está frio.',en:'Caio, did you call Maria? Her coffee is cold.'},
 {id:'p5-dela-5',u:'p5',k:'B',f:'pd:dela',n:'bolsa',own:'a Júlia',s:'João, a Júlia saiu, mas a bolsa {_} ficou aqui.',en:'João, Júlia left, but her bag is still here.'},
 {id:'p5-dela-6',u:'p5',k:'B',f:'pd:dela',n:'livro',own:'a Bia',s:'Téo, a Bia já foi, mas o livro {_} ficou na mesa.',en:'Téo, Bia has gone, but her book is still on the table.'},
 {id:'p5-dela-7',u:'p5',k:'B',f:'pd:dela',n:'celular',own:'a Lia',s:'Rui, você viu a Lia? O celular {_} está tocando.',en:'Rui, have you seen Lia? Her phone is ringing.'},
 {id:'p5-dela-8',u:'p5',k:'B',f:'pd:dela',n:'apartamento',own:'a Ana',s:'Pedro, a Ana se mudou. O apartamento {_} é enorme.',en:'Pedro, Ana has moved. Her flat is huge.'},
 // C · p5 seu
 {id:'p5-seu-1',u:'p5',k:'C',f:'pd:seu',n:'carro',s:'Ana, o Téo está lavando {_} carro.',en:'Ana, Téo is washing your car.'},
 {id:'p5-seu-2',u:'p5',k:'C',f:'pd:seu',n:'bolo',s:'Téo, a Ana adorou {_} bolo.',en:'Téo, Ana loved your cake.'},
 {id:'p5-seu-3',u:'p5',k:'C',f:'pd:seu',n:'celular',s:'Rui, a Lia achou {_} celular!',en:'Rui, Lia found your phone!'},
 {id:'p5-seu-4',u:'p5',k:'C',f:'pd:seu',n:'número',s:'Bia, o Pedro quer {_} número.',en:'Bia, Pedro wants your number.'},
 {id:'p5-seu-5',u:'p5',k:'C',f:'pd:seu',n:'livro',s:'Lia, o Caio está lendo {_} livro.',en:'Lia, Caio is reading your book.'},
 {id:'p5-seu-6',u:'p5',k:'C',f:'pd:seu',n:'nome',s:'João, a Maria esqueceu {_} nome.',en:'João, Maria forgot your name.'},
 {id:'p5-seu-7',u:'p5',k:'C',f:'pd:seu',n:'café',s:'Pedro, a Júlia tomou {_} café!',en:'Pedro, Júlia drank your coffee!'},
 {id:'p5-seu-8',u:'p5',k:'C',f:'pd:seu',n:'guarda-chuva',s:'Maria, o Rui pegou {_} guarda-chuva.',en:'Maria, Rui took your umbrella.'},
 // C · p5 sua
 {id:'p5-sua-1',u:'p5',k:'C',f:'pd:sua',n:'carteira',s:'Rui, a Bia achou {_} carteira!',en:'Rui, Bia found your wallet!'},
 {id:'p5-sua-2',u:'p5',k:'C',f:'pd:sua',n:'mensagem',s:'Bia, a Lia leu {_} mensagem.',en:'Bia, Lia read your message.'},
 {id:'p5-sua-3',u:'p5',k:'C',f:'pd:sua',n:'casa',s:'Téo, a Ana adorou {_} casa.',en:'Téo, Ana loved your house.'},
 {id:'p5-sua-4',u:'p5',k:'C',f:'pd:sua',n:'chave',s:'Ana, o Téo está com {_} chave.',en:'Ana, Téo has your key.'},
 {id:'p5-sua-5',u:'p5',k:'C',f:'pd:sua',n:'bicicleta',s:'Lia, o Pedro consertou {_} bicicleta.',en:'Lia, Pedro fixed your bicycle.'},
 {id:'p5-sua-6',u:'p5',k:'C',f:'pd:sua',n:'ideia',s:'Caio, a Maria adorou {_} ideia.',en:'Caio, Maria loved your idea.'},
 {id:'p5-sua-7',u:'p5',k:'C',f:'pd:sua',n:'bolsa',s:'Júlia, o João achou {_} bolsa.',en:'Júlia, João found your bag.'},
 {id:'p5-sua-8',u:'p5',k:'C',f:'pd:sua',n:'foto',s:'Pedro, a Bia viu {_} foto no jornal.',en:'Pedro, Bia saw your photo in the newspaper.'},
 // D · p6 eu
 {id:'p6-eu-1',u:'p6',k:'D',f:'pq:eu',a:'meu',g:'m',s:'Este livro é seu? — É, é {_}.',en:'Is this book yours? Yes, it\'s mine.'},
 {id:'p6-eu-2',u:'p6',k:'D',f:'pq:eu',a:'minha',g:'f',s:'Esta bolsa é sua? — É, é {_}.',en:'Is this bag yours? Yes, it\'s mine.'},
 {id:'p6-eu-3',u:'p6',k:'D',f:'pq:eu',a:'minhas',g:'fp',s:'Estas malas são suas? — São, são {_}.',en:'Are these suitcases yours? Yes, they\'re mine.'},
 {id:'p6-eu-4',u:'p6',k:'D',f:'pq:eu',a:'meu',g:'m',s:'Este casaco é seu? — É, é {_}.',en:'Is this coat yours? Yes, it\'s mine.'},
 {id:'p6-eu-5',u:'p6',k:'D',f:'pq:eu',a:'meus',g:'mp',s:'Estes sapatos são seus? — São, são {_}.',en:'Are these shoes yours? Yes, they\'re mine.'},
 {id:'p6-eu-6',u:'p6',k:'D',f:'pq:eu',a:'minha',g:'f',s:'Esta moto é sua? — É, é {_}.',en:'Is this motorbike yours? Yes, it\'s mine.'},
 {id:'p6-eu-7',u:'p6',k:'D',f:'pq:eu',a:'meu',g:'m',s:'Aquele cachorro é seu? — É, é {_}.',en:'Is that dog yours? Yes, it\'s mine.'},
 {id:'p6-eu-8',u:'p6',k:'D',f:'pq:eu',a:'minhas',g:'fp',s:'Aquelas chaves são suas? — São, são {_}.',en:'Are those keys yours? Yes, they\'re mine.'},
 // D · p6 voce
 {id:'p6-voce-1',u:'p6',k:'D',f:'pq:voce',a:'sua',g:'f',s:'Esta xícara é minha? — É, é {_}.',en:'Is this cup mine? Yes, it\'s yours.'},
 {id:'p6-voce-2',u:'p6',k:'D',f:'pq:voce',a:'seu',g:'m',s:'Este copo é meu? — É, é {_}.',en:'Is this glass mine? Yes, it\'s yours.'},
 {id:'p6-voce-3',u:'p6',k:'D',f:'pq:voce',a:'seu',g:'m',s:'Este prato é meu? — É, é {_}.',en:'Is this plate mine? Yes, it\'s yours.'},
 {id:'p6-voce-4',u:'p6',k:'D',f:'pq:voce',a:'sua',g:'f',s:'Esta cadeira é minha? — É, é {_}.',en:'Is this chair mine? Yes, it\'s yours.'},
 {id:'p6-voce-5',u:'p6',k:'D',f:'pq:voce',a:'seus',g:'mp',s:'Estes livros são meus? — São, são {_}.',en:'Are these books mine? Yes, they\'re yours.'},
 {id:'p6-voce-6',u:'p6',k:'D',f:'pq:voce',a:'suas',g:'fp',s:'Estas flores são minhas? — São, são {_}.',en:'Are these flowers mine? Yes, they\'re yours.'},
 {id:'p6-voce-7',u:'p6',k:'D',f:'pq:voce',a:'seu',g:'m',s:'Este presente é meu? — É, é {_}!',en:'Is this present mine? Yes, it\'s yours!'},
 {id:'p6-voce-8',u:'p6',k:'D',f:'pq:voce',a:'sua',g:'f',s:'Aquela cama é minha? — É, é {_}.',en:'Is that bed mine? Yes, it\'s yours.'},
 // D · p6 nos
 {id:'p6-nos-1',u:'p6',k:'D',f:'pq:nos',a:'nosso',g:'m',s:'Este carro é de vocês? — É, é {_}.',en:'Is this car yours (you two)? Yes, it\'s ours.'},
 {id:'p6-nos-2',u:'p6',k:'D',f:'pq:nos',a:'nossa',g:'f',s:'Esta casa é de vocês? — É, é {_}.',en:'Is this house yours (you two)? Yes, it\'s ours.'},
 {id:'p6-nos-3',u:'p6',k:'D',f:'pq:nos',a:'nossas',g:'fp',s:'Estas malas são de vocês? — São, são {_}.',en:'Are these suitcases yours (you two)? Yes, they\'re ours.'},
 {id:'p6-nos-4',u:'p6',k:'D',f:'pq:nos',a:'nossos',g:'mp',s:'Estes gatos são de vocês? — São, são {_}.',en:'Are these cats yours (you two)? Yes, they\'re ours.'},
 {id:'p6-nos-5',u:'p6',k:'D',f:'pq:nos',a:'nossa',g:'f',s:'Esta loja é de vocês? — É, é {_}.',en:'Is this shop yours (you two)? Yes, it\'s ours.'},
 {id:'p6-nos-6',u:'p6',k:'D',f:'pq:nos',a:'nosso',g:'m',s:'Aquele barco é de vocês? — É, é {_}.',en:'Is that boat yours (you two)? Yes, it\'s ours.'},
 {id:'p6-nos-7',u:'p6',k:'D',f:'pq:nos',a:'nossos',g:'mp',s:'Estes ingressos são de vocês? — São, são {_}.',en:'Are these tickets yours (you two)? Yes, they\'re ours.'},
 {id:'p6-nos-8',u:'p6',k:'D',f:'pq:nos',a:'nossas',g:'fp',s:'Aquelas bicicletas são de vocês? — São, são {_}.',en:'Are those bicycles yours (you two)? Yes, they\'re ours.'},
 // D · p6 voces
 {id:'p6-voces-1',u:'p6',k:'D',f:'pq:voces',a:'de vocês',g:'f',s:'Esta mesa é nossa? — É, é {_}.',en:'Is this our table? Yes, it\'s yours.'},
 {id:'p6-voces-2',u:'p6',k:'D',f:'pq:voces',a:'de vocês',g:'m',s:'Este quarto é nosso? — É, é {_}.',en:'Is this our room? Yes, it\'s yours.'},
 {id:'p6-voces-3',u:'p6',k:'D',f:'pq:voces',a:'de vocês',g:'fp',s:'Estas cadeiras são nossas? — São, são {_}.',en:'Are these our chairs? Yes, they\'re yours.'},
 {id:'p6-voces-4',u:'p6',k:'D',f:'pq:voces',a:'de vocês',g:'mp',s:'Estes pratos são nossos? — São, são {_}.',en:'Are these our plates? Yes, they\'re yours.'},
 {id:'p6-voces-5',u:'p6',k:'D',f:'pq:voces',a:'de vocês',g:'f',s:'Esta pizza é nossa? — É, é {_}.',en:'Is this our pizza? Yes, it\'s yours.'},
 {id:'p6-voces-6',u:'p6',k:'D',f:'pq:voces',a:'de vocês',g:'m',s:'Aquele táxi é nosso? — É, é {_}.',en:'Is that our taxi? Yes, it\'s yours.'},
 {id:'p6-voces-7',u:'p6',k:'D',f:'pq:voces',a:'de vocês',g:'mp',s:'Estes lugares são nossos? — São, são {_}.',en:'Are these our seats? Yes, they\'re yours.'},
 {id:'p6-voces-8',u:'p6',k:'D',f:'pq:voces',a:'de vocês',g:'fp',s:'Estas toalhas são nossas? — São, são {_}.',en:'Are these our towels? Yes, they\'re yours.'},
 // D · p6 ele
 {id:'p6-ele-1',u:'p6',k:'D',f:'pq:ele',a:'dele',g:'f',s:'Esta casa é do Rui? — É, é {_}.',en:'Is this Rui\'s house? Yes, it\'s his.'},
 {id:'p6-ele-2',u:'p6',k:'D',f:'pq:ele',a:'dela',g:'m',s:'Este cachorro é da Ana? — É, é {_}.',en:'Is this Ana\'s dog? Yes, it\'s hers.'},
 {id:'p6-ele-3',u:'p6',k:'D',f:'pq:ele',a:'deles',g:'fp',s:'Estas chaves são da Bia e do Rui? — São, são {_}.',en:'Are these Bia and Rui\'s keys? Yes, they\'re theirs.'},
 {id:'p6-ele-4',u:'p6',k:'D',f:'pq:ele',a:'delas',g:'m',s:'Este quarto é da Lia e da Ana? — É, é {_}.',en:'Is this Lia and Ana\'s room? Yes, it\'s theirs.'},
 {id:'p6-ele-5',u:'p6',k:'D',f:'pq:ele',a:'dele',g:'f',s:'Esta mochila é sua? — Não, é do Téo. É {_}.',en:'Is this backpack yours? No, it\'s Téo\'s. It\'s his.'},
 {id:'p6-ele-6',u:'p6',k:'D',f:'pq:ele',a:'dela',g:'m',s:'Este casaco é seu? — Não, é da Maria. É {_}.',en:'Is this coat yours? No, it\'s Maria\'s. It\'s hers.'},
 {id:'p6-ele-7',u:'p6',k:'D',f:'pq:ele',a:'deles',g:'m',s:'Este carro é do Pedro e do Caio? — É, é {_}.',en:'Is this Pedro and Caio\'s car? Yes, it\'s theirs.'},
 {id:'p6-ele-8',u:'p6',k:'D',f:'pq:ele',a:'delas',g:'mp',s:'Estes livros são da Júlia e da Bia? — São, são {_}.',en:'Are these Júlia and Bia\'s books? Yes, they\'re theirs.'},
 // E · p7 mim
 {id:'p7-mim-1',u:'p7',k:'E',f:'pr:mim',a:'mim',s:'Este presente é para {_}?',en:'Is this present for me?'},
 {id:'p7-mim-2',u:'p7',k:'E',f:'pr:mim',a:'mim',s:'Ela sempre fala de {_}.',en:'She always talks about me.'},
 {id:'p7-mim-3',u:'p7',k:'E',f:'pr:mim',a:'mim',s:'O café é para {_}.',en:'The coffee is for me.'},
 {id:'p7-mim-4',u:'p7',k:'E',f:'pr:mim',a:'mim',s:'Eles gostam de {_}.',en:'They like me.'},
 {id:'p7-mim-5',u:'p7',k:'E',f:'pr:mim',a:'mim',s:'Você pode pagar por {_}?',en:'Can you pay for me?'},
 {id:'p7-mim-6',u:'p7',k:'E',f:'pr:mim',a:'mim',s:'Vocês vão à praia sem {_}?',en:'Are you going to the beach without me?'},
 {id:'p7-mim-7',u:'p7',k:'E',f:'pr:mim',a:'mim',s:'Ninguém sabe nada sobre {_}.',en:'Nobody knows anything about me.'},
 {id:'p7-mim-8',u:'p7',k:'E',f:'pr:mim',a:'mim',s:'Tem uma carta para {_}?',en:'Is there a letter for me?'},
 // E · p7 comigo
 {id:'p7-comigo-1',u:'p7',k:'E',f:'pr:comigo',a:'comigo',s:'Quer ir ao cinema {_}?',en:'Do you want to go to the cinema with me?'},
 {id:'p7-comigo-2',u:'p7',k:'E',f:'pr:comigo',a:'comigo',s:'Você quer dançar {_}?',en:'Do you want to dance with me?'},
 {id:'p7-comigo-3',u:'p7',k:'E',f:'pr:comigo',a:'comigo',s:'Minha avó mora {_}.',en:'My grandmother lives with me.'},
 {id:'p7-comigo-4',u:'p7',k:'E',f:'pr:comigo',a:'comigo',s:'Meu irmão trabalha {_}.',en:'My brother works with me.'},
 {id:'p7-comigo-5',u:'p7',k:'E',f:'pr:comigo',a:'comigo',s:'O gato dorme {_}.',en:'The cat sleeps with me.'},
 {id:'p7-comigo-6',u:'p7',k:'E',f:'pr:comigo',a:'comigo',s:'A Ana vai viajar {_}.',en:'Ana is going to travel with me.'},
 {id:'p7-comigo-7',u:'p7',k:'E',f:'pr:comigo',a:'comigo',s:'Você vem almoçar {_}?',en:'Are you coming to have lunch with me?'},
 {id:'p7-comigo-8',u:'p7',k:'E',f:'pr:comigo',a:'comigo',s:'O Rui está bravo {_}.',en:'Rui is angry with me.'},
 // E · p7 para a gente (AG)
 {id:'p7-gente-1',u:'p7',k:'E',f:'pr:gente',a:'a gente',s:'A vovó fez um bolo para {_}.',en:'Grandma made a cake for us.'},
 {id:'p7-gente-2',u:'p7',k:'E',f:'pr:gente',a:'a gente',s:'Eles não vão embora sem {_}.',en:'They won\'t leave without us.'},
 {id:'p7-gente-3',u:'p7',k:'E',f:'pr:gente',a:'a gente',s:'Eles vão viajar sem {_}?',en:'Are they travelling without us?'},
 {id:'p7-gente-4',u:'p7',k:'E',f:'pr:gente',a:'a gente',s:'O jornal falou sobre {_}.',en:'The newspaper talked about us.'},
 {id:'p7-gente-5',u:'p7',k:'E',f:'pr:gente',a:'a gente',s:'Todos olham para {_}.',en:'Everybody is looking at us.'},
 {id:'p7-gente-6',u:'p7',k:'E',f:'pr:gente',a:'a gente',s:'Esta mesa é para {_}?',en:'Is this table for us?'},
 {id:'p7-gente-7',u:'p7',k:'E',f:'pr:gente',a:'a gente',s:'O time joga contra {_}.',en:'The team is playing against us.'},
 {id:'p7-gente-8',u:'p7',k:'E',f:'pr:gente',a:'a gente',s:'Você pode cozinhar para {_}?',en:'Can you cook for us?'},
 // E · p7 com a gente (AG)
 {id:'p7-comgente-1',u:'p7',k:'E',f:'pr:comgente',a:'a gente',s:'Eles vão jantar com {_}.',en:'They\'re having dinner with us.'},
 {id:'p7-comgente-2',u:'p7',k:'E',f:'pr:comgente',a:'a gente',s:'Quer viajar com {_}?',en:'Do you want to travel with us?'},
 {id:'p7-comgente-3',u:'p7',k:'E',f:'pr:comgente',a:'a gente',s:'Meu avô mora com {_}.',en:'My grandfather lives with us.'},
 {id:'p7-comgente-4',u:'p7',k:'E',f:'pr:comgente',a:'a gente',s:'A Bia estuda com {_}.',en:'Bia studies with us.'},
 {id:'p7-comgente-5',u:'p7',k:'E',f:'pr:comgente',a:'a gente',s:'Você vem com {_}?',en:'Are you coming with us?'},
 {id:'p7-comgente-6',u:'p7',k:'E',f:'pr:comgente',a:'a gente',s:'O cachorro corre com {_}.',en:'The dog runs with us.'},
 {id:'p7-comgente-7',u:'p7',k:'E',f:'pr:comgente',a:'a gente',s:'A professora conversou com {_}.',en:'The teacher talked with us.'},
 {id:'p7-comgente-8',u:'p7',k:'E',f:'pr:comgente',a:'a gente',s:'O Téo quer jogar com {_}.',en:'Téo wants to play with us.'},
 // E · p7 ele
 {id:'p7-ele-1',u:'p7',k:'E',f:'pr:ele',a:'ele',s:'O Rui está sozinho. Vou almoçar com {_}.',en:'Rui is alone. I\'m going to have lunch with him.'},
 {id:'p7-ele-2',u:'p7',k:'E',f:'pr:ele',a:'ela',s:'A Ana faz aniversário hoje. Comprei flores para {_}.',en:'It\'s Ana\'s birthday today. I bought flowers for her.'},
 {id:'p7-ele-3',u:'p7',k:'E',f:'pr:ele',a:'eles',s:'Meus avós moram longe. Sempre ligo para {_}.',en:'My grandparents live far away. I always call them.'},
 {id:'p7-ele-4',u:'p7',k:'E',f:'pr:ele',a:'elas',s:'Minhas primas chegaram. Vou jantar com {_}.',en:'My cousins are here. I\'m having dinner with them.'},
 {id:'p7-ele-5',u:'p7',k:'E',f:'pr:ele',a:'ele',s:'O Téo está doente. Fiz uma sopa para {_}.',en:'Téo is ill. I made soup for him.'},
 {id:'p7-ele-6',u:'p7',k:'E',f:'pr:ele',a:'ela',s:'Minha mãe está cansada. Vou cozinhar para {_}.',en:'My mother is tired. I\'m going to cook for her.'},
 {id:'p7-ele-7',u:'p7',k:'E',f:'pr:ele',a:'eles',s:'A Bia e o Pedro são legais. Vou viajar com {_}.',en:'Bia and Pedro are nice. I\'m going to travel with them.'},
 {id:'p7-ele-8',u:'p7',k:'E',f:'pr:ele',a:'elas',s:'A Lia e a Maria saíram. Tem uma carta para {_}.',en:'Lia and Maria went out. There\'s a letter for them.'},
 {id:'p7-ele-9',u:'p7',k:'E',f:'pr:ele',a:'ele',s:'O Caio joga bem. Quero jogar com {_}.',en:'Caio plays well. I want to play with him.'},
 {id:'p7-ele-10',u:'p7',k:'E',f:'pr:ele',a:'ela',s:'A Júlia é muito engraçada. Todos gostam de {_}.',en:'Júlia is very funny. Everybody likes her.'}
];
window.ESTELAR_CONTENT=window.ESTELAR_CONTENT||{};
window.ESTELAR_CONTENT.poss={AGR,OWN,AFTER,SAFE,FAM,EN,LABELS,HINTS,HINT2,THINGS,ITEMS};
})();

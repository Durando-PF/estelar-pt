/* Estelar: English — the Shooter (Atirador) for direction 'en': gap sentences. Pure data → window.ESTELAR_PACKS.en.shooter.
   Design and rules: LEARNING_DESIGN_EN.md ("Content rules", "Gap item format").
   engine 'gaps': no pt generators. Each item is one everyday US-English sentence with one gap {_}:
     id    saved in progress (the question key is 'G:'+id): never rename or reuse one
     s     the sentence; {_} = the gap. At the start of a sentence the next word is written in lower case
           ("{_} life is hard."): the game capitalises the finished sentence.
     a     the right word; '-' = no article (shown as —)
     opts  wrong options: the mistakes Portuguese speakers really make. Each must be clearly wrong in US English.
           Pods = the answer + these (a 4-option step shows 3 when an item has 2).
     pt    a natural Brazilian Portuguese translation (shown and used as the first hint)
     why   the explanation in Portuguese (Por quê?); its first phrase is the one-line rule after a miss
   TOPICS: the topic's words (the forms the learner tracks: '<topic>:<word>'), its name, a gloss per word
   (Por quê? → "E as outras?") and a tip, all in Portuguese. LEVELS: one per topic (dashboard level badge).
   scene (optional): the topic's words can also come as an order to act on (js/game/questions.js genScene):
     zones  — near (bottom row) / far (top row); per word: its zone, plural, the other distance's word, Portuguese by gender
     owners — objects carry name tags; per word: the Portuguese owner word (dele / dela / deles)
     plus nouns, orders (English with {X} = the word, {N} = the noun; Portuguese per gender) and why per word.
   A step that wants more options never adds words beyond an item's own opts (another topic word may be right). */
(function(){
'use strict';
const TOPICS={
 art:{lvl:1,name:'a / an / the / sem artigo',words:['a','an','the','-'],noneName:'— (sem artigo)',
  gloss:{a:'antes de som de consoante: a car, a university (som de "iu")',
   an:'antes de som de vogal: an apple, an hour (o h não se pronuncia)',
   the:'uma coisa específica, que todo mundo sabe qual é: the sun, the door',
   '-':'sem artigo: ideias gerais, plurais em geral, países, idiomas, refeições'},
  tip:'O português usa artigo muito mais (a vida, o Brasil, o café da manhã). Em inglês, falar de algo em geral é sem artigo. E profissão sempre leva a / an: She\'s a doctor.'},
 place:{lvl:2,name:'in / on / at — lugares',words:['in','on','at'],
  gloss:{in:'dentro de um espaço: país, cidade, cômodo, carro, táxi',
   on:'sobre uma superfície; ônibus, trem e avião; rua sem número (EUA); TV e internet',
   at:'um ponto ou um lugar de atividade: at home, at work, at the door, at a party, endereço com número'},
  tip:'O português usa "em" para tudo (no Brasil, no ônibus, em casa). Em inglês você escolhe: in = dentro, on = em cima ou num transporte grande, at = um ponto.'},
 time:{lvl:3,name:'in / on / at — tempo',words:['in','on','at'],
  gloss:{in:'períodos longos: meses, anos, estações; in the morning / afternoon / evening; in 10 minutes = daqui a 10 minutos',
   on:'dias e datas: on Monday, on May 5th, on my birthday, on the weekend (EUA)',
   at:'hora exata e momentos: at 7, at noon, at night, at the moment'},
  tip:'Pense numa pirâmide: in = o maior (ano, mês), on = o dia, at = o ponto exato (a hora).'},
 dem:{lvl:4,name:'this / that / these / those',words:['this','that','these','those'],
  gloss:{this:'perto, um só: este / esta / isto',that:'longe, um só: esse / essa / aquele / aquilo',
   these:'perto, mais de um: estes / estas',those:'longe, mais de um: esses / aqueles'},
  tip:'O inglês tem só duas distâncias: perto (this / these) e longe (that / those). Esse e aquele viram os dois that.',
  scene:{type:'zones',
   zoneLabels:[['la','FAR · that'],['aqui','NEAR · this']],zoneName:{near:'near',far:'far'},
   act:{shoot:'atire no alvo.',touch:'voe até o alvo (não atire).'},
   words:{this:{zone:'near',other:'that',pt:{m:'este',f:'esta'}},that:{zone:'far',other:'this',pt:{m:'aquele',f:'aquela'}},
    these:{zone:'near',pl:1,other:'those',pt:{m:'estes',f:'estas'}},those:{zone:'far',pl:1,other:'these',pt:{m:'aqueles',f:'aquelas'}}},
   nouns:[{w:'ship',pl:'ships',k:'ship',pt:'nave',ptpl:'naves',g:'f'},{w:'asteroid',pl:'asteroids',k:'asteroid',pt:'asteroide',ptpl:'asteroides',g:'m'},
    {w:'satellite',pl:'satellites',k:'sat',pt:'satélite',ptpl:'satélites',g:'m'},{w:'station',pl:'stations',k:'station',pt:'estação',ptpl:'estações',g:'f'},
    {w:'box',pl:'boxes',k:'box',pt:'caixa',ptpl:'caixas',g:'f'},{w:'planet',pl:'planets',k:'planet',pt:'planeta',ptpl:'planetas',g:'m'}],
   orders:[{t:'Shoot {X} {N}!',act:'shoot',pt:{m:'Atire n{D} {n}!',f:'Atire n{D} {n}!'}},
    {t:'Destroy {X} {N}!',act:'shoot',pt:{m:'Destrua {D} {n}!',f:'Destrua {D} {n}!'}},
    {t:'Fly to {X} {N}.',act:'touch',pt:{m:'Voe até {D} {n}.',f:'Voe até {D} {n}.'}}],
   why:{this:'Perto de você (a fileira de baixo) e um só: this. Longe, na fileira de cima: that.',
    that:'Longe de você (a fileira de cima) e um só: that. Em inglês não existe uma distância do meio: esse e aquele são that.',
    these:'Perto de você (a fileira de baixo) e mais de um: these. Longe: those.',
    those:'Longe de você (a fileira de cima) e mais de um: those. Perto: these.'}}},
 poss:{lvl:5,name:'his / her / its / their',words:['his','her','its','their'],
  gloss:{his:'de um homem (dele)',her:'de uma mulher (dela)',its:'de uma coisa, um animal ou um lugar',their:'de mais de uma pessoa ou coisa (deles / delas)'},
  tip:'Em português seu / sua combina com a coisa (a namorada → sua namorada). Em inglês his / her combina com o dono: Pedro and his girlfriend.',
  scene:{type:'owners',act:{shoot:'atire no alvo.',touch:'voe até o alvo (não atire).'},
   words:{his:{pt:'dele'},her:{pt:'dela'},their:{pt:'deles'}},
   owners:{f:[{tag:'👩 Ana'},{tag:'👩 Maria'},{tag:'👩 Julia'}],m:[{tag:'👨 Pedro'},{tag:'👨 Lucas'},{tag:'👨 João'}],
    pair:[{tag:'👩👨 Clara & Paulo'},{tag:'👨👨 Rafael & Davi'},{tag:'👩👩 Laura & Sofia'}]},
   nouns:[{w:'ship',k:'ship',pt:'nave',g:'f'},{w:'station',k:'station',pt:'estação',g:'f'},{w:'box',k:'box',pt:'caixa',g:'f'},
    {w:'satellite',k:'sat',pt:'satélite',g:'m'}],
   orders:[{t:'Fly to {X} {N}.',act:'touch',pt:{m:'Voe até o {n} {D}.',f:'Voe até a {n} {D}.'}},
    {t:'Go to {X} {N}.',act:'touch',pt:{m:'Vá até o {n} {D}.',f:'Vá até a {n} {D}.'}}],
   why:{his:'O dono é um homem: his (dele). Não importa se a coisa é masculina ou feminina em português.',
    her:'A dona é uma mulher: her (dela). Não importa se a coisa é masculina ou feminina em português.',
    their:'Os donos são duas pessoas: their (deles / delas).'}}},
 aux:{lvl:6,name:"do / does / don't / doesn't",words:['do','does',"don't","doesn't"],
  gloss:{do:'perguntas com I, you, we, they e plurais',does:'perguntas com he, she, it (uma pessoa ou coisa)',
   "don't":'negativa com I, you, we, they e plurais',"doesn't":'negativa com he, she, it (uma pessoa ou coisa)'},
  tip:"Em português a entonação basta (Você gosta?). Em inglês a pergunta e a negativa precisam do ajudante: Do you like…? She doesn't like…. Com does / doesn't o verbo perde o -s: Does she like…?"}
};
const art=[
 {id:'art-a-job-1',s:"She's {_} doctor.",a:'a',opts:['-','the'],pt:'Ela é médica.',why:'Profissão leva a / an em inglês: She\'s a doctor. Em português não usamos artigo, mas em inglês ele é obrigatório.'},
 {id:'art-a-job-2',s:'My brother is {_} teacher.',a:'a',opts:['-','an'],pt:'Meu irmão é professor.',why:'Profissão leva a / an. teacher começa com som de consoante (t), então a.'},
 {id:'art-a-university',s:'Harvard is {_} university.',a:'a',opts:['an','-'],pt:'Harvard é uma universidade.',why:'a / an vai pelo som, não pela letra: university começa com som de "iu" (consoante), então a university.'},
 {id:'art-a-car',s:'I want to buy {_} car.',a:'a',opts:['an','-'],pt:'Quero comprar um carro.',why:'Um carro qualquer, um só: a. car começa com som de consoante.'},
 {id:'art-a-one-hour',s:"It's {_} one-hour flight.",a:'a',opts:['an','-'],pt:'É um voo de uma hora.',why:'Vai pelo som: one se pronuncia "uan", com som de consoante (w), então a one-hour flight.'},
 {id:'art-a-european',s:'Is this {_} European car?',a:'a',opts:['an','-'],pt:'Este carro é europeu?',why:'Vai pelo som: European começa com som de "iu", então a. A letra E não importa.'},
 {id:'art-a-dog',s:'We have {_} dog and two cats.',a:'a',opts:['an','-'],pt:'Temos um cachorro e dois gatos.',why:'Uma coisa só, no singular: a. dog começa com som de consoante.'},
 {id:'art-an-engineer',s:"I'm {_} engineer.",a:'an',opts:['a','-'],pt:'Sou engenheiro.',why:'Profissão leva a / an. engineer começa com som de vogal, então an.'},
 {id:'art-an-hour',s:'The bus comes in {_} hour.',a:'an',opts:['a','-'],pt:'O ônibus chega em uma hora.',why:'O h de hour não se pronuncia: o som começa com vogal, então an hour.'},
 {id:'art-an-apple',s:'Do you want {_} apple?',a:'an',opts:['a','-'],pt:'Você quer uma maçã?',why:'apple começa com som de vogal, então an.'},
 {id:'art-an-umbrella',s:"Take {_} umbrella. It's raining.",a:'an',opts:['a','-'],pt:'Leva um guarda-chuva. Está chovendo.',why:'umbrella começa com som de vogal (â), então an.'},
 {id:'art-an-honest',s:"He's {_} honest man.",a:'an',opts:['a','-'],pt:'Ele é um homem honesto.',why:'O h de honest é mudo: o som começa com vogal, então an.'},
 {id:'art-an-email',s:'I got {_} email from my boss.',a:'an',opts:['a','-'],pt:'Recebi um e-mail do meu chefe.',why:'email começa com som de vogal (i), então an.'},
 {id:'art-an-mba',s:'She has {_} MBA.',a:'an',opts:['a','-'],pt:'Ela tem um MBA.',why:'Vai pelo som: MBA se lê "em-bi-ei", começa com som de vogal, então an.'},
 {id:'art-an-idea',s:'I have {_} idea!',a:'an',opts:['a','-'],pt:'Tenho uma ideia!',why:'idea começa com som de vogal (ai), então an.'},
 {id:'art-the-sun',s:'{_} sun is very hot today.',a:'the',opts:['-','a'],pt:'O sol está muito quente hoje.',why:'Só existe um sol, todo mundo sabe qual é: the.'},
 {id:'art-the-door',s:'Can you close {_} door, please?',a:'the',opts:['-','an'],pt:'Você pode fechar a porta, por favor?',why:'A porta daqui, que os dois sabem qual é: the.'},
 {id:'art-the-moon',s:'Look at {_} moon!',a:'the',opts:['-','a'],pt:'Olha a lua!',why:'Só existe uma lua, todo mundo sabe qual é: the.'},
 {id:'art-the-first',s:"This is {_} first time I'm in New York.",a:'the',opts:['-','a'],pt:'É a primeira vez que estou em Nova York.',why:'Antes de first, second, last: the.'},
 {id:'art-the-best',s:"She's {_} best player on the team.",a:'the',opts:['-','a'],pt:'Ela é a melhor jogadora do time.',why:'Com best e worst (o melhor, o pior): the.'},
 {id:'art-the-us',s:'My cousin lives in {_} United States.',a:'the',opts:['-','a'],pt:'Meu primo mora nos Estados Unidos.',why:'A maioria dos países não leva artigo (Brazil, Canada), mas nomes com States, Kingdom ou Republic levam: the United States.'},
 {id:'art-none-life',s:'{_} life is hard sometimes.',a:'-',opts:['the','a'],pt:'A vida às vezes é difícil.',why:'Falando de algo em geral (a vida, o amor, o tempo), o inglês não usa artigo: Life is hard. Em português dizemos "a vida".'},
 {id:'art-none-brazil',s:"I'm from {_} Brazil.",a:'-',opts:['the','a'],pt:'Sou do Brasil.',why:'Países em geral não levam artigo em inglês: Brazil, Canada, Japan. "do Brasil" tem o artigo, from Brazil não.'},
 {id:'art-none-coffee',s:'I drink {_} coffee every morning.',a:'-',opts:['the','an'],pt:'Tomo café toda manhã.',why:'Coisas que não se contam (café, água, dinheiro), em sentido geral: sem artigo.'},
 {id:'art-none-music',s:'Do you like {_} music?',a:'-',opts:['a','an'],pt:'Você gosta de música?',why:'Gostar de algo em geral: sem artigo. music não se conta, então nunca a / an.'},
 {id:'art-none-english',s:'She speaks {_} English very well.',a:'-',opts:['the','an'],pt:'Ela fala inglês muito bem.',why:'Idiomas não levam artigo: speak English, learn Portuguese.'},
 {id:'art-none-breakfast',s:'We have {_} breakfast at seven.',a:'-',opts:['the','a'],pt:'A gente toma café da manhã às sete.',why:'Refeições (breakfast, lunch, dinner) em geral: sem artigo.'},
 {id:'art-none-money',s:"{_} money doesn't buy happiness.",a:'-',opts:['the','a'],pt:'Dinheiro não compra felicidade.',why:'Ideias gerais (dinheiro, vida, amor) não levam artigo em inglês, mesmo quando o português usa "o / a".'},
 {id:'art-none-cats',s:'{_} cats sleep a lot.',a:'-',opts:['a','an'],pt:'Gatos dormem muito.',why:'Plural em sentido geral (os gatos em geral): sem artigo. a / an nunca vem antes de plural.'},
 {id:'art-none-work',s:'I go to {_} work by bus.',a:'-',opts:['the','a'],pt:'Vou para o trabalho de ônibus.',why:'go to work, go to school, go home: sem artigo. Em português dizemos "o trabalho", em inglês não.'}
];
const place=[
 {id:'place-in-country',s:'I live {_} Brazil.',a:'in',opts:['at','on'],pt:'Eu moro no Brasil.',why:'Países e cidades: in. (at = um ponto exato; on = em cima de uma superfície.)'},
 {id:'place-in-city',s:'My parents live {_} Rio.',a:'in',opts:['at','on'],pt:'Meus pais moram no Rio.',why:'Cidades: in.'},
 {id:'place-in-car',s:'The kids are {_} the car.',a:'in',opts:['on','at'],pt:'As crianças estão no carro.',why:'Carro e táxi: in (você entra e senta, não dá para andar em pé). Ônibus, trem e avião: on.'},
 {id:'place-in-kitchen',s:'Mom is {_} the kitchen.',a:'in',opts:['on','at'],pt:'A mãe está na cozinha.',why:'Cômodos e espaços fechados: in the kitchen, in the bedroom.'},
 {id:'place-in-drawer',s:'Your keys are {_} the drawer.',a:'in',opts:['on','at'],pt:'Suas chaves estão na gaveta.',why:'Dentro de algo (gaveta, caixa, bolsa): in.'},
 {id:'place-in-picture',s:'Who is the man {_} the picture?',a:'in',opts:['on','at'],pt:'Quem é o homem na foto?',why:'Pessoas numa foto ou num quadro: in the picture.'},
 {id:'place-in-taxi',s:'I left my phone {_} a taxi.',a:'in',opts:['on','at'],pt:'Esqueci meu celular num táxi.',why:'Carro e táxi: in. Ônibus, trem e avião: on.'},
 {id:'place-in-world',s:"It's the biggest city {_} the world.",a:'in',opts:['on','at'],pt:'É a maior cidade do mundo.',why:'in the world = no mundo. Depois de biggest, best etc., o lugar vem com in.'},
 {id:'place-on-bus',s:"I'm {_} the bus now.",a:'on',opts:['in','at'],pt:'Estou no ônibus agora.',why:'Ônibus, trem, avião, barco: on. (in = carro e táxi.)'},
 {id:'place-on-plane',s:"There's no Wi-Fi {_} the plane.",a:'on',opts:['in','at'],pt:'Não tem wi-fi no avião.',why:'Ônibus, trem, avião: on.'},
 {id:'place-on-table',s:'Your phone is {_} the table.',a:'on',opts:['in','at'],pt:'Seu celular está na mesa.',why:'Em cima de uma superfície: on the table, on the floor.'},
 {id:'place-on-wall',s:"There's a clock {_} the wall.",a:'on',opts:['in','at'],pt:'Tem um relógio na parede.',why:'Preso numa superfície (parede, porta, teto): on.'},
 {id:'place-on-floor',s:"Don't sit {_} the floor.",a:'on',opts:['in','at'],pt:'Não senta no chão.',why:'Em cima de uma superfície: on the floor.'},
 {id:'place-on-street',s:'We live {_} Oak Street.',a:'on',opts:['in','at'],pt:'Moramos na Oak Street.',why:'Nome de rua sem número, no inglês americano: on Oak Street. Com número: at 25 Oak Street.'},
 {id:'place-on-page',s:'The answer is {_} page 12.',a:'on',opts:['in','at'],pt:'A resposta está na página 12.',why:'Página: on page 12.'},
 {id:'place-on-tv',s:"What's {_} TV tonight?",a:'on',opts:['in','at'],pt:'O que passa na TV hoje à noite?',why:'on TV, on the radio, on the internet.'},
 {id:'place-on-instagram',s:'I saw it {_} Instagram.',a:'on',opts:['in','at'],pt:'Eu vi no Instagram.',why:'Redes sociais, sites e a internet: on.'},
 {id:'place-at-home',s:"I'm {_} home.",a:'at',opts:['in','on'],pt:'Estou em casa.',why:'at home, at work: lugares de atividade, sem the.'},
 {id:'place-at-work',s:"She's still {_} work.",a:'at',opts:['in','on'],pt:'Ela ainda está no trabalho.',why:'at work, at home: lugares de atividade, sem the.'},
 {id:'place-at-door',s:'Someone is {_} the door.',a:'at',opts:['in','on'],pt:'Tem alguém na porta.',why:'Num ponto (a porta, o ponto de ônibus): at.'},
 {id:'place-at-bus-stop',s:'Wait for me {_} the bus stop.',a:'at',opts:['in','on'],pt:'Me espera no ponto de ônibus.',why:'Num ponto (o ponto de ônibus, a entrada): at.'},
 {id:'place-at-party',s:'We met {_} a party.',a:'at',opts:['in','on'],pt:'A gente se conheceu numa festa.',why:'Eventos (festa, show, reunião): at.'},
 {id:'place-at-address',s:'I live {_} 25 Oak Street.',a:'at',opts:['in','on'],pt:'Moro na Oak Street, 25.',why:'Endereço com número: at. Só o nome da rua: on Oak Street.'},
 {id:'place-at-entrance',s:"Let's meet {_} the entrance.",a:'at',opts:['in','on'],pt:'Vamos nos encontrar na entrada.',why:'Ponto de encontro: at the entrance, at the door.'},
 {id:'place-at-dentist',s:'I have to be {_} the dentist at three.',a:'at',opts:['in','on'],pt:'Tenho que estar no dentista às três.',why:'No consultório de alguém (dentista, médico): at the dentist, at the doctor.'}
];
const time=[
 {id:'time-in-month',s:'My birthday is {_} July.',a:'in',opts:['on','at'],pt:'Meu aniversário é em julho.',why:'Meses: in. (Com o dia: on July 4th.)'},
 {id:'time-in-year',s:'I was born {_} 1995.',a:'in',opts:['on','at'],pt:'Nasci em 1995.',why:'Anos: in.'},
 {id:'time-in-morning',s:'I run {_} the morning.',a:'in',opts:['on','at'],pt:'Eu corro de manhã.',why:'in the morning, in the afternoon, in the evening. (Mas: at night.)'},
 {id:'time-in-afternoon',s:'Call me {_} the afternoon.',a:'in',opts:['on','at'],pt:'Me liga à tarde.',why:'Partes do dia: in the morning, in the afternoon. (Mas: at night.)'},
 {id:'time-in-summer',s:"It's very hot here {_} the summer.",a:'in',opts:['on','at'],pt:'Aqui faz muito calor no verão.',why:'Estações do ano: in.'},
 {id:'time-in-minutes',s:'The movie starts {_} ten minutes.',a:'in',opts:['on','at'],pt:'O filme começa daqui a dez minutos.',why:'in + tempo = daqui a: in ten minutes, in two days.'},
 {id:'time-in-evening',s:'We watch TV {_} the evening.',a:'in',opts:['on','at'],pt:'A gente vê TV à noite.',why:'in the evening = no começo da noite. Mais tarde, na hora de dormir: at night.'},
 {id:'time-on-monday',s:'I have English class {_} Monday.',a:'on',opts:['in','at'],pt:'Tenho aula de inglês na segunda.',why:'Dias da semana: on.'},
 {id:'time-on-date',s:'The party is {_} May 5th.',a:'on',opts:['in','at'],pt:'A festa é no dia 5 de maio.',why:'Datas: on. (Só o mês: in May.)'},
 {id:'time-on-birthday',s:'What did you do {_} your birthday?',a:'on',opts:['in','at'],pt:'O que você fez no seu aniversário?',why:'Um dia específico (aniversário, um feriado): on.'},
 {id:'time-on-friday-night',s:"Let's go out {_} Friday night.",a:'on',opts:['in','at'],pt:'Vamos sair na sexta à noite.',why:'Dia + parte do dia: on Friday night, on Sunday morning. O dia manda: on.'},
 {id:'time-on-christmas-day',s:'We open presents {_} Christmas Day.',a:'on',opts:['in','at'],pt:'A gente abre os presentes no dia de Natal.',why:'Um dia específico: on Christmas Day.'},
 {id:'time-on-sundays',s:'The store is closed {_} Sundays.',a:'on',opts:['in','at'],pt:'A loja fecha aos domingos.',why:'Dias que se repetem: on Sundays = aos domingos.'},
 {id:'time-at-clock',s:"The class starts {_} 8 o'clock.",a:'at',opts:['in','on'],pt:'A aula começa às 8 horas.',why:'Hora exata: at.'},
 {id:'time-at-night',s:"I can't sleep {_} night.",a:'at',opts:['in','on'],pt:'Não consigo dormir à noite.',why:'at night é a exceção: in the morning / afternoon / evening, mas at night.'},
 {id:'time-at-noon',s:'We have lunch {_} noon.',a:'at',opts:['in','on'],pt:'A gente almoça ao meio-dia.',why:'Hora exata (meio-dia, meia-noite): at noon, at midnight.'},
 {id:'time-at-midnight',s:'The store closes {_} midnight.',a:'at',opts:['in','on'],pt:'A loja fecha à meia-noite.',why:'Hora exata: at midnight.'},
 {id:'time-at-moment',s:"She's busy {_} the moment.",a:'at',opts:['in','on'],pt:'Ela está ocupada no momento.',why:'at the moment = agora, no momento.'},
 {id:'time-at-flight',s:'My flight is {_} 7:30.',a:'at',opts:['in','on'],pt:'Meu voo é às 7h30.',why:'Hora exata: at.'},
 {id:'time-at-same-time',s:'We arrived {_} the same time.',a:'at',opts:['in','on'],pt:'A gente chegou ao mesmo tempo.',why:'at the same time = ao mesmo tempo.'}
];
const dem=[
 {id:'dem-this-book',s:'{_} book here is mine.',a:'this',opts:['these','that'],pt:'Este livro aqui é meu.',why:'Perto (here) e um só: this.'},
 {id:'dem-this-phone',s:'Hi, {_} is Maria. Can I talk to Paulo?',a:'this',opts:['these','that'],pt:'Oi, aqui é a Maria. Posso falar com o Paulo?',why:'Ao telefone, para dizer quem fala: this is… (aqui é…).'},
 {id:'dem-this-morning',s:'{_} morning I woke up early.',a:'this',opts:['these','those'],pt:'Hoje de manhã eu acordei cedo.',why:'this morning = hoje de manhã. Um só (morning): this, não these.'},
 {id:'dem-this-car',s:"{_} car here is mine, and that one is my sister's.",a:'this',opts:['that','these'],pt:'Este carro aqui é meu, e aquele é da minha irmã.',why:'Perto (here) e um só: this. O outro, longe: that one.'},
 {id:'dem-this-room',s:'{_} room is very cold. Can I close the window?',a:'this',opts:['these','that'],pt:'Este quarto está muito frio. Posso fechar a janela?',why:'Você está dentro do quarto: perto, um só, this.'},
 {id:'dem-these-shoes',s:"{_} shoes I'm wearing are new.",a:'these',opts:['those','this'],pt:'Estes sapatos que estou usando são novos.',why:'Perto (você está usando) e mais de um: these.'},
 {id:'dem-these-cookies',s:'{_} cookies here are delicious.',a:'these',opts:['this','those'],pt:'Estes biscoitos aqui são uma delícia.',why:'Perto (here) e mais de um: these. this é só para um.'},
 {id:'dem-these-days',s:'{_} days, everyone has a cell phone.',a:'these',opts:['this','those'],pt:'Hoje em dia, todo mundo tem celular.',why:'these days = hoje em dia (o tempo de agora, perto). those days = naquela época.'},
 {id:'dem-these-keys',s:'Are {_} your keys here on the table?',a:'these',opts:['those','this'],pt:'Estas chaves aqui na mesa são suas?',why:'Perto (here) e mais de um (keys): these.'},
 {id:'dem-these-boxes',s:'{_} boxes here are heavy.',a:'these',opts:['this','those'],pt:'Estas caixas aqui são pesadas.',why:'Perto (here) e mais de um: these.'},
 {id:'dem-that-man',s:'Who is {_} man over there?',a:'that',opts:['this','those'],pt:'Quem é aquele homem ali?',why:'Longe (over there) e um só: that.'},
 {id:'dem-that-building',s:'{_} building over there is a hospital.',a:'that',opts:['this','those'],pt:'Aquele prédio ali é um hospital.',why:'Longe (over there) e um só: that.'},
 {id:'dem-that-phone',s:'Who was {_} on the phone?',a:'that',opts:['these','those'],pt:'Quem era no telefone?',why:'Algo que já passou (a ligação terminou): that. Um só, então nunca these / those.'},
 {id:'dem-that-day',s:'Do you remember {_} day at the beach last year?',a:'that',opts:['this','those'],pt:'Você lembra daquele dia na praia no ano passado?',why:'Longe no tempo (no ano passado) e um só: that.'},
 {id:'dem-that-pen',s:'Can you give me {_} pen over there?',a:'that',opts:['this','those'],pt:'Você pode me dar aquela caneta ali?',why:'Longe (over there) e um só: that.'},
 {id:'dem-those-birds',s:'Look at {_} birds over there!',a:'those',opts:['these','this'],pt:'Olha aqueles pássaros ali!',why:'Longe (over there) e mais de um: those.'},
 {id:'dem-those-mountains',s:'Can you see {_} mountains over there?',a:'those',opts:['these','that'],pt:'Você consegue ver aquelas montanhas ali?',why:'Longe (over there) e mais de um: those. that é só para um.'},
 {id:'dem-those-days',s:"In {_} days, people didn't have cell phones.",a:'those',opts:['these','this'],pt:'Naquela época, as pessoas não tinham celular.',why:'in those days = naquela época (longe no tempo). these days = hoje em dia.'},
 {id:'dem-those-stars',s:'{_} stars up there are beautiful.',a:'those',opts:['these','that'],pt:'Aquelas estrelas lá em cima são lindas.',why:'Longe (up there) e mais de um: those.'},
 {id:'dem-those-clouds',s:'Look at {_} clouds in the sky!',a:'those',opts:['these','that'],pt:'Olha aquelas nuvens no céu!',why:'Longe (no céu) e mais de um: those.'}
];
const poss=[
 {id:'poss-her-sister',s:'My sister loves {_} car.',a:'her',opts:['his','its'],pt:'Minha irmã ama o carro dela.',why:'A dona é a irmã (mulher): her. Em português "seu carro" combina com o carro; em inglês o possessivo combina com o dono.'},
 {id:'poss-her-father',s:'Ana is on the phone with {_} father.',a:'her',opts:['his','their'],pt:'A Ana está no telefone com o pai dela.',why:'O pai é da Ana (mulher): her father. Não importa que pai seja masculino.'},
 {id:'poss-her-mom',s:'My mom forgot {_} keys.',a:'her',opts:['his','their'],pt:'Minha mãe esqueceu as chaves dela.',why:'A dona é a mãe (mulher): her. their seria de várias pessoas.'},
 {id:'poss-her-husband',s:'Maria lives with {_} husband in Recife.',a:'her',opts:['his','their'],pt:'A Maria mora com o marido dela em Recife.',why:'O marido é da Maria (mulher): her husband.'},
 {id:'poss-her-bag',s:"Is this Julia's bag? Yes, it's {_} bag.",a:'her',opts:['his','its'],pt:'Esta bolsa é da Julia? Sim, é a bolsa dela.',why:'A dona é a Julia (mulher): her.'},
 {id:'poss-his-brother',s:'My brother sold {_} car.',a:'his',opts:['her','its'],pt:'Meu irmão vendeu o carro dele.',why:'O dono é o irmão (homem): his.'},
 {id:'poss-his-girlfriend',s:'Pedro is with {_} girlfriend.',a:'his',opts:['her','their'],pt:'O Pedro está com a namorada dele.',why:'A namorada é do Pedro (homem): his girlfriend. Em português dizemos "sua namorada" porque namorada é feminino, mas em inglês o que conta é o dono.'},
 {id:'poss-his-glasses',s:"Paulo can't find {_} glasses.",a:'his',opts:['her','their'],pt:'O Paulo não acha os óculos dele.',why:'O dono é o Paulo (homem): his.'},
 {id:'poss-his-sister',s:'The boy is playing with {_} sister.',a:'his',opts:['her','its'],pt:'O menino está brincando com a irmã dele.',why:'A irmã é do menino (homem): his sister, mesmo sendo irmã.'},
 {id:'poss-his-mother',s:'John loves {_} mother.',a:'his',opts:['her','their'],pt:'O John ama a mãe dele.',why:'A mãe é do John (homem): his mother. her mother seria a mãe de uma mulher.'},
 {id:'poss-its-company',s:'The company changed {_} name.',a:'its',opts:['his','her'],pt:'A empresa mudou de nome.',why:'O dono é uma coisa (a empresa): its. his / her são só para pessoas.'},
 {id:'poss-its-tree',s:'The tree lost {_} leaves.',a:'its',opts:['his','her'],pt:'A árvore perdeu as folhas.',why:'O dono é uma coisa (a árvore): its.'},
 {id:'poss-its-city',s:'This city is famous for {_} beaches.',a:'its',opts:['his','her'],pt:'Esta cidade é famosa pelas praias.',why:'O dono é um lugar (a cidade): its.'},
 {id:'poss-its-phone',s:'The phone is old, and {_} battery dies fast.',a:'its',opts:['his','her'],pt:'O celular é velho, e a bateria dele acaba rápido.',why:'O dono é uma coisa (o celular): its. Em português dizemos "dele", mas em inglês his é só para homens.'},
 {id:'poss-its-brazil',s:'Brazil is famous for {_} music.',a:'its',opts:['his','her'],pt:'O Brasil é famoso pela sua música.',why:'O dono é um país: its.'},
 {id:'poss-their-parents',s:'My parents love {_} new house.',a:'their',opts:['his','her'],pt:'Meus pais amam a casa nova deles.',why:'Os donos são duas pessoas (os pais): their.'},
 {id:'poss-their-kids',s:'The kids are playing with {_} dog.',a:'their',opts:['his','its'],pt:'As crianças estão brincando com o cachorro delas.',why:'Os donos são várias pessoas (as crianças): their.'},
 {id:'poss-their-couple',s:'Ana and Leo sold {_} car.',a:'their',opts:['her','his'],pt:'A Ana e o Leo venderam o carro deles.',why:'Os donos são duas pessoas (Ana e Leo): their.'},
 {id:'poss-their-neighbors',s:'Our neighbors are on vacation with {_} kids.',a:'their',opts:['his','her'],pt:'Nossos vizinhos estão de férias com os filhos.',why:'Os donos são várias pessoas (os vizinhos): their.'},
 {id:'poss-their-students',s:'The students forgot {_} books.',a:'their',opts:['his','its'],pt:'Os alunos esqueceram os livros.',why:'Os donos são várias pessoas (os alunos): their.'}
];
const aux=[
 {id:'aux-do-speak',s:'{_} you speak English?',a:'do',opts:['does',"doesn't"],pt:'Você fala inglês?',why:'Pergunta com you: do. Em português basta a entonação, em inglês a pergunta precisa do ajudante.'},
 {id:'aux-do-live',s:'Where {_} you live?',a:'do',opts:['does',"doesn't"],pt:'Onde você mora?',why:'Pergunta com you: do (where do you…?).'},
 {id:'aux-do-saturdays',s:'{_} they work on Saturdays?',a:'do',opts:['does',"doesn't"],pt:'Eles trabalham aos sábados?',why:'Pergunta com they: do.'},
 {id:'aux-do-dinner',s:'What {_} you want for dinner?',a:'do',opts:['does',"doesn't"],pt:'O que você quer para o jantar?',why:'Pergunta com you: do (what do you…?).'},
 {id:'aux-do-cost',s:'How much {_} these shoes cost?',a:'do',opts:['does',"doesn't"],pt:'Quanto custam estes sapatos?',why:'Pergunta com um plural (these shoes): do.'},
 {id:'aux-does-coffee',s:'{_} she like coffee?',a:'does',opts:['do',"don't"],pt:'Ela gosta de café?',why:'Pergunta com she: does. E o verbo fica sem -s: Does she like…? (não likes).'},
 {id:'aux-does-work',s:'Where {_} your brother work?',a:'does',opts:['do',"don't"],pt:'Onde o seu irmão trabalha?',why:'Pergunta com uma pessoa (your brother = he): does.'},
 {id:'aux-does-open',s:'What time {_} the store open?',a:'does',opts:['do',"don't"],pt:'Que horas a loja abre?',why:'Pergunta com uma coisa (the store = it): does.'},
 {id:'aux-does-rain',s:'{_} it rain a lot in Seattle?',a:'does',opts:['do',"don't"],pt:'Chove muito em Seattle?',why:'Pergunta com it: does. Em português não há sujeito (Chove?), em inglês sim: it.'},
 {id:'aux-does-get',s:'How {_} he get to work?',a:'does',opts:['do',"don't"],pt:'Como ele vai para o trabalho?',why:'Pergunta com he: does. O verbo fica sem -s: get, não gets.'},
 {id:'aux-dont-onions',s:'I {_} like onions.',a:"don't",opts:["doesn't",'does'],pt:'Eu não gosto de cebola.',why:"Negativa com I: don't. doesn't é só para he, she, it."},
 {id:'aux-dont-class',s:'We {_} have class today.',a:"don't",opts:["doesn't",'does'],pt:'A gente não tem aula hoje.',why:"Negativa com we: don't."},
 {id:'aux-dont-parents',s:'My parents {_} speak English.',a:"don't",opts:["doesn't",'does'],pt:'Meus pais não falam inglês.',why:"Negativa com um plural (my parents = they): don't."},
 {id:'aux-dont-worry',s:"{_} worry, it's fine.",a:"don't",opts:["doesn't",'does'],pt:'Não se preocupe, está tudo bem.',why:"Para dizer a alguém não fazer algo: Don't + verbo (Don't worry)."},
 {id:'aux-dont-anymore',s:'They {_} live here anymore.',a:"don't",opts:["doesn't",'does'],pt:'Eles não moram mais aqui.',why:"Negativa com they: don't."},
 {id:'aux-doesnt-meat',s:'She {_} eat meat.',a:"doesn't",opts:["don't",'do'],pt:'Ela não come carne.',why:"Negativa com she: doesn't. O erro comum é She don't."},
 {id:'aux-doesnt-phone',s:'My phone {_} work.',a:"doesn't",opts:["don't",'do'],pt:'Meu celular não funciona.',why:"Negativa com uma coisa (my phone = it): doesn't."},
 {id:'aux-doesnt-wake',s:'He {_} like to wake up early.',a:"doesn't",opts:["don't",'do'],pt:'Ele não gosta de acordar cedo.',why:"Negativa com he: doesn't. O verbo fica sem -s: like, não likes."},
 {id:'aux-doesnt-matter',s:'It {_} matter.',a:"doesn't",opts:["don't",'do'],pt:'Não importa.',why:"Negativa com it: doesn't. Em português não há sujeito, em inglês sim: It doesn't matter."},
 {id:'aux-doesnt-bus',s:'The bus {_} stop here.',a:"doesn't",opts:["don't",'do'],pt:'O ônibus não para aqui.',why:"Negativa com uma coisa (the bus = it): doesn't."}
];
const ITEMS=[...art.map(i=>({t:'art',...i})),...place.map(i=>({t:'place',...i})),...time.map(i=>({t:'time',...i})),
 ...dem.map(i=>({t:'dem',...i})),...poss.map(i=>({t:'poss',...i})),...aux.map(i=>({t:'aux',...i}))];
const LEVELS=Object.keys(TOPICS).map(t=>({n:TOPICS[t].lvl,name:TOPICS[t].name,batches:[TOPICS[t].words.map(w=>t+':'+w)]}));
const P=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};
(P.en=P.en||{}).shooter={engine:'gaps',TOPICS,ITEMS,LEVELS};
})();

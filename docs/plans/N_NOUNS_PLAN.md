# N — Nouns toward ~1,000 (plan)

Status: **approved 2026-12-02** (all recommended answers; the owner's PC is Windows 11, so emoji up to Unicode 13).
**N1 and N2 done 2026-12-02** (see DEVELOPMENT_LOG). N3 waits for its own go-ahead.
Owner decisions this plan follows (2026-12-01 / 02): about 1,000 of the most common nouns eventually; picturable ones
as themed Carga stations spread through the worlds; non-picturable ones (tempo, vez, coisa, ideia, problema, semana…)
in the Atirador with sentences (gender tiles o / a, meaning from context); keep emoji and paint pictures only where an
emoji is missing, misleading or looks very different across devices (the owner paints); an openly licensed frequency
list with its licence checked; a Brazilian friend checks new Portuguese.
Priorities: never lose progress (no step id or word key renamed or reused), never mis-measure learning.

The ranked list this plan is built on: `docs/plans/N_NOUNS_TOP1000.tsv` (rank, noun, gender, count, in the game,
emoji, why it needs painting).

---

## 1. Source list

### Candidates checked

| Source | What it is | Licence | What the licence asks | Verdict |
|---|---|---|---|---|
| **FrequencyWords `pt_br` 2018** (Hermit Dave, github.com/hermitdave/FrequencyWords) | 50,000 word forms with counts, from Brazilian Portuguese subtitles (OpenSubtitles 2018) | README: "MIT License for code. CC-by-sa-4.0 for content." | **Attribution** (name, licence, link, say it was changed) and **ShareAlike** (anything adapted from the list goes out under CC BY-SA 4.0 too) | **Recommended** for the ranking: spoken, Brazilian, big, clean licence |
| **Universal Dependencies** UD_Portuguese-**Bosque** and **GSD** | hand-checked treebanks: every word with part of speech, lemma, gender | both CC BY-SA 4.0 (their LICENSE.txt files) | attribution + ShareAlike | **Recommended** as the noun / lemma / gender filter (not for ranking: news text, ~0.5 M words, Bosque partly European) |
| Wiktionary frequency lists (Portuguese) | wiki pages, mostly built from the same subtitle lists | CC BY-SA 4.0 (Wiktionary) | same | fine but adds nothing over the source above |
| kaikki.org (English-Wiktionary extract) | POS and gender per word | Wiktionary text is CC BY-SA; the site states no licence of its own for the dumps | — | not needed; UD is cleaner to cite |
| PortiLexicon-UD (NILC / USP) | big Brazilian lexicon with POS and gender | only an MIT line in a demo app; no licence file found | unclear | not used |
| Leipzig Corpora Collection | frequency data from news and web | "protected by copyright", own terms of use | unclear | not used |
| SUBTLEX-PT-BR (Tang 2012) | subtitle frequencies | OSF lists "Other" | unclear | not used |
| Davies, *A Frequency Dictionary of Portuguese* | the classic printed list | copyrighted book | — | not usable |

**What CC BY-SA means for us:** words are facts and our sentences are our own, so the game itself does not become
CC BY-SA. The *derived list* (`N_NOUNS_TOP1000.tsv`) is an adaptation, so it carries the attribution and is shared
under CC BY-SA 4.0 (its header says so). Add a short **Credits** line (Como jogar or README):
*"Noun frequencies: FrequencyWords (Hermit Dave, OpenSubtitles 2018) and Universal Dependencies Portuguese (Bosque,
GSD), CC BY-SA 4.0."* (Not legal advice; this is the normal way these lists are used.)

### How nouns were pulled out (done; script kept outside the repo, can be added as `tools/nouns_from_freq.py`)

1. Every word form in the 50 k list that UD tags as a **noun in at least half of its uses** (so *casa* stays,
   *saia* "leave!" / *poder* "can" / *pela* drop) goes to its **lemma** (*semanas* → *semana*, *olhos* → *olho*);
   counts add up per lemma. Gender: the lemma's majority gender in UD.
2. **Dropped by hand:** subtitle artefacts (*legenda, tradução, sincronia*, single letters), fixed phrases (*de repente,
   ao redor, no entanto, em torno, a bordo*), adjectives and nationality words tagged as nouns (*louco, pobre, alemão*),
   old spellings (*idéia, vôo*), *a gente* (a pronoun, already in Verbos), and **adult, drug or gruesome words**
   (*sexo, cocaína, assassinato, cadáver…*; 37 words; the owner can put any back). Subtitles are full of police
   dramas, so the list leans to *arma, polícia, crime*: the plain ones stay (they are real everyday words), the gory
   ones go.
3. **Proper nouns** are PROPN in UD, so they never enter. **Plurals** fold into their lemma.
   **Duplicates of what we have:** 78 of the top 1,000 are already Carga words (`in_game` in the TSV); they count
   toward the 1,000 and are not taught twice.
4. Gender **c** = a person noun that takes *o* or *a* (*o / a chefe, estudante, cliente*): 18 in the top 1,000; they
   get meaning questions only, never a gender question.
5. A second pass (each batch) checks the few common nouns UD never saw (*truque, estômago, cavalheiro*) and the
   friend checks every gender.

### Sample: the top 100 nouns

| # | noun | gender | English | Carga? |
|---|---|---|---|---|
| 1 | coisa | a | thing | — |
| 2 | dia | o | day | — |
| 3 | vez | a | time (occasion) | — |
| 4 | tempo | o | time | — |
| 5 | casa | a | house | in the game |
| 6 | ano | o | year | — |
| 7 | pai | o | father | — |
| 8 | pessoa | a | person | — |
| 9 | homem | o | man | in the game |
| 10 | noite | a | night | paint? |
| 11 | favor | o | favour | — |
| 12 | senhor | o | sir, mister | — |
| 13 | vida | a | life | — |
| 14 | mãe | a | mother | — |
| 15 | amigo | o | friend | — |
| 16 | verdade | a | truth | — |
| 17 | hora | a | hour | — |
| 18 | lugar | o | place | — |
| 19 | garoto | o | boy | — |
| 20 | filho | o | son | — |
| 21 | trabalho | o | work | — |
| 22 | problema | o | problem | — |
| 23 | mulher | a | woman | in the game |
| 24 | mundo | o | world | — |
| 25 | nome | o | name | — |
| 26 | dinheiro | o | money | in the game |
| 27 | irmão | o | brother | — |
| 28 | certeza | a | certainty | — |
| 29 | tipo | o | type, kind | — |
| 30 | carro | o | car | in the game |
| 31 | volta | a | return, turn | — |
| 32 | criança | a | child | — |
| 33 | mão | a | hand | in the game |
| 34 | parte | a | part | — |
| 35 | semana | a | week | — |
| 36 | minuto | o | minute | — |
| 37 | família | a | family | — |
| 38 | amor | o | love | — |
| 39 | caso | o | case | — |
| 40 | lado | o | side | — |
| 41 | momento | o | moment | — |
| 42 | cidade | a | city | — |
| 43 | cabeça | a | head | paint? |
| 44 | arma | a | weapon | paint? |
| 45 | tarde | a | afternoon | — |
| 46 | menino | o | boy | in the game |
| 47 | história | a | story, history | — |
| 48 | olho | o | eye | in the game |
| 49 | forma | a | form, way | — |
| 50 | jeito | o | way, knack | — |
| 51 | medo | o | fear | — |
| 52 | porta | a | door | in the game |
| 53 | morte | a | death | — |
| 54 | caminho | o | path, way | — |
| 55 | mês | o | month | — |
| 56 | polícia | a | police | — |
| 57 | conta | a | bill, account | — |
| 58 | jogo | o | game | — |
| 59 | ajuda | a | help | — |
| 60 | palavra | a | word | — |
| 61 | manhã | a | morning | — |
| 62 | corpo | o | body | — |
| 63 | sorte | a | luck | — |
| 64 | pergunta | a | question | — |
| 65 | água | a | water | 💧 |
| 66 | razão | a | reason | — |
| 67 | ideia | a | idea | — |
| 68 | filha | a | daughter | — |
| 69 | chance | a | chance | — |
| 70 | terra | a | earth, land | — |
| 71 | cuidado | o | care | — |
| 72 | número | o | number | — |
| 73 | coração | o | heart | in the game |
| 74 | fim | o | end | — |
| 75 | chefe | o / a | boss | — |
| 76 | escola | a | school | 🏫 |
| 77 | senhora | a | madam, lady | — |
| 78 | guerra | a | war | — |
| 79 | causa | a | cause | — |
| 80 | festa | a | party | 🎉 |
| 81 | negócio | o | business, thing | — |
| 82 | bebê | o | baby | in the game |
| 83 | plano | o | plan | — |
| 84 | jovem | o / a | young person | — |
| 85 | marido | o | husband | — |
| 86 | rapaz | o | young man | — |
| 87 | sangue | o | blood | in the game |
| 88 | desculpa | a | excuse, sorry | — |
| 89 | música | a | music | 🎵 |
| 90 | foto | a | photo | paint? |
| 91 | filme | o | film | 🎬 |
| 92 | maneira | a | manner | — |
| 93 | ponto | o | point | — |
| 94 | boca | a | mouth | in the game |
| 95 | pé | o | foot | in the game |
| 96 | livro | o | book | in the game |
| 97 | licença | a | permission | — |
| 98 | direito | o | right | — |
| 99 | capitão | o | captain | — |
| 100 | médico | o | doctor | in the game |

The top 100 is mostly time, people and abstract words: exactly the ones that need sentences, not pictures.

---

## 2. Picturable or not

**Rule:** a noun is *picturable* when one emoji (a) shows **the thing itself**, not a sign, a scene or a related
object; (b) is recognisable without text; (c) is **Unicode 13 or older** (iPhone iOS 14.2+, Windows 11; Unicode 14+
is missing on many devices); (d) is not already used for another word in the game; and (e) people get it on both
iPhone (Apple art) and Windows (Fluent art). Time words, family words (*pai* would read as "man"), feelings and
ideas are never picturable.

**Counts in the top 1,000** (from the TSV):

| | top 100 | 101–250 | 251–500 | 501–1,000 | **total** |
|---|---|---|---|---|---|
| already Carga words | 16 | 15 | 27 | 20 | **78** |
| new, clean emoji | 5 | 12 | 27 | 32 | **76** |
| want a painted picture | 4 | 10 | 10 | 27 | **51** |
| not picturable (sentences) | 75 | 113 | 186 | 421 | **~795** |

So about **1 in 5** of the top 1,000 can be pictured. To keep Carga stations themed and full (about 20 words each),
stations also take **everyday concrete words just below the top 1,000** (*colher, lápis, caderno, semáforo, cacto*);
they are cheap (no sentences) and count toward the 1,000.

**Paint candidates** (emoji missing, misleading, clashing or too new) — the owner's list:

| Why | Words |
|---|---|
| no emoji at all | mesa, cabeça, joelho, ombro, barriga, pescoço, bolso, cinto, toalha, geladeira, forno, fazenda, areia, cozinha, quarto, garagem, padre, comida |
| the emoji means something else | arma / pistola 🔫 (a water pistol), foto 📷 (a camera), rua 🛣️ (a motorway), rei 🤴 (a prince), soldado 💂 (a royal guard), banheiro 🚽 (the toilet), parede / muro 🧱 (bricks), lixo 🗑️ (the bin), floresta 🌲 (one tree), saco 🛍️ (shopping bags), escada 🪜 (a ladder), boneca 🪆 (a nesting doll), máscara 🎭 (theatre masks), biblioteca 📚 (books), passaporte 🛂 (passport control), piscina 🏊 (a swimmer), noite 🌃 (a city), fábrica 🏭 (pollution) |
| clashes with a word we have | camisa / camiseta 👕 (= roupa), tênis 👟 (= sapato), luz 💡 (= lâmpada), dólar 💵 (= dinheiro), pacote 📦 (= caixa), documento 📄 (= papel), edifício / apartamento 🏢 (= prédio), prêmio 🏆 (= troféu), aeroporto ✈️ (= avião), fruta 🍎 (= maçã), gado 🐄 (= vaca) |
| too new or Unicode 13 (missing on Windows 10) | janela 🪟, pedra 🪨, planta 🪴, moeda 🪙, espelho 🪞, elevador 🛗, corda 🪢 (13) · roda / pneu 🛞, bolha 🫧 (14) · ninho 🪺 (15) |

One cheap fix worth doing in N2: **sapato** shows 👟 (a trainer); 👞 is a shoe. Swapping the emoji changes no key, so
saves are safe, and it frees 👟 for *tênis*.

---

## 3. Picturable nouns → Carga stations

Themed stations of about 20 words, exactly like Carga 2–6 (same steps: Aprender ×3–4, Praticar, Ouvir, Escrever,
Chefe; ids `c7-…`), placed beside a grammar unit whose topic fits.

| Station | Theme | Beside | Batch |
|---|---|---|---|
| Carga 7 | Escola e escritório | **v1** Verbos em -ar (*estudar, trabalhar*) | N1 |
| Carga 8 | À mesa (drinks, food, cutlery) | **v2** Verbos em -er e -ir (*comer, beber*) | N1 |
| Carga 9 | Música e diversão | **v3** Quem faz? (*a gente joga*) | N1 |
| Carga 10 | Na cidade (buildings, street, transport) | **v4** Ser, estar, ter, ir (*vou à escola*) | N1 |
| Carga 11 | O tempo e o céu (weather, nature, space) | **v5** Fazer, poder… (*faz frio, faz sol*) | N1 |
| Carga 12 | Ferramentas e coisas de casa | **v6** Vir, ver, dar, saber | N2 |
| Carga 13 | Aventuras (fantasma, robô, coroa, espada, dragão…) | **v7** Ser ou estar? · a tripulação | N2 |
| Carga 14–16 | painted words (casa 2: mesa, janela, quarto…; o corpo 2; a rua) | u3, u8, v8 | when the pictures exist |
| Carga 17+ | more as needed | units of the new *Coisas* world | later |

(Built in N1: the five stations went beside Verbos 1–5 so they read Carga 7–11 in trail order; *O tempo e o céu*
moved from u3 to v5 for *faz frio*. Carga 11 has 19 words, so N1 added 100.)

**Does the one-station-per-unit rule need to change?** **Not for Portuguese.** pt has 16 grammar units and 6 hosts
taken; N1–N2 fill 7 more, the painted stations the last 3, and the new *Coisas* world (section 4) adds ~30 more
units that can host. So up to ~45 stations fit with today's rule and today's placement code. Recommendation: **keep
one per unit**; it keeps the trail readable on a phone.

**English is different:** en has 6 grammar units and all 6 already host a station. Mirroring the new stations there
needs either more en grammar units (the planned *Verbs* follow-up) or **two stations per unit**. If we ever need it,
the second station sits on the other side of the column, level with a later step:

```
        ● Aprender 1
   📦 Cargo 2 ┄┄ ● Aprender 2          (station 1: the side the zigzag leaves free, from the 3rd step)
        ● Praticar
        ● Ouvir ┄┄ 📦 Cargo 7         (station 2: the other side, two steps lower)
        ● Revisar
        ● Chefe
```

(`side` stays one field; `sidesOf(unit)` already returns a list; the content test's "at most one" becomes "at most
two"; focus order and Jogar's side turn already walk a list.)

### N1 stations (101 new words, all emoji checked against the game's own)

- **Carga 8 · À mesa** (21): água 💧 a, suco 🧃 o, cerveja 🍺 a, vinho 🍷 o, garrafa 🍾 a, gelo 🧊 o · carne 🥩 a,
  frango 🍗 o, arroz 🍚 o, batata 🥔 a, sal 🧂 o, sanduíche 🥪 o · chocolate 🍫 o, biscoito 🍪 o, bala 🍬 a (Brazil:
  a sweet), mel 🍯 o, limão 🍋 o, abacaxi 🍍 o · prato 🍽️ o, colher 🥄 a, faca 🔪 a
- **Carga 10 · Na cidade** (20): escola 🏫 a, hospital 🏥 o, hotel 🏨 o, prédio 🏢 o, igreja ⛪ a, castelo 🏰 o,
  banco 🏦 o, loja 🏪 a · ponte 🌉 a, torre 🗼 a, estátua 🗽 a, fonte ⛲ a, estádio 🏟️ o, barraca ⛺ a ·
  ambulância 🚑 a, metrô 🚇 o, semáforo 🚦 o, posto ⛽ o (de gasolina), roda-gigante 🎡 a, navio 🚢 o
- **Carga 11 · O tempo e o céu** (19): chuva 🌧️ a, neve ❄️ a, vento 🌬️ o, raio ⚡ o, tempestade ⛈️ a, arco-íris 🌈 o ·
  fogo 🔥 o, fumaça 💨 a, vulcão 🌋 o, ilha 🏝️ a, deserto 🏜️ o, folha 🍃 a, cacto 🌵 o · mundo 🌍 o, planeta 🪐 o,
  galáxia 🌌 a, satélite 🛰️ o, nave 🚀 a, cometa ☄️ o
- **Carga 7 · Escola e escritório** (20): papel 📄 o, caneta 🖊️ a, lápis ✏️ o, caderno 📓 o, régua 📏 a, clipe 📎 o,
  pasta 📁 a · mapa 🗺️ o (an -a word that is masculine), calendário 📅 o, carta ✉️ a, cartão 💳 o, jornal 📰 o,
  caixa 📦 a, lixeira 🗑️ a · telefone ☎️ o, câmera 📷 a, teclado ⌨️ o, bateria 🔋 a, lanterna 🔦 a, cadeado 🔒 o
- **Carga 9 · Música e diversão** (20): música 🎵 a, filme 🎬 o, festa 🎉 a, ingresso 🎟️ o, balão 🎈 o · piano 🎹 o,
  guitarra 🎸 a, violino 🎻 o, tambor 🥁 o, trompete 🎺 o, microfone 🎤 o, rádio 📻 o · bola 🏐 a, dado 🎲 o,
  xadrez ♟️ o, videogame 🎮 o, pipa 🪁 a (São Paulo; *papagaio* elsewhere: flagged for the friend), brinquedo 🧸 o,
  troféu 🏆 o, medalha 🏅 a

Notes: no people in N1 (so no `nocol` needed); *bala* and *pipa* get a comment for the friend; *roda-gigante* and
*arco-íris* are hyphenated keys like *guarda-chuva*.

---

## 4. Non-picturable nouns → the Atirador (new world *Coisas*)

### Where
A new Atirador world **Coisas** (line: *o dia, a semana, o problema, a ideia*), in the picker after Verbos and
before De quem é?. Units `n1`, `n2`… (ids never reused), **20 nouns each, grouped by theme** inside the world
(*O tempo · Pessoas e família · Lugares · Conversa · Trabalho e dinheiro · Sentimentos · Ideias*…), A1 → B1 by
frequency. About 34 units reach ~1,000 with the Carga words; if one world gets too long to browse (one unit at a time),
split it into *Coisas do dia a dia* (A1–A2) and *Ideias e sentimentos* (B1) at N4. In `UNITS`, each unit sits by its
level like the Verbos units (A1 ones before u7), so Jogar mixes the worlds and badges never go down.
Units inside Palavras pequenas was the other option; rejected: that world is about little grammar words.

### Two question kinds, one sentence
Each noun gets **2 gap sentences** written for it (40 per unit). In the sentence, the one word that shows the noun's
gender (the article or contraction before it) is marked in brackets:

```
{id:'n1-semana-1', u:'n1', n:'semana', s:'Vou viajar [na] {_} que vem.', x:['hora','vez','noite'],
 en:'I'm travelling next week.'}
```

- **Meaning** (about 2 in 3): the noun is the gap; tiles = the noun + 2 or 3 of its `x` words.
  *Vou viajar na ___ que vem.* → **semana** / hora / vez / noite.
  The `x` words are written by hand, **the same gender** as the answer (so the article gives nothing away) and
  never able to fit; the friend sees every sentence with its exact tiles.
- **Gender** (about 1 in 3; never for o / a nouns): the bracketed word is the gap, the noun is shown, tiles = that
  word and its other-gender twin, computed from a small table (o / a, um / uma, no / na, do / da, ao / à, pelo / pela,
  esse / essa, este / esta, aquele / aquela, meu / minha, seu / sua): *Vou viajar ___ semana que vem.* → **na** / no.
  Two tiles: that is the real choice. Rule (content-tested where it can be): no *other* word in a gender sentence
  shows the gender (no *próxima*, *outra*, *toda*), or the question gives itself away.
- **Hints:** Aprender (tier 0) shows *semana = week* for a meaning question and *-a → a* / *o problema: an -a word
  that is masculine* for a gender one; hinted answers never count (as today). Then no hints.
- **Por quê?** gives the English sentence, the noun with its article and English, and for tricky genders a note
  (*o dia, o mapa, o problema, a mão, a foto, a viagem: -agem is feminine*).
- **Singular only in N1.** Plural sentences (*duas horas*) come later with a `pl` form on the noun.

### Code (small, reusing the Verbos pattern)
- `content/nouns-pt.js` → `window.ESTELAR_CONTENT.nouns`: `NOUNS` (`semana:{g:'f',en:'week',note:…}`), `TWINS`
  (the article table), `ITEMS` as above. Pure data (hard constraint 7).
- `grammar.js`: noun forms `sb:<noun>` join `FORMS` with `kind:'noun'` (like `vb:` forms).
- `questions.js`: `genNoun(f)` (~50 lines, a sibling of `genVerb`: pick an item for the noun, prefer the step's own
  unit, choose meaning or gender, build tiles, hint, `key:'N:'+id` or `'N:'+id+':g'`); `makeQuestion` sends noun
  forms to it. Recording halves work as for Verbos.
- `trail.js` content: units `n1…`, the `w-coisas` world. Nothing changes in play, render, input or save code.
- `tools/make_nouns_frases.py` writes the friend-check list (like `make_verbos_frases.py`).

---

## 5. Memory and variety

- **Each noun is one memory item.** Carga words keep `v:<word>` (unchanged); *Coisas* nouns are `sb:<noun>`.
  A noun is in one place only (content test: no word in both `OBJECTS` and `NOUNS`), so no key is shared or reused.
  Both question kinds record on `sb:<noun>`: a wrong gender *is* a mistake about that noun. The attempt log keeps
  the kind (`N:<id>` vs `N:<id>:g`), so a later split into two items stays possible without guessing.
- **Revisar** already takes the 2 weakest of its unit + the 4 weakest seen words earlier in the same world
  (`stepPool`, world-scoped since V); with hundreds of nouns that stays 6 per run, so pools never explode.
  Carga Praticar / Ouvir / Escrever keep pulling up to 4 due words from earlier stations.
- **Variety cap:** `pickForm`'s `roundCap` already handles any pool size (no item twice in a row, at most
  ⌈N / pool⌉ + 1 in a run, every word once when the pool fits). New checks in `test_variety.py`: a *Coisas*
  Praticar (20 nouns, n = 10: no noun twice), a Revisar with 300 nouns seen, and a 21-word Carga station; plus
  `genNoun` never repeats a sentence inside a run (the 30-key `recentKeys`).

---

## 6. The English course

**Recommendation: don't mirror the *Coisas* nouns; give English its own slice later.** Brazilians learning English
have no gender to learn; their noun trouble is *a / an / the*, plurals, countable / uncountable (*advice, news*)
and false friends. That is a different unit design, and English frequency should come from an English list
(FrequencyWords `en`, same licence). The Carga stations *can* be mirrored cheaply (English word, Portuguese meaning
after the answer, Kokoro recordings on the GPU), but en has no free host units (section 3), so mirroring needs the
two-per-unit rule or more en units. Proposed: a separate **EN-N** slice after N2, which does both.
**N1 is Portuguese only.**

---

## 7. Cost per batch

| | N1 | later batches (each) |
|---|---|---|
| new nouns | 101 Carga + 20 *Coisas* | ~100 (mostly *Coisas*) |
| sentences to write | 40 | ~200 |
| recordings | Carga: 16 lines a noun (7 orders, 8 colour orders, *o X*) ≈ 1,620; *Coisas*: ~5 a sentence (whole + halves for both gaps) ≈ 200 → **~1,820, ~26 min** at 0.85 s | ~1,000–1,300, **~15–20 min** |
| Azure characters (F0 is 0.5 M a month) | ~50 k | ~35 k |
| friend-check list | 101 nouns with article + English, 40 sentences with their tiles: **~30 min** | ~200 sentences: **~1 hour** |

The whole of N: roughly 9,000–10,000 new recordings (~2.5 h of Azure time, ~270 k characters, under the free
monthly allowance if spread over two months) and ~1,500 sentences for the friend.

---

## 8. Batches

| Batch | Content | Running total of nouns |
|---|---|---|
| **N1** | Carga 7–11 (101 picturable) · `genNoun` + world *Coisas* + **Coisas 1 · O tempo** (dia, vez, tempo, ano, noite, hora, semana, minuto, mês, manhã, tarde, momento, fim, segundo, começo, data, época, século, feriado, aniversário) | 128 → 249 |
| N2 | Coisas 2–5 (Pessoas e família · Lugares · Conversa: coisa, problema, ideia, verdade, pergunta, palavra… · Trabalho e dinheiro) · Carga 12–13 · sapato 👞 swap · Credits line | ~370 |
| N3 | Coisas 6–10 · first painted station if the pictures exist | ~470 |
| N4–N8 | Coisas 11–34, ~100 nouns each; painted stations as pictures arrive; decide the world split at N4 | ~1,000 |
| EN-N | English: own frequency list, noun units for English, mirrored Carga stations (two per unit) | — |

Each batch: content, units / stations, recordings (`tools/make_voice.py`), the friend-check file in `docs/`, tests,
DEVELOPMENT_LOG entry, `python tools/inspector.py` clean, full suite once, commit and push, a note for the iPhone.

**Tests per batch**
- `test_content.py`: every noun has a gender (m / f / c) and English; every Carga word an emoji not used by another
  word; every `x` word is a noun of the same gender, not the answer; every bracketed word has a twin; no gender
  sentence for a `c` noun; no word in both Carga and *Coisas*; ids unique and never reused (also `tools/inspector.py`).
- `test_objects.py` / `test_side.py`: the new stations play, sit beside their hosts (desktop, iPhone upright and
  sideways) without covering a step, open, go back; at most one per unit.
- new `test_nouns.py`: one right tile per gap, meaning and gender questions, hints, Por quê?, memory on `sb:` only,
  Revisar / Chefe stay in their world, a step by taps upright and sideways, a v4 save untouched.
- `test_variety.py` (section 5), `test_voice.py` (every new line recorded), `test_worlds.py` (the new world in the
  picker, Jogar across worlds).

---

## 9. Open questions (recommendation first)

1. **Source:** FrequencyWords `pt_br` (CC BY-SA 4.0) ranked, filtered with UD Portuguese (CC BY-SA 4.0), credit line
   added, the derived list shared under CC BY-SA. → **Yes.**
2. **The 37 dropped words** (sex, drugs, gore, heavy crime). → **Keep them out**; plain ones like *polícia, crime,
   guerra, morte, arma* stay in the sentence units.
3. **World:** a new world *Coisas*, 20 nouns a unit, after Verbos in the picker. → **Yes** (split later if long).
4. **One memory item per noun** for meaning and gender. → **Yes** (the log keeps the kind).
5. **Gender questions with two tiles** (na / no). → **Yes.**
6. **One station per unit** stays for pt. → **Yes**; two per unit only when English needs it.
7. **Emoji up to Unicode 13** (needs Windows 11 on the PC; Windows 10 shows boxes for 🪟 🪨…). → **Yes** if your PC is
   Windows 11; otherwise cap at 12 and add those words to the paint list.
8. **English:** N1 Portuguese only; English gets EN-N. → **Yes.**
9. **Stations take everyday words below rank 1,000** to stay themed and full. → **Yes.**
10. **Painting:** the paint list in section 2 is yours to pick from; painted words wait until a picture exists
    (a noun's `img` field already wins over its emoji).

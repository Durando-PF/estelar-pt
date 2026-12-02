# PO — De quem é? world (Portuguese) — plan

Status: **approved and built 2026-12-02** (all recommended answers; see DEVELOPMENT_LOG).
Portuguese only (English has its own *Whose is it?* world).
Priorities: **never lose progress** (no save change; only new step ids and memory items) and **never mis-measure
learning** (exactly one right tile in every gap).

---

## 1. The units

Eight small units. Each adds one new thing.

| Unit | Name | Badge | Group | What you choose | Memory items |
|---|---|---|---|---|---|
| p1 | *Meu, minha* | A1 | Meu, seu, nosso | meu / minha / meus / minhas: matches **the thing** | 4 |
| p2 | *Seu, sua* (você) | A1 | Meu, seu, nosso | seu / sua / seus / suas | 4 |
| p3 | *Nosso, nossa* | A1 | Meu, seu, nosso | nosso / nossa / nossos / nossas | 4 |
| p4 | *Dele, dela* | A1 | Dele, dela | dele / dela / deles / delas: matches **the owner**, comes after the thing | 4 |
| p5 | *Seu ou dele?* | A2 | Dele, dela | yours (seu + thing) or his / hers (thing + dele) | 4 |
| p6 | *De quem é?* | A2 | Meu ou seu? | which owner: meu, seu, nosso, de vocês, dele… | 5 |
| p7 | *Comigo, para mim* | A2 | Pronomes | mim, comigo, conosco, nós, ele / ela | 5 |
| p8 | *Tudo junto* | A2 | Tudo junto | everything mixed | all 30 |

**Steps:** p1–p7: Aprender 1, Aprender 2, Praticar, Ouvir, Revisar, Chefe. p8: Praticar, Ouvir, Revisar, Chefe.
Aprender 1 / 2 split: p1–p3 singular / plural · p4 dele, dela / deles, delas · p5 seu, sua / dele, dela ·
p6 eu, você, ele / nós, vocês · p7 mim, comigo, ele / nós, conosco.

**In:** possessives for eu, você, nós, vocês, ele(s), ela(s); pronouns after a preposition.
**Left out, with reasons:**
- *teu / tua, ti, contigo* (go with *tu*; the game uses *você*).
- *seu* for his / her (formal, written; explained in Por quê?, never asked).
- *me / te / o / lhe* before or after verbs (B1; speech and writing differ a lot).
- *da gente, com a gente* (very common, so Por quê? mentions them; as tiles they would be second right answers).
- *um amigo meu* (possessive after the noun; later). *o senhor / a senhora* (politeness; later).

**Why pronouns get only one unit:** after *com* and *para* the grammar leaves one right form, so it can be measured.
The other pronouns can't be measured cleanly yet.

---

## 2. Exactly one right answer

The danger: *Perdi ___ chave* accepts *minha*, *sua* and *nossa*. So each sentence belongs to one of five **kinds**,
and the kind says which tiles are allowed. The game builds the tiles from the kind; nobody types them per sentence.

| Kind | Units | What settles it | Wrong tiles |
|---|---|---|---|
| **A** agreement | p1, p2, p3 | the thing's gender and number | only the **same owner** in its other forms (meu: minha, meus, minhas) |
| **B** after the thing | p4, p5 | the **only** he / she / they in the text | only dele / dela / deles / delas |
| **C** before the thing | p5 | word order: *dele* can't go before the thing; the thing decides seu / sua | the other seu form, dele, dela |
| **D** question and answer | p6 | the question names the owner | other owners, from the safe list below |
| **E** after a preposition | p7 | the grammar | eu / mim / me / comigo; nós / nos / nosso / conosco; ele / ela / eles / elas / dele |

**Safe list for D** (a tile is never used if a Brazilian could also say it):

| Right answer | Wrong tiles allowed | Never a tile | Why |
|---|---|---|---|
| meu | seu, dele, dela | nosso | "yes, ours" also answers *é seu?* |
| seu | meu, dele, dela | nosso, de vocês | |
| nosso | dele, dela, deles, seu | meu, de vocês | "mine" can answer *é de vocês?* |
| de vocês | dele, dela, deles, meu | seu, nosso | *seu* is often "of you all"; "ours" can include the listener |
| dele / dela / deles / delas | the other three, meu, nosso | **seu, de vocês** | *seu* can formally mean his / her |

**More rules:**
- Kinds A and C: **no article and no em / de / a / por before the gap**. *O meu carro* and *meu carro* are both right,
  and the article would give the gender away. Por quê? says both exist.
- Things with a fixed gender and a clear plural only. Not allowed: ônibus, lápis (same in the plural), óculos (people
  say *seu óculos*), chefe, estudante (o / a).
- Kind B: the owner is named in the text **together with the thing** ("A Ana tem um carro novo. O carro ___…").
  No mixed or unclear owners (família, pessoal, todo mundo).
- Kind B in p5: the person spoken to is a name at the start; the owner is the only other person.
- Kind E: the gap ends its clause, so no verb can follow (*para eu fazer* is correct Portuguese).
- *ti, contigo, com nós, da gente, com a gente* are never tiles.

**The content test checks every sentence:** one gap; the kind's tiles and nothing else; the safe list; the thing's
gender and number against the noun tables; no article or preposition before A / C gaps; the answer matches the owner's
gender and number; only one possible owner (names and person words are listed); no banned word; unique ids; English
there; at least 8 sentences per memory item (10 in p7 for ele / ela).
The test can't judge everything, so the friend's main question is **"could any other tile also be right?"**

---

## 3. Memory items (30)

| Items | Count | Why |
|---|---|---|
| `po:meu:m / f / mp / fp`, same for `seu`, `nosso` | 12 | owner × agreement: the skill is making the word match; the noun doesn't matter (*meu carro* and *meu pai* are one item) |
| `po:dele / dela / deles / delas` | 4 | the owner's gender and number |
| `pd:seu / sua / dele / dela` | 4 | p5 asks "before or after?", so a slip there must not mark *seu* as forgotten |
| `pq:eu / voce / nos / voces / ele` | 5 | p6 asks "which owner?", not "which ending?" |
| `pr:mim / comigo / nos / conosco / ele` | 5 | pronouns; ele / ela / eles / elas count as one item |

Same idea as Verbos (*ser ou estar* has its own items). The attempt log keeps each sentence.

---

## 4. The question and the code

Same question as Verbos and Coisas: a sentence with a gap and 3 or 4 word tiles.

- `content/possess-pt.js` (data): tile families, the safe list, rules for Por quê?, the sentences.
- `grammar.js`: forms of kind `poss`. `questions.js`: one generator `genPoss` (about 40 lines, beside `genNoun`) and
  one line in `makeQuestion`. `panel.js`: `possWhy`. `screens.js`: the dashboard rows. `trail.js`: units and world.
- Nothing changes in play, drawing, input or saving.

---

## 5. Hints and Por quê?

| Tier | p1–p3 | p4 | p5 | p6 | p7 | Counts? |
|---|---|---|---|---|---|---|
| 0 | *o carro → meu* | *a Ana → dela* | *before: seu · after: dele* | *de você → seu* | *com + eu → comigo* | no |
| 1 | *o / a? one or more?* | *who is the owner?* | *before or after the thing?* | *who answers?* | *which word comes before?* | yes |
| 2, Chefe | none | none | none | none | none | yes |

> **Why *minha*?** · *Moro com minha mãe.* · *I live with my mother.*
> **The thing:** a mãe, feminine, one → **minha**. It doesn't matter if the owner is a man or a woman.
> meu carro · **minha** casa · meus pais · minhas amigas. *A minha mãe* is also fine.

> **Why *dela*?** · *A Ana tem um carro novo. O carro dela é azul.* · *Ana has a new car. Her car is blue.*
> **The owner:** Ana, one woman → **dela** (de + ela). The car's gender doesn't matter.
> **dele** = his · **dela** = her · **deles / delas** = their. It comes after the thing.

> **Why *dele* and not *seu*?** (p5, after answering) In everyday Brazil *seu* means **your**, so for his / her people say
> **o carro dele / dela**. In formal writing *seu* can also mean his / her.

> **Why *comigo*?** com + eu is always **comigo**. com + nós = **conosco** (or *com a gente* in speech). After other
> prepositions: para **mim**, de **mim**.

---

## 6. Sample sentences

⚑ = ask the friend.

### p1 Meu, minha (kind A; tiles always from meu · minha · meus · minhas)

| # | Sentence | Answer | English |
|---|---|---|---|
| 1 | ___ carro é velho, mas funciona. | **Meu** | My car is old, but it works. |
| 2 | Você viu ___ chave? | **minha** | Have you seen my key? |
| 3 | ___ pais moram em Recife. | **Meus** | My parents live in Recife. |
| 4 | Vou jantar com ___ amigas. | **minhas** | I'm having dinner with my friends. |
| 5 | Hoje é ___ aniversário! | **meu** | Today is my birthday! |
| 6 | Moro com ___ mãe. | **minha** | I live with my mother. |
| 7 | ___ sapatos estão molhados. | **Meus** | My shoes are wet. |
| 8 | Perdi ___ malas no aeroporto. | **minhas** | I lost my suitcases at the airport. |
| 9 | Este é ___ primo, o Caio. | **meu** | This is my cousin, Caio. |
| 10 | ___ mão está fria. | **Minha** | My hand is cold. |

### p2 Seu, sua (kind A; seu · sua · seus · suas)

| # | Sentence | Answer | English |
|---|---|---|---|
| 1 | Qual é ___ nome? | **seu** | What's your name? |
| 2 | Onde fica ___ casa? | **sua** | Where is your house? |
| 3 | ___ filhos estudam aqui? | **Seus** | Do your children study here? |
| 4 | Posso usar ___ canetas? | **suas** | Can I use your pens? |
| 5 | ___ café está pronto. | **Seu** | Your coffee is ready. |
| 6 | Adorei ___ ideia! | **sua** | I loved your idea! |
| 7 | Quero conhecer ___ pais. | **seus** | I want to meet your parents. |
| 8 | Pode trazer ___ amigas. | **suas** | You can bring your friends. |

### p3 Nosso, nossa (kind A; nosso · nossa · nossos · nossas)

| # | Sentence | Answer | English |
|---|---|---|---|
| 1 | ___ voo sai às nove. | **Nosso** | Our flight leaves at nine. |
| 2 | ___ família é grande. | **Nossa** | Our family is big. |
| 3 | ___ vizinhos são legais. | **Nossos** | Our neighbours are nice. |
| 4 | Estas são ___ malas. | **nossas** | These are our suitcases. |
| 5 | Este é ___ hotel. | **nosso** | This is our hotel. |
| 6 | ___ reunião é às dez. | **Nossa** | Our meeting is at ten. |
| 7 | ___ filhos estão na escola. | **Nossos** | Our children are at school. |
| 8 | Vamos convidar ___ amigas. | **nossas** | We're going to invite our friends. |

### p4 Dele, dela (kind B; dele · dela · deles · delas)

| # | Sentence | Answer | English |
|---|---|---|---|
| 1 | A Ana tem um carro novo. O carro ___ é azul. | **dela** | Ana has a new car. Her car is blue. |
| 2 | O Rui tem uma irmã. A irmã ___ mora em Natal. | **dele** | Rui has a sister. His sister lives in Natal. |
| 3 | Você conhece a Bia? O pai ___ é médico. | **dela** | Do you know Bia? Her father is a doctor. |
| 4 | Este é o Téo, e esta é a casa ___. | **dele** | This is Téo, and this is his house. |
| 5 | A Ana e o Rui têm dois filhos. Os filhos ___ estudam aqui. | **deles** | Ana and Rui have two children. Their children study here. |
| 6 | A Bia e a Lia têm um restaurante. O restaurante ___ é ótimo. | **delas** | Bia and Lia have a restaurant. Their restaurant is great. |
| 7 | Meus avós têm uma casa na praia. A casa ___ é linda. | **deles** | My grandparents have a beach house. Their house is lovely. |
| 8 | Minhas primas têm uma banda. A banda ___ é famosa. | **delas** | My cousins have a band. Their band is famous. |

### p5 Seu ou dele? (the person spoken to + one other person)

| # | Kind | Sentence | Answer | Tiles | English |
|---|---|---|---|---|---|
| 1 | C | Rui, a Bia achou ___ carteira! | **sua** | sua · seu · dela · dele | Rui, Bia found your wallet! |
| 2 | C | Ana, o Téo está lavando ___ carro. | **seu** | seu · sua · dele · dela | Ana, Téo is washing your car. |
| 3 | C | Bia, a Lia leu ___ mensagem. | **sua** | sua · seu · dela · dele | Bia, Lia read your message. |
| 4 | C | Téo, a Ana adorou ___ bolo. | **seu** | seu · sua · dela · dele | Téo, Ana loved your cake. |
| 5 | B | Rui, você viu a Bia? O casaco ___ está aqui. | **dela** | dela · dele · deles · delas | Rui, have you seen Bia? Her coat is here. |
| 6 | B | Ana, o Téo chegou. O carro ___ está lá fora. | **dele** | dele · dela · deles · delas | Ana, Téo is here. His car is outside. |
| 7 | B | Bia, o Rui saiu, mas a mochila ___ ficou aqui. | **dele** | dele · dela · deles · delas | Bia, Rui left, but his backpack is still here. |
| 8 | B | Téo, a Lia ligou. O voo ___ atrasou. | **dela** | dela · dele · deles · delas | Téo, Lia called. Her flight is late. |

In 1–4 *seu / sua* could formally mean Bia's; the tile is right either way.

### p6 De quem é? (kind D)

| # | Sentence | Answer | Tiles | English |
|---|---|---|---|---|
| 1 | — Este livro é seu? — É, é ___. | **meu** | meu · seu · dele · dela | Is this book yours? Yes, it's mine. |
| 2 | — Esta bolsa é minha? — É, é ___. | **sua** | sua · minha · dele · dela | Is this bag mine? Yes, it's yours. |
| 3 | — Este carro é de vocês? — É, é ___. | **nosso** | nosso · seu · dele · deles | Is this car yours (you two)? Yes, it's ours. |
| 4 | — Esta casa é do Rui? — É, é ___. | **dele** | dele · dela · minha · nossa | Is this Rui's house? Yes, it's his. |
| 5 | — Este cachorro é da Ana? — É, é ___. | **dela** | dela · dele · meu · nosso | Is this Ana's dog? Yes, it's hers. |
| 6 | — Estas chaves são da Bia e do Rui? — São, são ___. | **deles** | deles · dele · minhas · nossas | Are these Bia and Rui's keys? Yes, they're theirs. |
| 7 | — Estas malas são suas? — São, são ___. | **minhas** | minhas · suas · dele · dela | Are these your suitcases? Yes, they're mine. |
| 8 | — Esta mesa é nossa? — É, é ___. ⚑ | **de vocês** | de vocês · dele · dela · deles | Is this our table? Yes, it's yours. |

### p7 Comigo, para mim (kind E)

| # | Sentence | Answer | Tiles | English |
|---|---|---|---|---|
| 1 | Este presente é para ___? | **mim** | mim · eu · me · comigo | Is this present for me? |
| 2 | Quer ir ao cinema ___? | **comigo** | comigo · mim · eu · me | Do you want to go to the cinema with me? |
| 3 | Ela sempre fala de ___. | **mim** | mim · eu · me · comigo | She always talks about me. |
| 4 | Você quer dançar ___? ⚑ | **comigo** | comigo · mim · eu · me | Do you want to dance with me? |
| 5 | Eles vão jantar ___ hoje. | **conosco** | conosco · nós · nos · nosso | They're having dinner with us today. |
| 6 | A vovó fez um bolo para ___. | **nós** | nós · nos · nosso · conosco | Grandma made a cake for us. |
| 7 | O Rui está sozinho. Vou almoçar com ___. | **ele** | ele · ela · eles · dele | Rui is alone. I'm going to have lunch with him. |
| 8 | A Ana faz aniversário hoje. Comprei flores para ___. | **ela** | ela · ele · elas · dela | It's Ana's birthday today. I bought flowers for her. |

p8 has no sentences of its own.

---

## 7. Where it goes

- **World:** *De quem é?* loses "em breve", stays last in the picker, A1–A2, line *meu, seu, dele, dela*.
- **Jogar order:** p1–p4 (A1) after Coisas 3, before u7: the family and place words are already known.
  p5–p8 (A2) after Verbos 8, **before** Coisas 4, so they don't wait behind seven noun units.
  Badges never go down.
- **Looks:** the eight planet pictures again with their own colours. No new art.
- **Carga: none.** Carga teaches nouns; this world has no nouns of its own. Later noun stations may sit here.

## 8. Size

| Unit | Sentences |
|---|---|
| p1, p2, p3 | 32 each (4 items × 8) |
| p4, p5 | 32 each |
| p6 | 40 (5 × 8) |
| p7 | 42 (8 each, 10 for ele / ela) |
| **Total** | **242** |

About 650 new recordings, roughly 5–6 minutes to make, well inside the free tier.
**Friend check:** `docs/PO_DE_QUEM_FRASES.md`, made by `tools/make_possess_frases.py`: every sentence with its exact
tiles. About 1 hour. Main question: could any other tile also be right?

## 9. Slices

| Slice | What | Test files while working |
|---|---|---|
| **PO1** | generator, Por quê?, hints, p1, world live | new `possess`, `content`, `worlds`, `consistency`, `variety`, `voice` |
| **PO2** | p2, p3, p4 | `possess`, `content`, `variety`, `voice` |
| **PO3** | p5, p6 | the same |
| **PO4** | p7, p8, friend list, docs, ROADMAP (PO ✅, next shown) | the same + `upright_more`, `trail_more`, `nouns`, `verbos` |

Each slice: recordings, log entry, inspector, commit and push.

**New `tests/test_possess.py`:** the section 2 content checks; thousands of generated questions with one right tile
each; hints and Por quê?; a right or wrong answer records on its own item only; Revisar and Chefe stay in this world;
**every step type played by taps upright and sideways**; a v4 save unchanged after opening the world.

## 10. Open questions

1. **Units:** eight, with one pronoun unit. → **Yes.** Alternative: drop p7; possessives only.
2. **30 memory items** (section 3). → **Yes.** Alternative: meu / seu / nosso share 4 agreement items (hides a weak *nosso*).
3. ***Seu* never a wrong tile when the owner is he / she.** → **Yes**, because formal Portuguese accepts it. The cost: the
   game can't catch you saying *seu* for "his"; Por quê? teaches it instead.
4. ***De vocês*** as an answer in p6. → **Yes** (it's what Brazilians say).
5. **Gaps without the article** (*meu carro*). → **Yes**, both forms explained in Por quê?.
6. **Jogar order** (section 7). → **Yes.** Alternative: all eight after Coisas 10; you'd reach them much later.
7. **No Carga station here.** → **Yes.**
8. **Full test suite** (4–5 minutes): **once, at the very end (PO4)**; before the PO1–PO3 pushes only the touched files.
   → **Yes.** You said on 2026-12-02 "enough with these long ass tests"; the brief for this task says once before the
   push. Alternative: skip it and run only the touched files; the risk is breaking another world without noticing.

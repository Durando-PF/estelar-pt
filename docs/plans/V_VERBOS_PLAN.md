# V — Verbos world (Portuguese) — plan

Status: **draft for the owner's OK (2026-12-02).** No game code yet.
Follows: owner decisions 2026-12-01/02 (improve the first game before adding games; worlds by kind of grammar, A1 → A2 → B1
inside; V is Portuguese first, the English course's Verbs world is a later slice), the W plan (section 5: pools and Jogar
order) and the W → V hand-over notes.
Priorities: **never lose progress** (no save-format change; step ids are new, none renamed or reused) and **never
mis-measure learning** (a wrong verb form is a language error; spaced memory per form must stay meaningful).
Out of scope: past tenses, *ir* + infinitive, reflexives, the English Verbs world, new painted art, Carga changes.

---

## 1. What exists today (checked in the code)

- The pt Atirador runs its own generators (`genComp` over `FRAMES` / `NEUTRAL` / `PREPITEMS`); `FORMS` is built from
  `LEVELS` (43 forms) and `ALLFORMS` feeds level 8 (u8 *Tudo junto*), the campaign, the dashboard and Prática livre.
- The English course has a `gaps` engine (`genGap`: one written sentence, one gap, the item's own wrong options,
  `why` text). It is switched on for a whole course (`GAPS = engine==='gaps'`), so pt cannot simply use it.
- `content/trail.js`: `WORLDS` has *Verbos* as `soon` with no units. `UNITS` order drives Jogar (`nextStep`) and the
  Revisar / Chefe pools ("earlier units", across the whole game). `test_content.py` checks that badges never go down
  along `UNITS` (H1) and `test_worlds.py` pins the pt worlds.
- Memory, stats and the variety cap (`pickForm`: no item twice in a row, `roundCap`, each pool item once) all work on
  the **form key**. New keys simply become new entries in `S.forms`: no save change.

## 2. The units

Eight units, **Verbos 1–8**, all A1–A2 (B1 comes later with the past tenses). Four groups on the unit card.

| Unit | Title · name | Badge | Group | What you choose | Forms (memory items) |
|---|---|---|---|---|---|
| v1 | Verbos 1 · *Verbos em -ar* | A1 | Regulares | the person's ending: *falo / fala / falamos / falam* | 4 (`-ar` × 4 persons) |
| v2 | Verbos 2 · *Verbos em -er e -ir* | A1 | Regulares | the same with *-er* / *-ir*: *como, bebe, abrimos, partem* | 8 (`-er`, `-ir` × 4) |
| v3 | Verbos 3 · *Quem faz?* | A1 | Regulares | the person from **any subject**: names, nouns, *a gente*, *a Ana e eu*, *você e o Pedro*, *todo mundo* | the 12 regular forms |
| v4 | Verbos 4 · *Ser, estar, ter, ir* | A1 | Irregulares | *sou / é / somos / são*, *estou…*, *tenho…*, *vou…* | 16 (verb × person) |
| v5 | Verbos 5 · *Fazer, poder, querer, dizer* | A1 | Irregulares | *faço, faz, posso, quer, digo…* | 16 |
| v6 | Verbos 6 · *Vir, ver, dar, saber* | A2 | Irregulares | *venho / vem / vêm, vejo / vê / veem, dou, sei…* | 16 |
| v7 | Verbos 7 · *Ser ou estar?* | A2 | Ser ou estar? | **which verb**: *A Bia **é** mecânica* · *Hoje o Rui **está** cansado* (the crew, Fran's idea) | 4 uses (section 3) |
| v8 | Verbos 8 · *Tudo junto* | A2 | Tudo junto | everything mixed; a bigger Chefe | all of the above |

Verbs (everyday, high-frequency, regular in the present unless listed as irregular):
- **-ar (v1):** falar, morar, trabalhar, gostar (de), estudar, precisar (de), comprar, chegar, tomar, jogar, cozinhar,
  ajudar, acordar, jantar.
- **-er (v2):** comer, beber, viver, aprender, escrever, correr, vender.
- **-ir (v2):** abrir, assistir, decidir, dividir, discutir, partir (*partir o bolo*).
  Left out on purpose because they are irregular somewhere in the present: *ler (leio), dormir (durmo), subir (sobe),
  sair (saio), ouvir (ouço), pedir (peço), perder (perco)*. They can join v6 or a later unit.
- **Irregulars (v4–v6):** ser, estar, ter, ir · fazer, poder, querer, dizer · vir, ver, dar, saber.

### Persons taught

| Person | Pronouns in the sentences | Ending -ar / -er / -ir | Notes |
|---|---|---|---|
| **eu** | eu | -o / -o / -o | |
| **você / ele / ela** | você, ele, ela, a gente, names, singular nouns, *todo mundo* | -a / -e / -e | one form for all of them |
| **nós** | nós, *a Ana e eu*, *eu e você* | -amos / -emos / -imos | |
| **vocês / eles / elas** | vocês, eles, elas, *você e o Pedro*, plural nouns | -am / -em / -em | |

- **Not taught:** *tu* and *vós* (never a subject, never a tile: no *falas*, *falais*). The Por quê? of the
  *você / ele* form says once: "In parts of Brazil you'll hear *tu* — in everyday speech it usually takes this same
  form (*tu fala*). The game uses *você*."
- **A gente** (from v3 on): everyday Brazilian "we". It always takes the **você / ele / ela** form and is recorded on that
  form (`-ar · ele`), because that is the form the player chose. The *nós* form next to it (*a gente falamos*) is a
  **wrong** tile: non-standard and marked in Brazil, so it is safe to count as a language error (friend to confirm).
  Por quê?: "*A gente* means *we*, but grammatically it's like *ele*: **a gente fala**. Brazilians say it more than
  *nós* in conversation."
- *O senhor / a senhora* are not used (later, with politeness).

### Where the units go (Jogar's order across worlds)

`UNITS` is one list; Jogar walks it in order. **Recommended:** interleave the verb units by level, so the H1 rule
(badges never go down along `UNITS`) stays as it is, and Jogar reaches verbs as soon as world 1's A1 part is done:

```
u0 u1 u2 c2 u3 u4 c3 u5 c4 u6 c5 | v1 v2 v3 v4 v5 | u7 c6 u8 | v6 v7 v8
           (A1, Palavras pequenas)   (A1, Verbos)   (A2, Palavras)  (A2, Verbos)
```

Each world still lists its units in `UNITS` order (W rule). The picker lets anyone jump straight into Verbos.
(Alternative, open question 2: all verb units after u8, with the badge rule relaxed to "within a world".)

## 3. What a "form" is (memory and the variety cap)

The form is what spaced memory remembers and what `pickForm` balances in a round. It must be **one thing the player
can know or not know**.

| Kind | Form key | Example | Why this unit |
|---|---|---|---|
| Regular verbs | `vb:<-ar/-er/-ir>:<person>` | `vb:ar:eu` = "-ar verb, eu → -o" | For a regular verb the skill is the ending rule, not the verb. Knowing *falo* and *moro* is one skill; tracking `falar:eu` and `morar:eu` apart (14 verbs × 4 = 56 items) would make memory ask about the same rule over and over, call it "known" too late, and flood Revisão with due items that are really one. 12 forms. |
| Irregular verbs | `vb:<verb>:<person>` | `vb:ser:eu` = *sou* | Each irregular form is its own fact (*sou* tells you nothing about *estou*). All four persons are tracked per verb, also the ones that look regular (*fazemos*): learners memorise the irregular verb's table as a whole, and getting *fazemos* right is knowing that verb. 12 verbs × 4 = 48 forms. |
| Ser or estar (v7) | `se:<use>` | `se:humor` = "a feeling right now → estar" | The v7 question is "which verb?", not "which person?". Recording it on `vb:estar:ele` would mark *está* as forgotten when the player knows the form and only chose the wrong verb. Four uses: `se:quem` (who / what someone is: name, job, nationality, origin → ser), `se:jeito` (what someone or something is like: personality, description → ser), `se:humor` (how someone is right now: mood, feeling, state → estar), `se:lugar` (where a person or thing is → estar). |

- Keys start with `vb:` / `se:` so they never clash with Carga words (`v:`), Carga verbs (`cmd:`) or colours (`cor:`).
- **Labels** (dashboard, "Dominado" toast): `-ar · eu → -o`, `ser · eu → sou`, `ser/estar · humor → estar`.
- **Variety:** the cap works on these forms. Inside a form, the generator never repeats the sentence just asked
  (`recentKeys`, as today) and avoids the verb of the last question, so a v1 round doesn't become "falar, falar, falar".
- `ALLFORMS` stays the 43 small-word forms (so u8, the campaign and Prática livre don't change); the verb forms go in
  a separate list `VFORMS`, and `FORMS` holds both for labels and lookups. The dashboard adds a **Verbos** block.

## 4. The question

A gap sentence whose **subject decides the form**; the tiles are the **same verb in the other persons**.

```
 Eu ___ português em casa.          [ falo ]  [ fala ]  [ falamos ]  [ falam ]
 I speak Portuguese at home.
```

### Rules that keep exactly one right answer (checked by a content test for every item)

1. **One gap, one verb, one person.** Each item names its verb `v` and person `p`; the answer is **computed** from the
   verb table (regular rule or the irregular's own forms), never typed by hand, so a typo can't make a wrong answer.
2. **An explicit subject, before the gap, in the same clause.** No dropped subjects (*"___ no Rio"* could be any
   person), no subject after the verb (*"Onde ___ você?"*). Each item has `subj` (the subject as written); the test
   checks it appears before `{_}` and, when it is a pronoun (*eu, você, ele, ela, a gente, nós, vocês, eles, elas*), that
   it matches `p`. Coordinated subjects (*a Ana e eu* → nós, *você e o Pedro* → vocês) carry their person explicitly.
3. **Tiles = the same verb's other persons** (3 wrong options for 4 tiles; for 3 tiles the two likeliest mistakes:
   for *eu* the *ele* form first, since "eu fala" is the classic beginner slip; for *a gente* the *nós* form).
   The test checks: all tiles different, none equals the answer, every tile is a real present-tense form of that verb.
4. **No other verb or tense as a distractor**, except v7 (ser / estar), where the other verb **is** the question. There,
   every item has a clear cue (*hoje, agora, uma pessoa…, de Recife, na cozinha*) and a `use`; the friend checks each one
   (section 6). No other tense ever appears: *partimos*, *falamos* are also past forms, but the tiles are all present
   and the sentences are all present, so there's nothing to tell apart.
5. **No non-words as tiles** (*abremos*, *fazo*): the tiles only show real forms (open question 4).
6. **You / he share a form; that's fine:** *você fala* and *ele fala* are the same tile, never two tiles.
7. **Accent pairs** *tem / têm* and *vem / vêm* both appear as tiles; they are different words in writing (the tile
   highlights the differing letter, as today), and in Ouvir the spoken subject tells them apart.

### Reuse the `gaps` engine or a small generator? → a small generator

`genGap` is the English course's engine: it is switched on for a whole course, its forms are `topic:word` and it keeps
each item's wrong options as typed text. Verbs need the pt engine and a gap engine **at once**, and their answers are
computed from a verb table. So V adds one small generator next to `genComp`:

- `content/verbs-pt.js` (new, pure data → `ESTELAR_CONTENT.verbs`): `VERBS` (infinitive, English, group or irregular
  forms, a note), `PERSONS`, `RULES` (endings and the English rule text) and `ITEMS` (the sentences).
- `grammar.js`: builds `VFORMS` (kind `verb` / `serestar`), `conj(v,p)`, labels.
- `questions.js`: `genVerb(f)` (~40 lines, same question shape as `genComp`: `type:'comp'`, word tiles, `parts`, `full`,
  `hint`, `hinted`) and one line in `makeQuestion`.
- `panel.js`: `verbWhy(q)` (Por quê?, section 5).
- `trail.js`: `stepPool`'s review / boss pools use **earlier units of the same world** (W hand-over: a verb Chefe never
  pulls *nessa*, and a u8 Revisar never pulls *falo*).
- `screens.js`: a Verbos block in the dashboard. `tests/voice_lines.py`: `genVerb` for verb forms.

Everything else (tiles, upright / sideways play, Ouvir, memory, hints that count as hinted, stars, XP) is unchanged.

## 5. Por quê? and the hint

**Por quê?** (English, like the rest of the pt course), built from the data so every item gets it:

> **Why *falo*?** · *Eu falo português em casa.* · *I speak Portuguese at home.*
> **Who?** The subject is **eu** (I).
> **The rule:** regular **-ar** verbs drop *-ar* (*fal-*) and add the person's ending: eu **-o** → **falo**.
> eu **falo** · você / ele / ela **fala** · nós **falamos** · vocês / eles / elas **falam**
> **Why not the others?** *fala* = você / ele / ela · *falamos* = nós · *falam* = vocês / eles / elas.

- **Irregular:** the rule line becomes the verb's note, e.g. *fazer* — "Irregular in **eu**: **faço** (the ç keeps
  the *s* sound), and **ele faz** has no -e. The rest is regular: fazemos, fazem."
- **A gente / names / coordinated subjects:** the "Who?" line says how the subject maps: "*A Ana e eu* = two people,
  one of them me → **nós**." / "*A gente* = we, but it takes the ele form."
- **v7 (ser / estar):** "**Why *está*?** *Hoje* — how the Rui is **right now** (a feeling or state) → **estar**. What
  someone **is** (job, origin, personality) → **ser**: *O Rui é piloto.*" plus the conjugated form's person line.
- An item may carry its own `why` line (used for the few special cases the friend flags).

**The hint** (above the sentence, fading with the form's box, as today):

| Tier | Regular | Irregular | Ser / estar | Counts toward memory? |
|---|---|---|---|---|
| 0 (new form, Aprender) | `eu → -o` | `eu → sou` | `agora → estar` | no (hinted, as today) |
| 1 | `eu: -o · ele: -a · nós: -amos · eles: -am` | `quem? → eu` (who the subject is) | `ser = o que é · estar = como está` | yes |
| 2 / Chefe | nothing | nothing | nothing | yes |

## 6. Sample content (for the owner and the Brazilian friend)

Format: sentence · **answer** · tiles (4-tile version) · English. ⚑ = please check (friend).

### Type A — regular, pronoun subject (v1 -ar)

| # | Sentence | Answer | Tiles | English |
|---|---|---|---|---|
| 1 | Eu ___ português em casa. | **falo** | falo · fala · falamos · falam | I speak Portuguese at home. |
| 2 | Você ___ perto daqui? | **mora** | mora · moro · moramos · moram | Do you live near here? |
| 3 | Ela ___ num hospital. ⚑ (*num*) | **trabalha** | trabalha · trabalho · trabalhamos · trabalham | She works in a hospital. |
| 4 | Nós ___ muito de café. | **gostamos** | gostamos · gosto · gosta · gostam | We really like coffee. |
| 5 | Eles ___ inglês à noite. | **estudam** | estudam · estudo · estuda · estudamos | They study English at night. |
| 6 | Vocês ___ de ajuda? | **precisam** | precisam · preciso · precisa · precisamos | Do you need help? |
| 7 | Eu ___ pão todo dia. | **compro** | compro · compra · compramos · compram | I buy bread every day. |
| 8 | Ele sempre ___ atrasado. | **chega** | chega · chego · chegamos · chegam | He always arrives late. |
| 9 | Nós ___ café da manhã juntos. | **tomamos** | tomamos · tomo · toma · tomam | We have breakfast together. |
| 10 | Elas ___ futebol no sábado. | **jogam** | jogam · jogo · joga · jogamos | They play football on Saturday. |
| 11 | Eu ___ o jantar hoje. | **cozinho** | cozinho · cozinha · cozinhamos · cozinham | I'm cooking dinner today. |
| 12 | Você me ___? ⚑ | **ajuda** | ajuda · ajudo · ajudamos · ajudam | Can you help me? |
| 13 | Eles ___ no Rio. | **moram** | moram · moro · mora · moramos | They live in Rio. |
| 14 | Eu ___ de música brasileira. | **gosto** | gosto · gosta · gostamos · gostam | I like Brazilian music. |

### Type A — regular -er / -ir (v2)

| # | Sentence | Answer | Tiles | English |
|---|---|---|---|---|
| 1 | Eu ___ arroz e feijão todo dia. | **como** | como · come · comemos · comem | I eat rice and beans every day. |
| 2 | Você ___ café? | **bebe** | bebe · bebo · bebemos · bebem | Do you drink coffee? |
| 3 | Nós ___ em Salvador. | **vivemos** | vivemos · vivo · vive · vivem | We live in Salvador. |
| 4 | Eles ___ muito rápido. | **aprendem** | aprendem · aprendo · aprende · aprendemos | They learn very fast. |
| 5 | Ela ___ cartas para a avó. | **escreve** | escreve · escrevo · escrevemos · escrevem | She writes letters to her grandma. |
| 6 | Eu ___ no parque de manhã. | **corro** | corro · corre · corremos · correm | I run in the park in the morning. |
| 7 | Vocês ___ frutas na feira? | **vendem** | vendem · vendo · vende · vendemos | Do you sell fruit at the market? |
| 8 | Ele ___ a janela. | **abre** | abre · abro · abrimos · abrem | He opens the window. |
| 9 | Nós ___ o bolo agora. ⚑ (*partir o bolo*) | **partimos** | partimos · parto · parte · partem | We're cutting the cake now. |
| 10 | Eu ___ TV à noite. ⚑ (*assistir TV* without *à*) | **assisto** | assisto · assiste · assistimos · assistem | I watch TV at night. |
| 11 | Vocês ___ a conta? | **dividem** | dividem · divido · divide · dividimos | Do you split the bill? |
| 12 | Eles sempre ___ sobre futebol. | **discutem** | discutem · discuto · discute · discutimos | They always argue about football. |
| 13 | Eu ___ tudo sozinho. | **decido** | decido · decide · decidimos · decidem | I decide everything on my own. |
| 14 | Nós ___ água com gás. | **bebemos** | bebemos · bebo · bebe · bebem | We drink sparkling water. |
| 15 | Ela ___ a porta para mim. | **abre** | abre · abro · abrimos · abrem | She opens the door for me. |

### Type B — any subject (v3 *Quem faz?*)

| # | Sentence | Answer | Person | Tiles (3-tile version: likeliest mistakes) | English |
|---|---|---|---|---|---|
| 1 | A gente ___ português em casa. | **fala** | a gente → ele | fala · falamos · falam | We speak Portuguese at home. |
| 2 | A Ana e eu ___ juntas. | **moramos** | nós | moramos · moram · mora | Ana and I live together. |
| 3 | Meus pais ___ no interior. | **moram** | eles | moram · mora · moramos | My parents live in the countryside. |
| 4 | Você e o Pedro ___ cedo? | **acordam** | vocês | acordam · acorda · acordamos | Do you and Pedro wake up early? |
| 5 | A professora ___ devagar. | **fala** | ela | fala · falo · falam | The teacher speaks slowly. |
| 6 | Todo mundo ___ de pizza. ⚑ | **gosta** | ele | gosta · gostam · gostamos | Everybody likes pizza. |
| 7 | Os meninos ___ bola na rua. | **jogam** | eles | jogam · joga · jogamos | The boys play ball in the street. |
| 8 | A gente ___ às sete. | **janta** | a gente → ele | janta · jantamos · jantam | We have dinner at seven. |
| 9 | Minha irmã ___ em São Paulo. | **vive** | ela | vive · vivo · vivem | My sister lives in São Paulo. |
| 10 | O João e a Maria ___ na mesma escola. | **estudam** | eles | estudam · estuda · estudamos | João and Maria study at the same school. |
| 11 | Eu e você ___ a conta. ⚑ | **dividimos** | nós | dividimos · divide · dividem | You and I split the bill. |
| 12 | Meu cachorro ___ tudo! | **come** | ele | come · como · comem | My dog eats everything! |
| 13 | A gente ___ a janela à noite. | **abre** | a gente → ele | abre · abrimos · abrem | We open the window at night. |
| 14 | Minhas amigas me ___ todo dia. | **escrevem** | elas | escrevem · escreve · escrevemos | My friends write to me every day. |

### Type C — irregular, same verb (v4–v6)

| # | Sentence | Answer | Tiles | English |
|---|---|---|---|---|
| 1 | Eu ___ de Curitiba. | **sou** | sou · é · somos · são | I'm from Curitiba. |
| 2 | Nós ___ amigos. | **somos** | somos · sou · é · são | We're friends. |
| 3 | Eles ___ brasileiros. | **são** | são · sou · é · somos | They're Brazilian. |
| 4 | Você ___ cansado? | **está** | está · estou · estamos · estão | Are you tired? |
| 5 | Eu ___ em casa agora. | **estou** | estou · está · estamos · estão | I'm at home now. |
| 6 | Eu ___ dois irmãos. | **tenho** | tenho · tem · temos · têm | I have two brothers. |
| 7 | Vocês ___ tempo hoje? | **têm** | têm · tenho · tem · temos | Do you have time today? |
| 8 | Eu ___ para a praia no sábado. ⚑ (*pra*) | **vou** | vou · vai · vamos · vão | I'm going to the beach on Saturday. |
| 9 | Eles ___ para casa agora. | **vão** | vão · vou · vai · vamos | They're going home now. |
| 10 | Eu ___ o almoço. | **faço** | faço · faz · fazemos · fazem | I make lunch. |
| 11 | O que vocês ___ no fim de semana? | **fazem** | fazem · faço · faz · fazemos | What do you do at the weekend? |
| 12 | Eu ___ ajudar? | **posso** | posso · pode · podemos · podem | Can I help? |
| 13 | Ela ___ viajar para o Japão. | **quer** | quer · quero · queremos · querem | She wants to travel to Japan. |
| 14 | Eu sempre ___ a verdade. | **digo** | digo · diz · dizemos · dizem | I always tell the truth. |
| 15 | Eu ___ de ônibus. | **venho** | venho · vem · vimos · vêm | I come by bus. |
| 16 | Eles ___ para o jantar? | **vêm** | vêm · venho · vem · vimos | Are they coming for dinner? |
| 17 | Eu não ___ nada! | **vejo** | vejo · vê · vemos · veem | I can't see anything! |
| 18 | Eu te ___ uma carona. ⚑ (*te* with *você*) | **dou** | dou · dá · damos · dão | I'll give you a ride. |
| 19 | Eu não ___. | **sei** | sei · sabe · sabemos · sabem | I don't know. |
| 20 | Você ___ nadar? | **sabe** | sabe · sei · sabemos · sabem | Can you swim? |

⚑ *vir* with *nós* (**vimos**) is rare in speech (people say *a gente vem*) and looks like *vimos* "we saw": it is a tile
but never the answer. Friend: OK?

### Type D — ser or estar (v7, the crew)

The ship's crew (Fran's idea: crew members with moods): **Capitã Lia**, **Rui** (piloto), **Bia** (mecânica), **Téo**
(cozinheiro). Tiles: the right verb, the other verb in the same person, and one other person of the right verb.

| # | Sentence | Answer | Use | Tiles | English |
|---|---|---|---|---|---|
| 1 | A Bia ___ mecânica. | **é** | quem | é · está · são | Bia is a mechanic. |
| 2 | O Rui ___ de Recife. | **é** | quem | é · está · sou | Rui is from Recife. |
| 3 | A capitã Lia ___ uma pessoa calma. | **é** | jeito | é · está · somos | Captain Lia is a calm person. |
| 4 | O Téo ___ um cara engraçado. | **é** | jeito | é · está · são | Téo is a funny guy. |
| 5 | Hoje o Rui ___ cansado. | **está** | humor | está · é · estão | Today Rui is tired. |
| 6 | A Bia ___ feliz agora: o motor funciona! | **está** | humor | está · é · estou | Bia is happy now: the engine works! |
| 7 | Eu ___ com fome. | **estou** | humor | estou · sou · está | I'm hungry. |
| 8 | O Téo ___ na cozinha. | **está** | lugar | está · é · estão | Téo is in the kitchen. |
| 9 | Nós ___ perto de Marte. | **estamos** | lugar | estamos · somos · estão | We're near Mars. |
| 10 | Vocês ___ nervosos hoje? | **estão** | humor | estão · são · está | Are you nervous today? |
| 11 | A Lia e o Rui ___ pilotos. | **são** | quem | são · estão · é | Lia and Rui are pilots. |
| 12 | As naves ___ na base. | **estão** | lugar | estão · são · está | The ships are at the base. |
| 13 | Eu ___ brasileira. | **sou** | quem | sou · estou · é | I'm Brazilian. |
| 14 | O café ___ frio. ⚑ | **está** | humor (state) | está · é · estão | The coffee is cold. |

Left out on purpose (A2+/B1, they break the simple rule): where an **event** is (*a festa é na base*), *ser* for
location of fixed places (*o banheiro é ali*), *estar* for "looks" (*você está linda*), *ficar*.

### For the Brazilian friend

A complete list of every new sentence (answer, tiles, English, Por quê? line) goes in `docs/V_VERBOS_FRASES.md`,
written by a small script from `content/verbs-pt.js` so it always matches the game, with a ⚑ column. Questions to ask:
1. Is every sentence natural Brazilian Portuguese, and is the English right?
2. Is there exactly one right tile? (Especially v7: could the other verb also be said?)
3. The ⚑ items: *num hospital*, *assistir TV*, *partir o bolo*, *pra / para a praia*, *te* with *você*, *todo mundo
   gosta*, *eu e você* vs *você e eu*, *a gente falamos* counted wrong, *vimos* (vir), *o café está frio*.

## 7. How many sentences and recordings

| Unit | New sentences (about) | Why that many |
|---|---|---|
| v1 | 32 | 4 forms × ~8, spread over the 14 verbs |
| v2 | 40 | 8 forms × 5 |
| v3 | 36 | 12 forms × 3, with *a gente* in ~8 |
| v4–v6 | 144 | 48 forms × 3 (`recentKeys` keeps a form's sentences from repeating in a run) |
| v7 | 40 | 4 uses × 10 |
| v8 | 0 | reuses all of the above |
| **Total** | **~290** | |

Recordings (`tools/make_voice.py`, Azure Thalita HD): each gap question records the full sentence and its two halves
(spoken with a pause in Ouvir). First halves repeat a lot (*Eu*, *Nós*, *A gente*…), so about **290 full + ~300
second halves + ~120 first halves ≈ 700 new lines, ~20,000 characters**, well inside the free F0 tier. Recorded per
slice (so `test_voice.py` passes at every push).

## 8. The world

- `WORLDS` `w-verbos`: drop `soon` / `cefr`, list `v1`–`v8`. The level range becomes **A1–A2** (computed). Line:
  *eu falo, você come, ele vai · ser e estar* (unchanged).
- **Groups** (unit card line): *Regulares* (v1–v3), *Irregulares* (v4–v6), *Ser ou estar?* (v7), *Tudo junto* (v8).
- **Looks:** the eight existing planet pictures again, each with its own road colour (`LOOKS`), in a different order
  from world 1 so the picker card looks different. No new art.
- **Steps per unit:**
  - v1: Aprender 1 (*eu*, *você / ele / ela*) · Aprender 2 (*nós*, *vocês / eles / elas*) · Praticar · Ouvir · Revisar · Chefe
  - v2: Aprender 1 (-er) · Aprender 2 (-ir) · Praticar · Ouvir · Revisar · Chefe
  - v3: Aprender (*a gente* and two-person subjects) · Praticar · Ouvir · Revisar · Chefe
  - v4–v6: Aprender per pair of verbs (2 steps, 8 forms each) · Praticar · Ouvir · Revisar · Chefe
  - v7: Aprender 1 (ser: quem / jeito) · Aprender 2 (estar: humor / lugar) · Praticar · Ouvir · Revisar · Chefe
  - v8: Praticar · Ouvir · Revisar · Chefe (all verb forms; Chefe 12 questions, 4 tiles)
  Step ids `v1-aprender-1`, `v1-praticar`… (new; nothing renamed).
- **Carga side stations: none in V.** Carga is about nouns; verb units have no noun set of their own. N (nouns) may put
  themed stations beside verb units later (food beside v2 *comer / beber*).
- **Jogar:** section 2 (interleaved by level). Revisão de hoje counts verb forms like any grammar form.
- **Save:** no change. New form keys and step ids only; a v4 save stays byte-identical until a verb is played.

## 9. Thin slices

| Slice | What | Tests run while working |
|---|---|---|
| **V1 — generator + Verbos 1 (-ar)** | `content/verbs-pt.js` (VERBS, PERSONS, RULES, v1 ITEMS); `VFORMS`, `conj`, labels; `genVerb`, `verbWhy`, hints; `stepPool` same-world pools; unit v1 in `UNITS` (after c5), `w-verbos` live with one unit; dashboard Verbos block; `voice_lines.py`; record v1 | new `test_verbos.py`, `content`, `worlds`, `consistency`, `variety`, `trail`, `trail_more`, `upright_more`, `voice`, `smoke` |
| **V2 — -er / -ir + Quem faz?** | v2, v3 items and units; *a gente*, coordinated subjects; record | `verbos`, `content`, `variety`, `voice` |
| **V3 — irregulars** | v4, v5 (A1) and v6 (A2, after u8) with their notes; record | `verbos`, `content`, `worlds`, `variety`, `voice` |
| **V4 — ser ou estar + Tudo junto** | `se:` forms, v7 items (crew), v8, Chefe; record | `verbos`, `content`, `variety`, `upright_more`, `voice` |
| **V5 — close** | `docs/V_VERBOS_FRASES.md` for the friend, Ajuda text, CLAUDE.md, LEARNING_DESIGN.md, GAME_DESIGN.md, ROADMAP (V ✅, English Verbs world noted as a follow-up slice, next H4) | full suite once, in the background |

Each slice: its tests pass, a DEVELOPMENT_LOG entry, commit and push to `main`, and a note on what to try on the iPhone
(upright and sideways).

**`tests/test_verbos.py` (new):**
- Content: every item has one `{_}`, a known verb and person, its `subj` before the gap (pronoun subjects match the
  person); the computed answer and every tile are real present forms of that verb, all different; the answer is the
  only tile that fits the person (v7: the only tile with the right verb **and** person); ids unique; `en` present;
  no *tu* / *vós* forms anywhere; every form in a step has at least 3 sentences.
- Generator: thousands of `genVerb` questions per form are well formed (one right tile, 3 or 4 tiles, `full`
  matches the sentence with the answer, hint tiers as in section 5, Chefe: no hint).
- Memory: a right answer records on `vb:…` / `se:…` only; a hinted one doesn't count; a wrong tile is a language
  error with the confusion saved; u8 and the pt small-word steps never get a verb form (and the other way round);
  Revisar / Chefe pools stay in their world.
- Play: a v1 Aprender run by taps upright (iPhone 15) and sideways to the summary; Ouvir plays; Por quê? opens and
  names the person and rule.
- Save: a v4 save is unchanged after opening the Verbos world.

Tests that change: `test_worlds.py` (pt pin: Verbos live with its units, level range A1–A2), `test_content.py` (verb
units need `forms` and `title`), `test_variety.py` (a verb step: no form twice in a row, cap, each once; no verb twice
in a row), `test_consistency.py` (verb questions are word-tile gaps with "Complete a frase"), `test_upright_more.py`
(a Verbos step upright), `test_trail_more.py` (Jogar from u6 goes to Verbos 1), `smoke_test.py` (verb steps start).

## 10. Open questions (with a recommendation each)

1. **What a form is** → *Recommended:* regular = conjugation × person (12), irregular = verb × person (48), ser / estar
   = use (4). Alternative: every verb × person (~110 items; memory gets crowded with one skill counted many times).
2. **Jogar order across worlds** → *Recommended:* interleave by level (A1 verbs after u6, A2 verbs after u8), keeping
   the badge rule. Alternative: all verbs after u8 (the badge rule relaxed per world); Jogar would reach verbs only
   after the whole small-words world.
3. ***A gente*** → *Recommended:* from v3, on the *ele* form, the *nós* form a wrong tile. Alternative: its own memory
   item (`vb:…:agente`), more items for the same ending.
4. **Wrong-conjugation non-words as tiles** (*abremos*, *fazo*) → *Recommended:* no, real forms only. Alternative: in
   v3 / v8 only, as the real mistake learners make; it shows misspelt words on screen.
5. **Ser / estar memory** → *Recommended:* by use (`se:quem / jeito / humor / lugar`). Alternative: on the conjugated
   form (simpler, but mixes "which verb" with "which person").
6. **Carga stations in Verbos** → *Recommended:* none now; N may add noun stations beside verb units.
7. **Number of units** → *Recommended:* eight (small units, one new thing each). Alternative: six (v3 folded into v1–v2;
   v5 and v6 merged), fewer but bigger units.
8. **Explanations' language** → *Recommended:* English, like the rest of the pt course.

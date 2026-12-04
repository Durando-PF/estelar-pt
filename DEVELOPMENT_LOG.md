# DEVELOPMENT_LOG.md — completed work, known issues, decisions

Newest first.


## 2026-12-04 — Nave: Lia, Ken and Ayo turn their heads
The owner's head turnaround (../ship-plan/heads-lia-ken-ayo.webp: front, back, left, right per person) is read by `tools/crew_doll.py` (`TURNS`): each head sized like that person's front head, cut at one neck line, a little extra neck behind the collar, and a few more rows of the old body's neck cleared. Then Rafa, Mei, Omar and Zuri too (heads-ayo-rafa-mei.webp, heads-omar-zuri.webp; the later Ayo picture wins). Then Davi (heads-davi.webp): every head now has 4 views.
## 2026-12-04 — Nave: paper-doll crew you can change (ship save v3)
Owner's idea: one walking body for everyone, swappable heads; start with the commander and 2 crew; change name and head.
- `tools/crew_doll.py`: 2 suits (purple from Patrick's sheet, teal from the new Davi sheet) × 10 heads → art/ship/crew/<suit>-<head>.webp (12 walking frames each; the body's own head is taken off, the new one tucked under the collar). Patrick's and the "beto" head (from the new sheet) have 4 views; the 8 heads from the team picture show their front every way until the owner sends turnarounds (prompt in ../ship-plan/crew-walk-prompt.md; all heads in ../ship-plan/crew-heads.png).
- Crew: Patrick (commander), Davi, Lia. The chosen one's chip under the ship (✎) opens their page: name (12 letters), 10 heads, Pronto. Keyboard / controller / touch.
- Save v3 = v2 + `crew:{id:{name, head}}`; v1 / v2 carried over (copied first), tests for both.
- The single crew pictures and old commander sheet left art/ship (sources moved to ../ship-plan).
Next: more heads with 4 views as the owner sends them; unlocking more crew; equipment (suits).
## 2026-12-04 — Nave: Davi walks with real steps
The owner made a 12-pose walking sheet for Davi (prompt: ../ship-plan/crew-walk-prompt.md). `tools/crew_cutout.py --sheet davi <picture>` removes the white background, finds the 12 poses and puts them on one scale in art/ship/crew-davi.webp; Davi has `frames:12`. Only one-picture crew still bob (`.nv-man.one`). Next: sheets for Lia, Ken, Ayo, Rafa, Mei, Omar, Zuri.

## 2026-12-04 — Navegação: visited signals keep the muted look; the start is visited

Owner (on the phone): the first signal should already be green, and visited ones lost the grey look. Visited
signals now use the same grey filter as the others, tinted green (no full colour, same opacity), and the ship's
starting signal counts as visited. The unused `visited-green` SVG filter is gone. Test added.

## 2026-12-04 — Navegação: visited signals turn green

From the handoff patch `docs/handoffs/nave-map-visited.patch` (owner approved the push). A signal the ship has
jumped to is drawn green (`visited-green` filter) and its name says *local visitado*; the list of visited signals
lives in sessionStorage with the position (nothing saved). Saltar now ignores a signal out of range.
`test_nave.py`: a visited signal turns green and stays after a reload.

## 2026-12-04 — Nave stands on the lit pedestal

Owner: Nave's pedestal should be the one the Atirador had (the lit one). The lit pedestal only went under the game
Jogar starts, and the Atirador lost its pedestal in the artwork update, so Nave got the plain one. New place value
`pedestal:'lit'` (content/hub.js): always the lit pedestal; Nave uses it.

## 2026-12-04 — Home screen artwork: new card pictures, no emojis in card titles

From the handoff patch `docs/handoffs/hub-icons.patch` (owner approved the push). Atirador: a purple bullseye with a
cyan laser (`art/hub/target.webp`, new), no pedestal. Estelar Vida: the warp by itself, no pedestal. Nave: the rocket
on its launch pedestal. Estação: the Earth-like planet (`art/map/planet_earth.webp`, a little darker), still Em
breve. New place field `pedestal:false` (`js/hub.js` adds `.pl-floating`, no pedestal picture). Card titles no
longer start with the game's emoji (the icon stays in the Jogar label). Checks: smoke, hub, art, play_art pass;
inspector no errors. Not checked: a real iPhone.

## 2026-12-04 — Nave: Navegação, a sector map to jump around (test only)

From the handoff patch `docs/handoffs/nave-sector-release.patch` (owner approved it for live testing). The ship
screen's header has a **Navegação** button that opens `nave-sector.html` (keeps `?dev`): *Carta de navegação ·
Setor Aurora*, 18 signals (planets, stars, moons, ringed planets) on a nebula; signals within range are joined by
dotted routes, pick one and **Saltar** moves the ship there. The position lives only in sessionStorage (nothing
saved); **Voltar à nave** goes back. The patch file's accents were garbled; applied with the correct ones.
`test_nave.py`: the arrow keys now pass Navegação before the rooms (house → Navegação → rooms), plus a check of the
map (opens in test mode, 18 signals, Saltar waits for a signal in range, jumps, Voltar keeps `?dev`, no errors).
Not checked: a real iPhone. Note: the owner now wants Nave just for fun; this page's text is Portuguese.

## 2026-12-04 — Trail art: rank folds away upright, the unit's planet behind the trail

From the handoff patch `docs/handoffs/atirador-trail-art.patch` (owner approved the release). Phone upright: the
progress line shows the rank name as a button (+ / −) that opens the rank bar, XP and stars, so the unit and its next
stop stay in focus. The unit's planet shows faintly behind the top of the trail (`--trail-planet`, not on Carga side
stations). Open and done step pictures a little clearer, the current step's name cyan, a complete unit card without
the glow. English Revisar no longer draws the icon over its picture (same as pt). New `docs/ART_DIRECTION.md` (art
references and how to ask for art; its garbled *Vá para o túnel* fixed). Checks: `--changed` plus mobile, reward,
side, directions, worlds, dev: all pass; inspector no errors. Not checked: a real iPhone.

## 2026-12-04 — Tests: no full runs by accident

Owner: stop full test runs for simple cosmetic changes (they slowed the PC). `tests/run_all.py` with no choice now only
prints its help. New `--changed`: picks the tests for the files changed since origin/main (looks only: css, art,
docs, .md → just the smoke test; a js file → the tests named after it, else the quick set; content → test_content).
`--full` runs everything, only for big or risky changes and after telling the owner. Earlier today: 4 files at a
time at low priority. CLAUDE.md, AGENTS.md, README and PROJECT_INSTRUCTIONS updated.

## 2026-12-03 — Vida card: spinning warp

Owner: the man did not represent Estelar Vida well. Its hub card now shows Vida's warp (`art/hub/warp.webp`, cut from Vida's `art/intro/warp.webp`) turning slowly above the stand; new `spin` field in `content/hub.js`. It stays still with Gráficos: Leves, but spins whatever the reduced-motion setting, like Vida and Nave (the owner's Windows has animation effects off). `art/hub/vida.webp` removed (unused).
- Not checked: a real iPhone.

## 2026-12-04 — Nave: parked in the cargo bay, compact crew and one strip (only with ?dev)

Owner's brief: the ship stands centred on the berth of the owner's cargo-bay picture (`art/ship/bay.webp`, source `../ship-plan/cargo-bay-source.webp`). Slimmer header (Navegação on the right). Crew as small portraits (one row on computers, two on an upright iPhone, beside the ship on a phone on its side). One strip under the ship: chosen crew › picked room (*Later* when it can't be decorated yet) · Decorate. Room names show only for the picked room or keyboard focus, so they never cover the crew.
- Computers: the whole ship still fits the window; the bay's sides may be cut off. Not checked: a real iPhone.
- Owner's second brief, same day: the ship about 45% bigger on computers (the bay fills the play area, outer crates cropped, the ship still on the berth lines); smaller header (36 px buttons with a mouse, 44 px by touch); crew in one row of small portraits (sideways scroll on narrow screens, also on a phone on its side); the box under it is now one short line: *Escolha alguém da tripulação* / name + *Toque (Clique) em uma sala* / name › room *Later* · Decorate.

## 2026-12-04 — Nave: crew, you choose who moves (only with ?dev)

Owner: Nave is just for fun (no Portuguese; plan rewritten in `../ship-plan`: crew, travel map, FTL-like battles). Step 2: 4 crew (Leo, Bia, Kai, Nina). Bia, Kai and Nina are recoloured copies of the owner's character (`tools/crew_colors.py`) until there is real art. Nobody is chosen at first: tap a face in the crew list under the ship, or the person, then a room. Tapping a room alone only picks it (Decorate). Keys 1-4, controller LB / RB. People in one room stand apart; doors open for anyone walking. Nothing saved.
- Same day, owner's new crew picture: Leo (the original) is the commander (★); 8 crew from the picture replace the recoloured copies (`tools/crew_cutout.py`, source `../ship-plan/crew-team-source.webp`). They have one front picture each, so they bob instead of stepping. The crew list scrolls sideways on phones.
- Not checked: a real iPhone. Names are placeholders.

## 2026-12-04 — Welcome and the ship's gift (only with ?dev)

Owner: when the game starts, a simple overview of each game, then the awards for the free decorations. First hub visit (test mode, pt): *Bem-vindo à Estelar!* with one line per game (Atirador, Carga, Vida, Nave), Portuguese with English under it; *Continuar* → *Um presente para a sua nave!*: the 12 decorations pop in, *Ir para a nave* or *Depois*. Owner's choices: all 12 as a gift (later ones cost energy), Portuguese + English, once then a ? button on the hub. `js/welcome.js`; `content/nave.js` now also loads in index.html.
- Nothing is saved but "seen". Pops whatever the reduced-motion setting (as Nave).
- To do (owner): the ? button should later show only the games, not hand out the gift again; for now it repeats it, for testing.
- Owner, after trying it: less text (one short line per game, *Boas-vindas!*, *Um presente!*), a sound (chime, a rising pop per thing, a sparkle: `giftSound` in js/game/audio.js), the ✕ stays in the top corner (it scrolled off).
- Not checked: the Portuguese lines by a native speaker; a real iPhone.

## 2026-12-03 — Nave: drag things anywhere (only with ?dev)

Owner: drag and place, not set squares. The fixed spots are gone: drag a thing from the strip into the room and anywhere inside the walls, or tap it to add it; tap a placed thing to choose it, then *Take it away*. Same thing as often as you like, 24 a room; rugs lie under the rest. Keyboard / controller: Enter / A picks up, arrows / D-pad move, Enter / A puts down, Delete / X takes away. `js/nave-room.js`.
- Ship save v2 (x, y in % of the room). v1 is carried over to where its spots were and copied first; parts with no known spot stay under `old`.
- Not checked: a real iPhone.

## 2026-12-03 — Nave: crew member and doors (online, only with ?dev)

Owner: add their character, doors like FTL. Tap a room: the character walks there through the shortest doors. A door slides open for them and shuts behind; a tap holds it open. Decorate is now a button under the ship. Nothing new is saved. Art: `art/ship/crew.webp` (owner's picture, cut out).
- Moves whatever the device's reduced-motion setting, like Vida (the owner's Windows has animation effects off and saw no fade and no walk).
- Not built: closing a door against someone, air, the airlock's outside door. Not checked: a real iPhone.

## 2026-12-03 — Nave, slice 1 (online, only with ?dev, owner's yes)

Owner: the ship is its own area like Vida; tap a room to customize it; "Yes, build step 1". New page `nave.html`: the roof fades off by itself on opening (no button; owner's change), 3 rooms (garden, bedroom, free room), 12 free things drawn in code. Own save, carried by Exportar. Hub rows can have `dev:true`.
- Nothing in it teaches or pays. No energy yet.
- Not checked: a real iPhone; the card line *Entre na sua nave e decore.* (friend).

## 2026-12-03 — New ship picture (online, owner's yes)

Owner: replace the ship in all games with the new closed ship. Only pictures changed: `art/hub/rocket.webp` and `art/map/ship.webp` (same canvas sizes; source: `ship-plan/ship-outside.png`, turned nose up).
- Not changed: app icons, logo, the *foguete* word picture, enemy ships, the simple drawn ship used if a picture fails.

## 2026-12-03 — AG: *a gente* instead of *nós* (online, owner's yes)

Owner: too many lessons use *nós*; "Yes, build it". Plan: `docs/plans/AG_A_GENTE_PLAN.md`. Friend check: `docs/A_GENTE_FRASES.md`.
- Verbos: 65 *nós* sentences replaced, 3 new (*a gente vem*), new ids. The *nós* form is always a wrong tile with *a gente*.
- Memory: `vb:…:gente`, `pr:gente`, `pr:comgente`. The old `…:nos` / `pr:conosco` items stay in the save, unused. No version bump.
- De quem é? 7: *para a gente*, *com a gente*; *nós* is not a wrong tile (*para nós* is right too). Three sentences with
  *de* / *por* were rewritten (*da gente*, *pela gente* would join).
- Changed from the plan: *A gente é bem diferente* became *A gente é gente boa* (*está* could also be right).
- Six other sentences reworded (4 Coisas, 2 Atirador).
- Not checked: the Portuguese (friend).

## 2026-12-03 — CH: dictation directions per device (online, only with ?dev)

Owner: "better directions on how to change dictation voices depending on the platform". Ditar shows the language steps for
iPhone / iPad, Android, Mac or Windows the first time; after that a short tip with *Wrong language?* back to them. The
steps come from the makers' help pages; none was tried on a real device.

## 2026-12-03 — CH: weapon charging (first version, only with ?dev)

Owner: "Yes, build it". pt only, no save-format change (new memory items `say:<id>`). Plan: `docs/plans/CH_WEAPON_CHARGE_PLAN.md`.
- After questions 4, 6 and 8 of Verbos 1 Praticar / Revisar, the English of a sentence shot at least two questions ago:
  type, dictate (the device's own) or build the Portuguese. Right first try without Help: gold shot, +50 points.
- 20 sentences and 6 changed ones (`charge-pt.js`), checker right / known mistake / not understood.
- Changed from the plan: *ajuda eu* and *cada dia* are "not understood" until the friend answers. The 6 new sentences
  have no recording (device voice) until the friend has checked them.
- fit() ignores the phone keyboard while the player types in the charge box (it looked like a turn).
- Not tested: real iPhone keyboard, real dictation, real controller, the Portuguese.
- Found, not fixed: the ring of `boom` (render.js) has no vx / vy, so it becomes NaN and is never seen after one frame.

## 2026-12-03 — The black strip under the iPhone Home Screen app

Owner's report: 402x812 reported on a 402x874 screen, black below; the missing 62 px is the status bar. Likely cause (not
proven): iOS reports a height short by the status bar while drawing the page under it.
- `strippedHeight` / `fit` (screens.js): only in the installed iOS app (`navigator.standalone`), upright, full width, and
  when the missing height equals the top inset (±2 px), the stage uses `screen.height`; html / body get that height, and
  at least 34 px stay clear for the home bar. It switches itself off when iOS reports the right height. Safari tabs, sideways and desktop unchanged.
- `?perf` report: a `medidas` line (screen, client, visual viewport, 100vh / lvh / dvh, insets, stage height). If the
  strip is still black while `palco` equals the screen height, iOS is clipping the web view and this fix can't reach it.
- Tests: `test_ios_bugs.py` (nine faked phones), `test_perf.py`. Can only be proven on the owner's phone.

## 2026-12-03 — Fair questions: no wrong tile that is also right

Owner approved the fixes of the 2026-12-03 audit (`docs/audits/AUDIT_2026-12-03.md`, with the list for the friend). pt
only, no save-format change, no new sentence, id or recording.
- **isso / isto / aquilo:** offered against each other only with a `cue` in the sentence (3 with *aqui*); else wrong prepositions.
- **em / de / por / para:** each sentence lists its safe wrong tiles (`bad`); some Chefe questions now have 3 tiles.
- **Coisas:** new wrong nouns in 15 sentences. **Verbos 7:** *estão* in `v7-jeito-6` counts as right, memory unchanged (`also`).
- Por quê? no longer calls *aquilo* a distance mistake when the real mistake is the preposition.
- Unused code, setting and CSS removed; Coisas added to the world lists.
- **Tests:** fairness checks in `test_content.py`, `test_nouns.py`, `test_verbos.py`. Inspector: no errors, 9 warnings (old).
  Full suite: ALL PASS, first run (281 s).

## 2026-12-02 — PO: the De quem é? world (possessives and pronouns)

Owner: "Yes, build it" (all the plan's recommended answers). pt only, no save-format change (new step ids and memory items only).
- **Eight units** (`possess-pt.js`, `trail.js`): p1–p4 (A1) after Coisas 3, p5–p8 (A2) after Verbos 8. 242 sentences, 30
  memory items. The world is open; no Carga station here. Built in one slice instead of four (owner: fewer test runs).
- **One right tile per gap:** each sentence has a kind, and the kind decides the wrong tiles (`possWrong`). *Seu* is never
  a wrong tile when the owner is he / she. `genPoss`, Por quê? `possWhy`, dashboard rows (tag P).
- Changed from the plan's samples while writing: *avós* is never the thing (avô or avó: no one gender).
- **Friend check:** `docs/PO_DE_QUEM_FRASES.md` (`tools/make_possess_frases.py`), with ⚑ notes.
- **Recordings:** 560 new pt lines, 297 s, 0.53 s a line; 7,588 files, 56.8 MB.
- **Tests:** new `test_possess.py`; worlds, content, variety_more, voice_lines and the inspector know the new world.
- Inspector: no errors, 15 warnings (repeated lines shared by the sentence generators among them).
  Full suite (262 s): all passed except `test_worlds.py`, which used this world as its "em breve" example; test
  fixed and passing on its own. The suite was not run a second time (owner: fewer long test runs).

## 2026-12-02 — N3: Coisas 6–10 (nouns toward ~1,000, batch 3)

Owner's go-ahead: "go ahead". pt only, no save-format change. 368 → 468 nouns.
- **Coisas 6–10** (`nouns-pt.js`, `trail.js`): 100 nouns, 200 sentences, all A2, after Coisas 5. Sentimentos · Corpo e
  rotina · Acontecimentos · Informação · Sociedade. *paciente* and *presidente* are o / a nouns (meaning only).
- No painted station: the pictures don't exist yet.
- Two N2 sentences gave the gender away by another word (*Essa…*, *ótimo*): fixed, same ids (`n3-area-1`, `n5-servico-1`).
- `test_nouns.py`: the variety check (loosened too far in N2) now requires every sentence of a step to come up, and
  some as gender questions.
- Friend check: list regenerated (140 Carga words, 400 sentences), new ⚑ notes.
- Recordings: 642 new pt lines (6 old removed), 297 s, 0.46 s a line; 7,028 files, 51.8 MB.
- Inspector: no errors, 13 warnings (none from this slice). Full suite: ALL PASS, default 8 at a time, 252 s, first run.

## 2026-12-02 — Test browsers on the GPU (experiment: no change), and why the suite is slow

Owner: "Yes, queue it". The launch is unchanged.
- **Renderer today:** SwiftShader (software). `--use-angle=d3d11 --enable-gpu --ignore-gpu-blocklist` gives the Intel Arc;
  `channel="chromium"` plus `--force_high_performance_gpu` gives the RTX 3050.
- **Full suite, 8 at a time, normal load:** today 260 / 305 / 328 s (CPU 75–78 %), Intel 215 / 268 / 289 s (79–84 %),
  NVIDIA 425 s (CPU 85 %, GPU mean 19 %, max 59 %, video memory max 1,307 MiB; one run). Intel was ~14 % faster in each pair, but the same setup
  drifted by 26 % between runs. Not done: busy runs, and drawing time apart from waiting time (frame rates: 45–58 a second for all).
- **Decision:** keep today's launch. Intel's gain is smaller than the drift; NVIDIA is much slower.
- **Slow suite:** the code of 2026-12-01 (74cca04, 31 files) took 175 s on this machine now, ~50 s then: most of it is
  the machine, not the code. The voice list costs nothing measurable (page load 431–505 ms with, 443–566 ms without).
- **Tests:** `test_mobile_touch` failed in 3 of these 7 runs: the first tap also starts the sound, which on a busy machine
  passes the 600 ms a tap may take. The test starts it first (24 of 24 with 12 copies at once; most failed before).
  `test_objects` "shooting another bubble should be free" failed when a drifting target met the ship while the test was watching (question over): no hits while it watches, and the
  stream stands still for the shots.
- **Not changed (game):** the same could hit a real first tap on a very slow phone; `now()` there could be the event's time.

## 2026-12-02 — Simpler end screens: one screen per round (owner: "too overwhelming… more simplified")

Owner chose option B of the mockups ("Build option B"). Both courses, all results; nothing recorded changes.
- **One screen** (`#s-summary`, `endRun`): headline (*Muito bem! / Quase! / Chefe vencido! / Unidade completa! / Revisão
  feita! / Rodada completa!*), stars, +XP with its bar, two numbers (first-try answers, best combo), up to three missed
  words as tags, one big button `#sumgo` and the links Mapa / Ver detalhes. The same layout upright and sideways, no
  scrolling, solid background (the frozen question showed through).
- **The big button fits the result**: passed → Continuar (next step, B4's world rules); under 70 % → Tentar de novo (a
  lost boss used to highlight Próxima unidade); Revisar → Continuar (map); Prática livre → Jogar de novo. It presses the
  hidden `#next` / `#again` / `#totrail` (`dataset.for`) and takes the focus, also on touch (controller on the phone).
- **Ver detalhes**: points, answer time, rank, best stars, the missed words with meanings, Próximo, Repetir, Painel.
- **Unidade completa** is this same screen with the planet (the separate `#s-unitdone`, its summary banner
  `celebrateHTML` and `partyDone` are gone). A unit whose last step ends without a star no longer celebrates; the party comes with the
  run that leaves every step starred. The unit still counts as played exactly as before (no save change).
- Tests: `test_reward.py` (every result's button, focus, details, fit on five phone sizes + desktop in both courses), and
  the files that read the summary.
- Known, not fixed here: the owner's iPhone shows a black strip under every screen (the Home Screen app seems to report a
  height short by the status bar); needs the `?perf` report.

## 2026-12-02 — B3 (automatic Leves is session-only) and steadier tests

Owner: "Yes, fix first". No save-format change, no gameplay change.
- **B3:** `perfCheck` sets `fxAuto` (state.js) instead of saving Gráficos: Leves. `HQ()` is what the graphics use;
  `ST.quality` is only the player's choice. Choosing Gráficos ends the automatic switch. Configurações shows Leves while
  it is on; the `?perf` report says "leves automático". Off under `navigator.webdriver`, so a busy test machine can't
  change a test's graphics or settings (the test_trail flake).
- **Flaky checks, by cause:** a wait capped at 1–8 s of real time while the game slows with the frame rate (now 20 s,
  in-page waits 2,000 rounds); reading something a moment after it moved on (bullet, next order, bubble, probe list, toast:
  now read in the same task, toasts through `window.__toasts` in helpers); taps aimed at tiles / a map still gliding (wait
  until still); real-time windows in the game (400 ms Por quê?, 600 ms tap, 5 taps in 3 s, Sem som?: done in one task or
  fired by the test); the probe test assuming only its own frame was slow; a real network error from the web fonts'
  preconnect (ignored); and one that was chance, not load: n5-revisar expects ~69 gender questions, the limit was 60 (now
  measured against the sentences that can ask it). No retries added, no serial tier.
- **Runs (8 at a time, 22-thread PC):** normal runs during the work 300 s and 260 s, ALL PASS; final code, joined with f9ba1c2,
  249 s, ALL PASS. Busy runs (22 burner processes: 390, 447, 445, 468 s; 11: 349 s): never all clean; each found 1–4
  failures, all since fixed except the one below.
- **Still open:** `test_objects.py` failed 1 of 3 times under full load after its fix (reason not captured).
- **Not proven:** 3 clean runs in a row including a busy one. Stopped there (owner: these tasks take too long).
- **Open:** a normal full run took 50 s on 2026-12-01 and 260–300 s today. Cause not measured.
- Inspector: no errors, 12 warnings.

## 2026-12-02 — Estelar Vida (beta) on the hub

Owner: "Yes, add it now". A place with `url` in `content/hub.js` opens a separate game on its own page
(https://patrickcharlesflynn.com/estelar-vida/, repo `Durando-PF/estelar-vida`); `badge` shows a small label ("Beta").
pt hub only (Vida has no English course). Vida's title screen links back. No save change. Picture: `art/hub/vida.webp` (Seu Zé).

## 2026-12-02 — N2: Coisas 2–5, Carga 12–13 (nouns toward ~1,000, batch 2)

Owner's go-ahead: "Yes, start N2". pt only, no save-format change (new step ids and memory items only). 248 → 368 nouns.
- **Coisas 2–5** (`content/nouns-pt.js`, `trail.js`): 80 nouns, 160 sentences. Coisas 2 · Pessoas e família (pai, mãe,
  filho… pessoa, criança, senhor, senhora) and Coisas 3 · Lugares (lugar, cidade, país… viagem, estação, fila) are A1,
  before u7; Coisas 4 · Conversa (coisa, problema, ideia, verdade, pergunta, palavra…) and Coisas 5 · Trabalho e
  dinheiro (trabalho, emprego, conta, preço…) are A2, after Verbos 8. World groups: O tempo · Pessoas e lugares ·
  Conversa e trabalho. Family words that are Carga words (avô, homem, menino…) stay out. Coisas 5 has the first
  o / a nouns (chefe, colega, cliente, gerente): meaning questions only, and their wrong tiles may be any gender.
  New twin `num / numa`.
- **Carga 12 · Ferramentas e coisas de casa** (beside v6) and **Carga 13 · Aventuras** (beside v7), 20 words each,
  numbered in trail order (the plan had them the other way round). Unicode 13 emoji (🪚 🪣 🫖 🪡 🪤) are fine on the
  owner's Windows 11. Monsters and people drawn as people (anjo, princesa, bruxa, sereia, vampiro, zumbi) get `nocol`.
- **sapato** is 👞 now (was 👟, a trainer; frees 👟 for *tênis* later). Same key, so saves are untouched.
- **Credits** section in the README (FrequencyWords and UD, CC BY-SA 4.0).
- **Friend check:** `docs/N_SUBSTANTIVOS_FRASES.md` regenerated (140 Carga words, 200 sentences), with new ⚑ notes on
  *zumbi, ratoeira, lã, serrote* and ten sentences (*esposa / mulher*, *Peço desculpa(s)*, *chega no horário*…).
- **Recordings:** 1,118 new pt lines (Azure, `--jobs 4`): 445 s, 0.40 s a line, 30 answered 429 (90 s of back-off);
  6,392 files, 46.3 MB.
- Tests: `test_nouns.py` allows any gender for an o / a noun's wrong tiles, and the Revisar variety check now asks for
  every sentence of its 6-word pool (capped at 20) instead of a flat 20; `test_side.py` (c12, c13), `test_worlds.py`
  (Coisas = A1–A2, n1–n5). Inspector: no errors, 12 old warnings. Full suite: ALL PASS with `-j 4` (213 s); two
  default runs (8 at a time, ~175 s; cause not established then, see the later test fixes) each failed a different timing check (ios_bugs; upright +
  tap_words), all of which pass alone.

## 2026-12-02 — The inspector is tools/inspector.py (name clash fixed)

`tools/inspect.py` had the same name as Python's standard `inspect` module, so any script run from `tools/`
(`make_voice.py`, `make_verbos_frases.py`) crashed on import (found in N1). Renamed to `tools/inspector.py` (git mv),
its own sys.path workaround and the one in `make_nouns_frases.py` removed; CLAUDE.md, `tests/test_inspect.py` and the N
plan point to the new name (older audits and log entries keep the old name as history). Checked: `make_voice.py`,
`make_verbos_frases.py` and `make_nouns_frases.py` run without `-P` (nothing to record, both docs unchanged);
inspector no errors, 12 warnings; full suite ALL PASS (118 s). Run it as `python tools/inspector.py`.

## 2026-12-02 — N1: Carga 7–11 and the Coisas world (nouns toward ~1,000, batch 1)

Plan `docs/plans/N_NOUNS_PLAN.md`, approved by the owner 2026-12-02 (all recommended answers; PC is Windows 11, emoji up
to Unicode 13). Source: FrequencyWords `pt_br` 2018 (OpenSubtitles) for the ranking and UD Portuguese Bosque + GSD for
nouns / lemmas / gender, both CC BY-SA 4.0; the curated ranked list is `docs/plans/N_NOUNS_TOP1000.tsv` (CC BY-SA too).
In the top 1,000: 78 already Carga words, 76 with a clean emoji, 51 for the owner to paint, ~795 for sentences.
pt only (English gets its own slice, EN-N). No save-format change: new step ids, new memory items only.
- **Carga 7–11** (`objects-pt.js`, `trail.js`), 100 new words beside Verbos 1–5 (numbered in trail order; *O tempo e
  o céu* went to v5 for *faz frio* instead of u3 as first planned): 7 Escola e escritório (v1), 8 À mesa (v2), 9 Música
  e diversão (v3), 10 Na cidade (v4), 11 O tempo e o céu (v5). Same steps as Carga 2–6. Every emoji checked against
  the game's own (new content test: no two Carga words share a picture).
- **The Coisas world** (`content/nouns-pt.js`, loaded after verbs-pt.js): `NOUNS`, `TWINS` (o / a, no / na, todo / toda…),
  `ITEMS` (one sentence per item with `{_}` for the noun and `[w]` for its gender word, three hand-picked wrong nouns of
  the same gender). `grammar.js`: forms `sb:<noun>` (`kind:'noun'`, `NFORMS`, `twinOf`); `questions.js` `genNoun`:
  meaning (the noun is the gap: 3 tiles, 4 in the boss) or, about 1 in 3, gender (the bracketed word vs its twin,
  2 tiles); Aprender hint = the English / the noun with its article; `nounWhy` in `panel.js`. The shared tile row and
  "own unit's sentences" are now `wordTiles` / `ownUnit` (genVerb uses them too). World `w-coisas` after Verbos in the
  picker; **Coisas 1 · O tempo** (`n1`, A1, before u7 in UNITS so Jogar reaches it after the other A1 units): dia, vez,
  tempo, ano, noite, hora, semana, minuto, mês, manhã, tarde, momento, fim, segundo, começo, data, época, século,
  feriado, aniversário; 40 sentences. Memory: both kinds record on `sb:<noun>`; the log key tells them apart
  (`N:<id>` / `N:<id>:g`). The dashboard lists the nouns.
- **Friend check:** `docs/N_SUBSTANTIVOS_FRASES.md` (`tools/make_nouns_frases.py`): the 100 Carga words with article,
  English and picture, and the 40 sentences with every wrong tile and the gender question; ⚑ notes on *bala, pipa,
  limão, posto, barraca, videogame, frango, lixeira* and five sentences.
- **Recordings:** 1,753 new pt lines (Azure, `--jobs 4`): 631 s, 0.36 s a line, 17 answered 429 (68 s of back-off); 5,274 files, 37.8 MB.
- Tests: new `test_nouns.py` (content rules, generator, Por quê?, memory, pools, Jogar order, upright / sideways play,
  save untouched) and `test_variety_more.py` (N's bigger pools; split from `test_variety.py` to keep it short);
  `test_side.py` hosts, `test_worlds.py` (four world cards), `test_trail.py` (stations in every world), `test_content.py` (one picture per word; noun forms skipped like verbs), `voice_lines.py`
  (genNoun). `tools/inspect.py` reads nouns-pt.js (sentence ids, history).
- **Found on the way:** `tools/inspect.py` shadows Python's own `inspect` module for any script run from `tools/`
  (make_voice.py and make_verbos_frases.py crash on import since the inspector landed). Workaround: `python -P
  tools/make_voice.py …`; make_nouns_frases.py drops `tools/` from its path. Proper fix (rename to `tools/inspector.py`,
  update CLAUDE.md / tests): done right after N1 (entry above).
- Inspector: no errors, 12 warnings (unchanged; the two repeated lines genNoun first added are now `wordTiles` / `ownUnit`).
  Full suite: one failure first (`test_trail.py` walked only the first world for side stations; it now walks every
  world), then ALL PASS (36 files, 100 s).
- **Owner to try on the iPhone:** Atirador → Mundos → **Coisas** → Coisas 1 (upright): Aprender 1 shows *= week* style
  hints; Praticar mixes "which word" and "o or a / na or no"; tap Por quê? once of each. Then Verbos → Verbos 2 → the
  **Carga 8 · À mesa** station beside it (sideways): the new pictures, and *Atire na garrafa vermelha!*-style orders.

## 2026-12-02 — B4: the end screen's "Próxima unidade" stays in its world

Owner's decision on AUDIT_2026-12-02 B4: "Same world". No save change; Jogar unchanged (it still crosses worlds).
- Before: the summary's Próximo and the Unidade completa line followed the units' overall order, which interleaves the
  worlds: finishing Unidade 6 offered Verbos 1, finishing Verbos 5 offered Unidade 7, while the trail's ‹ › stayed in
  the world.
- Now (`trail.js` `runUnits` / `nextStepOf`, used by `endRun` and `unitPartyHTML`): the next step in the run's world,
  in world order (Unidade 6 → Unidade 7, Verbos 5 → Verbos 6). At a world's last step the button is **Mundos ▸** and
  opens the world picker (the trail's own Próxima still offers the next world card there, as before).
- **Carga side stations:** a station is a stop beside one grammar unit, so Próximo walks only the station's own steps;
  after its last one the button is **Voltar: Unidade N ▸**, which shows that unit on the trail (station closed). It never
  jumps to another station: that one sits beside another unit, maybe in another world.
- English course: "Worlds ▸" / "Back: … ▸" (`content/en.js`).
- Found on the way: the page's global click router treats any `data-go` attribute as a screen name, so the button keeps
  its target in `data-end`.
- Test: `test_worlds.py` (the walk for u4 / u6 / v5 / u8 / v8 / a station, the real end screen via dev `devRun`: next unit
  named, Mundos opens the picker, Voltar shows the unit, Unidade completa names the same unit; en).
- Inspector: no errors (12 warnings, unchanged). Full suite (111 s, machine busy): ALL PASS except `test_trail.py`
  "a step changed the saved settings" (a check before anything this slice touches; passed alone). Likely audit B3:
  under load `perfCheck` switches Gráficos to Leves and saves it. Worth fixing with B3.
- Owner to check on the iPhone: finish a unit's Chefe in Palavras pequenas (e.g. Unidade 6): the end screen offers
  Unidade 7; at the last unit of a world it offers Mundos; after a Carga station's last step, Voltar returns to its unit.

## 2026-12-02 — Audit fixes A1, A2, A3, B1, B2 (AUDIT_2026-12-02)

Owner approved ("Yes, fix them"). No save-format change, no gameplay change.
- **A1 Apagar progresso keeps a copy** (`screens.js`): `…_backup_beforereset_<ms>` first; when the copy can't be
  written (storage full) nothing is reset and a toast says to export first.
- **A2 backups pruned; import needs its copy** (`save.js` `backup()`): before writing a copy, older copies with the same
  label are removed so the newest 2 per label stay (each is a whole save; Safari gives ~5 MB). Import (`#im-go`) stops
  with the same toast when its copy of the current progress can't be written.
- **A3 a refused save is never overwritten** (`save.js` `load()` → `readonly`, `learner.js` `save()`): an unreadable save,
  one from a newer version, or one whose upgrade failed stays exactly as stored. The session plays on a fresh profile
  and saves nothing (one toast: "Progresso não salvo: o progresso guardado … fica intacto"). Import, or Apagar progresso
  (which keeps the stored save as its copy), ends it. Matters from the next format bump: an old cached copy of the game
  opening a newer save.
- **B1 Ouvir with recordings** (`state.js` `hasVoice`): an Ouvir step stays listening-only when the recordings are on,
  even with no device voice (a phone without a pt-BR system voice, or an iPhone right after launch).
- **B2 device voice unlocked on iOS** (`state.js` run start, `audio.js` `TTS.recSpoke`): when the run's first line plays
  from a recording, the tap also primes the device voice (one silent utterance), so a later fallback to it (a missing
  or failed recording) can speak.
- New toasts are help text, so the English course keeps them in Portuguese (`content/en.js` `uiKeep`).
- Tests: `test_save.py` (newer and unreadable saves survive a session's saves, notice once, reset keeps the stored save;
  reset keeps a copy and refuses without one; newest 2 backups per label; import refuses without a copy),
  `test_trail.py` (Ouvir with recordings and no device voice; no voice at all still shows the text), `test_listen.py`
  (a recorded first line primes the device voice once). Each new check was seen failing with its fix undone.
  `test_save.py` now ~24 s (TIMES updated). The inspector caught a slip on the way (a comment that hid
  `updRotate();showHint();`), fixed before any test ran.
- Full suite: ALL PASS (105 s).
- Owner to check on the iPhone: nothing should look different. Optional: play one Ouvir step, and Painel → Exportar
  still works. The new protections only show when something goes wrong.

## 2026-12-02 — Codebase inspector + code audit

Owner asked for "a codebase inspector that checks for redundancies, issues and best practices". No game code changed.
- **`tools/inspect.py`** (dev tool, Python standard library; Node used when present): one command, ~1 s, prints
  ERRORS (block a push) and WARNINGS (worth a look); `-v` all items, `--json`. Reads the scripts index.html loads with a
  small tokenizer: names unused or defined twice across the shared-scope `js/game/*.js` (and inside each IIFE file),
  duplicate object keys, unused settings, repeated code / CSS blocks, CSS no markup names, art and recordings nothing
  names, missing files, voice entries without an mp3, `'use strict'`, `console.log` / `eval`, innerHTML without `esc`,
  listeners added inside functions and never removed, long functions, TODOs, CLAUDE.md's file map; with Node, the
  content's step / sentence ids against 21 old versions from git (none ever removed or reused) and Carga station hosts.
- **`tests/test_inspect.py`**: runs it, fails on ERRORS only (no browser). CLAUDE.md: file map, test list, and Testing
  step 5 (run it after removing or renaming things and at the end of every milestone).
- **Audit `docs/audits/AUDIT_2026-12-02.md`**: inspector today: no errors, 12 warnings. Must fix: Apagar progresso keeps
  no copy (A1); backups never pruned and an import overwrites even when its backup failed (A2); a refused (newer /
  unreadable) save gets overwritten by the next answer (A3, before the next format bump). Should fix: Ouvir dropped when
  the phone has no system voice although lines are recorded (B1); device-voice fallback never unlocked on iOS (B2); Low
  Power Mode may switch to Leves for good (B3); the summary's "Próxima unidade" jumps worlds (B4); save cost with a full
  log (B5); export counted before it happened (B6); per-frame text measuring (B7). Plus dead code / CSS (C1) and smaller
  items. Fixes wait for the owner's OK.
- Full suite: ALL PASS except the timing-sensitive `test_perf.py` ("Zerar should clear the list"; passed alone; untouched). `test_inspect.py` passes.
## 2026-12-02 — H4: streamline (Configurações and Prática livre)

Owner approved the proposal in chat the same day.
- **Configurações up front:** Curso, Modo de prática, Voz (+ Testar), Velocidade da fala, Efeitos sonoros, Música, then
  **Exportar / Importar progresso** (also still in Painel) and **Como jogar**. Before, Como jogar was reachable only from
  Prática livre, so the English course had no way to it at all.
- **"Mais opções ▾"** (one button, `aria-expanded`; opening focuses its first setting; closed again every time Configurações
  opens, never saved): Ler a frase completa depois, Próxima pergunta, Velocidade do jogo, Pressão de tempo, Controle por
  toque (touch screens only, now labelled "Carga e celular deitado": upright Atirador is tap only), Gráficos.
- **Hidden** (class `devset`, shown with `?dev`): Perguntas por rodada (only Prática livre runs use it; trail steps set
  their own length); its saved value is kept and still used.
- **Prática livre:** Escolher estruturas and Treinar pontos fracos (+ Voltar); Jogar campanha and Escolher nível hidden
  (`?dev` shows them); Configurações / Como jogar / backup buttons and the old aqui / aí / lá zones legend left the screen
  (one contractions line stays). Still in Painel ("Estruturas, pontos fracos"); the summary's Prática livre button only
  after a Prática livre run, and its "Nível de campanha" line only after a campaign / level run.
- Como jogar: "Two kinds of mission" now says what the games ask today (Atirador: tap or shoot the word; Carga: Pegue =
  fly into it, Atire / Destrua = shoot it); backups "(Configurações or Painel)". Same in the English course's Portuguese help.
- No save change; no setting changes value; campaign level, form stats and the dashboard untouched.
- Tests: new `test_settings.py` (up front / Mais opções / hidden, mouse, keyboard Enter / Space / Tab / Esc, controller
  D-pad / A / B, iPhone upright and sideways fit, saved values survive and the hidden one still sets a run's length,
  Prática livre and the summary button, a campaign player's stats, `?dev`, en). `test_mobile.py` starts its free run with
  Treinar pontos fracos (campaign is hidden); `test_trail_more.py` exports and imports from Configurações;
  `test_directions.py` knows the new Prática livre texts.
- Full suite: ALL PASS except the timing-sensitive `test_perf.py` ("Zerar should clear the list"; passed alone; untouched).
- Owner to check on the iPhone: ⚙ on the hub: the six settings, Exportar / Importar, Como jogar; tap Mais opções (and
  Menos opções) upright and sideways; your settings are as you left them. Painel → Prática livre shows two options.

## 2026-12-02 — V5: the Verbos world is done

- **For the Brazilian friend:** `docs/V_VERBOS_FRASES.md`, all 302 Verbos sentences by unit (gap sentence, answer,
  the Chefe's four tiles, English, memory item, a ⚑ column with our specific questions: *num*, *assistir TV*, *partir o
  bolo*, *para / pra*, *te* with *você*, *todo mundo*, *eu e você*, *a gente*, *vimos*, the ser / estar sentences that
  might allow both). Written from the real game by the new dev tool `tools/make_verbos_frases.py`; run it again after
  changing sentences.
- Como jogar: worlds line now says Palavras pequenas and Verbos are open, with one line on how Verbos works (the
  English course replaces this block with its own text, unchanged).
- Docs: ROADMAP (V ✅; follow-up slice: the English course's *Verbs* world grows with its own content; next H4),
  LEARNING_DESIGN (coverage rows ✅, ladder notes), GAME_DESIGN, CLAUDE.md.
- V in numbers: 8 units (A1–A2), 302 sentences, 63 memory items (12 regular, 47 irregular, 4 ser / estar uses), ~650
  recordings. No save-format change.
- Full suite: ALL PASS (V4 + V5 together; an earlier run had only the timing-sensitive `test_perf.py` fail).

## 2026-12-02 — V4: Verbos 7 (Ser ou estar?) and Verbos 8 (Tudo junto)

- **Verbos 7 · Ser ou estar? · a tripulação** (A2): 40 sentences about the ship's crew (capitã Lia, Rui the pilot, Bia
  the mechanic, Téo the cook): *A Bia **é** mecânica* · *Hoje o Rui **está** cansado*. The question is **which verb**:
  the tiles are the other verb in the same person (*é* / *está*), plus the right verb and the other verb in another
  person (the Chefe's fourth tile). Memory items by use (`USES` in verbs-pt.js): `se:quem` (who / what someone is),
  `se:jeito` (what they are like), `se:humor` (how they are right now), `se:lugar` (where). A slip goes to the use, never to
  the conjugated form (*está* isn't forgotten when the player picked the wrong verb).
- Hints: tier 0 the cue (*agora → estar*, *quem é → ser*), tier 1 "ser = o que é · estar = como / onde está agora",
  then none. Por quê?: which use this is → which verb, what the other verb would mean, the right verb's four forms,
  and what each other tile is (*é* is ser, and it goes with você / ele / ela).
- **Verbos 8 · Tudo junto** (A2): every verb form of the world (63), Praticar · Ouvir · Revisar · Chefe (12, 4 tiles).
- Units after Verbos 6 (after Unidade 8); groups *Ser ou estar?* and *Tudo junto*; planets mars / pink. The Verbos
  world is complete: v1–v8, A1–A2.
- Tests: `test_verbos.py` checks each ser / estar sentence's use matches its verb and that the other verb's same-person
  form is always a tile; `test_variety.py` adds Verbos 7 Praticar and Verbos 8 Chefe; `test_worlds.py` pin (eight units).
- Recordings: 93 new lines in 72 s (0.78 s a line, 4 jobs; 12 answered 429, the shared back-off waited 36 s).
- Full suite: see V5.
- Owner to check on the iPhone: Verbos 7 Aprender 2 (*Hoje o Rui ___ cansado* → está), then pick *é* once and read
  Por quê?; play Verbos 8 Chefe.

## 2026-12-02 — V3: Verbos 4–6 (irregular verbs)

- **12 irregular verbs** in `content/verbs-pt.js`, each with its four forms and an English note for Por quê? (what is
  irregular, what stays regular, e.g. *fazer*: faço, ele faz without -e, then fazemos / fazem): ser, estar, ter, ir ·
  fazer, poder, querer, dizer · vir, ver, dar, saber. 141 new sentences, pronoun subjects, 3 per verb form.
- Units: **Verbos 4** *Ser, estar, ter, ir* (A1) and **Verbos 5** *Fazer, poder, querer, dizer* (A1) after Verbos 3,
  before Unidade 7; **Verbos 6** *Vir, ver, dar, saber* (A2) after Unidade 8 (badges never go down). Steps: Aprender 1
  and 2 (two verbs each), Praticar, Ouvir, Revisar, Chefe. Group *Irregulares*; planets moon / purple ringed / earth.
  *Nós vimos* (vir) is not asked: it is also the past of *ver*, and people say *a gente vem*; it still shows as a tile.
- Memory items `vb:<verb>:<person>`. **Fix before it shipped:** the verb *ir* would have shared `vb:ir:<person>` with
  the regular -ir group; it is `vb:verbo-ir:<person>`, and `test_verbos.py` now checks every sentence's form belongs
  to its own verb or group.
- Por quê? for an irregular verb: "The rule: *ser* is irregular: learn its forms by heart", then the verb's note.
- Tests: `test_verbos.py` covers the new steps (a verb repeating in a row is only counted where the form allows another
  verb; the right / wrong answer checks count this answer only); `test_worlds.py` pin (six units, A1–A2).
- Recordings: 278 new lines with the new parallel tool (4 jobs): 231 s = **0.83 s a line** (V2: 2.99); 289 requests,
  11 answered 429 (the shared back-off waited 54 s in all), effect + MP3 0.05 s a line.
- Full suite: ALL PASS except the timing-sensitive `test_perf.py` (passed alone).
- Owner to check on the iPhone: Verbos 4 Aprender 1 (*Eu ___ de Curitiba* → sou; *Eu ___ em casa agora* → estou) and
  Verbos 5 Praticar; open Por quê? after picking *faz* for *Eu ___ o almoço*.

## 2026-12-02 — Faster recording: make_voice.py sends Azure requests in parallel

- **Measured first** (V2 batch, old tool): 195 lines in 579 s = **2.99 s a line**, no 429 and no retry waits. Each
  Azure HD request takes ~3 s (2.5–3.5); the `ia` effect + MP3 encoding take 0.39 s a line. So the time was Azure
  making the audio, one line at a time, not the free F0 tier's rate limit.
- Bursts on the owner's F0 resource: 40 requests 4 at a time in 34 s (**0.85 s a line**), 80 requests 8 at a time in
  34 s (**0.43 s a line**), ~140 a minute, every answer 200, no 429. The F0 limit is not the ceiling at these speeds.
- `tools/make_voice.py`: `--jobs N` (default 4) records N lines at once in a worker pool. Each worker requests,
  applies the effect, encodes and writes its own line. `--rate R` caps requests a minute (default no cap). A 429 or a
  brief server error pauses **every** worker together (Retry-After, else 2, 4, 8 … s). The run ends with where the
  time went: s a line, requests and their average time, 429s, back-off seconds, effect + MP3. Kokoro / Piper still
  run one at a time.
- Same files: the effect + MP3 code is unchanged (same bytes for the same audio, checked). Lines that already have a
  recording are still skipped, so existing files never change. Azure's HD voice itself returns slightly different
  audio each time it's asked for the same line, so a line re-recorded with `--force` was never byte-identical, before
  or now.
- Before → after: 2.99 → ~0.85 s a line with the default 4 jobs (~3.5x); `--jobs 8` ~0.43 in a burst. The first real
  run (V3, 278 lines) came in at 0.83 s a line, with 11 429 answers absorbed by the shared back-off (see V3).
- Owner's Azure resource unchanged.

## 2026-12-02 — V2: Verbos 2 (-er / -ir) and Verbos 3 (Quem faz?)

- **Verbos 2 · Verbos em -er e -ir** (A1): comer, beber, viver, aprender, escrever, correr, vender · abrir, assistir,
  decidir, dividir, discutir, partir; 45 sentences, pronoun subjects. Forms `vb:er:<person>`, `vb:ir:<person>` (nós:
  -emos / -imos). Steps: Aprender 1 (-er), Aprender 2 (-ir), Praticar, Ouvir, Revisar, Chefe.
- **Verbos 3 · Quem faz?** (A1): the same 12 regular forms, 43 new sentences whose subject must be read: names and nouns
  (*a professora*, *meu cachorro*, *as lojas*), *todo mundo*, two people (*a Ana e eu* → nós, *você e o Pedro* →
  vocês), a time phrase first (*No sábado, eu…*) and **a gente** (6 sentences: the ele form, with the nós form always
  among the tiles; Por quê? explains it). A step prefers its own unit's sentences, so Verbos 3 asks its own subjects.
- Verb notes in Por quê? for *assistir* (assistir TV in speech, assistir à TV in careful writing) and *partir*.
- Units v2, v3 after v1 (A1, before u7); group *Regulares*; planets ice / green ringed.
- Tests: `test_verbos.py` checks every Verbos step (all units) and the *a gente* explanation; `test_worlds.py` pin.
- Recordings: 195 new lines (Azure Thalita HD), 579 s with the old one-at-a-time tool (2.99 s a line).
- Full suite: ALL PASS except the timing-sensitive `test_perf.py` (passed alone).
- Owner to check on the iPhone: Verbos 2 Aprender 2 (*Nós ___ o bolo agora* → partimos) and Verbos 3 Praticar
  (*A gente ___ português em casa* → fala; open Por quê? after picking *falamos*).

## 2026-12-02 — V1: the Verbos world opens with Verbos 1 (-ar)

Plan `docs/plans/V_VERBOS_PLAN.md`, approved by the owner 2026-12-02 with every recommended answer (memory items:
regular = conjugation × person, irregular = verb × person, ser / estar = use; A1 verb units after u6 and A2 ones after
u8; *a gente* on the ele form; real forms only as tiles; no Carga stations in Verbos; eight units; English Por quê?).
- **Content** `content/verbs-pt.js` (new, loaded after shooter-pt.js): persons, the -ar / -er / -ir endings, verbs
  (irregular ones list their four forms) and gap sentences (`ITEMS`: verb, person, sentence, English; the answer and
  the tiles are computed). Verbos 1: 14 -ar verbs, 36 sentences, pronoun subjects.
- **Engine:** `grammar.js` builds the verb forms (`VFORMS`: `vb:ar:eu`…, labels like "-ar · eu → -o"), `conj(v,p)`;
  `ALLFORMS` stays the 43 small words (u8, campaign, Prática livre unchanged). `questions.js` `genVerb`: the subject
  decides the form, tiles = the same verb's other persons (the likeliest slip first: eu → the ele form), a step prefers
  its unit's own sentences and never repeats the last verb when it can. Hint: tier 0 "eu → -o" (hinted), tier 1 the
  endings, then nothing. `panel.js` `verbWhy`: who the subject is, the ending rule, the four forms, what each other tile
  goes with, a line on *tu*. The right-answer line says "Falo · eu → -o (falo)".
- **Trail:** unit v1 *Verbos 1 · Verbos em -ar* (A1) after Carga 5, before u7 (badges still never go down; Jogar reaches
  it after Unidade 6). Steps: Aprender 1 (eu, você / ele / ela), Aprender 2 (nós, vocês / eles / elas), Praticar,
  Ouvir, Revisar, Chefe. `w-verbos` is live (group *Regulares*); De quem é? stays "em breve". Revisar / Chefe pools
  now take earlier units **of the same world** (a verb Chefe never pulls *nessa*, u8 never pulls *falo*). Road shapes
  count within the world, so world 1's roads don't change.
- **Dashboard:** verb forms listed after the small words (tag V); Dominadas shows labels.
- **Tests:** new `test_verbos.py` (every sentence: one gap, subject before it and matching the person, four different
  real forms, one right tile; generator, hints, Chefe 4 tiles, no verb twice in a row; memory on the verb form only,
  confusions; pools stay in their world; a step by taps upright and sideways; save untouched). Changed for a live
  Verbos world: `test_worlds.py`, `test_trail.py`, `test_hub.py`, `test_content.py` (43 small-word forms; verb forms
  checked in test_verbos), `test_variety.py` (Verbos steps), `tests/voice_lines.py` (genVerb).
- Recordings: 81 new lines recorded with `tools/make_voice.py` (Azure Thalita HD).
- Full suite: ALL PASS except `test_perf.py` once under load (timing-sensitive; passed alone).
- No save-format change (new form keys and step ids only).
- Owner to check on the iPhone: Atirador → Verbos (now open) → Verbos 1 → Aprender 1, upright and sideways: tap the
  right form (*Eu ___ português em casa* → falo), open Por quê? after a miss; play Ouvir once.

## 2026-12-02 — Fix: the run label beside the question panel is no longer cut off

- Sideways and on desktop, the run label under PERGUNTA ("Atirador · Unidade 1 · Aprender") was wider than the space
  right of the 800-wide question panel, so the panel covered its start ("ador · Unidade 1…"). Seen in a screenshot for
  the website's game page. `#mlab` is now at most 205 px wide at 13 px and wraps only after a " · " (panel.js joins
  the parts with no-break spaces), so it fits on two lines. Upright touch still hides it.
- `test_hub.py` reads the label with no-break spaces turned back into spaces.
- Full suite: four timing-sensitive files (listen, upright, perf, replay) and once `test_directions.py` failed under
  heavy load from another app; each passed when run alone.

## 2026-12-01 — Fix: upright menu screens clear the iPhone status bar

- Owner (iPhone, home-screen app, upright): the top buttons of the world picker (◂, ⚙) did not respond. The app runs
  under iOS's translucent status bar (`viewport-fit=cover`), and taps in that strip go to iOS. Only the play HUD used
  `--sat` / `--sab`; now every upright menu screen pads its top and bottom by them too (`.portrait .screen`). This
  fixes the hub, trail, worlds and the other menus alike. Landscape is unchanged.
- `test_worlds.py` §8: with a simulated status bar, the picker's and trail's top buttons sit below it and are the
  element under a tap. The check fails without the fix.

## 2026-12-01 — W3: W done (help, docs)

- **Help** (Ajuda, both courses): the Atirador's units live in worlds, one kind of grammar each, A1 → B1 inside.
- Docs: CLAUDE.md (today, trail.js row, TRAIL and LAYOUT / SCREENS code map, `test_worlds.py`), GAME_DESIGN.md (grammar
  worlds replace the free-planet map idea), LEARNING_DESIGN.md / LEARNING_DESIGN_EN.md (the worlds), ROADMAP (W ✅ →
  V 🔜), plan status done.
- `test_worlds.py`: the "Continuar" check accepts either unit when two steps finish in the same millisecond (found in
  the full suite). `test_perf.py` failed once under the full suite's load and passed alone and in the next full run
  (timing-sensitive; not touched by W).
- Full suite: ALL PASS.

## 2026-12-01 — W2: the world picker

- **New screen `#s-worlds`** (screens.js `renderWorlds`, plan option A): the hub's Atirador opens it. One card per
  world: its units' planets circling the first one (`worldPic`, art we already have; a future world: a dim vector
  planet), name, example words, level range, stars of its grammar units and their Carga stations (`worldStats`),
  units / cargas, progress bar, ✓ when every step is played. The world of the recommended step has the ship, a cyan
  glow, a gentle pulse (off in Leves and reduced motion) and "▸ Continuar: Unidade 2 · Praticar"; focus starts there.
  "Em breve" worlds are dimmed and only say so. Side by side in landscape / desktop, stacked upright (fits an iPhone SE).
- A card opens its world's unit screen on the recommended unit, else the last one played there, else the first
  (`openWorld`). The trail's ◂ (and Esc / B) now go to the picker (`#homebtn` data-back `worlds`, label Mundos); the
  picker's ◂ goes to the hub. Inside a Carga station ◂ still goes back to its unit first. Runs still return to their
  unit screen; the hub's Jogar is unchanged.
- Keyboard ↑ ↓ ← → / Enter, D-pad / A / B, touch: through the existing `menuNav` (`s-worlds` added to input.js).
- English: the picker's texts translated (`content/en.js`), header SHOOTER.
- Tests: `test_worlds.py` grows the picker (pt and en, keyboard, controller, iPhone 15 / SE upright and sideways, Leves,
  a run returns to its unit). Changed for the extra step: `test_hub.py`, `test_trail.py`, `test_side.py`, `test_mobile.py`,
  `test_dev.py`, `test_objects.py`, `test_reward.py`, `test_trail_more.py` (Atirador → the current world's card);
  `test_directions.py` tours the picker in English.
- No save-format change.
- Owner to check on the iPhone: tap Atirador → the picker (Palavras pequenas glowing with your ship, Verbos and De quem
  é? dimmed); tap Verbos → "em breve"; tap Palavras pequenas → your unit; ◂ → the picker; ◂ → the hub. Upright and sideways.

## 2026-12-01 — W1: grammar worlds inside the Atirador trail

Plan `docs/plans/W_GRAMMAR_WORLDS_PLAN.md`, approved by the owner 2026-12-01 with every recommended answer (the picker
always opens from the hub; three English worlds; future worlds "em breve"; Palavras pequenas stays one world with
groups; unit titles kept; picker option A, world cards).
- **Data:** `SECTORS` (unused since H2) replaced by `WORLDS` in `content/trail.js` and `trail-en.js`. pt: *Palavras
  pequenas* (u1–u8; groups Esse · este · aquele / No · na · do · da / Por · para · pelo / Tudo junto), *Verbos* and
  *De quem é?* "em breve". en: *Little words* (en-u1–u4), *Whose is it?* (en-u5), *Verbs* (en-u6). Carga units aren't
  listed: a side station belongs to its host's world.
- `js/game/trail.js`: `WORLDS` (unit objects, level range from the units' badges), `unit.world`, `unit.group`, `worldOf`.
- **Unit screen** (screens.js): the header names the world (`🎯 PALAVRAS PEQUENAS`, smaller upright when long), the
  unit card shows the group (`ESSE · ESTE · AQUELE`), ‹ › / ← → / LB RB / swipe and the `3 / 8` count stay in the
  world (`trailUnits`), and a world's last unit offers the next world that has units (`PRÓXIMO MUNDO`, `nextWorld`,
  `openWorld`). Jogar, Revisar and the dashboard are unchanged; Jogar goes on into the next world.
- Tests: new `tests/test_worlds.py` (worlds in both courses, header / group / count, arrows stop at a world's ends, the
  next-world card, Jogar across worlds, save untouched); `test_content.py` checks the `WORLDS` rules for both courses
  instead of `SECTORS`; `test_hub.py` (the header names the world).
- No save-format change; no step id changed.
- Owner to check on the iPhone: the Atirador header says PALAVRAS PEQUENAS, the unit card shows the group above
  UNIDADE N, ‹ › still walk u1–u8. (In English: the last unit of Little words offers "NEXT WORLD · Whose is it?".)

## 2026-12-01 — New order: the Atirador gets deeper first (W → V → H4 → N → PO → C1); iPhone confirmations

**Owner decisions (hub chat, 2026-12-01)**, recorded in ROADMAP.md → Order:
1. Improve the first game before adding more games: C1 (Estação) moves after the Atirador work; "new learning games
   before polish" is paused while the Atirador gets deeper.
2. Worlds are split by kind of grammar, not by level; each world runs A1 → A2 → B1 inside, with level badges (W).
3. Art: keep emoji; paint only where an emoji is missing, misleading or looks very different across devices.
4. About 1,000 common nouns eventually (N): picturable ones as themed Carga stations through the worlds, the rest in
   the Atirador with sentences; an openly licensed frequency list.
5. H4 (streamline) yes; `?dev` now covers the testing shortcuts.

New order: **W (grammar worlds + world picker) → V (Verbos) → H4 → N (nouns) → PO (De quem é) → C1** and after.
S is split between V and PO.

**Confirmed by the owner on the iPhone (2026-12-01):** tap to answer; the upright Atirador; Carga beside the trail;
Carga 4–6; the variety fix (no word twice in a row, all words in a round); no English before the answer in Carga;
music when the phone locks; the Por quê? guard (one box, nothing reopens it).

## 2026-12-01 — Carga play-test fixes: no English before the answer, variety in a round

From the owner's iPhone play-test of Carga 1.
- **English before the answer.** "Busque o relógio!" showed "(watch)" under it in Aprender. Commit `60da93b` kept the
  English in Aprender on purpose; the owner doesn't want it. New rule: no meaning before the answer in any Carga
  step, both courses (`genObj`: `hint` is always null). The picture is the help; the meaning shows in the feedback
  after the answer, as before. Aprender answers still count as hinted, so memory is unchanged. 🔊 / 🐢 / Mostrar texto
  only replay or show the Portuguese order, and Por quê? opens only after an answer (`canExplain`).
- **Too much repetition** ("a whole round of get the car and get the house"). **Cause:** `pickForm` chose by
  `weight` alone. A word missed once (box 0, recent wrongs ×1.5) weighs ~10. Words already answered right sit in
  memory and aren't due: ~0.05–0.35. The retest queue (`sess.retest`) then added the missed word again 2–4 questions
  later. The same word twice in a row was only made rarer (×0.12), not blocked. In a simulation of Carga 1 Aprender-1
  with carro / casa missed, rounds went `casa carro casa carro …` (up to 7 of 8). The K1 verbs (Pegue / Busque /
  Recupere…) made the same noun look like a new order.
  **Fix (learner.js `pickForm`, every run, Carga and Atirador):**
  - never the same item twice in a row;
  - an item at most `roundCap(pool, N)` = max(2, ⌈N/pool⌉+1) times in a run (3 in an 8-question round of 5 words;
    2 with a bigger pool), and a retest counts toward it;
  - in a step whose pool fits in the run, every word comes once before any comes again;
  - a due retest waits if it would break these rules;
  - weights still choose among the rest, so missed words still come back more (e.g. 2–3 times, not 7).

  Revisar / Chefe / Praticar use the same picker. The Atirador had the same weakness with small pools (3 forms): it is
  capped now too.
- Tests: new `tests/test_variety.py` (150 simulated rounds per step with a fresh save and with words missed:
  Carga Aprender / Praticar / Chefe, Atirador Praticar / Revisar / Chefe, English Carga; a real Aprender round
  played; no meaning before the answer in every Carga step, both courses). Changed: `test_replay.py` and
  `test_objects.py` (Aprender now has no English), `test_memory.py` (the weights-only check resets the round counts).
  `record` is now in `window.__estelar` for the simulation.
- No save-format change.
- Owner to check on the iPhone: Carga 1 Aprender (no English under the order; the meaning after you answer); a round
  of 8 brings all five words, none more than 3 times, never twice in a row, even after missing some.

## 2026-12-01 — UP3: UP done (help text, docs)

- **Help** (index.html Ajuda, en `uiHtml`): phones play the Atirador upright or sideways (tap the right word); sideways
  also drag and ATIRAR; Carga is sideways; 🐢 and where ⛶ is upright. "Gire o celular" now says it is for Carga (en
  translated).
- **Docs:** CLAUDE.md hard constraint 5 (the Atirador upright or sideways, Carga sideways only), code map (`fit` /
  `relayoutRun` / `needLandscape`, `UP` / `placeTiles` / `upSel`); GAME_DESIGN's touch section describes upright play
  as done; ROADMAP marks UP ✅ (UP1 `53d60f1`, UP2 `9e392e0`, UP3); C1 (Estação) is next.
- Full suite passes. No save-format change across UP.
- Owner to check on the iPhone: the Ajuda text; play an Atirador unit upright from start to finish; turn the phone
  mid-run; a Carga step still asks to turn the phone.

## 2026-12-01 — UP2: every Atirador step and screen upright

Checked every step type and the end-of-run screens with the phone upright (iPhone 15 and SE sizes); two fixes.
- **Plays upright as built in UP1, nothing to change:** Aprender, Praticar, Ouvir, Chefe, Revisar, Prática livre
  (campanha, pontos fracos) and the English course (practice, boss). A whole step played start to finish by tapping
  words ends on the summary and counts for the step (no aim misses). The summary, the reward moment and Unidade
  completa already fit the portrait box (their buttons reachable); the pause screen and the Por quê? box too.
- **Fix: toasts covered the question upright** (e.g. "Sem voz em português…" at the start of a run). Upright they now
  sit at the bottom of the screen, centred, above the home bar (css `.portrait.touch #toasts`). Sideways unchanged.
- **Fix: no ⛶ upright on Android.** The pause screen gets **Tela cheia** upright, only where the browser can go full
  screen (hidden on the iPhone, which can't; sideways the ⛶ button stays as it was).
- Tests: new `tests/test_upright_more.py` (every step type upright on both phones, the English course, a whole step by
  taps, summary / Unidade completa / pause / Por quê? fit, toasts off the panel, Tela cheia on the pause screen
  upright only).
- No save-format change.
- Owner to check on the iPhone, upright: play an Atirador unit to the end (Aprender → Chefe) by tapping words; the
  summary and Unidade completa should show whole; pause mid-run and Continuar.

## 2026-12-01 — UP1: the Atirador with the phone upright

Owner (2026-12-01): sideways-only is frustrating; the Atirador must play upright. Approved plan: the menu-box stage,
tiles in a column, tap only, a turn of the phone pauses (`docs/plans/UP_UPRIGHT_ATIRADOR_PLAN.md`).
- **Stage** (screens.js `fit`, util.js): upright, play uses the portrait menu box: `W` x `H` = 560 x the screen's height
  (at least 900; iPhone 15 560x1212, SE 560x996); the canvas follows. Landscape stays 1280x720. `SAFE` / `--sat` /
  `--sab`: the iPhone's status bar and home bar in stage px (`viewport-fit=cover` added; landscape is letterboxed, so
  it doesn't change there).
- **Layout** (render.js `placeTiles`, `UP()`): a gap question's word tiles stand in one column, one width for all (the
  widest word, at least 300 px), in the band between the question panel's real bottom and the ship; when the panel
  grows (a wrong answer's feedback) the tiles glide down. Each tile keeps its sideways place (`o.lx` / `o.lty` /
  `o.lrw`) for when the phone turns back. The ship sits fixed at the bottom. Retry: a green rounded ring and ▶ (a
  circle as wide as a tile would cover the others). Hit areas unchanged (`BASER`, `o.rw`).
- **Tap only upright:** no steering (a drag does nothing), no ATIRAR; a tapped shot flies faster so it lands in the same
  ~0.2 s as sideways (decision times stay comparable). Keyboard / controller upright: ↑ ↓ (also ← →, WASD, D-pad,
  stick) move a gold highlight between the words, Space / A shoot it.
- **HUD upright** (css `.portrait`): ⏸ left, 🔊 🐢 right, score and question count between (the run label is hidden on
  an upright phone), the panel full width under them; ⛶ hidden upright (stays on the pause screen). First-play hint
  "👆 Toque na palavra certa" (en: "Tap the right word").
- **Backdrop:** an upright version baked once per quality (`bgKey` ends in `P`; high 720x1280, Leves 360x640), kept
  beside the sideways one, so turning never re-bakes. Fewer pixels than landscape (iPhone 15: 1.5 M vs 2.1 M).
- **Turning mid-run** (`relayoutRun`): an Atirador run pauses (pause screen; the pause stays out of the decision time),
  tiles and ship are re-placed, a shot in flight is dropped. **Carga** still waits behind Gire o celular upright:
  `updRotate`'s need = a non-gap question (`needLandscape`). The manifest's orientation is now `any` and ⛶ no longer
  locks landscape (Android).
- Tests: new `tests/test_upright.py` (iPhone 15 / SE / Pro Max, Android upright: no overlap, nothing off the stage or
  under the panel or ship, buttons apart, tap wrong / right, drag doesn't move, shot time; keyboard and controller;
  Carga upright; turning mid-run both ways; upright backdrop). `test_mobile.py`: portrait campaign now plays upright,
  turning sideways pauses.
- No save-format change; nothing new saved; what counts as a mistake is unchanged.
- Owner to check on the iPhone (Home Screen app, upright): Jogar → an Atirador step; tap words, wrong and right; Por
  quê? and Pular; turn the phone mid-run (pause, Continuar) and back. A Carga step should still ask to turn the phone.
  Next: UP2 checks every step type and the end-of-run screens upright.

## 2026-12-01 — Carga 4–6: the body, animals, people and jobs (~60 new words per course)

Owner: "carga just needs more nouns"; themes chosen: body, animals, people and jobs.
- **pt** (content/objects-pt.js, trail.js): Carga 4 *O corpo* (19: o olho, a mão, o coração…) beside Unidade 5,
  Carga 5 *Animais* (20: o cachorro, a vaca, a aranha…) beside Unidade 6, Carga 6 *Pessoas e profissões* (20, with
  gender pairs: o médico / a médica, o professor / a professora, o avô / a avó…) beside Unidade 7 (badge A2, after
  Unidade 7's). 128 words in all.
- **en** (objects-en.js, trail-en.js): Cargo 4 *The body* beside Unit 4, Cargo 5 *Animals* beside Unit 5, Cargo 6
  *People and jobs* beside Unit 6 (job words with both Portuguese forms as the meaning: *o médico / a médica*). 128.
- **People get no colour orders** (`nocol:1`; `genObj` ignores the colour): a colour word next to a person (*o homem
  amarelo*) can read as a remark about them. Their bubbles still have colours. Pictures are emoji, no skin tones.
- Voice: the new lines recorded (pt Azure; en Kokoro on the GPU, `--gpu`). Tests updated for six stations per course
  (test_side, test_directions; test_trail_more: the next grammar unit after Unidade 5 skips the station between).
- No save-format change (new step ids only).

## 2026-12-01 — Answer screen and voice: no English giveaway in Carga, the sentence after the answer, 🐢 slow replay

Owner: Carga sometimes shows the English (e.g. "(shoe)") under the order; show the full sentence right after a right or
wrong answer; a replay button and a slow version, in every game. (🔊 replay already existed: top right, R, Y.)
- **Carga English hint** (questions.js `genObj`): only in Aprender (first contact). It used to show in Praticar too
  while a word was new. From Praticar on the English shows after the answer. Answers in Praticar now count fully for
  memory (no hint on screen).
- **After the answer**: the sentence stays as the headline; Carga's line under it is now "✔ o livro · book" plus the
  whole order's translation ("Grab the book!"), and the order is read aloud again (`resolve`: `ST.readFull` now also
  for Carga). The stream waits ~2 s for it before the next order (0.9 s in Só texto or with Ler a frase off). The
  Atirador already showed and read the sentence; a wrong answer shows the sentence and its translation in both.
- **🐢 Ouvir devagar** (audio.js `SLOW` 0.7, `speak(list,f)` / `speakQ(q,f)` / `replay(slow)`): the same line at 0.7x
  the speech speed setting; recordings keep their pitch (`preservesPitch`), the device voice slows down too. A 🐢
  button under 🔊 (touch), V on the keyboard, Back on a controller, and "🐢 Ouvir devagar" on the pause screen. Every
  game (it's the shared play screen). en: labels translated.
- Test: `test_replay.py`. No save-format change.

## 2026-12-01 — Voice tool: Kokoro on the GPU (`make_voice.py --gpu`)

Owner asked whether recording could use the GPU. Measured on the owner's laptop (RTX 3050 4 GB), 32 English order
lines: CPU 2.17 s / line, **CUDA 0.68 s / line (~3.2x)**. The audio is the same speech (same length and loudness,
correlation 0.996–0.998 with the CPU output; only rounding differs). DirectML (`onnxruntime-directml`) can't run
Kokoro v1.0 (its ConvTranspose layer fails), so CUDA it is: `onnxruntime-gpu[cuda,cudnn]` in a separate venv
(`../tools-scratch/cudavenv`, outside the repo, ~2.3 GB: it replaces the CPU onnxruntime). `--gpu` falls back to the
CPU with a note when CUDA isn't there. Azure (pt) runs in the cloud and is unchanged. Dev tool only; the game is unchanged.

## 2026-12-01 — K2: Carga colours with gender agreement (and K3 docs)

Second slice of `docs/plans/K_CARGA_ORDERS_PLAN.md` (owner: "Yes, build K1 then K2").
- **Colours** (`COLORS` / `COLOR_TIP` in content/objects-pt.js and objects-en.js; game code calls them `OCOL`, since
  the shooter already has its own `COLORS`): vermelho / vermelha, amarelo / amarela, roxo / roxa, azul (the same for
  both); en red / yellow / purple / blue. Colours differ in lightness too.
- **Which steps** (`cfg.colors` = `cfg.verbs`): from Praticar on (not Aprender / Escrever) every bubble is **filled**
  with a colour (`o.cname`; render.js fill 0.5 instead of 0.10) and about one order in three names one: *Pegue o carro
  vermelho!*, *Atire na casa amarela!* (en *Grab the red car!*). Colour orders use one verb per action (rows with
  `c:1`: Pegue / Atire n-, en Grab / Shoot) to keep the recordings to ~640 per course.
- **Decoy** (state.js `bubbleColor` / `isTarget`): the target is the object in the asked colour; the stream always
  brings the same object in another colour too, so the colour word matters.
- **Rules**: the right object in the wrong colour, chosen on purpose = **colour mistake**, recorded on its own item
  `cor:<colour>` (pt: the masculine form; en: the English word), never on the noun or the verb, not a missed word;
  logged `r:'color'`, `S.events.color`. Right colour: noun, verb and colour all recorded right. The miss line shows
  both ("✘ o carro azul ✔ o carro vermelho"); Por quê? explains the agreement (*o carro vermelho* / *a casa vermelha*;
  *azul* doesn't change; en: the colour goes before and never changes). The write step stays the noun only.
- Voice: the colour orders recorded (pt Azure, en Kokoro); `voice_lines.py` adds them. Tests: `test_verbs.py` parts 6–7.
- **K3 docs**: GAME_DESIGN (Carga row and actions), LEARNING_DESIGN (adjective agreement), ROADMAP (K section; the CS
  "Carga plays as before" and "orders belong to Estação" notes now say verbs and colours moved to Carga).
- No save-format change.

## 2026-12-01 — K1: Carga orders mean something (verbs)

Owner: Carga should make you do what the order says ("shoot this, grab that"), not just collect. Owner chose verbs and
colours (positions stay with Estação). Plan: `docs/plans/K_CARGA_ORDERS_PLAN.md`; mockup
https://claude.ai/artifact/JYBASLxDDiA9x2W3MPBX3N. This reverses "Carga plays exactly as before" for the verb only.
- **Two verb groups** (`ORDERS` rows get `act` / `v`; content/objects-pt.js, objects-en.js): grab = fly into it
  (*Pegue / Busque / Recupere / Colete*; en *Grab / Go get / Find / Collect*), shoot = ATIRAR at it (*Destrua / Atire
  n- / Exploda*: *Atire na mochila*, the article contracts; en *Destroy / Shoot / Blast*). Old rows keep their index.
- **Which steps** (`cfg.verbs`, state.js `startRun`): Aprender and Escrever (write, then grab) stay grab only;
  Praticar, Ouvir, Revisar, Chefe and Carga Revisão give about half shoot orders (`genObj(f,act)`).
- **Rules** (state.js `answer` / `objShot`, hard constraint 8): grab order: fly in = right; shooting the target = **verb
  mistake** (still destroyed, you write the name: right for the noun, a miss for the run). Shoot order: shooting the
  target = right; flying into it on purpose = **verb mistake** (it bounces off; a target drifting into a still ship
  just bounces); shooting another bubble = noun mistake (unless the target was right behind it: aim); in the retry,
  other bubbles can be cleared freely and flying in just bounces.
- **Verb memory**: `recordVerb` (learner.js) records the verb once per order on its own item `cmd:grab` / `cmd:shoot`
  in `S.forms` (memory, att, box), never the noun, never the global totals; logged `r:'verb'`, `S.events.verb`.
  The dashboard's "em memória" count ignores these items. No save-format change (the map takes any key).
- **Feedback**: the miss line names the verb ("Atire = shoot it: use ATIRAR, don't fly into it"), the write screen
  after a wrong shot says what the grab verb meant, Por quê? explains the verb (pack `VERBS`, en: Portuguese help;
  the en `WHY` template's "O que fazer" is now `{todo}`). The first shoot order ever shows "Novo: Atire / Destrua /
  Exploda = use ATIRAR 🎯" once (`S.meta.shootTold`). Carga's first-run touch hint now says "Arraste para mover ·
  ATIRAR para atirar" (it said "toque numa palavra", which is the Atirador's).
- Voice: the new orders recorded (pt Azure, en Kokoro); `voice_lines.py` lists both verbs. Tests: `test_verbs.py`;
  `test_objects` / `test_listen` pin or follow the order's verb.

## 2026-12-01 — P: varied paths, the planet on the road, rewards after a step and a unit

Owner feedback (after trying dev mode): the paths all look the same; the planet should be on the path and tappable;
no visible "you did it" after a step or a unit. Mockup approved ("build all"):
https://claude.ai/artifact/V1WqjnexucJMXufrnAbvVr
- **P1 paths** (screens.js `unitLayout`, `roadPiece`, `planetHTML`): each unit's road has its own shape by its place in
  its game (wave, zigzag, swing, arc, then round again; Unidade 1 keeps today's wave), smooth curves (zigzag straight),
  in the planet's colour, brighter where played, a dotted centre line. The unit's **planet sits on the road after the
  last step**: tap / Enter opens the unit's next step; it glows "completa ✓" once every step is played. Up to three
  asteroids beside the road per unit; the mascot moves to the free side. Step positions changed (x only); nothing saved.
- **P2 after a step** (state.js `endRun`): the stars pop in one by one with a sound, a headline for firsts ("Sua
  primeira estrela!", "Primeiro ★★★!", "Nova patente: …!" wins), "+N XP" counts up to what the run gave and the rank bar
  fills from where the run started; the numbers stay below. Leves / reduced motion: the end state at once.
- **P3 after a unit's last step**: a full-screen "Unidade completa!" first (planet, cheering mascot, star burst, the
  unit's stars, the Carga station waiting beside it, the next unit); Continuar / a tap / Enter → the usual summary. Not
  shown again when a finished unit is replayed.
- **Dev mode** ⚡ Passo feito / Unidade feita now end like a real run (`devRun`: every answer right, no play), so the
  reward and Unidade completa screens show. Only star XP is given (answers give XP while playing).
- en: new texts translated. Test: `test_reward.py`. No save-format change.

## 2026-12-01 — Developer mode (`?dev`)

- Owner asked for a way to test without playing whole units. Add `?dev` to the address (e.g.
  `https://patrickcharlesflynn.com/estelar-pt/?dev`, in Safari): a **separate test save** (`estelar_pt_v1_dev`; en:
  `estelar_en_v1_dev`), so the real progress and the learning stats never change; a small "DEV · progresso de teste"
  badge at the top; the step card gets **⚡ Passo feito ★★★** (the step done with 3 stars, no play), **⚡ Unidade
  feita** (every step of its unit) and **⚡ Apagar teste** (wipes the test save only, after a confirm). Not remembered:
  without `?dev` (and in the Home Screen app) everything is as before. Memory (known / due words) is not touched, so
  Revisão isn't faked.
- Code: `js/direction.js` (`ESTELAR_DEV`), `js/save.js` (key suffix), `index.html` (`#devbadge`, `#sc-dev`), `css/game.css`,
  `js/game/screens.js` (`devDone`), `content/en.js` (labels). No save-format change. Test: `test_dev.py`.

## 2026-12-01 — CS4: CS done

- ROADMAP marks CS ✅ (CS1 `0753acd`, CS2 `8ecdb6d`, CS3 `031b7dc`); Estação (C1) is next. GAME_DESIGN describes Carga
  as the Atirador's side game in the present tense; the plan is marked done. No code change; full suite passes.
- Acceptance met: no Carga hub place; Carga units beside Units 1, 2, 4 (pt) and 1, 2, 3 (en) with all old progress
  (no save-format change); Carga plays as before; keyboard, controller, touch; iPhone upright and landscape.

## 2026-12-01 — CS3: Jogar's side turn; Carga on an upright phone

- **What Jogar starts** (trail.js `nextStep` / new `sideTurn`, `RECOMMEND.sideEvery: 3` in both trail files):
  Revisão first (unchanged; due Carga words still bring a Carga Revisão), then continue the unit played last (a
  station too), then a **side turn**: after 3 grammar step runs since the last Carga step run, the first station beside
  a grammar unit already reached that has a step without a star (and isn't all known); else the next grammar step
  (rule 3 now walks grammar units only; after a station it starts from that station's own unit). Counted from the
  saved per-step times: nothing new saved. In practice: finish a unit, Jogar offers its Carga station, continues it,
  then goes back to grammar. A game's own recommendation (`recommend('shooter' | 'objects')`) is unchanged.
- **New players start with Unidade 1** (was Carga perdida); Carga 1 sits beside it and comes up after Unidade 1.
  The owner's save is not affected: Jogar continues what was played last.
- **Upright phone:** a Carga step card shows "↻ Carga se joga com o celular deitado." in portrait only; "Gire o
  celular" now has **◂ Voltar** (ends the run, back to its map / station) instead of no way out. Note for the upright
  Atirador work: when the Atirador plays upright, `updRotate`'s `need` should become Carga runs only.
- Tests: `test_side.py` parts 6–7 (side turn order, data-driven sideEvery, unit not reached, Revisão first, Jogar line;
  upright card line, Voltar, landscape and grammar cards without the line); `test_trail_more.py` (new player →
  Unidade 1; grammar order checked with side turns off; known-unit skipping on grammar units), `test_trail.py`,
  `test_hub.py`, `test_save.py`, `test_objects.py` for the new start.
- Owner to check on the iPhone: play Unidade 1 to the end with Jogar; the next Jogar offers Carga 1, then continues
  it, then goes back to Unidade 2. Open a Carga step with the phone upright: the card says to turn it; Começar shows
  "Gire o celular" with Voltar.

## 2026-12-01 — CS2: the hub without Carga; Carga lives in the Atirador

- `content/hub.js` / `hub-en.js`: the Carga row gets `side:'atirador'`: js/hub.js doesn't draw it (the hub shows
  Atirador and Estação), but it still names Carga steps and runs (step card, run label, Jogar line "📦 Carga · …").
  The Atirador's star count and the trail's ★ count include its side stations; when Jogar plays Carga, the Atirador's
  pedestal is lit. Atirador rule: "Gramática: atire na palavra certa · cargas de palavras ao lado." (en: "… · word cargo
  on the side.").
- No Carga map any more: `openMap('objects')` (a Carga run's Mapa / quit, a Carga Revisão) opens the Atirador trail,
  inside the station the run came from, else beside the recommended Carga unit's grammar unit with that station
  focused. The Atirador trail glows the overall recommendation: when it is a Carga station, the station glows instead
  of a step and the ship waits beside it (a Carga-only player taps Atirador and lands on Unidade 2 with Carga 2
  focused). The ship waits a little further out beside a station so it never covers it.
- No save change (nothing about places was saved). `test_trail_more.py`'s v4 save check now also checks the hub's
  Atirador counts every star, Carga's included.
- Tests: `test_art.py` (two hub pictures); `test_side.py` part 5 (no Carga place, star counts pt and en, landing, Jogar → Carga run → back into the
  station, openMap('objects')); tests that drove the Carga map now open the stations (`test_trail.py` keyboard /
  controller and unit-screen cases moved to grammar units, `test_trail_more.py`, `test_hub.py`, `test_objects.py`,
  `test_memory.py`, `test_mobile.py`, `test_mobile_touch.py`, `test_perf.py`).
- Owner to check on the iPhone: the hub shows Atirador and Estação; your Carga stars are in the Atirador count and on
  the stations; Jogar on a Carga step and quitting brings you back into that station.

## 2026-12-01 — CS1: Carga side stations beside the Atirador trail

Owner decisions (hub chat): Carga becomes the Atirador's side game, its units optional side stations beside the
grammar unit they go with; Carga's gameplay doesn't change. Plan `docs/plans/CS_CARGA_SIDE_PLAN.md`, approved with
mockup option A (https://claude.ai/artifact/LopzDHAmwt8xgrxhoFkqBH).
- Data: `side:'<unit>'` on each cargo unit (pt: u0 → u1, c2 → u2, c3 → u4; en: en-c1..3 → en-u1..3); `game:'objects'`,
  step ids and the order of `UNITS` unchanged. Titles: u0 is now "Carga 1" (was "Unidade 0"), en cargo units
  "Cargo 1..3" (were "Unit 1..3", the same names as the grammar units). trail.js: `unit.host` / `unit.sides`.
- Atirador trail: the station (station picture, vector fallback; `📦 CARGA 2`, its stars, ✓ when every step is played)
  sits beside the step column, level with the first step from the 3rd on that swings away from the middle, on the free
  side, tied to the path by a dashed line; the astronaut moves up when the station is on its side. It is a button right
  after that step, so ↓ / D-pad reach it in order and the ship flies to it. Opening it (`openSide`) shows the cargo
  unit's own steps (stars, progress bar, Unidade completa as any unit); the card says `📦 CARGA 2 · A1`, "… · ao lado da
  Unidade 2" and has one ◂ button instead of ‹ ›; ◂, the header ◂, Esc, B, ← / LB and a swipe go back to the unit
  (`closeSide`), with the focus on the station. ← → between units skip stations. A Carga run started from a station
  returns to it. `mapSide` is session only: no save change.
- The Carga hub place still works in this slice (it goes in CS2).
- en: interface strings for the new lines. Tests: new `tests/test_side.py` (data, placement without covering a step on
  desktop / iPhone upright / landscape, stars, keyboard / controller / touch, ways back, run returns, en);
  `test_hub.py` / `test_objects.py` updated for the "Carga 1" title.
- Owner to check on the iPhone: open Atirador, swipe to Unidade 2, find Carga 2 beside it, open it, play a step and
  come back; also Carga 1 beside Unidade 1 and Carga 3 beside Unidade 4.

## 2026-12-01 — Look-alike word tiles: dull shared part, bright differences

Owner: tapping works well, but nessa / essa / esse look too alike at a glance. Now the letters every word tile of a
question shares (longest common run of 2+ letters, any case) are drawn dull (`#9a93c4`) and the letters that differ
bright, in the tile's own colour (cyan, gold, pink, green on the grey frame): d·**ess**·a, **ess**·e. A word that is
only the shared part (essa next to dessa / nessa) and questions with nothing shared (do / da / no) stay plain white.
render.js `markRoots` (from `prepPics`, once per question; `o.seg`), `tileText` (also the fallback tile); a tile's
width, hit box and the retry flash are unchanged. Test: `tests/test_tile_roots.py`.
- Owner to check on the iPhone: the differing letters are easy to see and the dull part still reads.

## 2026-12-01 — Tap a word to shoot it (touch)

Owner's request: answer by tapping the word instead of steering under it. Landscape only for now; portrait play is a
separate, later decision.
- On a touch screen, a tap on a word tile fires a shot from the ship straight at that tile (render.js `tileAt` /
  `tapShoot`; the shot homes in on the tapped tile only, so it never hits a word in between) and answers with it
  through the usual `answer(o,'shot')`: same explosion, sounds, right / wrong feedback, retry and memory. A tapped
  wrong word is a Portuguese answer, never an aim miss. The hit area is the tile's plate plus a finger's margin; one
  tapped shot at a time (a double tap is one answer); nothing before the question can be answered.
- Everything else stays: a touch away from the words still drags / steers (also "Seguir o dedo"), ATIRAR still fires,
  keyboard and controller unchanged. First-play hint: "Toque numa palavra para atirar · arraste para mover" (en
  translated); help text mentions tapping.
- Tests: new `tests/test_tap_words.py`; `test_mobile.py`'s "Seguir o dedo" check now touches an empty spot (a touch on
  a word shoots it).
- Atirador only: Carga (objects) keeps steering and ATIRAR exactly as before while the owner rethinks it (`tileAt`
  skips `q.type 'obj'` and anything that is not a word tile; tested).
- Owner to check on the iPhone: tap words to answer, wrong and right; dragging still moves the ship.

## 2026-12-01 — iPhone: music after locking the phone; Por quê? second box

Two bugs from the owner's iPhone (landscape, Home Screen app), after the words-only Atirador.
- **Music kept playing, slowed down, after locking the phone.** Cause: audio.js schedules the synth music from
  `setInterval(musicTick,50)` with 0.2 s look-ahead; nothing handled the page being hidden, so iOS throttled the timer
  to ~1 s while the AudioContext kept running and only scraps of music were scheduled. Fix: on `visibilitychange`
  (hidden) / `pagehide`, a run in progress pauses (`pauseGame`), the voice stops (`stopVoice`) and `AU.ctx` is
  suspended; when visible again the context resumes and music restarts from now (`AU.next`), the run stays paused.
  iOS may still want a tap: `audioInit` (pointerdown / keydown) now resumes from `suspended` and from iOS's
  `interrupted` state.
- **Por quê? opened a second box after "Got it".** **Not reproduced**, cause unknown: Chromium (740×360 touch) and
  WebKit (Playwright, iPhone 13 landscape, touch) both showed one click on `#exclose`, one close, nothing reopened,
  after wrong (retry) and right (resolved) answers. Checked and ruled out in those engines: a stray click or key
  reaching Por quê? after the close, two opens in one tap. Guard instead: `openExplain` does nothing while the box is
  open or within 400 ms of a close; the "Got it" click stops there (preventDefault + stopPropagation); focus leaves
  the hidden box. For the "slightly larger text": `-webkit-text-size-adjust:100%` on `html` (iOS can autosize text in
  landscape), which may also have been what looked different.
- Test: `tests/test_ios_bugs.py` (page hidden → paused, voice stopped, context suspended, no music scheduled; visible →
  resumed, music from now, still paused; a tap resumes; the box opens once, nothing reopens it right after Got it in
  both phases, the closing click doesn't reach the page, Por quê? works again after a moment).
- Owner to check on the iPhone from the Home Screen icon: lock during a run (silence, run paused on unlock; tap to
  hear music again); Por quê? → Got it after a wrong and a right answer (one box only). If a second box still shows,
  note whether it appears at once or after a moment.

## 2026-12-01 — Faster, steadier tests

Full test runs blocked the one building session for 30–40 minutes a turn (the suite took 3–15 minutes, run several
times a turn). Measured on a quiet machine before the change: **160 s** at 4 files at a time (test_trail alone 155 s,
test_memory 84 s); on a busy machine the same runs stretched to ~15 minutes, because the tests waited in real time.
Where the time went: whole step runs played in real time (trail 85 s, memory 67 s, of which 65 s was a loop idling
after the run had ended), a new browser + page load + reload for every case (~2.7 s each, ~40 s in trail), and ~60
fixed sleeps that a busy machine could outrun.
- Game: `window.__estelar.simSpeed` (render.js `SIMX`): game updates per frame, for tests only; 1 in normal play
  (inert). Tests that play runs set 8: the same game time (same dt per update, `sess.time` unchanged), ~8x less wait.
- `tests/helpers.py`: one browser per test file, a new page per case in a shared context; localStorage is reset by an
  init script before the game loads (no reload). `context()` / `game_page(viewport=..., is_mobile=True)` for phones.
  `wait_until` (wait for the condition a check tests, instead of a sleep), `pad_tap` (controller presses by frames),
  `game_wait` (let game time pass at 8x). Every test file uses them; only `smoke_test.py` (one page) starts its own.
- Every check is unchanged; sleeps before a check became waits for that check's condition (fails the same way after
  a timeout). Waits that guard something *not* happening (no ghost click, no reload) stay real time.
- `test_memory.py`'s hinted-Aprender loop now stops when the run ends (it idled 4,000 × 15 ms on the summary).
- Split: `test_trail.py` → + `test_trail_more.py` (export / import, backup, unit picture, recommendation, v4);
  `test_mobile.py` → + `test_mobile_touch.py` (desktop, Safari hint, play mode, map taps).
- `run_all.py`: 8 files at a time by default (all 19 at once passed too: the timing tests no longer depend on the
  wall clock), slowest first from measured `TIMES`; finds every `test_*.py` itself (a new file can't be left out); `--quick`
  runs the core in ~30 s.
- After: full suite **~50 s** at 8 at a time (67 s at 4), `--quick` ~28 s. Three full runs in a row: 44 s, 43 s, 46 s, all pass.
- CLAUDE.md Testing: files you touched while working, `--quick` before handing back, the full suite once before a
  push in the background; after a failure rerun only that file, then the full suite once.

## 2026-12-01 — Atirador: words only (gap questions with word tiles)

Owner, playing: "it says destruir essa caixa but the objects are 3 platforms". Two kinds of question were mixed (fill
the gap: pick the word; orders: pick the object), and the painted pods looked like objects. Decision: the Atirador is
a word game; orders belong to Estação (next on the roadmap).
- `makeQuestion` asks only gap questions in both courses (pt `genComp`, en `genGap`), in every mode including Ouvir.
  `genInstr` (`genDem` / `genColor` / `genPara`) and `genScene` stay in the code, unused, for Estação.
- Gap answers are word tiles (`drawTile` in render.js): the word on a glowing plate, no picture (`art/play/pod.webp`
  removed). Hit box as wide as the tile (`o.rw`, set in `buildObjs`), height unchanged; shots and aiming use it.
- Configurações: the "Instruções vs. completar frases" slider is gone; `settings.mix` stays in saves, unused (no
  save change).
- Paused until Estação: practice picking an object by distance (LÁ / AÍ / AQUI), colour, or name tag (en his / her).
  Every graded form still has gap sentences.
- Tests: `test_consistency.py` words-only section (all steps, both courses, old setting at 1, Ouvir) and order
  generators tested directly; `test_play_art.py` word tiles; `test_errors.py` drops the fly-to bump run (no touch
  orders left in the Atirador); `test_directions.py` uses `genScene` directly for the L5 scene checks.

**Look (same day, owner picked mockup C):** more variety and the painted kit on the play screen.
- Word tiles use the painted UI frames (`art/play/frame_cyan|gold|pink|grey.webp` from `../assets/kit/ui`), 9-slice
  (`FRAMECUT`, `frameTile`, baked once per tile), each word a different colour, shuffled per question (no meaning).
  The plain tile stays as the fallback.
- Backdrop: the painted nebula (`art/play/bg_nebula.webp`) and the far ringed planet (`art/map/`) baked under the
  stars by `bakeBg` (HQ 1280×720, Leves 640×360), rebaked only when the pictures load or the quality changes. No rocks
  or ships in the backdrop, so nothing looks like a target.
- The question bar (`#panel`) has the painted cyan frame as a CSS `border-image`; the old border shows if it fails.

## 2026-11-30 — Recorded voice: Brazilian voice from Azure (Thalita HD)

Owner: English (Kokoro Heart) is perfect, but the Brazilian voice (Kokoro Dora) still sounded bad. Free offline engines
have nothing better for pt-BR, so the owner approved a **free Azure Speech resource** (their own account, tier F0,
East US, resource group `estelar-voice`; 500k characters a month free, the whole pt set is ~40k). Only the recording
step on the dev PC uses it; the game still just plays MP3s, offline. The key lives in the Windows user environment
(`AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION`), never in the repo or chat.
- Samples: 10 Brazilian female voices (Thalita HD, Francisca, Luana / Harper MAI, Giovanna, Yara, Leticia…), plain
  and with the `ia` shimmer. Owner picked **Thalita HD** (`pt-BR-Thalita:DragonHDLatestNeural`); kept the shimmer
  like English.
- `tools/make_voice.py`: `--engine azure` (plain HTTPS, no SDK; waits and retries on 429 / 5xx), default engine per
  language (pt azure, en kokoro); `--models` only needed for Kokoro / Piper. Portuguese re-recorded; English unchanged.

## 2026-11-30 — Play screen in the painted style (pictures instead of neon lines)

Owner: the play screen looked like a different game from the painted hub and trail. Plan approved (all objects at
once, colour style "tint + glow"); the owner made the six missing pictures (portal, tunnel, nebula, anomaly, comet,
landing base).
- `art/play/` (19 WebP, ~300 KB, made by the new dev tool `tools/make_play_art.py` from `../assets`, Pillow) plus the
  map's asteroids, planets and ship. `render.js` PLAY PICTURES: `PLAYART` (picture per kind), `PICFIT` (size ÷ hit
  radius), `pic` / `loadPlayArt` (background load 0.6 s after start), `sprite` (baked once per picture × colour ×
  quality), `prepPics` (from `buildObjs`, before the objects fly in), `drawPic`. A noun's own picture is `img` in
  `NOUNS` (foguete, cometa, cápsula, sonda, túnel, lua).
- Colour words: the picture is tinted ('color' blend, keeps light and shade) with a soft glow baked in; Leves: smaller
  sprites (96 px) and a thin outline instead of the glow. Neutral and energy objects keep their painted colours.
- Per frame: one drawImage per object, no shadow or filter. Hit radii (`BASER`, `o.r`) unchanged. Until a picture
  loads, or if it fails, the old vector drawing shows (kept unchanged). The player ship is the trail's ship.
- New `tests/test_play_art.py` (in run_all); `window.__estelar` exposes PLAYART, PICS, BASER, pic, picSrc, sprite,
  loadPlayArt, drawObj, ctx.
- Not done: Carga's cargo bubbles (emoji in a bubble) and the effects (shots, explosions) are still drawn.

## 2026-11-30 — Recorded voice: female AI voices (Kokoro Dora + Heart)

Owner didn't like the robot voices and asked for an AI female voice in both languages. Piper has no Brazilian female
voice, so samples came from **Kokoro** (free, offline, `kokoro-onnx`; model files from its GitHub releases): Dora (the
one pt-BR female) and Heart / Bella / Nova (US), each plain and with a light "AI" shimmer. Owner picked **Dora + Heart,
with the shimmer**. `tools/make_voice.py` now has `--engine kokoro` (default; `--models <folder>` with
kokoro-v1.0.onnx + voices-v1.0.bin) and effect `ia` (default: slow 8 ms chorus 35 %, faint 5.5 ms comb 20 %, low cut
110 Hz); Piper and `comando` stay available. Kokoro speed 0.95 (as in the samples; Velocidade da fala applies on top).
Both languages re-recorded from a clean copy of e74c6b2 (about 85 min on the CPU, English in parallel), then moved onto
51c7979 (171 Portuguese lines it no longer says removed): 1,274 pt lines (8.3 MB), 740 en (3.8 MB). Game code unchanged.

## 2026-11-30 — Shooter consistency, part 2: zone labels, action cue, base picture

Owner approved the plan after the Unit 1 review.
- Zone labels follow the target's gender (`genDem` sets `scene.zl` with `baseFor`): Unit 1 shows LÁ · aquela,
  AÍ · essa, AQUI · esta (was always aquele / esse / este).
- Panel: instruction questions show the action under the order: 🎯 Atire no alvo / 🚀 Voe até o alvo / 🚀 Voe até a
  energia (en translated). Not in Chefe (hint 'none'), not while Ouvir hides the text. The choice of object stays
  the player's.
- *base* has its own drawing (kind `base`: dome on a platform with legs and lights); it was drawn as the station.
  Other shared pictures (lua, cápsula, cometa, foguete, sonda) only appeared in gap questions, which now show pods.
- New `tests/test_consistency.py` (also covers the earlier gap fixes); in run_all.
- Not done: play-screen art in the painted style of the map (needs new pictures; plan separately).

## 2026-11-30 — L6: release — course picker, Configurações → Curso, backups per course

- `js/direction.js`: `ESTELAR_PICK` (no `?lang`, no stored choice, no save in either direction) and `ESTELAR_SETDIR`
  (remember the course, drop `?lang`, reload). `?lang` is no longer the only way in, and it is not remembered.
- `index.html`: course picker `#s-lang` (both languages: "Learn Portuguese · I speak English" / "Aprender inglês ·
  Eu falo português"); Configurações gets **Curso** (English → Português / Português → English).
- `js/save.js`: export files carry `dir`; `parseImport` refuses a file from the other course (`otherdir`, a toast);
  files from before L6 count as pt. Export file name per course.
- Tests: `helpers.py` and the tests that clear storage set `estelar_dir = pt` first (an existing player: no picker);
  `test_directions.py` L6 section (picker, focus, both buttons, no picker with a save, switch and back with the pt save
  byte-identical, import per course).
- Not done: the friend's check of the Portuguese; a Home Screen name per course.

## 2026-11-30 — Faster test runs

Owner: the tests take too long. `tests/run_all.py` now runs 4 files at a time (slowest first), prints each file's
output in one block with its time, takes words to run a subset (`run_all.py smoke content`) and `-j N`. Full suite
4 at a time: 373 s, ALL PASS (test_trail alone ~350 s is now the floor). 6 at a time was slower (498 s) and made
test_mobile / test_listen timing checks fail, so 4 is the default. Times swing with other work on the machine: a run
during voice generation (`make_voice.py`, pt + en) took 894 s, still ALL PASS. The one-at-a-time time was not measured.

## 2026-11-30 — Shooter: fill-the-gap says what to do (owner feedback on Unit 1)

Owner: "the only thing you can do is shoot or move, but it isn't always what it wants". Fill-the-gap sentences gave
orders the opposite of what you do (shoot the word): *Não toque nessa caixa!*, *Proteja essa nave!*.
- `content/shooter-pt.js`: removed the gap sentences whose order contradicts shooting — frames E5 (Não toque), D2
  (Saia), D4 (Se afaste), D7 (Cuide), B4 (Proteja) and NEUTRAL *Não faça isso*, *Cuide disso / disto*, *Não toque
  nisto*, *Se afaste daquilo*. Rule written above `FRAMES`. Every form still has several sentences (smoke + content pass).
- `genComp`: answers are always word pods (were sometimes asteroids, unrelated to the sentence).
- Panel: gap questions show "🎯 Complete a frase: atire na palavra" (en: "Complete the sentence: shoot the word").
- Next (needs approval, changes gameplay): an action cue (shoot / fly) on instruction questions in Aprender; one
  picture per noun (lua ≠ planeta, cápsula ≠ caixa, base ≠ estação, cometa ≠ asteroide); play-screen art closer
  to the painted map.

## 2026-11-30 — L5: English Shooter Units 4–6 (`?lang=en`)

- Content (`content/shooter-en.js`): topics `dem` (this / that / these / those, 20 sentences), `poss` (his / her /
  its / their, 20), `aux` (do / does / don't / doesn't, 20), each with Portuguese translations, explanations, gloss and
  tip. `dem` and `poss` carry a `scene` table: orders in two zones (near / far, pack zone labels "NEAR · this" /
  "FAR · that"; plural words need two targets) and orders to fly to a crew member's ship (name tags; clearly male /
  female Brazilian names, pairs for *their*). `trail-en.js`: Units `en-u4..6` in a second sector.
- Code (pt unchanged): `genScene` (questions.js; mixed with gaps by `ST.mix`, like the pt engine), `gapWhy` covers
  scenes ("O que fazer", the word's why), render draws the pack's zone labels and the name tags. Gap pods now hold
  only the item's own wrong options (topping up from the topic could add a second right answer: *Do you want the
  apple?*) and are always pods.
- Tests: `test_directions.py` checks gaps and scenes from every en Shooter step (targets, zones, tags, Portuguese) and
  that both scene kinds and gaps appear; the L3 check "no English recordings" is gone (voice/en/ exists now).
- Not done: recordings for the new lines (the voice session runs `make_voice --lang en`); the friend's check of the
  Portuguese; *did* (unit 6 is present tense only).

## 2026-11-30 — Recorded voice for English (Piper Ryan + robot effect)

Owner picked **en_US-ryan-medium** from four English samples (Ryan, Joe, Lessac, Alan UK), all with the `comando`
effect so both languages sound like the same ship's robot.
- `tools/make_voice.py --lang en` opens `index.html?lang=en`, checks the pack speaks en-US, lists its lines and
  records them into `voice/en/` (`window.ESTELAR_VOICE_EN`, 486 lines, 1.7 MB). Each `index.js` now also says its
  `lang` and `base` folder. `--lang pt` (default) is unchanged.
- `tests/voice_lines.py` knows engine `gaps` (English Shooter): `genGap` per form, its own `q.full`, the halves.
- `audio.js`: `RECV` = the voice index whose `lang` matches `SPEECH_LANG`; `REC.base` is its folder. (Coordinated with
  the L-direction session, which owns `SPEECH_LANG`.)
- `test_voice.py` part 5: English index = files, every English line recorded, run questions covered, Testar plays
  `voice/en/`. **After adding English content run `python tools/make_voice.py --lang en`.**

## 2026-11-30 — L4: English Shooter (engine `gaps`, Units 1–3)

- Content: `content/shooter-en.js` (`engine:'gaps'`): 75 US-English gap sentences, each with a natural Portuguese
  translation (`pt`) and a Portuguese explanation (`why`); topics `art` (a / an / the / no article, 29), `place`
  (in / on / at, 26), `time` (in / on / at, 20) with a Portuguese gloss per word and a tip. Wrong options are the
  usual Brazilian mistakes; sentences where a second answer is natural (US / UK, "in the concert") were left out.
  `trail-en.js`: Units `en-u1..3` (Learn ×2, Practice, Listen, [Review], Boss) between the cargo units, planet looks.
  `hub-en.js`: Shooter playable.
- Code (pt unchanged, `GAPS` false there): `grammar.js` builds forms `<topic>:<word>` from the topics (label = the
  word, `-` shown as —), `formLabel` / `explain` know them; `questions.js` `genGap` (pods = answer + the item's own
  wrong options, topped up from the topic for 4-option steps; hint = the Portuguese translation, then the topic's
  words); `panel.js` `gapWhy` (Portuguese Por quê?, marked `data-ui-final`); the level campaign / Prática livre stay
  pt only; the dashboard names gap forms by their word.
- Tests: `test_directions.py` L4 section (content rules: one gap, answer in the topic, options valid and unique,
  `pt` / `why`, unique ids, ≥ 5 sentences per word; every step's questions well formed; Portuguese on screen and in
  Por quê?; a wrong answer recorded on its form; dashboard; pt engine unchanged).
- Not done: the Brazilian friend's check of the Portuguese (before L6); the owner's check of the English; English
  recordings (L6).

## 2026-11-30 — L3: English Carga (first playable English, `?lang=en`)

- Content: `content/objects-en.js` (68 everyday words, US English, Portuguese `mean` with its article, same emoji;
  `ARTICLES:{}`, `WRITE_HINT`, Portuguese `WHY`), `content/trail-en.js` (Unit 1–3 cargo units, step ids `en-…`, English
  step and rank names), `content/hub-en.js` (Cargo plays; Shooter and Station "coming soon").
- Code, no change in pt: `objName` / `gradeWrite` / `writeTiles` read the pack's articles (none in en: the word alone,
  a leading the / a / an accepted); write line and "Por quê?" from the pack when given; speech language from
  `meta.speech` (voice list, scoring, utterances, Testar line); the pt recordings load only in pt-BR; the dashboard's
  grammar table and Prática livre show only when the trail has grammar units.
- `content/en.js`: Portuguese voice-help texts for English voices, write-screen strings.
- Tests: `test_directions.py` L3 section (en content valid, an en run, grading, write screen, hub, dashboard; pt Carga,
  speech and dashboard unchanged).
- Not done: English recordings (Piper en-US, L6); the Brazilian friend's check of the Portuguese text (before L6).

## 2026-11-30 — Recorded voice: deep command-robot effect

Owner asked for the voice to sound like a command robot. Six effect samples (light ship computer → military radio,
then deeper variants); owner picked **"robo-2a-grave-timbre"**: same pitch and speed as Piper, light 30 Hz ring
modulation + an 11 ms metallic comb (feedback 0.45), band 160–3400 Hz, soft saturation. Pitch-lowered variants were
offered and not chosen (they soften the consonants that tell nessa / naquela apart). Now `tools/make_voice.py
--effect comando` (the default; `none` = plain Piper; needs numpy + scipy); the voice name in `voice/index.js` is
`pt_BR-faber-medium+comando`, so changing voice or effect re-records everything. All 1,445 lines re-recorded (~6 min),
still 9.6 MB. Game code unchanged. Owner to check on the iPhone.

## 2026-11-30 — L2: interface text for direction en (Estelar: English)

- `content/en.js` `ui`: the interface text, original → translation (game interface → English; English help →
  Portuguese), `{n}` / `{s}` patterns (a `{s}` part is translated too); `uiKeep` (Portuguese technical help, kept);
  `uiHtml` (the help screen rewritten in Portuguese).
- `js/direction.js`: in direction en, translates text nodes and title / aria-label / placeholder as they appear
  (first pass + MutationObserver); `window.__uiMiss` lists text with no entry. Direction pt runs none of it.
- Changed from the plan: no `T('key')` calls in the code, so the pt game is untouched (one change: the step summary
  message sits in its own `<span>`s, same visible text).
- Tests: `test_directions.py` tours every screen and a run of each game in en and fails on interface text with no
  entry (borrowed pt content is allowed until L3–L5); pt runs no translation. ALL PASS except `test_mobile.py`
  "seguir o dedo", which also fails 1 run in 3 on the last commit without these changes (timing; not L2).
- Not translated yet: the pt grammar legend in Prática livre and its "Por quê?" explanations (L4), voice warnings (L3).

## 2026-11-30 — Fresh files after a push (`js/fresh.js`)

Owner's phone kept showing the old game (no "Gravada" voice) right after the recorded-voice push: GitHub Pages sends
`Cache-Control: max-age=600`, so browsers reuse each file for up to 10 minutes, and a phone could even mix old and
new files. Now `js/fresh.js` (loaded last) runs ~0.3 s after load: for index.html and every same-site script /
stylesheet it compares the cached copy's ETag (`fetch` `force-cache`) with the server's (`no-cache`, a conditional
request: tiny 304 when unchanged, and it refreshes the cache). Any change → `location.reload()` once. Never during a
run (`G.state === 'play'`; the next start is fresh anyway), never from disk, at most once a minute (sessionStorage).
No version number to bump; new `<script>` tags are covered automatically. Browsers that ignore fetch cache modes
just never reload (same as before). Test: `test_fresh.py`. Not yet seen on the owner's iPhone.

## 2026-11-30 — L0 + L1: two directions (Estelar: English), plumbing only

Owner: wants a mode for Portuguese speakers learning English too, before Estação. Decisions: US English, same
address and code, title per direction (Estelar: Português / Estelar: English), the owner's Brazilian friend checks
the Portuguese text, L goes before C1. Plan `docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md`, design `LEARNING_DESIGN_EN.md`.
- `js/direction.js` (after the content files, before `js/save.js`): `window.ESTELAR_DIR` from `?lang=pt|en`, else
  localStorage `estelar_dir` (nothing writes it yet; L6), else `pt`. Keeps the original content as
  `ESTELAR_PACKS.pt`; for en, `ESTELAR_CONTENT` = the en pack with missing parts borrowed from pt.
- `content/en.js`: the en pack (only its facts for now: title, html lang, speech / help languages).
- `js/save.js`: `KEY` is `estelar_en_v1` in direction en; pt keeps `estelar_pt_v1`. No save-format change.
- Direction pt is unchanged: same files, title, key and text. Changed from the plan: the pt content files stay where
  they are (no `content/pt/` move) — less churn, same result.
- Tests: new `test_directions.py` (default pt; ?lang=en uses its own fresh save and leaves the pt save byte-identical;
  returning keeps both; unknown values fall back to pt; saved choice honoured, ?lang wins). ALL PASS.
- Not play-tested by hand. With `?lang=en` the game is still the Portuguese game (borrowed content) on a separate
  save; English content arrives in L3–L5. Known gap for L6: Exportar / Importar doesn't record the direction, so a pt
  file imported while playing en would land in the en save.

## 2026-11-30 — Recorded voice: every line, free offline Piper voice

Owner: the device voice still sounded robotic and not Brazilian after the voice-picker fix; chose Piper (free,
offline) over Azure. Owner heard samples of three pt-BR Piper voices (faber, cadu, jeff); built with **faber**
(switching = `python tools/make_voice.py --voices <folder> --voice pt_BR-cadu-medium`).
- `tools/make_voice.py` (dev tool; `pip install piper-tts lameenc`): lists every spoken line from the running game
  (`tests/voice_lines.py`: the real generators over every form until nothing new, plus comp halves, the cargo word,
  Testar), records the new ones with Piper, MP3 32 kbps mono → `voice/<hash>.mp3` (FNV-1a of the normalized line),
  `voice/index.js`, `voice/lines.tsv`; removes files for lines no longer said. Now 1,445 lines, 9.6 MB.
- `speak()` (audio.js): if every line in the list has a recording, play them from one reused `<audio>` (comp halves
  with a ~0.45 s pause; speed = Velocidade da fala), else the device voice as before. A file that fails to load or a
  blocked play() falls back to the device voice. `onplaying` marks the voice started (Ouvir safety net unchanged).
  The first tap of a run plays the line or a silent clip (`recUnlock`) so iPhone Safari allows later playback.
  `stopVoice()` replaces the three `speechSynthesis.cancel()` calls (end, pause, quit).
- Configurações → Voz: "Gravada — natural (recomendada)" first and on by default (`ST.rec`, new setting, default 1;
  settings merge defaults, so no save change); picking a device voice sets `rec` 0.
- `queueHush` runs only with the device voice, so recorded lines don't keep music / SFX ducked.
- Tests: new `test_voice.py`; `test_listen.py` sets `rec` 0 (it tests the device-voice path).
- Not verified on a real iPhone yet (playback in the first tap, and whether the old freeze when speech ends also
  happens when a recording ends; the `?perf` probe would show it). Note: `test_listen`'s "starts hidden" check can
  lose a 300 ms race with the ~250-370 ms arrive phase (also before this change: 2 of 6 starts); raised to 800 ms.

## 2026-11-30 — H2 slice 3: "Unidade completa!", the astronaut, a real Revisar pad

- A run that plays a unit's last unplayed step: the summary opens with a gold "🎉 Unidade completa!" banner (unit, name,
  stars) and a short star burst + the rank-up sound; its next button reads "Próxima unidade: Unidade N ▸". Back on the
  trail the unit card pops once (`unitCelebrate`, session only); a finished unit's card stays gold with "· ✓" and its
  Próxima card is highlighted. Replaying a step of an unfinished unit never celebrates. Burst / pop off in Leves and
  reduced motion. No save change.
- Fix (slice 1): a run started from the hub's Jogar returned to the game's recommended unit instead of the unit just
  played (`openMap` reset the unit when the map had not been opened yet); it now keeps a unit of that game.
- Revisar node looked broken (owner, iPhone): a flat 🔁 emoji lying on an empty octagon pad. Now its own picture from the
  owner's generator (review arrows standing on the octagon pedestal, `art/map/node_revisar.webp`, 400 px); `imgIcon` dropped.
- The astronaut mascot (owner's pictures, originals in `assets/mascot`): `mascot_idle` (thumbs up) floats left of a unit's
  first steps with a gentle bob; on a finished unit it is `mascot_cheer`; the cheering one also sits on the "Unidade
  completa!" banner. Decoration only (no pointer events); a missing picture just disappears; bob off in Leves / reduced
  motion. test_trail 4c covers the celebration; art, trail, mobile, hub PASS.

## 2026-11-30 — H2 slice 2: decluttered trail header, progress panel

- Owner on iPhone: the trail "still looks too cluttered". Header is now ◂ · game name · ⚙ (one row in portrait; was four).
- Rank, XP, this game's stars and Revisão de hoje moved into a progress panel (`#tprog`): a column on the right in
  landscape / desktop ("Seu progresso", "Revisão de hoje" + Revisar); one slim line above the unit card in portrait
  (rank, XP bar, ★, 🔁 n / ✓). Revisar opens Revisão de hoje as before; it glows when Jogar would pick a review.
- No Jogar on the trail any more: the glowing step is the recommendation (one tap opens it). Jogar stays on the hub.
- ‹ › sit at the sides of the unit card (portrait card ≈ 90 px tall); landscape keeps them under the picture with n / N.
- Prática livre moved into Painel (hub → Painel → Prática livre); Prática livre's Voltar returns to Painel, Painel's to
  the hub (the menu's own Painel button removed: it would have made a Painel ↔ Prática livre loop).
- Tests: trail / hub / mobile use the glowing step, Revisar and Painel instead of the map's Jogar and Prática livre
  buttons; new check that Painel ↔ Prática livre ↔ hub never loops. trail, mobile, hub, memory, save PASS.

## 2026-11-30 — Split index.html into css/ and js/game/ (no gameplay change)

- Styles moved to `css/game.css` (the one `url(art/…)` became `url(../art/…)`). The game script moved, unchanged
  line for line, into 11 plain scripts in `js/game/` by section, loaded in order by `index.html`: util, grammar,
  learner, trail, questions, audio, input, state, panel, render, screens. `index.html` is now markup only (~300 lines).
- The old single `{ 'use strict'; … }` block is gone, so the game's top-level names are now shared globals. Checked:
  none of the ~300 names collides with a browser global, and the other scripts (`js/*.js`, `content/*.js`) keep
  theirs inside their own wrappers. Rule (CLAUDE.md): while loading, a file may only call names from earlier files.
- Still opens by double-clicking `index.html`; no build step. `test_art.py` now also scans `css/` and `js/game/`.
- Tests: ALL PASS (the two `test_objects.py` Carga-map checks that failed earlier were fixed by a2177f3).

## 2026-11-30 — Voice picker: no iPhone joke voices, prefer Premium / Enhanced

Owner: the voice on mobile is "so bad". Likely cause: iPhones list joke voices (Eddy, Flo, Vovó…, all `eloquence`
in `voiceURI`) among pt-BR, often before Luciana; the old fallback took the first pt-BR voice, and the name checks
(Francisca Natural, Google) never match on iPhone. Now `voiceScore` ranks voices: pt-BR first, joke voices last,
then Premium > Enhanced / Aprimorada / Natural / Neural > Google, small bonus for Francisca / Luciana / Felipe. The
menu lists best first; a voice the player chose is kept. On iPhone with no Premium / Enhanced voice, the settings
note says how to download Luciana. Not verified on a real iPhone yet. Test: `test_listen.py` part 0.
Still open (not done): the silent keep-alive (`queueHush`) may keep music / SFX ducked all run on iPhone; recorded
neural voice (ROADMAP Later) is the real fix.

## 2026-11-30 — H2 slice 1: the unit screen; new logo, u6 / u8 planets, Aprender pedestal

- Each game's trail now shows **one unit at a time** (owner's mockup; plan `docs/plans/H2_UNIT_SCREEN_PLAN.md`), instead of
  the sideways space map. Unit card: planet picture (vector fallback), title + level, name, stars, progress bar (played /
  steps), ‹ n / N ›. Steps go down the screen in a zigzag (`unitLayout`, 150 px a row so pictures and labels never touch),
  route bright where played, ✓ badge + stars on played steps, the next step glows with the ship beside it. A Próxima card
  shows the next unit (no lock). Landscape / desktop: card on the left, steps scroll on the right; portrait: card on top.
- Which unit: the game's recommended step's unit; after a run, the run's unit; else the one last viewed (session only,
  `mapUnit`, never saved). Change unit: ‹ ›, ← → / PageUp / PageDown, LB / RB / D-pad ← →, a sideways touch swipe
  (> 50 px, mostly sideways), Próxima. ↑ ↓ / D-pad ↑ ↓ still walk the steps; menu navigation now skips disabled buttons.
  Slide between units off in Leves / reduced motion. Removed: the lane, sectors, sideways scroll / wheel / drag,
  `.unit-hit` / `.unit-h`. Header unchanged (slice 2 moves rank / Revisão into a side panel). No save change.
- Pictures from the owner's zip (`assets/zip_logo`): new ESTELAR//PT emblem logo (hub logo 96 px tall, 64 portrait), u6
  green ringed and u8 pink planets (600 px), Aprender node on the grey octagon pedestal (matches the others). Asteroid and
  orbital station kept in assets (not used now).
- Tests rewritten for one unit at a time (`test_trail` new section 4b: unit switching by every input, ends, ✓, stars,
  progress, swipe, run returns to its unit, Leves; `test_mobile`, `test_hub`, `test_art` walk units / use the unit card).
  test_trail, test_mobile, test_hub, test_art PASS; full suite to run before pushing.

## 2026-11-30 — Sharp pictures: unit planets, asteroids, home icons

- From the owner's zip (74 pictures, unpacked to `Documents/Estelar/assets/zip_in`): planets u1 Earth, u2 purple with
  gold ring (`planet_purple_ringed`), u3 desert (`planet_mars`), u4 ice (`planet_ice`, no ring now), u5 moon
  (`planet_moon`), u7 lava; 480–624 px. Belt asteroids (288/216/144 px). Painel / Configurações icons (bar chart, gear)
  on a dark rounded button (40 px icon in the 56 px button). Old files removed.
- Still old: u6 green ringed and u8 pink planets, the logo. Full suite ALL PASS.

## 2026-11-30 — Sharp pictures: Estação station, hangar, home pedestals, Revisar pad

- From the owner's new 1254–1672 px pictures (`assets/hires`): home Estação = the space station (540 px), home
  pedestals plain / lit (630 px), hangar backdrop (1672 px, quality 85), Revisar step = the octagon pad (400 px,
  drawn 100 px wide like the other steps, 🔁 on top). Full suite ALL PASS.

## 2026-11-30 — Sharp pictures: map steps, ship, home rocket and cargo satellite

- The owner generated single pictures at 1254 px with real transparency (kept in `Documents/Estelar/assets/hires`).
  Cleaned (the generator's faint haze removed), trimmed and sized ~4× their on-screen size: step nodes Aprender,
  Praticar, Ouvir, Escrever, Chefe (400–472 px), map ship (208 px), home rocket (540 px), cargo satellite on the
  home screen (600 px) and the map station (480 px). WebP quality 90. Same file names, no code change for these.
- The new ship is taller: drawn 46 px wide and lifted 16 px so it no longer covers the step below it.
- Still from the old sheets: Revisar pad, planets, pedestals, logo, icons, hangar. Full suite ALL PASS.

## 2026-11-30 — Art quality quick fix (owner: pictures blurrier than the sheets)

- **Cause:** the source sheets are screenshot-sized, so each picture is only 60–200 px wide; the map drew some of
  them larger than that, and an iPhone screen needs ~3× the pixels. Worst case: the sector washes (~200 px wide)
  stretched across 920 px tiles, the blurry blue behind the steps.
- **Fix:** sector washes removed (the map is back to its drawn background; `SECTORS[*].img` stays supported but
  only for pictures ~1800 px wide or more; the belt keeps its asteroid pictures via `rocks:true`). Every picture
  re-saved as lossless WebP (~740 KB total, was ~250 KB). The Revisar pad is drawn at its real size (82 px).
- **Still soft on iPhone:** planets and step nodes are 125–220 px, below the ~300 px a sharp iPhone needs. The real
  fix is bigger source pictures (one item per file, 512–1024 px, transparent); same names, no code change.
- The new gameplay sheet (ship states, lane labels, effects…) has the same limit; it is cut into
  `Documents/Estelar/assets/gameplay` (outside the repo) but not used until there are bigger versions.

## 2026-11-30 — Fix: a mouse click on an off-centre map step could be lost

- **Bug:** pressing a step focuses it before the click lands; the focus handler (`moveShip`) scrolled the map to
  centre that step, and when the scroll was instant the mouse-up landed on a different node, so nothing opened.
  `test_hub.py` section 3 failed every run on the owner's PC (also on the code before the art pass).
- **Fix:** a pointer press on a step sets `mapPress`; focus from that press moves the ship but doesn't scroll the
  map (`moveShip(id, instant, noScroll)`). Keyboard / controller focus still scrolls the map to the step.
- Full suite ALL PASS; `test_hub.py` 3/3 runs pass.

## 2026-11-30 — V1 art pass: hub and map use picture art

**Why:** the owner supplied painted sprite sheets (hub, map, nodes, planets, panels). A small pass now, layout
unchanged, so H2 (free-planet map) can reuse the pictures. No save change, no gameplay change.

**Done:**
- `art/` (32 WebP files, ~250 KB): `art/hub/` (rocket, cargo satellite, ringed planet, pedestals, logo, Painel /
  Configurações icons, hangar backdrop), `art/map/` (a node per step type, 8 planets + the cargo station, ship,
  four sector washes, asteroids). Cut from the owner's sheets; the Aprender node's baked-in stars were replaced
  with a plain pedestal front, and the Ouvir node's headband gap made transparent.
- Hub: places stand on pedestals (`img`, `accent` in `content/hub.js`; the recommended game's pedestal is lit),
  picture logo and icon buttons, hangar backdrop. Portrait list keeps the same pictures, smaller.
- Map: planets / stations from `look.img`, node pictures from `STEP_TYPES[*].img` (Revisar draws its 🔁 on a pad,
  `imgIcon`), the boss picture replaces the drawn mothership, sector washes (`SECTORS[*].img`, mirrored tiles faded
  at the edges), asteroid sprites in the belt, the lane drawn as a grey road, picture ship.
- Every picture falls back to the old vector drawing / text if it can't load (`.noimg`). Node pictures ignore the
  pointer, so the step buttons' hit boxes are unchanged. Leves: no node glows, no ship bob.
- New `tests/test_art.py`: every referenced picture exists and loads; fallbacks; hit boxes; Leves.

**Known issue (pre-existing, not from this pass):** `test_hub.py` section 3 failed on the unchanged code too
(a lost map click); fixed in the next entry.

## 2026-11-30 — test_perf fix on slower PCs; C1 plan drafted

- **test_perf.py** failed every run on the owner's Windows PC (first local run from Claude Code): the page's
  first frames after loading were ~120–130 ms, as slow as the test's own slow frame, so the test checked the wrong
  frame. Now it clears `window.__perf.worst` right before each frame it makes. Test-only; no game code changed.
  5/5 runs pass; full suite ALL PASS.
- **C1 plan drafted:** `docs/plans/C1_ESTACAO_PLAN.md`. Waiting for the owner's OK and three answers (crewmate
  name, round length, memory left alone in C1). Nothing built yet.

## 2026-11-30 — Project docs moved into the repo (work moves to Claude Code)

**Why:** the owner wants to work in Claude Code from the repo, so every session should find the rules and lead
state here rather than in the claude.ai Project. Docs only; no game code changed.

**Done:** `docs/PROJECT_INSTRUCTIONS.md` (the Project's instructions: roles, how to work, review format, handoff
rules; handoffs now go in `docs/handoffs/`, audits in `docs/audits/`). Copied `PROJECT_LEAD_HANDOFF.md` and
`DESIGN_LEAD_HANDOFF.md` to `docs/handoffs/` (each with a note that it predates `dd3128b`), `AUDIT_2026-11-28.md`
to `docs/audits/`, and `AUDIT_2026-11-27.md` + `EXPANSION_BRIEF.md` to `docs/history/`. CLAUDE.md points to them.
State is unchanged from the entry below: next is **C1 — Estação prototype**.

## 2026-11-29 — Freeze when the voice ends: fixed (owner confirmed); state for the next agent

**Result:** with the silent keep-alive (`queueHush`, commit 4ff1fe5) the owner's iPhone report showed no in-play
freezes (~70 s of play with the voice on; old rate ~1 per 30 s), and the owner says "it's working fine now".
Closed. Kept: `queueHush`, and the probe fields (bolhas / novas / 1ª imagem / voz / terminou / silêncio).
`audioSession 'playback'` stays removed.

**Small open item (not urgent):** one ~0.33 s freeze in every report ~2.3 s after a run starts (phase `arrive`,
before play mode, no voice yet). Not looked into.

**State for the next agent:** `main` = this commit; ALL PASS. Done today: Ouvir safety net (silence → text, touch
hint, first-time line, Mostrar texto), este ↔ esse variant (E12), probe fields, keep-alive. Nothing half-done, no
question to the owner open. Next on ROADMAP: **C1 — Estação prototype** (plan first, owner approves). Note for C1–C2:
E12 now treats este / esse as interchangeable, so Estação should contrast este / esse vs aquele, not este vs esse.

## 2026-11-29 — Try 2: silent keep-alive after each spoken sentence (undo 'playback')

**Evidence:** with the voice on, 9 in-play freezes (~0.32 s) in ~5 min, each as a spoken order ended. With
**Só texto** (owner's test, ~2 min of play): **none** in play. `audioSession.type='playback'` (try 1) didn't help
(owner: "blip still there"), so it is **undone**: the silent switch and other apps' music behave as before.

**Done** (owner chose option A; unproven on the iPhone)
- `queueHush` (index.html, `SPEECH`): during a run, each spoken sentence is followed by a silent utterance (volume 0,
  ~1 min), so the iPhone's voice never finishes mid-run. The next sentence cancels it (as before, `speak()` cancels
  whatever is queued), as do pause, quit and the end of the run. If it runs out it is queued again, unless it ended
  within 2 s (phone skipped it: no loop). Not in menus, not in Só texto.
- Risk: cancel() straight before speak() is the case that can drop a sentence on iPhone Safari; if that happens, the
  Ouvir safety net (text after ~2 s) still shows the order.
- Probe: the silent sentence is timed separately ("silêncio terminou …ms antes"), so the voice timings stay readable.

**Tests:** `test_listen.py` (silent sentence after a spoken one; replaced by the next; no re-queue after an instant
end; re-queue after > 2 s; stopped by pause; none in Só texto). `test_perf.py` (audio mode left alone). ALL PASS.

**Next (owner):** voice on (Texto + áudio), close and reopen the app, Zerar, Carga ~5 min, Copiar (still in the game),
paste. Fixed if the ~0.32 s in-play freezes are gone.

## 2026-11-29 — Try: one steady iPhone audio mode (freeze when the voice ends)

Owner: "try the fix" (instead of the Só texto test first). **Unproven on the iPhone; this is the experiment.**

**Done**
- `audioMode()` (index.html, `AUDIO`), called from `audioInit` (first tap / key / controller button): sets
  `navigator.audioSession.type = 'playback'` where Safari has it (16.4+); elsewhere nothing happens. Reason: with the
  default `'auto'` the phone switches audio around each spoken sentence, and the probe showed every freeze ~3.1–3.9 s
  after the voice started, i.e. as it ended.
- **Side effects (owner to judge):** the game is now heard with the ringer switch on silent (in-game volumes still
  apply; this also helps Ouvir on a silenced phone, cf. Fran), and other apps' music pauses while playing. If that's
  unwanted, the next try is `'ambient'`.
- Probe: the header shows `sessão de áudio …`; each freeze also shows when the voice last **finished**
  (`terminou …ms antes`), so the next report confirms or rules out the voice's end directly.

**Tests:** `test_perf.py` — a stubbed `navigator.audioSession` stays `auto` until the first tap, then `playback`; the
report shows it and times a voice that ends. Full suite: ALL PASS.

**Next (owner):** close and reopen the app, Zerar, Carga ~5 min with the voice on, Copiar, paste. Fixed if the
~0.32 s freezes are gone (or no longer follow `terminou`).

## 2026-11-29 — Stutter probe: what the game was doing just before each freeze

**Owner's report** (Home Screen app, iPhone, Carga, ~37 min): 8 freezes of 314–324 ms in play mode, about one every
4–5 min. Each one: game script 0–1 ms, no save, no speech call, no DOM change, no finger movement ("dedo 0"), the last
touch mostly 4–5 s earlier; phases `active` / `resolved`, never `arrive` (when the voice starts). The 57 s–20 min
lines were outside a run (app in the background); the 331 ms one was a rotation. So: the browser itself stops drawing;
not our script, the save, the voice call or the finger (the drag fix holds). Owner: "it seems to happen when more
bubbles are coming in." Suspect (not proven): a bubble picture being handed to the iPhone's graphics chip again.

**Done** (`js/perf.js` only; no gameplay change, still inert without `?perf` / the hidden switch). Each slow frame now
also records, on a second line of the report: `bolhas` (objects on screen), `novas` (new objects since the frame
before, and how long before the freeze the last one appeared), `1ª imagem` (pictures drawn for the first time:
`drawImage` sources never seen before), `canvas novo` (canvases created; the game makes one per emoji, once), `voz`
(how long before the freeze the voice last started, and whether it was still speaking), and `há …ms` after the
phase (time since the phase changed, e.g. just after an answer).

**Tests:** `test_perf.py` — without the probe `createElement` / `drawImage` stay native; a slow frame right after a
new bubble and a never-drawn picture shows them; the report has the new fields. Full suite: ALL PASS.

**Next (owner):** Home Screen icon, meter on, Zerar, play Carga ~5 min, Copiar, paste. Then fix what it points to
(if pictures: one picture atlas built at run start).

**Owner's report with the new fields** (Carga, 290 s, Home Screen app): 9 in-play freezes of 313–328 ms (+1 of 479 ms).
In every one: `1ª imagem 0`, `canvas novo 0` (not pictures), `novas 0` (no bubble had just come in; last one 33–667 ms
earlier, i.e. random), not speaking at the time, and **the voice had started 3.1–3.9 s before, every time** (phases
active / retry / resolved; the order's sentence is ~2–3 s long). So the freeze lines up with the **end** of the
spoken order, not its start (why the earlier "voice start" check found nothing). Likely: iOS switching audio back
after speech (the game's WebAudio music/SFX are ducked while the voice speaks). Not proven. Next: owner plays 5 min
with Só texto; if the freezes stop, fix ideas: `navigator.audioSession.type` (Safari 16.4+), or not ducking / pausing
the WebAudio graph around speech.

## 2026-11-29 — Ouvir can't get you stuck; este ↔ esse counts as right (small job before C1)

**Tester feedback (Fran, iPhone Safari, Carga · Unidade 0 · Ouvir, question 1):** the screen only said "Ouça a instrução —
R / Y para repetir", no voice played, and she didn't know what to do. Later she could hear it. Cause unknown (muted
phone, volume, or Safari blocking speech); not guessed. She liked hearing the full sentence after answering: kept as is.

**Done** (no save-format change; `S.meta.ouvirTold` is a new optional flag like `missTips`)
1. **Silence detection.** If an Ouvir question's voice doesn't fire `onstart` within ~2 s (`TTS.silenceMs`), the text
   appears by itself with "Sem som? O texto apareceu." Replaying (🔊 / R / Y) is watched the same way.
   - The tap that starts a run already speaks the first question; if that question isn't spoken (text mode, write
     first), a silent utterance primes speech once per page (`primeSpeech`), so Safari allows later speech.
   - `speak()` no longer calls `cancel()` when nothing is queued (on iPhone Safari a speak() right after cancel() is
     sometimes dropped), and resumes a paused synthesizer. Not claimed as Fran's cause.
   - A muted phone or zero volume probably still fires `onstart`; item 3's button is the safety net there.
2. **Touch hint** says "Toque 🔊 para ouvir de novo" (the 🔊 button). Keyboard / controller keep "R / Y para repetir".
3. **First Ouvir run** shows one line under the prompt: Carga "Ouça e voe até o que pedirem" (Atirador: "Ouça e atire
   na palavra que falta" / "Ouça e faça o que pedirem", since its orders aren't all "fly to"). Once per save.
   **"Mostrar texto"** button under the prompt while the text is hidden (touch tap, keyboard **T**, controller **LB**;
   the key hint switches to LB with a controller). Using it counts like a hint: a right answer gets no memory credit
   (M3 rule). The automatic reveal in item 1 counts the same way (the text was on screen before answering).
4. **este ↔ esse (owner decision, after native-speaker feedback).** Choosing an *ess-* form where the *est-* form is
   expected, or the other way round (same preposition, gender and, in orders, the same noun; `isVariant`), counts as
   right for the run (score, combo, XP, stars), shows "✔ Nesse também vale · a frase usa neste", is logged
   `r:'variant'` and changes no memory, stats or confusions either way. *Este / esse* vs *aquele* is scored as before.
   The est- / ess- "Por quê?" texts and the "why not the others" line say both are fine; LEARNING_DESIGN E12 updated.

**Tests:** new `test_listen.py` (simulated voice that never starts vs one that starts, priming, hints on touch /
keyboard / controller, first-time line, Mostrar texto by button / T / LB with no memory credit, variant rules, variant
run credit and log, aquele still wrong, Por quê? text). Full suite: ALL PASS.

**To check on the iPhone:** Carga · Unidade 0 · Ouvir with the ringer switch on silent, then with volume up.

## 2026-11-29 — Fix: Enter after a written answer was sometimes lost (flaky `test_objects.py`)

**Report (Project Lead):** `test_objects.py` failed 3 runs in 9 on `a761e9f` (0 in 5 on `37573fa`). It crashed at line 87,
hiding the failures at lines 84–85: after a correct typed answer, the second Enter ("Reconstruir e pegar") didn't close
the write screen.

**Cause (measured, not from H3a's code):** `writeSubmit` hides the input and moves focus to the result button only
20 ms later (`setTimeout`). The write screen's key handler acted on Enter only while the input had focus. A second Enter
in those 20 ms found focus on the page body and was dropped. A probe caught it: in 1 run of 8 the second Enter came
6 ms after the first, with focus on BODY, and the write screen stayed open. That matches the report.
- The suspects from H3a were ruled out: focus was never on a hidden hub button. H3a only shifted the test's timing.
- Players hit the same bug whenever focus wasn't on the button, for example after clicking elsewhere on the result.

**Fix** (`index.html`, write screen only):
- While the result shows, Enter continues (`closeWrite`) wherever the focus is.
- A held Enter (key repeat) doesn't skip the result.
- The result button gets focus at once, not 20 ms later.

**Tests**
- `test_objects.py` now prints its failures before any crash.
- New regression check: a repeated Enter keeps the result; a blurred focus plus Enter still continues. On the old
  code it fails every run.
- 10 runs in a row: 10 PASS. Full suite: ALL PASS.
- Real keyboard check (keyboard-only from the hub): Jogar → Carga → write.
  - Correct answer, then Enter at human speed: continues.
  - Wrong answer, then an immediate second Enter: continues.
  - The Escrever step ("Pegar"): continues.

## 2026-11-29 — H3a: choose your game (hub home screen)

**Why:** the owner couldn't tell which game a step would start (the map mixed Atirador and Carga units).

**Done** (no save-format change, no gameplay change)
- **Hub = new home screen** (`#s-hub`). It shows three places from `content/hub.js`, each with its icon, name, one-line
  rule and stars: **Atirador** (grammar), **Carga** (words) and **Estação**. Estação says "Em breve": tapping it shows a
  toast and starts nothing. Also a big **▶ JOGAR** that names the game and step it starts ("📦 Carga · Unidade 0 · Aprender"),
  and small Painel / Configurações icons.
  - Landscape: places side by side, vector drawings, a gentle float and the Jogar pulse (both off in Leves and with
    reduced motion).
  - Portrait: Jogar on top, then a list.
  - The markup lives in its own file, `js/hub.js` (pure; audit N9). index.html only wires the clicks.
- **Each place opens the map showing only its game's units.** `renderTrail` filters by `mapGame`, and sectors with
  no units of that game are dropped. The header has "◂ Início" (Esc / controller B go back too) and the game's name.
- **Every step card names its game** (icon, name, rule). So does the run's label in the HUD, also for runs Jogar starts.
- **A finished or quit run goes back to its game's map** (`runGame()`). The summary's map button reads "Mapa · Atirador".
  Prática livre runs still return to Prática livre, which stays reachable from every map.
- **Kept inside one game** (needed so a map never starts the other game):
  - A map's own Jogar plays that game's recommendation (`recommend(game)`: same rules, that game's units only;
    its Revisão when that game alone has enough due).
  - The summary's "Próximo" is the next step of the same game. It used to be the next step on the mixed path:
    after u4's boss, Carga 3.
  - The hub's Jogar keeps the overall recommendation, unchanged.
- The backup reminder also fires on the hub (still once per session).
- The map header was tightened (smaller title, rank text may wrap) so Início fits on one row.

**Tests:** ALL PASS.
- New `test_hub.py` (see CLAUDE.md).
- Updated for the hub as home: smoke, mobile (portrait hub list fits, landscape hub fits, maps opened per game),
  trail (each map shows only its game's steps, quit returns to the game's map, the next step stays in the game, both
  headers fit on one row), objects, memory and perf (they open the Carga map first).

**Known limitations**
- Revisão on a map still offers both games (unchanged screen).
- The maps are still today's A4 layout, filtered. Per-game free-planet maps are H2.

## 2026-11-29 — Decision: choose-your-game hub (H3a) before Estação; M3 closed

Owner, after play-testing: game selection is unclear. The trail mixes Atirador and Carga units and nothing
says which game a step starts, and the planned hub (Hangar = "the shooter games") would not have fixed that.
**Decisions:** new thin slice **H3a** next: a home screen with three places (Atirador, Carga, Estação "Em breve")
plus Jogar; each place opens the map filtered to that game; every step card names its game. Then C1, then H2
(one map per game), H3b (Estação on the hub), H4. Reverses the 2026-11-28 "C1 first" for this one slice.
**M3 closed.** The iPhone stalls (~0.3 s during drags) stay an open issue: play mode helped the cause it could
reach; the next test (voice off: Só texto, Zerar, 2 min, Copiar) is the owner's, and the fix will be its own
small job. The position-based tap tolerance (wrong diagnosis, see the M3 entries) is kept: tested and harmless.

## 2026-11-29 — M3: unit picture / label / ship open the next step (the real Carga problem); wrong diagnosis corrected

**Correction to the previous entry ("map taps fixed on iPhone").** That fix was built on a **wrong diagnosis.** I read the
probe's `path → path` taps as an iPhone hit-testing bug (taps meant for step buttons delivered to the map background) and
didn't ask what exactly was being tapped. The owner's next report showed the same on the **laptop**, and his screenshot
showed what he taps: the **Carga perdida satellite and its label card**, which have never been tappable. Only the round
step circles were, and those open fine on both devices. There was no iPhone bug. Lesson: with a tap problem, first ask
for (or render) exactly what is tapped; the probe's taps were 34–73 px from any step circle, which pointed at this.
What happens to that code: the position-based handler (`stepAt`) is kept as finger tolerance (a tap within 24 px of a
step circle opens it; swipes, long presses and empty space don't; the follow-up click is swallowed once), with its
comment, CLAUDE.md, ROADMAP and test comments corrected. It can be removed if the owner prefers less code.

**Fix** (`index.html`, map only; keyboard and controller navigation unchanged):
- Each unit gets a round tap area over its picture (satellite / station / planet, `.unit-hit`, 120 px), and its label
  card (`.unit-h`) is tappable: both open the unit's **next step** (`openUnit`: the first step not played yet, else the
  first step). The ship marker is tappable too and opens the step it sits on. They are plain elements with a click
  handler and `cursor:pointer` (iPhone delivers taps to them), not extra buttons, so D-pad / Tab still move between
  the step buttons only. The tap areas sit under the step circles and never cover one (tested).

**Tests** — ALL PASS.
- `test_trail.py`: clicking the Carga perdida satellite opens its first step; after two steps are played the label card
  opens the third; the Carga 2 picture opens a Carga 2 step; the ship opens its step; no run starts by itself; no step
  circle is covered by another element. Fails on the old code.
- `test_mobile.py`: a finger tap on the Carga perdida satellite opens its step card, portrait and landscape.
- `test_perf.py`: the "overlay flags errors" check waited a fixed 0.2 s for an overlay that redraws once a second (passed
  by luck before); it now waits for the flag.

## 2026-11-29 — M3: map taps "fixed" on iPhone — WRONG DIAGNOSIS, see the correction above (+ probe tap trace)

**Owner:** Carga could never be started on the iPhone ("tapping a Carga unit or step on the map does nothing; it never
worked"); the shooter was played via ▶ Jogar. `?perf` report (Home Screen app, portrait 402×812): the taps reached
`path` / `s-trail` (the map background and the trail screen), not the step button under the finger. In Chromium
emulation (portrait and landscape) every step button is hit at its centre and edges, so this is iPhone-only: WebKit
hit-testing of taps in a sideways-scrolling map inside the scaled (transformed) stage. The finger's position is still
right; only the element picked under it is wrong.

**Fix** (`index.html`, map only):
- A short touch tap on the map (≤ 10 px movement, ≤ 0.6 s) is resolved by `stepAt(x, y)`: the finger's position against
  the step buttons' on-screen boxes (what the player sees), within 24 px of a button. Swipes and long presses don't
  count, empty space does nothing, controls outside the map (Jogar, Revisão, menu, ⚙) keep their normal behaviour.
- The browser's own click that follows that finger-up at the same spot (≤ 12 px, ≤ 0.4 s) is swallowed once, so the step
  can't open twice and the click can't hit the card that just opened (e.g. Começar). Other taps are untouched (an
  earlier 0.7 s blanket block also swallowed a quick Voltar tap; caught by the existing mobile test).
- Mouse, keyboard and controller are unchanged (they still use the button's click / focus).

**Probe** (`js/perf.js`): the report adds `toques:` (last 6 taps: position, what the browser reported under the finger at
down → up, movement, duration, and whether a step card opened, with its title) and `erros:` (last 5 JavaScript errors
with file:line); the overlay flags errors.

**Stalls (owner's Home Screen app reports):** no longer tied to touches: ~0.32 s, rare (3–7 in 80 s), the last touch 0.6–16 s
earlier, at order / answer moments (`arrive`, `retry`, `resolved`). Unchanged with sound effects and music off, and with
light graphics (canvas 1024×576), so not WebAudio and not drawing. Next suspect: the spoken voice (its start is async;
the probe only times the call). Owner's next test: Modo de prática → Só texto.

**Tests** — ALL PASS.
- `test_mobile.py` (portrait 402×812 and landscape 750×402): a tap delivered to the map background (the iPhone bug)
  opens the step under the finger, for a Carga step, a Carga 2 step and a shooter step; a swipe and an empty spot open
  nothing; a real tap opens the card without starting the run, Começar then starts it; Jogar still starts the
  recommended run. The 6 bug-tap cases fail on the old code.
- `test_perf.py`: on a touch screen the report lists the tap (step, card opened) and a thrown error; the overlay flags it.

## 2026-11-28 — M3: stutter fix (play mode) + probe for the Home Screen app

Owner's `?perf` report (Firefox on iPhone, Safari tab, 750×322 at 3×, 52 s): median frame 17 ms; six stalls of
314–329 ms, five during a drag (`dedo 1`), each with **script 0–1 ms, save 0 (save 10 KB, log 11), speech 0,
viewport 0, canvas 0, DOM 0, particles 0**. So not the save (the M3 suspect), not speech, not resizing: the browser
stops drawing for a fixed ~0.32 s while the finger moves, which looks like a system timer, typically gesture
recognition (is this drag a scroll, zoom, double-tap or edge swipe?). Owner: the stutter happens in every way he
plays (Firefox, Safari, Home Screen icon). Plan approved (items 1–4 + hidden switch).

**Fix** (`index.html`; touch and CSS only, no gameplay change)
- **Play mode** `setPlaying()`, set by `showScreen` (no screen shown while a run is on): `html.playing` gives the whole
  page `touch-action:none`, no overscroll, no text selection / callout. Before, only the steering layer had
  `touch-action:none`; touches on the black bars beside the stage (≈ 89 px each side at 750×322), the page or the
  panel still went to the browser's gesture recognizers. Menus, the map, the pause screen and portrait menus keep
  normal touch handling. The Por quê? box keeps `touch-action:pan-y` so it still scrolls during play.
- The page-wide non-passive `touchmove` listener (pinch guard) is **removed during play** and added back in menus: a
  non-passive listener makes iOS hold every finger move until the page answers. Pinch stays blocked during play by
  the existing `gesturestart` handler and `touch-action:none`.
- **Drag from the black bars**: a finger that comes down beside the stage now steers too (before: nothing, or the
  browser). Drag move / end also run at page level (they are idempotent), so a drag keeps steering when the finger
  slides over the panel.

**Probe** (`js/perf.js`)
- Per slow frame also: page scroll events, new touches, and `toque` = ms from the last finger-down to the start of
  the stall and where it came down (stage / bar / ui); a note when the frame was not in play mode; the report says
  whether `?perf` or the hidden switch turned the probe on.
- **Hidden switch** for the Home Screen app (it always opens without `?perf`): 5 taps within 3 s on the
  *Configurações* title turn the probe on (toast "Medição de travadas LIGADA — feche e abra o jogo"); 5 more turn it
  off. A `localStorage` flag (`estelar_perf`); it touches nothing else.

**Tests** — ALL PASS.
- `test_mobile.py` (owner's size 750×322): menus have normal touch handling and the pinch guard; during play the page
  has `touch-action:none`, no blocking `touchmove` listener (CDP listener list) but `gesturestart` still blocked;
  the Por quê? box is `pan-y`; a **real CDP touch drag starting in the left black bar steers the ship**; Esc pause →
  normal handling, Continuar → play mode again; quitting restores the menus. Checked that these fail on the old code
  (bar drag: ship did not move).
- `test_perf.py`: report has the new fields; 4 taps do nothing, 5 switch on (toast, flag only, no other storage
  change), reopening without `?perf` runs the probe, 5 more switch off, reopening is fully inert again.

**Next (owner):** from the Home Screen icon, open Configurações, tap its title 5 times, close and reopen the game,
play Carga ~2 minutes, tap Copiar, send the text. If 0.3 s stalls remain with `toque … stage` and nothing else, the
next suspects are WebKit's own touch handling of the canvas page (e.g. a passive-only listener setup or pointer
events vs touch events), measured the same way.

## 2026-11-28 — M3: audit fixes (N1, N2, N3 a/b, N6) + stutter probe

Plan approved by the owner (hinted Carga orders, the once-per-session backup toast, the live `?perf` probe).
No save-format change: `S.meta.lastExport` is an optional field like `touchHinted`; old saves read it as "never".

**N1 — hinted answers and "known"** (`js/memory.js`, `index.html`)
- `review(m, ok, t, hinted)`: a right answer given while the answer is on screen changes only `last` (no streak,
  no growth). A wrong answer counts the same, hinted or not.
- `q.hinted` is set for fill-the-gap at hint tier 0 (the parts `em + essa`, or the gloss), Carga orders while the
  English word shows, and every question in an Aprender step (`hint:'easy'`). Writing (Carga) is recall: never hinted.
- New `MEM.known(m)` = interval > 1 day, i.e. the item survived one real, on-time review a day or more after it
  left learning. Effect: a word needs about 6 right answers in Carga before it can graduate (the English hint goes at
  box 4), and a unit is skipped by Jogar only after a real review on a later day.
**N2 — one rule for "known":** `knownForm` = `MEM.known`, used by the Jogar skip, the Dominado toast (now when an item
first becomes known), the Painel's *Dominadas* list and "em memória" count, the Memória column ("1ª revisão" while
an item waits for its first real review), the boss step's extra weak forms, Treinar pontos fracos and the smaller XP
for known items. The box stays for hint tiers, the campaign (unlocking, level cards, structure picker) and the base
practice weight. Rule written in LEARNING_DESIGN ("Current learner model"); E3 updated.
**Owner's save:** units that were skipped as "known" after quick right answers come back in Jogar until a real
review passes; nothing is lost (stats, box, memory and stars untouched).

**N6 — recommendation** (`recommend()` / `nextStep()`, comment in `content/trail.js`)
- Rule 1: Revisão when the *total* due across both games is ≥ `reviewDue` (5). One Revisão is one game: the one with
  more due; a tie goes to the game of the unit played most recently.
- Rule 3: units after the one played most recently first, then wrapping round to earlier ones (still skipping known
  units). So a 0-star step left in unit 1 no longer comes before unit 6 after finishing unit 5.

**N3 — iPhone progress** (`index.html`)
- (a) iPhone Safari hint (Prática livre) and Como jogar: play from the Home Screen icon; a Safari tab may lose progress
  after 7 days without opening the game; Safari and the icon keep separate progress (Exportar / Importar to move it).
- (b) Export stamps `S.meta.lastExport` (restored if the export fails; the exported file carries its own date). Painel:
  "💾 Último backup: hoje / ontem / há N dias / nunca", in yellow with a short nudge when due. Due = 7+ days, or never
  exported after 30+ answers. When due, one toast per page session as the map opens ("… Painel › Exportar progresso").

**iPhone stutter (~0.25 s when collecting bubbles or moving fast) — measured, not fixed yet**
- Chromium profile of a real Carga run with a full save (3,000-entry log, 418 KB): collecting = `answer → resolve →
  record → save()` + panel/HUD DOM updates; ~0.9 s later the next order is spoken (`speechSynthesis.cancel + speak`).
  Fast movement = bumps (bounce: sound only) and deliberate-looking touches (wrong answer: save + panel).

  | Chromium | collect handler median / max | of which save | save, empty log |
  |---|---|---|---|
  | normal CPU | 5.8 / 14.7 ms | 4.7 ms | 0.2 ms |
  | CPU 4× slower | 21 / 57 ms | 14.4 ms | 0.4 ms |

  Saving is most of the collect work and grows with the log, but nothing in Chromium comes near 250 ms. No canvas
  blur (glow is faked), sound and particles are cheap. Safari-only suspects that Chromium can't show: speech start,
  Safari's `localStorage` write cost, and (in a Safari tab) toolbar resizes re-running `fit()` and resizing the canvas.
  Playwright's WebKit can't be downloaded in the build environment.
- **Probe:** `js/perf.js`, loaded first, does nothing unless the address has `?perf`. With it: every frame's gap split
  into game script vs the rest, and per slow frame (> 50 ms) the saves (ms, KB), speech ms, viewport resizes, canvas
  size changes, finger moves, panel/toast DOM changes, answers and particles. Small overlay (touches pass through);
  **Copiar** copies a text report. Checked in a throttled Carga run: it attributes a 150 ms answer frame to a 26 ms
  save of 418 KB + 13 panel changes, and caught the auto switch to light graphics resizing the canvas.
- **Next (owner):** open `https://patrickcharlesflynn.com/estelar-pt/?perf` in Safari on the iPhone, play Carga ~2 minutes
  collecting bubbles and moving fast, tap Copiar, send the text. The fix follows those numbers (M3 stays 🔜).
  The Home Screen app always opens without `?perf` (manifest `start_url`), so the probe runs in Safari only for now.

**Tests** — ALL PASS (9 suites).
- `test_memory.py`: hinted answers don't build a streak or graduate (fake clock), a hinted miss still counts, known =
  one real review; in play, a tier-0 question is hinted and its right answer leaves memory untouched (stats and box
  move), a tier-1 one counts; a whole Aprender run never makes unit 1's forms known; the Dominado toast fires on the
  first real review and not for a box-mastered form without memory; Memória column "1ª revisão" vs "em memória"
  matches *Dominadas*. Checked that these fail with the old game code.
- `test_trail.py`: known units (memory) skipped, box-only and just-graduated words not known; unit 1 finished → unit 2;
  unit 5 finished with a 0-star step in unit 1 → unit 6; last unit → wraps to Unidade 0; 4 + 4 due → Revisão, tie →
  most recent game, more due wins; export records its date (file too); backup line and once-per-session nudge
  (never / 8 days / 3 days / old save without the field). Checked that the N6 cases fail with the old code.
- `test_mobile.py`: iPhone Safari user agent → the hint explains the icon and backups.
- New `test_perf.py`: without `?perf` nothing is wrapped or shown; with it, a 140 ms script frame and a 418 KB save are
  attributed, the report is complete, Zerar clears, and the game still records answers.
- Screens checked on iPhone sizes (landscape and portrait): the longer iPhone hint, the Painel backup line, the
  compact probe overlay during play.

## 2026-11-28 — Decision: audit fixes, then Estação prototype before the map

Second project audit (`AUDIT_2026-11-28.md`, project file): healthy with minor concerns; main finding N1
(an item counts as known after two quick, possibly hinted right answers, and Jogar skips its unit).
Owner's iPhone test: works; ~0.25 s stutter when collecting bubbles or moving fast; the status bar does not
cover the portrait header; the portrait map leaves much of the screen empty.
**Decisions:** new milestone M3 (N1, N2, N3 a/b, N6, the stutter). Then C1 (Estação prototype) before H2–H4
(audit N5). Order: M3 → C1 → H2 → H3 → H4 → S → C2–C7 → R → T → AL → B.
The stale `maintenance/audit-fixes` branch is to be deleted by the owner on GitHub (sessions can't delete branches).

## 2026-11-28 — H1: No locks + one recommended session

Logic on today's A4 map; no save-format change (everything is derived from `trail.steps`, `forms`, memory and the
log). Plan approved by the owner with two changes: the level badges below, and rule 3 skipping known units.

**No locks** (`index.html`, `content/trail.js`)
- Removed `unitOpen`, `stepOpen`, `unitReached`, `unplayed`, `prevGrammar`, `bossPassed`: every unit and step is open.
  Hex fog, 🔒, "bloqueado", dimmed planets, lock styles and the "Termine o passo anterior…" toast are gone.
- Bosses still give stars and XP but open nothing: `completeStep` no longer returns `opened`; the summary's
  "Unidade N aberta!" message and toast are gone. A failed boss still says it needs 70 %. "Próximo" on the summary is
  always the next step on the path (also across units).
- `S.unlocked` is untouched in the save; campaign mode (Prática livre) still raises it, but nothing on the map reads it.
  Level select: no "bloqueado" tag; the sub-text says every level is open.
- Revisão de hoje now draws from every unit (only words already met can be due, so in practice nothing changes).
- Texts: boss description (`trail.js`), Como jogar trail paragraph, step labels for screen readers ("recomendado").

**Recommendation** — `recommend()` / `nextStep()`; threshold `RECOMMEND.reviewDue` (5) in `content/trail.js`.
1. Revisão de hoje when one game (words / grammar) has ≥ `reviewDue` items due (the game with more).
2. Else the next unplayed step of the unit played most recently: newest log entry with a step id (also catches a
   step quit midway) or newest finished step (`trail.steps[id].last`).
3. Else the first step without a star in the first unit (learning order) that has one, **skipping units whose
   forms are all known** (mastered, or in memory with an interval > 0). Fallback: the step with the fewest stars.
- `curStep` = `nextStep` (ship, focus, "próximo"). The recommended planet gets a glow ring; when the recommendation
  is a review, the Revisão button pulses instead.
- **▶ Jogar** in the map header starts it in one tap; its small line says what (e.g. "Unidade 1 · Ouvir",
  "Revisão · 7 estruturas"). Keyboard / controller reach it like any header button (D-pad up from the first step).
- To keep the header on one row at 1280 px: "Revisão de hoje" button shows "🔁 Revisão" (full name kept as its
  label for screen readers), Prática livre sub-line "Níveis, painel", slightly smaller header gaps.

**Level badges:** `cefr` per unit — A1 = u0, u1–u6, c2, c3; A2 = u7, u8; no B1 yet (LEARNING_DESIGN coverage map).
Shown on the unit tag (e.g. "UNIDADE 0 · A1"); H2 draws them properly.

**Motion:** new `prefers-reduced-motion` rule turns off the map animations (ship bob, twinkle, pulse, glow) and the
smooth map scroll, like `Gráficos: Leves`.

**Tests** — ALL PASS.
- `test_trail.py`: gating tests replaced by "everything open" (no lock / fog / bloqueado; a late boss starts straight
  away; bosses open nothing); new recommendation cases: new player → u0-aprender-1, mid-unit → next unplayed step,
  most recent unit from the log wins, finished unit → rule 3, Jogar starts the step, `reviewDue − 1` due → step and
  `reviewDue` due → Revisão (Jogar starts it); **known units skipped** (Unidade 0 all mastered / in memory →
  u1-aprender; one word still learning keeps Unidade 0; units 0 and 1 known → u2-aprender; checked that it fails
  without the skip rule); a v4 save keeps every star, XP, campaign level and form/memory value after loading,
  drawing the map and asking for the recommendation.
- `test_content.py`: every unit has a valid `cefr`, badges never go down along the path, `reviewDue` valid.
- `test_save.py` (v2 → no locks, campaign level kept), `test_objects.py`, `test_memory.py` (a due word from a later
  cargo unit now appears in Revisão): updated for the no-locks rule.
- Play-tested (Playwright, desktop + phone sizes): Jogar → full run → summary, campaign run, level select,
  settings, dashboard, controller (D-pad to Jogar, A starts), Leves and reduced motion (no animations),
  landscape and portrait phone map header.

**Note for the owner:** a player who only ever played the old campaign (no step history, Unidade 0 words never
seen) is still sent to Unidade 0, because those words are new to them. Units they already know are skipped.

## 2026-11-28 — M2: Maintenance (audit fixes)

From the project audit (2026-11-27). No new features, no gameplay change, no save-format change. These fixes were
first made on an old local copy (before Milestone A) that was deleted, then redone on the A4 code in a branch
(`maintenance/audit-fixes`); applied to `main` on top of the direction docs, and the branch deleted.

**Content** (`content/shooter-pt.js`)
- E8: *Não sei nada disso* note "nada de = nothing about" → "saber de = to know about".
- E9: *Afaste-se* → everyday *Se afaste* in frame D4 and the daquilo sentence; the note keeps *Afaste-se* as the
  formal / written form.
  Checked: the D4 key uses the frame id (unchanged). The daquilo sentence's key (`N:` + text) changes, but sentence
  keys are only used inside a session (repeat avoidance, retest) and in the attempt log, which nothing reads back.
  Memory (`forms[f].m`, `js/memory.js`) and all stats are keyed by form, so saves are unaffected.
- E13: "believe in" glosses fixed: "I don't believe that", "I believe this", "I don't believe what he said";
  notes "acreditar em = to believe (a claim) / believe in".
- E12 (este vs esse): the est- and ess- "Por quê?" texts (`FAMTIP`) and the "Why not the others?" line in
  `index.html` for an est-/ess- mix-up now say this is the textbook / written contrast the game checks and that
  everyday speech often uses *esse* for both (the aquel- line is unchanged). `FAMS.desc` is left as is: it feeds
  the one-line feedback label, which was deliberately kept to one line. Scoring unchanged.

**Visible save failures** (`index.html`)
- `save()` no longer swallows a failed `localStorage` write silently: play continues, and on the first failure in
  a page session one toast says the progress wasn't saved and suggests *Exportar progresso*. Never more than once
  per session. Test: `test_save.py` case 5 forces `setItem` to throw (from a run and from settings) and checks
  exactly one toast, no JS errors, settings still applied, saving resumes when storage works, and no second toast
  on a later failure. Verified it fails on the old `save()`.
- Toasts were drawn *under* menu screens (`#toasts` came earlier in the page than the screens, no z-index), so
  a toast shown in a menu was nearly invisible behind the screen background. This affected existing menu
  toasts too (Progresso exportado, Termine o passo anterior, import errors). `#toasts` now has `z-index:30`
  (above screens and the write screen, below the Gire o celular overlay). Visible change: menu toasts are
  now readable. Checked by screenshot on desktop and a landscape phone size.

**Dead code removed** (`index.html`), each confirmed unused: `shootHeld`; `fpsAcc`, `fpsN` (`lastT` kept, it is
used); the empty `<span id="fps">` in the HUD; the never-true `(o.kind==='pod'&&false)` branch and the empty
`if(o.kind==='asteroid'&&!o.verts){}` after it; in `endRun`, `speechSynthesis&&TTS.ok&&…` → `TTS.ok&&…` (no
ReferenceError where the API is missing). There is only one `<div id="toasts">`, so nothing to remove there.
No behaviour or random-number change (the removed branch never ran, so it never called `rnd()`).

**Docs:** LEARNING_DESIGN E8, E9, E13 done; E12 explained (scoring unchanged). ROADMAP: M2 ✅, H1 🔜.
The roadmap also listed "the duplicate `#toasts` div": there is only one, so nothing was removed.

**Test fix (approved):** `test_objects.py` "bubbles are not flowing" failed about 1 run in 5 on unchanged `main`.
It compared the lowest bubble 0.8 s apart; when one bubble left the bottom and another entered in that window,
the count stayed the same and the check failed although the stream was moving. It now follows the same bubbles
(by object identity) across both snapshots and checks that they moved down. Test-only change.

**Tests:** `python tests/run_all.py` ALL PASS before and after. Explainer texts also checked by rendering them.

**Owner decisions still open:** este / esse scoring in the shooter (E12); touch rule for new modes (audit F5).
## 2026-11-27 — Direction: hub, free planets, game lineup A1–B1 (docs only)

Design discussion with the owner; docs updated by the project lead. No code changed.
**Decisions**
- **Audience:** anyone learning Brazilian Portuguese, A1–B1 first (B2 later); a supplement to Duolingo and
  classes, not a course. **Target:** iPhone web / Home Screen app at no cost; native wrapper later. The owner
  stays the first test case; the focus rules stay.
- **Home:** StarCraft-style hub (Hangar = shooter games, Estação "Em breve"), one-tap Jogar, small Painel /
  Configurações icons. **Map:** free planets, one per topic, distance = level (A1 / A2 / B1), cargo units as
  stations; **no locks**; the recommended planet glows and is what Jogar starts. A4's art, saves and memory kept.
- **Game 2: Estação** (approved): Overcooked-style shouted orders with a visible, moving crewmate (fixes E7);
  prototype C1 first (rung 1 only, "is it fun for 3 minutes?"). Replaces C (Navigation) and E (Cargo run);
  absorbs Engineering / Tactical.
- **Lineup:** Atirador + Carga ✅, Estação approved, Reflexo / Testemunha / Alfândega promising (confirmed one
  at a time). Comms (D) is no longer a game: listening and producing become layers across games. F (Battle
  replay) → Testemunha. Deferred: Desarme, Diplomacia, Ritmo, shooter typing mode.
- **Order:** M2 maintenance → H1–H4 (hub + map) → C1 (Estação prototype) → S (shooter content: ser / estar,
  present endings, possessives) → C2–C7 (Estação rungs) → R → T → AL; B (Shooter+) after C. C1 moved ahead of S
  on the project lead's advice: test the riskiest idea (is it fun?) before cheap content.
- **Retired rule:** the original brief's "don't allow bypassing learning requirements" gating. Pacing now comes
  from the recommendation, level badges and spaced review; mastery measurement is unchanged.
- **Working copy:** the PC copy (`Documents\estelar-pt`) had diverged from GitHub and is retired; its unpushed
  audit fixes are re-done in M2. All work happens on GitHub `main`.
**Docs:** ROADMAP (new direction, order, H1–H4 with acceptance criteria, S, C, R, T, AL, Later), GAME_DESIGN
(vision, hub + map, game lineup), LEARNING_DESIGN (audience, BP choices, A1–B1 coverage map, Estação ladder,
E3/E4/E7/E10 updated, E12/E13 added), CLAUDE.md (what this project is, work only on GitHub).
**Save impact:** none expected for H1–H4 (locks and recommendation are derived from saved data).

## 2026-11-27 — A4: the trail as a space map

Owner asked for a prettier trail "like Overcooked's world map, with planets and asteroids"; layout agreed on a
Whiteboard (https://claude.ai/artifact/3J9ptHyyQKRNoi6U7WehqY), owner's call: go with the best guesses.
**Done**
- The home screen is now one long horizontal space map (`renderTrail`, `trailLayout`): four sectors from
  `content/trail.js` `SECTORS` (Órbita inicial, Cinturão de asteroides, Nebulosa, Fronteira) with their own
  scenery (moons, asteroid rocks, nebula puffs, dust), a hyperspace lane, a cut-paper-style planet per grammar
  unit (colours in `LOOKS`) and a space station per cargo unit, each step a beacon button on the lane, a
  mothership under every boss, and hex fog over everything still locked, which slides back when a unit opens.
- Your ship sits on the focused step and flies to the next one (CSS transition); the map scrolls to keep it
  centred. Keyboard arrows / D-pad walk the beacons in path order (same buttons, same card and gating as
  before); mouse wheel scrolls sideways and the map can be dragged; touch scrolls natively.
- Drawn once per visit as one static SVG + buttons; only the ship, the current beacon and a few stars move.
  `Gráficos: Leves` turns those animations and the fog slide off. No logic, data or save change.
- Tests: `test_trail.py` checks the ship follows focus, the wheel scrolls sideways and the fog starts at the
  first locked unit; `test_mobile.py` now checks the map frame fits the phone, the current step is in view and
  no step is cut off (the old "no node off-screen" check no longer applies to a sideways map);
  `test_content.py` checks sectors. ALL PASS. Screenshots: desktop (new player, v3 player, fog), iPhone both ways.

**Known limitations**
- 2.5D vector art, not 3D. Sector scenery is generated from a fixed seed (same every visit).
- Portrait phones show the map in a band with empty space above and below.

## 2026-11-27 — A3: bubble stream, 68 words in 3 cargo units, spaced-repetition memory (save v4)

Owner feedback: a steady flow of more bubbles, many more words, and words that are known well should come
back less often, "based on memory research".
**Done**
- **Bubble stream** (`STREAM` in GAME STATE): bubbles flow down continuously (70 px/s × game speed, slight
  sway) and leave at the bottom; up to 12 on screen (8 in Aprender, `bubbles` in trail.js), at most 2 of the
  same word, the target sent again within ~1.6 s if none is near. Orders follow each other without pauses
  (0.9 s after collecting; the stream is not rebuilt). Bubbles that touch a still ship, or one heading
  elsewhere, bounce off silently (no log, no penalty); flying at a wrong bubble is still a language error.
  Writing pauses the stream; after a destroy a fresh target enters the stream. Emoji are drawn once into
  small sprites (`emojiSprite`) and reused each frame.
- **Words:** 16 → 68 (`content/objects-pt.js`). Cargo units on the main path, never locking grammar:
  Unidade 0 (Primeiras coisas, unchanged steps), **Carga 2 · Em casa e comida** (26) after unit 2,
  **Carga 3 · Roupa, transporte e natureza** (26) after unit 4. A cargo unit opens with the grammar unit
  before it; it is suggested once that grammar unit's boss is passed (before the next grammar unit).
  Practice steps in later cargo units carry due words from earlier ones. Unit `title` from data.
- **Memory** (`js/memory.js`, applied to every word and grammar form): learning → 2 right in a row →
  1 day → ×2.5 on each on-time review (more if overdue and still known); a right answer before it is due
  doesn't grow the interval; a miss returns it to learning and it comes back at ~30 % of its old interval.
  Item weights: due → preferred (more if long overdue), safely in memory → ~12 % of normal, learning →
  as before. Only Portuguese answers reach the scheduler (aim, bumps, destroys, timeouts never do).
  Campaign unlocking and hint levels are unchanged.
- **Revisão de hoje** (trail header): due items from opened units, per game (Palavras / Gramática); falls
  back to items still being learned when little is due. **Dashboard:** "para revisar hoje · N em memória"
  and a Memória column (aprendendo / em memória · próxima em N dias / revisar hoje / memória longa).
- **Save v4:** `forms[k].m`; v3 → v4 seeds memory from the old box (well known: 4-day interval, due in
  1–4 days; box 3: due today; others: learning). v1/v2/v3 fixtures tested.
- **Tests:** new `tests/test_memory.py` (fake-clock scheduler rules, due vs safe frequency, only answers
  count, Revisão de hoje, dashboard); `test_objects.py` rewritten for the stream; v3 fixture in
  `test_save.py`; cargo-unit gating and suggestions in `test_trail.py`; trail header stays one row.
  ALL PASS. Screenshots: stream (Carga 2), trail with Carga 2, review screen, dashboard, phone trail.

**Known limitations**
- Intervals are a simple, transparent SM-2-style rule, not a fitted model (FSRS could replace it later).
- Due counts only include units you have opened; the grammar campaign still unlocks by readiness.

## 2026-11-27 — A2: Unidade 0 "Carga perdida" (everyday objects)

Idea from Fran (objects: carro, casa, dinheiro, roupa) and the owner (bubbles in space, fly into the right one,
shooting it means writing a response).
**Done**
- `content/objects-pt.js`: 16 objects (word, gender, English, emoji), 3 order templates (*Pegue / Busque /
  Recupere {X}!*), the gender tip. Unit `u0` in trail.js: Aprender ×3 (5–6 words each), Praticar, Ouvir,
  Escrever (new step type: write first), Chefe (no hints, writing now and then). Units can now set `game`
  and `num`; unit numbers come from the id (`u3` → Unidade 3).
- **Bubble questions** (`genObj`, `q.type 'obj'`): 3 bubbles (4 once a word is known, or in Praticar / Chefe)
  drift down at 110 px/s and hover above the ship with a slow sway. Fly into the right one = correct.
  Shooting other bubbles is free. Shooting the right one = −25 points, logged `destroy` (S.events.destroy),
  **not** a language error; a shot that was aimed at something else when it left (the bubble drifted in)
  is `aim`. Flying into a wrong bubble = language error with the confusion recorded; bumps are `aim` as before.
- **Write screen** (`openWrite` / `writeSubmit` / `closeWrite`): picture + English, *com o ou a*. Keyboard types
  (letters never reach the ship or full-screen key; "Usar blocos" switches); controller and touch get tiles
  (o, a + 4 nouns; D-pad + A, B erases). Grading (`gradeWrite`): case, punctuation and spaces ignored; a
  missing accent passes with a note; wrong or missing article and other objects are explained. The written
  answer is the question's result (recorded once); then the bubble is rebuilt and you collect it. Writing
  time doesn't count against the timer; the order stays hidden while you write a write-first question.
- Objects share the learner (keys `v:<word>` in `S.forms`: boxes, weights, confusions) — **no save-format
  change** (new `events.destroy` counter defaults to 0). Log: `m:'objects'`, `qt:'obj'|'write'`, `mod 'typed'|'tiles'`.
- Trail: Unidade 0 first; new players are pointed at it; it locks nothing. The suggested step for existing
  players is unchanged (`unitReached`). Dashboard: "Objetos" table. "Por quê?" explains the word and its gender.
- **Tests:** new `tests/test_objects.py` (grading, free popping, drift = aim, destroy → write → rebuild →
  collect without double recording, keyboard isolation, wrong bubble = language + confusion, Escrever with a
  controller and tiles, whole step with stars/XP in light graphics, phone tiles fit). trail/save/content tests
  updated for unit 0. ALL PASS. Screenshots: desktop scene / write / result, phone write screen.

**Known limitations**
- Emoji look different per device; drawn neon icons could replace the common ones later.
- Plural objects (os óculos) and *um / uma* are not covered yet.

## 2026-11-27 — Calmer question panel

Feedback: the panel after a miss felt overwhelming (5 lines + 2 buttons).
- **Miss:** the sentence, then one line with what went wrong and what is right (`✘ nisso ✔ nessa · colocar em = to put in`;
  wrong action: `✘ Não atire — voe até a energia.`; timeout: `⏱ Tempo esgotado ✔ …`), then the English, smaller.
  "Acerte o alvo marcado para continuar" only for the first 3 misses (`S.meta.missTips`, no format change).
- **Right answer:** `✔ Dessa = de + essa` and the English (the gloss moved to Por quê?).
- **Buttons:** "Por quê?" and "Pular ▸" with one key hint for the device in use (E / Enter, or X / B after
  controller input; none on touch).
- Nothing removed: the full breakdown (gloss, rule, why not the others) is in Por quê?, whose summary line now
  includes the gloss. Scoring and mastery unchanged. `test_errors.py` checks the miss panel stays ≤ 3 lines. ALL PASS.

## 2026-11-27 — Milestone A: the trail

**Done**
- **Trail home screen** (`s-trail`): units as a winding path of step nodes (HTML buttons over an SVG line,
  no per-frame cost), locked / open / done with 0–3 stars, the suggested step pulses and is scrolled to.
  Header: rank + XP bar, total stars, *Prática livre*, ⚙. Picking a node opens a step card (Começar / Voltar).
  Mouse, touch, keyboard (arrows + Enter, Esc back) and Xbox (D-pad/stick + A, B back) all work.
- **`content/trail.js`** (pure data): 8 units from the 8 levels, 45 steps. Units 1–3: Aprender · Praticar ·
  Ouvir · Revisar · Chefe; units 4–7 have one Aprender per batch; unit 8 (tudo junto) has no Aprender.
  Step types, star thresholds (70/85/95 %), XP values and ranks (Cadete → Comandante) are data too.
- **Step runs** are ordinary shooter runs with a per-run config (`sess.cfg`), never written to settings:
  question count (8 / 10 / 12), hints (`easy` = never past "? + essa"; `none` for the boss), pods (3 for
  Aprender, 4 for the boss where the sentence allows), listening-only for Ouvir (falls back to text, with a
  notice, when no Portuguese voice exists), pool (step forms / weakest of this and earlier units / unit +
  up to 3 weak earlier forms for the boss). Mastery, error separation and the attempt log are unchanged;
  log entries get an optional `s` (step id).
- **Stars / opening:** finishing a step opens the next; the next unit opens when its boss gets ≥ 1 star.
  Best stars and best % are kept. Step summary: stars, XP gained, *Próximo passo ▸*, Repetir, Trilha.
- **XP and rank:** 10 XP per first-try correct answer (3 if the form was already mastered), in every mode;
  +15 XP per newly earned star (replaying for the same stars gives nothing). Rank-up toast.
- **Free practice** (old menu) is one tap away as *Prática livre*, unchanged apart from its title and a
  ◂ Trilha button. Voltar now returns to the screen you came from.
- **Export / import progress** (Prática livre and Painel): downloads `estelar-progresso-AAAA-MM-DD.json`;
  import checks the file, upgrades older formats, refuses newer ones, shows both profiles, backs up the
  current save (`…_backup_beforeimport_…`) and asks to confirm on a screen (no browser dialogs).
- **Save v3:** adds `trail.steps` and `player.xp`. v2 → v3 keeps every field; past work becomes XP
  (5 × earlier first-try correct answers). Units up to the campaign level open on the trail; units the
  campaign has passed have all steps open (0 stars, to be earned); the suggested step is in the furthest open unit.
- **Tests:** new `tests/test_trail.py` (fresh player, real step run, stars/XP/next step, step settings don't
  leak, boss/Ouvir config, gating, keyboard, gamepad, export → import round trip, bad/newer files, v2 file
  import). `test_save.py` has a v2 fixture and checks v1 → v3. `test_content.py` validates trail.js.
  `test_mobile.py` checks the trail fits portrait phones and goes through Prática livre. ALL PASS.
  Checked by screenshot: desktop trail / card / summary / Ouvir, iPhone portrait and landscape.

**Decisions**
- Trail and campaign level are separate: passing a boss does not raise the campaign level (which still
  rises by readiness); a boss at ≥ 70 % on 12 questions is a weaker test. The campaign level only *opens*
  trail units, so existing players aren't sent back.
- The docs said "2 options early, 3 later"; the game actually shows 3 pods, then 4. `opts` in trail.js is
  the total number of pods. Frames with no wrong-preposition distractors (e.g. *Atire ___*) stay at 3.
- Timeouts (only with the timer on) still count against stars, not against mastery.

**Known limitations**
- On an iPhone Home Screen app the export may open the share sheet; import needs touch or a mouse
  (the file picker is an OS dialog, not controller-navigable).
- Revisar picks from tried forms; on a brand-new unit it is mostly that unit's forms.
- Stars measure one run; mastery/retention across days is still the *Later: smart review* item.

## 2026-11-27 — Direction: trail of minigames

**Decision:** restructure around a Duolingo-style trail (units → steps, stars, XP, rank, ship unlocks),
each step a minigame session. Build the trail first with the shooter as the only step type (A), then
make the shooter more engaging (B: combat breaks, boss fights, hangar), then add one minigame per
milestone (C Navigation, D Comms, E Cargo, F Battle replay). Smart review scheduling and couch co-op later.
**Why:** fastest route to a feeling of progress; variety and grammar coverage come from minigames,
added one polished slice at a time rather than several shallow ones at once.
**Replaced:** the old M2 (learning engine) / M3 (shell) / M4 (navigation) plan; its parts are folded into A–D and Later.
**Combat rule:** never while a sentence is on screen (ADHD: one thing at a time).
**Voice:** recorded voice options discussed (Microsoft neural via a free Azure account; Piper offline;
a real speaker); on hold by owner's choice. ~1,180 distinct lines, ~26,000 characters.

## 2026-11-27 — Mobile fixes from a real older phone

Feedback: "hard to move around, and you can't see the instructions at the top when you turn
your phone sideways". Not reproducible in emulation; hardened against the likely causes:
- Size the stage from the smallest reliable visible area (layout viewport, unzoomed visual
  viewport); block pinch/double-tap zoom in the game (iOS ignores user-scalable=no); undo stray
  scrolling after rotation; re-fit twice after orientation changes.
- ⏸ 🔊 ⛶ moved to the right edge (they covered the LÁ/AÍ/AQUI labels).
- Slow devices: if 90 frames average > 28 ms during play, switch once to light graphics (toast).
- Steering: finger marker; drag sensitivity 1.4 → 1.6; first-play hint "Arraste em qualquer lugar
  para mover"; new setting Controle por toque → "Seguir o dedo" (ship flies to just above the finger).
- New setting `touch` added with a default; no save-version change needed (settings merge defaults).

**Open:** confirm on the friend's phone (model, browser, opened from a chat app's built-in browser?).

## 2026-11-27 — M1.5: mobile

**Done**
- Fixed phone scaling: the stage was a 1280px absolute element, so phone browsers zoomed the
  page out (black screen in portrait, cropped in landscape). `#box` is now `position:fixed`
  and `fit()` uses the visual viewport.
- Portrait: menus use a narrow 560px-wide stage and re-flow (one column, stacked settings,
  scrollable tables). Starting or continuing play in portrait shows "Gire o celular" and pauses.
- Touch controls (shown only on touch screens): drag anywhere to steer (relative, 1.4x, capped
  speed so the bump/aim heuristic still sees a real path), ATIRAR button (a single tap always
  fires once), ⏸ / 🔊 / ⛶ buttons, tap-to-continue, Pular after a miss. Bigger menu targets.
- Add to Home Screen: `manifest.webmanifest` (fullscreen, landscape), icons, iOS meta tags.
  Android: ⛶ requests full screen and locks landscape. iPhone: ⛶ hidden (unsupported); the menu
  explains Share → Add to Home Screen.
- Voice help text for iPhone and Android when no Portuguese voice is installed.
- `tests/test_mobile.py`; ALL PASS. Desktop: no touch controls, keyboard hints as before.

**Known limitations**
- On iPhone, a game added to the Home Screen keeps its own progress, separate from Safari.
- Tested in Chromium phone emulation; real-device checks (Safari speech, notch) still to do.

## 2026-11-27 — Published on GitHub Pages

- Repo `Durando-PF/estelar-pt` (public), Pages from `main` / root.
- Live at https://patrickcharlesflynn.com/estelar-pt/ (inherits the custom domain of the
  user site `Durando-PF.github.io`). Website Game tab: https://patrickcharlesflynn.com/game.html
- Progress saved while playing from the local file stays with the local copy; the hosted
  game starts fresh. (Export/import of progress is a candidate small feature.)

## 2026-11-27 — M1: foundation (save v2, attempt log, error separation, content file)

**Done**
- **Content out of code.** 19 content tables (nouns, frames, sentences, instruction templates,
  English explanation texts) moved verbatim to `content/shooter-pt.js`. Verified identical to
  the v1.0 tables with a deep-equality check.
- **Save v2** in `js/save.js`. v1 saves migrate losslessly; the original is kept as
  `estelar_pt_v1_backup_v1_<time>`. Unreadable or newer-version saves are backed up and the
  player is told, instead of being silently wiped. Same storage key as before.
- **Attempt log** (`S.log`, last 3,000 events): time, mode, form, item key, question type,
  modality (text/audio/both), result (ok/language/action/aim/timeout/skip), response time, chosen word.
  Counters in `S.events`.
- **Error separation.** Blocked shots and accidental bumps are `aim` ("desvio"): no points lost,
  question stays open, mastery untouched. Timeouts no longer lower mastery. Wrong action
  (shooting instead of collecting) still counts. Help screen and dashboard mention this.
- **Tests:** `run_all.py` + content, save-migration and error tests. ALL PASS.
  Dashboard numbers verified identical to v1.0 for the same old save.

**Behaviour changes (intended)**
- Bumps/blocked shots no longer cost points or count as mistakes.
- Timeouts still show the answer and reset the combo, but don't lower the form's memory box.

**Known limitations**
- The aim heuristic forgives a deliberate wrong shot when the target is directly behind it,
  and counts the first object hit when flying straight through a row.
- Response time still includes flying time (E5 → M2).
- Log is in localStorage; at 3,000 entries the save is roughly 300–400 KB (limit ≈ 5 MB).

## 2026-11-27 — M0: baseline and documentation

**Done**
- Created repo at `Documents\estelar-pt`. Committed the working game (`index.html`,
  ~1,330 lines, unchanged; SHA-256 `e7b9009c…c5d5`) as the recoverable baseline, tagged
  `v1.0-baseline`.
- Added CLAUDE.md, GAME_DESIGN.md, LEARNING_DESIGN.md, ROADMAP.md, this log.
- Added `tests/smoke_test.py` (Playwright, offline): page loads without JS errors, menu
  shows, all 8 levels start, 3,440 generated questions checked. **Result: PASS.**

**Architecture found**
- Single self-contained HTML file; vanilla JS in one block scope; canvas 2D rendering;
  WebAudio synth; Web Speech TTS; Gamepad API; localStorage save `estelar_pt_v1` (`v:1`).
- No build, no dependencies except Google Fonts (with system-font fallback).
- Content already mostly data-driven (see LEARNING_DESIGN.md).

**Known issues (not fixed in M0)**
- Save loader replaces any save whose `v !== 1` with a fresh state → a version bump would
  wipe progress. Fix first in M1.
- Language vs aim/timeout errors are not separated (LEARNING_DESIGN.md E1–E2).
- No retention-by-day, modality or context tracking (E3–E6).
- Depth rows imply fixed distances for aqui/aí/lá (E7) — accepted for Mode 1, addressed in Mode 2.
- Content notes: "nada de" gloss (E8), formal *Afaste-se* (E9).
- Minor code debt: unused `shootHeld`, `fpsAcc/fpsN`, `#fps`; dead branch
  `(o.kind==='pod'&&false)`; `speechSynthesis&&…` in `endRun` would throw where the API
  is missing entirely.

**Decisions**
- Keep the single-file, no-build approach; split into plain `<script>` files only when
  content or a second mode needs it (M1 content file).
- Tests use Python Playwright (dev-only; the game itself needs nothing installed).

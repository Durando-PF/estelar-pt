> **History.** The owner's original brief (2026-11-27). ROADMAP "Direction" overrides it (hub of games, no locks).

# Project Expansion — Portuguese Learning Space Adventure

The existing browser-based Portuguese space shooter is working well. I want to expand it into a persistent, modular space adventure designed around learning Brazilian Portuguese through interactive gameplay.

The current game must be preserved. Do not rebuild it from scratch or unnecessarily change working gameplay.

## Project vision

Create a game that combines:

- Brazilian Portuguese learning
- Arcade space combat
- Exploration and navigation
- Mission-based gameplay
- Persistent progression
- Unlockable ships and equipment
- Adaptive language practice
- Increasingly complex language comprehension

The player should feel like they are progressing from an inexperienced pilot to an accomplished spaceship commander.

Portuguese comprehension should be essential to gameplay, rather than a conventional language quiz with unrelated game graphics.

## Target player

I am a native English speaker learning Brazilian Portuguese at approximately A1–A2 level.

My primary difficulties include:

- Demonstratives and their contractions
- Prepositions
- Spatial expressions
- Verb conjugations
- Sentence construction
- Listening comprehension
- Past tense distinctions
- Connectors and sequencing
- Remembering and independently using previously learned structures

I also have ADHD, so gameplay should be engaging without requiring excessive simultaneous cognitive effort.

Prioritize practical, everyday Brazilian Portuguese over formal or unnecessarily academic language.

## Development principles

1. Preserve existing functionality.
2. Develop incrementally.
3. Keep gameplay mechanics separate from educational content.
4. Share reusable systems between game modes.
5. Avoid unnecessary dependencies and architectural complexity.
6. Maintain compatibility with lower-end computers.
7. Support keyboard and Xbox controllers.
8. Make all learning content easy to expand without changing gameplay code.
9. Maintain backward compatibility with saved progress wherever practical.
10. Test each milestone before implementing the next.

Do not introduce an external backend, paid API or account requirement unless explicitly approved.

## Persistent universe

Eventually, the game should contain a galaxy map with different sectors and missions.

Players can return to previously completed sectors, practice specific language structures, complete challenges and unlock new content.

All gameplay modes should contribute to one persistent player profile.

Different missions should share common spaceship assets, controls, progression systems, audio systems and learning data.

## Planned gameplay modes

### Mode 1: Arcade Shooter

Preserve and expand the existing game.

Learning objectives:

- Esse, essa, isso
- Nesse, nessa, nisso
- Desse, dessa, disso
- Este, esta, isto
- Neste, nesta, nisto
- Deste, desta, disto
- Aquele, aquela, aquilo
- Naquele, naquela, naquilo
- Daquele, daquela, daquilo
- Common prepositions and contractions

The player shoots targets representing correct grammatical choices.

### Mode 2: Navigation Academy

Create a top-down, freely controllable spaceship navigation mode.

Unlike the shooter, this mode should focus on understanding instructions and physically executing them.

Include stations, friendly ships, cargo containers, satellites and other landmarks.

Learning objectives:

- Aqui, aí, ali, lá, cá
- Daqui, daí, dali, de lá
- Perto de, longe de
- Dentro de, fora de
- Atrás de, na frente de
- Ao lado de, entre
- Acima de, abaixo de
- Esquerda, direita

Example instructions:

- Venha aqui.
- Fique aí.
- Vá até ali.
- Vá para lá.
- Volte para cá.
- Saia daí.
- Pegue a caixa que está atrás da nave.
- Passe entre as duas estações.

The speaker's location must be established visually when relevant.

Teach spatial expressions through meaningful physical context. Do not incorrectly imply that aqui, aí, ali and lá are determined solely by fixed distances.

Start with simple instructions and gradually introduce combinations.

### Mode 3: Rescue and Cargo Operations

The player retrieves survivors, supplies and equipment and transports them between locations.

Learning objectives:

- Em, de, para, por
- No, na, do, da
- Pelo, pela
- Com, sem
- Common action verbs
- Gender and plural agreement

Example missions:

- Tire o médico da nave.
- Leve o médico para a estação.
- Pegue o combustível na caixa.
- Passe pelo campo de asteroides.
- Volte para a estação com os sobreviventes.

The gameplay should demonstrate the difference between origin, destination, location and route.

### Mode 4: Engineering and Emergency Repairs

The player manages a small number of spaceship systems and responds to emergencies.

Learning objectives:

- Preciso de
- Tenho que
- Posso
- Consigo
- Quero
- Common verbs and commands
- Negation
- Object pronouns

Example instructions:

- Você precisa reparar o motor.
- Desligue o escudo.
- Não abra a porta.
- Temos que voltar.
- Precisamos de combustível.

Avoid turning this mode into an overly complicated spaceship management simulator.

### Mode 5: Battle Reconstruction

Show short animated events that the player must interpret or reconstruct.

Learning objectives:

- Pretérito perfeito
- Pretérito imperfeito
- Estava + gerúndio
- Tinha + particípio
- Quando, enquanto, antes and depois

Example scenarios:

- A nave explodiu.
- A nave estava atacando quando o motor falhou.
- O piloto já tinha saído quando a nave explodiu.

Use timelines, animations and event sequencing to demonstrate grammatical differences.

### Mode 6: Tactical Operations

The player receives multi-step instructions and executes them in the correct order.

Learning objectives:

- Primeiro
- Depois
- Antes de
- Então
- Enquanto
- Quando
- Porque
- Por isso
- Mas
- Se

Eventually, instructions should combine structures mastered in earlier gameplay modes.

### Mode 7: Communications

Focus on listening comprehension and independent language recall.

Include:

- Spoken mission instructions
- Adjustable speech speed
- Optional subtitles
- Instruction replay
- Listening-only challenges
- Sentence construction
- Optional typed Portuguese responses

Use Brazilian Portuguese browser text-to-speech initially.

## Shared learning engine

Build a reusable learning system independent of any particular gameplay mode.

Each learning item should support:

- Unique ID
- Grammar category
- Target structure
- Difficulty level
- Portuguese prompt
- English explanation
- Accepted answers or completion conditions
- Common mistakes
- Related grammatical structures
- Prerequisites
- Gameplay compatibility

Track mastery individually for each grammatical structure.

The system should consider:

- First-attempt accuracy
- Number of attempts
- Response time
- Recent errors
- Repeated errors
- Retention across multiple sessions
- Performance across different sentence contexts

Distinguish between language errors and gameplay errors.

For example, missing a target because of poor aim should not automatically count as misunderstanding Portuguese.

Use an adaptive review system that prioritizes weak structures while periodically reviewing mastered content.

Do not rely solely on multiple-choice recognition. Gradually introduce listening, independent recall and action-based comprehension.

## Progression system

Create two separate progression systems.

### Player progression

Earn experience, credits and ranks by completing missions.

Potential rewards:

- New spacecraft
- Engines
- Weapons
- Shields
- Cargo capacity
- Scanners
- Visual customization
- New mission types
- New sectors

### Language progression

Unlock increasingly advanced language content by demonstrating comprehension and retention.

Do not allow players to bypass learning requirements simply by repeatedly completing easy missions.

All previously unlocked language content should remain available for practice.

## Game economy

Eventually introduce a hangar where the player can purchase, upgrade and customize spacecraft using earned credits.

Upgrades should improve gameplay variety and provide meaningful goals.

However:

- No real-money purchases.
- No pay-to-win mechanics.
- No excessive grinding.
- No artificial waiting periods.
- No upgrades that eliminate the need to understand Portuguese.

Make progression rewarding without making learning secondary to obtaining rewards.

## Progress dashboard

Maintain a persistent dashboard displaying:

- Total practice time
- Daily practice history
- Missions completed
- Accuracy by grammatical structure
- Frequently confused words
- Average response time
- Mastery estimates
- Structures requiring review
- Listening versus reading performance
- Player rank
- Unlocked equipment

Provide a practice option that automatically selects the player's weakest structures.

## Technical architecture

Inspect the existing codebase before deciding how to extend it.

Separate the following systems where practical:

- Core game loop
- Input handling
- Audio
- Asset management
- Individual gameplay modes
- Mission management
- Language content
- Adaptive learning
- Player progression
- Economy and unlocks
- Save management
- User interface

Prefer data-driven configurations for language content, missions, ships and equipment.

Implement versioned save data and migration logic when changing the save format.

Avoid premature abstractions. Introduce shared systems when there is a demonstrated need.

Do not migrate frameworks or programming languages simply for architectural preference.

## Development workflow

Use Git for version control.

Maintain the following project documentation:

- CLAUDE.md: Permanent development instructions and constraints.
- GAME_DESIGN.md: Overall game vision and mechanics.
- LEARNING_DESIGN.md: Portuguese learning objectives and educational design.
- ROADMAP.md: Milestones, dependencies and priorities.
- DEVELOPMENT_LOG.md: Completed work, known issues and major decisions.

For each development milestone:

1. Inspect the relevant existing implementation.
2. Identify dependencies and potential regressions.
3. Propose a focused implementation plan.
4. Implement the approved scope.
5. Run available automated tests.
6. Verify that existing functionality still works.
7. Document changes and known limitations.
8. Create a descriptive Git commit.

Do not implement unrelated features during a milestone.

## Immediate assignment

Do not attempt to build the entire game described above.

For this session:

1. Inspect the existing project and identify its architecture, dependencies, current functionality and limitations.
2. Verify whether Git is configured and establish a recoverable baseline of the working game.
3. Create the project documentation.
4. Identify which existing systems can be reused.
5. Propose a practical modular architecture based on the actual implementation.
6. Identify any existing grammatical or educational design issues.
7. Create a prioritized development roadmap with clear acceptance criteria.
8. Recommend the smallest implementation milestone that prepares the existing game for additional gameplay modes.

Preserve the current playable game throughout this process.

Present your findings and proposed first implementation milestone before beginning significant architectural changes.

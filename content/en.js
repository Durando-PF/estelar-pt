/* Estelar: English — content pack for direction 'en' (Portuguese speakers learning English).
   Pure data → window.ESTELAR_PACKS.en. Plan: docs/plans/L1_LANGUAGE_DIRECTIONS_PLAN.md; learning design: LEARNING_DESIGN_EN.md.
   The game speaks English; help (translations, "Por quê?", tips, technical messages) is in Brazilian Portuguese.
   Parts: objects (content/objects-en.js), trail (trail-en.js), hub (hub-en.js) since L3. The shooter is still
   borrowed from the pt pack by js/direction.js until L4 (the hub marks it "coming soon").

   ui (L2): the interface text, translated as it appears on screen (js/direction.js). Key = the exact original
   text of one text node (or a title / aria-label); {n} = a number, {s} = any text (itself translated when it
   has an entry). More specific patterns go first. Game interface → English; English help → Portuguese.
   uiKeep: original texts that are already in the right language (Portuguese technical help).
   uiHtml: whole help blocks, rewritten in Portuguese: {css selector: html}. */
(function(){
'use strict';
const P=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};

const ui={
 // ---- HUD and question panel
 'PONTOS':'SCORE','COMBO':'COMBO','PERGUNTA':'QUESTION','Nível {n}':'Level {n}',
 'Espaço / A para continuar ▸':'Space / A to continue ▸','Toque para continuar ▸':'Tap to continue ▸',
 'Por quê?':'Why?','Pular ▸':'Skip ▸','Enter':'Enter','Mostrar texto':'Show text','Espaço':'Space',
 'Pausa':'Pause','Ouvir de novo':'Hear again','Tela cheia':'Full screen','Atirar':'Shoot','ATIRAR':'SHOOT',
 'Mover: setas / WASD · Atirar: Espaço · Ouvir de novo: R · Devagar: V · Mostrar texto: T · Explicar: E · Pular: Enter · Pausa: Esc · Tela cheia: F · Controle: A atira · Y repete · Back devagar · LB mostra o texto · B pula · X explica · Start pausa':
  'Move: arrows / WASD · Shoot: Space · Hear again: R · Slowly: V · Show text: T · Explain: E · Skip: Enter · Pause: Esc · Full screen: F · Controller: A shoots · Y repeats · Back slowly · LB shows the text · B skips · X explains · Start pauses',
 'Ouvir devagar':'Hear slowly','🐢 Ouvir devagar':'🐢 Hear slowly',
 'Got it':'Entendi',
 'Toque 🔊 para ouvir de novo':'Tap 🔊 to hear again','R / Y para repetir':'R / Y to repeat',
 'Ouça a instrução':'Listen to the order','Ouça a frase':'Listen to the sentence',
 '— complete a lacuna · {s}':'— fill the gap · {s}','— {s}':'— {s}',
 'Ouça e voe até o que pedirem':'Listen and fly to what they ask for',
 'Ouça e atire na palavra que falta':'Listen and shoot the missing word',
 '🎯 Complete a frase: atire na palavra':'🎯 Complete the sentence: shoot the word',
 '🎯 Atire no alvo':'🎯 Shoot the target','🚀 Voe até o alvo':'🚀 Fly to the target','🚀 Voe até a energia':'🚀 Fly to the energy',
 'Ouça e faça o que pedirem':'Listen and do what they say',
 '✍️ Escreva o nome do objeto':"✍️ Write the object's name",
 '⏱ Tempo esgotado':"⏱ Time's up",
 '✘ Não atire — voe até a energia.':"✘ Don't shoot — fly to the energy.",
 '✘ Não atire — voe até o alvo.':"✘ Don't shoot — fly to the target.",
 'Acerte o alvo marcado, ou toque em Pular.':'Hit the marked target, or tap Skip.',
 'Acerte o alvo marcado para continuar.':'Hit the marked target to continue.',
 'Sem som? O texto apareceu.':'No sound? The text is showing.',
 '👆 Toque onde a nave deve ir':'👆 Tap where the ship should go','👆 Arraste em qualquer lugar para mover':'👆 Drag anywhere to move','👆 Toque numa palavra para atirar · arraste para mover':'👆 Tap a word to shoot it · drag to move','👆 Toque na palavra certa':'👆 Tap the right word','👆 Arraste para mover · ATIRAR para atirar':'👆 Drag to move · SHOOT to shoot',
 // ---- writing screen (Carga)
 '💥 Você destruiu a carga!':'💥 You destroyed the cargo!','✍️ Escreva o nome':'✍️ Write the name',
 '⌫ Apagar':'⌫ Delete','▦ Usar blocos':'▦ Use tiles','o … / a …':'type the word…','✔ Confirmar':'✔ Confirm','⌨ Digitar':'⌨ Type',
 'Reconstruir e pegar ▸':'Rebuild and grab ▸','Pegar ▸':'Grab ▸','Watch the accent:':'Atenção ao acento:',
 // ---- phone
 'Gire o celular':'Turn your phone',
 'Turn your phone sideways to play Carga. The game is paused until then.':'Vire o celular de lado para jogar a Carga. O jogo fica pausado até lá.',
 // ---- hub and trail
 'Escolha o jogo':'Choose your game','▶ JOGAR':'▶ PLAY','Jogar':'Play','Em breve':'Coming soon','{s}: em breve':'{s}: coming soon',
 'Início':'Home','ESTELAR':'ESTELAR','PT':'EN','Configurações':'Settings','Painel de progresso':'Progress dashboard',
 'Seu progresso':'Your progress','estrelas neste jogo':'stars in this game',
 'Revisão de hoje':"Today's review",'Revisar':'Review',
 'Revisão de hoje: {n} para revisar':"Today's review: {n} to review",'Revisão de hoje: em dia':"Today's review: up to date",
 '{n} para revisar hoje':'{n} to review today','{n} para revisar':'{n} to review','em dia ✓':'up to date ✓',
 '{n} / {n} XP → {s}':'{n} / {n} XP → {s}','{n} XP · patente máxima':'{n} XP · top rank',
 '{s} (próximo)':'{s} (next)','próximo':'next',
 'Unidade anterior':'Previous unit','Próxima unidade':'Next unit',
 '{s} · ao lado da {s}':'{s} · beside {s}','Voltar à {s}':'Back to {s}','⚡ Passo feito ★★★':'⚡ Step done ★★★','⚡ Unidade feita':'⚡ Unit done','⚡ Apagar teste':'⚡ Reset test','DEV · progresso de teste':'DEV · test progress','{s}, estação lateral, {n} de {n} estrelas':'{s}, side station, {n} of {n} stars',
 'Abrir o próximo passo desta unidade':"Open this unit's next step",
 'PRÓXIMA · {s}':'NEXT · {s}','PRÓXIMO MUNDO · {s}':'NEXT WORLD · {s}','Próximo mundo: {s}':'Next world: {s}',
 'Escolha um mundo · cada um é um tipo de gramática':'Choose a world · each one is a kind of grammar','Mundos':'Worlds',
 '{n} unidades':'{n} units','{n} unidade':'{n} unit','{n} cargas':'{n} cargo','{n} carga':'{n} cargo','em breve':'coming soon',
 '▸ Continuar: {s}':'▸ Continue: {s}','{s}, {n} de {n} estrelas, você está aqui':'{s}, {n} of {n} stars, you are here',
 '{s}, {n} de {n} estrelas':'{s}, {n} of {n} stars','{s}, em breve':'{s}, coming soon','{s}: em breve.':'{s}: coming soon.','Próxima unidade: {s} ▸':'Next unit: {s} ▸','Próxima unidade: {s}':'Next unit: {s}',
 'Próximo: {s} ▸':'Next: {s} ▸','Voltar: {s} ▸':'Back: {s} ▸','Mundos ▸':'Worlds ▸','Próximo passo ▸':'Next step ▸',
 '🎉 Unidade completa!':'🎉 Unit complete!',
 'Palavras (cargas) ▸':'Words (cargo) ▸','Gramática ▸':'Grammar ▸','Palavras (cargas)':'Words (cargo)','Gramática':'Grammar',
 'nada vencido — praticar as que você está aprendendo':"nothing due — practise the ones you're learning",
 'nada para revisar ✓':'nothing to review ✓',
 'Words and forms whose memory interval has come round: reviewing them now, just as they start to fade, makes them last longer.':
  'Palavras e formas cujo intervalo de memória chegou: revisar agora, quando começam a sumir, faz com que durem mais.',
 // ---- step card
 'Começar ▸':'Start ▸','Voltar':'Back','◂ Voltar':'◂ Back','↻ Carga se joga com o celular deitado.':'↻ Cargo is played with the phone sideways.',
 '{n} perguntas · {s}':'{n} questions · {s}','melhor: {n}% · jogado {n}×':'best: {n}% · played {n}×',
 '★ {n} % · ★★ {n} % · ★★★ {n} % de acertos de primeira':'★ {n} % · ★★ {n} % · ★★★ {n} % right on the first try',
 // ---- run labels
 'Revisão de hoje · {s}':"Today's review · {s}",'Campanha · Nível {n}':'Campaign · Level {n}',
 'Nível {n} · misturado':'Level {n} · mixed','Seleção · {n} estruturas':'Selection · {n} structures','Pontos fracos · {s}':'Weak spots · {s}',
 // ---- pause and summary
 'Continuar':'Continue','Ouvir a instrução de novo':'Hear the order again','Sair':'Quit',
 'Fim da rodada':'End of run','Jogar de novo':'Play again','Repetir':'Repeat','Trilha':'Trail','Painel':'Dashboard',
 'Mapa · {s}':'Map · {s}','Mapa':'Map',
 'Nova melhor marca!':'New personal best!','Sua primeira estrela!':'Your first star!','toque para jogar':'tap to play','completa ✓':'complete ✓','Planeta · {s}':'Planet · {s}','{s}, jogar o próximo passo':'{s}, play the next step','{s}, completa':'{s}, complete','📦 {s} ao lado está esperando':'📦 {s} is waiting beside it','Continuar ▸':'Continue ▸','Primeiro ★★★!':'First ★★★!','+{n} XP':'+{n} XP','Passo concluído.':'Step complete.',
 'Quase! Você precisa de {n} % de acertos de primeira para vencer o chefe.':'Almost! You need {n} % right on the first try to beat the boss.',
 'Passo concluído. Jogue de novo para ganhar estrelas ({n} % = ★).':'Step complete. Play again to earn stars ({n} % = ★).',
 'Melhor: {s}':'Best: {s}',
 'pontos':'points','novo recorde!':'new record!','acertos de primeira ({n}/{n})':'right on the first try ({n}/{n})',
 'tempo médio de resposta':'average answer time','maior combo':'best combo',
 'Para revisar':'To review','Estrutura':'Structure','O que é':'What it is','Erros':'Mistakes',
 'Nenhum erro nesta rodada. Excelente!':'No mistakes this run. Excellent!',
 // ---- toasts
 'Nível {n} desbloqueado: {s}':'Level {n} unlocked: {s}','Novas estruturas: {s}':'New structures: {s}',
 'Dominado: {s} ✓':'Mastered: {s} ✓','Nova patente: {s}!':'New rank: {s}!',
 "Bumps and blocked shots don't count as Portuguese mistakes.":'Batidas e tiros bloqueados não contam como erro de inglês.',
 'iPhone: tap Share → Add to Home Screen to play full screen.':'iPhone: toque em Compartilhar → Adicionar à Tela de Início para jogar em tela cheia.',
 'Fullscreen was blocked by the viewer — open the page in its own tab.':'A tela cheia foi bloqueada — abra a página numa aba própria.',
 'Browser storage is unavailable; progress will not be saved.':'O armazenamento do navegador não está disponível; o progresso não será salvo.',
 'Saved progress could not be read. A copy was kept ({s}).':'Não foi possível ler o progresso salvo. Uma cópia foi guardada ({s}).',
 'Saved progress could not be read. A copy was kept.':'Não foi possível ler o progresso salvo. Uma cópia foi guardada.',
 'Saved progress is from a newer version of the game. A copy was kept ({s}).':'O progresso salvo é de uma versão mais nova do jogo. Uma cópia foi guardada ({s}).',
 'Saved progress is from a newer version of the game. A copy was kept.':'O progresso salvo é de uma versão mais nova do jogo. Uma cópia foi guardada.',
 'Saved progress could not be upgraded. A copy was kept.':'Não foi possível atualizar o progresso salvo. Uma cópia foi guardada.',
 'Medição de travadas LIGADA — feche e abra o jogo.':'Stutter probe ON — close and reopen the game.',
 'Medição de travadas desligada — feche e abra o jogo.':'Stutter probe off — close and reopen the game.',
 // ---- free practice (the pt grammar levels are borrowed until L4)
 'Prática livre':'Free practice','◂ Voltar ao painel':'◂ Back to dashboard','Jogar campanha':'Play campaign',
 'Escolher nível':'Choose level','Escolher estruturas':'Choose structures','Treinar pontos fracos':'Train weak spots',
 'As estruturas que você mais erra':'The structures you miss most','Como jogar':'How to play',
 'Exportar progresso':'Export progress','Importar progresso':'Import progress',
 'Nível {n} — {s} · {n}/{n} prontas para o próximo':'Level {n} — {s} · {n}/{n} ready for the next','Nível {n} — {s}':'Level {n} — {s}',
 'NÍVEL {n}':'LEVEL {n}','Nível {n} · {s}':'Level {n} · {s}',
 'Every level is open. Pick any one to practise.':'Todos os níveis estão abertos. Escolha qualquer um para praticar.',
 'Pick exactly what you want to drill. The adaptive system still favours the ones you miss.':
  'Escolha exatamente o que quer treinar. O sistema adaptativo ainda favorece o que você erra.',
 '{n}/{n} dominadas':'{n}/{n} mastered','{n}% instruções':'{n}% orders','aberto':'open',
 'Objeto':'Object','Palavras das cargas':'Cargo words','Esc':'Esc','WASD':'WASD','Start':'Start',
 'Praticar seleção':'Practice selection','Marcar tudo':'Select all','Limpar':'Clear',
 'Escolha pelo menos uma estrutura.':'Choose at least one structure.',
 '{n} respostas · {n}% de acerto · {s} de prática · recorde {n}':'{n} answers · {n}% right · {s} of practice · best {n}',
 'Primeira vez? Comece pela trilha — ela começa devagar, com dicas e sem limite de tempo.':
  'First time? Start with the trail — it starts slowly, with hints and no time limit.',
 // ---- dashboard
 'Níveis, estruturas':'Levels, structures','Estruturas, pontos fracos':'Structures, weak spots','Apagar progresso':'Delete progress','Tem certeza? Clique de novo':'Are you sure? Click again',
 '{n}min {n}s':'{n}min {n}s','{n}h {n}min':'{n}h {n}min',
 'tempo total de prática':'total practice time','perguntas respondidas · {n}% de primeira':'questions answered · {n}% first try',
 'para revisar hoje · {n} em memória':'to review today · {n} in memory',
 'Não contam como erro de português: {n} desvios de mira · {n} tempos esgotados':'Not counted as English mistakes: {n} aim slips · {n} timeouts',
 'Últimos 14 dias':'Last 14 days','{s}: {n} perguntas, {n} min':'{s}: {n} questions, {n} min',
 'Palavras que você mais confunde':'Words you mix up most','esperado':'expected','você escolheu':'you chose',
 'Nada ainda.':'Nothing yet.','Recordes':'Best scores','Jogue uma rodada para registrar.':'Play a run to set one.',
 'Dominadas':'Mastered',
 'Ainda nenhuma — uma estrutura fica dominada quando você acerta de novo numa revisão, um dia ou mais depois.':
  'None yet — a structure is mastered when you get it right again in a review, a day or more later.',
 'Precisão por estrutura':'Accuracy by structure','Tentativas':'Attempts','Precisão':'Accuracy','Total':'Total',
 'Últimas 10':'Last 10','Tempo médio':'Average time','Nível de memória':'Memory level','Memória':'Memory',
 'nova':'new','aprendendo':'learning','revisar hoje':'review today','1ª revisão':'1st review','memória longa':'long memory','em memória':'in memory',
 '· próxima em {n} dia':'· next in {n} day','· próxima em {n} dias':'· next in {n} days',
 // ---- import
 'Importar progresso?':'Import progress?','Importar':'Import','Cancelar':'Cancel',
 'Do arquivo:':'From the file:','Neste navegador agora:':'In this browser now:',
 '{n} respostas · {n}% de acerto · {s} · {s} ({n} XP) · {n} ★':'{n} answers · {n}% right · {s} · {s} ({n} XP) · {n} ★',
 // ---- settings
 'Curso':'Course','English → Português':'English → Português','Português → English':'Português → English', // L6: course names stay as they are
 'Este arquivo é do outro curso. Mude o curso em Configurações e importe de novo.':'This file is from the other course. Switch the course in Settings and import again.',
 'Modo de prática':'Practice mode','Texto + áudio':'Text + audio','Só texto':'Text only','Só áudio (escuta)':'Audio only (listening)',
 'Voz (pt-BR)':'Voice (en-US)','— nenhuma voz em português —':'— no English voice —',
 // voice help (Portuguese), for English voices (js/game/audio.js picks en-US voices in this direction)
 'Sem voz em português neste aparelho: o texto fica visível. Veja Configurações → Voz.':'Sem voz em inglês neste aparelho: o texto fica visível. Veja Settings → Voice.',
 'This browser has no text-to-speech.':'Este navegador não tem leitura em voz alta.',
 'No Portuguese voice found. On iPhone: Settings → Accessibility → Spoken Content (or Read & Speak) → Voices → Português (Brasil), download Luciana (Premium or Enhanced), then reload.':
  'Nenhuma voz em inglês. No iPhone: Ajustes → Acessibilidade → Conteúdo Falado → Vozes → Inglês (EUA), baixe uma voz (Premium ou Aprimorada) e recarregue.',
 'No Portuguese voice found. On Android: Settings → search "Text-to-speech" → Google engine → install voice data → Português (Brasil), then reload.':
  'Nenhuma voz em inglês. No Android: Configurações → procure "Conversão de texto em voz" → mecanismo do Google → instalar dados de voz → English (United States) e recarregue.',
 'No Portuguese voice found. Chrome/Edge usually include one ("Google português do Brasil" / "Microsoft Francisca"); on Windows add it under Settings → Time & language → Speech.':
  'Nenhuma voz em inglês. Chrome e Edge costumam ter uma ("Google US English" / "Microsoft Aria"); no Windows, adicione em Configurações → Hora e idioma → Fala.',
 'Only European Portuguese voices found — pronunciation will not be Brazilian.':'Só há vozes de inglês de fora dos EUA — a pronúncia não será americana.',
 'Tip: for a much more natural voice, Settings → Accessibility → Spoken Content (or Read & Speak) → Voices → Português (Brasil) → download Luciana (Premium or Enhanced), then reload.':
  'Dica: para uma voz bem mais natural, Ajustes → Acessibilidade → Conteúdo Falado → Vozes → Inglês (EUA) → baixe uma voz Premium ou Aprimorada e recarregue.','Gravada — natural (recomendada)':'Recorded — natural (recommended)',
 'Velocidade da fala':'Speech speed','Testar':'Test','Ler a frase completa depois':'Read the full sentence afterwards',
 'Sim':'Yes','Não':'No','Velocidade do jogo':'Game speed','Pressão de tempo':'Time pressure',
 'Sem limite (recomendado no início)':'No limit (recommended at first)','Adaptativa — aperta quando você melhora':'Adaptive — tightens as you improve',
 'Instruções vs. completar frases':'Orders vs. completing sentences','Próxima pergunta':'Next question',
 'Só quando eu apertar Espaço / A':'Only when I press Space / A','Automática':'Automatic','Perguntas por rodada':'Questions per run',
 'Efeitos sonoros':'Sound effects','Música':'Music','Controle por toque':'Touch control',
 'Arrastar — a nave acompanha o movimento do dedo':"Drag — the ship follows your finger's movement",
 'Seguir o dedo — a nave voa até onde você toca':'Follow your finger — the ship flies to where you touch',
 'Gráficos':'Graphics','Completos':'Full','Leves (PCs fracos)':'Light (weak PCs)',
 // H4: Configurações up front + Mais opções
 'Mais opções ▾':'More options ▾','Menos opções ▴':'Fewer options ▴',
 'Controle por toque (Carga e celular deitado)':'Touch control (Cargo and phone sideways)',
 'Perguntas por rodada (prática livre)':'Questions per run (free practice)','Você escolhe o que treinar':'You choose what to practise'
};

// Already Portuguese in the pt game, and Portuguese is the help language here: technical help, kept as is.
const uiKeep=[
 'Progresso não salvo neste navegador (armazenamento cheio ou bloqueado). Use Exportar progresso para guardar uma cópia.',
 'Progresso não salvo: o progresso guardado neste navegador é de outra versão do jogo ou não pôde ser lido, e fica intacto. Atualize a página, ou importe um backup (Painel).',
 'Não foi possível guardar uma cópia do progresso atual (armazenamento cheio). Nada foi alterado: use Exportar progresso primeiro.',
 'Gráficos leves ativados nesta sessão para o jogo ficar mais suave (Configurações → Gráficos para escolher).',
 '📱 Jogue pelo ícone (Compartilhar → Adicionar à Tela de Início): tela cheia, e o progresso fica guardado. Numa aba do Safari ele pode sumir após 7 dias sem abrir o jogo. Safari e o ícone têm progresso separado: use Exportar / Importar para levar.',
 '📱 Toque em ⛶ durante o jogo para tela cheia, ou instale: menu ⋮ → Adicionar à tela inicial.',
 'Seu progresso ainda não tem backup — Painel › Exportar progresso.',
 'Último backup {s} — Painel › Exportar progresso.',
 '💾 Último backup: {s} — exporte para não perder o progresso.','💾 Último backup: {s}',
 'Progresso exportado: {s}','Não foi possível exportar neste navegador.',
 'Este arquivo é de uma versão mais nova do jogo. Atualize a página e tente de novo.','Este arquivo não é um progresso do Estelar.',
 'O progresso deste navegador será substituído pelo do arquivo. Uma cópia do atual fica guardada no navegador.',
 'Não foi possível ler o arquivo.','Não foi possível salvar o progresso importado.'
];

// The help screen, rewritten in Portuguese for the English game (index.html #s-help .two).
const uiHtml={
 '#s-help .two':`<div>
  <h3>Dois tipos de missão</h3>
  <p><b>Shooter: complete a frase</b> — aparece uma frase em inglês com uma lacuna. Toque ou atire na palavra que encaixa. A dica em amarelo diminui conforme você melhora.</p>
  <p><b>Cargo: a ordem</b> — a IA da nave pede um objeto em inglês. Leia ou ouça e faça: <i>Grab</i> / <i>Collect</i> = voe até ele para pegar, <i>Shoot</i> / <i>Destroy</i> = atire nele.</p>
  <h3>Erros</h3>
  <p>Você perde alguns pontos, o alvo certo fica marcado e aparece uma explicação curta em português. Acerte o alvo marcado para continuar (ou aperte Enter / B). A mesma estrutura volta logo, numa frase diferente.</p>
  <p>Bater em algo no caminho, ou um tiro bloqueado por outro objeto, aparece como <i>desvio</i> e <b>não</b> conta como erro de inglês. Tempo esgotado também não.</p>
 </div>
 <div>
  <h3>Controles</h3>
  <p><span class="kbd">← → ↑ ↓</span> / <span class="kbd">WASD</span> mover · <span class="kbd">Espaço</span> atirar · <span class="kbd">R</span> ouvir de novo · <span class="kbd">Enter</span> pular depois de um erro · <span class="kbd">Esc</span> pausa · <span class="kbd">F</span> tela cheia</p>
  <p><b>Celular / tablet:</b> o Atirador se joga em pé ou de lado: toque na palavra certa para atirar nela. De lado você também pode arrastar em qualquer lugar para voar (a nave segue o dedo) e segurar <b>SHOOT</b>; a Carga se joga de lado. Toque numa mensagem destacada para continuar. ⏸ pausa, 🔊 repete, 🐢 devagar, ⛶ tela cheia (em pé: na tela de pausa).</p>
  <p>Controle de Xbox: analógico esquerdo / D-pad move · <span class="kbd">A</span> atira · <span class="kbd">Y</span> ouvir de novo · <span class="kbd">B</span> pula · <span class="kbd">Start</span> pausa. D-pad e A também funcionam nos menus.</p>
  <h3>Aprendizado adaptativo</h3>
  <p>Cada palavra e forma é acompanhada separadamente: acertos, tempo de resposta e com quais palavras você confunde. As fracas voltam mais vezes; uma forma só conta como dominada quando você acerta de novo numa revisão, um dia ou mais depois (respostas dadas com a dica mostrando a resposta não contam), e as dominadas ainda voltam de vez em quando.</p>
  <h3>A trilha</h3>
  <p>As unidades do Shooter ficam em <b>mundos</b>, um tipo de gramática cada (Little words, Whose is it?, Verbs), do A1 ao B1: escolha um mundo e jogue as unidades dele, uma de cada vez. Cada unidade tem passos curtos: aprender (com dicas), praticar, ouvir (só áudio), revisar (suas palavras mais fracas) e o chefe (sem dicas). Tudo está aberto: jogue qualquer passo, em qualquer ordem. 70 / 85 / 95 % de acertos de primeira dão ★ / ★★ / ★★★. <b>Play</b> começa o passo sugerido para você (ou a revisão do dia, quando há bastante para revisar). Acertos dão XP e sobem sua patente.</p>
  <p>Seu progresso fica salvo só neste navegador. Use <b>Export / Import progress</b> (em Settings ou no Dashboard) para fazer backup ou levar para outro aparelho.</p>
  <p><b>iPhone:</b> jogue pelo ícone na Tela de Início (Compartilhar → Adicionar à Tela de Início). Numa aba do Safari, o progresso pode sumir após 7 dias sem abrir o jogo. O Safari e o ícone têm progresso <i>separado</i>: exporte num e importe no outro para levar.</p>
 </div>`
};

Object.assign(P.en=P.en||{},{ // objects / trail / hub: content/objects-en.js, trail-en.js, hub-en.js
 meta:{dir:'en',title:'Estelar: English',htmlLang:'en',speech:'en-US',help:'pt-BR',
  testLine:'Grab the car! The ship is over there.'}, // Configurações → Testar
 ui,uiKeep,uiHtml
});
})();

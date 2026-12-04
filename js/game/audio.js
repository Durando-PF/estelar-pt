/* Estelar: Português — game script, part: AUDIO (WebAudio SFX + music) and SPEECH (pt-BR text to speech, Ouvir safety net).
   Plain script sharing top-level names with the other js/game/ files; index.html loads them in order. */
'use strict';
/* ================= AUDIO ================= */
const AU={ctx:null};
function audioInit(){
  if(AU.ctx){if(AU.ctx.state!=='running'&&AU.ctx.state!=='closed'&&!document.hidden)audioWake();return} // suspended, or iOS 'interrupted'
  try{
    const c=new (window.AudioContext||window.webkitAudioContext)();AU.ctx=c;
    AU.sfx=c.createGain();AU.mus=c.createGain();AU.sfx.connect(c.destination);AU.mus.connect(c.destination);
    const len=c.sampleRate*0.5,buf=c.createBuffer(1,len,c.sampleRate),d=buf.getChannelData(0);for(let i=0;i<len;i++)d[i]=rnd()*2-1;AU.noise=buf;
    setVols();AU.next=c.currentTime+0.1;AU.step=0;setInterval(musicTick,50);
  }catch(e){AU.ctx=null}
}
function setVols(){if(!AU.ctx)return;AU.sfx.gain.value=ST.sfx*0.9;AU.mus.gain.value=ST.music*0.5}
function tone(f,d,type,vol,to,when,dest){
  const c=AU.ctx;if(!c)return;const t=when||c.currentTime;
  const o=c.createOscillator(),g=c.createGain();o.type=type;o.frequency.setValueAtTime(f,t);if(to)o.frequency.exponentialRampToValueAtTime(to,t+d);
  g.gain.setValueAtTime(vol,t);g.gain.exponentialRampToValueAtTime(0.0001,t+d);o.connect(g);g.connect(dest||AU.sfx);o.start(t);o.stop(t+d+0.02);
}
function noise(d,vol,freq,when,dest){
  const c=AU.ctx;if(!c)return;const t=when||c.currentTime;
  const s=c.createBufferSource(),f=c.createBiquadFilter(),g=c.createGain();s.buffer=AU.noise;f.type='lowpass';f.frequency.setValueAtTime(freq,t);f.frequency.exponentialRampToValueAtTime(Math.max(60,freq/8),t+d);
  g.gain.setValueAtTime(vol,t);g.gain.exponentialRampToValueAtTime(0.0001,t+d);s.connect(f);f.connect(g);g.connect(dest||AU.sfx);s.start(t);s.stop(t+d);
}
function sfx(n){
  if(!AU.ctx||ST.sfx<=0)return;const t=AU.ctx.currentTime;
  if(n==='laser')tone(1100,0.08,'square',0.05,260);
  else if(n==='boom')noise(0.45,0.5,1800);
  else if(n==='ok')[523,659,784,1047].forEach((f,i)=>tone(f,0.14,'triangle',0.16,0,t+i*0.06));
  else if(n==='bad'){tone(180,0.32,'sawtooth',0.12,80);noise(0.2,0.2,500)}
  else if(n==='get')tone(620,0.14,'sine',0.2,1240);
  else if(n==='ui')tone(520,0.05,'square',0.04);
  else if(n==='unlock')[392,523,659,784,1047].forEach((f,i)=>tone(f,0.2,'triangle',0.13,0,t+i*0.08));
  else if(n==='ping')tone(1500,0.06,'sine',0.06);
}
// the welcome's gift (js/welcome.js): a chime, then a soft pop as each of n things appears (every `gap` s from `at` s),
// rising up a pentatonic scale, and a sparkle at the end. All scheduled on the audio clock: no timers.
function giftSound(n,at,gap){
  if(!AU.ctx||ST.sfx<=0)return;const t=AU.ctx.currentTime,P=[0,2,4,7,9];
  [523,659,784].forEach((f,i)=>tone(f,0.5,'triangle',0.1,0,t+i*0.07));
  for(let i=0;i<n;i++){const f=440*Math.pow(2,(P[i%5]+12*Math.floor(i/5))/12);tone(f,0.12,'sine',0.11,f*1.5,t+at+i*gap)}
  [1568,2093,2637].forEach((f,i)=>tone(f,0.35,'sine',0.05,0,t+at+n*gap+0.1+i*0.06));
}
const mN=n=>440*Math.pow(2,(n-69)/12);
const BASS=[45,0,45,0,52,0,45,0,41,0,41,0,48,0,43,0];
const CHORDS=[[57,60,64],[57,60,64],[53,57,60],[55,59,62]];
function musicTick(){
  const c=AU.ctx;if(!c||ST.music<=0||c.state!=='running')return;
  if(AU.next<c.currentTime)AU.next=c.currentTime+0.05;
  while(AU.next<c.currentTime+0.2){
    const s=AU.step%64,t=AU.next,bar=Math.floor(s/16),st=s%16;
    const b=BASS[st];if(b)tone(mN(b-(bar===2?4:bar===3?2:0)),0.22,'triangle',0.32,0,t,AU.mus);
    if(st%2===0){const ch=CHORDS[bar];tone(mN(ch[(st/2)%3]+12),0.12,'square',0.035,0,t,AU.mus)}
    if(st%4===2)noise(0.04,0.08,7000,t,AU.mus);
    AU.next+=0.135;AU.step++;
  }
}

/* Page hidden (phone locked, app switched, 2026-12-01): iOS slows timers to about once a second while the AudioContext
   keeps playing, so musicTick (every 50 ms, 0.2 s ahead) only scheduled scraps: slow, broken music until unlock.
   Hidden: pause a run, stop the voice, suspend the context. Visible: resume it (iOS may still want a tap: audioInit
   on pointerdown / keydown does that, also from iOS's 'interrupted' state) and restart music from now. The run stays
   paused. */
function audioWake(){
  const c=AU.ctx;if(!c)return;
  const restart=()=>{AU.next=c.currentTime+0.05};
  try{const r=c.resume();if(r&&r.then)r.then(restart,()=>{})}catch(e){}
  restart();
}
function audioHide(){
  if(typeof G!=='undefined'&&G.state==='play')pauseGame();
  stopVoice();
  const c=AU.ctx;if(c&&c.state!=='closed')try{const r=c.suspend();if(r&&r.catch)r.catch(()=>{})}catch(e){}
}
function audioShow(){if(AU.ctx&&AU.ctx.state!=='closed')audioWake()}
document.addEventListener('visibilitychange',()=>{if(document.hidden)audioHide();else audioShow()});
addEventListener('pagehide',audioHide);
addEventListener('pageshow',()=>{if(!document.hidden)audioShow()});

/* ================= SPEECH ================= */
const TTS={ok:'speechSynthesis' in window,voices:[],voice:null,last:null,
  started:false,tok:0,spoke:false,primed:false,silenceMs:2000}; // started: the last spoken list's first utterance fired onstart
/* Voice ranking (2026-11-30): iPhones list joke voices (Eddy, Flo, Grandma / Vovó…, all "Eloquence") among the pt-BR
   ones, often before Luciana, so the old "first pt-BR voice" fallback could pick one. Never default to them; prefer
   a downloaded Premium / Enhanced (Aprimorada) voice, then natural / neural (Edge), then Google (Chrome, Android). */
/* Speech language (L3): the pack's (js/direction.js): pt-BR for Estelar: Português, en-US for Estelar: English. */
const SPEECH_META=(window.ESTELAR_CONTENT&&window.ESTELAR_CONTENT.meta)||{};
const SPEECH_LANG=SPEECH_META.speech||'pt-BR',SPEECH_PRE=SPEECH_LANG.split('-')[0],SPEECH_REG=SPEECH_LANG.split('-')[1]||'';
const SPEECH_FULL=new RegExp(SPEECH_PRE+'[-_]'+SPEECH_REG,'i'),SPEECH_START=new RegExp('^'+SPEECH_PRE,'i'),SPEECH_REGION=new RegExp(SPEECH_REG,'i');
const JOKE_VOICE=/eloquence|\b(eddy|flo|grandma|grandpa|reed|rocko|sandy|shelley|albert|bad news|bahh|bells|boing|bubbles|cellos|good news|jester|organ|superstar|trinoids|whisper|wobble|zarvox)\b|vov[óô]/i;
function voiceScore(v){
  const id=v.name+' '+(v.voiceURI||'');let s=SPEECH_FULL.test(v.lang)?100:0;
  if(JOKE_VOICE.test(id))s-=80;
  if(/premium/i.test(id))s+=40;else if(/enhanced|aprimorad|natural|neural/i.test(id))s+=30;else if(/google/i.test(id))s+=15;
  if(/francisca/i.test(id))s+=5;else if(/luciana|felipe|thalita|antonio/i.test(id))s+=3;
  return s;
}
function loadVoices(){
  const all=TTS.ok?speechSynthesis.getVoices():[];
  TTS.voices=all.filter(v=>SPEECH_START.test(v.lang)).map(v=>[v,voiceScore(v)]).sort((a,b)=>b[1]-a[1]).map(a=>a[0]); // best first
  TTS.voice=TTS.voices.find(v=>v.name===ST.voice)||TTS.voices[0]||null;
  const best=TTS.voices[0]?voiceScore(TTS.voices[0]):0;
  const sel=$('#o-voice');if(sel){sel.innerHTML=(REC.files.size?'<option value="@rec">Gravada — natural (recomendada)</option>':'')+(TTS.voices.map(v=>`<option value="${esc(v.name)}">${esc(v.name)} (${esc(v.lang)})</option>`).join('')||(REC.files.size?'':'<option value="">— nenhuma voz em português —</option>'));if(recOn())sel.value='@rec';else if(TTS.voice)sel.value=TTS.voice.name}
  const w=$('#voicewarn');if(w)w.textContent=recOn()?'':!TTS.ok?'This browser has no text-to-speech.':!TTS.voices.length?(IS_IOS?'No Portuguese voice found. On iPhone: Settings → Accessibility → Spoken Content (or Read & Speak) → Voices → Português (Brasil), download Luciana (Premium or Enhanced), then reload.':IS_TOUCH?'No Portuguese voice found. On Android: Settings → search "Text-to-speech" → Google engine → install voice data → Português (Brasil), then reload.':'No Portuguese voice found. Chrome/Edge usually include one ("Google português do Brasil" / "Microsoft Francisca"); on Windows add it under Settings → Time & language → Speech.'):!TTS.voices.some(v=>SPEECH_REGION.test(v.lang))?'Only European Portuguese voices found — pronunciation will not be Brazilian.':IS_IOS&&best<130?'Tip: for a much more natural voice, Settings → Accessibility → Spoken Content (or Read & Speak) → Voices → Português (Brasil) → download Luciana (Premium or Enhanced), then reload.':'';
}
/* Recorded voice (2026-11-30): every line the game can say is recorded once with a free, offline Piper voice
   (tools/make_voice.py → voice/<hash>.mp3; voice/index.js lists them). A line with a recording plays from one reused
   <audio> element; a line without one, a failed file, or Configurações → Voz set to a device voice (ST.rec 0) uses the
   device's voice as before. The comp questions' two halves are separate recordings with a pause between. */
const TEST_LINE=SPEECH_META.testLine||'Atire naquela nave! O inimigo está nessa estação.';
const voiceKey=s=>s.replace(/…/g,'').normalize('NFC').replace(/\s+/g,' ').trim(); // same as tests/voice_lines.py
const vHash=s=>{let h=0x811c9dc5;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),0x01000193)>>>0;return h.toString(16).padStart(8,'0')};
// each direction's recordings: voice/index.js (pt-BR) and voice/en/index.js (en-US); the one matching SPEECH_LANG plays
const RECV=[window.ESTELAR_VOICE,window.ESTELAR_VOICE_EN].find(v=>v&&(v.lang||'pt-BR')===SPEECH_LANG)||null;
const REC={files:new Set((RECV&&RECV.files)||[]),base:(RECV&&RECV.base)||'voice/',a:null,timer:0,unlocked:false};
const recOn=()=>REC.files.size>0&&ST.rec!==0;
// → [{src,text}|{pause}], or null when a spoken line has no recording (then the whole list uses the device voice)
function recPlan(list){
  const plan=[];
  for(const s of list){
    const k=voiceKey(s);
    if(/\p{L}/u.test(k)){const h=vHash(k);if(!REC.files.has(h))return null;plan.push({src:REC.base+h+'.mp3',text:k})}
    if(/…\s*$/.test(s))plan.push({pause:true});
  }
  return plan;
}
function recAudio(){if(!REC.a){REC.a=new Audio();REC.a.preload='auto'}return REC.a}
function recStop(){clearTimeout(REC.timer);const a=REC.a;if(a){a.onended=a.onerror=a.onplaying=null;try{a.pause()}catch(e){}}}
// iPhone Safari plays audio only after a play() inside a tap: the first tap plays the line itself, or this silent clip
function recUnlock(){
  if(REC.unlocked||!REC.files.size||!RECV.silent)return;
  const a=recAudio();a.src=RECV.silent;
  try{const p=a.play();REC.unlocked=true;if(p&&p.catch)p.catch(()=>{REC.unlocked=false})}catch(e){}
}
const SLOW=0.7; // 🐢 Ouvir devagar: this x the speech speed setting
function recPlay(plan,tok,f){
  const a=recAudio();let i=0;
  if(plan[0]&&plan[0].pause)recUnlock();
  const fallback=from=>{if(tok!==TTS.tok)return;recStop();const rest=plan.slice(from).filter(x=>!x.pause).map(x=>x.text);if(rest.length)ttsSpeak(rest,tok,f)};
  const next=()=>{
    if(tok!==TTS.tok)return;const at=i,it=plan[i++];if(!it)return;
    if(it.pause){REC.timer=setTimeout(next,450/(ST.rate*(f||1)));return}
    a.onplaying=()=>{REC.unlocked=true;if(tok===TTS.tok)TTS.started=true};
    a.onended=()=>{REC.timer=setTimeout(next,120)};
    a.onerror=()=>fallback(at); // missing / unreadable file: say the rest with the device voice
    a.src=it.src;a.defaultPlaybackRate=a.playbackRate=(+ST.rate||1)*(f||1);a.preservesPitch=a.webkitPreservesPitch=true; // slow = same voice, not lower
    try{const p=a.play();if(p&&p.catch)p.catch(e=>{if(e&&e.name==='NotAllowedError')fallback(at)})}catch(e){fallback(at)}
  };
  next();
}
// after REC: loadVoices reads it
loadVoices();if(TTS.ok)speechSynthesis.onvoiceschanged=loadVoices;
function stopVoice(){TTS.tok++;recStop();if(TTS.ok)try{speechSynthesis.cancel()}catch(e){}}
function speak(list,f){ // f: speed factor (SLOW for 🐢), else 1
  if(MODE()==='text')return;
  const plan=recOn()?recPlan(list):null;
  if(!plan&&!TTS.ok)return;
  TTS.last=list;TTS.started=false;TTS.spoke=true;const tok=++TTS.tok;
  recStop();
  if(plan){TTS.recSpoke=true; // a recording: the device voice was not used in this tap (B2)
    if(TTS.ok)try{if(speechSynthesis.speaking||speechSynthesis.pending)speechSynthesis.cancel()}catch(e){}
    recPlay(plan,tok,f);return;
  }
  ttsSpeak(list,tok,f);
}
function ttsSpeak(list,tok,f){
  if(!TTS.ok)return;
  // cancel only when something is queued: on iPhone Safari a speak() straight after cancel() is sometimes dropped
  try{if(speechSynthesis.speaking||speechSynthesis.pending)speechSynthesis.cancel();if(speechSynthesis.paused)speechSynthesis.resume()}catch(e){}
  list.forEach(s=>{if(!s.trim())return;const u=new SpeechSynthesisUtterance(s);u.lang=TTS.voice?TTS.voice.lang:SPEECH_LANG;if(TTS.voice)u.voice=TTS.voice;u.rate=ST.rate*(f||1);
    u.onstart=()=>{if(tok===TTS.tok)TTS.started=true};speechSynthesis.speak(u)});
  queueHush(tok);
}
/* Keep-alive (2026-11-29): on the owner's iPhone the screen froze ~0.32 s as a spoken sentence ended, and never with
   Só texto (stutter probe). ('playback' audio mode didn't help and was undone.) So during a run, each spoken sentence
   is followed by a silent one (volume 0, ~1 min) that keeps the voice busy until the next speak(), which cancels it,
   as do pause, quit and the end of the run. If it ends by itself it is queued again, unless it ended within 2 s
   (the phone skipped it), so it can never loop. */
const HUSH='o '.repeat(300);
function queueHush(tok){
  if(!TTS.ok||G.state!=='play')return;
  try{const u=new SpeechSynthesisUtterance(HUSH),t0=Date.now();u.volume=0;u.lang=TTS.voice?TTS.voice.lang:SPEECH_LANG;if(TTS.voice)u.voice=TTS.voice;u.__hush=1;
    u.onend=()=>{if(tok===TTS.tok&&G.state==='play'&&Date.now()-t0>2000)queueHush(tok)};speechSynthesis.speak(u)}catch(e){}
}
// Safari only lets a page speak after a speak() inside a tap: the tap that starts a run speaks its first question,
// or (if that question isn't spoken) this silent utterance.
function primeSpeech(){
  if(!TTS.ok||TTS.primed)return;TTS.primed=true;
  try{const u=new SpeechSynthesisUtterance(' ');u.volume=0;u.lang=SPEECH_LANG;speechSynthesis.speak(u)}catch(e){}
}
function primeVoice(){primeSpeech();recUnlock()}
/* ---------- Ouvir (listening only): never stuck ----------
   textHidden: the question's text is hidden because the step is listening-only. If the voice hasn't started
   ~2 s after speaking (speech blocked), the text appears with a note. "Mostrar texto" (T / LB / button) shows it
   any time. Either way the question counts like a hint: a right answer gets no memory credit (M3 rule).
   A muted phone or zero volume still fires onstart, so the button is the safety net there. */
const textHidden=q=>!!q&&MODE()==='audio'&&!q.shown&&!q.writeFirst&&(G.phase==='arrive'||G.phase==='active'); // a wrong answer's panel already shows the text
function watchSpeech(q){
  const tok=TTS.tok;
  setTimeout(()=>{if(tok!==TTS.tok||TTS.started||G.q!==q||G.state!=='play'||!textHidden(q))return;revealText(q,'silence')},TTS.silenceMs);
}
function revealText(q,why){
  q=q||G.q;if(!q||!textHidden(q)||G.writeOpen)return false;
  q.shown=why||'button';q.hinted=true;
  renderPanel('ask');
  if(why==='silence')$('#qhint').innerHTML='<span style="color:var(--cy)">Sem som? O texto apareceu.</span>';
  return true;
}
// 🔊 again (R / Y), 🐢 slowly (V / controller Back): the order while it's open, else the whole sentence
function replay(slow){const f=slow?SLOW:1;if(G.q){if(G.phase==='active'||G.phase==='arrive'||G.phase==='retry')speakQ(G.q,f);else speak([G.q.full],f)}}
function speakQ(q,f){
  if(q.type!=='comp')speak([q.full],f);
  else speak(q.parts[0].trim()?[q.parts[0].trim()+' …',q.parts[1].trim()||'']:['…',q.parts[1].trim()],f);
  if(textHidden(q))watchSpeech(q);
}

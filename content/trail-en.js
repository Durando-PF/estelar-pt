/* Estelar: English — the trail for direction 'en'. Pure data → window.ESTELAR_PACKS.en.trail.
   Same rules and shape as content/trail.js (read its header). Differences:
   - Step ids start with 'en-' (saved in the en save; never rename or reuse one).
   - Names and descriptions are game interface: English.
   - Cargo units (en-c…) and grammar units (en-u…, game 'shooter'): their forms are '<topic>:<word>' from
     content/shooter-en.js ('art:-' = no article). LEARNING_DESIGN_EN.md lists the units. */
(function(){
'use strict';
const STEP_TYPES={
 aprender:{name:'Learn',icon:'📖',n:8,hint:'easy',opts:3,bubbles:8,mode:null,pool:'step',desc:'First contact, with hints.',img:'art/map/node_aprender.webp'},
 praticar:{name:'Practice',icon:'🎯',n:10,hint:'auto',opts:null,mode:null,pool:'step',desc:'Normal practice; the hints fade as you get it right.',img:'art/map/node_praticar.webp'},
 ouvir:{name:'Listen',icon:'🎧',n:10,hint:'auto',opts:null,mode:'audio',pool:'step',desc:'Audio only: listen and answer. The text shows afterwards.',img:'art/map/node_ouvir.webp'},
 revisar:{name:'Review',icon:'🔁',n:10,hint:'auto',opts:null,mode:null,pool:'review',desc:'Your weakest words, from earlier units too.',img:'art/map/node_revisar.webp',imgIcon:true},
 escrever:{name:'Write',icon:'✍️',n:8,hint:'auto',opts:3,mode:null,pool:'step',write:1,desc:"Write each object's name, then grab it.",img:'art/map/node_escrever.webp'},
 chefe:{name:'Boss',icon:'👾',n:12,hint:'none',opts:4,mode:null,pool:'boss',boss:true,desc:'No hints, four options. The unit test.',img:'art/map/node_chefe.webp'}
};
const STARS=[70,85,95];
const RECOMMEND={reviewDue:5,sideEvery:3};
const XP={correct:10,mastered:3,star:15};
const RANKS=[
 {name:'Cadet',xp:0},{name:'Ensign',xp:250},{name:'Pilot',xp:600},
 {name:'Lieutenant',xp:1200},{name:'Captain',xp:2000},{name:'Commander',xp:3200}
];
const UNITS=[
 {id:'en-c1',cefr:'A1',num:1,game:'objects',side:'en-u1',title:'Cargo 1',name:'Lost cargo · first things',steps:[
   {id:'en-c1-learn-1',type:'aprender',forms:['car','house','money','clothes','phone']},
   {id:'en-c1-learn-2',type:'aprender',forms:['key','book','chair','shoe','watch']},
   {id:'en-c1-learn-3',type:'aprender',forms:['backpack','bike','computer','bed','bag','cup']},
   {id:'en-c1-practice',type:'praticar',n:12},{id:'en-c1-listen',type:'ouvir'},
   {id:'en-c1-write',type:'escrever'},{id:'en-c1-boss',type:'chefe',write:0.3}]},
 {id:'en-c2',cefr:'A1',num:2,game:'objects',side:'en-u2',title:'Cargo 2',name:'At home and food',steps:[
   {id:'en-c2-learn-1',type:'aprender',forms:['door','couch','TV','light bulb','shower','bathtub']},
   {id:'en-c2-learn-2',type:'aprender',forms:['candle','broom','gift','scissors','umbrella']},
   {id:'en-c2-learn-3',type:'aprender',forms:['apple','bread','coffee','cheese','egg','banana','cake']},
   {id:'en-c2-learn-4',type:'aprender',forms:['pizza','ice cream','carrot','tomato','grapes','milk','orange','strawberry']},
   {id:'en-c2-practice',type:'praticar',n:12},{id:'en-c2-listen',type:'ouvir'},
   {id:'en-c2-write',type:'escrever'},{id:'en-c2-boss',type:'chefe',write:0.3}]},
 {id:'en-c3',cefr:'A1',num:3,game:'objects',side:'en-u3',title:'Cargo 3',name:'Clothes, getting around and nature',steps:[
   {id:'en-c3-learn-1',type:'aprender',forms:['dress','pants','hat','sock','coat']},
   {id:'en-c3-learn-2',type:'aprender',forms:['cap','glove','tie','boot']},
   {id:'en-c3-learn-3',type:'aprender',forms:['bus','plane','boat','train','motorcycle','truck','taxi','helicopter']},
   {id:'en-c3-learn-4',type:'aprender',forms:['tree','flower','sun','moon','star','mountain','beach','ocean','cloud']},
   {id:'en-c3-practice',type:'praticar',n:12},{id:'en-c3-listen',type:'ouvir'},
   {id:'en-c3-write',type:'escrever'},{id:'en-c3-boss',type:'chefe',write:0.3}]},
 {id:'en-c4',cefr:'A1',num:4,game:'objects',side:'en-u4',title:'Cargo 4',name:'The body',steps:[
   {id:'en-c4-learn-1',type:'aprender',forms:['eye','nose','ear','mouth','tooth','tongue']},
   {id:'en-c4-learn-2',type:'aprender',forms:['hand','foot','leg','arm','finger','nail']},
   {id:'en-c4-learn-3',type:'aprender',forms:['hair','beard','brain','heart','lung','bone','blood']},
   {id:'en-c4-practice',type:'praticar',n:12},{id:'en-c4-listen',type:'ouvir'},
   {id:'en-c4-write',type:'escrever'},{id:'en-c4-boss',type:'chefe',write:0.3}]},
 {id:'en-c5',cefr:'A1',num:5,game:'objects',side:'en-u5',title:'Cargo 5',name:'Animals',steps:[
   {id:'en-c5-learn-1',type:'aprender',forms:['dog','cat','horse','cow','pig','chicken','duck']},
   {id:'en-c5-learn-2',type:'aprender',forms:['fish','bird','mouse','rabbit','sheep','snake','spider']},
   {id:'en-c5-learn-3',type:'aprender',forms:['lion','giraffe','monkey','elephant','butterfly','bee']},
   {id:'en-c5-practice',type:'praticar',n:12},{id:'en-c5-listen',type:'ouvir'},
   {id:'en-c5-write',type:'escrever'},{id:'en-c5-boss',type:'chefe',write:0.3}]},
 {id:'en-c6',cefr:'A1',num:6,game:'objects',side:'en-u6',title:'Cargo 6',name:'People and jobs',steps:[
   {id:'en-c6-learn-1',type:'aprender',forms:['boy','girl','man','woman','baby','grandfather','grandmother']},
   {id:'en-c6-learn-2',type:'aprender',forms:['friend','doctor','nurse','teacher','police officer','mechanic']},
   {id:'en-c6-learn-3',type:'aprender',forms:['cook','student','singer','firefighter','pilot','farmer','scientist']},
   {id:'en-c6-practice',type:'praticar',n:12},{id:'en-c6-listen',type:'ouvir'},
   {id:'en-c6-write',type:'escrever'},{id:'en-c6-boss',type:'chefe',write:0.3}]}
];
const g=(t,w)=>w.map(x=>t+':'+x);
UNITS.push(
 {id:'en-u1',cefr:'A1',num:1,game:'shooter',title:'Unit 1',name:'a / an / no article',forms:g('art',['a','an','the','-']),steps:[
   {id:'en-u1-learn-1',type:'aprender',forms:g('art',['a','an'])},
   {id:'en-u1-learn-2',type:'aprender',forms:g('art',['the','-'])},
   {id:'en-u1-practice',type:'praticar',n:12},{id:'en-u1-listen',type:'ouvir'},{id:'en-u1-boss',type:'chefe'}]},
 {id:'en-u2',cefr:'A1',num:2,game:'shooter',title:'Unit 2',name:'in / on / at · places',forms:g('place',['in','on','at']),steps:[
   {id:'en-u2-learn-1',type:'aprender',forms:g('place',['in','on'])},
   {id:'en-u2-learn-2',type:'aprender',forms:g('place',['in','on','at'])},
   {id:'en-u2-practice',type:'praticar',n:12},{id:'en-u2-listen',type:'ouvir'},
   {id:'en-u2-review',type:'revisar'},{id:'en-u2-boss',type:'chefe'}]},
 {id:'en-u3',cefr:'A1',num:3,game:'shooter',title:'Unit 3',name:'in / on / at · time',forms:g('time',['in','on','at']),steps:[
   {id:'en-u3-learn-1',type:'aprender',forms:g('time',['in','on'])},
   {id:'en-u3-learn-2',type:'aprender',forms:g('time',['in','on','at'])},
   {id:'en-u3-practice',type:'praticar',n:12},{id:'en-u3-listen',type:'ouvir'},
   {id:'en-u3-review',type:'revisar'},{id:'en-u3-boss',type:'chefe'}]},
 {id:'en-u4',cefr:'A1',num:4,game:'shooter',title:'Unit 4',name:'this / that / these / those',forms:g('dem',['this','that','these','those']),steps:[
   {id:'en-u4-learn-1',type:'aprender',forms:g('dem',['this','that'])},
   {id:'en-u4-learn-2',type:'aprender',forms:g('dem',['these','those'])},
   {id:'en-u4-practice',type:'praticar',n:12},{id:'en-u4-listen',type:'ouvir'},
   {id:'en-u4-review',type:'revisar'},{id:'en-u4-boss',type:'chefe'}]},
 {id:'en-u5',cefr:'A1',num:5,game:'shooter',title:'Unit 5',name:'his / her / its / their',forms:g('poss',['his','her','its','their']),steps:[
   {id:'en-u5-learn-1',type:'aprender',forms:g('poss',['his','her'])},
   {id:'en-u5-learn-2',type:'aprender',forms:g('poss',['its','their'])},
   {id:'en-u5-practice',type:'praticar',n:12},{id:'en-u5-listen',type:'ouvir'},
   {id:'en-u5-review',type:'revisar'},{id:'en-u5-boss',type:'chefe'}]},
 {id:'en-u6',cefr:'A1',num:6,game:'shooter',title:'Unit 6',name:"do / does / don't / doesn't",forms:g('aux',['do','does',"don't","doesn't"]),steps:[
   {id:'en-u6-learn-1',type:'aprender',forms:g('aux',['do','does'])},
   {id:'en-u6-learn-2',type:'aprender',forms:g('aux',["don't","doesn't"])},
   {id:'en-u6-practice',type:'praticar',n:12},{id:'en-u6-listen',type:'ouvir'},
   {id:'en-u6-review',type:'revisar'},{id:'en-u6-boss',type:'chefe'}]}
);
// Worlds (W): the same three kinds as Portuguese; Verbs and Whose is it? grow in V and PO.
const WORLDS=[
 {id:'en-w-little',name:'Little words',line:'a / an / the · in / on / at · this / that',units:['en-u1','en-u2','en-u3','en-u4'],
  groups:[{name:'a / an / the',units:['en-u1']},{name:'in / on / at',units:['en-u2','en-u3']},{name:'this / that',units:['en-u4']}]},
 {id:'en-w-whose',name:'Whose is it?',line:'his / her / its / their',units:['en-u5']},
 {id:'en-w-verbs',name:'Verbs',line:"do / does / don't / doesn't",units:['en-u6']}
];
const LOOKS={
 'en-u1':{color:'#2ec4a6',shade:'#1f8f79',light:'#a6f0e0',img:'art/map/planet_earth.webp'},
 'en-u2':{color:'#f08a3c',shade:'#c0621f',light:'#ffd0a6',ring:'#ffe08a',img:'art/map/planet_purple_ringed.webp'},
 'en-u3':{color:'#ef5b6b',shade:'#b83a49',light:'#ffc0c7',img:'art/map/planet_mars.webp'},
 'en-u4':{color:'#f2c14e',shade:'#c39223',light:'#fff0bf',img:'art/map/planet_ice.webp'},
 'en-u5':{color:'#4aa3f0',shade:'#2a73b8',light:'#c4e3ff',img:'art/map/planet_moon.webp'},
 'en-u6':{color:'#8fd14f',shade:'#5f9c2a',light:'#dcf5bf',ring:'#ffb3ef',img:'art/map/planet_green_ringed.webp'}
};
const STATION={color:'#3d7bd9',shade:'#2a5aa8',light:'#9fe8ff',img:'art/map/station.webp'};
UNITS.forEach(u=>{if(LOOKS[u.id])u.look=LOOKS[u.id];else if(u.game==='objects')u.look=STATION});
const P=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};
(P.en=P.en||{}).trail={STEP_TYPES,STARS,XP,RANKS,UNITS,WORLDS,RECOMMEND};
})();

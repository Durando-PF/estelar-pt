/* Estelar: English — the trail for direction 'en'. Pure data → window.ESTELAR_PACKS.en.trail.
   Same rules and shape as content/trail.js (read its header). Differences:
   - Step ids start with 'en-' (saved in the en save; never rename or reuse one).
   - Names and descriptions are game interface: English.
   - L3: cargo units only. English grammar units (Atirador) arrive in L4 (LEARNING_DESIGN_EN.md). */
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
const RECOMMEND={reviewDue:5};
const XP={correct:10,mastered:3,star:15};
const RANKS=[
 {name:'Cadet',xp:0},{name:'Ensign',xp:250},{name:'Pilot',xp:600},
 {name:'Lieutenant',xp:1200},{name:'Captain',xp:2000},{name:'Commander',xp:3200}
];
const UNITS=[
 {id:'en-c1',cefr:'A1',num:1,game:'objects',title:'Unit 1',name:'Lost cargo · first things',steps:[
   {id:'en-c1-learn-1',type:'aprender',forms:['car','house','money','clothes','phone']},
   {id:'en-c1-learn-2',type:'aprender',forms:['key','book','chair','shoe','watch']},
   {id:'en-c1-learn-3',type:'aprender',forms:['backpack','bike','computer','bed','bag','cup']},
   {id:'en-c1-practice',type:'praticar',n:12},{id:'en-c1-listen',type:'ouvir'},
   {id:'en-c1-write',type:'escrever'},{id:'en-c1-boss',type:'chefe',write:0.3}]},
 {id:'en-c2',cefr:'A1',num:2,game:'objects',title:'Unit 2',name:'At home and food',steps:[
   {id:'en-c2-learn-1',type:'aprender',forms:['door','couch','TV','light bulb','shower','bathtub']},
   {id:'en-c2-learn-2',type:'aprender',forms:['candle','broom','gift','scissors','umbrella']},
   {id:'en-c2-learn-3',type:'aprender',forms:['apple','bread','coffee','cheese','egg','banana','cake']},
   {id:'en-c2-learn-4',type:'aprender',forms:['pizza','ice cream','carrot','tomato','grapes','milk','orange','strawberry']},
   {id:'en-c2-practice',type:'praticar',n:12},{id:'en-c2-listen',type:'ouvir'},
   {id:'en-c2-write',type:'escrever'},{id:'en-c2-boss',type:'chefe',write:0.3}]},
 {id:'en-c3',cefr:'A1',num:3,game:'objects',title:'Unit 3',name:'Clothes, getting around and nature',steps:[
   {id:'en-c3-learn-1',type:'aprender',forms:['dress','pants','hat','sock','coat']},
   {id:'en-c3-learn-2',type:'aprender',forms:['cap','glove','tie','boot']},
   {id:'en-c3-learn-3',type:'aprender',forms:['bus','plane','boat','train','motorcycle','truck','taxi','helicopter']},
   {id:'en-c3-learn-4',type:'aprender',forms:['tree','flower','sun','moon','star','mountain','beach','ocean','cloud']},
   {id:'en-c3-practice',type:'praticar',n:12},{id:'en-c3-listen',type:'ouvir'},
   {id:'en-c3-write',type:'escrever'},{id:'en-c3-boss',type:'chefe',write:0.3}]}
];
const SECTORS=[{id:'en-s1',name:'First orbit',look:'orbit',units:['en-c1','en-c2','en-c3']}];
const STATION={color:'#3d7bd9',shade:'#2a5aa8',light:'#9fe8ff',img:'art/map/station.webp'};
UNITS.forEach(u=>{if(u.game==='objects')u.look=STATION});
const P=window.ESTELAR_PACKS=window.ESTELAR_PACKS||{};
(P.en=P.en||{}).trail={STEP_TYPES,STARS,XP,RANKS,UNITS,SECTORS,RECOMMEND};
})();

'use strict';
const el = id => document.getElementById(id);
const all = selector => [...document.querySelectorAll(selector)];
const icon = path => '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="'+path+'"/></svg>';
const wave = document.querySelector('.waves');
for(let i=0;i<22;i++){
  const path=document.createElementNS(wave.namespaceURI,'path');
  path.setAttribute('d','M-10 '+(230+i*8)+'C280 530 660 '+(i*17-60)+' 1010 '+(140+i*12));
  path.setAttribute('fill','none');
  path.setAttribute('stroke','currentColor');
  wave.append(path);
}
function theme(dark){
  document.documentElement.classList.toggle('dark',dark);
  el('theme').innerHTML=icon(dark?'M12 2l2 4 5-1-1 5 4 2-4 2 1 5-5-1-2 4-2-4-5 1 1-5-4-2 4-2-1-5 5 1z':'M20 15A10 10 0 0 1 9 3a9.5 9.5 0 1 0 11 12');
}
theme(matchMedia('(prefers-color-scheme:dark)').matches);
el('theme').onclick=()=>theme(!document.documentElement.classList.contains('dark'));
const apps={
  dewdrop:['Dewdrop','Tasks stay in this tab'],
  moxi:['moxi','Music continues across apps'],
  kairokey:['KairoKey','Typing stays in this tab']
};
function navigate(){
  const app=location.hash.slice(1);
  const active=Object.hasOwn(apps,app)?app:'dewdrop';
  for(const section of all('section')) section.hidden=section.id!==active;
  for(const link of all('nav a')){
    if(link.hash==='#'+active) link.setAttribute('aria-current','page');
    else link.removeAttribute('aria-current');
  }
  el('hint').textContent=apps[active][1];
  el('source').href='https://github.com/MohitXCode/'+apps[active][0];
}
window.addEventListener('hashchange',navigate);
navigate();

// Dewdrop
function progress(){
  const list=all('#tasks input');
  const done=list.filter(c=>c.checked).length;
  el('count').textContent=done+' / '+list.length;
  el('progress').max=list.length||1;
  el('progress').value=done;
}
function addTask(name,done=false){
  const item=document.createElement('li');
  const label=document.createElement('label');
  const box=document.createElement('input');
  const text=document.createElement('span');
  const remove=document.createElement('button');
  box.type='checkbox';
  box.checked=done;
  box.onchange=progress;
  text.textContent=name;
  remove.textContent='×';
  remove.setAttribute('aria-label','Delete '+name);
  remove.onclick=()=>{item.remove();progress()};
  label.append(box,text);
  item.append(label,remove);
  el('tasks').append(item);
  progress();
}
addTask('Review changes',true);
addTask('Run tests');
addTask('Publish release');
el('add').onsubmit=e=>{
  e.preventDefault();
  const name=el('task').value.trim();
  if(!name)return;
  addTask(name);
  el('task').value='';
  el('task').focus();
  el('tasks').scrollTop=el('tasks').scrollHeight;
};
const duration=25*60*1000;
let left=duration,deadline=0;
function format(s){return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')}
function tick(){
  el('clock').textContent=new Date().toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'});
  if(deadline){
    left=Math.max(0,deadline-Date.now());
    if(!left)deadline=0;
  }
  el('remaining').textContent=left?format(Math.ceil(left/1000)):'Session complete';
  el('timer').textContent=deadline?'Ⅱ Pause':left&&left<duration?'▷ Resume':'▷ Start focus';
}
el('timer').onclick=()=>{
  if(deadline){left=Math.max(0,deadline-Date.now());deadline=0}
  else deadline=Date.now()+(left||duration);
  tick();
};
el('reset').onclick=()=>{deadline=0;left=duration;tick()};
setInterval(tick,500);
tick();

// Moxi
const audio=el('audio');
const tracks=[
  ['Deep Work','0:24','#ffca9d,#c084fc,#4338ca'],
  ['Blue Hour','0:19','#a5f3fc,#2563eb,#172554'],
  ['Slow Sunday','0:29','#fef3c7,#fb923c,#be185d']
];
let current=0;
audio.volume=.4;
function play(){
  el('soundStatus').textContent='';
  audio.play().catch(e=>{if(e.name!=='AbortError')el('soundStatus').textContent='Playback stopped. Press play to retry.'});
}
function select(i,start=true){
  current=(i+tracks.length)%tracks.length;
  const [name,,colors]=tracks[current];
  el('track').textContent=name;
  el('cover').style.background='linear-gradient(135deg,'+colors+')';
  el('seek').value=0;
  audio.src=current+'.mp3';
  all('#tracks button').forEach((btn,n)=>btn.setAttribute('aria-pressed',String(n===current)));
  if(start)play();
}
tracks.forEach(([name,length],i)=>{
  const b=document.createElement('button');
  b.innerHTML='<span>'+name+'</span><span>'+length+'</span>';
  b.onclick=()=>select(i);
  el('tracks').append(b);
});
function sync(){
  const on=!audio.paused;
  el('playing').hidden=!on;
  el('moxi').classList.toggle('on',on);
  el('play').innerHTML=icon(on?'M5 4h5v16H5zM14 4h5v16h-5z':'M6 3l15 9-15 9z');
  el('play').setAttribute('aria-label',on?'Pause':'Play');
}
el('prev').innerHTML=icon('M3 4h3v16H3zM6 12l14-8v16z');
el('next').innerHTML=icon('M18 4h3v16h-3zM18 12L4 4v16z');
el('prev').onclick=()=>select(current-1);
el('next').onclick=()=>select(current+1);
el('play').onclick=()=>audio.paused?play():audio.pause();
audio.onplay=audio.onpause=sync;
audio.ontimeupdate=()=>{if(audio.duration)el('seek').value=100*audio.currentTime/audio.duration};
el('seek').oninput=()=>{if(audio.duration)audio.currentTime=audio.duration*el('seek').value/100};
select(0,false);
sync();

// KairoKey
const samples=['const ready = true;','let count = tasks.length;','fn main() { run(); }','print("Hello, world!")','SELECT * FROM projects;','return items.map(x => x.id);'];
let index=0,start=0,previous=0,attempts=0,correct=0,delays=[],prior='';
const input=el('typing');
function paint(){
  el('prompt').replaceChildren();
  [...samples[index]].forEach((char,i)=>{
    const cell=document.createElement('span');
    cell.textContent=char;
    cell.className=i===input.value.length?'cursor':i>=input.value.length?'':input.value[i]===char?'ok':'bad';
    el('prompt').append(cell);
  });
}
function resetTyping(focus=true){
  start=previous=attempts=correct=0;delays=[];prior='';
  input.value='';input.readOnly=false;input.maxLength=samples[index].length;
  el('speed').textContent='0';el('accuracy').textContent='—';
  el('feedback').textContent='Type the line above.';
  el('chart').replaceChildren();
  paint();
  if(focus)input.focus();
}
input.onpaste=e=>{e.preventDefault();el('feedback').textContent='Type the snippet to measure timing.'};
input.oninput=()=>{
  const now=performance.now(),value=input.value,target=samples[index];
  if(!value){resetTyping();return}
  if(!start)start=now;
  const delta=value.length-prior.length;
  if(delta>=0){
    const pos=Math.max(0,(input.selectionStart??value.length)-Math.max(1,delta));
    for(let i=pos;i<pos+Math.max(1,delta);i++){
      attempts++;
      if(value[i]===target[i])correct++;
    }
    if(previous)delays.push(now-previous);
  }
  previous=now;
  prior=value;
  paint();
  const matched=[...value].filter((c,i)=>c===target[i]).length;
  el('accuracy').textContent=Math.round(100*correct/Math.max(1,attempts))+'%';
  el('speed').textContent=now>start?Math.round(Math.max(0,matched-1)*12000/(now-start)):0;
  el('chart').replaceChildren();
  delays.slice(-18).forEach(ms=>{
    const bar=document.createElement('b');
    bar.style.height=Math.min(30,Math.max(3,ms/14))+'px';
    bar.title=Math.round(ms)+' ms';
    el('chart').append(bar);
  });
  input.readOnly=value===target;
  el('feedback').textContent=input.readOnly?'Complete! Try the next snippet.':matched!==value.length?'Correct the highlighted characters.':value.length+' / '+target.length;
};
el('change').onclick=()=>{index=(index+1)%samples.length;resetTyping()};
el('retry').onclick=()=>resetTyping();
resetTyping(false);

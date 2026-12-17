const $ = id => document.getElementById(id);
const paths = {
  tune:'M3 6h5m4 0h9M3 18h10m4 0h4M8 3v6m9 6v6M3 12h13m4 0h1m-5-3v6',
  chart:'M4 20V10m5 10V4m5 16v-7m5 7V7',
  edit:'M12 4H5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h13a2 2 0 0 0 2-2v-7M19 3l2 2-11 11-4 1 1-4 11-11z',
  trash:'M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14M10 11v6m4-6v6',
  lock:'M6 10h12a1 1 0 0 1 1 1v9H5v-9a1 1 0 0 1 1-1M8 10V7a4 4 0 0 1 8 0v3m-4 4v2',
  pulse:'M2 12h5l3-9 4 18 3-9h5',
  info:'M12 22a10 10 0 1 0 0-20 10 10 0 1 0 0 20M12 11v5m0-9v.3',
  sun:'M12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
  moon:'M21 14a9 9 0 1 1-11-11 9 9 0 0 0 11 11Z',
  sentiment:'M12 22a10 10 0 1 0 0-20 10 10 0 1 0 0 20M8 14q4 5 8 0M9 9v1m6-1v1',
  emotion:'M12 21 3 12C-2 4 8 0 12 7c4-7 14-3 9 5Z',
  toxicity:'M12 2 3.5 5v6Q4 18 12 22q8-4 8.5-11V5ZM8 12l3 3 5-6',
  irony:'M4 4h16a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H9l-5 4v-4H3V5a1 1 0 0 1 1-1M7 9h3v3H8m6-3h3v3h-2',
  sarcasm:'M12 22a10 10 0 1 0 0-20 10 10 0 1 0 0 20M8 16l8-2M8 9h2m5-1v2',
  context:'M10 14a5 5 0 0 0 7 0l4-4a5 5 0 0 0-7-7l-3 3m3 4a5 5 0 0 0-7 0l-4 4a5 5 0 0 0 7 7l3-3',
  arrow:'M6 9l6 6 6-6',clock:'M12 22a10 10 0 1 0 0-20 10 10 0 1 0 0 20M12 6v6l4 2',
  refresh:'M3 11a9 9 0 1 1 2 7M3 4v7h7'
};
function icon(name, cls='') {
  const node = document.createElementNS('http://www.w3.org/2000/svg','svg');
  Object.entries({viewBox:'0 0 24 24', fill:'none',stroke:'currentColor','stroke-width':'1.75',
    'stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true', class:cls})
    .forEach(([k,v])=>node.setAttribute(k,v));
  const path = document.createElementNS(node.namespaceURI,'path');
  path.setAttribute('d',paths[name] || paths.pulse);
  node.append(path);
  return node;
}
document.querySelectorAll('[data-icon]').forEach(n=>n.replaceWith(icon(n.dataset.icon)));
function drawWave(){
  const wave = $('wave');
  for(let i=0;i<38;i++){
    const p = document.createElementNS(wave.namespaceURI,'path');
    let d='';
    for(let x=0;x<=480;x+=2){
      const u=x/480, t=i/37;
      const amp = Math.sin(Math.PI*u)**1.45;
      const y=68 + amp*(39*Math.sin(13*u+2.7*t)+18*Math.sin(24*u-3*t)+20*(t-.5));
      d+=(x?'L':'M')+x+' '+y.toFixed(2);
    }
    p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke','#ff7843');
    p.setAttribute('stroke-width','.85');p.setAttribute('opacity',String(.26+.55*i/37));wave.append(p);
  }
}
drawWave();
const colors={sentiment:'#61d4ad',emotion:'#ff8c94',toxicity:'#79b5ff',irony:'#eeb865',sarcasm:'#bb9afa',context:'#64cddc'};
const samples=[
  ['Thanks for staying late to help with the launch. I really appreciate all the work you put in!','The sender is grateful for the help.'],
  ['Great job breaking the production server again. Exactly what we needed on a Friday.','The production server is working correctly.'],
  ['You are an idiot. Stop wasting time and fix the report now.','The sender wants the report fixed.']
];
const explanations={
  sentiment:'The strongest of three sentiment labels.',
  emotion:'Highest scoring emotion. More than one label can apply, and a low score can mean no clear emotion.',
  toxicity:'Highest score across six toxicity labels. The review threshold comes from the local Protect policy.',
  irony:'This experimental model can mistake sincere appreciation for irony.',
  sarcasm:'The checkpoint does not define which label means sarcasm. Treat these scores as diagnostic only.',
  context:'Tests whether the message supports, contradicts or leaves the claim unresolved.'
};
const title = value => value.replaceAll('_',' ').replace(/^./,c=>c.toUpperCase());
const percent = v => v<1&&v>=.9995?'>99.9%':v>0&&v<.0005?'<0.1%':(100*v).toFixed(1)+'%';
const node=(tag,cls,text)=>{
  const el=document.createElement(tag);
  if(cls)el.className=cls;
  if(text!==undefined)el.textContent=text;
  return el;
};
function nameCell(name){
  const el=node('span','row-name'),sym=node('span','symbol');
  sym.append(icon(name));el.append(sym,title(name));return el;
}
function bar(value){
  const bg=node('span','track'),fill=node('span','fill');
  fill.style.setProperty('--width',percent(value));bg.append(fill);return bg;
}
function detail(name){
  const el=node('details');el.style.setProperty('--color',colors[name]||'var(--accent)');
  const head=node('summary');head.append(nameCell(name));el.append(head);return el;
}
function modelRow(name, output, state){
  const el=detail(name),head=el.firstChild,body=node('div','breakdown');
  const label=node('span','readout'),value=node('span','percent');
  if(output){
    const v=output.model_score;
    let result=title(output.prediction);
    if(name==='toxicity')result=v>=thresholds.toxicity_high?'High signal':v>=thresholds.toxicity_medium?'Elevated':'Low signal';
    if(name==='context')result=({entailment:'Supported',neutral:'Unclear',contradiction:'Contradicted'})[output.prediction]||result;
    if(name==='sarcasm' && /^label_/.test(output.prediction))result+=' · Unmapped';
    label.append(result,bar(v));value.textContent=percent(v);
    body.append(node('p','',explanations[name]||'Raw model output.'));
    for(const [key,score] of Object.entries(output.scores)){
      const pair=node('div','bar-label');pair.append(title(key),node('span','',percent(score)));
      body.append(pair,bar(score));
    }
    const meta=node('div','detail-head');
    meta.append(output.model+' · '+output.revision.slice(0,8),node('span','',output.device.toUpperCase()+' · '+Math.round(output.processing_time_ms)+' ms'));
    body.append(meta);
  }else{
    const busy=state==='Running';
    label.append(state,node('span','placeholder'+(busy?' loading':'')));value.textContent='—';
    body.append(node('p','',state==='Too long'?'Shorten the message for this model.':explanations[name]||state));
  }
  head.append(label,value,icon('arrow','arrow'));el.append(body);
  return el;
}
let models={}, thresholds={},names=Object.keys(colors),running=false;
function rows(state){
  $('results').replaceChildren(...names.map(n=>modelRow(n,null,state)));
}
async function api(path,data){
  const opts=data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{};
  const res=await fetch(path,opts);
  if(!res.ok)throw new Error(res.status===422?'Too long':'Unavailable');
  return res.json();
}
function reset(){
  $('length').textContent=$('message').value.length+' / 2,000';
  $('analyze').disabled=running||!$('message').value.trim();
  $('timing').textContent='';
  $('protect').hidden=$('notice').hidden=true;
  document.querySelectorAll('[data-sample]').forEach(b=>b.setAttribute('aria-pressed',String(samples[b.dataset.sample][0]===$('message').value)));
  rows('Awaiting input');
}
function example(i){
  [$('message').value,$('claim').value]=samples[i];reset();
}
async function connect(){
  let ready=false;
  try{
    const status=await api('/status');
    models=status.models; thresholds=status.thresholds;
    names=[...new Set([...Object.keys(colors),...Object.keys(models)])];
    ready=status.ready;
    $('online').textContent=ready?'ML service online':'Service not ready';
  }catch{
    $('online').textContent='Service offline';
  }
  $('online').classList.toggle('up',ready);
  return ready;
}
function showRisk(output){
  const level=output.risk.level, panel=$('protect');
  panel.style.setProperty('--risk',({low:'var(--good)',medium:'var(--warn)',high:'var(--bad)'})[level]||'var(--muted)');
  const name=node('span','risk-name'); name.append(icon('toxicity'),'Protect · '+title(level)+' risk');
  const masked=Object.values(output.privacy_entities).reduce((a,b)=>a+b,0);
  const message=output.suggestions.length?output.suggestions.join(' '):output.explanation;
  const summary=level==='low'?'No elevated toxicity or flagged wording detected.':message;
  panel.replaceChildren(name,node('p','',summary+(masked?' '+masked+' private item'+(masked===1?'':'s')+' masked.':'')));
  panel.hidden=false;
}
function warn(message){$('notice').textContent=message;$('notice').hidden=false;}
async function analyze(){
  const text=$('message').value.trim(),claim=$('claim').value.trim();
  if(running||!text)return;
  running=true;
  const controls=document.querySelectorAll('#message,#claim,#analyze,#clear,[data-sample]');
  controls.forEach(n=>n.disabled=true);
  $('analyze').querySelector('span').textContent='Analyzing…';
  $('notice').hidden=$('protect').hidden=true;
  $('timing').textContent='Connecting…';rows('Running');
  const start=performance.now();
  const failures=[],outputs={};
  try{
    if(!await connect())throw new Error('Service unavailable');
    rows('Running');
    let count=0;
    for(const [i,name] of names.entries()){
      const payload={text};
      let state='Unavailable',result=null;
      const nli=models[name]?.task==='nli';
      if(nli&&!claim)state='No claim';
      else if(!models[name])failures.push(name);
      else{
        if(nli)payload.hypothesis=claim;
        try{
          result=await api('/check/'+encodeURIComponent(name),payload);outputs[name]=result;count++;
        }catch(e){state=e.message==='Too long'?e.message:'Unavailable';failures.push(name);}
      }
      $('results').children[i].replaceWith(modelRow(name,result,state));
      $('timing').textContent=(i+1)+' / '+names.length+' checked';
      if(name==='toxicity'){
        try{showRisk(await api('/check/protect',{text}));}catch{failures.push('protect');}
      }
    }
    $('timing').replaceChildren(icon('clock'),count+' models · '+((performance.now()-start)/1000).toFixed(2)+' s');
    const warnings=[];
    if(outputs.irony?.prediction==='irony'&&outputs.sentiment?.prediction==='positive')
      warnings.push('The words scored positive, but the irony model flagged a possible double meaning. Check the context before relying on sentiment.');
    if(failures.length)warnings.push('No result for '+failures.join(', ')+'. Check model availability or try a shorter message.');
    if(warnings.length)warn(warnings.join(' '));
  }catch{
    rows('Unavailable');$('timing').textContent='Offline';
    warn('Start the local ML service on port 8001 and try again.');
  }finally{
    running=false;controls.forEach(n=>n.disabled=false);
    $('analyze').querySelector('span').textContent='Analyze message';
  }
}
$('analyze').onclick=analyze;
$('clear').onclick=()=>{$('message').value=$('claim').value=''; reset(); $('message').focus();};
for(const id of ['message','claim']){
  $(id).oninput=reset;
  $(id).onkeydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key==='Enter'){e.preventDefault();analyze();}};
}
document.querySelectorAll('[data-sample]').forEach(b=>b.onclick=()=>{example(b.dataset.sample);analyze();});
$('explain').onclick=()=>{$('hint').hidden=!$('hint').hidden;$('explain').setAttribute('aria-expanded',String(!$('hint').hidden));};
$('theme').onclick=()=>{const light=document.documentElement.classList.toggle('light');$('theme').replaceChildren(icon(light?'moon':'sun'));};
example(0);analyze();

function metricDetail(name,r){
  const confusion=r.confusion;
  if(name==='sarcasm')return 'Label 0 appeared '+r.predictions.label_0+' times in '+r.total+' balanced examples. The two possible mappings produce '+r.correct_if_label_1_positive+' or '+r.correct_if_label_0_positive+' matches. No verified label mapping is available.';
  if(name==='emotion')return 'A match means the top emotion was among the annotated labels. Multilabel micro-F1 at 0.5 was '+r.micro_f1.toFixed(3)+'.';
  if(name==='toxicity')return 'Detected '+confusion['flagged -> flagged']+' of '+r.expected.flagged+' flagged comments. Missed '+confusion['flagged -> clear']+' and incorrectly flagged '+confusion['clear -> flagged']+'. The model threshold was '+r.threshold+' and the reference cutoff was 0.5.';
  return Object.entries(r.expected).map(([key,n])=>title(key)+' · '+(confusion[key+' -> '+key]||0)+' of '+n+' matched').join('   /   ');
}
async function benchmarks(){
  const area=$('metrics');
  area.replaceChildren(node('p','no-results','Loading local report…'));
  try{
    const report=await api('/benchmark');
    const key=node('div','metric key');
    for(const k of ['Model','Test set','Matches','Match rate'])key.append(node('span','',k));
    area.replaceChildren(key);
    for(const [name,r] of Object.entries(report.models)){
      const el=detail(name),head=el.firstChild,body=node('div','breakdown');
      head.className='metric';
      const source=({sentiment:'TweetEval',irony:'TweetEval',emotion:'GoEmotions',toxicity:'Civil Comments',context:'SNLI',sarcasm:'Synthetic'})[name]||r.dataset;
      head.append(node('span','',source),node('span','',r.correct===null?'—':r.correct+' / '+r.total),
        node('strong','',r.accuracy===null?'N/A':percent(r.accuracy)),icon('arrow','arrow'));
      body.append(node('p','',metricDetail(name,r)));
      if(r.accuracy!==null)body.append(node('p','','Always choosing the most common label would match '+percent(r.majority)+' of this sample.'));
      body.append(node('div','detail-head',r.dataset+' · Revision '+r.revision.slice(0,8)+' · '+r.skipped+' skipped · '+r.failed+' failed'));
      if(models[name]&&models[name].revision!==r.revision)body.append(node('p','','The current model revision differs from the tested revision.'));
      el.append(body);area.append(el);
    }
    $('method').textContent='Run on '+new Date(report.started).toLocaleDateString()+' · First 300 rows per public test split, excluding missing labels or truncated rows. Sarcasm uses 30 local examples. These samples do not establish accuracy on workplace conversations.';
  }catch{area.replaceChildren(node('p','no-results','No local report available. Run the playground benchmark, then refresh.'));}
}
function tab(bench){
  $('lab').hidden=bench;$('bench').hidden=!bench;
  $('labBtn').setAttribute('aria-pressed',String(!bench));$('benchBtn').setAttribute('aria-pressed',String(bench));
  document.querySelector('h1').textContent=bench?'Model benchmarks':'Model playground';
  $('subtitle').textContent=bench?'Compare predictions with labeled examples.':'Test a message against your local language models.';
  if(bench)benchmarks();
}
$('labBtn').onclick=()=>tab(false);
$('benchBtn').onclick=()=>tab(true);
$('refresh').onclick=benchmarks;

const ico=d=>`<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const CHECK=ico('<path d="M6 12.5l4 4 8-9"/>').replace(/"22"/g,'"16"').replace('1.7','2.6');
const S={photo:'Photography',aerial:'Aerial',video:'Video',portraits:'Portraits',tour:'3D and 360 tours',web:'Website',brand:'Logo and branding',print:'Signs, menus, and print'};
const GOALS=[['Look more professional',['brand','web','photo'],3],['Get a new website',['web','photo'],1],['Get new photos',['photo','portraits','video'],1],['Start a new business',['brand','web','print'],2],['Show off a property',['photo','aerial','tour'],2],['Create a logo or brand',['brand','print'],1]];
let goal=-1,all=false,picked=new Set(),step=0,plan='';
/* Plans from the Packages page. Names only: prices live in _studio/packages.json */
const PL={starter:'Starter monthly plan',growth:'Growth monthly plan',full:'Full monthly plan',event:'Event coverage'};
/* The guided steps. Sends to our inbox through FormSubmit. */
const A={where:'',day:'',time:'',Name:'',Email:'',Phone:'',Business:'',Details:''};let rec=[],done=false,busy=false,oops=false;const TO='proviewmediaco@gmail.com',FAIL=`<div class="oops" role="alert">That did not send. Please <a href="tel:+17025271837">call us</a> or <a href="mailto:${TO}">email us</a>.</div>`;
const WHERE=['Bryan or College Station','Houston','Austin','San Antonio','Waco','Dallas','Somewhere else'],TIMES=['Morning, 9\u00a0to\u00a012','Afternoon, 12\u00a0to\u00a04','Late day, 4\u00a0to\u00a06'],MAIL='Email me instead';
/* The next five working days, by name and date, starting tomorrow */
const DAYS=[];for(let d=new Date();DAYS.length<5;){d.setDate(d.getDate()+1);const off=['12/25','1/1'].includes(d.getMonth()+1+'/'+d.getDate());if(d.getDay()%6&&!off)DAYS.push(d.toLocaleDateString('en-US',{weekday:'long',month:'short',day:'numeric'}).replace(/ (\d+)$/,'\u00a0$1'))}
const call=()=>A.day===MAIL?'By email':A.day?A.day+(A.time?'. '+A.time:''):'';
const opt=(a,v,p,t)=>`<button type="button" data-${a}="${v}" aria-pressed="${p}">${t}</button>`;
function bag(){$('.pick').classList.toggle('fin',done);const f=(t,v)=>`<div><dt>${t}</dt><dd${v?'':' class="no"'}>${v||'Not picked yet'}</dd></div>`;$('#bag').innerHTML=`<h3>Your project</h3><dl>${plan?f('Package',plan):f('Goal',goal>=0?GOALS[goal][0]:'')}${f('Services',[...picked].map(k=>S[k]).join('<br>'))}${f('Where',A.where)}${f(A.day===MAIL?'Reply':'Call',call())}</dl><p>No payment now. We send a quote first.</p>`}
const summary=()=>[...(plan?[['Package',plan]]:[]),['Goal',goal>=0?GOALS[goal][0]:'Not given'],['Needs',[...picked].map(k=>S[k]).join(', ')||'Not sure yet'],['Where',A.where||'Not given'],[A.day===MAIL?'Reply':'Call',call()||'Any day'],['Name',A.Name],['Email',A.Email],['Phone',A.Phone||'Not given'],['Business',A.Business],['Details',A.Details]].filter(r=>r[1]);
function draw(){bag();const el=$('#steps');
 if(done){el.innerHTML=`<h2 tabindex="-1">We got it.</h2><p>${A.day&&A.day!==MAIL?'We will be in touch to confirm your call.':'We will be in touch soon.'} Here is what you sent.</p><dl class="recap">${summary().map(r=>`<div><dt>${r[0]}</dt><dd>${esc(r[1])}</dd></div>`).join('')}</dl><a class="go" href="/work/">See more of our work</a>`;return}
 const top=t=>`<p class="kick">Start a project</p><ol class="prog">${['Goal','Services','Details','Contact'].map((x,i)=>`<li class="${i<=step?'on':''}"${i===step?' aria-current="step"':''}>${x}</li>`).join('')}</ol><h2 tabindex="-1">${t}</h2>`;
 const ctl=(n,b)=>`<div class="ctl"><button class="btn" ${n}</button><button class="text" type="button" data-go="${b}">Back</button></div>`;
 if(step===0)el.innerHTML=top('What are you trying to do?')+`<div class="opts">${GOALS.map((g,i)=>opt('g',i,i===goal,g[0])).join('')}</div><button class="text" type="button" data-skip>Not sure yet. Just call me</button>`;
 if(step===1){const list=all?Object.keys(S):[...new Set([...rec,...picked])];
  el.innerHTML=top('Here is where we would start.')+`<p>Tap to add or remove anything.</p><div style="margin-top:26px">${list.map(k=>`<button class="svc" type="button" data-s="${k}" aria-pressed="${picked.has(k)}"><span><i class="tick">${CHECK}</i>${S[k]}</span></button>`).join('')}</div>${all?'':'<button class="text" type="button" data-all>Show all services</button>'}<p style="margin:22px 0 4px">Every project is different. We will talk it through and send you a quote.</p>`+ctl('type="button" data-go="2">Continue',0)}
 if(step===2)el.innerHTML=top('Where and when?')+(plan?`<p>You picked the ${plan}. We will call to set it up and send a quote.</p>`:'')+`<h3>Where is the project?</h3><div class="opts">${WHERE.map(o=>opt('where',o,A.where===o,o)).join('')}</div><h3>What day should we call?</h3><div class="opts">${[...DAYS,MAIL].map(o=>opt('day',o,A.day===o,o)).join('')}</div>${A.day&&A.day!==MAIL?`<h3>What time works best?</h3><div class="opts">${TIMES.map(o=>opt('time',o,A.time===o,o)).join('')}</div><p style="margin:14px 0 0">Central time.</p>`:''}`+ctl('type="button" data-go="3">Continue',picked.size?1:0);
 if(step===3)el.innerHTML=top('How do we reach you?')+`<form id="last"><div class="fields">${[['Name','text','name',1],['Email','email','email',1],['Phone','tel','tel',A.day===MAIL?0:1],['Business','text','organization',0]].map(x=>`<label>${x[0]}${x[3]?'':' (optional)'}<input name="${x[0]}" type="${x[1]}" autocomplete="${x[2]}" value="${esc(A[x[0]])}" ${x[3]?'required':''}></label>`).join('')}<label>Anything we should know? (optional)<textarea name="Details" rows="4">${esc(A.Details)}</textarea></label><input class="trap" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true"></div>${oops?FAIL:''}${ctl('type="submit"'+(busy?' disabled':'')+'>'+(busy?'Sending':A.day===MAIL?'Send my request':'Request my call'),2)}<p class="note">We use this to reply and plan your project. <a href="/privacy">Privacy policy</a></p></form>`}
function go(n,force){step=n;done=false;oops=false;draw();$('#steps h2').focus({preventScroll:true});const t=$('#start').getBoundingClientRect().top;if(force||t<-60||t>innerHeight/2)$('#start').scrollIntoView()}
$('#steps').onclick=e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset,keep=s=>{draw();$(s)?.focus({preventScroll:true})};
 if(d.g){goal=+d.g;all=false;rec=GOALS[goal][1];picked=new Set(rec.slice(0,GOALS[goal][2]));go(1)}
 else if('skip' in d){goal=-1;picked.clear();go(2)}
 else if(d.s){picked.has(d.s)?picked.delete(d.s):picked.add(d.s);keep(`[data-s=${d.s}]`)}
 else if('all' in d){all=true;keep('.svc')}
 else if(d.where){A.where=d.where;keep(`[data-where="${d.where}"]`)}
 else if(d.day){A.day=d.day;if(d.day===MAIL)A.time='';keep(`[data-day="${d.day}"]`)}
 else if(d.time){A.time=d.time;keep(`[data-time="${d.time}"]`)}
 else if(d.go!==undefined)go(+d.go)};
$('#steps').oninput=e=>{if(e.target.name in A)A[e.target.name]=e.target.value};
$('#steps').onsubmit=async e=>{e.preventDefault();if(busy)return;const trap=e.target._honey.value;busy=true;oops=false;draw();
 try{const r=await fetch('https://formsubmit.co/ajax/'+TO,{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify({_subject:plan?'New '+plan+' request from proviewstudio.com':'New project request from proviewstudio.com',_template:'table',_captcha:'false',_honey:trap,...Object.fromEntries(summary())})}),d=await r.json();
  done=r.ok&&String(d.success)==='true'}catch{done=false}
 busy=false;oops=!done;draw();if(done){go2();window.gtag?.('event','generate_lead')}else $('.oops').scrollIntoView({block:'center'})};
const go2=()=>{$('#steps h2').focus({preventScroll:true});$('#start').scrollIntoView()};
document.addEventListener('click',e=>{const b=e.target.closest('[data-start]');if(!b)return;goal=-1;all=false;done=false;rec=[b.dataset.start];picked=new Set(rec);go(1,true)});
draw();
/* Buttons on other pages link here with the service already picked */
const want=new URLSearchParams(location.search).get('service');
if(want==='software'||want==='build')S[want]=want==='build'?'Construction documentation':'Custom software';
if(want in S){rec=[want];picked=new Set(rec);step=1;draw()}
const pk=new URLSearchParams(location.search).get('plan');
if(pk in PL){plan=PL[pk];rec=['photo'];picked=new Set(rec);step=2;draw()}

/* Home page: slideshow, and the three words whose picture follows. */
/* First screen: the work, one project at a time */
const T=$$('.slide');let at=0,run=!matchMedia('(prefers-reduced-motion:reduce)').matches,clock;
const icon=d=>`<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const PAUSE=icon('<path d="M9 6v12M15 6v12"/>'),PLAY=icon('<path d="M8 5l11 7-11 7z" fill="currentColor"/>');
function show(n){at=(n+T.length)%T.length;T.forEach((t,i)=>t.classList.toggle('on',i===at));$('#now').textContent=T[at].dataset.name}
function tick(){clearInterval(clock);if(run)clock=setInterval(()=>show(at+1),6000);$('#hold').innerHTML=run?PAUSE:PLAY;$('#hold').setAttribute('aria-label',run?'Pause slideshow':'Play slideshow')}
$('#hold').onclick=()=>{run=!run;tick()};$('#next').onclick=()=>{show(at+1);tick()};show(0);tick();
/* What we do: three words, the picture follows */
const D={photo:['Photos and film of your place, your people, and your products.','photo'],web:['Websites that are easy to find, easy to use, and yours to keep.','web'],brand:['A logo and a look that match everywhere people see you.','brand']};
function word(k){$$('.word').forEach(w=>w.setAttribute('aria-pressed',w.dataset.w===k));$$('.do .bg').forEach(x=>x.classList.toggle('on',x.dataset.w===k));$('#info').innerHTML=`<p>${D[k][0]}</p><div><a href="/services/#${D[k][1]}">Learn more</a><button class="btn" type="button" data-start="${k}">Start with this</button></div>`}
$$('.word').forEach(w=>{w.onclick=()=>word(w.dataset.w);w.onpointerenter=e=>{if(e.pointerType==='mouse')word(w.dataset.w)}});word('photo');

/* Home page: the slideshow. */
/* First screen: the work, one project at a time */
const T=$$('.slide');let at=0,run=!matchMedia('(prefers-reduced-motion:reduce)').matches,clock;
const icon=d=>`<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const PAUSE=icon('<path d="M9 6v12M15 6v12"/>'),PLAY=icon('<path d="M8 5l11 7-11 7z" fill="currentColor"/>');
function show(n){at=(n+T.length)%T.length;T.forEach((t,i)=>t.classList.toggle('on',i===at));$('#now').textContent=T[at].dataset.name}
function tick(){clearInterval(clock);if(run)clock=setInterval(()=>show(at+1),6000);$('#hold').innerHTML=run?PAUSE:PLAY;$('#hold').setAttribute('aria-label',run?'Pause slideshow':'Play slideshow')}
$('#hold').onclick=()=>{run=!run;tick()};$('#next').onclick=()=>{show(at+1);tick()};show(0);tick();

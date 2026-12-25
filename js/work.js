/* Work page: show one kind of project. A lone half-width project fills its row. */
const tiles=$$('.proj>a'),chips=$$('.filter button');
function pick(k,push){if(!chips.some(c=>c.dataset.f===k))k='';chips.forEach(c=>c.setAttribute('aria-pressed',c.dataset.f===k));let run=[];const flush=()=>{if(run.length%2)run.at(-1).classList.add('wide');run=[]};let n=0;
 tiles.forEach(t=>{t.hidden=!!k&&!t.dataset.kind.split(' ').includes(k);if(t.hidden)return;n++;const w=t.dataset.size==='wide';t.classList.toggle('wide',w);w?flush():run.push(t)});flush();
 if(push){$('#count').textContent=n+' projects';history.replaceState(null,'',k?'?show='+k:location.pathname)}}
chips.forEach(c=>c.onclick=()=>pick(c.dataset.f,true));pick(new URLSearchParams(location.search).get('show')||'');

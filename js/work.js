/* Work page: show one kind of project. */
const cards=$$('.cards>a'),chips=$$('.filter button');
function pick(k,push){if(!chips.some(c=>c.dataset.f===k))k='';chips.forEach(c=>c.setAttribute('aria-pressed',c.dataset.f===k));let n=0;cards.forEach(a=>{a.hidden=!!k&&!a.dataset.kind.split(' ').includes(k);n+=!a.hidden});
 const x=$('.nextup');if(x)x.hidden=!!k;
 if(push){$('#count').textContent=n+' projects';history.replaceState(null,'',k?'?show='+k:location.pathname)}}
chips.forEach(c=>c.onclick=()=>pick(c.dataset.f,true));pick(new URLSearchParams(location.search).get('show')||'');

/* Photography gallery: pick a type, open any photo full screen, move with arrows or a swipe. */
const secs=$$('.shots[id]'),chips=$$('.filter button'),box=$('#box'),big=$('#boximg');let at=0,list=[];
function pick(k){if(!secs.some(s=>s.id===k))k='';chips.forEach(c=>c.setAttribute('aria-pressed',c.dataset.f===k));secs.forEach(s=>s.hidden=!!k&&s.id!==k);history.replaceState(null,'',k?'?show='+k:location.pathname)}
chips.forEach(c=>c.onclick=()=>pick(c.dataset.f));pick(new URLSearchParams(location.search).get('show')||location.hash.slice(1));
const full=i=>new URL(i.getAttribute('src'),location).href;
function show(n){at=(n+list.length)%list.length;const i=list[at].querySelector('img');big.src=full(i);big.alt=i.alt;$('#boxcap').textContent=at+1+' of '+list.length;new Image().src=full(list[(at+1)%list.length].querySelector('img'))}
$$('.shots[id] .shot').forEach(b=>b.onclick=()=>{list=$$('.shots[id]:not([hidden]) .shot');show(list.indexOf(b));box.showModal();document.documentElement.style.overflow='hidden'});
box.onclick=e=>{const m=e.target.closest('button')?.dataset.m;if(m==='close'||e.target===box)box.close();else if(m)show(at+ +m)};
box.onclose=()=>{document.documentElement.style.overflow='';list[at].focus()};
box.onkeydown=e=>{if(e.key==='ArrowRight')show(at+1);if(e.key==='ArrowLeft')show(at-1)};
let x0=null;box.addEventListener('touchstart',e=>x0=e.touches.length===1?e.touches[0].clientX:null,{passive:true});box.addEventListener('touchend',e=>{if(x0===null)return;const d=e.changedTouches[0].clientX-x0;if(Math.abs(d)>50)show(at+(d<0?1:-1));x0=null});

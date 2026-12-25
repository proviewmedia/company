const ico=d=>`<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const CHECK=ico('<path d="M6 12.5l4 4 8-9"/>').replace(/"22"/g,'"16"').replace('1.7','2.6');
const SH=[['Coffee shop','Little Ember Coffee','#3b2318','Free latte'],['Flower shop','Petal Lane Flowers','#7a1740','Free bouquet'],['Gym','Northside Strength','#14316e','Free class']];let sh=0,n=7;
function pass(fresh){const s=SH[sh],p=$('#pass'),full=n===10;p.style.setProperty('--c',s[2]);
 p.innerHTML=`<header><span>${s[1]}</span><span>${n}/10</span></header><div class="dots" aria-hidden="true">${Array.from({length:10},(_,i)=>`<i class="${i<n?'on':''}${fresh&&i===n-1?' new':''}">${CHECK}</i>`).join('')}</div><footer aria-live="polite">${full?s[3]+' is ready. They just got a note on their phone.':`${10-n} more until: ${s[3].toLowerCase()}`}</footer>`;
 $('#sale').textContent=full?'Start a new card':'Ring up a sale'}
$('#shops').innerHTML=SH.map((s,i)=>`<button type="button" data-i="${i}" aria-pressed="${!i}">${s[0]}</button>`).join('');
$('#shops').onclick=e=>{const b=e.target.closest('button');if(!b)return;sh=+b.dataset.i;n=7;$$('#shops button').forEach(x=>x.setAttribute('aria-pressed',x===b));pass()};
$('#sale').onclick=()=>{n=n===10?0:n+1;pass(n>0)};
pass();

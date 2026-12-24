/* The one player for explainer clips, used by the lessons and by the QR page (v/index.html).
   A clip is {k:code, t:title, s:seconds, y:where it plays}: y is "g:<volume>/<clip id>" (our own video sites,
   .../mjp-videos-1 to -5, next to this one), "d:<Google Drive id>" or "y:<YouTube id>".
   Until the reader taps, only the small picture is loaded. */
(()=>{
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const at=y=>y[0]==='g'?(u=>({name:'',src:u,page:u}))(new URL(`../mjp-videos-${y.slice(2)}.mp4`,document.baseURI).href):y[0]==='y'?{name:'YouTube',src:`https://www.youtube-nocookie.com/embed/${y.slice(2)}?autoplay=1&rel=0&playsinline=1`,page:`https://www.youtube.com/watch?v=${y.slice(2)}`}:{name:'Google Drive',src:`https://drive.google.com/file/d/${y.slice(2)}/preview`,page:`https://drive.google.com/file/d/${y.slice(2)}/view`};
const face=c=>`<button class="face" data-act="play" data-k="${esc(c.k)}" aria-label="ভিডিও চালান: ${esc(c.t)}"><img src="content/media/p/${esc(c.k)}.webp" alt="" width="640" height="360" loading="lazy" decoding="async"><i aria-hidden="true"></i></button>`;
const outside=c=>{const p=at(c.y);return`<a href="${esc(p.page)}" target="_blank" rel="noopener noreferrer">${p.name?`না চললে ${p.name}-এ খুলুন`:'না চললে আলাদা পাতায় খুলুন'}</a>`};
function play(c,button,find){
 for(const f of document.querySelectorAll('.clip iframe,.clip video')){const o=f.closest('.clip');o.querySelector('.screen').innerHTML=face(find(o.dataset.clip))}   // one at a time
 const s=button.closest('.screen');
 if(c.y[0]==='g'){const v=document.createElement('video');v.controls=v.playsInline=v.muted=true;v.preload='auto';v.poster=`content/media/p/${c.k}.webp`;v.setAttribute('aria-label',c.t);     // the clips have no sound
  v.onerror=()=>{if(v.isConnected)s.innerHTML=face(c)+'<p class="cliperr" role="alert">ভিডিওটি আনা গেল না। সংযোগ দেখে আবার চাপুন।</p>'};
  v.src=at(c.y).src;s.replaceChildren(v);v.focus({preventScroll:true});v.play().catch(()=>{});return}
 const f=document.createElement('iframe');f.title=c.t;f.allow='autoplay; fullscreen; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';f.src=at(c.y).src;
 s.replaceChildren(f);f.focus({preventScroll:true})}
window.ClipPlayer={at,face,outside,play,esc};
})();

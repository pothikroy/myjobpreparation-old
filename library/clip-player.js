/* The one player for explainer clips, used by the lessons and by the QR page (v/index.html).
   A clip is {k:code, t:title, s:seconds, y:where it plays}: y is "d:<Google Drive id>" or "y:<YouTube id>".
   Until the reader taps, only the small picture is loaded. */
(()=>{
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const at=y=>y[0]==='y'?{name:'YouTube',src:`https://www.youtube-nocookie.com/embed/${y.slice(2)}?autoplay=1&rel=0&playsinline=1`,page:`https://www.youtube.com/watch?v=${y.slice(2)}`}:{name:'Google Drive',src:`https://drive.google.com/file/d/${y.slice(2)}/preview`,page:`https://drive.google.com/file/d/${y.slice(2)}/view`};
const face=c=>`<button class="face" data-act="play" data-k="${esc(c.k)}" aria-label="ভিডিও চালান: ${esc(c.t)}"><img src="content/media/p/${esc(c.k)}.webp" alt="" width="640" height="360" loading="lazy" decoding="async"><i aria-hidden="true"></i></button>`;
const outside=c=>{const p=at(c.y);return`<a href="${esc(p.page)}" target="_blank" rel="noopener noreferrer">না চললে ${p.name}-এ খুলুন</a>`};
function play(c,button,find){
 for(const f of document.querySelectorAll('.clip iframe')){const o=f.closest('.clip');o.querySelector('.screen').innerHTML=face(find(o.dataset.clip))}   // one at a time
 const f=document.createElement('iframe');f.title=c.t;f.allow='autoplay; fullscreen; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';f.src=at(c.y).src;
 button.closest('.screen').replaceChildren(f);f.focus({preventScroll:true})}
window.ClipPlayer={at,face,outside,play,esc};
})();

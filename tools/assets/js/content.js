(()=>{'use strict';
function norm(u){return u.pathname.replace(/index\.html$/,'').replace(/\/+$/,'')||'/'}
function markCurrent(){
 const here=norm(location);
 document.querySelectorAll('a.w--current,a[aria-current="page"]').forEach(a=>{
  if(norm(a)!==here&&!a.closest('.gl-crumbs')){a.classList.remove('w--current');a.removeAttribute('aria-current')}});
 document.querySelectorAll('.nav-link-item[href],.footer-link[href]').forEach(a=>{if(norm(a)===here){a.classList.add('w--current');a.setAttribute('aria-current','page')}});
}
function faq(){
 document.querySelectorAll('.faq-item').forEach(it=>{
  const a=it.querySelector('.faq-answer'),q=it.querySelector('.faq-content'); if(!a||!q) return;
  a.style.height='0px'; it.setAttribute('role','button'); it.setAttribute('tabindex','0'); it.setAttribute('aria-expanded','false');
  const set=o=>{it.classList.toggle('is-open',o);it.setAttribute('aria-expanded',String(o));
   if(o){a.style.height=a.scrollHeight+'px';setTimeout(()=>{if(it.classList.contains('is-open'))a.style.height='auto'},320)}
   else{a.style.height=a.scrollHeight+'px';requestAnimationFrame(()=>requestAnimationFrame(()=>{a.style.height='0px'}))}};
  it.addEventListener('click',e=>{if(e.target.closest('a'))return;set(!it.classList.contains('is-open'))});
  it.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();set(!it.classList.contains('is-open'))}});
 });
}
function init(){
 faq(); markCurrent(); window.Webflow=window.Webflow||[]; window.Webflow.push(markCurrent); setTimeout(markCurrent,800);
 document.querySelectorAll('.gl-dropdown').forEach(d=>{
  const t=d.querySelector('.gl-drop-toggle'); if(!t) return;
  t.addEventListener('click',e=>{e.preventDefault();const o=!d.classList.contains('is-open');
   document.querySelectorAll('.gl-dropdown.is-open').forEach(x=>{x.classList.remove('is-open');x.querySelector('.gl-drop-toggle')?.setAttribute('aria-expanded','false')});
   d.classList.toggle('is-open',o);t.setAttribute('aria-expanded',String(o))});
  const lab=d.querySelector('.gl-drop-label'); if(lab) lab.addEventListener('click',()=>t.click());
  if(d.querySelector('.gl-drop-link[href]')){const here=location.href.split(/[?#]/)[0];
   d.querySelectorAll('.gl-drop-link').forEach(a=>{if(a.href===here)a.setAttribute('aria-current','page')})}
 });
 document.addEventListener('click',e=>{if(!e.target.closest('.gl-dropdown'))document.querySelectorAll('.gl-dropdown.is-open').forEach(x=>{x.classList.remove('is-open');x.querySelector('.gl-drop-toggle')?.setAttribute('aria-expanded','false')})});
 document.querySelectorAll('form[data-static-form]').forEach(f=>{
  f.addEventListener('submit',e=>{e.preventDefault();let ok=true;
   f.querySelectorAll('[required]').forEach(i=>{const bad=!i.value.trim()||(i.type==='email'&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(i.value));i.classList.toggle('is-invalid',bad);if(bad)ok=false});
   if(!ok){f.querySelector('.is-invalid')?.focus();return}
   /* nothing is sent: the form is not connected to a mail service yet */
   let n=f.parentNode.querySelector('.gl-form-note');
   if(!n){n=document.createElement('div');n.className='gl-form-note';n.setAttribute('role','status');f.after(n)}
   n.textContent='Thanks. This form is not connected to a mail service yet, so nothing was sent. Please email us or use the contact details on the Contact page.';
  });
 });
}
function ready(){var f=function(){document.documentElement.classList.add('gl-ready')};if(document.readyState==='complete')f();else window.addEventListener('load',function(){setTimeout(f,300)})}
function smFilter(){
 var inp=document.querySelector('[data-sm-filter]');if(!inp)return;
 var cols=document.querySelectorAll('.gl-sm-col'),st=document.querySelector('[data-sm-status]'),em=document.querySelector('[data-sm-empty]'),total=document.querySelectorAll('.gl-sm-list li').length;
 function run(){
  var q=inp.value.trim().toLowerCase(),shown=0;
  cols.forEach(function(c){var any=0;c.querySelectorAll('li').forEach(function(li){var t=li.textContent.toLowerCase(),ok=!q||t.indexOf(q)>-1;li.hidden=!ok;if(ok){any++;shown++}});c.hidden=!any});
  st.textContent=q?shown+' of '+total+' pages':'';em.hidden=!!shown||!q;
 }
 inp.addEventListener('input',run);
}
function lazyBg(){
 var els=document.querySelectorAll('[data-bg]');if(!els.length)return;
 function load(e){e.style.backgroundImage='url("'+e.getAttribute('data-bg')+'")';e.setAttribute('data-bg-ready','')}
 if(!('IntersectionObserver' in window)){for(var i=0;i<els.length;i++)load(els[i]);return}
 var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){load(x.target);io.unobserve(x.target)}})},{rootMargin:'600px 0px'});
 for(var k=0;k<els.length;k++)io.observe(els[k]);
}
function svcIndex(){var rows=document.querySelectorAll('.gl-svc-row');if(!rows.length)return;var imgs=document.querySelectorAll('.gl-svc-img');
 function on(i){for(var k=0;k<rows.length;k++){rows[k].classList.toggle('is-active',k===i)}for(var m=0;m<imgs.length;m++){imgs[m].classList.toggle('is-active',m===i)}}
 for(var i=0;i<rows.length;i++){(function(n){rows[n].addEventListener('mouseenter',function(){on(n)});rows[n].addEventListener('focus',function(){on(n)})})(i)}
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){init();lazyBg();ready();smFilter();svcIndex()});else{init();lazyBg();ready();smFilter();svcIndex()}
})();

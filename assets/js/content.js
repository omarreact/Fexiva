(()=>{'use strict';
function init(){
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
   if(!ok){e.stopPropagation();f.querySelector('.is-invalid')?.focus();return}
   /* valid: the template's static-form handler shows the not-connected notice; nothing is sent */
  });
 });
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();

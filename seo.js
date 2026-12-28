(function(){
  'use strict';
  var LS={get:function(k,d){try{var v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
  var root=document.documentElement, body=document.body;
  var th=LS.get('km_theme',null); if(th) root.setAttribute('data-theme',th);
  document.addEventListener('click',function(e){var b=e.target.closest('[data-theme-toggle]');if(!b)return;
    var dark=root.getAttribute('data-theme')?root.getAttribute('data-theme')==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
    var n=dark?'light':'dark';root.setAttribute('data-theme',n);LS.set('km_theme',n);});
  /* küçük ekranda menü */
  var mb=document.querySelector('[data-menu]'),mn=document.getElementById('menu');
  if(mb&&mn){var menu=function(on){mn.classList.toggle('is-on',on);mb.setAttribute('aria-expanded',on?'true':'false')};
    document.addEventListener('click',function(e){if(e.target.closest('[data-menu]')){menu(!mn.classList.contains('is-on'));return}if(!e.target.closest('#menu'))menu(false)});
    document.addEventListener('keydown',function(e){if(e.key==='Escape')menu(false)});}
  function toast(t){var x=document.createElement('div');x.className='toast';x.setAttribute('role','status');x.textContent=t;body.appendChild(x);setTimeout(function(){x.remove()},1800)}
  if('serviceWorker' in navigator && location.protocol==='https:') navigator.serviceWorker.register('/sw.js').catch(function(){});
  /* ---- ana sayfa ---- */
  var f=document.querySelector('[data-filter]');
  if(f){
    var cards=[].slice.call(document.querySelectorAll('.sc')), empty=document.querySelector('.empty');
    var norm=function(s){return s.toLocaleLowerCase('tr').replace(/[âà]/g,'a').replace(/[îı]/g,'i').replace(/û/g,'u').replace(/ç/g,'c').replace(/ğ/g,'g').replace(/ö/g,'o').replace(/ş/g,'s').replace(/ü/g,'u').replace(/[’'`]/g,'')};
    f.addEventListener('input',function(){var q=norm(f.value.trim()),n=0;cards.forEach(function(c){var ok=!q||norm(c.getAttribute('data-q')).indexOf(q)!==-1||(/^\d+$/.test(q)&&c.querySelector('.sn').textContent===q);c.hidden=!ok;if(ok)n++});empty.hidden=n>0});
    f.addEventListener('keydown',function(e){if(e.key!=='Enter')return;var m=f.value.trim().match(/^(\d{1,3})\s*[:/.\s]\s*(\d{1,3})$/);
      if(m){var c=cards[+m[1]-1];if(c){location.href=c.getAttribute('href')+'#'+m[2];}return}
      var v=cards.filter(function(c){return !c.hidden});if(v.length)location.href=v[0].getAttribute('href')});
    var r=LS.get('km_last',null), box=document.querySelector('[data-resume]');
    if(r&&box&&r.href){var a=document.createElement('a');a.href=r.href;a.textContent='↻ Kaldığın yer: '+r.name+' '+r.a+'. ayet';box.appendChild(a);box.hidden=false}
  }
  /* ---- sure sayfası ---- */
  if(!body.classList.contains('pg-sure'))return;
  var sid=+body.getAttribute('data-sure'), total=+body.getAttribute('data-ayahs'), name=(document.querySelector('.sh h1')||{}).textContent||'';
  var et=document.querySelector('[data-elm-toggle]');
  function setElm(on){body.classList.toggle('show-elm',on);if(et)et.setAttribute('aria-pressed',on?'true':'false');LS.set('km_elm',on)}
  setElm(!!LS.get('km_elm',false)); if(et)et.addEventListener('click',function(){setElm(!body.classList.contains('show-elm'))});
  var ot=document.querySelector('[data-oku-toggle]');
  function setOku(on){body.classList.toggle('no-oku',!on);if(ot)ot.setAttribute('aria-pressed',on?'true':'false');LS.set('km_oku',on)}
  setOku(LS.get('km_oku',true)!==false); if(ot)ot.addEventListener('click',function(){setOku(body.classList.contains('no-oku'))});
  if(location.hash&&document.fonts)document.fonts.ready.then(function(){var el=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(el)el.scrollIntoView()});
  var j=document.querySelector('[data-jump]'); if(j)j.addEventListener('change',function(){var n=Math.max(1,Math.min(total,+j.value||1));location.hash='#'+n});
  /* kaldığın yer */
  var ays=[].slice.call(document.querySelectorAll('.ay'));
  var isAy=body.classList.contains('pg-ayet');
  if(!isAy&&'IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){LS.set('km_last',{href:'sure/'+location.pathname.split('/').pop()+'#'+x.target.id,name:name,a:x.target.id})}})},{rootMargin:'-40% 0px -55% 0px'});ays.forEach(function(a){io.observe(a)})}
  function kim(k){k=String(k);var p=k.split(':');return {s:p[1]?+p[0]:sid,n:+(p[1]||p[0]),li:document.getElementById(k.replace(':','-'))}}
  function adi(k){var x=kim(k);return (x.li&&x.li.getAttribute('data-ad'))||name.replace(/ \d+\. Ayet$/,'')}
  function ayText(k){var li=kim(k).li,n=kim(k).n;return adi(k)+' '+n+'. ayet\n'+li.querySelector('.ar').childNodes[0].textContent.trim()+'\n'+li.querySelector('.yuc').textContent+'\n(Yüce Kur’an ve Açıklamalı-Yorumlu Meali)\n'+location.href.split('#')[0]+(isAy?'':'#'+n)}
  /* dinleme */
  var audio=new Audio(), cur='', all=false, pl=document.querySelector('.player'), now=pl&&pl.querySelector('[data-now]'), pp=pl&&pl.querySelector('[data-pp]');
  function url(k){var x=kim(k);return 'https://everyayah.com/data/Alafasy_128kbps/'+String(x.s).padStart(3,'0')+String(x.n).padStart(3,'0')+'.mp3'}
  function mark(){ays.forEach(function(a){a.classList.toggle('is-play',a.id===cur.replace(':','-'))})}
  function play(n,seq){n=String(n);cur=n;all=!!seq;audio.src=url(n);audio.play().then(function(){pl.hidden=false;now.textContent=adi(n)+' · '+kim(n).n+'. ayet';pp.textContent='❚❚';mark();
      var li=kim(n).li;if(seq&&li)li.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})}).catch(function(){toast('Ses açılamadı; internet bağlantını kontrol et.')})}
  audio.addEventListener('ended',function(){var ix=ays.findIndex(function(a){return a.id===cur.replace(':','-')});if(all&&ix>-1&&ix<ays.length-1)play(ays[ix+1].id.replace('-',':'),true);else{pp.textContent='▶';cur='';mark()}});
  if(pp)pp.addEventListener('click',function(){if(audio.paused){audio.play();pp.textContent='❚❚'}else{audio.pause();pp.textContent='▶'}});
  var st=pl&&pl.querySelector('[data-stop]');if(st)st.addEventListener('click',function(){audio.pause();pl.hidden=true;cur='';mark()});
  document.addEventListener('click',function(e){var b;
    if((b=e.target.closest('[data-play-all]'))){var h=(location.hash||'').slice(1),el=h&&document.getElementById(h);play((el&&el.classList.contains('ay')?h:ays[0].id).replace('-',':'),true);return}
    if((b=e.target.closest('[data-play]'))){var n=b.getAttribute('data-play');if(cur===n&&!audio.paused){audio.pause();pp.textContent='▶';return}play(n,false);return}
    if((b=e.target.closest('[data-copy]'))){var t=ayText(b.getAttribute('data-copy'));(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){toast('Ayet kopyalandı')}).catch(function(){toast('Kopyalanamadı')});return}
    if((b=e.target.closest('[data-share]'))){var n2=b.getAttribute('data-share'),t2=ayText(n2);if(navigator.share)navigator.share({title:adi(n2)+' '+kim(n2).n,text:t2}).catch(function(){});else if(navigator.clipboard)navigator.clipboard.writeText(t2).then(function(){toast('Bağlantı kopyalandı')});return}
  });
  document.addEventListener('keydown',function(e){if(e.target.closest('input'))return;var p=document.querySelector('.pn a:first-child[href]'),n=document.querySelector('.pn .nx');if(e.key==='ArrowRight'&&n)location.href=n.getAttribute('href');if(e.key==='ArrowLeft'&&p&&p.tagName==='A')location.href=p.getAttribute('href')});
})();

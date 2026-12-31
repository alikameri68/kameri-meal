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
  /* kâriler: everyayah.com klasör adları; ilk değer uygulamadaki anahtar (kelime zamanları data/kz/<anahtar>.js) */
  var KR=[['alafasy','Mişârî Râşid el-Afâsî','Alafasy_128kbps'],['maher','Mâhir el-Muaykılî (Kâbe imamı)','MaherAlMuaiqly128kbps'],['sudais','Abdurrahman es-Sudeys (Kâbe imamı)','Abdurrahmaan_As-Sudais_192kbps'],['shuraym','Suûd eş-Şureym (Kâbe imamı)','Saood_ash-Shuraym_128kbps'],['husary','Mahmûd Halil el-Husarî','Husary_128kbps'],['minshawy','Sıddîk el-Minşâvî','Minshawy_Murattal_128kbps'],['basit','Abdulbâsıt Abdussamed','Abdul_Basit_Murattal_192kbps'],['huzeyfi','Ali el-Huzeyfî','Hudhaify_128kbps'],['ayyoub','Muhammed Eyyûb','Muhammad_Ayyoub_128kbps'],['ghamdi','Saad el-Gâmidî','Ghamadi_40kbps']];
  var EO=LS.get('km_ezber',null)||{};
  function kari(){return KR.filter(function(r){return r[0]===EO.kari})[0]||KR[0]}
  function url(k){var x=kim(k);return 'https://everyayah.com/data/'+kari()[2]+'/'+String(x.s).padStart(3,'0')+String(x.n).padStart(3,'0')+'.mp3'}
  function mark(){ays.forEach(function(a){a.classList.toggle('is-play',a.id===cur.replace(':','-'))})}
  function play(n,seq){n=String(n);cur=n;all=!!seq;sessiz=false;clearTimeout(ezT);audio.src=url(n);audio.defaultPlaybackRate=audio.playbackRate=EO.hiz||1;audio.play().then(function(){pl.hidden=false;pl.classList.remove('is-sira');now.textContent=adi(n)+' · '+kim(n).n+'. ayet'+(DN?' · '+(DN.t+1)+'/'+(DN.tur||'∞'):'');pp.textContent='❚❚';mark();ortam();kzBasla();
      var li=kim(n).li;if((seq||DN)&&li)li.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})}).catch(function(e){if(e&&e.name==='AbortError')return;toast('Ses açılamadı; internet bağlantını kontrol et.')})}
  /* aralık tekrarı: DN = {L:[ayet anahtarları], her, tur (0 = sonsuz), ara, i, k, t} */
  var DN=null,ezT=0,sessiz=false,SES={};
  function anahtar(a){return a.id.replace('-',':')}
  function dongu(){
    var D=DN,g=D.ara<0?Math.min(40,(audio.duration||3)/(EO.hiz||1)+.6):D.ara;D.k++;
    if(D.k>=D.her){D.k=0;D.i++;if(D.i>=D.L.length){D.i=0;D.t++;if(D.tur&&D.t>=D.tur){bitir();toast('Tekrar tamamlandı');return}}}
    var sira=function(){if(DN===D)play(D.L[D.i],false)};if(!g){sira();return}
    pl.classList.add('is-sira');pl.style.setProperty('--g',g+'s');now.textContent='Sıra sende';kzSil();
    if(document.hidden){sessiz=true;audio.src=bosSes(g);audio.playbackRate=1;audio.play().catch(function(){sessiz=false;ezT=setTimeout(sira,g*1000)})}else ezT=setTimeout(sira,g*1000);
  }
  function bitir(){clearTimeout(ezT);DN=null;sessiz=false;audio.pause();pl.hidden=true;pl.classList.remove('is-sira');cur='';mark();kzSil();aralikCiz()}
  function bosSes(sn){sn=Math.max(1,Math.round(sn));if(SES[sn])return SES[sn];var n=8000*sn,b=new Uint8Array(44+n).fill(128),v=new DataView(b.buffer),T=function(o,t){for(var i=0;i<t.length;i++)b[o+i]=t.charCodeAt(i)};
    T(0,'RIFF');v.setUint32(4,36+n,true);T(8,'WAVEfmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,8000,true);v.setUint32(28,8000,true);v.setUint16(32,1,true);v.setUint16(34,8,true);T(36,'data');v.setUint32(40,n,true);return SES[sn]=URL.createObjectURL(new Blob([b],{type:'audio/wav'}))}
  audio.addEventListener('ended',function(){if(DN){if(sessiz){sessiz=false;play(DN.L[DN.i],false)}else dongu();return}var ix=ays.findIndex(function(a){return anahtar(a)===cur});if(all&&ix>-1&&ix<ays.length-1)play(anahtar(ays[ix+1]),true);else{pp.textContent='▶';kzSil();mark();cur=''}});
  /* kilit ekranı düğmeleri */
  function ortam(){if(!('mediaSession' in navigator)||!window.MediaMetadata)return;try{navigator.mediaSession.metadata=new MediaMetadata({title:adi(cur)+' · '+kim(cur).n+'. ayet',artist:kari()[1],album:'Yüce Kur’an Meali',artwork:[{src:new URL('/icon-512.png',location.origin).href,sizes:'512x512',type:'image/png'}]})}catch(e){}}
  function yan(d){var k=cur||(ays[simdi()]&&anahtar(ays[simdi()]));var ix=ays.findIndex(function(a){return anahtar(a)===k}),h=ays[Math.max(0,Math.min(ays.length-1,ix+d))];if(!h)return;im=ays.indexOf(h);if(cur){if(DN){var j=DN.L.indexOf(anahtar(h));if(j<0)return;DN.i=j;DN.k=0;play(DN.L[j],false)}else play(anahtar(h),all)}else h.scrollIntoView({block:'center',behavior:'smooth'})}
  function caldur(){if(!cur){play(anahtar(ays[simdi()]),true);return}if(pl.classList.contains('is-sira')){clearTimeout(ezT);play(DN.L[DN.i],false);return}if(audio.paused){audio.play();pp.textContent='❚❚';kzBasla()}else{audio.pause();pp.textContent='▶'}}
  if('mediaSession' in navigator)[['play',caldur],['pause',caldur],['nexttrack',function(){yan(1)}],['previoustrack',function(){yan(-1)}]].forEach(function(x){try{navigator.mediaSession.setActionHandler(x[0],x[1])}catch(e){}});
  /* kelimeler: metin aynen durur, yalnız kelime kelime sarılır */
  var ISARET=/^[\u06D6-\u06DC\u06DE\u06E9]+$/;
  function sar(li){var ar=li.querySelector('.ar');if(!ar||ar._w)return ar;var n=ar.childNodes[0];if(!n||n.nodeType!==3)return ar;var d=document.createElement('span'),k=0,son=null,bos='';
    n.textContent.split(/( )/).forEach(function(t){if(!t)return;if(t===' '){bos+=t;return}if(son&&ISARET.test(t)){son.appendChild(document.createTextNode(bos+t));bos='';return}if(bos){d.appendChild(document.createTextNode(bos));bos=''}if(ISARET.test(t)){d.appendChild(document.createTextNode(t));return}son=document.createElement('span');son.className='w';son.setAttribute('data-w',k++);son.textContent=t;d.appendChild(son)});if(bos)d.appendChild(document.createTextNode(bos));ar.replaceChild(d,n);ar._w=1;return ar}
  var KZ={on:{},r:0,s:null,k:'',i:-1};
  function kzYukle(){var r=kari()[0];if(KZ.on[r])return;KZ.on[r]=1;var x=document.createElement('script');x.src='/data/kz/'+r+'.js';x.onload=kzBasla;document.head.appendChild(x)}
  function kzOku(){var x=kim(cur),D=(window.__kameriKZ||{})[kari()[0]],r=D&&D[x.s]&&D[x.s].split(';')[x.n-1];if(!r)return null;var n=function(v){return parseInt(v,36)*10},o=[];
    if(r[0]==='!'){r.slice(1).split('|')[0].split(',').forEach(function(q){var m=q.split(/[-:]/);o.push([n(m[2]),+m[0],+m[1]])});return o}
    var v=r.split(','),c=n(v[0]);for(var i=1;i<v.length;i++){o.push([c,i-1,i-1]);c+=n(v[i])}return o}
  function kzSil(){cancelAnimationFrame(KZ.r);KZ.r=0;KZ.i=-1;[].forEach.call(document.querySelectorAll('.w.is-now'),function(w){w.classList.remove('is-now')})}
  function kzBasla(){kzSil();if(!cur||sessiz||audio.paused)return;kzYukle();var L=kzOku(),li=kim(cur).li,ar=li&&sar(li);if(!L||!ar)return;
    (function adim(){if(!cur||audio.paused||sessiz){KZ.r=0;return}var ms=audio.currentTime*1000+40,i=-1;for(var k=0;k<L.length&&L[k][0]<=ms;k++)i=k;
      if(i!==KZ.i){KZ.i=i;[].forEach.call(ar.querySelectorAll('.w.is-now'),function(w){w.classList.remove('is-now')});if(i>-1)for(var q=L[i][1];q<=L[i][2];q++){var w=ar.querySelector('[data-w="'+q+'"]');if(w){w.classList.add('is-now');if(EO.oto!==false)gzAc(w)}}}
      KZ.r=requestAnimationFrame(adim)})()}
  if(pp)pp.addEventListener('click',caldur);
  var st=pl&&pl.querySelector('[data-stop]');if(st)st.addEventListener('click',bitir);
  document.addEventListener('click',function(e){var b;
    if((b=e.target.closest('.w.gz'))){gzAc(b,true);return}
    if((b=e.target.closest('[data-play-all]'))){DN=null;var h=(location.hash||'').slice(1),el=h&&document.getElementById(h);play((el&&el.classList.contains('ay')?h:ays[0].id).replace('-',':'),true);return}
    if((b=e.target.closest('[data-play]'))){var n=b.getAttribute('data-play');if(cur===n&&!audio.paused){audio.pause();pp.textContent='▶';return}DN=null;play(n,false);return}
    if((b=e.target.closest('[data-copy]'))){var t=ayText(b.getAttribute('data-copy'));(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){toast('Ayet kopyalandı')}).catch(function(){toast('Kopyalanamadı')});return}
    if((b=e.target.closest('[data-share]'))){var n2=b.getAttribute('data-share'),t2=ayText(n2);if(navigator.share)navigator.share({title:adi(n2)+' '+kim(n2).n,text:t2}).catch(function(){});else if(navigator.clipboard)navigator.clipboard.writeText(t2).then(function(){toast('Bağlantı kopyalandı')});return}
  });
  /* ---- ezber çekmecesi: sayfa sade kalır, araçlar bu düğmenin ardında ---- */
  var A=0,B=Math.min(ays.length-1,4),im=-1,GZ={lv:0,t:1};
  function simdi(){if(im>-1)return im;var y=innerHeight*.35,i=ays.findIndex(function(a){return a.getBoundingClientRect().bottom>y});return i<0?0:i}
  function yaz(p){for(var k in p)EO[k]=p[k];LS.set('km_ezber',EO)}
  function gzHes(a,w){var h=(sid*73856093)^(a*19349663)^(w*83492791)^(GZ.t*2654435761);h=Math.imul(h^(h>>>15),2246822519);h^=h>>>13;return (h>>>0)%100}
  function gzUygula(){ays.forEach(function(li,a){var ar=sar(li);if(ar)[].forEach.call(ar.querySelectorAll('.w'),function(w,i){w.classList.toggle('gz',gzHes(a+1,i)<GZ.lv)})})}
  function gzAyar(v){GZ.lv=v;gzUygula();ciz()}
  function gzAc(w,el){if(w.classList.contains('gz')){w.classList.remove('gz');if(el)w.classList.add('gz-y')}}
  function aralikCiz(){var on=(dr&&dr.classList.contains('is-ac')&&sek==='tekrar')||!!DN;ays.forEach(function(a,i){a.classList.toggle('in-ab',on&&ays.length>1&&i>=A&&i<=B)})}
  var dr=null,sek='tekrar';
  function c(k,v,t,on,ad){return '<button type="button" class="ezc" data-e="'+k+'" data-v="'+v+'" aria-pressed="'+!!on+'"'+(ad?' aria-label="'+ad+'"':'')+'>'+t+'</button>'}
  function no(i){return kim(anahtar(ays[i])).n}
  var kar=ays.some(function(a){return kim(anahtar(a)).s!==kim(anahtar(ays[0])).s});   /* farklı surelerden ayetler */
  function kisa(i){return adi(anahtar(ays[i])).replace(/ Suresi$/,'')}
  function ciz(){if(!dr)return;var tur=EO.tur==null?3:EO.tur,her=EO.her||1,ara=EO.ara==null?3:EO.ara,hiz=EO.hiz||1,h='';
    [].forEach.call(dr.querySelectorAll('[data-s]'),function(b){b.setAttribute('aria-selected',String(b.getAttribute('data-s')===sek))});
    if(sek==='tekrar'){
      var st=function(k,i,t){return '<div><small>'+t+'</small><button type="button" data-e="adim" data-v="'+k+',-1" aria-label="'+t+': azalt">−</button><output>'+no(i)+'</output><button type="button" data-e="adim" data-v="'+k+',1" aria-label="'+t+': artır">+</button></div>'};
      h=(ays.length>1?'<div class="ez-ab">'+st('a',A,kar?kisa(A):'İlk ayet')+'<i aria-hidden="true">→</i>'+st('b',B,kar?kisa(B):'Son ayet')+'</div>':'')+
      '<div class="ez-s"><b>Tekrar</b><div>'+[1,3,5,10,0].map(function(x){return c('tur',x,x||'∞',tur===x,x?'':'Sonsuz')}).join('')+'</div></div>'+
      (ays.length>1?'<div class="ez-s"><b>Ayet başı</b><div>'+[1,3,5,10].map(function(x){return c('her',x,x+'×',her===x)}).join('')+'</div></div>':'')+
      '<div class="ez-s"><b>Sana süre</b><div>'+[[0,'Yok'],[2,'2 sn'],[3,'3 sn'],[5,'5 sn'],[10,'10 sn'],[-1,'Ayet kadar']].map(function(x){return c('ara',x[0],x[1],ara===x[0])}).join('')+'</div></div>'+
      '<div class="ez-s"><b>Hız</b><div>'+[.75,1,1.25,1.5].map(function(x){return c('hiz',x,String(x).replace('.',',')+'×',hiz===x)}).join('')+'</div></div>'+
      '<label class="ez-k"><b>Kâri</b><select data-kari>'+KR.map(function(r){return '<option value="'+r[0]+'"'+(r===kari()?' selected':'')+'>'+r[1]+'</option>'}).join('')+'</select></label>'+
      '<button type="button" class="ez-b" data-e="basla">'+(ays.length>1?(kar?(B>A?'Bu '+(B-A+1)+' ayeti tekrar et':kisa(A)+' '+no(A)+' tekrar et'):no(A)+(B>A?'–'+no(B):'')+'. ayeti tekrar et'):'Bu ayeti tekrar et')+'</button>';
    }else h='<div class="ez-g">'+[[0,'Açık'],[30,'%30'],[60,'%60'],[100,'Tümü']].map(function(x){return c('gz',x[0],x[1],GZ.lv===x[0])}).join('')+'</div>'+
      '<div class="ez-r">'+c('kar',0,'Başka kelimeler',false)+c('kapa',0,'Yeniden gizle',false)+'</div><label class="ez-t"><span>Kâri okudukça kelimeler açılsın</span><input type="checkbox" data-oto'+(EO.oto!==false?' checked':'')+'></label><p class="ez-n">Bulanık kelimeye dokun, açılsın. Meal açık kalır.</p>';
    dr.querySelector('.ez-i').innerHTML=h}
  function ezAc(){if(!dr){dr=document.createElement('section');dr.className='ezd';dr.setAttribute('role','dialog');dr.setAttribute('aria-label','Ezber');dr.innerHTML='<div class="ez-u"><h2>Ezber</h2><button type="button" class="ico" data-e="kapat" aria-label="Kapat">✕</button></div><div class="ez-tb" role="tablist"><button type="button" role="tab" data-s="tekrar">Tekrar</button><button type="button" role="tab" data-s="gizle">Kelimeleri gizle</button></div><div class="ez-i"></div>';body.appendChild(dr);dr.addEventListener('click',tik);
      dr.addEventListener('change',function(e){if(e.target.closest('[data-kari]')){yaz({kari:e.target.value});if(cur&&!sessiz)play(cur,all)}if(e.target.closest('[data-oto]'))yaz({oto:e.target.checked})})}
    if(!DN){A=simdi();B=Math.min(ays.length-1,A+4)}ciz();void dr.offsetWidth;dr.classList.add('is-ac');body.classList.add('ez-on');aralikCiz();dr.querySelector('[data-e="kapat"]').focus({preventScroll:true})}
  function ezKapat(){if(!dr||!dr.classList.contains('is-ac'))return false;dr.classList.remove('is-ac');body.classList.remove('ez-on');aralikCiz();return true}
  function tik(e){var t=e.target.closest('[data-s]');if(t){sek=t.getAttribute('data-s');ciz();aralikCiz();return}
    var b=e.target.closest('[data-e]');if(!b)return;var k=b.getAttribute('data-e'),v=b.getAttribute('data-v');
    if(k==='kapat')ezKapat();
    else if(k==='adim'){var p=v.split(','),d=+p[1];if(p[0]==='a'){A=Math.max(0,Math.min(ays.length-1,A+d));if(A>B)B=A}else{B=Math.max(0,Math.min(ays.length-1,B+d));if(B<A)A=B}ciz();aralikCiz()}
    else if(k==='tur'||k==='her'||k==='ara'||k==='hiz'){var o={};o[k]=+v;yaz(o);if(k==='hiz'&&cur&&!sessiz)audio.playbackRate=+v;ciz()}
    else if(k==='gz')gzAyar(+v);else if(k==='kar'){if(!GZ.lv)GZ.lv=30;GZ.t++;gzAyar(GZ.lv)}else if(k==='kapa')gzAyar(GZ.lv||30);
    else if(k==='basla'){DN={L:ays.slice(A,B+1).map(anahtar),her:ays.length>1?EO.her||1:1,tur:EO.tur==null?3:EO.tur,ara:EO.ara==null?3:EO.ara,i:0,k:0,t:0};play(DN.L[0],false);ezKapat();aralikCiz()}}
  var pa=document.querySelector('[data-play-all]')||document.querySelector('.sh .btn');
  if(ays.length&&pl&&pa){var eb=document.createElement('button');eb.type='button';eb.className='btn ghost';eb.setAttribute('data-ezber','');eb.textContent='Ezber';pa.insertAdjacentElement('afterend',eb);eb.addEventListener('click',ezAc)}
  if(dr===null&&pl){document.addEventListener('pointerdown',function(e){if(dr&&dr.classList.contains('is-ac')&&!e.target.closest('.ezd,.player,[data-ezber]'))ezKapat()})}
  /* klavye: Boşluk, oklar (ayet), Shift+oklar (sayfa), R, H, E */
  document.addEventListener('keydown',function(e){if(e.ctrlKey||e.metaKey||e.altKey||e.target.closest('input,select,textarea'))return;
    var p=document.querySelector('.pn a:first-child[href]'),n=document.querySelector('.pn .nx'),k=e.key.toLowerCase();
    if(k==='escape'){ezKapat();return}
    if(k==='arrowright'||k==='arrowleft'){var g=k==='arrowright';if(e.shiftKey||ays.length<2){var a=g?n:p;if(a&&a.getAttribute('href'))location.href=a.getAttribute('href')}else yan(g?1:-1);e.preventDefault();return}
    if(!ays.length||!pl)return;
    if(k===' '){if(e.target.closest('button,a,summary'))return;caldur()}
    else if(k==='r'){var q=cur||anahtar(ays[simdi()]);DN={L:[q],her:1,tur:EO.tur==null?3:EO.tur,ara:EO.ara==null?3:EO.ara,i:0,k:0,t:0};play(q,false)}
    else if(k==='h'){var L=[0,30,60,100];gzAyar(L[(L.indexOf(GZ.lv)+1)%4]);toast(GZ.lv?'%'+GZ.lv+' gizli':'Kelimeler açık')}
    else if(k==='e'){if(!ezKapat())ezAc()}else return;e.preventDefault()});
})();

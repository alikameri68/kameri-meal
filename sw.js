const C='km-web-266-1';
/* km-veri: sure verileri ve yazı tipleri. Sürüm değişince silinmez; "Tüm sureleri indir" buraya yazar. */
const V='km-veri';
const ROOT=new URL('./',self.location).pathname;
function veriMi(p){return p.indexOf(ROOT+'data/')===0&&p.indexOf(ROOT+'data/video/')!==0||p.indexOf(ROOT+'fonts/')===0}
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','uygulama.html','sureler.html','bilinen-ayetler.html','seo.css','seo.js','logo.svg']).catch(()=>{})))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||u.pathname.indexOf(ROOT+'ses/')===0)return;
 if(r.mode==='navigate'){e.respondWith(fetch(r).then(n=>{const cp=n.clone();caches.open(C).then(c=>c.put(r,cp));return n}).catch(()=>caches.match(r).then(x=>x||caches.match(r,{ignoreSearch:true}).then(y=>y||caches.match('uygulama.html')))));return}
 const K=veriMi(u.pathname)?V:C;
 e.respondWith(caches.open(K).then(c=>c.match(r,{ignoreSearch:true}).then(x=>{const f=fetch(r).then(n=>{if(n.ok)c.put(r,n.clone());return n}).catch(()=>x);if(x){e.waitUntil(f.catch(()=>{}));return x}return f})))});

// Opens the app even with no internet. The newest version always wins when there is a connection.
const C='alaap-4',CORE=['/','/auth.js','/manifest.webmanifest','/icon-192.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||r.headers.has('range')||u.pathname.endsWith('.mp3'))return;
const key=r.mode==='navigate'?'/':r;e.respondWith(fetch(r).then(a=>{if(a.ok&&!a.redirected&&a.type==='basic'){const k=a.clone();caches.open(C).then(c=>c.put(key,k))}return a}).catch(()=>caches.match(key).then(a=>a||Response.error())))});

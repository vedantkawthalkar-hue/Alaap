// Opens the app even with no internet. The newest version always wins when there is a connection.
const C='alaap-7',CORE=['/','/auth.js','/manifest.webmanifest','/icon-192.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&!x.startsWith('alaap-song')).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||r.headers.has('range')||u.pathname.endsWith('.mp3'))return;
const key=r.mode==='navigate'&&u.pathname==='/'?'/':r;const net=fetch(r).then(a=>{if(a.ok&&!a.redirected&&a.type==='basic'){const k=a.clone();caches.open(C).then(c=>c.put(key,k))}return a});e.waitUntil(net.catch(()=>{}));
// on a slow connection, open the copy on the phone after a second and pick up the new version next time
e.respondWith(new Promise(ok=>{let done=0;const give=x=>{if(!done&&x){done=1;ok(x)}},old=()=>caches.match(key);setTimeout(()=>old().then(give),1000);net.then(give,()=>old().then(a=>give(a||Response.error())))}))});

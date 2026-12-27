import re,shutil,os,json
D='/home/claude/alaap/public';os.makedirs(D,exist_ok=True)
s=open('pub.html').read()
s=re.sub(r'<meta name="claude:search"[^>]*>\n?','',s)
h='''<meta name="description" content="A voice diary. You talk about your day, and every entry becomes a shape of its own.">
<link rel="manifest" href="/manifest.webmanifest" crossorigin="use-credentials"><link rel="icon" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#050d18"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Alaap"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="robots" content="noindex">
<script>if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('/sw.js').catch(()=>{}))</script>'''
assert s.count('<!--HEAD-->')==1
s=s.replace('<!--HEAD-->',h);open(D+'/index.html','w').write(s);shutil.copy('mus/music2.mp3',D+'/music.mp3')
open('art.html','w').write(open('pub.html').read().replace('<!--HEAD-->',''))
json.dump({"name":"Alaap","short_name":"Alaap","description":"A voice diary where every entry becomes a shape of its own.","start_url":"/","scope":"/","id":"/","display":"standalone","orientation":"portrait","background_color":"#050d18","theme_color":"#050d18","icons":[{"src":"/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"/icon-512.png","sizes":"512x512","type":"image/png"},{"src":"/icon-mask.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open(D+'/manifest.webmanifest','w'),indent=1)
open(D+'/sw.js','w').write('''// Opens the app even with no internet. The newest version always wins when there is a connection.
const C='alaap-1',CORE=['/','/manifest.webmanifest','/icon-192.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||r.headers.has('range')||u.pathname.endsWith('.mp3'))return;
const key=r.mode==='navigate'?'/':r;e.respondWith(fetch(r).then(a=>{if(a.ok&&!a.redirected&&a.type==='basic'){const k=a.clone();caches.open(C).then(c=>c.put(key,k))}return a}).catch(()=>caches.match(key).then(a=>a||Response.error())))});
''')
json.dump({"$schema":"https://openapi.vercel.sh/vercel.json","framework":None,"buildCommand":None,"installCommand":None,"outputDirectory":"public","headers":[{"source":"/(.*)","headers":[{"key":"X-Content-Type-Options","value":"nosniff"},{"key":"Referrer-Policy","value":"no-referrer"},{"key":"X-Frame-Options","value":"DENY"},{"key":"Permissions-Policy","value":"microphone=(self), camera=(), geolocation=()"},{"key":"X-Robots-Tag","value":"noindex"}]},{"source":"/sw.js","headers":[{"key":"Cache-Control","value":"no-cache"}]}]},open(D+'/../vercel.json','w'),indent=1)

import re,shutil,os,json
D='/home/claude/alaap/public';os.makedirs(D,exist_ok=True)
s=open('pub.html').read()
s=re.sub(r'<meta name="claude:search"[^>]*>\n?','',s)
h='''<meta name="description" content="A voice diary. You talk about your day, and every entry becomes a shape of its own.">
<link rel="manifest" href="/manifest.webmanifest" crossorigin="use-credentials"><link rel="icon" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#050d18"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Alaap"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="robots" content="noindex">
<script src="/auth.js"></script><script>if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('/sw.js').catch(()=>{}))</script>'''
assert s.count('<!--HEAD-->')==1
s=s.replace('<!--HEAD-->',h);open(D+'/index.html','w').write(s);shutil.copy('sbauth.js',D+'/auth.js');shutil.copy('mus/real.mp3',D+'/music.mp3')
open('art.html','w').write(open('pub.html').read().replace('<!--HEAD-->',''))
json.dump({"name":"Alaap","short_name":"Alaap","description":"A voice diary where every entry becomes a shape of its own.","start_url":"/","scope":"/","id":"/","display":"standalone","orientation":"portrait","background_color":"#050d18","theme_color":"#050d18","icons":[{"src":"/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"/icon-512.png","sizes":"512x512","type":"image/png"},{"src":"/icon-mask.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open(D+'/manifest.webmanifest','w'),indent=1)
open(D+'/sw.js','w').write('''// Opens the app even with no internet. The newest version always wins when there is a connection.
const C='alaap-7',CORE=['/','/auth.js','/manifest.webmanifest','/icon-192.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&!x.startsWith('alaap-song')).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||r.headers.has('range')||u.pathname.endsWith('.mp3'))return;
const key=r.mode==='navigate'&&u.pathname==='/'?'/':r;const net=fetch(r).then(a=>{if(a.ok&&!a.redirected&&a.type==='basic'){const k=a.clone();caches.open(C).then(c=>c.put(key,k))}return a});e.waitUntil(net.catch(()=>{}));
// on a slow connection, open the copy on the phone after a second and pick up the new version next time
e.respondWith(new Promise(ok=>{let done=0;const give=x=>{if(!done&&x){done=1;ok(x)}},old=()=>caches.match(key);setTimeout(()=>old().then(give),1000);net.then(give,()=>old().then(a=>give(a||Response.error())))}))});
''')
json.dump({"$schema":"https://openapi.vercel.sh/vercel.json","framework":None,"buildCommand":None,"installCommand":None,"outputDirectory":"public","regions":["bom1"],"functions":{"api/ask.mjs":{"maxDuration":30}},"headers":[{"source":"/(.*)","headers":[{"key":"X-Content-Type-Options","value":"nosniff"},{"key":"Referrer-Policy","value":"no-referrer"},{"key":"X-Frame-Options","value":"DENY"},{"key":"Permissions-Policy","value":"microphone=(self), camera=(), geolocation=()"},{"key":"X-Robots-Tag","value":"noindex"}]},{"source":"/sw.js","headers":[{"key":"Cache-Control","value":"no-cache"}]}]},open(D+'/../vercel.json','w'),indent=1)

# the same policy as its own page, for the link that Google shows people when they sign in
p=s[s.index('<h2>Privacy policy</h2>'):];p=p[:p.index('<button class="b" id="pc"')].replace('<h2>Privacy policy</h2>','<h1>Alaap privacy policy</h1>').replace('h3>','h2>')
open(D+'/privacy.html','w').write('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Alaap privacy policy</title><style>body{margin:0;background:#050f1b;color:#f6e8cf;font:17px/1.55 system-ui,sans-serif}main{max-width:38em;margin:auto;padding:40px 24px 60px}h1{font-size:1.7em;margin:0}h2{font-size:1.1em;color:#ffc97a;margin:1.6em 0 .2em}p{margin:0}.d,a{color:#b9c6cc}</style><main>'+p+'<p style="margin-top:2em"><a href="/">Open Alaap</a></p></main></html>')
v=json.load(open(D+'/../vercel.json'));v['cleanUrls']=True;import hashlib,base64
hs=' '.join("'sha256-"+base64.b64encode(hashlib.sha256(x.encode()).digest()).decode()+"'" for x in re.findall(r'<script>(.*?)</script>',open(D+'/index.html').read(),re.S))
csp="default-src 'none'; script-src 'self' "+hs+"; style-src 'unsafe-inline'; img-src 'self' data: blob:; font-src data:; media-src 'self' blob:; connect-src 'self' https://asboepbiwxxxxbpvwyxm.supabase.co; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
H=v['headers'][0]['headers'];H+=[{'key':'Content-Security-Policy','value':csp},{'key':'Cross-Origin-Opener-Policy','value':'same-origin'},{'key':'Cross-Origin-Resource-Policy','value':'same-origin'},{'key':'Strict-Transport-Security','value':'max-age=63072000; includeSubDomains; preload'}]
next(h for h in H if h['key']=='Permissions-Policy')['value']='microphone=(self), publickey-credentials-get=(self), publickey-credentials-create=(self), camera=(), geolocation=(), payment=(), usb=()'
json.dump(v,open(D+'/../vercel.json','w'),indent=1)

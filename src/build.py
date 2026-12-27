import json,re
s=open('base.html').read();o=json.load(open('samp.json'));assert len(o)==24
s=s.replace('/*SAMP*/[]/*S*/',json.dumps(o,separators=(',',':')))
open('index.html','w').write(s);open('pub.html','w').write(re.sub(r'/\*TEST\*/.*?/\*END\*/\n?','',s,flags=re.S));print(len(s))

from pathlib import Path as P
from bs4 import BeautifulSoup
from urllib.parse import urlsplit,urljoin
from PIL import Image
import json,re,sys,xml.etree.ElementTree as ET
root=P(sys.argv[1])
files={f.relative_to(root).as_posix() for f in root.rglob('*') if f.is_file()}
pages={'/'+x[:-10]:BeautifulSoup((root/x).read_text(encoding='utf8'),'html.parser') for x in files if x.endswith('index.html') and not x.startswith(('_','review/'))}
host='https://osrtime.com'
errors=set();images=set();n=0
for path,s in pages.items():
 lang=path.split('/')[1];explicit=lang in ['de','en','es','sr']
 route=path[3:] if explicit else path
 if not explicit:lang='de' if route in ['/noah-games/','/noah-games/datenschutz/','/buecher/die-maschine/'] else 'en'
 assert s.html['lang']==('sr-Cyrl' if lang=='sr' else lang)
 assert s.select_one('link[rel=canonical]')['href']==host+'/'+lang+route
 assert {x['hreflang']:x['href'] for x in s.select('link[hreflang]')}=={**{('sr-Cyrl' if k=='sr' else k):host+'/'+k+route for k in ['de','en','es','sr']},'x-default':host+route}
 assert s.title.text and s.h1 and s.select_one('meta[name=description]')['content']
 if route in ['/noah-games/','/noah-games/datenschutz/']:
  contact='support@osrtime.com'
  policy=route.endswith('/datenschutz/')
  links=s.select('a[href^="mailto:"]')
  assert len(links)==1+policy and all(a['href']=='mailto:'+contact and a.get_text(strip=True)==contact for a in links),path
  assert set(re.findall(r'[\w.+-]+@[\w.-]+',s.get_text(' ',strip=True)))=={contact},path
  assert s.select_one('footer a[href="https://mein.online-impressum.de/hardwarestream/"]'),path
  if policy:
   assert s.select_one('article address a[href="mailto:support@osrtime.com"]'),path
   assert s.select_one('address a[href="https://mein.online-impressum.de/hardwarestream/#zweiterkontaktweg"]'),path
  else:
   target='/'+lang+'/noah-games/datenschutz/'
   assert len(s.select(f'a[href="{target}"]'))==3,path
   backup=pages[target].article.select('section')[7].p.get_text(strip=True)
   assert '. '.join(backup.split('. ')[:3])+'.' in s.select_one('#ng-faq').get_text(),path
 for js in s.select('script[type="application/ld+json"]'):assert json.loads(js.string)['url']==host+'/'+lang+route
 for x in s.select('[src],[href],[srcset],[data-large],meta[property="og:image"]'):
  for u in [x.get(k) for k in ['href','src','data-large','content']]+[y.strip().split()[0] for y in x.get('srcset','').split(',') if y.strip()]:
   if not u:continue
   a=urlsplit(urljoin(path,u.removeprefix(host)))
   if a.scheme:continue
   n+=1
   if a.path in pages:
    if a.fragment and not pages[a.path].find(id=a.fragment):errors.add((route,a.path[3:],a.fragment))
    if x.name=='a' and not x.has_attr('hreflang') and not u.startswith('#') and not a.path.startswith('/'+lang+'/'):errors.add((route,u))
   elif a.path[1:] not in files:errors.add((route,a.path))
   elif a.path.endswith(('.jpg','.webp','.png')):images.add(a.path[1:])
for x in images:Image.open(root/x).load()
assert {x.text for x in ET.parse(root/'sitemap.xml').iter() if x.tag.endswith('loc')}=={host+x for x in pages if x[1:3] in ['de','en','es','sr'] and x[3:4]=='/'}
print('pages',len(pages),'references',n,'decoded',len(images),'errors',sorted(errors)[:20])
assert len(pages)==45 and not errors

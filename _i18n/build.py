from source import *
from urllib.parse import urljoin,urlsplit,urlencode
from copy import copy
import os
os.chdir(P(__file__).parent)
root=P('..')
cat={v['original']:v for v in json.load(open('catalog.json',encoding='utf-8')).values()}
for k,v in cat.items():
 for l in langs:
  assert v[l].strip() and set(re.findall(r'{\w+}',v[l]))==set(re.findall(r'{\w+}',k)),v['id']
host='https://osrtime.com'
urls=[]
def emit(s,markup):
 for e in list(Soup(markup,'html.parser').contents):s.append(e)
def generate(p,l):
 code,name,label=langs[l]
 route='/'+(p+'/' if p else '')
 path='/'+l+route
 url=host+path
 def t(*a):return a[list(langs).index(l)]
 s=read(p,l)
 s.html['lang']=code
 s.select_one('meta[name=viewport]')['content']='width=device-width, initial-scale=1'
 for e in s.select('meta[property^="og:"],meta[name^="twitter:"],link[rel=canonical],.mobile-books,.lang-divider'):e.decompose()
 for e,k,x,en in list(items(s,p)):
  if fixed(x) or (p=='privacy' and l=='de' and e.find_parent(class_='content-section')):continue
  if x=='Datenschutzerklärung':continue
  val=cat[x][l]
  if k in ['alt','aria-label','placeholder','title','content'] and e.has_attr(str(k)):e[k]=val
  else:k.replace_with((' ' if k[0].isspace() else '')+val+(' ' if k[-1].isspace() else ''))
 for e in s.select('[data-en],[data-alt]'):
  e.attrs.pop('data-en',None);e.attrs.pop('data-alt',None)
 for e in s.find_all(True):
  for key in ['href','src','data-large','poster']:
   x=e.get(key)
   if not x or x.startswith(('#','mailto:','data:','https://mail.')):continue
   if x.endswith('osertimeDotcom.png'):x='/assets/img/osrtime.webp'
   if 'raw.githubusercontent.com' in x and 'Screenshot_' in x:x='/assets/img/manual/usb-'+x.split('Screenshot_')[1].split('_com.')[0]+'.jpg'
   u=urljoin(route,x)
   if u.startswith(host):u=u[len(host):] or '/'
   if u.startswith('/'):
    if e.name=='a':
     assert urlsplit(u).path.strip('/') in routes,u
     u='/'+l+u
    e[key]=u
  if e.has_attr('srcset'):e['srcset']=', '.join(urljoin(route,a.strip()) for a in e['srcset'].split(','))
 if p=='':s.find('script',string=re.compile('redirectNoah')).decompose()
 if p in ['','beta']:
  msg=s.select_one('[id$="modal-pre-text"]').get_text().strip()
  subject=cat['OSRTIME iOS Waitlist – Registration Request'][l]
  for a in s.select('a[href^="https://mail.google"]'):a['href']='https://mail.google.com/mail/?'+urlencode(dict(view='cm',fs=1,to='apple@osrtime.com',su=subject,body=msg))
  for js in s.select('script:not([src])'):
   x=js.string or ''
   x=re.sub(r'const FULL_TEMPLATE\s*=.*?;',lambda m:'const FULL_TEMPLATE = '+json.dumps(cat['Subject:'][l]+' '+subject+'\r\n\r\n'+msg,ensure_ascii=False)+';',x,flags=re.S)
   js.string=x.replace("'Copied!'",json.dumps(t('Kopiert!','Copied!','¡Copiado!','Копирано!'))).replace("'Select text above'",json.dumps(t('Text oben markieren','Select text above','Selecciona el texto de arriba','Означите текст изнад'))).replace('dayNames[adjustedIdx]',"now.toLocaleDateString(document.documentElement.lang,{weekday:'short'})")
 if p=='privacy':
  a=s.select_one('#ios-waitlist,#ios-waitlist-de');a['id']='ios-waitlist';a.insert_before(s.new_tag('span',id='ios-waitlist-de'))
  emit(s.select_one('.content-section'),'<h3>'+label+'</h3><p>'+t('Die manuell gewählte Sprache speichern wir im Browser unter osrtime.language.v1 für spätere Besuche. Zum Löschen die Websitedaten entfernen.','We save your language selection in your browser under osrtime.language.v1 for future visits. Clear site data to remove it.','Guardamos el idioma elegido en tu navegador con la clave osrtime.language.v1 para futuras visitas. Borra los datos del sitio para eliminarlo.','Изабрани језик се за наредне посете чува у прегледачу под кључем osrtime.language.v1. Уклоните га брисањем података сајта.')+'</p>')
 if p.startswith('buecher'):
  s.select_one('#epub-status')['data-live']=t('Kauf und Download über Payhip.','Purchase and download via Payhip.','Compra y descarga en Payhip.','Куповина и преузимање преко Payhip-а.')
  s.select_one('.eyebrow').append(t(' · Deutsch',' · German edition',' · Edición en alemán',' · Издање на немачком'))
 if p=='noah-games':
  i=s.select_one('img[src*="/l02-"]');base='/assets/noah-games/initial/'+code+'-'
  i['src']=base+'480.webp';i['srcset']=', '.join(base+str(w)+'.webp '+str(w)+'w' for w in [480,768,1024]);i['width']=1024;i['height']=600
  i.find_parent('button')['data-large']=base+'1024.webp'
  note=t('Im dokumentierten Android-Release ist Deutsch aktiv.','The English example is under review. Other screens are in German, the only language enabled in the Android release build.','El ejemplo en español está en revisión. Las demás pantallas están en alemán, el único idioma activo en la versión de Android preparada para publicación.','Пример на српском је на провери. Остали снимци су на немачком, једином активном језику у издању за Android.')
  emit(s.select_one('#ng-learn p'),'<br><small>'+note+'</small>')
  for b in s.select('.ng-picture'):b['aria-label']=t('Bild vergrößern','Enlarge image','Ampliar imagen','Увећај слику')+' – '+b.img.get('alt','')
  for b in s.select('[data-step]'):b['aria-label']=cat['Vorheriges Bild' if b['data-step']=='-1' else 'Nächstes Bild'][l]
  s.select_one('.ng-close')['aria-label']=t('Schließen','Close','Cerrar','Затвори')
  s.select_one('.ng-store-copy').append(copy(s.select_one('#ng-status > div')))
  a=s.select_one('#ng-status')
  a['data-release']=t('Bei Google Play ansehen','View on Google Play','Ver en Google Play','Погледај на Google Play-у')
  a['data-register']=t('Bei Google Play vorregistrieren','Pre-register on Google Play','Registro previo en Google Play','Предрегистрација на Google Play-у')
  s.select_one('dialog')['data-parents']=cat['Elternmodus'][l]
 img='/assets/noah-games/branding/noah-512.webp' if p=='noah-games' else '/buecher/die-maschine/cover.jpg' if p.startswith('buecher') else '/assets/img/osrtime_product_hero.png'
 if p=='noah-games':
  js=s.select_one('script[type="application/ld+json"]');v=json.loads(js.string);v.update(url=url,image=host+img);js.string=json.dumps(v,indent=2)
 desc=s.select_one('meta[name=description]')
 if not desc:
  desc=s.new_tag('meta',attrs={'name':'description','content':s.h1.get_text(' ',strip=True)+' '+cat['Frame Rate, Frame Count, Timecode, and Real Time are deeply connected, but they are not the same thing.'][l]});s.head.append(desc)
 for k,v in {'title':s.title.text,'description':desc['content'],'url':url,'type':'website','site_name':'OSRTIME','image':host+img,'image:alt':cat['Noah auf dem blauen Traktor'][l] if p=='noah-games' else s.select_one('.cover img')['alt'] if p.startswith('buecher') else 'OSRTIME Syncbox TCR'}.items():s.head.append(s.new_tag('meta',property='og:'+k,content=v))
 emit(s.head,f'<meta name="twitter:card" content="summary"><link rel="canonical" href="{url}"><link rel="stylesheet" href="/assets/css/language.css"><noscript><style>.kc-section,.math-content,.ng-lesson[hidden],.ng-frames figure[hidden],.ng-task span[hidden]{{display:block!important}}</style></noscript>')
 menu=f'<details class="languages"><summary aria-label="{label} · {name}"><svg width="19" height="19" viewbox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4" ry="10"/><path d="M2 12h20"/></svg>{l.upper()} ▾</summary><div>'
 for target,(tag,n,_) in langs.items():
  href='/'+target+route
  menu+=f'<a lang="{tag}" hreflang="{tag}" href="{href}"'+(' aria-current="page"' if target==l else '')+'>'+n+'</a>'
  emit(s.head,f'<link rel="alternate" hreflang="{tag}" href="{host+href}">')
 emit(s.head,f'<link rel="alternate" hreflang="x-default" href="{host+route}">')
 header=s.select_one('.global-header-inner,.top')
 emit(header,menu+'</div></details>')
 if header.select_one('.mobile-menu-btn'):header.append(header.select_one('.mobile-menu-btn').extract())
 s.head.select_one('meta').insert_after(s.new_tag('script',src='/assets/js/language.js',attrs={'data-route':route}))
 html='\n'.join(line.rstrip() for line in str(s).splitlines()).rstrip()+'\n'
 for dest in ([path,route] if l==('de' if p in routes[1:3] else 'en') else [path]):
  file=root/dest.strip('/')/'index.html';file.parent.mkdir(exist_ok=True,parents=True);file.write_bytes(html.encode())
 urls.append(url)
for p in routes:
 for l in langs:generate(p,l)
(root/'sitemap.xml').write_bytes(('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+x+'</loc></url>\n' for x in urls)+'</urlset>\n').encode())

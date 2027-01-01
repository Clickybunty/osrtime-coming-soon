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
def generate(p,l,policy=False):
 code,name,label=langs[l]
 route='/'+(p+'/' if p else '')
 path='/'+l+route
 url=host+path
 def t(*a):return a[list(langs).index(l)]
 s=read(p,l)
 s.html['lang']=code
 s.select_one('meta[name=viewport]')['content']='width=device-width, initial-scale=1'
 for link in s.select('link[href*="fonts.googleapis.com"],link[href*="fonts.gstatic.com"]'):link.decompose()
 if not p.startswith('buecher'):emit(s.head,'<link rel="stylesheet" href="/assets/css/fonts.css">')
 for e in s.select('meta[property^="og:"],meta[name^="twitter:"],link[rel=canonical],.mobile-books,.lang-divider'):e.decompose()
 for e,k,x,en in list(items(s,p)):
  if fixed(x) or (p=='privacy' and l=='de' and e.find_parent(class_='content-section')):continue
  if x=='Datenschutzerklärung':continue
  val=cat[x][l]
  if x==', or' and l!='en':val=' '+val.lstrip()
  if k in ['alt','aria-label','placeholder','title','content'] and e.has_attr(str(k)):e[k]=val
  else:k.replace_with((' ' if k[0].isspace() and not val.startswith((')',',','.')) else '')+val+(' ' if k[-1].isspace() else ''))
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
 if p=='':
  s.find('script',string=re.compile('redirectNoah')).decompose()
  for button in s.select('.inline-copy-btn[data-copy-text]'):
   button['aria-label']=cat['Copy Email Address'][l]+' · '+button['data-copy-text']
 if p in ['','beta']:
  msg=s.select_one('[id$="modal-pre-text"]').get_text().strip()
  subject=cat['OSRTIME iOS Waitlist – Registration Request'][l]
  for a in s.select('a[href^="https://mail.google"]'):a['href']='https://mail.google.com/mail/?'+urlencode(dict(view='cm',fs=1,to='apple@osrtime.com',su=subject,body=msg))
  for js in s.select('script:not([src])'):
   x=js.string or ''
   x=re.sub(r'const FULL_TEMPLATE\s*=.*?;',lambda m:'const FULL_TEMPLATE = '+json.dumps(cat['Subject:'][l]+' '+subject+'\r\n\r\n'+msg,ensure_ascii=False)+';',x,flags=re.S)
   js.string=x.replace("'Copied!'",json.dumps(t('Kopiert!','Copied!','¡Copiado!','Копирано!'))).replace("'Select text above'",json.dumps(t('Text oben markieren','Select text above','Selecciona el texto de arriba','Означите текст изнад'))).replace('dayNames[adjustedIdx]',"now.toLocaleDateString(document.documentElement.lang,{weekday:'short'})")
 if p=='knowledge':
  for e in s.select('.tc-segment'):
   e.name='button'
   e['type']='button'
  for e in s.select('.calc-col'):
   e.label['for']=e.select_one('.calc-input')['id']
  for e in s.select('#tc-segment-info,#df-grid-result'):e['aria-live']='polite'
  for e in s.select('.math-toggle'):e['aria-expanded']='false'
 if p=='privacy':
  a=s.select_one('#ios-waitlist,#ios-waitlist-de');a['id']='ios-waitlist';a.insert_before(s.new_tag('span',id='ios-waitlist-de'))
  for heading,paragraph in json.loads(P('privacy.json').read_text(encoding='utf-8'))[l]:
   for tag,content in [('h3',heading),('p',paragraph)]:
    node=s.new_tag(tag)
    node.string=content
    s.select_one('.content-section').append(node)
 if p.startswith('buecher'):
  for e in s.select('h1,.subtitle,em'):e['lang']='de'
  s.select_one('#epub-status')['data-live']=t('Kauf und Download über Payhip.','Purchase and download via Payhip.','Compra y descarga en Payhip.','Куповина и преузимање преко Payhip-а.')
  s.select_one('.eyebrow').append(t(' · Deutsch',' · German edition',' · Edición en alemán',' · Издање на немачком'))
 if p=='noah-games':
  for image in s.select('img[src*="/sky-de-"]'):
   button=image.find_parent('button')
   for node,attr in [(image,'src'),(image,'srcset'),(button,'data-large')]:
    node[attr]=node[attr].replace('sky-de-',f'sky-{code}-')
  for title in s.select('h3[lang]'):del title['lang']
  if l!='de':
   for motif,task in [('l04','word'),('l05','family'),('l07','seek')]:
    for image in s.select(f'img[src*="/{motif}-"]'):
     prefix=f'/assets/noah-games/letters/{code}-{task}-'
     image['src']=prefix+'480.webp'
     image['srcset']=', '.join(f'{prefix}{w}.webp {w}w' for w in [480,768,1024])
     image['width']=1024
     image['height']=600
     image.find_parent('button')['data-large']=prefix+'1024.webp'
  i=s.select_one('img[src*="/l02-"]');base='/assets/noah-games/initial/'+code+'-'
  i['src']=base+'480.webp';i['srcset']=', '.join(base+str(w)+'.webp '+str(w)+'w' for w in [480,768,1024]);i['width']=1024;i['height']=600
  i.find_parent('button')['data-large']=base+'1024.webp'
  note=t('Die Sprachfassungen der App werden noch geprüft. Welche Sprachen zum Start verfügbar sind, steht noch nicht fest.','App languages are still being tested. The languages available at launch have yet to be confirmed. Some images show the German version.','Los idiomas de la aplicación siguen en pruebas. Aún no se han confirmado los idiomas del lanzamiento. Algunas imágenes muestran la versión en alemán.','Језичке верзије апликације се још тестирају. Још није потврђено који ће језици бити доступни при објављивању. Неке слике приказују немачку верзију.')
  emit(s.select_one('#ng-learn p'),'<br><small>'+note+'</small>')
  for b in s.select('.ng-picture'):b['aria-label']=t('Bild vergrößern','Enlarge image','Ampliar imagen','Увећајте слику')+' – '+b.img.get('alt','')
  for b in s.select('[data-step]'):b['aria-label']=cat['Vorheriges Bild' if b['data-step']=='-1' else 'Nächstes Bild'][l]
  s.select_one('.ng-close')['aria-label']=t('Schließen','Close','Cerrar','Затворите')
  s.select_one('.ng-store-copy').append(copy(s.select_one('#ng-status > div')))
  a=s.select_one('#ng-status')
  a['data-release']=t('Bei Google Play ansehen','View on Google Play','Ver en Google Play','Погледајте на Google Play-у')
  a['data-register']=t('Bei Google Play vorregistrieren','Pre-register on Google Play','Registro previo en Google Play','Предрегистрација на Google Play-у')
  s.select_one('dialog')['data-parents']=cat['Elternmodus'][l]
  short=t('Datenschutz','Privacy','Privacidad','Приватност')
  title=t('Datenschutzerklärung','Privacy Policy','Política de privacidad','Политика приватности')
  if policy:
   back=t('Zurück zu Noah Games','Back to Noah Games','Volver a Noah Games','Назад на Noah Games')
   product=path
   route+='datenschutz/'
   path+='datenschutz/'
   url=host+path
   s.title.string=title+' – Noah Games | OSRTIME'
   s.select_one('meta[name=description]')['content']=t(
    'Datenschutz in der Android-App Noah Games. Informationen für Familien zu gespeicherten Daten, Löschung und Kontakt.',
    'Privacy in the Noah Games Android app. Information for families about stored data, deletion and how to contact us.',
    'Privacidad en la aplicación Noah Games para Android. Información para familias sobre datos guardados, eliminación y contacto.',
    'Приватност у апликацији Noah Games за Андроид. Информације за породице о сачуваним подацима, брисању и контакту.')
   for e in s.select('script[src$="/noah-games.js"],script[type="application/ld+json"],.store-link,dialog'):e.decompose()
   for e in s.select('header [aria-current]'):del e['aria-current']
   manifest=json.loads(P('noah-privacy/privacy.json').read_text(encoding='utf-8'))
   emit(s.head,f'<meta name="version" content="{manifest["version"]}"><meta name="source-sha256" content="{manifest["content"][l]}"><meta http-equiv="x-dns-prefetch-control" content="off"><noscript><style>.mobile-menu-btn{{display:none}}</style></noscript>')
   s.body['class']='ng-policy'
   s.main.clear()
   s.main['aria-labelledby']='policy-title'
   emit(s.main,f'<div class="ng-inner"><a href="{product}">← {back}</a></div>')
   inner=s.main.div
   emit(inner,(P('noah-privacy')/(l+'.html')).read_text(encoding='utf-8'))
   assert inner.article['lang']==code and len(inner.select('h1'))==1
   inner.h1['id']='policy-title'
   inner.h1.insert_before(s.new_tag('img',src='/assets/noah-games/branding/noah-180.png',alt='',width=64,height=64))
   for text in inner.article.find_all(string=re.compile(r'^\s*(?:https://|[^\s@]+@[^\s@]+$)')):
    value=text.strip()
    link=s.new_tag('a',href=('mailto:' if not value.startswith('https://') else '')+value)
    link.string=value
    text.replace_with(link)
   emit(inner,f'<a href="{product}">← {back}</a>')
  else:
   href=path+'datenschutz/'
   emit(s.footer,f'<a href="{href}">{short} · Noah Games</a>')
   for parent in [s.select_one('.ng-trust'),s.select_one('#ng-faq details:nth-of-type(2) p')]:
    emit(parent,f'<a class="ng-policy-link" href="{href}">{title}</a>')
 img='/assets/noah-games/branding/noah-games-social.jpg' if p=='noah-games' else '/buecher/die-maschine/cover.jpg' if p.startswith('buecher') else '/assets/img/osrtime_product_hero.png'
 if p=='noah-games' and not policy:
  js=s.select_one('script[type="application/ld+json"]');v=json.loads(js.string);v.update(url=url,image=host+img,description=s.select_one('meta[name=description]')['content'],brand={'@type':'Brand','name':'OSRTIME Games'});js.string=json.dumps(v,indent=2)
 desc=s.select_one('meta[name=description]')
 if not desc:
  desc=s.new_tag('meta',attrs={'name':'description','content':s.h1.get_text(' ',strip=True)+' '+cat['Frame Rate, Frame Count, Timecode, and Real Time are deeply connected, but they are not the same thing.'][l]});s.head.append(desc)
 for k,v in {'title':s.title.text,'description':desc['content'],'url':url,'type':'website','site_name':'OSRTIME','image':host+img,'image:alt':'Noah Games · '+cat['Ritter-Labyrinth'][l] if p=='noah-games' else s.select_one('.cover img')['alt'] if p.startswith('buecher') else 'OSRTIME Syncbox TCR'}.items():s.head.append(s.new_tag('meta',property='og:'+k,content=v))
 emit(s.head,f'<meta name="twitter:card" content="summary"><link rel="canonical" href="{url}"><link rel="stylesheet" href="/assets/css/language.css"><noscript><style>.kc-section,.math-content,.ng-lesson[hidden],.ng-frames figure[hidden],.ng-task span[hidden]{{display:block!important}}</style></noscript>')
 if p=='noah-games':
  for dimension,value in [('width','1200'),('height','630')]:
   s.head.append(s.new_tag('meta',property='og:image:'+dimension,content=value))
  s.select_one('meta[name="twitter:card"]')['content']='summary_large_image'
  for field in ['title','description','image','image:alt']:
   value=s.select_one(f'meta[property="og:{field}"]')['content']
   s.head.append(s.new_tag('meta',attrs={'name':'twitter:'+field,'content':value}))
 menu=f'<details class="languages"><summary aria-label="{label} · {name}"><svg width="19" height="19" viewbox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4" ry="10"/><path d="M2 12h20"/></svg>{l.upper()} ▾</summary><div>'
 for target,(tag,n,_) in langs.items():
  href='/'+target+route
  menu+=f'<a lang="{tag}" hreflang="{tag}" href="{href}"'+(' aria-current="page"' if target==l else '')+'>'+n+'</a>'
  emit(s.head,f'<link rel="alternate" hreflang="{tag}" href="{host+href}">')
 emit(s.head,f'<link rel="alternate" hreflang="x-default" href="{host+route}">')
 header=s.select_one('.global-header-inner,.top')
 emit(header,menu+'</div></details>')
 if header.select_one('.mobile-menu-btn'):header.append(header.select_one('.mobile-menu-btn').extract())
 s.head.select_one('meta').insert_after(s.new_tag('script',src='/assets/js/language.js',attrs={'data-route':route,'data-languages':json.dumps({v[0]:k for k,v in langs.items()})}))
 html='\n'.join(line.rstrip() for line in str(s).splitlines()).rstrip()+'\n'
 for dest in ([path,route] if l==('de' if p in routes[1:3] else 'en') else [path]):
  file=root/dest.strip('/')/'index.html';file.parent.mkdir(exist_ok=True,parents=True);file.write_bytes(html.encode())
 urls.append(url)
for p in routes:
 for l in langs:generate(p,l)
for l in langs:generate('noah-games',l,policy=True)
(root/'sitemap.xml').write_bytes(('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+x+'</loc></url>\n' for x in urls)+'</urlset>\n').encode())

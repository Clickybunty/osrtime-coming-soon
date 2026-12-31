from bs4 import BeautifulSoup as Soup,Comment
from pathlib import Path as P
import re,json
langs={'de':['de','Deutsch','Sprache'],'en':['en','English','Language'],'es':['es','Español','Idioma'],'sr':['sr-Cyrl','Српски','Језик']}
gloss='Timecode,LTC,SMPTE,Jam Sync,Free Run,Frame Rate,BWF,WAV,Audio Recording,Master,Slave,Synchronisation,VPO,OSRTIME Syncbox TCR,Noah Games'
routes=['','noah-games','buecher/die-maschine','knowledge','manual','release-notes','privacy','beta','impressum']
def read(p,l='en'):
 s=Soup((P(__file__).parent.joinpath('base')/p/'index.html').read_text(encoding='utf-8'),'html.parser')
 for e in s.select('.ng-languages'):e.decompose()
 if p=='privacy':
  a,b=s.select('.content-section h2')[:2]
  for e in list(s.select_one('.content-section').children):
   if e is b:a=None
   if bool(a)==(l=='de'):e.extract()
  s.select_one('.headline-sub').decompose()
  if l=='de':s.h1.string='Datenschutzerklärung'
 return s
def items(s,p):
 for e in s.find_all(True):
  for k in ['alt','title','placeholder','aria-label','content']:
   if k=='content' and e.get('name')!='description':continue
   if e.get(k):yield e,k,e[k],e.get('data-alt') if k=='alt' else None
  if e.name in ['style','script']:continue
  for t in list(e.find_all(string=True,recursive=False)):
   if isinstance(t,Comment):continue
   x=' '.join(t.split())
   if re.search('[a-zA-ZäöüßÄÖÜ]',x):yield e,t,x,e.get('data-en')
def fixed(x):
 return bool(re.fullmatch(r'(?i)(?:.*@osrtime.com|https://mein\.online-impressum\.de/hardwarestream/(?:#zweiterkontaktweg|siegel/)?|https://ma-hsh\.de/|[\d. :×/;+-]+(?:fps|Hz|bit|kHz|ms|MB|s)?|OSRTIME(?: Syncbox TCR)?|OSRTIME \(HardwareStream\)|OSRTIME \(HardwareStream\) — Stevan Menicanin|Medienanstalt Hamburg/Schleswig-Holstein|Syncbox TCR|Noah Games|Stevan|Menicanin|Stevan Menicanin|c/o Online-Impressum 4041|Europaring 90|53757 Sankt Augustin|Deutschland|Die Maschine, die wir nicht mehr abschalten können|Die Maschine,|die wir nicht mehr|abschalten können|Wie Hilfe zur Abhängigkeit und Fortschritt zum Zwang wird|Die Maschine · Stevan Menicanin|Kindle|YouTube|Google Play|Android|iOS|LTC|VPO|SMPTE|BWF|WAV|TC|RT|FPS|HH|MM|SS|FF|DF|NDF|OSRTIME · Stevan Menicanin)',x))

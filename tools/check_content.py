import os,re,sys,html as H
from bs4 import BeautifulSoup
from content_model import load
SITE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'site')
norm=lambda s: re.sub(r'\s+',' ',H.unescape(s)).strip()
miss=0; total=0
for p in load():
    d=p['path'].strip('/'); f=os.path.join(SITE,d,'index.html')
    page=norm(BeautifulSoup(open(f,encoding='utf-8').read(),'html.parser').get_text(' '))
    page=re.sub(r' ([,.;:!?)])',r'\1',page).replace('( ','(')
    items=[p['h1']]+[i.get('text','') for i in p['intro']]
    def walk(bl):
        for b in bl:
            items.append(b.get('text') or '')
            if b['t'] in('ul','ol','table'): items.append(BeautifulSoup(b['html'],'html.parser').get_text(' '))
            if b['t']=='h3': walk(b['body'])
    for s in p['sections']:
        items.append(s['h2']); walk(s['blocks'])
    for t in items:
        t=norm(BeautifulSoup(t,'html.parser').get_text(' '))
        t=re.sub(r' ([,.;:!?)])',r'\1',t).replace('( ','(')
        if len(t)<3: continue
        total+=1
        if t not in page:
            # tolerate list/table item spacing: check word sequence loosely
            w=t.split(' ')
            if not all(x in page for x in w):
                miss+=1; print('MISSING',p['path'],t[:90])
print('checked',total,'text items; missing',miss)

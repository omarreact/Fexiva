import json,os,re,sys
from urllib.parse import urljoin,urlparse
from playwright.sync_api import sync_playwright
SITE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'site'); pages=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pages.json')))
urls=[p['path'] for p in pages]+['/404.html']
# static link/asset check
broken=[]
for root,_,fs in os.walk(SITE):
    for f in fs:
        if not f.endswith('.html'): continue
        fp=os.path.join(root,f); h=open(fp,encoding='utf-8').read()
        for m in re.finditer(r'(?:href|src)="([^"#?]+)',h):
            u=m.group(1)
            if re.match(r'(https?:|mailto:|tel:|data:|//)',u): continue
            t=os.path.normpath(os.path.join(root,u))
            if not os.path.exists(t): broken.append((fp[len(SITE):],u))
print('static broken refs:',len(broken),broken[:5])
from bs4 import BeautifulSoup
unb=[]
for root,_,fs in os.walk(SITE):
    for f in fs:
        if f.endswith('.html'):
            h=open(os.path.join(root,f),encoding='utf-8').read()
            if h.count('<div')!=h.count('</div>') or BeautifulSoup(h,'lxml').find('main').find('script'): unb.append(os.path.join(root,f)[len(SITE):])
print('unbalanced/main-contains-script pages:',len(unb),unb[:5])
ext=set()
for root,_,fs in os.walk(SITE):
    for f in fs:
        if f.endswith('.html'):
            for m in re.finditer(r'(?:href|src)="(https?://[^"]+)',open(os.path.join(root,f),encoding='utf-8').read()): ext.add(m.group(1))
print('external refs:',sorted(ext)[:12])
bad_words=re.compile(r'fexiva|webflow|lorem ipsum|nova pay|jessica',re.I)
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for vw in (1360,390):
        ctx=b.new_context(viewport={'width':vw,'height':900}); 
        for u in urls:
            pg=ctx.new_page(); errs=[]
            pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)[:120]))
            pg.on('console',lambda m: errs.append('CONSOLE '+m.text[:120]) if m.type=='error' else None)
            pg.on('response',lambda r: errs.append('HTTP%d %s'%(r.status,r.url[-60:])) if r.status>=400 else None)
            pg.on('request',lambda r: errs.append('EXT '+r.url[:80]) if not r.url.startswith('http://localhost') and not r.url.startswith('data:') else None)
            pg.goto(os.environ.get('GL_URL','http://localhost:8000')+u); pg.wait_for_timeout(900)
            r=pg.evaluate("""()=>({ov:document.documentElement.scrollWidth-document.documentElement.clientWidth,t:document.body.innerText,h1:document.querySelectorAll('h1').length,vis:[...document.querySelectorAll('h1,h2')].filter(e=>getComputedStyle(e).visibility==='hidden').length})""")
            if r['ov']>0: errs.append('OVERFLOW %d'%r['ov'])
            if bad_words.search(r['t']): errs.append('BADWORD '+bad_words.search(r['t']).group(0))
            if r['h1']!=1: errs.append('H1 count %d'%r['h1'])
            if errs: issues.append((vw,u,errs[:4]))
            pg.close()
        ctx.close()
    b.close()
print('issues:',len(issues))
for i in issues[:30]: print(i)

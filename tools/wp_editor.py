from playwright.sync_api import sync_playwright
import sys
ID=int(sys.argv[1]) if len(sys.argv)>1 else 84
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1500,'height':1000}); errs=[]
    pg.on('console',lambda m:errs.append(m.text[:300]) if m.type=='error' else None); pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)[:300]+' | '+str(getattr(e,'stack',''))[:500]))
    pg.goto('http://127.0.0.1:8080/wp-login.php'); pg.fill('#user_login','admin'); pg.fill('#user_pass','pass1234'); pg.click('#wp-submit'); pg.wait_for_load_state()
    pg.goto(f'http://127.0.0.1:8080/wp-admin/post.php?post={ID}&action=edit'); pg.wait_for_timeout(9000)
    try: pg.click('button[aria-label="Close"]',timeout=1500)
    except Exception: pass
    info=pg.evaluate('''()=>{const s=wp.data.select('core/block-editor');const all=s.getBlocks();let n=0,inv=0;(function w(bs){bs.forEach(b=>{n++;if(!b.isValid)inv++;w(b.innerBlocks)})})(all);return {top:all.length,total:n,invalid:inv}}''')
    print(info)
    pg.screenshot(path='/tmp/wp_editor.png')
    print('errors:',errs[:6])
    b.close()

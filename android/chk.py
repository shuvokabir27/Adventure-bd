from playwright.sync_api import sync_playwright
import os
A='/home/claude/apk/chk/assets/'; T={'html':'text/html','js':'text/javascript','css':'text/css','woff2':'font/woff2'}; miss=[]
def route(r):
    u=r.request.url
    if u.startswith('data:') or u.startswith('blob:'): return r.continue_()
    if not u.startswith('https://game.highwaycrash.local/'): miss.append(u); return r.abort()
    p=u.split('.local/')[1] or 'index.html'
    if not os.path.exists(A+p): miss.append(u); return r.fulfill(status=404,body='')
    r.fulfill(path=A+p,content_type=T[p.split('.')[-1]])
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    g=b.new_context(viewport={'width':412,'height':860},has_touch=True,is_mobile=True).new_page(); g.route('**/*',route); g.on('pageerror',lambda e:print('PE',e))
    g.goto('https://game.highwaycrash.local/'); g.wait_for_function('window.__ready===true',timeout=90000); g.evaluate("window.__manual=true;__hc.goHome(false)"); g.evaluate("__hc.tick(1/60)"); g.screenshot(path='/home/claude/hcbd/s/k1.png'); g.tap('#go'); g.evaluate("__hc.quickPark();for(let i=0;i<900;i++)__hc.advance(1/60);__hc.tick(1/60)"); g.screenshot(path='/home/claude/hcbd/s/k2.png')
    print('missing',miss,'audio',g.evaluate("__hc.snd.ctx&&__hc.snd.ctx.state"),g.evaluate("__hc.game.crashed")); b.close()

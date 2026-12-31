import sys,time,json
from playwright.sync_api import sync_playwright
W,H=int(sys.argv[1]),int(sys.argv[2]); scenario=sys.argv[3]
R='/home/claude/hcbd/'
def route(r):
    u=r.request.url
    if 'three@' in u:
        import os; f=R+'node_modules/three/build/'+u.split('/build/')[1].replace('.min','')
        return r.fulfill(path=f,content_type='text/javascript')
    if 'rapier3d' in u: return r.fulfill(path=R+'node_modules/@dimforge/rapier3d-compat/rapier.es.js',content_type='text/javascript')
    if u.startswith('https://game/'): return r.fulfill(path=__import__('os').environ.get('GAME',R+'dist/index.html'),content_type='text/html')
    return r.abort()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_context(viewport={'width':W,'height':H},has_touch=W<500,is_mobile=W<500).new_page(); pg.route('**/*',route)
    pg.on('console',lambda m:print('C',m.type,m.text[:600]) if m.type in('error','warning') and 'ERR_FAILED' not in m.text and 'GPU stall' not in m.text and 'useProgram' not in m.text and 'readback' not in m.text else None); pg.on('pageerror',lambda e:print('PE',e))
    pg.goto('https://game/'); pg.wait_for_function('window.__ready===true',timeout=120000)
    # freeze realtime loop; tests drive the simulation by hand
    pg.evaluate('''()=>{window.__manual=true;window.S=(sec,dt=1/60)=>{const h=__hc;let n=Math.round(sec/dt);while(n--)h.advance(dt)};window.D=(n=4)=>{while(n--)__hc.tick(1/60)}}''')
    def shot(n): pg.evaluate('D(3)'); pg.screenshot(path=R+'s/'+n+'.png',timeout=120000)
    pg.evaluate('''()=>{window.cl=(p,l,f)=>{const h=__hc,c=h.camera;c.position.set(...p);c.lookAt(...l);c.fov=f;c.near=.2;c.updateProjectionMatrix();h.renderer.render(h.scene,c)}}''')
    def look(n,p,l,f,ticks=2): pg.evaluate('D(%d)'%ticks); pg.evaluate('cl(%s,%s,%s)'%(p,l,f)); pg.screenshot(path=R+'s/'+n+'.png',timeout=120000)
    exec(open(R+scenario).read())
    b.close()

from playwright.sync_api import sync_playwright
from PIL import Image
B='/home/claude/hcbd/brand/'
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1024,'height':1400})
    for m,h in (('icon',1024),('bg',1024),('fg',1024),('logo',1400)):
        g.goto('file://'+B+'mk.html?m='+m); g.wait_for_timeout(500); g.evaluate("document.fonts.ready"); g.wait_for_timeout(200); g.screenshot(path=B+m+'.png',clip={'x':0,'y':0,'width':1024,'height':h},omit_background=True)
    b.close()
o=Image.new('RGB',(1024*2+250,1400),(240,240,240)); o.paste(Image.open(B+'icon.png').convert('RGB'),(0,0)); o.paste(Image.open(B+'logo.png').convert('RGB'),(1024,0))
a=Image.open(B+'bg.png').convert('RGBA');a.alpha_composite(Image.open(B+'fg.png'));c=a.crop((171,171,853,853)).resize((192,192));o.paste(c.convert('RGB'),(2070,20)); o.paste(Image.open(B+'icon.png').convert('RGB').resize((96,96)),(2070,240)); o.save('/home/claude/hcbd/s/h.png')

import base64
from playwright.sync_api import sync_playwright
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
O='/home/claude/play/ms/';L=b('/home/claude/kuakata-game/kuakata/logo.webp');B=b('/tmp/w/o/fg_dyke.png');F=open('/tmp/anek.css').read()
def page(w,h,body,bg=''):return '<style>%s</style><style>*{box-sizing:border-box}body{margin:0;width:%dpx;height:%dpx;position:relative;overflow:hidden;background:#07110e;font-family:"Anek Bangla";color:#fbf3e0}img{position:absolute}i{position:absolute;inset:0}</style>%s'%(F,w,h,body)
bgi='<img src="data:image/png;base64,%s" style="%s">';lg='<img src="data:image/webp;base64,%s" style="%s">'
P={'poster_1440x2160':(720,1080,bgi%(B,'height:760px;left:-430px;bottom:0')+'<i style="background:linear-gradient(180deg,#07110e 0,#07110e 28%,#07110e90 50%,#07110e00 72%)"></i>'+lg%(L,'width:470px;left:125px;top:80px')+'<p style="position:absolute;left:0;right:0;top:580px;margin:0;text-align:center;font-size:46px;font-weight:800;line-height:1.25">আসল ম্যাপে বাংলাদেশ,<br>নিজের গাড়িতে</p>'),
'boxart_2160x2160':(1080,1080,bgi%(B,'height:1080px;left:-480px;top:0')+'<i style="background:#07110e9c"></i>'+lg%(L,'width:760px;left:160px;top:110px')),
}
with sync_playwright() as p:
  br=p.chromium.launch()
  for n,(w,h,x) in P.items():
    g=br.new_page(viewport={'width':w,'height':h},device_scale_factor=2);g.set_content(page(w,h,x));g.wait_for_timeout(700);g.screenshot(path=O+n+'.png');g.close()
from PIL import Image
Image.open('/tmp/w/o/fg_dyke.png').convert('RGB').save(O+'superhero_1920x1080.png')
ic=Image.open('/home/claude/pwa2/icon-512.png').convert('RGBA');ic.resize((300,300),Image.LANCZOS).save(O+'tile_300x300.png')
for n in ('poster_1440x2160','boxart_2160x2160'):Image.open(O+n+'.png').convert('RGB').save(O+n+'.png',optimize=True)
for i,k in enumerate(['dyke','hill','td','drv','gar','sea','pf']):Image.open('/tmp/w/o/ps_%s.png'%k).convert('RGB').save(O+'screenshot_%d.png'%(i+1))
# the little pictures inside the package
I='/home/claude/pc/store/img/'
def sq(n,s,k=1):
  a=Image.new('RGBA',(s,s),(0,0,0,0));q=round(s*k);a.alpha_composite(ic.resize((q,q),Image.LANCZOS),((s-q)//2,)*2);a.save(I+n+'.png')
sq('StoreLogo',50);sq('Square44x44Logo',44);sq('Square71x71Logo',71);sq('Square150x150Logo',150,.8);sq('Square310x310Logo',310,.8)
a=Image.new('RGBA',(310,150),(0,0,0,0));a.alpha_composite(ic.resize((120,120),Image.LANCZOS),(95,15));a.save(I+'Wide310x150Logo.png')
c=Image.new('RGB',(1500,800),'white');c.paste(Image.open(O+'poster_1440x2160.png').resize((533,800)),(0,0));c.paste(Image.open(O+'boxart_2160x2160.png').resize((800,800)),(550,0));c.save('/tmp/w/o/ms.png')

import base64,io
from PIL import Image
S='/home/claude/hcbd/s/';o=[];sh=Image.new('RGB',(9*240,240))
box={'mega0':(60,300,300),'mega1':(40,150,332),'mega2':(20,150,372),'smash0':(20,250,392),'smash1':(150,260,262),'smash2':(0,180,412),'fall0':(0,70,412),'fall1':(0,60,412),'fall2':(90,300,322)}
for j,(n,(x,y,w)) in enumerate(box.items()):
    im=Image.open(S+f'c_{n}.png').convert('RGB'); k=im.width/412
    if n[-1]=='0':
        y0=0 if n=='fall0' else int(96*k); c=im.crop((0,y0,im.width,y0+im.width)).resize((480,480),3)
        if n=='fall0': g=Image.new('RGB',(480,480)); g.paste(c.crop((0,0,480,2)).resize((480,150)),(0,0)); g.paste(c,(0,135)); c=g
        t=Image.open(S+f'title_{n[:-1]}.png'); t=t.resize((330,216),3); c.paste(t,(75,4),t); c=c.resize((240,240),3)
    else: c=im.crop(tuple(int(v*k) for v in (x,y,x+w,y+w))).resize((240,240),3)
    b=io.BytesIO(); c.save(b,'JPEG',quality=74,optimize=True); o.append(f"c_{n}:'data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}'"); sh.paste(c,(j*240,0))
open('/home/claude/hcbd/src/06-z-ythumb4.js','w').write('Object.assign(THUMB, {'+','.join(o)+'});\n'); sh.save(S+'th.png')

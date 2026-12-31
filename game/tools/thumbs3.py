import base64,io
from PIL import Image
S='/home/claude/hcbd/s/';o=[];sh=Image.new('RGB',(6*240,3*240))
top={'chain':[190,190,190],'canyon':[190,190,240],'press':[290,190,330],'log':[320,290,330],'rings':[110,200,260],'zig':[190,110,330]}
for j,p in enumerate('chain canyon press log rings zig'.split()):
    for v in range(3):
        im=Image.open(S+f'c_{p}{v}.png').convert('RGB'); k=im.width/412; t=int(top[p][v]*732/533*k*.92); w=im.width; t=min(t,im.height-w-int(44*k)); c=im.crop((0,t,w,t+w)).resize((240,240),Image.LANCZOS); b=io.BytesIO(); c.save(b,'JPEG',quality=70,optimize=True); o.append(f"c_{p}{v}:'data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}'"); sh.paste(c,(j*240,v*240))
open('/home/claude/hcbd/src/06-z-ythumb3.js','w').write('Object.assign(THUMB, {'+','.join(o)+'});\n'); sh.save(S+'th.png')

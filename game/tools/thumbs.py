import base64,io,glob
from PIL import Image
S='/home/claude/hcbd/s/';P='road paddy city tea snow beach forest port mustard bazar haor jump rail bridge hump mount river'.split();o=[];sh=Image.new('RGB',(4*330,4*248))
TOP={'bridge':150,'hump':190,'mount':20}
for i,p in enumerate(P):
    im=Image.open(S+f'th_{p}.png').convert('RGB');W,H=im.size;h=int(W*.75);t=TOP.get(p,190);c=im.crop((0,t,W,t+h));sh.paste(c.resize((330,248)),((i%4)*330,(i//4)*248))
    b=io.BytesIO();c.resize((280,210),Image.LANCZOS).save(b,'JPEG',quality=66);o.append(f"{p}:'data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}'")
open('/home/claude/hcbd/src/06-z-ythumb.js','w').write('/* small pictures for the list of roads */\nconst THUMB = {'+','.join(o)+'};\n');sh.save(S+'sheet.png')

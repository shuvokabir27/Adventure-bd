import base64,io,re
from PIL import Image
S='/home/claude/hcbd/s/'; P='/home/claude/hcbd/src/06-z-ythumb2.js'; o=[]; sh=Image.new('RGB',(7*200,5*200)); n=0
def put(k,c,w,h,q=68):
    global n
    b=io.BytesIO(); c.resize((w,h),Image.LANCZOS).save(b,'JPEG',quality=q,optimize=True); o.append(f"{k}:'data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}'"); sh.paste(c.resize((200,200)),((n%7)*200,(n//7)*200)); n+=1
for j in 'cont cars heavy train plane cng trees hill house conc brick tyre drum tank hay'.split():
    im=Image.open(S+f'tj_{j}.png').convert('RGB'); put('j_'+j,im.crop((60,470,820,1230)),240,240)
for e in ['side','head','roll','spin']:
    im=Image.open(S+f'td_{e}.png').convert('RGB'); put('d_'+e,im.crop((112,470,712,1070)),240,240)
for k,i,t in (('hilly',0,60),('peak',9,20),('village',15,60),('canyon',20,20)):
    im=Image.open(S+f'n{i}.png').convert('RGB'); put(k,im.crop((0,t+40,412,t+452)),240,240)
im=Image.open(S+'td_head.png').convert('RGB'); put('d_any',im.crop((0,540,824,849)),640,240)
im=Image.open(S+'hero0.png').convert('RGB'); put('jw',im.crop((0,400,824,780)),640,295)
im=Image.open(S+'hero3.png').convert('RGB'); put('hero',im.crop((0,170,824,170+580)),824,580,74)
open(P,'w').write('Object.assign(THUMB, {'+','.join(o)+'});\n'); sh.save(S+'w.png')

from PIL import Image
import re,shutil
H='/home/claude/hcbd/';A='/home/claude/apk/app/'
h=open(H+'dist/index.html').read()
h=h.replace('https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.js','./three.module.js').replace('https://cdn.jsdelivr.net/npm/@dimforge/rapier3d-compat@0.14.0/rapier.es.js','./rapier.es.js')
h=re.sub(r'<link rel="preconnect".*?>\n<link href="https://fonts.googleapis.*?>','<link href="fonts.css" rel="stylesheet">',h,flags=re.S); h=h.replace('Loading the game (about 1.5 MB)','Loading the game')
assert 'https://cdn' not in h and 'googleapis' not in h; open(A+'assets/index.html','w').write(h)
N=H+'node_modules/'
for f in('three.module.js','three.core.js'): shutil.copy(N+'three/build/'+f,A+'assets/')
shutil.copy(N+'@dimforge/rapier3d-compat/rapier.es.js',A+'assets/')
css=''
for fam,w,f in(('Big Shoulders Display',900,'big-shoulders-display-latin-900'),('Barlow Semi Condensed',500,'barlow-semi-condensed-latin-500'),('Barlow Semi Condensed',600,'barlow-semi-condensed-latin-600'),('Barlow Semi Condensed',700,'barlow-semi-condensed-latin-700'),('VT323',400,'vt323-latin-400')):
    css+=f"@font-face{{font-family:'{fam}';font-weight:{w};src:url({f}-normal.woff2)}}\n"; shutil.copy(H+'brand/'+f+'-normal.woff2',A+'assets/')
for sub,r in(('bengali','U+0964-0965,U+0980-09FF,U+200C-200D,U+20B9,U+25CC'),('latin','U+0000-00FF,U+2000-206F')):
    f=f'hind-siliguri-{sub}-700-normal.woff2'; css+=f"@font-face{{font-family:'Hind Siliguri';font-weight:700;src:url({f});unicode-range:{r}}}\n"; shutil.copy(H+'brand/'+f,A+'assets/')
open(A+'assets/fonts.css','w').write(css)
B=H+'brand/'
for d,s in(('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)): Image.open(B+'icon.png').convert('RGB').resize((s,s),3).save(A+f'res/mipmap-{d}/ic.png')
Image.open(B+'bg.png').convert('RGB').resize((432,432),3).save(A+'res/drawable-nodpi/ic_bg.png'); Image.open(B+'fg.png').resize((432,432),3).save(A+'res/drawable-nodpi/ic_fg.png')

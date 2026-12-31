from PIL import Image; import os
S='/home/claude/hcbd/s/';o=Image.new('RGB',(6*300,3*533))
for j,p in enumerate('chain canyon press log rings zig'.split()):
    for v in range(3):
        f=S+f'c_{p}{v}.png'
        if os.path.exists(f): o.paste(Image.open(f).convert('RGB').resize((300,533)),(j*300,v*533))
o.save(S+'w.png')

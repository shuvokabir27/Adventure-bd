import numpy as np, base64, io, subprocess
from PIL import Image
S='/home/claude/hcbd/s/'; B='/home/claude/hcbd/brand/'
b=np.asarray(Image.open(S+'l_bk.png').convert('RGB')).astype(float);w=np.asarray(Image.open(S+'l_wh.png').convert('RGB')).astype(float)
a=np.clip(255-(w-b).mean(2),0,255);a[a<10]=0
rgb=np.where(a[...,None]>0,b*255/np.maximum(a[...,None],1),0)
im=Image.fromarray(np.dstack([np.clip(rgb,0,255),a]).astype('uint8'),'RGBA');im=im.crop(im.getbbox());print(im.size);im.save(B+'cars.png')

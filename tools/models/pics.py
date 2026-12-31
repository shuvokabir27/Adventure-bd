import numpy as np,cv2,json,base64,math,sys;sys.path[:0]=['/home/claude/k/src','/home/claude/kk']
from PIL import Image,ImageDraw
B='/home/claude/k/bake/';O='/home/claude/kuakata-game/kuakata/'
t=np.load(B+'tex.npy');Image.fromarray(np.concatenate(t[...,:3])).save(O+'tex.jpg',quality=84)
f=np.load(B+'fol.npz')['0'];Image.fromarray(np.concatenate(f[...,:3])).save(O+'leaf.jpg',quality=84);Image.fromarray(np.concatenate(f[...,3])).save(O+'leafa.png',optimize=False) 
Image.fromarray(np.concatenate(f[...,3])).save(O+'leafa.jpg',quality=80);import os;os.remove(O+'leafa.png')
n=np.load(B+'noise.npy').astype('f4');n=n.reshape(256,2,256,2,4).mean((1,3));n=(n-127.5)*1.25+127.5
sk={}
for k in('day','sunrise','sunset','dusk'):
    a=np.load(B+f'sky_{k}.npy').astype('f4');a=cv2.resize(a,(2048,683),interpolation=cv2.INTER_AREA);m=float(np.percentile(a,99.93));sk[k]=round(m,4);q=np.sqrt(np.clip(a/m,0,1))*255;q+=np.random.default_rng(1).uniform(-.5,.5,q.shape);Image.fromarray(np.clip(np.round(q),0,255).astype('u1')).save(O+f'sky_{k}.jpg',quality=90)
json.dump(dict(noise=base64.b64encode(np.clip(n,0,255).astype('u1').tobytes()).decode(),sky=sk),open(O+'pics.json','w'),separators=(',',':'))

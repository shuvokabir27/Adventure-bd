# tie the 468 points to the vertices of the head, once, on the old head whose painted face lay exactly on its shape
import sys,pickle,io,contextlib,numpy as np;sys.path[:0]=['/home/claude/kk','/tmp/w']
import hd,people2_old as P,akhfit
from scipy.spatial import cKDTree
with contextlib.redirect_stdout(io.StringIO()):r=P.person('sari')
(V,W,F,N,A),b=r;D=(P,V,F,N,A,P.META['sari']);old=hd.shot
hd.shot=lambda D_,c,r_,**k:old(D_,c,r_,tex='/tmp/old_akh/sari.jpg',**{**k,'skip':(27,41,16,37,39,40,33)})
X=akhfit.measure(D);v=b.v*b.sc;bi=np.unique(P.F['body']);q=v[bi];d,j=cKDTree(q).query(X,k=6);w=1/(d+1e-4)**2;w/=w.sum(1,keepdims=True);idx=bi[j];off=X-(v[idx]*w[...,None]).sum(1);print('off mm',1000*np.abs(off).mean(0),1000*np.linalg.norm(off,axis=1).max())
pickle.dump((idx,w,off),open('/home/claude/kk/akh_bind.pkl','wb'))
from PIL import Image,ImageDraw
M=D[5];cen=np.array([0,M['eye'][1]-.045,.05]);im=[]
for y in(0,.6):
    i=hd.shot(D,cen,.135,yaw=y,W=900,H=900);d_=ImageDraw.Draw(i);R=akhfit.ry(y);u=(X-cen)@R.T
    for p in u:d_.ellipse([450+p[0]/.135*450-2,450-p[1]/.135*450-2,450+p[0]/.135*450+2,450-p[1]/.135*450+2],fill=(0,255,0))
    im.append(i)
hd.row(im).save('/tmp/w/o/bind.png')

# Akhinur's face: her photograph laid back through the camera that was found for it (akhfit.py) on to the shape of the head. Her left side, softly lit, serves both sides.
import numpy as np,cv2,pickle,math
from PIL import Image
from scipy.interpolate import RBFInterpolator,griddata
K='/home/claude/kk/';UP=.42
def rot(q):
    a,b,g=q;c,s=math.cos,math.sin;return np.array([[c(g),-s(g),0],[s(g),c(g),0],[0,0,1]])@np.array([[1,0,0],[0,c(b),-s(b)],[0,s(b),c(b)]])@np.array([[c(a),0,s(a)],[0,1,0],[-s(a),0,c(a)]])
def proj(q,X,c):Y=(X-c)@rot(q[:3]).T;f=1/(1-Y[:,2]/1.35);return np.c_[q[4]+q[3]*Y[:,0]*f,q[5]-q[3]*Y[:,1]*f]
EYE=[263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249]
ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
def make(top,ec,my,N,sc,skin,v,body,vn):
    V=v*sc;e=ec*sc;I=2*e[0];_,Q=pickle.load(open(K+'akh_pose.pkl','rb'));P=pickle.load(open(K+'akh_pts.pkl','rb'));idx,w_,off=pickle.load(open(K+'akh_bind.pkl','rb'));Xb=(V[idx]*w_[...,None]).sum(1)+off;c=np.array([0,e[1],.05])
    S_=N/(1.8*sc);yy,xx=np.mgrid[:N,:N];x=(xx+.5)/S_-.9*sc;y=(top-2.45+UP+1.8)*sc-(yy+.5)/S_
    b=np.unique(body);q=V[b];n=vn[b];n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);m=(n[:,2]>-.15)&(q[:,1]>.45)&(q[:,2]>-.03);q=q[m];g=8
    from scipy.spatial import cKDTree
    t=cKDTree(q[:,:2]);zm=np.array([q[j,2].max() for j in t.query_ball_point(q[:,:2],.004)]);q=q[q[:,2]>zm-.006]
    gx,gy=np.abs(x[::g,::g]),y[::g,::g];z=griddata(q[:,:2],q[:,2],(gx,gy),method='linear');zn=griddata(q[:,:2],q[:,2],(gx,gy),method='nearest');z=np.where(np.isnan(z),zn,z);z=cv2.GaussianBlur(z.astype('f4'),(0,0),.8)
    key='akh_l';im=np.asarray(Image.open(K+key+'.jpg').convert('RGB')).copy();p=P[key][:,:2];ok=Xb[:,0]>-.012
    U=3;im=cv2.resize(im,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC);to=lambda a:(np.array(a)+.5)*U-.5
    dots=np.zeros(im.shape[:2],'u1');[cv2.circle(dots,tuple(int(k) for k in to(a)),r,255,-1) for a,r in(((316,406),11),((448.5,490),9),((469,537),9))];im=cv2.inpaint(im,dots,5,cv2.INPAINT_TELEA)
    im=im.astype('f4')/255;po=to(p[EYE]);cc=po.mean(0);po=cc+(po-cc)*.93;m=np.zeros(im.shape[:2],'f4');cv2.fillPoly(m,[po.astype('i4')],1.);m=cv2.GaussianBlur(m,(0,0),2.)[...,None];im=im*(1-m)+np.array([.10,.055,.05],'f4')*m
    sh=cv2.GaussianBlur(im,(0,0),3.5);im=cv2.bilateralFilter(np.clip(im+(im-sh)*.16,0,1).astype('f4'),0,.05,4)
    uv=proj(Q[key],Xb[ok],c);rb=RBFInterpolator(Xb[ok][:,:2],p[ok]-uv,kernel='linear',smoothing=.0004)   # what the camera leaves over
    G=np.stack([gx.ravel(),gy.ravel(),z.ravel()],1);uv=proj(Q[key],G,c)+rb(np.clip(G[:,:2],[-.02,Xb[:,1].min()-.004],[Xb[:,0].max()+.004,Xb[:,1].max()+.01]));uv=to(uv).reshape(gx.shape+(2,)).astype('f4')
    mp=[cv2.remap(uv[...,k],(xx/g).astype('f4'),(yy/g).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for k in(0,1)]
    A=np.clip(cv2.remap(im,mp[0],mp[1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1)
    X,Y=x/I,(y-e[1])/I;ax=np.abs(X);lim=np.interp(Y,[-2.1,-1.9,-1.6,-1.2,-.7,-.2,.25,.6,.95,1.2],[.30,.48,.82,1.10,1.28,1.30,1.18,.98,.72,.45]);chin=(Xb[152,1]-e[1])/I
    va=ss(0.,.22,lim-ax)*ss(chin-.02,chin+.22,Y)*ss(1.25,1.0,Y)
    sk=np.array(skin,'f4');Lb=cv2.cvtColor(A.astype('f4'),cv2.COLOR_RGB2LAB);t=cv2.cvtColor(sk.reshape(1,1,3),cv2.COLOR_RGB2LAB)[0,0]
    mo=np.hypot(X/.62,(Y-(my*sc-e[1])/I)/.26);ey=np.hypot((ax-.5)/.42,(Y-.02)/.22);core=(va*ss(38,50,Lb[...,0])*ss(.9,1.15,mo)*ss(.8,1.1,ey)).astype('f4');B=S_*I*.34;bw=cv2.GaussianBlur(core,(0,0),B)+1e-3
    low=np.stack([cv2.GaussianBlur((Lb[...,k]*core).astype('f4'),(0,0),B)/bw for k in range(3)],-1);mean=(Lb*core[...,None]).sum((0,1))/core.sum();print('skin of the photograph',cv2.cvtColor(mean.astype('f4').reshape(1,1,3),cv2.COLOR_LAB2RGB)[0,0])
    k_=np.array([.88,.42,.45],'f4');Lb=Lb+(t-low)*k_+(t-mean)*(1-k_);A=np.clip(cv2.cvtColor(Lb.astype('f4'),cv2.COLOR_LAB2RGB),0,1)
    Lc=cv2.cvtColor(A.astype('f4'),cv2.COLOR_RGB2LAB);d=np.maximum(Lc[...,0]-t[0]-1,0);Lc[...,0]-=d*.6;A=np.clip(cv2.cvtColor(Lc,cv2.COLOR_LAB2RGB),0,1)
    n_=cv2.GaussianBlur(np.random.default_rng(5).normal(size=(N,N)),(0,0),1.1);A=A*(1+.02*n_[...,None])
    def dot(px,py,r,col,a):m=(a*ss(r*1.25,r*.75,np.hypot(X-px,Y-py)))[...,None];return A*(1-m)+np.array(col)*m
    A=dot(0,.30,.020,(.03,.02,.02),.95);A=dot(.905,-.86,.012,(.22,.12,.10),.8)
    va=va[...,None];A=A*va+sk*(1-va);hl=np.interp(ax,[0,.35,.6,.79,.97,1.1,1.3],[1.0,.98,.91,.56,.17,-.12,-.12]);nh=cv2.GaussianBlur(np.random.default_rng(8).normal(size=(N,N)),(0,0),sigmaX=2.2,sigmaY=9);m=(ss(-.07,.05,Y-hl+.02*nh/nh.std())*ss(1.42,1.30,ax))[...,None];A=A*(1-m)+np.array([.105,.085,.08])*m;return Image.fromarray((np.clip(A,0,1)*255).astype('u1'))

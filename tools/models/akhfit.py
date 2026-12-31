# one step: measure the head as it is now, find the one symmetric face that explains the three photographs, store the difference
import sys,pickle,os,numpy as np,math;sys.path[:0]=['/home/claude/kk','/tmp/w','/home/claude/kk/mp']
import hd,lmk
from scipy.optimize import least_squares
import scipy.sparse as sp,scipy.sparse.linalg as sl
FIT='/home/claude/kk/akh_fit.pkl'
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def measure(D):   # the points on the model: seen from five sides, put together
    M=D[5];cen=np.array([0,M['eye'][1]-.045,.05]);r=.135;W=H=900;Rs=[];Ps=[];Ws=[]
    for y,p in((0,0),(.35,0),(-.35,0),(.65,0),(-.65,0),(0,.25),(0,-.2)):
        im=np.asarray(hd.shot(D,cen,r,yaw=y,pit=p,W=W,H=H,skip=(27,16)));P,sc=lmk.find(im,np.array([W/2,H/2.]),W*.9);u=np.c_[(P[:,0]-W/2)/(H/2)*r,-(P[:,1]-H/2)/(H/2)*r]
        R=rx(p)@ry(y);Rs.append(R);Ps.append(u);Ws.append(y)
    X=np.zeros((468,3))
    X0=None
    for it in range(3):
        for i in range(468):
            A=[];B=[]
            for R,u,y in zip(Rs,Ps,Ws):
                w=1.
                if X0 is not None:w=np.clip(1-1.6*max(0,-np.sign(y)*-1*0),.0,1)*(1. if y==0 else np.clip(.55+(-np.sign(y))*X0[i,0]*9.*-1*-1,.05,1))
                A+= [R[0]*w,R[1]*w];B+=[u[i,0]*w,u[i,1]*w]
            X[i]=np.linalg.lstsq(np.array(A),np.array(B),rcond=None)[0]
        X0=X.copy()
    return X+cen
KP=1/1.35
def proj(q,X,c):   # weak perspective with a camera at 1.35 m
    a,b,g,s,tx,ty=q;Y=(X-c)@(rz(g)@rx(b)@ry(a)).T;f=1/(1-Y[:,2]*KP);return np.c_[tx+s*Y[:,0]*f,ty-s*Y[:,1]*f],Y
def step(D,lam=(.004,.22)):
    from face_mesh_connections import FACEMESH_TESSELATION as TS
    b=D[6];v=b.v*b.sc;idx,w_,off=pickle.load(open('/home/claude/kk/akh_bind.pkl','rb'));Xm=(v[idx]*w_[...,None]).sum(1)+off;c=np.array([0,D[5]['eye'][1],.05]);m=Xm*[-1,1,1];from_=((Xm[:,None]-m[None])**2).sum(-1)
    can=np.argmin(from_,1)
    mi=np.arange(468)
    for i in range(468):
        if can[can[i]]==i:mi[i]=can[i]
        else:mi[i]=can[i]
    Xs=(Xm+(Xm[mi]*[-1,1,1]))/2;Pts=pickle.load(open('/home/claude/kk/akh_pts.pkl','rb'))
    E=np.array(sorted({tuple(sorted(e)) for e in TS}));n=468;L=sp.coo_matrix((np.r_[np.ones(len(E)),-np.ones(len(E))],(np.r_[np.arange(len(E))]*0+np.r_[np.arange(len(E))] if 0 else np.r_[np.arange(len(E)),np.arange(len(E))],np.r_[E[:,0],E[:,1]])),shape=(len(E),n)).tocsr()
    W0={'akh_photo':.45,'akh_l':1.,'akh_r':1.};X=Xs.copy();Q={}
    init={'akh_photo':-.1,'akh_l':-.55,'akh_r':.6}
    for it in range(14):
        rows=[];rhs=[];err=[]
        for k,P in Pts.items():
            P=P[:,:2]
            if k not in Q:
                best=None
                for a0 in(-.6,0,.6):
                    s=(P[:,1].max()-P[:,1].min())/(X[:,1].max()-X[:,1].min());f=lambda q:((proj(q,X,c)[0]-P)/s*(1. if 1 else 0)).ravel()*100
                    r=least_squares(lambda q:f(np.r_[q[:3],q[3]*s,q[4:]*100]),[a0,0,0,1,P[:,0].mean()/100,P[:,1].mean()/100]);
                    if best is None or r.cost<best[0]:best=(r.cost,np.r_[r.x[:3],r.x[3]*s,r.x[4:]*100])
                Q[k]=best[1]
            _,Y=proj(Q[k],X,c);R=rz(Q[k][2])@rx(Q[k][1])@ry(Q[k][0]);nz=Y[:,0]*np.sign(R[0,2]);s=Q[k][3]
            vis=np.clip(.62-nz*R[0,2].__abs__()*0-np.sign(R[2,0])*0,0,1)
            # points on the far cheek are guessed, not seen
            side=(X[:,0])*(R[2,0]);w=W0[k]*np.clip(.75+side*14,.08,1.)
            if k=='akh_photo':w=w*np.where((X[:,0]>.045)&(X[:,1]>c[1]-.03),.1,1)   # hair over that side
            sw=np.sqrt(w)
            r=least_squares(lambda q:(((proj(np.r_[q[:3],q[3]*s,q[4:]*100],X,c)[0]-P)/s)*sw[:,None]).ravel()*100,np.r_[Q[k][:3],1.,Q[k][4:]/100],loss='soft_l1');Q[k]=np.r_[r.x[:3],r.x[3]*s,r.x[4:]*100]
            uv,Y=proj(Q[k],X,c);R=rz(Q[k][2])@rx(Q[k][1])@ry(Q[k][0]);f=1/(1-Y[:,2]*KP);s=Q[k][3];err.append((k,np.sqrt(np.average(((uv-P)**2).sum(1),weights=w))/s*1000,np.round(Q[k][:3],2)))
            for i in range(n):
                for j,sg,t in((0,1,4),(1,-1,5)):rows.append((i,R[j]*w[i]**.5,((P[i,j]-Q[k][t])*sg/s/f[i]+R[j]@c)*w[i]**.5))
        A=sp.lil_matrix((len(rows),3*n));b=np.zeros(len(rows))
        for r_,(i,a,v) in enumerate(rows):A[r_,3*i:3*i+3]=a;b[r_]=v
        A=A.tocsr();LL=sp.kron(L,sp.eye(3)).tocsr()
        M=(A.T@A+lam[0]*sp.eye(3*n)+lam[1]*LL.T@LL).tocsc();rh=A.T@b+lam[0]*Xs.ravel()+lam[1]*LL.T@(LL@Xs.ravel());X=sl.spsolve(M,rh).reshape(-1,3);X=(X+X[mi]*[-1,1,1])/2
    return Xm,Xs,X,Q,err
if __name__=='__main__':
    (os.path.exists(FIT) and 'reset' in sys.argv and os.remove(FIT));D=hd.load();F=pickle.load(open(FIT,'rb')) if os.path.exists(FIT) else []
    if len(sys.argv)>1 and sys.argv[1]=='reset':
        if F:os.remove(FIT);D=hd.load() if 0 else D
        F=[]
    Xm,Xs,X,Q,err=step(D);print(err);d=X-Xs;print('moved mm: mean %.1f max %.1f'%(1000*np.linalg.norm(d,axis=1).mean(),1000*np.linalg.norm(d,axis=1).max()))
    import people2;sc=D[6] if len(D)>6 else None
    F.append((Xs,d));pickle.dump(F,open(FIT,'wb'));pickle.dump((X,Q),open('/home/claude/kk/akh_pose.pkl','wb'))

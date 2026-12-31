# Mesh kit: vegetation, vehicles, hotels, beach furniture, town props. Vertex = pos3 nrm3 uv2 rgb3 mat slot ao
import numpy as np,math
R0=np.random.default_rng(5)
def Rm(yaw=0,pitch=0,roll=0):
    c,s=math.cos(yaw),math.sin(yaw);a=np.array([[c,0,s],[0,1,0],[-s,0,c]]);c,s=math.cos(pitch),math.sin(pitch);b=np.array([[1,0,0],[0,c,-s],[0,s,c]]);c,s=math.cos(roll),math.sin(roll);return a@b@np.array([[c,-s,0],[s,c,0],[0,0,1]])
def smooth(a,ang=42):
    """smooth normals across faces that meet at less than ang degrees"""
    p=np.round(a[:,:3]*400).astype('i8');key=p[:,0]*73856093^p[:,1]*19349663^p[:,2]*83492791;_,ix=np.unique(key,return_inverse=True);t=a[:,:3].reshape(-1,3,3).astype('f8');fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);ar=np.linalg.norm(fn,axis=1);fn/=np.maximum(ar,1e-12)[:,None];F=np.repeat(fn,3,0);AR=np.repeat(ar,3);o=np.argsort(ix);st=np.flatnonzero(np.diff(ix[o],prepend=-1));en=np.append(st[1:],len(o));c=math.cos(math.radians(ang));out=F.copy()
    for s,e in zip(st,en):
        i=o[s:e];n=F[i];d=n@n.T;w=(np.abs(d)>c)*np.sign(d);out[i]=(w*AR[i])@n
    a=a.copy();a[:,3:6]=out/np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1e-9);return a
class M:
    def __init__(s):s.a=[]
    def raw(s,p,n,uv,col,m=1,sl=0,ao=1.):
        p=np.asarray(p,'f4').reshape(-1,3);k=len(p);v=np.empty((k,14),'f4');v[:,:3]=p;v[:,3:6]=n;v[:,6:8]=uv;v[:,8:11]=col;v[:,11]=m;v[:,12]=sl;v[:,13]=ao;s.a.append(v);return s
    def quad(s,a,b,c,d,col=(1,1,1),m=1,sl=0,uv=None,n=None,ao=1.):
        a,b,c,d=(np.asarray(q,float) for q in(a,b,c,d))
        if n is None:n=np.cross(b-a,d-a);n=n/max(np.linalg.norm(n),1e-9)
        if uv is None:
            w,h=np.linalg.norm(b-a),np.linalg.norm(d-a);uv=[(0,0),(w,0),(w,h),(0,h)]
        q=[a,b,c,a,c,d];u=[uv[i] for i in(0,1,2,0,2,3)];return s.raw(q,n,u,col,m,sl,ao)
    def box(s,c,sz,col=(1,1,1),m=1,sl=0,R=None,faces='xXyYzZ'):
        x,y,z=(q/2 for q in sz);c=np.asarray(c,float);P=lambda *q:(R@np.array(q) if R is not None else np.array(q))+c
        F={'X':[(x,-y,z),(x,-y,-z),(x,y,-z),(x,y,z)],'x':[(-x,-y,-z),(-x,-y,z),(-x,y,z),(-x,y,-z)],'Y':[(-x,y,z),(x,y,z),(x,y,-z),(-x,y,-z)],'y':[(-x,-y,-z),(x,-y,-z),(x,-y,z),(-x,-y,z)],'Z':[(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],'z':[(x,-y,-z),(-x,-y,-z),(-x,y,-z),(x,y,-z)]}
        for f in faces:s.quad(*[P(*q) for q in F[f]],col,m,sl)
        return s
    def tube(s,a,b,r,col=(1,1,1),m=1,sl=0,n=8,r2=None,cap=False):
        a,b=np.asarray(a,float),np.asarray(b,float);r2=r if r2 is None else r2;d=b-a;L=np.linalg.norm(d);d/=L;u=np.cross(d,(0,1,0) if abs(d[1])<.9 else(1,0,0));u/=np.linalg.norm(u);v=np.cross(d,u)
        t=np.linspace(0,2*np.pi,n+1);N=np.cos(t)[:,None]*u+np.sin(t)[:,None]*v;A=a+N*r;B=b+N*r2;i=np.arange(n);j=i+1
        p=np.stack([A[i],A[j],B[j],A[i],B[j],B[i]],1).reshape(-1,3);nn=np.stack([N[i],N[j],N[j],N[i],N[j],N[i]],1).reshape(-1,3);w=t*r;uv=np.stack([np.stack([w[i],0*w[i]],1),np.stack([w[j],0*w[i]],1),np.stack([w[j],0*w[i]+L],1),np.stack([w[i],0*w[i]],1),np.stack([w[j],0*w[i]+L],1),np.stack([w[i],0*w[i]+L],1)],1).reshape(-1,2)
        s.raw(p,nn,uv,col,m,sl)
        if cap:
            for e,rr,q in((b,r2,d),(a,r,-d)):
                E=e+N*rr;s.raw(np.stack([np.repeat(e[None],n,0),E[i],E[j]],1),q,0,col,m,sl)
        return s
    def lathe(s,pr,col=(1,1,1),m=1,sl=0,n=16,c=(0,0,0),sx=1,sz=1):
        pr=np.asarray(pr,float);t=np.linspace(0,2*np.pi,n+1);c=np.asarray(c,float)
        for k in range(len(pr)-1):
            (r0,y0),(r1,y1)=pr[k],pr[k+1];nr=np.array([y1-y0,-(r1-r0)]);nr=nr/max(np.linalg.norm(nr),1e-9)
            i=np.arange(n);j=i+1;f=lambda r,y,q:np.stack([r*np.cos(t[q])*sx,np.full(n,y),r*np.sin(t[q])*sz],1)+c;g=lambda q:np.stack([nr[0]*np.cos(t[q]),np.full(n,nr[1]),nr[0]*np.sin(t[q])],1)
            p=np.stack([f(r0,y0,i),f(r0,y0,j),f(r1,y1,j),f(r0,y0,i),f(r1,y1,j),f(r1,y1,i)],1).reshape(-1,3);nn=np.stack([g(i),g(j),g(j),g(i),g(j),g(i)],1).reshape(-1,3)
            U=lambda q,y:np.stack([t[q]*max(r0,r1),np.full(n,y)],1);uv=np.stack([U(i,y0),U(j,y0),U(j,y1),U(i,y0),U(j,y1),U(i,y1)],1).reshape(-1,2);s.raw(p,nn,uv,col,m,sl)
        return s
    def ball(s,c,r,col=(1,1,1),m=1,sl=0,n=10,ry=None):
        a=np.linspace(-np.pi/2,np.pi/2,n//2+2);return s.lathe(np.stack([r*np.cos(a),(ry or r)*np.sin(a)],1),col,m,sl,n,c)
    def loft(s,secs,col=(1,1,1),m=3,sl=0,close=True):
        """secs: list of (K,3) rings -> smooth-ish skin with per-face normals"""
        S=np.asarray(secs,float)
        for a,b in zip(S[:-1],S[1:]):
            K=len(a);
            for i in range(K if close else K-1):
                j=(i+1)%K;s.quad(a[i],a[j],b[j],b[i],col,m,sl)
        return s
    def add(s,o,x=0,y=0,z=0,yaw=0,sc=1,R=None,col=None):
        a=(o.arr() if isinstance(o,M) else np.asarray(o)).copy();Q=Rm(yaw) if R is None else R;a[:,:3]=(a[:,:3]*sc)@Q.T+(x,y,z);a[:,3:6]=a[:,3:6]@Q.T
        if col is not None:a[:,8:11]*=col
        s.a.append(a);return s
    def arr(s):
        if len(s.a)>1:s.a=[np.concatenate(s.a)]
        return s.a[0]
def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
# ------------------------------------------------ vegetation
def cards(m,C,N,size,layer,rng,ao,col=(1,1,1),droop=False):
    """leaf cards centred at C with shading normals N"""
    k=len(C);d=norm(N+rng.normal(size=(k,3))*.75);up=norm(rng.normal(size=(k,3)))
    if droop:d[:,1]*=.15;d=norm(d);up=np.tile([0,1.,0],(k,1))
    u=norm(np.cross(up,d));v=np.cross(d,u);sz=size*rng.uniform(.8,1.2,(k,1))/2;u=u*sz;v=v*sz
    P=np.stack([C-u-v,C+u-v,C+u+v,C-u-v,C+u+v,C-u+v],1).reshape(-1,3);uv=np.tile([(0,1),(1,1),(1,0),(0,1),(1,0),(0,0)],(k,1))
    m.raw(P,np.repeat(N,6,0),uv,np.repeat(np.asarray(col)*rng.uniform(.85,1.12,(k,1)),6,0),4,layer,np.repeat(ao,6))
def broad(seed,layer,H=8.,W=3.6,dense=1.,flat=.75,sz=1.5,lod=0):
    r=np.random.default_rng(seed);m=M();tc=(.42,.34,.26);th=H*.36
    nseg=6 if lod==0 else 4
    if lod<2:m.tube((0,0,0),(.1,th*(1 if lod==0 else 1.45),.05),W*.075,tc,10,0,nseg,W*(.055 if lod==0 else .035))
    nb=13;B=[]
    for k in range(nb):
        a=k*2.4;q=math.sqrt((k+.5)/nb)*W*.72;y=th+(H-th)*(.35+.42*(1-(q/W)**2))+r.normal()*.3;c=np.array([q*math.cos(a),y,q*math.sin(a)]);B.append(c)
        if lod==0:m.tube((.1,th*.95,.05),c-(0,.4,0),W*.035,tc,10,0,5,W*.012)
    B=np.array(B);cen=np.array([0,th+(H-th)*.35,0]);npb={0:26,1:9,2:3}[lod];npb=int(npb*dense);z=sz*{0:1.,1:1.6,2:2.7}[lod]
    D=norm(r.normal(size=(nb*npb,3)));bi=np.repeat(np.arange(nb),npb);D[:,1]=np.abs(D[:,1])*.9-.15;br=W*.42
    C=B[bi]+D*br*(1,flat,1)*r.uniform(.6,1.,(len(D),1));N=norm(.6*D+.8*norm(C-cen));dep=np.linalg.norm((C-cen)/(W,(H-th),W),axis=1);ao=np.clip(.30+.75*dep,.3,1.)*np.clip(.65+.45*N[:,1],.45,1)
    cards(m,C,N,z,layer,r,ao);return m.arr()
def palm(seed=0,lod=0,H=9.):
    r=np.random.default_rng(seed);m=M();n={0:10,1:5,2:3}[lod];bend=r.uniform(.6,1.8);px=lambda t:np.array([bend*t*t,H*t,0]);
    for k in range(n):
        a,b=px(k/n),px((k+1)/n);m.tube(a,b,.17*(1-.35*k/n)+(.09 if k==0 else 0),(.60,.54,.46),10,0,{0:8,1:5,2:3}[lod],.17*(1-.35*(k+1)/n))
    top=px(1);nf={0:24,1:18,2:12}[lod];ns={0:6,1:4,2:2}[lod]
    if lod==0:
        for k in range(7):a=k*.9;m.ball(top+(math.cos(a)*.27,-.28,math.sin(a)*.27),.14,(.45,.55,.18),1,0,6)
    for k in range(nf):
        a=k*2.39996;q=k/nf;el=1.15-1.75*q+r.normal()*.08;L=3.5*r.uniform(.88,1.08);d=np.array([math.cos(a),0,math.sin(a)]);side=np.array([-d[2],0,d[0]]);p=top.copy();pts=[p.copy()];ang=el
        for i in range(ns):
            p=p+(d*math.cos(ang)+np.array([0,1,0])*math.sin(ang))*L/ns;ang-=(1.35+.35*q)/ns;pts.append(p.copy())
        W=.95*(1+.35*(lod==2))
        for i in range(ns):
            t=pts[i+1]-pts[i];u=norm(np.cross(side,t));u=u if u[1]>0 else -u;u0,u1=i/ns,(i+1)/ns
            for sg in((-1,1) if lod<2 else (0,)):
                if lod<2:
                    e=side*sg*W-u*.42;v0,v1=.5,.5+sg*.5;nn=norm(u+side*sg*.35);m.raw([pts[i],pts[i+1],pts[i+1]+e,pts[i],pts[i+1]+e,pts[i]+e],nn,[(u0,v0),(u1,v0),(u1,v1),(u0,v0),(u1,v1),(u0,v1)],(1.05,1.08,.95) if q<.75 else (1.2,1.05,.7),4,0,.72+.28*(1-q))
                else:
                    e=side*W;m.raw([pts[i]-e,pts[i+1]-e,pts[i+1]+e,pts[i]-e,pts[i+1]+e,pts[i]+e],u,[(u0,0),(u1,0),(u1,1),(u0,0),(u1,1),(u0,1)],(1.05,1.05,.9),4,0,.85)
    return m.arr()
def jhau(seed=0,lod=0,H=11.):   # casuarina: tall wispy cone
    r=np.random.default_rng(seed);m=M();m.tube((0,0,0),(.15,H*.93,.1),.17,(.40,.33,.27),10,0,{0:7,1:4,2:3}[lod],.03)
    n={0:190,1:70,2:20}[lod];y=H*(.18+.80*r.random(n)**.9);rad=(1.-(y/H)**1.6)*2.1+.25;a=r.uniform(0,6.28,n);q=rad*np.sqrt(r.uniform(.1,1,n));C=np.stack([q*np.cos(a),y,q*np.sin(a)],1);N=norm(np.stack([np.cos(a),np.full(n,.55),np.sin(a)],1))
    cards(m,C,N,{0:1.7,1:2.5,2:4.}[lod],4,r,np.clip(.45+.6*q/rad,0,1),(1.0,1.1,.92),True);return m.arr()
def banana(seed=0):
    r=np.random.default_rng(seed);m=M();m.tube((0,0,0),(0,2.2,0),.16,(.55,.58,.32),1,0,8,.10)
    for k in range(9):
        a=k*2.4;d=np.array([math.cos(a),0,math.sin(a)]);sd=np.array([-d[2],0,d[0]]);p=np.array([0,2.1,0.]);an=1.25-.09*k;P=[p.copy()]
        for i in range(4):p=p+(d*math.cos(an)+np.array([0,1,0])*math.sin(an))*.62;an-=.42;P.append(p.copy())
        for i in range(4):
            u=norm(np.cross(sd,P[i+1]-P[i]));u=u if u[1]>0 else -u;e=sd*.62
            m.raw([P[i]-e,P[i+1]-e,P[i+1]+e,P[i]-e,P[i+1]+e,P[i]+e],u,[(i/4,0),(i/4+.25,0),(i/4+.25,1),(i/4,0),(i/4+.25,1),(i/4,1)],(1,1.05,.9),4,8,.9)
    return m.arr()
def shrub(seed,layer,w=.9,h=.8,n=46,lod=0):
    r=np.random.default_rng(seed);m=M();k=n if lod==0 else n//4;D=norm(r.normal(size=(k,3)));D[:,1]=np.abs(D[:,1]);C=D*(w,h,w)*r.uniform(.55,1,(k,1));cards(m,C+(0,.08,0),norm(D+(0,.3,0)),.62*(1 if lod==0 else 1.8),layer,r,np.clip(.5+.5*D[:,1]+.2,0,1));return m.arr()
def hedge(layer=1,L=4.,w=.55,h=.9,n=90,lod=0,seed=2):
    r=np.random.default_rng(seed);m=M();k=n if lod==0 else n//4;C=np.stack([r.uniform(-w,w,k),r.uniform(.15,h,k),r.uniform(-L/2,L/2,k)],1);N=norm(np.stack([C[:,0]/w,C[:,1]/h*.9,0*C[:,0]],1)+1e-3);cards(m,C,N,.62*(1 if lod==0 else 1.9),layer,r,np.clip(.45+.6*C[:,1]/h,0,1));return m.arr()
def tuft(seed=0,s=.9):
    r=np.random.default_rng(seed);m=M()
    for k in range(3):
        a=k*1.05+.2;u=np.array([math.cos(a),0,math.sin(a)])*s*.6;h=np.array([0,s*.8,0]);m.raw([-u,u,u+h,-u,u+h,-u+h],(0,1,0),[(0,1),(1,1),(1,0),(0,1),(1,0),(0,0)],(1.05,1.05,.95),4,5,.9)
    return m.arr()
# ------------------------------------------------ vehicles (front = +z)
def wheel(m,x,y,z,r,w=.22,col=(.07,.07,.075)):
    m.tube((x-w/2,y,z),(x+w/2,y,z),r,col,1,0,14,cap=True);sg=1 if x>0 else -1;m.tube((x+sg*(w/2),y,z),(x+sg*(w/2+.015),y,z),r*.6,(.72,.73,.75),3,0,10,cap=True)
def bus():
    m=M();L,Wd,H=11.6,2.5,3.35
    def ring(z,top,bot,wd):
        w=wd/2;return np.array([(-w,bot,z),(-w,1.45,z),(-w*.985,top-.28,z),(-w*.80,top,z),(w*.80,top,z),(w*.985,top-.28,z),(w,1.45,z),(w,bot,z)])
    m.loft([ring(-L/2,H-.12,.5,Wd*.94),ring(-L/2+.25,H,.38,Wd),ring(L/2-.5,H,.38,Wd),ring(L/2-.12,H-.25,.42,Wd*.97),ring(L/2,1.9,.5,Wd*.92)],(1,1,1),3,1)
    b=ring(-L/2,H-.12,.5,Wd*.94);m.quad(b[0],b[7],b[4],b[3],(1,1,1),3,1);f=ring(L/2,1.9,.5,Wd*.92);m.quad(f[0],f[7],f[6]+(0,.4,0),f[1]+(0,.4,0),(1,1,1),3,1)
    m.quad((-1.12,1.62,L/2-.0),(1.12,1.62,L/2-.0),(1.0,3.0,L/2-.16),(-1.0,3.0,L/2-.16),(.75,.85,.9),2)
    for sg in(-1,1):
        x=sg*(Wd/2+.012);m.quad((x,1.62,L/2-1.0),(x,1.62,-L/2+.5),(x*.985,2.85,-L/2+.5),(x*.985,2.85,L/2-1.0),(.55,.65,.72),2)
        for k in range(6):z=L/2-2.4-k*1.55;m.box((x,2.24,z),(.03,1.25,.07),(.08,.08,.09),1)
        m.quad((x,.85,L/2-.6),(x,.85,-L/2+.3),(x,1.28,-L/2+.3),(x,1.05,L/2-.6),(1,1,1),3,2);m.quad((x*1.002,1.28,1),(x*1.002,1.28,-L/2+.3),(x*1.002,1.55,-L/2+.3),(x*1.002,1.36,1),(.96,.82,.25),3)
        for z in(L/2-2.5,-L/2+2.6,-L/2+3.7):wheel(m,sg*1.13,.5,z,.5,.3)
        m.box((sg*.85,.95,L/2+.01),(.42,.22,.05),(1,1,.92),15);m.box((sg*.95,1.0,-L/2-.02),(.3,.2,.05),(.85,.06,.05),23);m.tube((sg*1.28,2.6,L/2-.1),(sg*1.45,2.2,L/2+.25),.05,(.1,.1,.1),1,0,5)
        m.box((sg*1.46,2.1,L/2+.25),(.1,.35,.18),(.1,.1,.1),3)
    m.box((0,H+.1,-1.5),(1.6,.22,2.6),(.9,.9,.9),1);m.box((0,.62,L/2+.02),(.9,.16,.02),(.95,.95,.9),1);sign(m,'bus',(0,3.05,L/2-.10),1.9,.30);m.box((0,.33,0),(2.3,.3,L-.6),(.1,.1,.1),1)
    return m
def car(suv=False):
    m=M();h=1.74 if suv else 1.46;b=.98 if suv else .88;gl=(.30,.37,.42)
    # side profile: z, half width, bottom, belt height
    zs=np.array([(-2.28,.58,.52,.72),(-2.24,.76,.40,b-.06),(-2.05,.86,.30,b+.02),(-1.5,.90,.24,b+.05),(-.4,.91,.22,b+.05),(.8,.91,.22,b+.02),(1.3,.90,.23,b-.02),(1.85,.87,.26,b-.12),(2.15,.78,.32,b-.21),(2.28,.62,.42,b-.32)])
    def ring(z,w,y0,y1):
        H=y1-y0;return [(-w*.86,y0,z),(-w*.97,y0+H*.18,z),(-w,y0+H*.45,z),(-w*.985,y0+H*.72,z),(-w*.92,y0+H*.93,z),(-w*.80,y1+.01,z),(0,y1+.045,z),(w*.80,y1+.01,z),(w*.92,y0+H*.93,z),(w*.985,y0+H*.72,z),(w,y0+H*.45,z),(w*.97,y0+H*.18,z),(w*.86,y0,z)]
    q=M();q.loft([ring(*r) for r in zs],(1,1,1),3,1)
    for r in(zs[0],zs[-1]):
        R=ring(*r);c=(0,(r[2]+r[3])/2,r[0]);q.raw([p for i in range(13) for p in(c,R[i],R[(i+1)%13])],(0,0,1 if r[0]>0 else -1),0,(1,1,1),3,1)
    m.a.append(smooth(q.arr(),50))
    zb,zf,rb,rf=(-2.0,1.0,-1.75,.15) if suv else(-1.72,1.02,-1.0,.18);y=b+.03;w,wt=.84,.66
    A=[(-w,y,zb),(w,y,zb),(w*.96,y-.02,zf),(-w*.96,y-.02,zf)];T=[(-wt,h-.05,rb),(wt,h-.05,rb),(wt,h-.05,rf),(-wt,h-.05,rf)]
    m.quad(A[3],A[2],T[2],T[3],gl,2);m.quad(A[1],A[0],T[0],T[1],gl,2);m.quad(A[2],A[1],T[1],T[2],gl,2);m.quad(A[0],A[3],T[3],T[0],gl,2)
    q=M();q.loft([[(-wt*1.03,h-.07,z),(-wt*.85,h-.01+e,z),(0,h+.03+e,z),(wt*.85,h-.01+e,z),(wt*1.03,h-.07,z)] for z,e in((rb-.06,-.05),(rb+.15,0),((rb+rf)/2,.02),(rf-.15,0),(rf+.06,-.05))],(1,1,1),3,1,False);m.a.append(smooth(q.arr(),50))
    for sg in(-1,1):
        for i in(1,2):p,t=A[i],T[i];m.tube((sg*abs(p[0]),p[1],p[2]),(sg*abs(t[0]),t[1],t[2]),.05,(1,1,1),3,1,6)
        zc=(zb+zf)/2-.05;m.tube((sg*w*.99,y,zc),(sg*wt*1.01,h-.05,(rb+rf)/2),.04,(.06,.06,.07),1,0,5)
        for z in(1.40,-1.40):
            m.tube((sg*.80,.35,z),(sg*.915,.35,z),.42,(.05,.05,.055),1,0,18,cap=True);wheel(m,sg*.84,.33,z,.33,.2)
        m.box((sg*.58,b-.20,2.185),(.32,.10,.10),(1,1,.97),15,R=Rm(sg*.45));m.box((sg*.66,b-.12,-2.23),(.34,.14,.07),(.75,.05,.05),23);m.box((sg*.99,y+.07,.78),(.17,.12,.09),(1,1,1),3,1);m.box((sg*.915,y-.17,.1),(.02,.03,.16),(.85,.85,.87),3);m.box((sg*.915,y-.17,-.95),(.02,.03,.16),(.85,.85,.87),3)
        m.box((sg*.90,.27,0),(.06,.09,2.3),(.08,.08,.09),1)
    m.box((0,.52,2.27),(1.0,.14,.05),(.05,.05,.06),1);m.box((0,b-.36,2.275),(.75,.09,.05),(.75,.76,.78),3);m.box((0,.42,2.30),(.5,.11,.02),(.96,.96,.92),1);m.box((0,.62,-2.29),(.5,.12,.02),(.96,.96,.92),1);return m
def erick():   # battery auto-rickshaw (ইজিবাইক)
    m=M();m.box((0,.52,-.2),(1.15,.12,2.3),(.12,.12,.13),1);
    def rg(z,w,y0,y1):return np.array([(-w,y0,z),(-w,y1,z),(w,y1,z),(w,y0,z)])
    m.loft([rg(1.0,.52,.45,1.05),rg(1.35,.38,.5,1.0),rg(1.55,.2,.6,.9)],(1,1,1),3,1,False);m.quad((-.46,1.05,1.02),(.46,1.05,1.02),(.44,1.75,.85),(-.44,1.75,.85),(.6,.7,.75),2)
    for sg in(-1,1):
        m.box((sg*.57,.75,-.75),(.05,.45,1.2),(1,1,1),3,1);m.box((sg*.575,.8,-.75),(.06,.12,1.22),(1,1,1),3,2)
        for z in(.85,-.1,-1.35):m.tube((sg*.54,.6,z),(sg*.54,1.8,z),.028,(.85,.85,.87),3,0,6)
        wheel(m,sg*.56,.25,-.95,.25,.12)
    wheel(m,0,.25,1.2,.25,.12);m.box((0,.85,-.25),(1.0,.12,.45),(.75,.12,.10),1);m.box((0,.85,-1.2),(1.0,.12,.42),(.75,.12,.10),1);m.box((0,1.12,-1.4),(1.0,.45,.08),(.75,.12,.10),1)
    m.loft([[(-.6,1.78,z),(-.55,1.9,z),(0,1.98,z),(.55,1.9,z),(.6,1.78,z)] for z in(1.05,-1.5)],(1,1,1),3,2,False);m.box((0,1.9,-.2),(.9,.03,1.4),(.05,.1,.28),14);m.box((0,.82,1.56),(.16,.16,.06),(1,1,.9),15);return m
def bike():
    m=M()
    for z in(.52,-.52):
        for k in range(14):
            a,b=k/14*6.283,(k+1)/14*6.283;m.tube((0,.34+.33*math.sin(a),z+.33*math.cos(a)),(0,.34+.33*math.sin(b),z+.33*math.cos(b)),.02,(.07,.07,.07),1,0,4)
        for k in range(4):a=k*.785;m.tube((0,.34+.32*math.sin(a),z+.32*math.cos(a)),(0,.34-.32*math.sin(a),z-.32*math.cos(a)),.004,(.8,.8,.8),3,0,3)
    for a,b in(((0,.34,-.52),(0,.36,-.05)),((0,.36,-.05),(0,.86,-.2)),((0,.36,-.05),(0,.82,.36)),((0,.82,.36),(0,.80,-.18)),((0,.82,.36),(0,.34,.52)),((0,.34,-.52),(0,.80,-.18)),((0,.82,.36),(0,1.0,.32))):m.tube(a,b,.02,(1,1,1),3,1,6)
    m.box((0,.90,-.22),(.14,.06,.26),(.06,.06,.06),1);m.tube((-.28,1.02,.26),(.28,1.02,.26),.016,(.1,.1,.1),1,0,5);return m
def fishboat():
    m=M();n=11;P=[]
    for k in range(n):
        t=k/(n-1)*2-1;w=1.45*(1-abs(t)**2.6)+.03;y=.55+1.35*abs(t)**2.4;z=t*5.2;P.append([(-w,y+.55,z),(-w*.92,y,z),(-w*.5,y-.72+.5*abs(t)**2,z),(0,y-.88+.6*abs(t)**2,z),(w*.5,y-.72+.5*abs(t)**2,z),(w*.92,y,z),(w,y+.55,z)])
    P=np.array(P);
    for a,b in((0,1),(5,6)):m.loft(P[:,[a,b]],(1,1,1),5,1,False)
    m.loft(P[:,[1,2,3,4,5]],(.42,.24,.16),5,0,False);m.loft(P[:,[0,1]]*(1.01,1,1)-(0,.0,0),(1,1,1),3,2,False) if 0 else None
    Q=P.copy();m.loft([[(q[0][0]*.93,.75+max(0,q[0][1]-1.5),q[0][2]),(q[6][0]*.93,.75+max(0,q[0][1]-1.5),q[0][2])] for q in Q],(.68,.5,.33),5,0,False)
    for k in range(1,n):
        for i in(0,6):m.tube(P[k-1][i],P[k][i],.05,(1,1,1),3,2,5)
    m.box((0,1.55,-1.6),(1.7,1.3,2.2),(1,1,1),5,2);m.box((0,2.25,-1.6),(2.0,.1,2.6),(.9,.9,.88),13,1);m.tube((0,.8,1.2),(0,4.3,1.2),.06,(.5,.36,.22),5,0,6)
    m.quad((0,4.2,1.2),(0,3.6,1.2),(.02,3.75,2.3),(0,4.1,2.25),(.0,.42,.25),1);return m
def ecoboat():
    m=M();P=[]
    for k in range(9):
        t=k/8*2-1;w=1.35*(1-max(0,t)**2.4)*(1-.12*max(0,-t)**2)+.02;y=.25*max(0,t)**2;z=t*4.6;P.append([(-w,.95+y,z),(-w*.88,.2+y,z),(0,-.15+y*2,z),(w*.88,.2+y,z),(w,.95+y,z)])
    m.loft(P,(1,1,1),3,1,False);P=np.array(P);m.quad(P[0][0],P[0][4],P[0][3],P[0][1],(1,1,1),3,1);m.loft([[(q[0][0]*.95,.62,q[0][2]),(q[4][0]*.95,.62,q[0][2])] for q in P],(.75,.57,.38),5,0,False)
    for sg in(-1,1):
        for z in(-3.6,-1.2,1.2):m.tube((sg*1.18,.8,z),(sg*1.18,2.35,z),.035,(.92,.92,.92),3,0,6)
        m.box((sg*.85,.95,-1.2),(.5,.1,4.6),(.72,.5,.3),5)
        for k in range(1,9):m.tube(P[k-1][0 if sg<0 else 4],P[k][0 if sg<0 else 4],.05,(1,1,1),3,2,5)
    m.box((0,2.4,-1.2),(2.8,.09,5.4),(1,1,1),3,2);m.box((0,2.47,-1.2),(2.2,.03,4.6),(1,1,1),14);return m
# ------------------------------------------------ signs
SG={}
def sign(m,name,c,w,h,yaw=0,back=False,mat=9):
    u0,v0,u1,v1=SG.get(name,(0,0,1,1));R=Rm(yaw);c=np.array(c,float);f=lambda x,y:c+R@np.array([x*w/2,y*h/2,0]);m.quad(f(-1,-1),f(1,-1),f(1,1),f(-1,1),(1,1,1),mat,0,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)])
    if back:
        R=Rm(yaw+math.pi);c=c-2*(Rm(yaw)@np.array([0,0,.07]));m.quad(f(-1,-1),f(1,-1),f(1,1),f(-1,1),(1,1,1),mat,0,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)])
    return m
# ------------------------------------------------ buildings (front = +z, base y=0)
WH=(.97,.96,.93)
def hotel(bays=7,nf=6,d=15,seed=0,rail='glass',step=0,roof='garden',name=None,bw=3.8,fh=3.25,tower=False,lod=0):
    r=np.random.default_rng(seed);m=M();y=0;g=4.4;w0=bays*bw
    if lod:
        m.box((0,g/2,0),(w0,g,d),(.5,.55,.6),2,faces='xXzZ');
        for f in range(nf):
            dd=d-(step*(f//2) if step else 0);zc=-(d-dd)/2;yy=g+f*fh
            for fc,(a,b) in(('Z',((-w0/2,zc+dd/2),(w0/2,zc+dd/2))),('z',((w0/2,zc-dd/2),(-w0/2,zc-dd/2))),('X',((w0/2,zc+dd/2),(w0/2,zc-dd/2))),('x',((-w0/2,zc-dd/2),(-w0/2,zc+dd/2)))):
                L=math.hypot(b[0]-a[0],b[1]-a[1]);m.quad((a[0],yy,a[1]),(b[0],yy,b[1]),(b[0],yy+fh,b[1]),(a[0],yy+fh,a[1]),(1,1,1),19,1,[(0,f*3.2),(L,f*3.2),(L,f*3.2+3.2),(0,f*3.2+3.2)])
            if fc:m.box((0,yy+.1,zc+dd/2+.7),(w0+.3,.25,1.4),WH,1);m.box((0,yy+.65,zc+dd/2+1.38),(w0+.3,.8,.06),(1,1,1),1,2)
        H=g+nf*fh;m.box((0,H+.3,zc),(w0,.6,dd),(1,1,1),1,1);m.box((0,H+.62,zc),(w0-1,.05,dd-1),(.42,.58,.25),18) if roof=='garden' else None;m.box((0,H+1.5,zc-dd*.2),(w0*.25,3,4),(1,1,1),1,2);return m.arr()
    # lobby
    m.box((0,g/2,-.8),(w0-1.2,g,d-1.6),(.55,.66,.72),2,faces='xXzZ');m.box((0,.15,1.5),(w0+3,.3,d+5),(.86,.82,.76),7)
    for k in range(bays+1):
        x=-w0/2+k*bw
        for z in(d/2-.35,-d/2+.35):m.box((x,g/2,z),(.45,g,.45),WH,1)
    m.box((0,g-.35,d/2+2.6),(9.5,.3,5.2),(1,1,1),1,2)
    for sg in(-1,1):m.tube((sg*4.3,0,d/2+4.8),(sg*4.3,g-.4,d/2+4.8),.16,WH,1,0,10)
    if name:sign(m,name,(0,g+.35,d/2+5.22),8.6,1.15)
    zc=0;dd=d
    for f in range(nf):
        yy=g+f*fh;dd=d-(step*(f//2) if step else 0);zc=-(d-dd)/2;zf=zc+dd/2;zb=zc-dd/2
        m.box((0,yy+.12,zc),(w0+.25,.24,dd+.25),WH,1)
        if step and f%2==0 and f>0:   # planted terrace
            m.box((0,yy+.27,zf+step/2),(w0-.6,.06,step-.4),(.45,.6,.28),18)
        # solid walls
        for z,s_ in((zf-.02,1),(zb+.02,-1)):
            m.quad((-w0/2*s_,yy,z),(w0/2*s_,yy,z),(w0/2*s_,yy+fh,z),(-w0/2*s_,yy+fh,z),(1,1,1),1,1)
        for sg in(-1,1):m.quad((sg*w0/2,yy,zf),(sg*w0/2,yy,zb),(sg*w0/2,yy+fh,zb),(sg*w0/2,yy+fh,zf),(1,1,1),1,1)
        for k in range(bays):
            x=-w0/2+(k+.5)*bw
            m.quad((x-1.35,yy+.3,zf+.03),(x+1.35,yy+.3,zf+.03),(x+1.35,yy+2.75,zf+.03),(x-1.35,yy+2.75,zf+.03),(.9,.95,1.),2);m.box((x,yy+1.5,zf+.05),(.07,2.45,.05),WH,1);m.box((x,yy+2.8,zf+.06),(2.9,.12,.12),WH,1)
            m.quad((x+.8,yy+1.1,zb-.03),(x-.8,yy+1.1,zb-.03),(x-.8,yy+2.6,zb-.03),(x+.8,yy+2.6,zb-.03),(.9,.95,1.),2);m.box((x,yy+1.03,zb-.08),(1.9,.1,.25),WH,1)
        # balcony slab, fins, rail
        bd=1.6;m.box((0,yy+.1,zf+bd/2),(w0,.2,bd),WH,1)
        for k in range(bays+1):
            x=-w0/2+k*bw;m.box((x,yy+fh/2,zf+bd/2-.1),(.14,fh,bd-.2),(1,1,1),1,2 if k%2==0 else 1)
        if rail=='glass':m.quad((-w0/2,yy+.2,zf+bd-.05),(w0/2,yy+.2,zf+bd-.05),(w0/2,yy+1.05,zf+bd-.05),(-w0/2,yy+1.05,zf+bd-.05),(.62,.80,.84),2);m.box((0,yy+1.08,zf+bd-.05),(w0,.06,.07),(.9,.9,.9),3)
        elif rail=='solid':m.box((0,yy+.62,zf+bd-.06),(w0,.85,.1),(1,1,1),1,2)
        else:
            for k in range(int(w0/.32)):m.box((-w0/2+k*.32,yy+.62,zf+bd-.06),(.045,.85,.045),(1,1,1),1,2)
            m.box((0,yy+1.06,zf+bd-.06),(w0,.07,.09),(1,1,1),1,2)
        ns=int(dd//4)
        for k in range(ns):
            z=zb+(k+.5)*dd/ns
            for sg in(-1,1):
                x=sg*(w0/2+.03);m.quad((x,yy+1.0,z+.8*sg),(x,yy+1.0,z-.8*sg),(x,yy+2.6,z-.8*sg),(x,yy+2.6,z+.8*sg),(.9,.95,1.),2);m.box((x,yy+2.68,z),(.25,.1,1.9),WH,1)
    H=g+nf*fh;m.box((0,H+.1,zc),(w0+.6,.3,dd+.6),WH,1)
    for a,b in(((0,zc+dd/2),(w0,.18)),((0,zc-dd/2),(w0,.18))):m.box((a[0],H+.7,a[1]),(b[0],1.0,b[1]),(1,1,1),1,1)
    for sg in(-1,1):m.box((sg*w0/2,H+.7,zc),(.18,1.0,dd),(1,1,1),1,1)
    m.box((-w0*.28,H+1.7,zc-dd*.22),(5,3.2,4.5),(1,1,1),1,2);m.box((-w0*.28,H+3.4,zc-dd*.22),(5.6,.2,5.1),WH,1)
    roofkit(m,w0,dd,H+.27,zc,r,roof);return m.arr()
def roofkit(m,w,d,y,zc,r,kind='garden'):
    if kind=='garden':
        m.box((w*.10,y+.05,zc+d*.05),(w*.72,.1,d*.74),(.46,.62,.28),18)
        for k in range(int(w*1.3)):m.add(shrub(k%5,(1,6,7,9,2)[k%5],.6,.65,14),-w/2+1+r.uniform(.12,.96)*(w-2),y+.1,zc+(r.choice([-1,1])*r.uniform(.24,.42))*d)
        for k in range(3):m.add(broad(k+40,(1,3,2)[k],3.2,1.3,.5,sz=.9,lod=1),-w*.12+k*w*.22,y,zc+d*.18)
        x0=w*.26
        for a in(-1.7,1.7):
            for b in(-1.4,1.4):m.box((x0+a,y+1.2,zc+b),(.14,2.4,.14),(.62,.42,.26),5)
        for k in range(8):m.box((x0-1.9+k*.54,y+2.45,zc),(.1,.12,3.5),(.72,.50,.30),5)
        m.box((x0,y+.45,zc),(1.6,.08,.8),(.7,.5,.32),5)
    for k in range(4 if kind=='garden' else 10):
        m.box((-w*.44+(k%5)*2.1,y+.85,zc+(-d*.30 if kind=='garden' else -d*.25+4*(k//5))),(1.9,.05,1.3),(1,1,1),14,R=Rm(0,.42))
    m.tube((-w*.40,y,zc+d*.1),(-w*.40,y+1.5,zc+d*.1),.75,(.12,.35,.62),1,0,14,cap=True)
def house(w=11,d=10,nf=3,seed=0,shop=True,old=False,lod=0):
    r=np.random.default_rng(seed);m=M();H=nf*3.1+.4
    if lod:
        for (a,b) in(((-w/2,d/2),(w/2,d/2)),((w/2,-d/2),(-w/2,-d/2)),((w/2,d/2),(w/2,-d/2)),((-w/2,-d/2),(-w/2,d/2))):
            L=math.hypot(b[0]-a[0],b[1]-a[1]);m.quad((a[0],0,a[1]),(b[0],0,b[1]),(b[0],H,b[1]),(a[0],H,a[1]),(1,1,1),19,1,[(0,0),(L,0),(L,H),(0,H)])
        m.box((0,H,0),(w+.3,.2,d+.3),(.8,.78,.74),1);m.box((w*.25,H+1.2,0),(3,2.4,3),(1,1,1),1,2);return m.arr()
    W=22 if old else 1;m.box((0,H/2,0),(w,H,d),(1,1,1),W,1)
    for f in range(nf):
        y=f*3.1+.4;m.box((0,y,0),(w+.3,.22,d+.3),(.92,.9,.86) if not old else (.66,.62,.56),W)
        n=int(w//3)
        for k in range(n):
            x=-w/2+(k+.5)*w/n
            if f==0 and shop:
                m.box((x,1.7,d/2+.02),(w/n-.5,2.5,.06),(.30,.33,.36) if r.random()<.6 else(.75,.55,.35),2 if not old else 13);m.box((x,3.2,d/2+.6),(w/n-.15,.08,1.5),[(.85,.22,.18),(.15,.45,.70),(.95,.70,.15),(.12,.55,.32)][r.integers(4)],1,R=Rm(0,.28))
            else:
                for z,sg in((d/2+.03,1),(-d/2-.03,-1)):m.quad((x-.75*sg,y+1.0,z),(x+.75*sg,y+1.0,z),(x+.75*sg,y+2.4,z),(x-.75*sg,y+2.4,z),(.85,.92,1.) if not old else (.45,.46,.45),2);m.box((x,y+2.5,z+sg*.2),(1.9,.08,.5),(.92,.9,.86) if not old else(.6,.57,.52),W)
        if f>0:
            m.box((0,y+.05,d/2+.65),(w*.62,.16,1.3),(.92,.9,.86) if not old else(.62,.58,.53),W);
            for k in range(int(w*.62/.35)):m.box((-w*.31+k*.35,y+.55,d/2+1.25),(.04,.9,.04),(1,1,1),1,2)
            m.box((0,y+1.02,d/2+1.25),(w*.62,.06,.08),(1,1,1),1,2)
        for sg in(-1,1):
            for z in(-d*.25,d*.25):x=sg*(w/2+.03);m.quad((x,y+1.0,z+.7*sg),(x,y+1.0,z-.7*sg),(x,y+2.4,z-.7*sg),(x,y+2.4,z+.7*sg),(.85,.92,1.) if not old else(.45,.46,.45),2)
    for a in((0,d/2,w,.15),(0,-d/2,w,.15),(w/2,0,.15,d),(-w/2,0,.15,d)):m.box((a[0],H+.45,a[1]),(a[2],.9,a[3]),(1,1,1),W,1)
    m.box((w*.25,H+1.3,-d*.2),(3,2.6,3),(1,1,1),W,1)
    if old:
        for k in range(6):m.tube((-w/2+.4+(k%3)*w/2.4,H,(-1)**k*(d/2-.4)),(-w/2+.4+(k%3)*w/2.4,H+1.6,(-1)**k*(d/2-.4)),.03,(.45,.25,.15),1,0,4)
        m.tube((-w*.25,H,0),(-w*.25,H+1.4,0),.6,(.10,.10,.11),1,0,10,cap=True)
        for k in range(3):b=r.integers(5);m.box((r.uniform(-.3,.3)*w,r.uniform(3.6,H-1),d/2+.3+r.uniform(0,.9)),(r.uniform(2,4.5),r.uniform(1,2),.1),[(.8,.15,.12),(.12,.3,.6),(.9,.7,.1),(.1,.45,.25),(.85,.85,.85)][b],1)
    else:
        m.tube((-w*.25,H,0),(-w*.25,H+1.4,0),.6,(.12,.35,.62),1,0,10,cap=True)
        for k in range(4):m.box((-w*.1+(k%2)*2.0,H+.9,d*.2-(k//2)*1.6),(1.8,.05,1.2),(1,1,1),14,R=Rm(0,.4))
        for k in range(8):m.add(shrub(k%5,(1,6,7,9,2)[k%5],.5,.55,10),r.uniform(-.42,.42)*w,H,d*.38*r.choice([-1,1]))
    return m.arr()
def gable(m,w,d,y,h,ov=.8,col=(1,1,1),mat=6,th=.22):
    for sg in(-1,1):
        a=np.array([-w/2-ov,y-ov*h/(d/2),sg*(d/2+ov)]);b=np.array([w/2+ov,a[1],a[2]]);c=np.array([w/2+ov,y+h,0]);e=np.array([-w/2-ov,y+h,0]);up=np.array([0,th,0])
        m.quad(a+up,b+up,c+up,e+up,col,mat);m.quad(a,b,c,e,np.array(col)*.6,mat);m.quad(a,b,b+up,a+up,np.array(col)*.8,mat)
        for x in(-w/2-ov,w/2+ov):m.quad((x,a[1],a[2]),(x,y+h,0),(x,y+h+th,0),(x,a[1]+th,a[2]),np.array(col)*.8,mat)
    for x in(-w/2,w/2):m.raw([(x,y,-d/2),(x,y,d/2),(x,y+h,0)],(np.sign(x),0,0),[(0,0),(d,0),(d/2,h)],(.80,.62,.42),5)
def cottage(seed=0,v=0):   # wood + bamboo eco cottage on stilts
    m=M();w,d,p=7.2,6.,1.1;wd=(.78,.58,.38);bm=(.86,.70,.42)
    for x in(-3.4,0,3.4):
        for z in(-2.8,0,2.8,4.6):m.tube((x,0,z),(x,p,z),.13,(.5,.36,.24),5,0,8)
    m.box((0,p+.08,.9),(7.8,.16,8.6),(.82,.60,.40),5)
    m.box((0,p+1.6,-.2),(w,2.9,d-.8),bm if v else wd,6 if v else 5)
    for x in(-3.6,-1.2,1.2,3.6):
        for z in(2.55,-2.95):m.tube((x,p,z),(x,p+3.05,z),.10,bm,5,0,8)
    for y in(p+.25,p+3.0):m.tube((-3.7,y,2.58),(3.7,y,2.58),.08,bm,5,0,6)
    m.box((0,p+1.25,2.53),(1.3,2.2,.08),(.50,.32,.2),5)
    for x in(-2.4,2.4):m.box((x,p+1.6,2.55),(1.5,1.3,.06),(.9,.95,1.),2);m.box((x,p+1.6,2.60),(.06,1.3,.04),wd,5);m.box((x,p+2.3,2.62),(1.7,.1,.1),wd,5);m.box((x,p+.9,2.62),(1.7,.1,.1),wd,5)
    for sg in(-1,1):m.box((sg*3.63,p+1.6,-.2),(.05,1.2,1.6),(.9,.95,1.),2)
    for x in np.arange(-3.7,3.75,.74):
        if abs(x)>.9:m.tube((x,p+.1,5.05),(x,p+1.0,5.05),.045,bm,5,0,6)
    for sg in(-1,1):m.tube((sg*.9,p+1.0,5.05),(sg*3.75,p+1.0,5.05),.05,bm,5,0,6);m.tube((sg*.9,p+.55,5.05),(sg*3.75,p+.55,5.05),.035,bm,5,0,6);m.tube((sg*3.7,p,4.95),(sg*3.7,p+2.65,4.95),.09,bm,5,0,8);m.tube((sg*3.75,p+1.0,5.05),(sg*3.75,p+1.0,2.6),.05,bm,5,0,6)
    for k in range(4):m.box((0,p-.14-k*.27,5.45+k*.3),(1.8,.08,.34),(.75,.55,.36),5)
    gable(m,7.4,8.0,p+3.0,2.5,.9,(1.0,.94,.82),6);a=m.a;m.a=[];z=M();z.a=a;m.add(z)
    for sg in(-1,1):m.box((sg*2.2,p+.55,3.8),(.7,.1,1.5),(.9,.85,.75),1,R=Rm(0,-.25));m.ball((sg*1.0,p+2.5,2.8),.13,(1,.85,.55),15,0,8)
    for k in range(6):m.add(shrub(k,(6,7,9,1)[k%4],.6,.6,26),-3.8+k*1.5+(.9 if k==3 else 0),0,5.7)
    return m.arr()
# ------------------------------------------------ street and beach props
def lamp_solar(arm=2):
    m=M();m.tube((0,0,0),(0,8.2,0),.09,(.93,.94,.95),3,0,10,.06);m.tube((0,0,0),(0,.5,0),.16,(.35,.4,.45),1,0,10)
    for sg in((-1,1) if arm==2 else(1,)):m.tube((0,7.5,0),(sg*1.7,8.0,0),.045,(.93,.94,.95),3,0,6);m.box((sg*1.95,8.0,0),(.95,.09,.32),(.90,.91,.93),3);m.box((sg*1.95,7.94,0),(.75,.03,.24),(1,.95,.8),15)
    m.box((0,8.75,0),(1.5,.06,1.05),(1,1,1),14,R=Rm(0,.42));m.tube((0,8.2,0),(0,8.7,0),.05,(.9,.9,.9),3,0,6);return m
def lamp_prom():
    m=M();m.tube((0,0,0),(0,4.0,0),.06,(.20,.24,.27),3,0,8);m.lathe([(.16,0),(.13,.3),(.07,.5)],(.20,.24,.27),3,0,10);m.lathe([(.05,3.95),(.22,4.05),(.24,4.45),(.05,4.5)],(1,.92,.75),15,0,12);m.lathe([(.32,4.48),(.05,4.62)],(.20,.24,.27),3,0,12);return m
def bench():
    m=M()
    for sg in(-1,1):m.box((sg*.8,.22,0),(.08,.44,.5),(.25,.28,.3),3);m.box((sg*.8,.7,-.26),(.07,.6,.07),(.25,.28,.3),3,R=Rm(0,-.15))
    for k in range(4):m.box((0,.46,-.18+k*.13),(2.0,.05,.11),(.86,.60,.38),5)
    for k in range(3):m.box((0,.66+k*.16,-.26-k*.025),(2.0,.12,.04),(.86,.60,.38),5)
    return m
def umbrella():
    m=M();m.tube((0,0,0),(0,2.55,0),.03,(.95,.93,.9),3,0,6);n=8;R=1.45
    for k in range(n):
        a,b=k/n*6.2832,(k+1)/n*6.2832;p=lambda t,r,y:np.array([r*math.cos(t),y,r*math.sin(t)]);sl=1 if k%2 else 2
        for (r0,y0,r1,y1) in((0,2.62,.8,2.42),(.8,2.42,R,2.08)):
            q=[p(a,r0,y0),p(b,r0,y0),p(b,r1,y1),p(a,r1,y1)];mid=(a+b)/2;m.quad(*q,(1,1,1),1,sl,n=norm(np.array([math.cos(mid)*.45,1,math.sin(mid)*.45])))
        m.quad(p(a,R,2.08),p(b,R,2.08),p(b,R*1.01,1.93),p(a,R*1.01,1.93),(1,1,1),1,sl)
    return m
def lounger():
    m=M()
    for sg in(-1,1):m.box((sg*.32,.30,.25),(.05,.05,1.5),(.75,.55,.36),5);m.box((sg*.32,.15,.9),(.05,.3,.05),(.75,.55,.36),5);m.box((sg*.32,.15,-.4),(.05,.3,.05),(.75,.55,.36),5)
    m.box((0,.36,.3),(.66,.08,1.45),(1,1,1),1,1);m.box((0,.62,-.68),(.66,.08,.85),(1,1,1),1,1,R=Rm(0,.75));m.box((0,.83,-.86),(.42,.1,.22),(1,1,1),1,2,R=Rm(0,.75));return m
def bin3():
    m=M()
    for k,c in enumerate(((.10,.55,.25),(.12,.38,.75),(.92,.72,.12))):m.box(((k-1)*.62,.55,0),(.52,.95,.5),c,3);m.box(((k-1)*.62,1.07,0),(.56,.1,.54),(.15,.17,.18),3)
    return m
def traffic():
    m=M();m.tube((0,0,0),(0,6.2,0),.10,(.25,.28,.3),3,0,10);m.tube((0,5.9,0),(-5.2,6.2,0),.07,(.25,.28,.3),3,0,8)
    for x,y in((-2.6,5.75),(-4.8,5.9),(.0,3.2)):
        m.box((x,y,.15),(.42,1.15,.28),(.08,.09,.10),3)
    m.box((-.9,6.3,.1),(.25,.2,.4),(.9,.9,.9),3);m.box((0,4.4,.15),(.7,.5,.1),(.02,.03,.05),1);return m
def tl_lamp():m=M();m.tube((0,0,0),(0,0,.06),.14,(1,1,1),8,1,12,cap=True);return m
def geobag():
    m=M();r=np.random.default_rng(1);X=np.linspace(-1,1,7);Y=np.linspace(0,2*np.pi,11)
    S=[[(x*1.0,(.30*(1-abs(x)**4*.75))*math.sin(a)*(1+.05*r.normal())+.26,(.52*(1-abs(x)**5*.55))*math.cos(a)) for a in Y[:-1]] for x in X];m.loft(S,(.80,.77,.68),10,1);return m
def pole_old():
    m=M();m.tube((0,0,0),(0,8.6,0),.15,(.55,.53,.50),1,0,8,.10);m.box((0,8.0,0),(2.2,.12,.12),(.42,.32,.24),1);m.box((0,7.2,0),(1.7,.1,.1),(.42,.32,.24),1)
    for x in(-1,-.4,.4,1):m.tube((x,8.05,0),(x,8.28,0),.05,(.75,.72,.68),1,0,6)
    m.box((.35,6.3,.1),(.7,.9,.6),(.42,.45,.47),1);return m
def sag(m,a,b,s,r=.018,col=(.04,.04,.045),n=9):
    a,b=np.array(a,float),np.array(b,float);P=[a+(b-a)*t-np.array([0,4*s*t*(1-t),0]) for t in np.linspace(0,1,n)]
    for p,q in zip(P,P[1:]):m.tube(p,q,r,col,1,0,3)
def fence_wire():pass
def railing(L=4.,col=(.95,.96,.97)):
    m=M();m.tube((-L/2,0,0),(-L/2,1.08,0),.045,col,3,0,8);
    for y in(.35,.7):m.tube((-L/2,y,0),(L/2,y,0),.012,col,3,0,4)
    m.box((0,1.1,0),(L,.07,.13),(.80,.56,.35),5);return m
def seawall(L=8.):   # stepped eco sea wall from promenade level y=4 (z=0) down to y=1.5 (z=13)
    m=M();n=6
    for k in range(n):
        y=4-k*.42;z=k*2.0
        m.box((0,y-1.0,z+1.0),(L,2.0,2.0),(.95,.90,.82) if k%2==0 else (.88,.80,.70),7)
        if k in(1,3):m.box((0,y+.06,z+.42),(L-.1,.12,.8),(.86,.60,.38),5)
    return m
def planter(layer=1):
    m=M();m.box((0,.3,0),(3.,.6,1.1),(.92,.90,.86),1);m.box((0,.62,0),(2.8,.04,.9),(.35,.25,.18),10);m.add(shrub(1,layer,.6,.6,30),-.85,.6,0);m.add(shrub(2,1,.6,.7,30),0,.6,0);m.add(shrub(3,layer,.6,.6,30),.85,.6,0);return m
def kiosk(name,col=(.10,.55,.65),w=5.,d=4.,roof='flat'):
    m=M();m.box((0,.12,0),(w+1,.24,d+1.6),(.88,.84,.78),7);m.box((0,1.75,-.4),(w,3.1,d-.8),(1,1,1),1,1);m.box((0,1.0,d/2-.35),(w-.4,1.0,.25),(.84,.60,.38),5);m.box((0,1.55,d/2-.35),(w-.2,.08,.6),(.97,.96,.93),1);m.box((0,2.15,d/2-.78),(w-.6,1.3,.05),(.9,.95,1),2)
    for sg in(-1,1):m.box((sg*(w/2-.1),1.75,d/2-.2),(.18,3.1,.18),(.84,.60,.38),5);m.box((sg*(w/2+.03),1.9,-.4),(.06,1.2,1.4),(.9,.95,1),2)
    if roof=='flat':m.box((0,3.4,.2),(w+1.0,.22,d+1.0),(1,1,1),1,2);m.box((0,3.56,-.3),(w*.8,.06,d*.6),(1,1,1),14)
    else:gable(m,w,d,3.2,1.5,.7,(1,.94,.82),6)
    if name:m.box((0,3.75,d/2+.65),(w*.98,.78,.1),(.95,.95,.95),1);sign(m,name,(0,3.75,d/2+.71),w*.95,.72)
    return m
def lifetower():
    m=M();w=(.95,.94,.90)
    for x in(-1.2,1.2):
        for z in(-1.2,1.2):m.tube((x*1.35,0,z*1.35),(x,3.0,z),.09,w,5,0,8)
    for z in(-1.4,1.4):m.tube((-1.5,.6,z),(1.3,2.7,z),.05,w,5,0,6)
    m.box((0,3.05,.3),(3.6,.14,4.2),(.86,.62,.40),5);m.box((0,4.2,-.5),(2.7,2.2,2.2),(1,1,1),5,1);m.box((0,4.4,.62),(2.0,1.0,.05),(.9,.95,1),2)
    for sg in(-1,1):m.box((sg*1.37,4.4,-.5),(.05,1.0,1.3),(.9,.95,1),2);m.tube((sg*1.75,3.1,2.35),(sg*1.75,4.0,2.35),.04,w,3,0,6);m.box((sg*1.75,4.02,.6),(.08,.07,3.6),(.86,.62,.40),5)
    m.box((0,4.02,2.35),(3.55,.07,.08),(.86,.62,.40),5);m.box((0,3.55,2.35),(3.55,.05,.05),w,3);gable(m,3.2,3.4,5.3,.9,.5,(1,1,1),13);z=m.a[-1]
    m.box((0,5.12,1.25),(2.5,.5,.06),(.85,.10,.08),1);sign(m,'life',(0,5.12,1.29),2.4,.46);m.tube((0,6.1,0),(0,8.4,0),.035,w,3,0,6)
    for k in range(8):
        y=.3+k*.36;m.box((2.35-.12*k,y,0),(.08,.06,.9),(.86,.62,.40),5)
    for sg in(-1,1):m.tube((2.5,0,sg*.45),(1.6,3.1,sg*.45),.045,w,5,0,6)
    m.ball((1.2,3.7,2.5),.01,w);m.lathe([(.30,-.06),(.40,0),(.30,.06),(.2,0),(.30,-.06)],(.95,.35,.1),1,0,14,(-1.0,3.6,2.45));return m
def flag(col=(.85,.1,.08)):m=M();m.quad((0,0,0),(1.3,0,.1),(1.3,.8,.15),(0,.8,0),col,1);return m
def watchtower(H=15.):
    m=M();w=(.80,.58,.38);s=2.6
    for x in(-1,1):
        for z in(-1,1):m.tube((x*s*1.25,0,z*s*1.25),(x*s,H,z*s),.20,w,5,0,8)
    n=4
    for k in range(n):
        y0,y1=k*H/n,(k+1)*H/n;f=lambda y:s*(1.25-.25*y/H)
        for a,b in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
            m.tube((a[0]*f(y0),y0,a[1]*f(y0)),(b[0]*f(y1),y1,b[1]*f(y1)),.06,(.92,.90,.86),3,0,6);m.tube((b[0]*f(y0),y0,b[1]*f(y0)),(a[0]*f(y1),y1,a[1]*f(y1)),.06,(.92,.90,.86),3,0,6);m.tube((a[0]*f(y1),y1,a[1]*f(y1)),(b[0]*f(y1),y1,b[1]*f(y1)),.09,w,5,0,6)
    for k in range(int(H/.3)):   # winding stair
        t=k/(H/.3);a=t*6.2832*2.5;m.box((1.55*math.cos(a),t*H,1.55*math.sin(a)),(1.5,.07,.42),(.86,.62,.42),5,R=Rm(-a))
    m.tube((0,0,0),(0,H,0),.16,(.92,.90,.86),3,0,10)
    m.box((0,H+.1,0),(8.6,.25,8.6),(.86,.62,.42),5)
    for q in range(4):
        R=Rm(q*math.pi/2)
        for k in range(12):p=R@np.array([-4.2+k*.76,0,4.2]);m.tube(p+(0,H+.2,0),p+(0,H+1.25,0),.035,(.95,.95,.94),3,0,5)
        a=R@np.array([-4.2,0,4.2]);b=R@np.array([4.2,0,4.2]);m.tube(a+(0,H+1.28,0),b+(0,H+1.28,0),.06,w,5,0,6);m.tube(a*.86+(0,H,0),a*.86+(0,H+3.2,0),.11,w,5,0,8)
    m.lathe([(6.2,H+3.0),(3.0,H+4.4),(.1,H+6.0)],(1,.94,.82),6,0,8);m.lathe([(6.2,H+3.0),(.1,H+5.6)],(.6,.45,.3),5,0,8);return m
def viewdeck():   # sunrise/sunset viewpoint deck with sail roof
    m=M();m.lathe([(0,1.6),(11,1.6),(11,1.3),(9.8,1.2),(9.8,-1)],(.90,.86,.80),7,0,36)
    m.lathe([(0,1.66),(9.8,1.66)],(.86,.62,.42),5,0,36)
    for k in range(48):
        a=k/48*6.2832
        if 4.3<a<5.1:continue
        m.tube((10.6*math.cos(a),1.6,10.6*math.sin(a)),(10.6*math.cos(a),2.7,10.6*math.sin(a)),.04,(.95,.95,.95),3,0,6);b=(k+1)/48*6.2832
        for y,r in((2.7,.06),(2.2,.02)):m.tube((10.6*math.cos(a),y,10.6*math.sin(a)),(10.6*math.cos(b),y,10.6*math.sin(b)),r,(.86,.62,.42) if y>2.5 else(.95,.95,.95),5 if y>2.5 else 3,0,6)
    for k in range(5):m.box((0,1.5-k*.3,-11.3-k*.4),(4,.3,.42),(.90,.86,.80),7)
    P=[np.array([7*math.cos(a),5.2+(1.7 if k%2 else 0),7*math.sin(a)]) for k,a in enumerate(np.arange(6)/6*6.2832+.3)];c=np.array([0,5.7,0]);
    for k in range(6):
        a,b=P[k],P[(k+1)%6];n=10
        for i in range(5):
            t0,t1=max(i/5,.03),(i+1)/5;f=lambda p,t:c+(p-c)*t+np.array([0,-.5*math.sin(t*3.14),0]);m.quad(f(a,t0),f(b,t0),f(b,t1),f(a,t1),(1,1,1),1,1 if k%2 else 2)
        m.tube((P[k][0]*1.05,1.6,P[k][2]*1.05),P[k],.08,(.95,.95,.95),3,0,8)
    for k in range(6):a=k/6*6.2832+.8;m.add(bench(),4.6*math.cos(a),1.66,4.6*math.sin(a),-a+math.pi/2)
    return m
def gatearch(name):
    m=M()
    for sg in(-1,1):
        P=[(sg*22.5,0),(sg*21.6,4.5),(sg*20.2,8.2)];m.box((sg*22,1.0,0),(4.4,2.0,4.),(.90,.86,.80),7);
        m.loft([[(sg*23.6,1.9,-1.4),(sg*20.8,1.9,-1.4),(sg*20.8,1.9,1.4),(sg*23.6,1.9,1.4)],[(sg*22.8,7,-1),(sg*20.4,7,-1),(sg*20.4,7,1),(sg*22.8,7,1)],[(sg*20.8,11,-.8),(sg*18,10.6,-.8),(sg*18,10.6,.8),(sg*20.8,11,.8)]],(.96,.95,.92),1)
    N=28;pt=lambda t,o:np.array([-20.0+40*t,9.6+5.2*math.sin(math.pi*t)+o+.9*math.sin(t*6.2832*2),0])
    for k in range(N):
        a,b=pt(k/N,0),pt((k+1)/N,0);h=np.array([0,1.5,0]);z=np.array([0,0,.75])
        for zz in(z,-z):m.quad(a+zz,b+zz,b+h+zz,a+h+zz,(.05,.45,.68),3);
        m.quad(a+h+z,b+h+z,b+h-z,a+h-z,(.95,.95,.95),1);m.quad(a+z,b+z,b-z,a-z,(.95,.95,.95),1);m.tube(a+h+z,b+h+z,.09,(.95,.78,.25),16,0,6)
    m.box((0,11.2,0),(19,3.3,1.0),(.04,.36,.42),1);sign(m,name,(0,11.2,.53),18.4,3.0,0);sign(m,name,(0,11.2,-.53),18.4,3.0,math.pi)
    for x in(-9,9):m.tube((x,12.6,0),(x,14.3,0),.1,(.95,.95,.95),3,0,6)
    return m
def parking(nf=5):   # open multi-level car park with ramp and green wall
    m=M();w,d,h=58,34,3.3
    for f in range(nf+1):
        m.box((0,f*h+.15,0),(w,.35,d),(.90,.89,.86),1)
        if f:
            for z in(d/2,-d/2):m.box((0,f*h+.75,z),(w,.85,.14),[(.10,.60,.62),(.96,.72,.16),(.93,.40,.24),(.20,.58,.35),(.18,.45,.78)][f%5],3)
            for x in(-w/2,w/2):m.box((x,f*h+.75,0),(.14,.85,d),(.95,.95,.93),1)
        if f<nf:
            for x in np.linspace(-w/2+1,w/2-1,9):
                for z in(-d/2+1,0,d/2-1):m.box((x,f*h+h/2,z),(.5,h,.5),(.95,.94,.90),1)
            for k in range(-9,10):m.box((k*2.9,f*h+.35,d/2-5.4),(.1,.02,4.8),(.98,.98,.98),1)
    m.box((w/2-5,nf*h/2+2,d/2+.4),(9,nf*h+4,.8),(.05,.40,.52),1);sign(m,'park',(w/2-5,nf*h-1.5,d/2+.85),8.4,7.);m.box((-w/2+4,nf*h/2+1.5,-d/2+3),(8,nf*h+3,6),(.9,.95,1),2)
    for k in range(80):m.add(shrub(k%6,(1,2,1,6)[k%4],1.1,1.,14),-w/2-.2,1+(k%16)*1.02,-d/2+3+(k//16)*3.+R0.uniform(-1,1))
    for i in range(6):
        for j in range(3):m.box((-22+i*7,nf*h+3.,-8+j*7.5),(6.4,.1,6.4),(1,1,1),14,R=Rm(0,.14));m.tube((-22+i*7,nf*h,-8+j*7.5),(-22+i*7,nf*h+3,-8+j*7.5),.1,(.9,.9,.9),3,0,6)
    return m
def shelter(name,w=9.):
    m=M();m.box((0,.1,0),(w+1.5,.2,3.6),(.9,.86,.8),7)
    for x in np.linspace(-w/2,w/2,4):m.tube((x,.2,-1.1),(x,2.9,-1.1),.07,(.93,.94,.95),3,0,8);m.tube((x,2.7,-1.1),(x,3.05,1.2),.05,(.93,.94,.95),3,0,6)
    m.box((0,3.05,.1),(w+1.2,.12,3.4),(1,1,1),3,1);m.box((0,3.16,.1),(w,.03,2.6),(1,1,1),14);m.box((0,1.6,-1.15),(w-.2,1.8,.05),(.7,.86,.9),2)
    for x in(-w*.27,w*.27):m.add(bench(),x,.2,-.6)
    m.box((0,3.6,1.6),(w*.8,.85,.1),(.9,.9,.9),1);sign(m,name,(0,3.6,1.67),w*.78,.8);return m
def display():   # digital information display
    m=M();m.box((0,.3,0),(8.6,.6,1.6),(.90,.86,.80),7)
    for sg in(-1,1):m.box((sg*3.6,1.4,0),(.5,2.2,.5),(.90,.91,.93),3)
    m.box((0,4.6,0),(8.6,5.1,.55),(.09,.10,.12),3);m.quad((-4.1,2.25,.29),(4.1,2.25,.29),(4.1,6.95,.29),(-4.1,6.95,.29),(1,1,1),17,0,[(0,1),(1,1),(1,0),(0,0)]);m.quad((4.1,2.25,-.29),(-4.1,2.25,-.29),(-4.1,6.95,-.29),(4.1,6.95,-.29),(1,1,1),17,0,[(0,1),(1,1),(1,0),(0,0)]);m.box((0,7.4,0),(8.6,.08,1.8),(1,1,1),14,R=Rm(0,.2));return m
def fountain():
    m=M();m.lathe([(12.5,0),(12.5,.75),(11.8,.75),(11.8,.3)],(.93,.90,.85),7,0,48);m.lathe([(11.8,.52),(4.4,.52)],(1,1,1),12,0,40);m.lathe([(4.6,.2),(4.6,1.5),(4.1,1.6),(0,1.6)],(.93,.90,.85),1,0,32);m.lathe([(4.3,1.62),(2.0,1.62)],(1,1,1),12,0,32)
    m.lathe([(2.3,1.5),(2.1,2.4),(1.5,3.0),(1.65,3.3),(0,3.4)],(.95,.93,.90),1,0,24);return m
def wavebase():   # sculpted wave under the maiden statue
    m=M()
    for q in range(9):
        a0=q/9*6.2832;P=[]
        for k in range(9):
            t=k/8;r=1.35-.35*t+.75*math.sin(t*2.6)*t;y=t*1.7;an=a0+t*.9;P.append((r*math.cos(an),y,r*math.sin(an)))
        for a,b,k in zip(P,P[1:],range(8)):m.tube(a,b,.26*(1-k/9)+.05,(.35,.78,.86) if q%3 else (.92,.96,.97),3,0,8,.26*(1-(k+1)/9)+.05)
    return m
def temple():   # Rakhine style buddhist temple with tiered gilded roofs
    m=M();W=(.97,.93,.86);G=(.98,.76,.22);Rr=(.72,.16,.12)
    m.box((0,.6,0),(24,1.2,20),(.90,.84,.76),7);m.box((0,1.5,0),(20,.7,16),(.95,.90,.83),1)
    for k in range(5):m.box((0,1.05-k*.25,10.4+k*.4),(6,.25,.45),(.92,.86,.78),7)
    m.box((0,4.2,0),(14,4.8,11),W,1)
    for x in(-8.6,-5.2,-1.9,1.9,5.2,8.6):
        for z in(-6.8,6.8):m.tube((x,1.8,z),(x,6.4,z),.30,Rr,3,0,12);m.lathe([(.42,1.8),(.42,2.1),(.3,2.3)],G,16,0,12,(x,0,z));m.lathe([(.3,6.0),(.5,6.4)],G,16,0,12,(x,0,z))
    m.box((0,3.6,5.6),(2.4,3.6,.15),(.55,.28,.12),5);m.lathe([(1.5,0),(1.2,.9),(0,1.7)],G,16,0,3,(0,5.4,5.6),1,.1)
    for x in(-4.4,4.4):m.box((x,4.0,5.55),(1.6,2.2,.12),(.55,.28,.12),5);m.box((x,4.0,5.62),(1.2,1.8,.1),(1,.8,.35),2)
    def tier(y,w,d,h,ins):
        for sg in(-1,1):
            m.quad((-w/2,y,sg*d/2),(w/2,y,sg*d/2),(w/2-ins,y+h,sg*(d/2-ins)),(-w/2+ins,y+h,sg*(d/2-ins)),(.74,.20,.13),13);m.quad((sg*w/2,y,-d/2),(sg*w/2,y,d/2),(sg*(w/2-ins),y+h,d/2-ins),(sg*(w/2-ins),y+h,-d/2+ins),(.74,.20,.13),13)
            m.box((0,y,sg*d/2),(w+.2,.22,.18),G,16);m.box((sg*w/2,y,0),(.18,.22,d+.2),G,16)
            for s2 in(-1,1):m.tube((sg*w/2,y,s2*d/2),(sg*(w/2+.55),y+.95,s2*(d/2+.55)),.12,G,16,0,6,.02)
        for k in range(int(w/1.2)):m.lathe([(.18,0),(.02,.5)],G,16,0,4,(-w/2+.6+k*1.2,y+.1,d/2))
    tier(6.3,20,16,2.2,4.2);m.box((0,9.0,0),(11,1.6,7.4),W,1);tier(9.6,13.6,10,1.9,3.0);m.box((0,12.,0),(7.2,1.4,4),W,1);tier(12.5,9.2,6.2,1.7,2.1)
    m.lathe([(1.7,14.0),(1.8,14.5),(1.2,15.4),(.7,16.6),(.5,17.0),(.55,17.2),(.2,18.8),(.05,20.4)],G,16,0,16);return m
def pagoda():
    m=M();G=(.98,.76,.22);m.box((0,.7,0),(12,1.4,12),(.97,.95,.92),1);m.lathe([(5.2,1.4),(5.2,2.1),(4.6,2.1),(4.6,2.8),(4.0,2.8),(3.9,3.4),(3.4,5.2),(2.3,6.8),(1.6,7.8),(1.3,8.2),(1.35,8.5),(.95,9.6),(.6,11.),(.65,11.3),(.25,13.),(.04,15.)],G,16,0,28)
    for sx in(-1,1):
        for sz in(-1,1):m.lathe([(.9,1.4),(.8,2),(.35,3.2),(.05,4.6)],G,16,0,12,(sx*5,0,sz*5))
    return m
def stall(col=(.8,.2,.2),name=None,seed=0,kind=0):   # market / souvenir shop with goods
    r=np.random.default_rng(seed);m=M();m.box((0,.15,0),(5.4,.3,4.6),(.86,.80,.72),7);bm=(.80,.58,.36)
    for x in(-2.4,2.4):
        for z in(-1.8,1.9):m.tube((x,.3,z),(x,3.1,z),.10,bm,5,0,8)
    m.box((0,1.7,-1.85),(4.9,2.8,.12),(.86,.66,.44),5)
    for sg in(-1,1):m.box((sg*2.42,1.7,-.4),(.1,2.8,2.8),(.86,.66,.44),5)
    m.box((0,.75,1.2),(4.7,.9,.9),(.78,.54,.34),5);m.box((0,1.22,1.2),(4.9,.06,1.1),(.92,.72,.48),5)
    C=[(.93,.25,.2),(.98,.72,.15),(.15,.55,.75),(.2,.62,.35),(.75,.25,.6),(.95,.93,.88),(.98,.5,.2),(.3,.3,.7)]
    for k in range(26):
        x=-2.1+(k%13)*.35;z=1.0+(k//13)*.36;c=C[r.integers(8)];q=r.random()
        if q<.35:m.lathe([(.09,0),(.13,.12),(.05,.26),(.06,.3)],c,3,0,8,(x,1.25,z))
        elif q<.7:m.ball((x,1.36,z),.11,(.97,.88,.78) if q<.5 else c,3,0,7)
        else:m.box((x,1.35,z),(.22,.2,.2),c,1)
    for j in range(3):
        m.box((0,1.0+j*.62,-1.62),(4.6,.05,.36),(.92,.72,.48),5)
        for k in range(14):c=C[r.integers(8)];m.box((-2.15+k*.33,1.16+j*.62,-1.6),(.22,.26,.2),c,1)
    for k in range(9):c=C[r.integers(8)];x=-2.1+k*.52;m.quad((x-.2,1.95,1.92),(x+.2,1.95,1.92),(x+.2,2.75,1.92),(x-.2,2.75,1.92),c,1)
    if kind==0:gable(m,5.4,4.6,3.1,1.7,.7,col,13)
    else:
        for sg in(-1,1):m.quad((-3.3,3.0,sg*3.),(3.3,3.0,sg*3.),(2.2,4.2,sg*1.0),(-2.2,4.2,sg*1.0),col,13);m.quad((sg*3.3,3.0,-3.),(sg*3.3,3.0,3.),(sg*2.2,4.2,1.),(sg*2.2,4.2,-1.),col,13);m.box((0,3.0,sg*3.),(6.7,.14,.12),(.98,.76,.22),16)
        gable(m,3.6,1.8,4.2,1.3,.5,col,13)
    if name:m.box((0,3.05,2.75),(4.4,.62,.08),(.35,.18,.1),5);sign(m,name,(0,3.05,2.80),4.3,.58)
    for k in range(4):m.ball((-2+k*1.33,2.72,2.2),.12,(1,.8,.4),15,0,8)
    return m
def playground():
    m=M();Y,Rr,Bl,Gn=(.98,.78,.12),(.92,.22,.16),(.12,.48,.86),(.20,.68,.32)
    m.box((0,.06,0),(22,.12,13),(.90,.50,.36),1);m.lathe([(0,.13),(4,.13)],(.25,.66,.85),1,0,28,(-5.5,0,0));m.lathe([(0,.135),(3,.135)],(.98,.80,.35),1,0,28,(6.5,0,1.5))
    for x in(-1.1,1.1):
        for z in(-1.1,1.1):m.tube((x-5.5,0,z),(x-5.5,4.2,z),.09,Bl,3,0,8)
    m.box((-5.5,1.9,0),(2.4,.12,2.4),Y,3);m.lathe([(2.0,4.0),(.05,5.4)],Rr,3,0,4,(-5.5,0,0));m.box((-5.5,2.4,-1.12),(2.2,.8,.08),Gn,3)
    P=[(-4.3,1.95),(-3.5,1.7),(-2.2,.9),(-1.2,.45),(-.4,.35)]
    for a,b in zip(P,P[1:]):
        m.quad((a[0],a[1],-.42),(b[0],b[1],-.42),(b[0],b[1],.42),(a[0],a[1],.42),Y,3)
        for z in(-.42,.42):m.quad((a[0],a[1],z),(b[0],b[1],z),(b[0],b[1]+.3,z),(a[0],a[1]+.3,z),Rr,3)
    for k in range(6):m.box((-7.0-(.12*k if 0 else 0),.3+k*.3,0),(.3,.06,1.),Rr,3)
    for z in(-.5,.5):m.tube((-7.3,0,z),(-6.7,2.6,z),.05,Rr,3,0,6)
    for x in(2.,8.):
        for sg in(-1,1):m.tube((x,0,-2+sg*1.),(x,2.7,-2),.07,Rr,3,0,8)
    m.tube((2,2.7,-2),(8,2.7,-2),.08,Bl,3,0,8);m.tube((4.8,.5,4.),(8.2,.9,4.),.1,Gn,3,0,8);m.tube((6.5,0,4.),(6.5,.7,4),.16,Bl,3,0,8)
    for x in(4.8,8.2):m.box((x,.75 if x<6 else 1.0,4),(.5,.06,.4),Y,3)
    return m
def swing():
    m=M();
    for z in(-.24,.24):m.tube((z,-2.1,0),(z,0,0),.015,(.75,.75,.78),3,0,4)
    m.box((0,-2.12,0),(.6,.05,.28),(.98,.78,.12),3);return m
def jetty(L=46):
    m=M();m.box((0,1.3,L/2),(3.4,.14,L),(.86,.62,.42),5);m.box((0,1.3,L+2),(12,.14,5),(.86,.62,.42),5)
    for z in np.arange(1,L,3.):
        for sg in(-1,1):m.tube((sg*1.55,-3,z),(sg*1.55,2.4,z),.12,(.62,.45,.30),5,0,8);m.tube((sg*1.55,2.3,z),(sg*1.55,2.3,z+3.),.05,(.95,.94,.9),3,0,6);m.tube((sg*1.55,1.8,z),(sg*1.55,1.8,z+3.),.03,(.95,.94,.9),3,0,5)
    for x in(-5.8,-2.9,2.9,5.8):
        for z in(L,L+4.3):m.tube((x,-3,z),(x,2.0,z),.14,(.62,.45,.30),5,0,8)
    for sg in(-1,1):
        for k in range(3):m.add(lamp_prom(),sg*1.7,1.35,6+k*16)
    m.tube((-5.3,1.3,L-1.),(-5.3,5.,L-1.),.1,(.9,.9,.9),3,0,8);m.box((0,4.3,1.),(5.2,1.0,.12),(.05,.42,.30),1)
    for sg in(-1,1):m.tube((sg*2.2,1.,1.),(sg*2.2,4.9,1.),.12,(.80,.58,.36),5,0,8)
    sign(m,'ghat',(0,4.3,.93),5.,.92,math.pi);sign(m,'ghat',(0,4.3,1.07),5.,.92);return m
def cctv():
    m=M();m.tube((0,0,0),(0,5.6,0),.08,(.93,.94,.95),3,0,8)
    for sg in(-1,1):m.tube((0,5.4,0),(sg*.8,5.5,.1),.035,(.93,.94,.95),3,0,6);R=Rm(sg*.7,.35);c=np.array([sg*.95,5.35,.2]);m.box(c,(.22,.2,.55),(.97,.97,.97),3,R=R);q=c+R@np.array([0,0,.3]);m.tube(c+R@np.array([0,0,.27]),q,.08,(.02,.02,.03),3,0,10,cap=True);m.box(c+(0,.14,0)+R@np.array([0,0,.1]),(.28,.03,.62),(.9,.9,.92),3,R=R)
    m.ball((0,5.75,0),.17,(.05,.06,.08),3,0,12);m.box((0,3.6,.12),(.62,.62,.06),(.08,.42,.72),1);sign(m,'cam',(0,3.6,.16),.6,.6);return m
def wifi():
    m=M();m.tube((0,0,0),(0,4.4,0),.07,(.93,.94,.95),3,0,8);m.box((0,4.75,0),(1.9,1.9,.12),(.96,.97,.98),3);sign(m,'wifi',(0,4.75,.07),1.8,1.8);sign(m,'wifi',(0,4.75,-.07),1.8,1.8,math.pi);m.box((0,1.1,.12),(.5,.7,.16),(.10,.50,.72),3);return m
def swingbench():return bench()

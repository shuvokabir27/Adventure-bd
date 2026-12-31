# extra props, seated people, effects
import numpy as np,math
from world import *
from world import R as RG
def more_meshes(E):
    m=M()   # sewage treatment unit
    m.box((0,.1,0),(30,.2,17),(.84,.82,.78),7)
    for x in(-9.5,0,9.5):
        m.lathe([(4.1,.2),(4.1,1.9),(3.75,1.9),(3.75,1.3)],(.90,.90,.88),1,0,32,(x,0,1));m.lathe([(3.75,1.45),(0,1.45)],(1,1,1),12,0,32,(x,0,1));m.box((x,2.2,1),(8.6,.12,.8),(.20,.50,.66),3);m.tube((x,1.2,1),(x,2.8,1),.2,(.2,.5,.66),3,0,10)
        for sg in(-1,1):m.tube((x-4.2,2.9,1+sg*.38),(x+4.2,2.9,1+sg*.38),.03,(.95,.85,.25),3,0,5)
        for k in range(9):m.tube((x-4.2+k*1.05,2.2,1.38),(x-4.2+k*1.05,2.9,1.38),.02,(.95,.85,.25),3,0,4)
    for a,b in((-5.4,-4.1),(4.1,5.4)):m.tube((a,1.0,1),(b,1.0,1),.28,(.16,.55,.34),3,0,12)
    m.tube((-13,.7,-5),(13,.7,-5),.3,(.16,.55,.34),3,0,12);[m.tube((x,.7,-5),(x,.7,-2.6),.22,(.16,.55,.34),3,0,10) for x in(-9.5,0,9.5)]
    m.box((11,1.8,-6.2),(5.5,3.4,3),(.92,.88,.78),1);m.box((11,3.6,-6.2),(6,.2,3.5),(.2,.5,.4),1);m.box((11,1.5,-4.68),(1.2,2.2,.05),(.2,.4,.5),3)
    K.sign(m,'stp',(0,3.6,-5.6),7.6,1.45);m.box((0,3.6,-5.7),(7.8,1.6,.12),(.95,.95,.95),1);[m.tube((x,0,-5.7),(x,4.2,-5.7),.09,(.9,.9,.9),3,0,6) for x in(-3.6,3.6)]
    for k in range(24):m.add(K.shrub(k%5,(1,6,7,9)[k%4],.7,.7,18),-14+k*1.2,.2,8.)
    E.mesh('stpu',m.arr())
    m=M();m.box((0,.1,0),(17,.2,9),(.84,.82,.78),7);m.box((0,4.2,-3.2),(14,8,2.6),(.92,.84,.70),1);m.box((0,8.3,-3.0),(15,.25,3.8),(.96,.95,.92),1)   # rain harvesting
    for x in(-5,5):m.box((x,5.6,-1.88),(1.8,1.8,.05),(.9,.95,1.),2);m.box((x,2.4,-1.88),(1.8,1.8,.05),(.9,.95,1.),2)
    m.tube((-7.3,8.1,-1.1),(7.3,8.1,-1.1),.14,(.15,.45,.75),3,0,10)
    for x in(-3.1,3.1):
        m.tube((x,8.1,-1.1),(x,3.8,-1.1),.12,(.15,.45,.75),3,0,10);m.tube((x,3.85,-1.1),(x,3.85,.6),.12,(.15,.45,.75),3,0,10);m.lathe([(1.7,.2),(1.7,3.1),(1.3,3.5),(.4,3.7),(0,3.7)],(.16,.48,.76),3,0,28,(x,0,.9))
        for y in(1.,2.,2.9):m.lathe([(1.72,y),(1.78,y+.07),(1.72,y+.14)],(.12,.40,.66),3,0,28,(x,0,.9))
        m.quad((x+1.2,.6,2.32),(x+1.45,.6,2.12),(x+1.45,2.9,2.12),(x+1.2,2.9,2.32),(.75,.92,1.),12)
    K.sign(m,'rain',(0,5.3,-1.82),6.4,1.25);[m.add(K.shrub(k%5,(1,6,7,9)[k%4],.7,.7,18),-7.5+k*1.15,.2,3.9) for k in range(14)];E.mesh('rainu',m.arr())
    m=M()   # fish drying racks (shutki)
    for x in np.arange(-6,6.1,3):
        for z in(-1,1):m.tube((x,0,z),(x,2.2,z*.6),.05,(.72,.55,.34),5,0,6)
    for y in(1.0,1.6,2.15):
        for z in(-.8,.8):
            m.tube((-6.4,y,z*(1-.2*y/2)),(6.4,y,z*(1-.2*y/2)),.04,(.72,.55,.34),5,0,5)
            for k in range(42):x=-6.2+k*.3;m.quad((x-.05,y-.42,z*(1-.2*y/2)+.03),(x+.05,y-.42,z*(1-.2*y/2)+.03),(x+.07,y,z*(1-.2*y/2)),(x-.07,y,z*(1-.2*y/2)),[(.80,.72,.58),(.88,.80,.62),(.68,.58,.46)][k%3],1)
    E.mesh('rack',m.arr())
    m=M();L=6.4   # e-waste collector truck
    m.a.append(K.smooth(M().loft([[(-1.05,.6,z),(-1.08,1.3,z),(-1.0,2.3 if z<2.7 else 1.45,z),(1.0,2.3 if z<2.7 else 1.45,z),(1.08,1.3,z),(1.05,.6,z)] for z in(1.35,2.6,3.05,3.15)],(1,1,1),3,1).arr(),35));m.quad((-.95,1.5,3.09),(.95,1.5,3.09),(.9,2.25,2.66),(-.9,2.25,2.66),(.5,.6,.65),2);m.box((0,1.0,3.13),(1.9,.7,.1),(1,1,1),3,1);m.box((0,1.85,-1.0),(2.2,2.3,4.4),(.12,.55,.30),3);m.box((0,1.85,-1.0),(2.24,.35,4.44),(.95,.95,.92),3);m.box((0,.6,0),(1.6,.25,6),(.08,.08,.09),1)
    for sg in(-1,1):m.quad((sg*1.09,1.45,2.6),(sg*1.09,1.45,1.6),(sg*1.02,2.2,1.6),(sg*1.02,2.2,2.5),(.5,.6,.65),2);[K.wheel(m,sg*.95,.42,z,.42,.26) for z in(2.3,-2.1)];m.box((sg*.7,1.0,3.2),(.35,.18,.05),(1,1,.95),15)
    E.mesh('gtruck',m.arr())
    m=M()   # prohibition sign (no text)
    n=96;a=np.arange(n+1)/n*TAU
    for i in range(n):m.tube((math.cos(a[i]),math.sin(a[i]),0),(math.cos(a[i+1]),math.sin(a[i+1]),0),.13,(.92,.08,.07),8,0,8)
    m.tube((-.70,.70,0),(.70,-.70,0),.12,(.92,.08,.07),8,0,8);E.mesh('noban',m.arr())
    m=M();m.tube((0,.0,0),(0,.72,0),.04,(.2,.2,.22),3,0,6);m.lathe([(.45,.72),(.45,.76),(0,.76)],(.86,.62,.42),5,0,20);m.lathe([(.05,.76),(.07,.9),(.03,.98)],(.95,.96,.97),3,0,10,(.1,0,.05))
    for sg in(-1,1):m.box((sg*.85,.42,0),(.5,.06,.5),(.92,.90,.86),1);m.box((sg*1.08,.72,0),(.06,.6,.5),(.92,.90,.86),1);[m.tube((sg*.85+a_*.22,0,b_*.22),(sg*.85+a_*.22,.42,b_*.22),.02,(.3,.3,.32),3,0,5) for a_ in(-1,1) for b_ in(-1,1)]
    E.mesh('table',m.arr())
    m=M();m.a=[E_statue_dummy()] if False else [];
def extras_modern(E):
    b=Bag();b.add('stpu',I(108,4,-596));b.add('rainu',I(72,4,-594));b.add('table',I(-46.6,34.65,-362.6,.3));b.add('planter',I(-49.2,34.6,-362.4,0,.42));b.add('gtruck',I(-22,4,-478.8+0,0,1,(.95,.95,.93))) if 0 else None
    for k in range(7):b.add('rack',I(-820-k*16+(k%2)*3,float(hgt(-820-k*16,-58)),-58+(k%3)*9-9,.1*(k%3-1)))
    b.add('fishboat',[I(-860,float(hgt(-860,-20))+.75,-20,.5,1,(.12,.42,.62),(.95,.75,.2),roll=.12),I(-905,float(hgt(-905,-16))+.75,-16,-.4,1,(.75,.2,.15),(.95,.95,.9),roll=-.1),I(-790,float(hgt(-790,-17))+.75,-17,.2,1,(.15,.5,.35),(.95,.75,.2),roll=.1)])
    return b.items()
def merge(*L):
    d={}
    for l in L:
        for n,a in l:d.setdefault(n,[]).append(a)
    return [(n,np.concatenate(v)) for n,v in d.items()]
def seated(E):
    P=People(21);r=np.random.default_rng(4)
    Z=E.LOUNGE[r.random(len(E.LOUNGE))<.5];P.put(Z[:,0],Z[:,1],Z[:,2]-.1,0.,'lie',['shirt','tee','shorts','salwar','abaya','saree'])
    x=np.arange(-624,630,16.);x=x[np.abs(x)>9];bx=np.concatenate([x+3,x-3]);bx=np.concatenate([bx-.45,bx+.45]);w=r.random(len(bx))<.55;P.put(bx[w],4.,-87.55,0.,'sit')
    P.put([x0+d for x0 in(-4.6,-1.6,1.6,4.6) for d in(-.45,.45)],4.,-257.05,math.pi,'sit');P.put([x0+d for x0 in(-4.6,1.6,4.6) for d in(-.45,.45)],4.,-253.55,math.pi,'sit')
    z=np.arange(-118,-432,-17.)+3.5
    for sx in(-1,1):zz=np.concatenate([z-.45,z+.45]);w=r.random(len(zz))<.5;P.put(np.full(w.sum(),sx*10.15),4.,zz[w],-sx*math.pi/2,'sit')
    # e-rickshaw stop
    P.put([-65,-62.3,-60.7,-58.6,-94.6,-92,-89.6],4.2,-497.6,0.,'sit');P.put(r.uniform(-100,-52,16),4.,r.uniform(-495,-492.6,16),r.uniform(-.8,.8,16),['stand','phone','stand'])
    # market shoppers
    P.put(r.uniform(-252,-196,44),4.,r.uniform(-539.8,-530,44),r.uniform(0,6.3,44),['stand','point','phone','stand'],['saree','salwar','shirt','panjabi','tee','abaya','girl','boy']);P.put(r.uniform(-198,-192.5,26),4.,r.uniform(-600,-552,26),r.uniform(0,6.3,26),['stand','point','phone'])
    P.put(r.uniform(-146,-62,46),4.,r.uniform(-124,-116.5,46),r.uniform(0,6.3,46),['stand','point','phone','stand']);P.put(r.uniform(-146,-62,24),4.,r.uniform(-107.5,-104.5,24),r.uniform(0,6.3,24),['stand','point','phone','stand'])
    # temple visitors
    P.put(r.uniform(-243,-222,14),4.,r.uniform(-563,-557,14),r.uniform(2,4.3,14),['stand','phone'],['saree','salwar','shirt','tee','girl'])
    # service desks
    for x in(178,-330):P.put([x-1.2,x+1.2],4.2,-105.3,0.,'stand',['shirt','salwar']);P.put([x-1.0,x+.2,x+1.6,x+18,x+20,x+15,x+35,x+38,x+9.8],4.,[-101.4,-100.6,-101.2,-100.8,-99.8,-101,-101,-99.9,-97.4],[math.pi,math.pi,math.pi,2.6,3.6,3.,2.8,3.4,0.],['stand','phone','point'])
    # lifeguards
    for x in(-275,-165,-58,58,165,275):y=float(hgt(x,-27));P.put([x+.7],y+3.12,-25.4,0.,'point',['shorts']);P.put([x-3.2],y,-24.5,.2,'stand',['shorts'])
    # playground kids / parents
    P.put(r.uniform(88,108,14),4.12,r.uniform(-124,-114,14),r.uniform(0,6.3,14),['cheer','stand','point','cheer'],['girl','boy']);P.put(r.uniform(86,110,8),4.,r.uniform(-111.6,-109.6,8),r.uniform(2.6,3.6,8),['stand','phone','point'],['saree','salwar','shirt','panjabi'])
    P.put([80+k*9+d for k in range(5) for d in(-.45,.45)],4.,-108.05,0.,'sit')
    # viewpoints
    for sx in(-1,1):
        c=sx*1250;a=r.uniform(.2,2.9,16);q=r.uniform(7.5,9.8,16);P.put(c+q*np.cos(a),3.66,-72+q*np.sin(a),r.uniform(-.6,.6,16)+sx*.5,['stand','phone','point','stand']);P.put(c+30+r.uniform(-3.4,3.4,9),17.8,-84+r.uniform(1,3.4,9),r.uniform(-.8,.8,9),['stand','point','phone'])
        x=c+r.uniform(-60,60,46);z=r.uniform(-50,-4,46);P.put(x,hgt(x,z),z,r.uniform(-1,1,46)+sx*.6,['stand','phone','point','stand','cheer'])
    # jetty
    for jx in(420,1160):P.put(jx+r.uniform(-1.1,1.1,10),1.27,r.uniform(-8,28,10),r.uniform(-.5,.5,10),['stand','phone','point']);P.put(jx+r.uniform(-4.8,4.8,8),1.27,r.uniform(31.5,34,8),r.uniform(-2,2,8),['stand','point','cheer'])
    # shutki workers
    x=r.uniform(-930,-800,16);z=r.uniform(-66,-42,16);P.put(x,hgt(x,z),z,r.uniform(0,6,16),['stand','point'],['lungi','shirt','saree','lungi'])
    P.put([34.55,35.45,44.55,45.45,51.4],4.,-87.55,0.,'sit');n=110;x=r.uniform(-60,60,n);z=r.uniform(-34,2,n);P.put(x,np.maximum(hgt(x,z),-.3),z,r.uniform(-1.4,1.4,n),['stand','stand','point','cheer','phone'])
    return P
def swings(t):
    o=[];p=[]
    for k,x in enumerate((93.+9.2,93.+11.2,93.+13.4)):
        a=.55*math.sin(t*2.2+k*1.3);o.append(I(x,6.82,-121,0,1,pitch=a));y=6.82-2.12*math.cos(a);z=-121-2.12*math.sin(a);p.append(I(x,y-.40,z+.05,0,1,TOPS[k],BOTS[k],pitch=a*.6,skin=.7))
    return [('swing',np.array(o)),('girl|sit',np.array(p))]
BOATM=[(395,40,1.3,.9,.15,(.94,.95,.95),(.10,.50,.62)),(462,58,-1.4,-1.0,.1,(.94,.95,.95),(.85,.40,.15)),(1190,52,1.2,1.,.1,(.94,.95,.95),(.12,.55,.34)),(-30,120,1.57,1.4,0,(.94,.95,.95),(.10,.50,.62)),(140,150,-1.57,-1.5,0,(.94,.95,.95),(.85,.40,.15)),(-820,46,1.4,1.7,.05,(.94,.95,.95),(.12,.55,.34))]
DOCK=[(410.6,30.,.0,0,0,(.94,.95,.95),(.12,.55,.34)),(429.6,30.,.0,0,0,(.94,.95,.95),(.10,.50,.62)),(1153,34,math.pi/2,0,0,(.94,.95,.95),(.85,.40,.15))]
FISH=[(-200,210,.6,.7,.2,(.12,.42,.62),(.95,.75,.2)),(90,260,-1.2,-.8,.1,(.75,.2,.15),(.95,.95,.9)),(300,190,1.0,.7,.1,(.15,.5,.35),(.95,.75,.2)),(-420,170,1.4,.9,0,(.12,.42,.62),(.95,.95,.9)),(700,210,-1.3,-.9,0,(.75,.2,.15),(.95,.75,.2)),(1330,170,-1.4,-1.2,0,(.12,.42,.62),(.95,.75,.2)),(-1300,160,1.4,1.0,0,(.75,.2,.15),(.95,.95,.9)),(-1180,240,-1.4,-1.0,0,(.15,.5,.35),(.95,.75,.2))]
def boat_people(t):
    o=[]
    for x,z,yaw,vx,vz,a,b in BOATM:
        X=x+vx*t;Y=.12*math.sin(t*1.1+x);Z=z+vz*t
        for k in range(8):
            u=-2.6+(k//2)*1.15;sg=-1 if k%2 else 1;px,pz=sg*.62,u;o.append(I(X+math.cos(yaw)*px+math.sin(yaw)*pz,Y+.55,Z-math.sin(yaw)*px+math.cos(yaw)*pz,yaw-sg*math.pi/2 if 0 else yaw+(-sg)*math.pi/2,.98,TOPS[(k*3)%14],BOTS[k%7],skin=.6))
    q=np.array(o);return [('tee|sit',q[::3]),('salwar|sit',q[1::3]),('shirt|sit',q[2::3])]
# ---------------------------------------------------------------- fx: (pos3 rgba uv2)
def quadfx(a,b,c,d,col):
    q=np.zeros((6,9),'f4');q[:,:3]=[a,b,c,a,c,d];q[:,3:7]=col;return q
def bill(P,size,col,eye,tgt):
    """soft round billboards"""
    f=np.array(tgt,float)-eye;f/=np.linalg.norm(f);s=np.cross(f,(0,1,0));s/=np.linalg.norm(s);u=np.cross(s,f);n=len(P);size=np.broadcast_to(size,n)[:,None,None];uv=np.array([(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)],'f4')
    o=np.zeros((n,6,9),'f4');o[:,:,:3]=P[:,None]+size*(uv[None,:,0:1]*s+uv[None,:,1:2]*u);o[:,:,3:7]=np.broadcast_to(col,(n,4))[:,None];o[:,:,7:]=uv;return o.reshape(-1,9)
def ribbon(P,w,col,up=None):
    P=np.asarray(P,float);o=[]
    for a,b in zip(P,P[1:]):
        d=b-a;s=np.cross(d,(0,1,0) if up is None else up);s=s/max(np.linalg.norm(s),1e-6)*w/2;o.append(quadfx(a-s,b-s,b+s,a+s,col))
    return np.concatenate(o)
_r=np.random.default_rng(2);FP=_r.random((2600,4))
def fountain_fx(t,eye,tgt,night=0.):
    o=[];c=np.array([0,4,-480.]);n=1900;q=FP[:n];life=1.55;age=((t/life+q[:,0])%1)*life;ring=(np.arange(n)%22)/22*TAU;v0=7.6;ro=np.where(np.arange(n)%3==0,4.6,9.8);dirr=np.where(np.arange(n)%3==0,1.,-1.);vh=np.where(np.arange(n)%3==0,2.3,3.1)
    r=ro+dirr*vh*age+(q[:,1]-.5)*.18*(1+age);y=.6+(v0+q[:,2]*.5)*age-4.9*age**2;w=y>.4;a=ring+(q[:,3]-.5)*.035
    P=c+np.stack([r*np.cos(a),y,r*np.sin(a)],1);col=np.ones((n,4),'f4')*(1.3,1.42,1.5,.42)
    if night:
        k=(np.arange(n)%22)//2%3;C=np.array([(.45,1.5,2.6),(2.4,.7,1.6),(2.6,1.7,.5)]);col[:,:3]=C[k];col[:,3]=.42
    return bill(P[w],(.045+.075*age/life)[w],col[w],eye,tgt)
def rain_fx(t,eye,tgt):
    n=2400;q=FP[:n];B=np.array([26.,16.,26.]);f=np.array(tgt,float)-eye;f/=np.linalg.norm(f);c=np.array(eye)+f*13
    P=np.stack([((q[:,0]*B[0]+.6*t))%B[0]-B[0]/2,((q[:,1]*B[1]-(15+4*q[:,3])*t))%B[1]-B[1]/2+2,q[:,2]*B[2]-B[2]/2],1)+c;s=np.cross(f,(0,1,0));s/=np.linalg.norm(s);dd=np.linalg.norm(P-np.array(eye),axis=1);P=P[dd>2.2];n=len(P);w=s*.0045;h=np.array([-.03,.55,0]);o=np.zeros((n,6,9),'f4');o[:,:,:3]=np.stack([P-w,P+w,P+w+h,P-w,P+w+h,P-w+h],1);o[:,:,3:7]=(.85,.9,.95,.30);return o.reshape(-1,9)
def splash_fx(t,eye,tgt,x0,x1,z0,z1,y):
    n=700;q=FP[:n];k=np.floor(t*2.6+q[:,2]*7);ph=(t*2.6+q[:,2]*7)%1;h=lambda s:np.modf(np.sin(k*12.9+np.arange(n)*78.2+s)*43758.5)[0]%1;P=np.stack([x0+(x1-x0)*h(0),np.full(n,y+.05)+.10*np.sin(ph*3.1),z0+(z1-z0)*h(3)],1);c=np.ones((n,4),'f4')*(.9,.95,1.,.0);c[:,3]=.55*(1-ph);return bill(P,.018+.022*ph,c,eye,tgt)
def glow_lamps(P,col,s,eye,tgt,a=.5):return bill(np.asarray(P,float),s,(*col,a),eye,tgt)

# More to drive: open jeep, dune buggy, pick-up, monster truck, bonneted open lorry, tipper, army 6x6, tractor, trolley, nosimon, CNG. And extras: rims, bull bar, lamp bar, rack, flag, snorkel.
# metres, front = +z, x = left (the driver sits at x -.40 where S.dl does not say otherwise); slots 1 and 2 are paint; wheels are apart
import math,numpy as np,kit as K,cabin,garage as gr,newcar as nc
from kit import M,Rm,smooth
from newcar import ss,out,G,AMB
pi=math.pi;W1=(1,1,1);BK=(.045,.045,.05);DK=(.09,.09,.10);ST=(.42,.43,.45);CH=(.80,.81,.83);RUB=(.035,.035,.038);RED=(.85,.05,.04);LMP=(1,1,.92);SEAT=(.10,.095,.09);TANL=(.42,.27,.15);WD=(.52,.36,.22)
def put(m,a,p=(0,0,0),R=None,s=(1,1,1)):
    a=(a.arr() if isinstance(a,M) else a).copy();q=a[:,:3]*np.array(s);n=a[:,3:6]/np.array(s)
    if R is not None:q=q@R.T;n=n@R.T
    a[:,:3]=q+np.array(p);a[:,3:6]=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);m.a.append(a);return m
def rbox(m,c,sz,r=.03,col=W1,mt=3,sl=0,R=None,n=3):   # a box with rounded edges
    x,y,z=(v/2 for v in sz);r=min(r,x*.98,y*.98,z*.98);A=[(sx,sy,a0) for sx,sy,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2))];S=[]
    T=np.linspace(0,pi/2,n+1);zs=[(-z+r-r*math.cos(t) if 0 else -z+r*(1-math.sin(t)),r*(1-math.cos(pi/2-t)) if 0 else r*(1-math.sin(pi/2-t) if 0 else 1-math.cos(t)) ) for t in T[::-1]]
    zs=[(-z+r*(1-math.sin(t)),r*(1-math.cos(t))) for t in T[::-1]];zs+=[(-a,b) for a,b in zs[::-1]]
    for zz,i in zs:
        rr=max(r-i,1e-4);S.append([((sx*(x-r)+rr*math.cos(a0+t)),(sy*(y-r)+rr*math.sin(a0+t)),zz) for sx,sy,a0 in A for t in T])
    q=M();q.loft(S,col,mt,sl,True)
    for L,s in((S[0],-1),(S[-1],1)):k=np.mean(L,0);q.raw([p for a,b in zip(L,L[1:]+L[:1]) for p in(k,a,b)],(0,0,s),0,col,mt,sl)
    a=out(smooth(q.arr(),50),(0,0,0));return put(m,a,c,R)
def ear(P):   # polygon -> triangles
    P=[tuple(p) for p in P];ar=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]));I=list(range(len(P)));I=I if ar>0 else I[::-1];T=[];g=0
    cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(I)>3 and g<9999:
        g+=1;ok=0
        for k in range(len(I)):
            i,j,l=I[k-1],I[k],I[(k+1)%len(I)];a,b,c=P[i],P[j],P[l]
            if cr(a,b,c)<=1e-12:continue
            if any(cr(a,b,P[q])>=-1e-12 and cr(b,c,P[q])>=-1e-12 and cr(c,a,P[q])>=-1e-12 for q in I if q not in(i,j,l)):continue
            T.append((i,j,l));I.pop(k);ok=1;break
        if not ok:break
    T.append(tuple(I[:3]));return T
def plate(m,P,x0,x1,col=W1,mt=3,sl=0,ax='x'):   # an outline (z,y) drawn out from x0 to x1
    T=ear(P);f=(lambda p,x:(x,p[1],p[0])) if ax=='x' else (lambda p,x:(p[0],p[1],x));e=np.array((1,0,0) if ax=='x' else (0,0,1),float)
    for x,s in((x0,-1 if x0<x1 else 1),(x1,1 if x0<x1 else -1)):m.raw([f(P[i],x) for t in T for i in t],e*s,0,col,mt,sl)
    ar=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]))
    for a,b in zip(P,P[1:]+P[:1]):
        d=np.array((b[0]-a[0],b[1]-a[1]),float);l=np.linalg.norm(d)
        if l<1e-6:continue
        n=np.array((d[1],-d[0]))/l*(1 if ar>0 else -1);N=(0,n[1],n[0]) if ax=='x' else (n[0],n[1],0);m.quad(f(a,x0),f(b,x0),f(b,x1),f(a,x1),col,mt,sl,n=np.array(N,float))
    return m
def arc(m,x0,x1,z,y,R,a0,a1,th=.03,col=W1,mt=3,sl=0,n=14,skirt=0):   # a mudguard: from x0 to x1, over a wheel at z,y
    A=np.linspace(a0,a1,n+1);f=lambda a,r,x:(x,y+r*math.sin(a),z+r*math.cos(a));q=M()
    for a,b in zip(A[:-1],A[1:]):
        q.quad(f(a,R+th,x0),f(b,R+th,x0),f(b,R+th,x1),f(a,R+th,x1),col,mt,sl);q.quad(f(a,R,x0),f(b,R,x0),f(b,R,x1),f(a,R,x1),BK,1)
        for x in(x0,x1):q.quad(f(a,R,x),f(b,R,x),f(b,R+th,x),f(a,R+th,x),col,mt,sl)
    a=out(smooth(q.arr(),42),(( x0+x1)/2,y+R*.0,z));m.a.append(a)
    for e in(a0,a1):m.quad(f(e,R,x0),f(e,R,x1),f(e,R+th,x1),f(e,R+th,x0),col,mt,sl)
    return m
def lamp(m,c,r,col=LMP,s=1,rim=CH,d=.05):   # round head lamp looking along z*s
    x,y,z=c;m.tube((x,y,z-s*d),(x,y,z+s*.012),r*1.16,rim,3,0,18,cap=True);q=M();A=np.linspace(0,2*pi,19)
    q.loft([[(x+k*r*math.cos(a),y+k*r*math.sin(a),z+s*(.014+h)) for a in A] for k,h in((1,0),(.8,.014),(.45,.022),(.001,.025))],col,15,0,False);m.a.append(out(smooth(q.arr(),60),(x,y,z-s*.2)));return m
def pipe(m,P,r,col=BK,mt=3,sl=0,n=8):
    for a,b in zip(P[:-1],P[1:]):
        if np.linalg.norm(np.subtract(a,b))>1e-5:m.tube(a,b,r,col,mt,sl,n)
    for p in P[1:-1]:m.ball(p,r*1.0,col,mt,sl,n)
    return m
def bend(P,r=.10,n=4):   # corners of a pipe rounded off
    P=[np.array(p,float) for p in P];O=[P[0]]
    for a,b,c in zip(P[:-2],P[1:-1],P[2:]):
        u=(a-b);v=(c-b);lu,lv=np.linalg.norm(u),np.linalg.norm(v);k=min(r,lu*.45,lv*.45);p,q=b+u/lu*k,b+v/lv*k
        for t in np.linspace(0,1,n+1):O.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    return [tuple(o) for o in O+[P[-1]]]
def glass(g,P,al=.18):g.quad(*P,(al,.5,.5),G)
def mirror(m,p,q,sz=(.16,.20),col=BK):m.tube(p,q,.012,col,3,0,6);rbox(m,(q[0],q[1],q[2]),(sz[0],sz[1],.05),.02,col,1);m.box((q[0],q[1],q[2]-.028),(sz[0]*.84,sz[1]*.84,.006),(.66,.72,.77),16)
def spare(m,p,r=.40,w=.24,ax='z',rim=(.42,.43,.45)):
    a=gr.low(cabin.offroad(r,w,rim,18,8),.35);R=Rm(pi/2) if ax=='z' else (Rm(0,0,pi/2) if ax=='y' else np.eye(3));return put(m,a,p,R)
def jerry(m,p,col=(.22,.27,.14),R=None):
    q=M();rbox(q,(0,0,0),(.17,.46,.34),.035,col,3);q.tube((.0,.23,.10),(.0,.27,.10),.03,col,3,0,8,cap=True)
    for x in(-.05,0,.05):q.tube((x,.26,-.12),(x,.26,.04),.010,col,3,0,5)
    for s in(-1,1):q.box((s*.088,0,0),(.006,.03,.36),tuple(v*.7 for v in col),1,0,Rm(0,.9));q.box((s*.088,0,0),(.006,.03,.36),tuple(v*.7 for v in col),1,0,Rm(0,-.9))
    return put(m,q,p,R)
def seat(m,x,y,z,w=.48,col=SEAT,head=False,back=.50):cabin.seat(m,x,y,z,w,col,head,back)
def axle(m,z,w,r,d=.09,leaf=True,y=None):
    y=r if y is None else y;m.tube((-w,y,z),(w,y,z),.055,BK,3,0,10);m.ball((.0,y,z),.15,DK,3,0,10)
    if leaf:
        for s in(-1,1):
            x=s*min(.42,w*.62)
            for k in range(4):pipe(m,[(x,y+.10-.022*k,z-.52+.09*k),(x,y+.05-.022*k,z),(x,y+.10-.022*k,z+.52-.09*k)],.013,ST,3,0,5)
            m.tube((x+s*.10,y+.02,z-.06),(x+s*.06,y+.46,z-.16),.028,(.75,.52,.06),3,0,8);m.tube((x+s*.085,y+.24,z-.11),(x+s*.06,y+.46,z-.16),.040,BK,1,0,8)
def rails(m,z0,z1,y=.55,x=.36,h=.12):
    for s in(-1,1):rbox(m,(s*x,y,(z0+z1)/2),(.07,h,z1-z0),.012,BK,3)
    for z in np.linspace(z0+.1,z1-.1,5):m.box((0,y,z),(x*2,.07,.06),BK,1)
def bolts(m,P,n=(0,0,1),r=.010,c=ST):
    for p in P:p=np.array(p,float);m.tube(tuple(p),tuple(p+np.array(n)*.010),r,c,3,0,6,cap=True)
# ------------------------------------------------------------------ the open jeep
def wjeep():
    m=M();g=M();X=.74;rails(m,-1.72,1.78,.50,.34);axle(m,1.10,.66,.40);axle(m,-1.10,.66,.40)
    side=[(.62,.58),(.62,1.14),(.46,1.16),(.36,1.14),(.28,.98),(.16,.80),(-.02,.74),(-.24,.74),(-.40,.80),(-.50,.96),(-.56,1.03),(-1.70,1.03),(-1.70,.60),(-1.62,.60)]+[(-1.10+.47*math.cos(a),.42+.47*math.sin(a)) for a in np.linspace(pi*.86,pi*.10,10)]+[(-.62,.50),(.50,.50)]
    for s in(-1,1):
        plate(m,side,s*X,s*(X-.035),W1,3,1);pipe(m,[(s*(X+.002),1.035,-1.70),(s*(X+.002),1.035,-.57)],.018,W1,3,1,6);[m.box((s*(X+.008),.80,z),(.014,.34,.018),W1,3,1) for z in(-.62,-1.62)]
        for a,b in((-.02,-.24),):m.box((s*(X-.10),.62,.05),(.20,.02,.70),DK,1)
        pipe(m,bend([(s*(X+.03),.93,-.62),(s*(X+.05),.93,-.72),(s*(X+.05),.93,-.92),(s*(X+.03),.93,-1.02)],.03,3),.011,W1,3,1,6)
        rbox(m,(s*.56,.80,-1.12),(.34,.42,1.10),.03,W1,3,1);arc(m,s*.40,s*(X-.01),-1.10,.42,.47,.2,pi-.2,.01,BK,1)
        # flat front wing with a rolled edge
        rbox(m,(s*.62,.935,1.16),(.44,.030,1.02),.012,W1,3,1);pipe(m,[(s*.84,.93,1.66),(s*.84,.93,.66)],.017,W1,3,1,6);plate(m,[(1.66,.935),(1.72,.80),(1.70,.78),(1.62,.92)],s*.42,s*.84,W1,3,1);plate(m,[(.66,.945),(.52,.58),(.49,.58),(.62,.945)],s*.42,s*.84,W1,3,1)
        plate(m,[(1.60,.56),(1.60,1.02),(.62,1.12),(.62,.56)],s*.42,s*.44,W1,3,1)
    m.box((0,.52,-.55),(1.46,.03,2.3),DK,1);rbox(m,(0,.80,-1.70),(1.46,.46,.035),.01,W1,3,1);m.box((0,.60,-1.10),(.80,.03,1.10),DK,1);m.box((0,.78,-.58),(1.1,.40,.02),W1,3,1)
    [m.box((x,.80,-1.722),(.02,.38,.012),W1,3,1) for x in(-.60,-.2,.2,.60)]
    # bonnet: a gentle vault, hinge, catches, star
    q=M();Zs=np.linspace(.60,1.64,8);q.loft([[(u*.45,1.135-.10*(z-.60)/1.04-.05*abs(u)**3-(.10 if abs(u)==1 else 0)*0,z) for u in np.linspace(-1,1,13)] for z in Zs],W1,3,1,False);m.a.append(out(smooth(q.arr(),60),(0,.6,1.1)))
    for s in(-1,1):q=M();q.loft([[(s*.45,1.085-.10*(z-.60)/1.04,z),(s*.452,1.0-.08*(z-.60)/1.04,z)] for z in Zs],W1,3,1,False);m.a.append(out(q.arr(),(0,1.0,1.1)));rbox(m,(s*.465,.99,1.36),(.03,.10,.04),.01,BK,1);rbox(m,(s*.465,1.03,.82),(.03,.10,.04),.01,BK,1)
    m.tube((0,1.142,.62),(0,1.045,1.63),.010,W1,3,1,0+6)
    # grille with slots, lamps
    rbox(m,(0,.83,1.66),(1.0,.44,.05),.05,W1,3,1);[rbox(m,(-.24+k*.08,.86,1.684),(.040,.30,.012),.005,(.012,.012,.014),1) for k in range(7)]
    for s in(-1,1):lamp(m,(s*.395,.90,1.70),.085);lamp(m,(s*.62,.985,1.62),.035,(1,.62,.12),1,BK,.04);rbox(m,(s*.66,.72,-1.735),(.10,.12,.03),.01,BK,1);m.box((s*.66,.735,-1.752),(.08,.06,.006),RED,15);m.box((s*.66,.685,-1.752),(.08,.03,.006),AMB,15)
    rbox(m,(0,.52,1.86),(1.56,.14,.09),.02,BK,3);[m.tube((s*.34,.52,1.90),(s*.34,.52,2.0),.03,RED,3,0,8,cap=True) for s in(-1,1)];m.tube((-.22,.64,1.84),(.22,.64,1.84),.06,ST,3,0,14,cap=True);rbox(m,(.30,.65,1.83),(.16,.16,.14),.02,DK,3);m.box((0,.64,1.91),(.26,.10,.02),BK,1);[m.tube((s*.50,.52,-1.74),(s*.50,.52,-1.84),.045,BK,1,0,8,cap=True) for s in(-1,1)];rbox(m,(0,.50,-1.80),(1.3,.10,.06),.015,BK,3)
    # windscreen in its frame, wipers
    F=[(-.68,1.13,.55),(-.665,1.60,.40),(.665,1.60,.40),(.68,1.13,.55)];pipe(m,bend(F,.07,3),.022,W1,3,1,8);m.tube(F[0],F[3],.026,W1,3,1,8);m.tube((0,1.13,.55),(0,1.60,.40),.013,W1,3,1,6);glass(g,[(-.66,1.15,.548),(.66,1.15,.548),(.645,1.585,.405),(-.645,1.585,.405)],.14)
    for s in(-1,1):m.tube((s*.30,1.585,.43),(s*.12,1.30,.515),.007,BK,1,0,5);mirror(m,(s*.68,1.16,.54),(s*.86,1.24,.50),(.13,.16))
    # dash board
    rbox(m,(0,1.045,.50),(1.42,.17,.05),.02,W1,3,1);[m.tube((x,1.05,.476),(x,1.05,.470),.035,(.02,.02,.022),1,0,14,cap=True) for x in(.02,.12,.22)];[m.ball((.34+.07*k,1.05,.468),.012,BK,1,0,6) for k in range(4)];m.tube((-.40,1.10,.44),(-.40,.86,.60),.028,BK,3,0,8)
    for x,h in((-.04,.92),(.06,.84),(.12,.82)):m.tube((x,.56,.10),(x-.01,h,.0),.010,BK,3,0,6);m.ball((x-.01,h,0),.026,BK,1,0,8)
    # seats, roll cage, load
    for x in(-.40,.40):seat(m,x,.80,-.34,.46,(.20,.16,.11),False,.44);m.box((x,.62,-.36),(.38,.16,.40),BK,1)
    seat(m,0,.80,-1.10,.84,(.20,.16,.11),False,.40)
    H=bend([(-.68,1.0,-.66),(-.62,1.72,-.72),(.62,1.72,-.72),(.68,1.0,-.66)],.16,5);pipe(m,H,.027,BK,3);[pipe(m,bend([(s*.60,1.70,-.72),(s*.62,1.45,-1.10),(s*.66,1.03,-1.60)],.12,3),.024,BK,3) for s in(-1,1)];m.tube((-.63,1.45,-.70),(.63,1.45,-.70),.02,BK,3,0,8)
    q=M();A=np.linspace(0,2*pi,15);q.loft([[(x,1.12+(.075+.008*math.sin(x*21))*math.sin(a),-1.62+(.075+.008*math.cos(x*17))*math.cos(a)) for a in A] for x in np.linspace(-.66,.66,17)],(.36,.33,.22),33,0,False);m.a.append(out(smooth(q.arr(),60),lambda z:np.stack([z[:,0]*0,z[:,1]*0+1.12,z[:,2]*0-1.62],1)) if 0 else smooth(q.arr(),60));[m.box((x,1.12,-1.62),(.03,.172,.172),(.16,.10,.06),1) for x in(-.4,.4)]
    spare(m,(.22,.86,-1.93),.39,.22);jerry(m,(-.47,.85,-1.83),R=Rm(pi/2))
    m.tube((X+.03,.70,-.98),(X+.03,.70,.10),.016,WD,5,0,7);rbox(m,(X+.035,.70,.22),(.02,.19,.26),.01,ST,3);m.tube((-X-.03,.68,-.95),(-X-.03,.68,-.10),.016,WD,5,0,7);rbox(m,(-X-.035,.68,-1.0),(.03,.06,.22),.01,ST,3);[m.box((s*(X+.03),.69,z),(.03,.05,.03),BK,1) for s in(-1,1) for z in(-.80,-.25)]
    pipe(m,bend([(.30,.42,.9),(.30,.40,-.4),(.46,.42,-1.2),(.52,.42,-1.80)],.12,3),.030,(.34,.30,.27),3);m.tube((.30,.41,.3),(.30,.41,-.25),.065,(.34,.30,.27),3,0,12,cap=True);[m.tube((s*.78,1.0,-1.66),(s*.80,2.6,-1.92),.006,BK,1,0,4) for s in(1,)]
    m.a.append(g.arr());return m.arr()
# ------------------------------------------------------------------ the dune buggy
def buggy():
    m=M();g=M();T=lambda P,r=.024,c=W1,s=2:pipe(m,P,r,c,3,s,8);S2=2
    for s in(-1,1):
        T(bend([(s*.30,.42,1.72),(s*.46,.40,1.1),(s*.62,.38,.55),(s*.66,.38,-.75),(s*.42,.42,-1.55)],.15),.027);T(bend([(s*.24,.66,1.62),(s*.40,.82,1.0),(s*.60,.98,.55),(s*.66,.90,-.10),(s*.66,.92,-.72),(s*.40,.86,-1.62)],.14),.025)
        T(bend([(s*.60,.98,.55),(s*.52,1.62,.10),(s*.50,1.68,-.50),(s*.50,1.60,-.78),(s*.42,.88,-1.55)],.12),.027);T([(s*.66,.38,-.70),(s*.66,.92,-.72),(s*.50,1.62,-.72)],.025);T([(s*.62,.38,.55),(s*.60,.98,.55)]);T([(s*.30,.42,1.72),(s*.24,.66,1.62)]);T([(s*.66,.38,-.70),(s*.60,.98,.55)],.018);T([(s*.62,.40,.52),(s*.44,.80,.98)],.018);T([(s*.40,.86,-1.62),(s*.42,.42,-1.55)])
        # long travel arms and springs
        for z,y,x in((1.32,.40,.80),(-1.28,.46,.84)):
            for zz in(z-.20,z+.20):m.tube((s*.40,.44,zz),(s*x,y,z),.020,BK,3,0,7);m.tube((s*.38,.62,zz),(s*x,y+.10,z),.016,BK,3,0,7)
            a,b=np.array((s*(x-.16),y+.05,z-.05)),np.array((s*.44,1.02 if z<0 else .86,z-.12));m.tube(a,b,.022,CH,3,0,8);m.tube(a+(b-a)*.55,b,.036,BK,1,0,10);e=(b-a)/np.linalg.norm(b-a);u=np.cross(e,(0,0,1));u/=np.linalg.norm(u);v=np.cross(e,u);P=[tuple(a+(b-a)*(.10+.72*t)+.052*(math.cos(t*44)*u+math.sin(t*44)*v)) for t in np.linspace(0,1,50)];pipe(m,P,.009,(.80,.60,.05),3,0,5);m.tube((s*(x-.10),y,z),(s*(x+.05),y,z),.07,ST,3,0,12,cap=True)
    for P in([(-.52,1.62,.10),(.52,1.62,.10)],[(-.50,1.68,-.45),(.50,1.68,-.45)],[(-.60,.98,.55),(.60,.98,.55)],[(-.66,.92,-.72),(.66,.92,-.72)],[(-.50,1.62,-.72),(.50,1.62,-.72)],[(-.40,.86,-1.62),(.40,.86,-1.62)],[(-.42,.42,-1.55),(.42,.42,-1.55)],[(-.30,.42,1.72),(.30,.42,1.72)],[(-.24,.66,1.62),(.24,.66,1.62)],[(-.50,1.62,-.72),(.66,.92,-.72)]):T(P,.024)
    T(bend([(-.42,.34,1.86),(-.36,.70,1.90),(.36,.70,1.90),(.42,.34,1.86)],.1),.024);[T([(s*.36,.60,1.89),(s*.24,.64,1.62)],.018) for s in(-1,1)]
    # painted skin: nose, sides, roof
    q=M();Zs=[(1.66,.22,.60,.70),(1.45,.30,.58,.80),(1.1,.38,.56,.90),(.75,.50,.54,1.00),(.55,.58,.54,1.03)];q.loft([[(u*w,yb+(yt-yb)*(1-abs(u)**4),z) for u in np.linspace(-1,1,15)] for z,w,yb,yt in Zs],W1,3,1,False);m.a.append(out(smooth(q.arr(),60),(0,.5,1.0)));z,w,yb,yt=Zs[0];q=M();U=np.linspace(-1,1,15);[q.quad((a*w,yb,z),(b*w,yb,z),(b*w,yb+(yt-yb)*(1-abs(b)**4),z),(a*w,yb+(yt-yb)*(1-abs(a)**4),z),W1,3,1) for a,b in zip(U[:-1],U[1:])];m.a.append(q.arr())
    for s in(-1,1):plate(m,[(.52,.42),(.52,.92),(.10,.74),(-.40,.72),(-.70,.86),(-.70,.42)],s*.655,s*.640,W1,3,1);plate(m,[(-.74,.50),(-.74,.98),(-1.10,1.02),(-1.40,.90),(-1.30,.56)],s*.60,s*.585,W1,3,1);[m.box((s*.665,.60,-.35+k*.16),(.008,.20,.05),BK,1,0,Rm(0,.5)) for k in range(4)]
    q=M();q.loft([[(u*.50,1.70+.025*(1-u*u),z) for u in np.linspace(-1,1,9)] for z in(.12,-.15,-.50)],W1,3,1,False);m.a.append(out(smooth(q.arr(),60),(0,1.2,0)));m.box((0,.395,-.10),(1.24,.02,1.4),DK,3);[m.box((0,.41,z),(1.1,.008,.02),ST,3) for z in np.linspace(-.7,.5,9)]
    lamp(m,(-.17,.80,1.52),.085,LMP,1,BK,.10);lamp(m,(.17,.80,1.52),.085,LMP,1,BK,.10);rbox(m,(0,1.755,.12),(.96,.085,.08),.02,BK,1);[m.box((x,1.755,.163),(.095,.062,.006),LMP,15) for x in np.linspace(-.40,.40,8)]
    for x in(-.40,.40):   # shell seats with belts
        seat(m,x,.72,-.36,.46,(.055,.055,.06),True,.56)
        for d in(-.09,.09):m.box((x+d,1.02,-.445),(.045,.44,.012),RED if 1 else BK,33,0,Rm(0,.21))
    rbox(m,(0,.93,.44),(1.0,.15,.05),.03,BK,1);m.tube((-.40,1.09,.10),(-.40,.92,.46),.022,BK,3,0,8);m.tube((-.02,.46,.05),(-.02,.90,-.02),.012,CH,3,0,7);m.ball((-.02,.91,-.02),.034,RED,1,0,10)
    # the engine behind, open to the air
    rbox(m,(0,.62,-1.15),(.52,.34,.62),.05,ST,3);rbox(m,(0,.84,-1.12),(.30,.14,.46),.03,(.70,.08,.06),3);[m.box((0,.70+k*.028,-1.15),(.58,.010,.56),(.55,.56,.58),3) for k in range(6)];m.tube((0,.94,-1.05),(0,1.10,-1.05),.10,CH,3,0,18,cap=True);m.tube((0,.98,-1.05),(0,1.08,-1.05),.106,(.15,.30,.62),33,0,18);m.tube((-.16,.74,-1.50),(.16,.74,-1.50),.11,DK,3,0,14,cap=True)
    for s in(-1,1):[pipe(m,bend([(s*.27,.60,-1.0-.10*k),(s*.40,.56,-1.05-.10*k),(s*.40,.60,-1.45),(s*.22,.96,-1.78)],.09,4),.022,(.62,.52,.40),3,0,7) for k in range(3)];m.tube((s*.23,.93,-1.72),(s*.16,1.12,-2.0),.062,CH,3,0,14);m.tube((s*.163,1.11,-1.995),(s*.158,1.125,-2.01),.05,(.02,.02,.02),1,0,12,cap=True);rbox(m,(s*.34,.80,-1.655),(.12,.06,.03),.012,BK,1);m.box((s*.34,.80,-1.672),(.10,.04,.006),RED,15)
    m.tube((.46,1.62,-.74),(.58,3.05,-1.05),.007,(.9,.9,.88),1,0,5);m.quad((.575,3.0,-1.04),(.60,2.95,-1.50),(.60,2.72,-1.45),(.555,2.74,-.985),(.95,.35,.04),33);m.quad((.555,2.74,-.985),(.60,2.72,-1.45),(.60,2.95,-1.50),(.575,3.0,-1.04),(.95,.35,.04),33)
    return m.arr()
# ------------------------------------------------------------------ the pick-up: the tall road car cut behind its cab, with a bed
def pick(up=.24,mon=0):
    f=gr.dry(nc.car,*gr.NODASH,*gr.NOSTEER);a=f(1,0).copy();P=a[:,:3].reshape(-1,3,3);c=P.mean(1);zc=-.86;keep=~((c[:,2]<zc)&(c[:,1]>.98)|(c[:,2]<zc+.02)&(c[:,1]>.55)&(np.abs(c[:,0])<.80)|(P[:,:,1].min(1)>1.10)&(P[:,:,2].min(1)<zc-.06));a=a.reshape(-1,3,14)[keep].reshape(-1,14);a[:,1]+=up;m=M();m.a.append(a);y=up
    X=float(np.abs(a[(np.abs(a[:,2]+1.2)<.4)&(a[:,1]<1.0+up)][:,0]).max());B=1.02+y;F=.66+y
    # cab back with its window, then the bed: double walls, ribs, wheel boxes, tailgate
    zb=zc;q=[(-.88,.62+y),(.88,.62+y),(.86,1.08+y),(.70,1.60+y),(.60,1.685+y),(-.60,1.685+y),(-.70,1.60+y),(-.86,1.08+y)];plate(m,q,zb-.03,zb+.01,W1,3,1,'z');rbox(m,(0,1.36+y,zb-.035),(1.06,.36,.02),.05,(.03,.035,.04),16);[m.box((s*.18,1.36+y,zb-.05),(.02,.36,.01),BK,1) for s in(-1,1)]
    L0,L1=-2.30,zb-.04;W=X-.01
    for s in(-1,1):
        rbox(m,(s*(W-.045),(B+F)/2+.06,(L0+L1)/2),(.075,B-F+.08,L1-L0),.03,W1,3,1);rbox(m,(s*(W-.045),B+.115,(L0+L1)/2),(.11,.03,L1-L0),.012,BK,1);rbox(m,(s*(W-.22),F+.10,-1.42),(.28,.24,.82),.06,BK,1);[m.tube((s*(W-.10),B-.04,z),(s*(W-.10),B-.04,z+.05),.014,CH,3,0,6) for z in(-1.0,-1.6,-2.1)]
    m.box((0,F,(L0+L1)/2),(W*2-.12,.03,L1-L0),(.06,.06,.065),3);[m.box((x,F+.022,(L0+L1)/2),(.05,.016,L1-L0-.04),(.075,.075,.08),1) for x in np.linspace(-.55,.55,8)]
    rbox(m,(0,(B+F)/2+.055,L0-.005),(W*2-.10,B-F+.07,.05),.02,W1,3,1);rbox(m,(0,B-.09,L0-.034),(.30,.08,.02),.02,BK,1);rbox(m,(0,B+.10,L0-.005),(W*2-.10,.03,.07),.012,BK,1)
    for s in(-1,1):rbox(m,(s*(W-.055),.86+y,L0-.02),(.12,.36,.06),.02,BK,1);m.box((s*(W-.055),.94+y,L0-.052),(.10,.13,.008),RED,15);m.box((s*(W-.055),.80+y,L0-.052),(.10,.08,.008),AMB,15);m.box((s*(W-.055),.72+y,L0-.052),(.10,.05,.008),(1,1,.95),15)
    rbox(m,(0,.56+y,L0-.10),(1.66,.15,.14),.04,CH,3);rbox(m,(0,.56+y,2.30),(1.70,.20,.20),.06,BK,1)
    # sports bar with lamps over the bed
    pipe(m,bend([(-W+.10,B+.10,-1.50),(-W+.16,B+.62,-1.06),(W-.16,B+.62,-1.06),(W-.10,B+.10,-1.50)],.16,5),.034,BK,3);[lamp(m,(x,B+.69,-1.04),.075,LMP,1,BK,.06) for x in(-.45,-.15,.15,.45)]
    # wide black arches, steps, tow hooks, skid plate
    for s in(-1,1):
        for z in(1.40,-1.40):arc(m,s*.86,s*(1.02 if not mon else .98),z,.42+y*.55,.50,-.15,pi+.15,.05,(.055,.055,.06),1)
        if not mon:pipe(m,bend([(s*.95,.50,-.86),(s*1.0,.44,-.70),(s*1.0,.44,.70),(s*.95,.50,.86)],.1,3),.038,BK,3)
        m.tube((s*.55,.52+y,2.38),(s*.55,.52+y,2.46),.03,RED,3,0,8,cap=True)
    plate(m,[(2.36,.50+y),(2.10,.34+y),(2.06,.34+y),(2.30,.52+y)],-.55,.55,ST,3)
    if not mon:axle(m,1.40,.84,.47);axle(m,-1.40,.84,.47);rails(m,-2.2,2.1,.60,.40)
    return m
def pickup():return pick().arr()
def monst():   # the same on a frame of tubes, wheels as tall as a man's chest
    U=.92;m=pick(U,1);Y=.86;T=lambda P,r=.045,c=W1,s=2:pipe(m,P,r,c,3,s,9)
    for s in(-1,1):
        T([(s*.42,1.36,1.95),(s*.42,1.30,-1.95)],.055);T([(s*.42,.98,1.0),(s*.42,.98,-1.0)],.05);T([(s*.42,1.36,1.75),(s*.42,.98,1.0),(s*.42,1.32,.30),(s*.42,.98,0),(s*.42,1.32,-.3),(s*.42,.98,-1.0),(s*.42,1.30,-1.75)],.035)
        for z in(1.62,-1.62):
            zz=z-math.copysign(1.2,z);T([(s*.44,1.0,zz),(s*.74,Y-.10,z)],.042,(.70,.08,.05),0);T([(s*.44,1.28,zz),(s*.50,Y+.20,z)],.036,(.70,.08,.05),0)
            for d in(-.17,.17):a,b=np.array((s*.80,Y+.06,z+d)),np.array((s*.52,1.52,z+d*.9));m.tube(a,b,.030,CH,3,0,8);m.tube(a+(b-a)*.42,b,.055,(.78,.60,.05),3,0,12);m.tube(b+(b-a)*0,b+(b-a)*.05,.06,BK,3,0,10)
    for z in(1.62,-1.62):m.tube((-1.02,Y,z),(1.02,Y,z),.095,BK,3,0,12);m.ball((0,Y,z),.27,(.12,.12,.13),3,0,14);rbox(m,(0,Y,z+math.copysign(.24,z)),(.30,.30,.10),.06,CH,3);T([(-.42,1.33,z*1.12),(.42,1.33,z*1.12)],.05);m.tube((-.9,Y+.16,z*1.13),(.9,Y+.16,z*1.13),.024,CH,3,0,8)
    m.tube((0,Y+.05,1.4),(0,1.05,.3),.05,CH,3,0,10);m.tube((0,Y+.05,-1.4),(0,1.05,-.3),.05,CH,3,0,10);rbox(m,(0,1.12,0),(.60,.34,.90),.08,(.16,.16,.17),3)
    rbox(m,(0,1.19+U,1.45),(.62,.22,.62),.08,BK,1);[m.tube((s*.17,1.28+U,1.45+z),(s*.24,1.44+U,1.42+z),.055,CH,3,0,12) for s in(-1,1) for z in(-.2,0,.2)]   # the blower through the bonnet
    for s in(-1,1):[pipe(m,bend([(s*.70,1.10,.62-.17*k),(s*.96,1.02,.60-.17*k),(s*1.02,1.18,.42-.17*k),(s*1.02,1.52,.30-.17*k)],.09,4),.045,(.74,.66,.54),3,0,9) for k in range(4)]
    # tongues of flame painted along the wings
    for s in(-1,1):
        for k,(z0,y0,l,h) in enumerate(((2.02,.66,1.35,.13),(1.95,.80,1.05,.10),(2.00,.56,1.0,.09),(1.2,.86,.9,.07))):
            pass
    return m.arr()
# ------------------------------------------------------------------ the bonneted open lorry
def bonnet(m,g,zc,W=1.02,wing=1,col=1,low=0,open_=0,eye=1):
    """old style lorry front: cab from zc-1.35 to zc, long nose before it"""
    yb,yw,yt=.86,1.78,2.60;z0=zc-1.38
    if not open_:
        q=M();Tp=[(-1,z0),(-1,zc-.10),(-.96,zc-.02),(-.80,zc+.03),(0,zc+.06),(.80,zc+.03),(.96,zc-.02),(1,zc-.10),(1,z0)]
        f=lambda t,y:(Tp[t][0]*W*(1-.07*ss((y-yw)/(yt-yw))),y,Tp[t][1]-(.18*ss((y-yw)/(yt-yw)) if 0<t<8 else 0))
        for ya,yc in((yb,1.2),(1.2,1.5),(1.5,yw)):[q.quad(f(t,ya),f(t+1,ya),f(t+1,yc),f(t,yc),W1,3,col) for t in range(8)]
        H=lambda y,k,t:tuple(np.array(f(t,yt))*(k,0,1)+(0,y,0))
        for (y0,k0),(y1,k1) in(((yt-.03,1),(yt+.06,.97)),((yt+.06,.97),(yt+.12,.86)),((yt+.12,.86),(yt+.15,.5)),((yt+.15,.5),(yt+.155,.0))):[q.quad(H(y0,k0,t),H(y0,k0,t+1),H(y1,k1,t+1),H(y1,k1,t),W1,3,col) for t in range(8)]
        m.a.append(out(smooth(q.arr(),52),(0,1.8,zc-.7)));plate(m,[(-W*.99,yb),(W*.99,yb),(W*.93,yt+.05),(.5,yt+.15),(-.5,yt+.15),(-W*.93,yt+.05)],z0-.02,z0+.02,W1,3,col,'z');rbox(m,(0,2.14,z0-.024),(1.1,.50,.012),.08,(.03,.035,.04),16)
        # posts, panes, doors
        for t in(1,2,6,7):q=M();q.quad(f(t,yw),f(t+1,yw) if t in(1,6) else f(t+1,yw),f(t+1,yt),f(t,yt),W1,3,col);m.a.append(out(q.arr(),(0,2.2,zc-.7)))
        for a,b in((2,4),(4,6)):glass(g,[f(a,yw+.05) if a!=2 else f(3,yw+.05),f(b,yw+.05) if b!=6 else f(5,yw+.05),f(b,yt-.05) if b!=6 else f(5,yt-.05),f(a,yt-.05) if a!=2 else f(3,yt-.05)],.16)
        m.tube(f(4,yw+.02),f(4,yt-.02),.018,BK,1,0,6);pipe(m,[f(t,yw+.03) for t in(3,4,5)],.022,RUB,1,0,6);pipe(m,[f(t,yt-.04) for t in(3,4,5)],.022,RUB,1,0,6);rbox(m,(0,yt+.03,zc+.10),(1.70,.03,.34),.012,W1,3,2,Rm(0,.22))
        for s in(-1,1):
            e=lambda z,y:(s*W*(1-.07*ss((y-yw)/(yt-yw)))*1.002,y,z);glass(g,[e(z0+.36,yw+.03),e(zc-.16,yw+.03),e(zc-.26,yt-.07),e(z0+.36,yt-.07)],.26)
            for a,b,c,d in((z0,z0+.34,yw,yt),(z0+.34,zc-.10,yt-.08,yt)):q=M();q.quad(e(a,c),e(b,c),e(b,d),e(a,d),W1,3,col);m.a.append(out(q.arr(),(0,2.2,zc-.7)))
            for z in(z0+.32,zc-.12):m.box((s*(W+.003),1.36,z),(.008,.90,.012),BK,1)
            m.box((s*(W+.003),.92,zc-.62),(.008,.012,.92),BK,1);m.box((s*(W+.02),1.62,z0+.46),(.03,.03,.15),CH,3);mirror(m,(s*W*.97,2.42,zc-.12),(s*(W+.26),2.22,zc+.05),(.18,.36));rbox(m,(s*(W+.0),.70,zc-.60),(.24,.04,.62),.015,ST,3);[pipe(m,[(s*.36,yw+.05,zc+.055),(s*.62 if s>0 else -.05,yw+.42,zc-.06)],.008,BK,1,0,5)]
        m.box((0,.92,zc-.72),(W*2-.1,.05,1.3),DK,1);[seat(m,x,1.40,zc-.88,w,(.30,.13,.09),False,.60) for x,w in((-.46,.50),(.32,.96))];rbox(m,(0,1.66,zc-.10),(W*2-.16,.26,.14),.05,(.10,.10,.105),1);m.tube((-.46,1.62,zc-.34),(-.46,1.34,zc-.12),.028,BK,3,0,8)
    # nose
    N=1.12;q=M();P=[(0,.80,1.76),(.35,.79,1.755),(.75,.74,1.72),(1.0,.68,1.64),(N,.60,1.50)]
    q.loft([[(u*w,1.24+(h-1.24)*(1-abs(u)**5),zc+.04+z) for u in np.linspace(-1,1,17)] for z,w,h in P],W1,3,col,False);m.a.append(out(smooth(q.arr(),58),(0,1.2,zc+.5)));zn=zc+.04+N
    for s in(-1,1):plate(m,[(zc,.90),(zc,1.30),(zn,1.26),(zn,.90)],s*.66,s*.70,W1,3,col);[m.box((s*.755,1.42-.02*k*0,zc+.28+k*.10),(.02,.20,.035),BK,1,0,Rm(s*.12)) for k in range(5)]
    rbox(m,(0,1.20,zn+.02),(1.22,.62,.10),.10,W1,3,col);rbox(m,(0,1.20,zn+.066),(1.02,.46,.03),.05,(.02,.02,.022),1);[rbox(m,(0,1.02+k*.072,zn+.09),(.98,.022,.02),.008,CH,3) for k in range(6)];rbox(m,(0,1.47,zn+.085),(.30,.07,.02),.02,W1,3,2)
    if wing:
        for s in(-1,1):
            q=M();A=np.linspace(-.05,pi*.98,15);R=.60;zz=zc+.62;f=lambda a,r,x:(s*x,.50+r*math.sin(a),zz+r*math.cos(a)*1.04)
            q.loft([[f(a,R*k,x) for a in A] for x,k in((.62,1.04),(.80,1.05),(1.02,1.02),(1.12,.95),(1.13,.88))],W1,3,2,False);m.a.append(out(smooth(q.arr(),58),(s*.8,.45,zz)));q=M();q.loft([[f(a,R*k,x) for a in A] for x,k in((.62,1.0),(1.10,.90))],BK,1,0,False);m.a.append(q.arr())
            lamp(m,(s*.84,1.10,zn+.02),.105);m.tube((s*.84,1.10,zn-.03),(s*.84,1.10,zn-.24),.115,W1,3,2,14,.05);lamp(m,(s*1.0,.98,zn-.10),.04,(1,.62,.12),1,BK,.04)
    rbox(m,(0,.70,zn+.22),(2.12,.22,.12),.03,CH if eye else BK,3);[rbox(m,(s*.44,.72,zn+.30),(.07,.34,.05),.02,BK,1) for s in(-1,1)]
    return zn
def lchas(m,z0,z1,ax,x=1.0):
    for s in(-1,1):rbox(m,(s*.42,.78,(z0+z1)/2),(.10,.22,z1-z0),.015,BK,3)
    [m.box((0,.78,z),(.84,.12,.08),BK,1) for z in np.linspace(z0+.1,z1-.1,7)];q=M();q.tube((.92,.62,-.40),(.92,.62,.50),.24,ST,3,0,20,cap=True);m.a.append(q.arr());[m.tube((.92,.62,z),(.92,.62,z+.05),.247,BK,1,0,20) for z in(-.22,.28)];rbox(m,(-.92,.64,.12),(.34,.34,.62),.03,DK,1)
    m.tube((0,.56,ax[0]),(0,.52,ax[1]),.055,DK,3,0,9)
    for z in ax:axle(m,z,x,.50)
def tails(m,z,y=.92,w=.92):
    for s in(-1,1):rbox(m,(s*w,y,z),(.34,.14,.05),.02,BK,1);m.box((s*(w+.08),y,z-.027),(.13,.10,.008),RED,15);m.box((s*(w-.06),y,z-.027),(.10,.10,.008),AMB,15)
    rbox(m,(0,.62,z+.06),(2.1,.12,.10),.02,BK,3)
def olorry():   # empty bed of planks with drop sides one can look into
    m=M();g=M();zc=2.30;zn=bonnet(m,g,zc);lchas(m,-3.95,3.3,(2.92,-2.35));Y=1.08;L0,L1,W=-4.05,.82,1.16
    [m.box((x,Y,(L0+L1)/2),(.215,.05,L1-L0),tuple(np.array(WD)*k),5) for x,k in zip(np.linspace(-W+.11,W-.11,10),(1,.88,1.06,.94,1.02,.86,1.04,.92,1.08,.95))];[m.box((0,Y-.07,z),(W*2,.09,.08),BK,1) for z in np.linspace(L0+.2,L1-.2,8)]
    n=4;h=.155
    for s in(-1,1):
        for k in range(n):rbox(m,(s*W,Y+.11+k*(h+.012),(L0+L1)/2),(.045,h,L1-L0),.01,W1,3,1 if k%2==0 else 2)
        for z in np.linspace(L0+.06,L1-.06,6):rbox(m,(s*(W+.035),Y+.34,z),(.04,.76,.09),.012,BK,3);bolts(m,[(s*(W+.055),Y+.11+k*.167,z) for k in range(4)],(s,0,0))
        for z in np.linspace(L0+.5,L1-.5,5):pipe(m,bend([(s*(W+.02),Y-.02,z-.06),(s*(W+.02),Y-.10,z-.05),(s*(W+.02),Y-.10,z+.05),(s*(W+.02),Y-.02,z+.06)],.03,2),.010,ST,3,0,5)
        [m.tube((s*W,Y+.72,z),(s*W,Y+1.32,z),.028,WD,5,0,7) for z in np.linspace(L0+.06,L1-.06,6)];[m.tube((s*W,Y+q,L0+.06),(s*W,Y+q,L1-.06),.022,WD,5,0,7) for q in(1.0,1.28)]
    for k in range(6):rbox(m,(0,Y+.11+k*(h+.012),L1),(W*2,h,.05),.01,W1,3,1 if k%2==0 else 2)
    for k in range(4):rbox(m,(0,Y+.11+k*(h+.012),L0),(W*2,h,.05),.01,W1,3,1 if k%2==0 else 2)
    for x in(-.8,0,.8):rbox(m,(x,Y+.34,L0-.03),(.09,.70,.03),.01,BK,3)
    arc(m,.72,1.14,-2.35,.50,.60,0,pi,.02,BK,1);arc(m,-.72,-1.14,-2.35,.50,.60,0,pi,.02,BK,1);[m.box((s*.93,.46,-3.10),(.46,.44,.015),RUB,1) for s in(-1,1)]
    spare(m,(0,.62,-3.35),.44,.26,'y');q=M();r=np.random.default_rng(4);[q.tube((x,Y+.09+.07*(k%2),L0+.3+r.random()*.3),(x+r.normal()*.03,Y+.09+.07*(k%2),L1-.3-r.random()*.4),.038,tuple(np.array((.62,.60,.30))*(.85+.3*r.random())),5,0,8,cap=True) for k,x in enumerate(np.linspace(-.95,-.45,8))];m.a.append(q.arr())
    pipe(m,bend([(.40,1.30,.76),(1.1,1.3,.74) if 0 else (.98,.62,1.30),(1.10,.44,.9),(1.16,.42,-.2)],.1,3),.035,(.34,.30,.27),3)
    tails(m,L0-.06);m.a.append(g.arr());return m.arr()
def tipper():   # a blunt cab and a steel bucket with ribs, three axles
    m=M();g=M();zf=4.02;z0=2.30;W=1.18;yb,yw,yt=.98,1.86,2.86;q=M();Tp=[(-1,z0),(-1,zf-.30),(-.97,zf-.12),(-.86,zf-.02),(-.5,zf+.03),(0,zf+.05),(.5,zf+.03),(.86,zf-.02),(.97,zf-.12),(1,zf-.30),(1,z0)]
    f=lambda t,y:(Tp[t][0]*W*(1-.05*ss((y-yw)/(yt-yw))),y,Tp[t][1]-(.13*ss((y-yw)/(yt-yw)) if 0<t<10 else 0));H=lambda y,k,t:tuple((np.array(f(t,yt))-(0,0,3.2))*(k,0,k)+(0,y,3.2))
    for ya,yc in((yb,1.3),(1.3,1.6),(1.6,yw)):[q.quad(f(t,ya),f(t+1,ya),f(t+1,yc),f(t,yc),W1,3,1) for t in range(10)]
    for (y0,k0),(y1,k1) in(((yt-.03,1),(yt+.07,.96)),((yt+.07,.96),(yt+.12,.84)),((yt+.12,.84),(yt+.14,.02))):[q.quad(H(y0,k0,t),H(y0,k0,(t+1)%11),H(y1,k1,(t+1)%11),H(y1,k1,t),W1,3,1) for t in range(11)]
    m.a.append(out(smooth(q.arr(),50),(0,1.9,3.2)));plate(m,[(-W,yb),(W,yb),(W*.95,yt+.05),(-W*.95,yt+.05)],z0-.02,z0+.02,W1,3,1,'z')
    for a,b in((1,2),(2,3),(7,8),(8,9)):q=M();q.quad(f(a,yw),f(b,yw),f(b,yt),f(a,yt),W1 if a in(1,8) else BK,3,1 if a in(1,8) else 0);m.a.append(out(q.arr(),(0,2.3,3.2)))
    [glass(g,[f(t,yw+.05),f(t+1,yw+.05),f(t+1,yt-.06),f(t,yt-.06)],.15) for t in range(3,7)];pipe(m,[f(t,yw+.03) for t in range(3,8)],.024,RUB,1,0,6);pipe(m,[f(t,yt-.05) for t in range(3,8)],.024,RUB,1,0,6)
    rbox(m,(0,yt+.05,zf+.02),(2.1,.04,.34),.015,BK,1,0,Rm(0,.2));[m.box((x,yt+.10,zf-.12),(.12,.04,.05),AMB,15) for x in(-.7,0,.7)]
    for s in(-1,1):
        e=lambda z,y:(s*W*(1-.05*ss((y-yw)/(yt-yw)))*1.002,y,z);glass(g,[e(z0+.62,yw+.02),e(zf-.34,yw+.02),e(zf-.44,yt-.10),e(z0+.62,yt-.10)],.28);[(lambda q:(q.quad(e(a,c),e(b,c),e(b,d),e(a,d),W1,3,1),m.a.append(out(q.arr(),(0,2.3,3.2)))))(M()) for a,b,c,d in((z0,z0+.60,yw,yt),(z0+.60,zf-.28,yt-.10,yt))]
        [m.box((s*(W+.003),1.44,z),(.008,.88,.012),BK,1) for z in(z0+.60,zf-.30)];m.box((s*(W+.02),1.70,z0+.74),(.03,.035,.16),BK,1);mirror(m,(s*W*.96,2.66,zf-.2),(s*(W+.24),2.36,zf+.02),(.20,.44));[rbox(m,(s*(W-.06),y_,zf-.62),(.26,.04,.40),.015,ST,3) for y_ in(.52,.80)];arc(m,s*.86,s*(W+.02),3.12,.50,.62,-.10,pi+.1,.04,BK,1)
        rbox(m,(s*.82,1.18,zf+.03),(.46,.26,.08),.05,BK,1);lamp(m,(s*.72,1.18,zf+.075),.075);lamp(m,(s*.92,1.18,zf+.070),.075);m.box((s*1.08,1.18,zf+.0),(.07,.18,.06),AMB,15)
    rbox(m,(0,1.44,zf+.045),(1.5,.34,.05),.04,BK,1);[rbox(m,(0,1.33+k*.075,zf+.075),(1.42,.03,.02),.01,ST,3) for k in range(4)];rbox(m,(0,1.68,zf+.055),(.50,.10,.02),.03,W1,3,2);rbox(m,(0,.78,zf+.10),(2.36,.34,.20),.06,W1,3,2);[lamp(m,(s*.80,.78,zf+.205),.055,LMP,1,BK,.03) for s in(-1,1)];rbox(m,(0,.78,zf+.206),(.70,.14,.01),.02,BK,1)
    m.box((0,1.02,3.1),(2.2,.06,1.5),DK,1);[seat(m,x,1.47,2.85,w,(.12,.12,.14),True,.62) for x,w in((-.56,.54),(.56,.54))];rbox(m,(0,1.70,zf-.34),(2.1,.30,.26),.07,(.10,.10,.105),1);m.tube((-.56,1.62,3.22),(-.56,1.20,3.55),.03,BK,3,0,8)
    lchas(m,-3.9,3.9,(3.12,-1.75,-2.95),1.02)
    # bucket
    Y=1.12;H_=2.30;L0,L1=-3.95,2.02;w=1.20;sec=[(-w,H_),(-w,Y+.35),(-w+.30,Y),(w-.30,Y),(w,Y+.35),(w,H_)]
    for a,b in zip(sec[:-1],sec[1:]):
        nn=np.array((b[1]-a[1],-(b[0]-a[0]),0.));nn=-nn/np.linalg.norm(nn);nn=nn if nn@np.array(((a[0]+b[0])/2,(a[1]+b[1])/2-1.9,0))>0 else -nn
        A,B=np.array((*a,0.)),np.array((*b,0.));t=nn*.05;m.quad(A+t+(0,0,L0),B+t+(0,0,L0),B+t+(0,0,L1),A+t+(0,0,L1),W1,3,2,n=nn);m.quad(A+(0,0,L0),B+(0,0,L0),B+(0,0,L1),A+(0,0,L1),(.30,.27,.24),3,0,n=-nn)
    for s in(-1,1):
        rbox(m,(s*(w+.03),H_+.02,(L0+L1)/2),(.14,.10,L1-L0+.06),.025,W1,3,2);rbox(m,(s*(w+.055),Y+.42,(L0+L1)/2),(.09,.08,L1-L0),.02,W1,3,2)
        for z in np.linspace(L0+.10,L1-.10,9):rbox(m,(s*(w+.075),(Y+H_)/2+.20,z),(.07,H_-Y-.42,.10),.02,W1,3,2);plate(m,[(s*(w+.10),Y+.40),(s*(w-.24),Y-.04),(s*(w-.30),Y-.04),(s*(w+.03),Y+.42)],z-.04,z+.04,W1,3,2,'z')
    plate(m,sec[::-1],L1,L1+.05,W1,3,2,'z');plate(m,[(-w,Y+.02),(w,Y+.02),(w,H_-.05),(-w,H_-.05)],L0-.05,L0,W1,3,2,'z');[rbox(m,(x,(Y+H_)/2,L0-.08),(.09,H_-Y-.12,.06),.02,W1,3,2) for x in(-.9,-.3,.3,.9)];rbox(m,(0,H_-.02,L0-.08),(2.5,.10,.08),.02,W1,3,2);[m.tube((s*(w+.05),H_+.05,L0-.02),(s*(w-.10),H_+.05,L0-.02),.045,ST,3,0,10,cap=True) for s in(-1,1)]
    plate(m,[(L1,H_),(L1+.02,H_+.42),(L1+1.02,H_+.62),(L1+1.02,H_+.56),(L1+.08,H_+.34),(L1+.08,H_)],-w,w,W1,3,2) if 0 else rbox(m,(0,H_+.40,L1+.02),(w*2+.1,.86,.07),.02,W1,3,2)
    [m.tube((s*.0+.0,.95,1.70),(0,1.6,1.90),.09,CH,3,0,12) for s in(1,)]
    r=np.random.default_rng(8);q=M();nx,nz=15,31;hs=lambda x,z:Y+.75+.42*math.exp(-((x/.8)**2))*(1+.25*math.sin(z*2.3+1))-.10*abs(z+.9)*.35;PX=np.linspace(-w+.02,w-.02,nx);PZ=np.linspace(L0+.05,L1-.05,nz);HH=[[hs(x,z)+r.normal()*.018 for x in PX] for z in PZ]   # a heap of sand
    for i in range(nz-1):
        for j in range(nx-1):q.quad((PX[j],HH[i+1][j],PZ[i+1]),(PX[j+1],HH[i+1][j+1],PZ[i+1]),(PX[j+1],HH[i][j+1],PZ[i]),(PX[j],HH[i][j],PZ[i]),(.70,.60,.42),1)
    m.a.append(out(smooth(q.arr(),70),(0,.5,-1)))
    for s in(-1,1):arc(m,s*.72,s*1.16,-2.35,.50,1.0,.35,pi-.35,.02,BK,1,0,10) if 0 else [m.box((s*.94,.50,-3.72),(.50,.46,.015),RUB,1)]
    tails(m,L0-.10);m.a.append(g.arr());return m.arr()
def army6():   # the open army lorry, six wheels, benches along the bed
    m=M();g=M();zc=1.92;zn=bonnet(m,g,zc,1.0,1,1,0,1,0);lchas(m,-3.35,3.0,(2.54,-1.55,-2.62));O=W1
    # open cab: scuttle, folding screen, half doors, seats
    rbox(m,(0,1.32,zc-.02),(2.02,.92,.12),.04,O,3,1);F=[(-.98,1.76,zc-.02),(-.95,2.34,zc-.18),(.95,2.34,zc-.18),(.98,1.76,zc-.02)];pipe(m,bend(F,.08,3),.026,O,3,1,8);m.tube((0,1.76,zc-.02),(0,2.34,zc-.18),.018,O,3,1,7);glass(g,[(-.94,1.80,zc-.025),(.94,1.80,zc-.025),(.92,2.31,zc-.175),(-.92,2.31,zc-.175)],.15)
    m.box((0,.96,zc-.74),(1.96,.05,1.42),DK,1);rbox(m,(0,1.62,zc-.13),(1.86,.20,.10),.03,O,3,1);rbox(m,(0,1.34,zc-1.46),(2.02,.86,.06),.03,O,3,1);m.tube((-.46,1.62,zc-.34),(-.46,1.30,zc-.10),.028,BK,3,0,8)
    for s in(-1,1):plate(m,[(zc-.06,.92),(zc-.06,1.70),(zc-.30,1.62),(zc-.50,1.36),(zc-1.10,1.36),(zc-1.30,1.62),(zc-1.46,1.74),(zc-1.46,.92)],s*1.0,s*.965,O,3,1);[m.box((s*1.005,1.14,z),(.008,.42,.012),BK,1) for z in(zc-.36,zc-1.24)];mirror(m,(s*.98,1.80,zc-.03),(s*1.22,2.02,zc+.02),(.16,.24));rbox(m,(s*.98,.66,zc-.75),(.26,.04,.6),.015,ST,3)
    for x in(-.46,.46):seat(m,x,1.40,zc-.88,.52,(.22,.23,.14),False,.56)
    pipe(m,bend([(-.94,1.7,zc-1.44),(-.90,2.46,zc-1.44),(.90,2.46,zc-1.44),(.94,1.7,zc-1.44)],.14,4),.030,BK,3)
    Y=1.16;L0,L1,W=-3.42,.32,1.12;rbox(m,(0,Y,(L0+L1)/2),(W*2,.08,L1-L0),.02,O,3,1);[m.box((x,Y+.046,(L0+L1)/2),(.18,.012,L1-L0-.06),tuple(np.array(WD)*.8),5) for x in np.linspace(-.9,.9,9)]
    for s in(-1,1):
        rbox(m,(s*W,Y+.27,(L0+L1)/2),(.05,.46,L1-L0),.015,O,3,1);[rbox(m,(s*(W+.035),Y+.27,z),(.04,.46,.07),.012,O,3,1) for z in np.linspace(L0+.08,L1-.08,8)]
        for y in(.62,.80,.98):m.box((s*W,Y+y,(L0+L1)/2),(.035,.10,L1-L0),tuple(np.array(WD)*.9),5)
        rbox(m,(s*(W-.24),Y+.50,(L0+L1)/2),(.40,.04,L1-L0-.10),.012,WD,5);[m.box((s*(W-.24),Y+.27,z),(.05,.44,.05),BK,1) for z in np.linspace(L0+.3,L1-.3,5)]
        arc(m,s*.74,s*1.12,-1.55,.50,.58,.0,pi,.03,O,3,1);arc(m,s*.74,s*1.12,-2.62,.50,.58,0,pi,.03,O,3,1);[jerry(m,(s*1.10,.86,z)) for z in(.05,-.36)]
    for z in np.linspace(L0+.08,L1-.08,5):pipe(m,bend([(-W,Y+.5,z),(-W+.02,Y+1.55,z),(-.55,Y+1.86,z),(.55,Y+1.86,z),(W-.02,Y+1.55,z),(W,Y+.5,z)],.24,5),.024,O,3,1,7)
    [m.tube((x,Y+y,L0+.08),(x,Y+y,L1-.08),.016,O,3,1,6) for x,y in((0,1.86),(.98,1.40),(-.98,1.40))]
    q=M();A=np.linspace(0,2*pi,13);q.loft([[(x,Y+1.93+(.09+.012*math.sin(x*19))*math.sin(a),L1-.16+(.10+.012*math.cos(x*13))*math.cos(a)) for a in A] for x in np.linspace(-.9,.9,17)],(.26,.28,.16),33,0,False);m.a.append(smooth(q.arr(),60))
    rbox(m,(0,Y+.27,L0),(W*2,.46,.05),.015,O,3,1);[rbox(m,(x,Y+.27,L0-.035),(.07,.46,.03),.01,O,3,1) for x in(-.75,0,.75)];spare(m,(-.62,1.28,.52),.47,.28,'z');tails(m,L0-.08,.94,.86);pipe(m,bend([(.86,1.0,zc+.3),(1.06,1.0,zc-.1) if 0 else (1.02,1.3,zc-1.52),(1.02,2.7,zc-1.52)],.1,3),.045,(.22,.20,.18),3);m.tube((1.02,1.7,zc-1.52),(1.02,2.3,zc-1.52),.075,BK,3,0,12,cap=True)
    m.tube((-.20,.80,zn+.20),(.20,.80,zn+.20),.09,ST,3,0,14,cap=True);m.a.append(g.arr());return m.arr()
# ------------------------------------------------------------------ the tractor and its trolley
def tractor():
    m=M();g=M();IR=(.13,.13,.14);q=M()   # bonnet: rounded, sloping to the nose
    P=[(1.72,.20,.98,1.22),(1.66,.255,.90,1.34),(1.50,.285,.86,1.42),(1.0,.30,.86,1.48),(.42,.31,.86,1.53),(.30,.31,.86,1.53)]
    q.loft([[(u*w,yb+(yt-yb)*(1-abs(u)**6),z) for u in np.linspace(-1,1,17)] for z,w,yb,yt in P],W1,3,1,False);m.a.append(out(smooth(q.arr(),56),(0,1.1,1.0)));z,w,yb,yt=P[0];q=M();U=np.linspace(-1,1,17);[q.quad((a*w,yb,z),(b*w,yb,z),(b*w,yb+(yt-yb)*(1-abs(b)**6),z),(a*w,yb+(yt-yb)*(1-abs(a)**6),z),BK,1) for a,b in zip(U[:-1],U[1:])];m.a.append(q.arr())
    rbox(m,(0,1.09,1.70),(.42,.32,.05),.05,BK,1);[rbox(m,(0,.98+k*.045,1.73),(.36,.014,.01),.005,ST,3) for k in range(6)];rbox(m,(0,1.30,1.68),(.30,.07,.05),.03,W1,3,2)
    for s in(-1,1):lamp(m,(s*.125,1.245,1.715),.055,LMP,1,BK,.03);[rbox(m,(s*.302,1.16,1.42-k*.085),(.012,.24,.045),.005,BK,1) for k in range(7)];m.box((s*.308,1.36,.86),(.006,.05,1.0),W1,3,2,Rm(0,.02));rbox(m,(s*.312,1.10,.60),(.01,.10,.30),.01,W1,3,2)
    # engine and gear box, the frame of the machine
    rbox(m,(0,.76,1.0),(.40,.40,1.05),.05,IR,3);rbox(m,(0,.62,1.05),(.32,.20,.9),.05,IR,3);[m.tube((s*.20,.84,.62+k*.22),(s*.25,.84,.62+k*.22),.05,(.18,.18,.19),3,0,10,cap=True) for s in(-1,1) for k in range(4)];rbox(m,(.24,.72,1.28),(.10,.22,.18),.03,(.20,.36,.62),3);m.tube((-.25,.66,.70),(-.25,.92,.70),.055,(.80,.45,.05),3,0,12,cap=True);pipe(m,bend([(-.22,.92,1.1),(-.28,.98,1.0),(-.28,.98,.5)],.05,3),.012,(.72,.44,.24),3,0,6)
    rbox(m,(0,.76,.10),(.46,.50,.90),.08,IR,3);rbox(m,(0,.80,-.72),(.62,.56,.86),.10,IR,3);m.tube((-.60,.76,-.75),(.60,.76,-.75),.15,IR,3,0,16);[m.tube((s*.40,.76,-.75),(s*.56,.76,-.75),.22,IR,3,0,18,cap=True) for s in(-1,1)]
    # front axle that can rock, steering rods, weights
    m.box((0,.58,1.30),(.24,.18,.26),IR,3);pipe(m,bend([(-.56,.46,1.30),(-.40,.54,1.30),(0,.56,1.30),(.40,.54,1.30),(.56,.46,1.30)],.1,3),.055,IR,3);[m.tube((s*.54,.34,1.30),(s*.54,.60,1.30),.045,IR,3,0,10,cap=True) for s in(-1,1)];m.tube((-.52,.40,1.10),(.52,.40,1.10),.016,ST,3,0,7);[rbox(m,(-.20+k*.10,.72,1.86),(.085,.30,.16),.02,W1,3,2) for k in range(5)];m.box((0,.70,1.76),(.54,.10,.12),IR,3)
    # exhaust standing on the bonnet, air cleaner
    m.tube((.17,1.46,1.18),(.17,1.70,1.18),.022,(.30,.26,.23),3,0,10);m.tube((.17,1.66,1.18),(.17,2.04,1.18),.052,(.26,.23,.21),3,0,14,cap=True);pipe(m,bend([(.17,2.03,1.18),(.17,2.36,1.18),(.17,2.44,1.08)],.06,4),.024,(.30,.26,.23),3);m.tube((-.17,1.46,1.18),(-.17,1.66,1.18),.05,BK,1,0,12);m.tube((-.17,1.66,1.18),(-.17,1.74,1.18),.085,BK,1,0,14,.05,cap=True)
    # platform, wings over the great wheels, seat, wheel post, levers
    m.box((0,.70,.02),(1.04,.04,.86),IR,3);[m.box((s*.38,.726,.05),(.26,.014,.70),(.07,.07,.075),1) for s in(-1,1)];rbox(m,(0,1.12,.26),(.52,.66,.16),.05,BK,1);rbox(m,(0,1.44,.22),(.46,.14,.18),.05,BK,1)
    for s in(-1,1):arc(m,s*.52,s*.92,-.75,.76,.84,.28,pi-.75,.03,W1,3,1,16);plate(m,[(-.75+.86*math.cos(a),.76+.86*math.sin(a)) for a in np.linspace(.28,pi-.75,14)]+[(-1.12,.98),(-.05,.74)],s*.52,s*.505,W1,3,1);rbox(m,(s*.80,1.50,-.10),(.10,.06,.05),.015,BK,1);m.box((s*.80,1.50,-.072),(.08,.04,.006),AMB,15);rbox(m,(s*.78,1.36,-1.40),(.14,.09,.04),.015,BK,1);m.box((s*.78,1.36,-1.422),(.12,.06,.006),RED,15)
    seat(m,0,1.14,-.74,.50,(.07,.07,.075),False,.40);m.box((0,1.00,-.76),(.30,.16,.34),BK,1);[m.tube((s*.12,.98,-.62),(s*.12,.98,-.90),.03,(.80,.60,.05),3,0,8) for s in(-1,1)]
    for x,z,h,c in((.30,-.30,1.16,RED),(.38,-.36,1.10,BK),(-.10,.02,1.18,BK),(.10,.02,1.14,BK)):m.tube((x,.74,z),(x*1.05,h,z-.06),.011,ST,3,0,6);m.ball((x*1.05,h+.01,z-.06),.028,c,1,0,8)
    # frame with a sheet roof
    for s in(-1,1):pipe(m,bend([(s*.50,.92,-1.12),(s*.50,2.36,-1.08),(s*.48,2.42,.35),(s*.44,1.55,.42) if 0 else (s*.46,2.40,.42)],.12,4),.032,BK,3);m.tube((s*.46,2.38,.42),(s*.26,1.50,.32),.022,BK,3,0,8)
    [m.tube((-.50,y,z),(.50,y,z),.024,BK,3,0,8) for y,z in((2.38,-1.08),(2.40,.42),(1.5,-1.11))];q=M();q.loft([[(u*.68,2.46+.07*(1-u*u),z) for u in np.linspace(-1,1,11)] for z in(-1.34,-.4,.66)],W1,3,2,False);a=smooth(q.arr(),60);m.a.append(out(a,(0,1.5,-.3)));b=a.copy();b[:,1]-=.02;b[:,3:6]*=-1;b[:,8:11]=(.35,.35,.35);b[:,12]=0;m.a.append(b);m.box((0,.66,-1.30),(.10,.10,.40),IR,3)
    m.tube((0,1.46,.18),(0,1.50,-.27),.026,BK,3,0,8)
    # links and the hook behind
    for s in(-1,1):m.tube((s*.24,.60,-1.10),(s*.34,.52,-1.62),.030,IR,3,0,8);m.tube((s*.24,1.05,-1.06),(s*.30,.54,-1.48),.018,ST,3,0,7);m.ball((s*.34,.52,-1.63),.045,ST,3,0,8)
    m.tube((0,.94,-1.12),(0,.86,-1.52),.026,ST,3,0,8);rbox(m,(0,.56,-1.42),(.14,.10,.40),.02,IR,3);m.tube((0,.50,-1.55),(0,.66,-1.55),.024,CH,3,0,8,cap=True);m.box((0,1.58,.30),(.26,.012,.10),W1,3,2) if 0 else None
    return m.arr()
def trail():   # origin: the hook, on the ground; it runs back along -z. The axle stands 2.95 behind
    m=M();g0,g1=-.62,-4.25;Y=.92;W=1.02;ax=-2.95
    for s in(-1,1):m.tube((0,.56,-.02),(s*.34,.72,g0-.30),.040,BK,3,0,8);rbox(m,(s*.40,.74,(g0+g1)/2),(.09,.16,g0-g1),.015,BK,3)
    m.tube((0,.56,.06),(0,.56,-.10),.05,ST,3,0,12,cap=True);m.tube((.0,.70,-.44),(.0,.18,-.44),.028,ST,3,0,8);m.box((0,.17,-.44),(.18,.02,.18),ST,3);[m.box((0,.74,z),(.8,.08,.07),BK,1) for z in np.linspace(g0-.2,g1+.2,5)];m.tube((-.80,.44,ax),(.80,.44,ax),.055,BK,3,0,10)
    for s in(-1,1):[pipe(m,[(s*.52,.60-.02*k,ax-.46+.09*k),(s*.52,.53-.02*k,ax),(s*.52,.60-.02*k,ax+.46-.09*k)],.012,ST,3,0,5) for k in range(4)]
    m.box((0,Y-.06,(g0+g1)/2),(W*2,.05,g0-g1),tuple(np.array(WD)*.8),5)
    for s in(-1,1):
        for k in range(3):rbox(m,(s*W,Y+.10+k*.18,(g0+g1)/2),(.045,.165,g0-g1),.012,W1,3,1 if k!=1 else 2)
        for z in np.linspace(g0-.05,g1+.05,5):rbox(m,(s*(W+.035),Y+.24,z),(.04,.66,.08),.012,BK,3)
        arc(m,s*.62,s*1.0,ax,.44,.52,.15,pi-.15,.02,BK,1)
    for z,o in((g0,1),(g1,-1)):
        [rbox(m,(0,Y+.10+k*.18,z),(W*2,.165,.045),.012,W1,3,1 if k!=1 else 2) for k in range(3 if o<0 else 4)];[rbox(m,(x,Y+.24,z+o*.035),(.08,.62,.03),.01,BK,3) for x in(-.7,0,.7)]
    for s in(-1,1):m.box((s*.86,Y-.10,g1-.03),(.18,.09,.02),RED,15)
    r=np.random.default_rng(6)   # sheaves of straw in layers
    for iy in range(3):
        for iz in range(4):
            for ix in range(2):
                q=M();rbox(q,(0,0,0),(.94,.36,.84),.12,tuple(np.array((.80,.64,.30))*r.uniform(.86,1.08)),33);a=q.arr().copy();P=a[:,:3];a[:,:3]=P+.02*np.sin(P[:,[1,2,0]]*37+r.random()*6);
                for d in(-.24,.24):b=M();b.box((d,0,0),(.03,.372,.852),(.42,.28,.12),1);a=np.concatenate([a,b.arr()])
                if iy==2 and iz in(0,3) and r.random()<.7:continue
                put(m,a,((ix-.5)*.98+r.normal()*.015,Y+.16+iy*.35,g0-.50-iz*.88+r.normal()*.02),Rm(r.normal()*.05,r.normal()*.03))
    return m.arr()
# ------------------------------------------------------------------ nosimon: a pump engine, a plank bed, three wheels
def nosimon():
    m=M();IR=(.16,.16,.17);WB=tuple(np.array(WD)*.95)
    for s in(-1,1):m.box((s*.34,.62,-.35),(.07,.10,3.3),BK,3);pipe(m,bend([(s*.34,.62,1.2),(s*.16,.72,1.55),(s*.13,.40,1.62)],.1,3),.030,BK,3)
    m.tube((-.15,.40,1.62),(.15,.40,1.62),.03,ST,3,0,8);axle(m,-1.30,.70,.40);pipe(m,bend([(-.13,.42,1.62),(-.13,.86,1.52),(.13,.86,1.52),(.13,.42,1.62)],.04,2),.030,W1,3,1);arc(m,-.12,.12,1.62,.40,.44,-.2,pi*.95,.012,W1,3,1);m.tube((0,.86,1.52),(0,1.18,1.36),.032,BK,3,0,9)
    # the engine lies before the driver: fly wheel, tank, hopper, belt
    rbox(m,(.0,.86,.84),(.36,.40,.58),.05,(.10,.32,.16),3);rbox(m,(0,1.14,.92),(.30,.20,.30),.04,(.70,.10,.06),3);m.tube((.20,.88,.80),(.27,.88,.80),.24,IR,3,0,24,cap=True);m.tube((.27,.88,.80),(.31,.88,.80),.09,ST,3,0,14,cap=True);m.tube((0,1.24,.92),(0,1.30,.92),.05,ST,3,0,10,cap=True);[m.box((-.19,.76+k*.05,.84),(.02,.02,.44),ST,3) for k in range(6)];pipe(m,bend([(-.18,1.0,.66),(-.34,1.06,.62),(-.34,1.62,.60),(-.40,1.72,.54)],.08,4),.026,(.34,.27,.22),3);m.tube((-.34,1.22,.61),(-.34,1.5,.605),.05,(.34,.27,.22),3,0,12,cap=True)
    [pipe(m,[(.29,.88+s*.11,.80),(.29,.52+s*.07,-.62)],.012,RUB,1,0,5) for s in(-1,1)];m.tube((.27,.52,-.62),(.31,.52,-.62),.10,ST,3,0,16,cap=True)
    m.box((0,.70,.42),(1.0,.04,.62),WB,5);rbox(m,(-.0,.88,-.36),(1.24,.10,.44),.03,(.30,.10,.08),33);m.box((0,.77,-.36),(1.2,.14,.40),WB,5);rbox(m,(0,1.18,-.60),(1.24,.34,.06),.03,(.30,.10,.08),33);[m.box((s*.6,.98,-.60),(.05,.6,.06),WB,5) for s in(-1,1)]
    m.tube((-.40,1.29,.10),(-.40,.80,.44),.024,BK,3,0,8);rbox(m,(-.40,.80,.50),(.10,.10,.30),.02,BK,3) if 0 else None;m.tube((-.40,.80,.44),(0,.92,1.40),.016,ST,3,0,6);lamp(m,(0,1.10,1.56),.085);m.tube((0,1.10,1.50),(0,1.16,1.38),.02,BK,3,0,7);m.box((.14,1.10,1.50),(.10,.05,.03),AMB,15);m.box((-.14,1.10,1.50),(.10,.05,.03),AMB,15)
    # bed with low rails, painted panels, a tin roof on four posts over the driver
    Y=.76;L0,L1,W=-2.02,-.66,.84;[m.box((x,Y,(L0+L1)/2),(.155,.04,L1-L0),tuple(np.array(WD)*k),5) for x,k in zip(np.linspace(-W+.08,W-.08,11),np.tile((1,.86,1.08,.94),3))]
    for s in(-1,1):
        rbox(m,(s*W,Y+.14,(L0+L1)/2),(.04,.24,L1-L0),.012,W1,3,1);rbox(m,(s*(W+.022),Y+.14,(L0+L1)/2),(.012,.10,L1-L0-.2),.006,W1,3,2);m.box((s*W,Y+.40,(L0+L1)/2),(.045,.05,L1-L0),WB,5);[m.box((s*W,Y+.24,z),(.05,.46,.05),WB,5) for z in np.linspace(L0+.03,L1-.03,4)]
        [m.tube((s*.60,.72 if z>0 else 1.0,z),(s*.60,2.05,z),.022,BK,3,0,8) for z in(.62,-.62)];arc(m,s*.60,s*.86,-1.30,.40,.46,.1,pi-.1,.012,BK,1)
        rbox(m,(s*.72,Y+.02,L0-.03),(.12,.07,.03),.01,BK,1);m.box((s*.72,Y+.02,L0-.048),(.10,.05,.006),RED,15)
    rbox(m,(0,Y+.14,L0),(W*2,.24,.04),.012,W1,3,1);q=M();q.loft([[(u*.72,2.06+.10*(1-u*u)+.012*(k%2),z) for k,u in enumerate(np.linspace(-1,1,21))] for z in(.82,-.78)],(.62,.64,.66),3,0,False);a=q.arr();m.a.append(out(a,(0,1.2,0)));b=out(a,(0,1.2,0)).copy();b[:,1]-=.012;b[:,3:6]*=-1;m.a.append(b)
    r=np.random.default_rng(3)   # baskets and sacks behind
    for x,z,c in((-.44,-1.70,0),(.40,-1.66,1),(-.02,-1.72,0),(-.42,-1.12,1),(.10,-1.14,1),(.52,-1.10,0)):
        if c:q=M();q.ball((0,0,0),1,(.76,.68,.50),33,0,8);a=smooth(q.arr(),80).copy();a[:,:3]=np.sign(a[:,:3])*np.abs(a[:,:3])**.75*(.24,.30,.24);a=out(smooth(a,80),(0,0,0));put(m,a,(x,Y+.30,z),Rm(r.random()*3))
        else:m.lathe([(.15,0),(.20,.12),(.23,.28),(.235,.30)],(.66,.46,.22),5,0,16,(x,Y+.02,z));q=M();[q.ball((x+.13*math.cos(k*2.4)*math.sqrt(k/12),Y+.33+.03*(k%3),z+.13*math.sin(k*2.4)*math.sqrt(k/12)*1.2),.055,((.90,.35,.05),(.30,.55,.12),(.85,.10,.06))[k%3 if x<0 else 1],1,0,7) for k in range(13)];m.a.append(q.arr())
    return m.arr()
# ------------------------------------------------------------------ the CNG: green, three wheels, wire doors
def cng():
    m=M();g=M();q=M();Z=[(1.30,.20,.42,.94),(1.24,.34,.36,1.02),(1.05,.46,.34,1.08),(.72,.56,.34,1.12),(.56,.60,.34,1.13)]   # the round nose
    q.loft([[(u*w,yb+(yt-yb)*(1-abs(u)**4),z) for u in np.linspace(-1,1,17)] for z,w,yb,yt in Z],W1,3,1,False);m.a.append(out(smooth(q.arr(),60),(0,.6,.9)));z,w,yb,yt=Z[0];q=M();U=np.linspace(-1,1,17);[q.quad((a*w,yb,z),(b*w,yb,z),(b*w,yb+(yt-yb)*(1-abs(b)**4),z),(a*w,yb+(yt-yb)*(1-abs(a)**4),z),W1,3,1) for a,b in zip(U[:-1],U[1:])];m.a.append(q.arr())
    lamp(m,(0,.80,1.315),.085);[lamp(m,(s*.30,.80,1.20),.035,(1,.62,.12),1,CH,.04) for s in(-1,1)];arc(m,-.13,.13,1.12,.26,.32,-.3,pi+.1,.02,W1,3,1);m.box((0,.52,1.295),(.34,.09,.01),(.92,.92,.88),1);m.tube((0,.26,1.12),(0,.9,.98),.03,BK,3,0,8)
    for s in(-1,1):   # sides: sill, rear quarter, posts, wire
        plate(m,[(.56,.34),(.56,.60),(-.28,.60),(-.34,1.06),(-1.28,1.06),(-1.32,.50)]+[(-.88+.32*math.cos(a),.28+.32*math.sin(a)) for a in np.linspace(pi*.88,pi*.10,8)]+[(-.50,.34)],s*.64,s*.61,W1,3,1);m.box((s*.645,.72,-.80),(.006,.05,.92),W1,3,2)
        pipe(m,bend([(s*.58,1.10,.58),(s*.56,1.62,.40),(s*.56,1.70,-.4),(s*.58,1.62,-1.20),(s*.62,1.06,-1.28)],.10,4),.018,BK,3);m.tube((s*.62,.60,-.30),(s*.57,1.68,-.30),.016,BK,3,0,7)
        for z in np.linspace(-.24,.50,9):m.tube((s*.62,.62,z),(s*.585,1.30,z),.005,ST,3,0,4)
        for y in np.linspace(.70,1.30,6):m.tube((s*.615,y,-.28),(s*.59,y,.54),.005,ST,3,0,4)
        mirror(m,(s*.56,1.22,.54),(s*.74,1.30,.56),(.10,.13));rbox(m,(s*.50,.80,-1.325),(.10,.16,.03),.02,BK,1);m.box((s*.50,.84,-1.342),(.08,.06,.006),RED,15);m.box((s*.50,.765,-1.342),(.08,.05,.006),AMB,15)
    # canopy of cloth over hoops
    q=M();q.loft([[(u*.60,1.70+.09*(1-u**4)-.0*z-(.05 if z<-1.1 else 0),z) for u in np.linspace(-1,1,13)] for z in(.50,.2,-.4,-1.0,-1.26)],W1,33,2,False);a=smooth(q.arr(),60);m.a.append(out(a,(0,1.2,-.3)));b=out(a,(0,1.2,-.3)).copy();b[:,1]-=.012;b[:,3:6]*=-1;b[:,8:11]=(.5,.5,.45);b[:,12]=0;m.a.append(b)
    for s in(-1,1):pm=M();pm.quad((s*.60,1.70,-.46),(s*.60,1.66,-1.24),(s*.635,1.06,-1.28),(s*.63,1.06,-.36),W1,33,2);m.a.append(out(pm.arr(),(0,1.2,-.8)))
    pm=M();pm.quad((-.60,1.66,-1.26),(.60,1.66,-1.26),(.62,1.04,-1.31),(-.62,1.04,-1.31),W1,33,2);m.a.append(out(pm.arr(),(0,1.2,-.8)));rbox(m,(0,1.40,-1.30),(.52,.22,.012),.04,(.03,.035,.04),16);rbox(m,(0,.78,-1.30),(1.26,.54,.05),.04,W1,3,1);[m.box((0,.66+k*.05,-1.332),(.70,.018,.006),BK,1) for k in range(4)];rbox(m,(0,.44,-1.36),(1.16,.07,.06),.02,CH,3)
    glass(g,[(-.55,1.12,.58),(.55,1.12,.58),(.53,1.62,.41),(-.53,1.62,.41)],.15);pipe(m,[(-.57,1.11,.585),(.57,1.11,.585)],.020,RUB,1);pipe(m,[(-.55,1.64,.41),(.55,1.64,.41)],.020,RUB,1);m.tube((.0,1.61,.43),(.16,1.28,.545),.007,BK,1,0,5)
    m.box((0,.36,-.25),(1.22,.04,2.0),DK,1);seat(m,0,.72,-.10,.52,(.10,.10,.11),False,.34);m.box((0,.52,-.12),(.50,.28,.36),BK,1);seat(m,0,.70,-.86,1.08,(.36,.08,.06),False,.46);m.box((0,.50,-.88),(1.1,.30,.40),BK,1);rbox(m,(0,1.0,.50),(1.0,.16,.10),.04,BK,1);m.box((0,1.03,-.44),(1.16,.02,.02),ST,3);[m.tube((x,.64,-.36),(x,1.30,-.36),.007,ST,3,0,4) for x in np.linspace(-.56,.56,9)];m.tube((-.56,1.30,-.36),(.56,1.30,-.36),.012,ST,3,0,6)
    m.tube((-.46,.44,-1.05),(.46,.44,-1.05),.13,(.80,.80,.78),3,0,16,cap=True);m.tube((-.60,.27,-.88),(.60,.27,-.88),.03,BK,3,0,8);m.a.append(g.arr());return m.arr()
# ------------------------------------------------------------------ wheels and things to put on
def twheel(r,w,n=22,front=0,rim=(.92,.70,.10)):   # a tractor's wheel: deep slanting bars
    a=cabin.offroad(r,w,rim,16,8 if not front else 6);m=M();m.a.append(a)
    if not front:
        for k in range(n):
            for s in(-1,1):
                an=(k+(.5 if s>0 else 0))*2*pi/n;R=Rm(0,-an)@Rm(0)
                q=M();q.box((s*w*.25,0,0),(w*.58,.052,.060),RUB,1,0,Rm(s*.62));b=q.arr().copy();b[:,1]+=r+.012;b[:,:3]=b[:,:3]@Rm(0,an).T;b[:,3:6]=b[:,3:6]@Rm(0,an).T;m.a.append(b)
    return m.arr()
def flag():
    m=M();m.tube((0,0,0),(0,1.55,0),.010,(.86,.86,.84),3,0,7);m.ball((0,1.56,0),.018,(.85,.65,.12),3,0,8);n=12;f=lambda i,y:(.030*math.sin(i*.85)*(i/n),y-.035*(i/n)**1.5,-.012-.62*i/n)
    for i in range(n):
        for a,b in((1.16,1.53),):
            for o in(1,-1):P=[f(i,a),f(i+1,a),f(i+1,b),f(i,b)];P=P if o>0 else P[::-1];m.quad(*P,(.02,.30,.16),33)
    c=(1.345,5.4);A=np.linspace(0,2*pi,25);p=lambda r,a,o:tuple(np.array(f(c[1]+r*math.cos(a)/.62*n,c[0]+r*math.sin(a)))+(o,0,0))
    for o in(.004,-.004):m.raw([q for a,b in zip(A[:-1],A[1:]) for q in(p(0,0,o),p(.115,a,o),p(.115,b,o))],(1 if o>0 else -1,0,0),0,(.78,.03,.06),33)
    return m.arr()
def xbull():   # origin: middle of the bumper face, for a car 1.8 m wide
    m=M();T=lambda P,r=.030:pipe(m,bend(P,.10,4),r,BK,3);T([(-.52,-.16,0),(-.50,.56,.05),(.50,.56,.05),(.52,-.16,0)]);T([(-.86,.10,-.16),(-.74,.42,0),(.74,.42,0),(.86,.10,-.16)],.024);T([(-.50,.14,.02),(.50,.14,.02)],.024);[T([(s*.18,-.10,.02),(s*.18,.55,.05)],.018) for s in(-1,1)];rbox(m,(0,-.12,.02),(1.2,.13,.12),.03,BK,3);[lamp(m,(s*.32,.30,.10),.095,LMP,1,CH,.07) for s in(-1,1)];m.tube((-.12,-.12,.10),(.12,-.12,.10),.045,ST,3,0,12,cap=True);[m.tube((s*.44,-.14,.06),(s*.44,-.14,.14),.026,RED,3,0,8,cap=True) for s in(-1,1)];return m.arr()
def xbar():   # one metre wide, origin: middle of its foot
    m=M();rbox(m,(0,.085,0),(1.0,.095,.085),.025,BK,3);[m.box((x,.085,.045),(.088,.070,.006),LMP,15) for x in np.linspace(-.44,.44,10)];[m.box((0,.05+.022*k,-.05),(.96,.006,.03),DK,3) for k in range(4)];[rbox(m,(s*.42,.02,0),(.05,.06,.07),.01,BK,3) for s in(-1,1)];return m.arr()
def xrack():   # 1.2 x 1.5, origin: middle of its floor
    m=M();T=lambda a,b,r=.018:m.tube(a,b,r,BK,3,0,7)
    for s in(-1,1):T((s*.60,.02,-.75),(s*.60,.02,.75));T((s*.60,.17,-.75),(s*.60,.17,.75));[T((s*.60,-.06,z),(s*.60,.17,z),.015) for z in(-.75,-.25,.25,.75)]
    for z in(-.75,.75):T((-.60,.02,z),(.60,.02,z));T((-.60,.17,z),(.60,.17,z))
    [T((-.60,.02,z),(.60,.02,z),.011) for z in np.linspace(-.6,.6,8)];rbox(m,(-.26,.19,.30),(.56,.30,.70),.07,(.32,.26,.14),33);rbox(m,(.30,.16,.36),(.40,.24,.56),.03,(.56,.16,.08),3);rbox(m,(.05,.17,-.40),(1.0,.26,.46),.09,(.16,.24,.34),33);[m.box((x,.17,-.40),(.035,.272,.475),(.05,.05,.05),1) for x in(-.25,.35)];jerry(m,(.50,.24,-.02),(.70,.10,.06),Rm(pi/2) if 0 else None);spare(m,(-.0,.33,.0),.33,.18,'y') if 0 else None;return m.arr()
def xsnork():   # origin: foot at the side of the bonnet; goes up 1.1 and back .7
    m=M();pipe(m,bend([(0,0,.10),(0,.10,0),(0,1.0,-.58),(0,1.14,-.62)],.08,4),.038,BK,1,0,10);rbox(m,(0,1.20,-.60),(.11,.16,.14),.03,BK,1);[m.box((0,1.16+.03*k,-.528),(.09,.008,.004),ST,3) for k in range(4)];rbox(m,(0,.02,.10),(.05,.14,.22),.02,BK,1);return m.arr()
RIMS=dict(rm1=((.030,.030,.033),8),rm2=((.86,.87,.89),6),rm3=((.72,.48,.10),12),rm4=((.86,.86,.82),8),rm5=((.62,.05,.04),6))
BODY=dict(wjeep=wjeep,buggy=buggy,pickup=pickup,monst=monst,olorry=olorry,tipper=tipper,army6=army6,tractor=tractor,trail=trail,nosimon=nosimon,cng=cng)
def wheels():
    W={k:cabin.offroad(.50,.33,c,20,h) for k,(c,h) in RIMS.items()};W.update(wag=twheel(.76,.40),waf=twheel(.42,.20,16,1),wmon=cabin.offroad(.86,.62,(.80,.81,.83),18,10),wbg=cabin.offroad(.42,.34,(.78,.60,.10),16,8),wng=cabin.offroad(.40,.17,(.55,.56,.58),22,6),wcn=cabin.offroad(.28,.12,(.60,.61,.63),22,5),wjp=cabin.offroad(.40,.23,(.34,.36,.24),20,8));return W

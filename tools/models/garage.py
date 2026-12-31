# The garage and what stands in it: a sports car, a lifted off-roader, an army truck, painted lorries, a Bangladeshi coach and an Indian bus.
# metres, front = +z, x = left (right-hand drive sits at -x); colour slots 1 and 2 are paint; wheels and steering wheel are separate, so that they turn
import math,numpy as np,inspect
import newcar as nc,kit as K,jeep
from kit import M,Rm,smooth
from newcar import ss,out,tyre,BK,DK,CH,SEAT,TR,HEAD,RED,AMB,G
pi=math.pi;W1=(1,1,1);GL=(.05,.065,.075)
_t=nc.tyre
def dry(src,*subs):   # the pressed body of a road car, with other measures and without its wheels
    s=inspect.getsource(src)
    for a,b in subs:assert a in s,a;s=s.replace(a,b)
    ns=dict(nc.__dict__);ns['tyre']=lambda *a,**k:None;exec(s,ns);return ns[src.__name__]
NODASH=(("m.a.append(out(smooth(d.arr(),60),(0,BL-.3,.95)));m.box((0,BL-.13,.63),(.24,.12,.02),(.05,.06,.07),16)","pass"),("m.box((0,HT-.20,cow-.62),(.22,.06,.02),BK,1)","pass"));NOSTEER=("A=np.linspace(0,2*math.pi,15);c0=np.array((-.38,.96,.42))","A=[];c0=np.array((-.38,.96,.42))"),("m.tube(c0,c0+(0,-.09,.20),.03,BK,1,0,6);m.box(c0,(.30,.035,.03),BK,1);","")
def quadp(m,P,c,mt=1,sl=0,o=(0,.8,0)):pm=M();pm.quad(*P,c,mt,sl);m.a.append(out(pm.arr(),o))
def ring(m,c,r,t,col,mt=3,n=20,ax='z',cap=0):
    A=np.linspace(0,2*pi,n+1);f=(lambda a:(c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2])) if ax=='z' else (lambda a:(c[0],c[1]+r*math.sin(a),c[2]+r*math.cos(a)));[m.tube(f(a),f(b),t,col,mt,0,6) for a,b in zip(A[:-1],A[1:])]
def disc(m,c,r,col,s=1,mt=1,n=14,ax='z',sl=0):
    A=np.linspace(0,2*pi,n+1);f=(lambda a:(c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2])) if ax=='z' else (lambda a:(c[0],c[1]+r*math.sin(a),c[2]+r*math.cos(a)));m.raw([p for a,b in zip(A[:-1],A[1:]) for p in(c,f(a),f(b))],(0,0,s) if ax=='z' else (s,0,0),0,col,mt,sl)
# ---------------------------------------------------------------- wheels, outer face towards +x, about their own middle
def wheel(r,w,kind):
    m=M()
    if kind!='sport':import cabin;return cabin.offroad(r,w,*{'mud':((.50,.52,.54),20,8),'army':((.24,.27,.15),20,8),'truck':((.72,.70,.62),24,10),'bus':((.70,.71,.72),24,10)}[kind])
    if kind=='sport':
        _t(m,.0001,0,0,r,w,10,hub=(.16,.165,.18));disc(m,(w*.12,0,0),r*.52,(.30,.31,.33),1,3,22,'x');m.box((w*.17,r*.30,0),(.05,r*.30,r*.52),(.86,.10,.05),1);ring(m,(w*.46,0,0),r*.665,.009,(.86,.10,.05),1,26,'x')
    elif kind in('mud','army'):
        _t(m,.0001,0,0,r,w,6 if kind=='mud' else 5,hub=(.20,.20,.21) if kind=='mud' else (.27,.30,.17));n=22
        if kind=='army':disc(m,(w*.40,0,0),r*.60,(.20,.23,.12),1,1,18,'x');ring(m,(w*.44,0,0),r*.56,.022,(.27,.30,.17),1,18,'x');m.tube((w*.40,0,0),(w*.62,0,0),r*.20,(.27,.30,.17),1,0,10,cap=True);[m.tube((w*.40,r*.36*math.cos(a),r*.36*math.sin(a)),(w*.47,r*.36*math.cos(a),r*.36*math.sin(a)),.018,(.45,.46,.42),1,0,5,cap=True) for a in np.arange(8)*pi/4]
        for k in range(n):   # tread blocks standing out over the edge
            a=k*2*pi/n;s=1 if k%2 else -1;R=Rm(0,-a);
            for u,h in((s*w*.17,.05),(s*w*.44,.035)):c=np.array((u,(r+.004)*math.cos(a),(r+.004)*math.sin(a)));m.box(c,(w*.36 if h==.05 else w*.16,.034,r*2*pi/n*.50),(.05,.05,.053),1,0,Rm(0,a))
    else:
        for x in((0,) if kind=='bus' else (0,)):_t(m,.0001+x,0,0,r,w,8,hub=(.80,.80,.78) if kind=='bus' else (.86,.66,.12))
        for k in range(8):a=k*pi/4;m.tube((w*.30,r*.30*math.cos(a),r*.30*math.sin(a)),(w*.40,r*.30*math.cos(a),r*.30*math.sin(a)),.018,(.75,.12,.08),1,0,6,cap=True)
        m.lathe([(.001,0),(.09,0),(.10,-.06)],(.75,.12,.08),1,0,10) if 0 else m.tube((w*.30,0,0),(w*.52,0,0),r*.17,(.75,.12,.08),1,0,10,cap=True)
    return m.arr()
# ---------------------------------------------------------------- the sports car
def sport():
    f=dry(nc.car,*NODASH,*NOSTEER,(".48,back=.52)",".48,(.34,.045,.04),False,.36)"),("zB=-.24","zB=-.60"),("for z in((.90,zB+.02,-1.06 if not suv else -1.10)):","for z in((.90,zB+.04)):"),("for z in(-.06,-.90):m.box","for z in(-.42,):m.box"),("ledge","ledge"))
    a=f(0,0);P=a[:,:3];y=P[:,1].copy();z=P[:,2].copy();y2=np.interp(y,[0,.2,.335,.79,.91,1.455,1.6],[0,.125,.335,.735,.80,1.185,1.30]);k=ss((z-1.62)/.70);y2=np.where(y>.36,.36+(y2-.36)*(1-.30*k),y2);t=ss((-1.5-z)/.7);y2=y2+.045*t*(y>.7);top=ss((y-.93)/.45);z2=z-.22*top-.20*top*(z<-.4);x2=P[:,0]*(1.075+.02*ss((-z-.8)/.6)*(y<.9)-.05*top)
    a=a.copy();a[:,:3]=np.stack([x2,y2,z2],1);n=a[:,3:6];n[:,1]*=1.12;n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6);m=M();m.a.append(a)
    C=(.05,.05,.055);w=1.0
    # splitter, skirts, diffuser, wing, vents, stripes
    q=M();q.loft([[(x*1.0,.135,2.40-.20*x*x),(x*1.0,.175,2.42-.20*x*x),(x*1.0,.30,1.95)] for x in np.linspace(-.96,.96,11)],C,1,0,False);m.a.append(out(smooth(q.arr(),50),(0,.1,1.5)))
    for s in(-1,1):
        m.box((s*1.0,.18,0),(.10,.11,1.92),C,1);m.box((s*1.045,.20,-.02),(.03,.16,1.8),C,1);m.box((s*.62,1.02,-2.18),(.035,.30,.16),C,1);m.box((s*.95,1.19,-2.25),(.02,.17,.34),C,1)
        quadp(m,[(s*1.0,.46,-.62),(s*1.0,.46,-.86),(s*.965,.70,-.90),(s*.965,.70,-.74)],(.02,.02,.022))
        for i in range(3):m.box((s*.34,.795-.004*i,1.42-i*.10),(.20,.012,.045),(.02,.02,.022),1,0,Rm(0,.12))
        for x in(.36,.50):m.tube((s*x,.29,-2.0),(s*x,.29,-2.36),.048,(.80,.81,.83),3,0,12);m.tube((s*x,.29,-2.355),(s*x,.29,-2.35),.044,(.02,.02,.02),1,0,10,cap=True)
        [(disc(m,(s*x,.585,-2.268-.0+.05*(x-.62)),.082,(.05,.01,.01),-1,1,16),ring(m,(s*x,.585,-2.272+.05*(x-.62)),.066,.017,(.95,.03,.03),15,16)) for x in(.56,.80)]
    m.box((0,1.185,-2.29),(1.94,.035,.27),(.07,.07,.075),1,0,Rm(0,-.17));m.box((0,1.215,-2.42),(1.92,.05,.02),(.07,.07,.075),1);m.box((0,.25,-2.14),(1.45,.14,.34),C,1);m.box((0,.15,-.05),(1.5,.03,3.6),C,1);q=M()
    for x0,x1 in zip(np.linspace(-.62,.62,9)[:-1],np.linspace(-.62,.62,9)[1:]):h=lambda x:.075*(1-abs(x/.62)**3)+.012;Z=lambda x:2.392-.075*x*x;q.quad((x0,.555-h(x0),Z(x0)),(x1,.555-h(x1),Z(x1)),(x1,.555+h(x1),Z(x1)-.03),(x0,.555+h(x0),Z(x0)-.03),(.018,.018,.02),1)
    m.a.append(q.arr());[m.box((x,.555,2.392-.075*x*x),(.010,.11,.008),(.16,.16,.17),1) for x in np.linspace(-.5,.5,15)];[m.box((s*.80,.60,2.245),(.30,.026,.03),(1,1,.95),15,0,Rm(s*.34)) for s in(-1,1)]
    [m.box((x,.17,-2.26),(.012,.10,.20),(.12,.12,.12),1) for x in np.linspace(-.5,.5,7)]
    return m.arr()
STR=lambda m,xs,zy,c:[m.quad((x0,y0+.004,z0),(x1,y0+.004,z0),(x1,y1+.004,z1),(x0,y1+.004,z1),c,1) for x0,x1 in xs for (z0,y0),(z1,y1) in zip(zy[:-1],zy[1:])]
# ---------------------------------------------------------------- the lifted off-roader
def offr():
    f=dry(nc.car,*NODASH,*NOSTEER);a=f(1,0).copy();a[:,1]+=.34;m=M();m.a.append(a);C=(.05,.05,.055);S=(.22,.22,.23)
    for s in(-1,1):
        for z in(1.40,-1.40):   # wide black wings over the wheels
            A=np.linspace(-.30,pi+.30,17);q=M()
            for p,r in zip(A[:-1],A[1:]):f_=lambda t,R,x:(s*x,.66+R*math.sin(t),z+R*math.cos(t));q.quad(f_(p,.50,1.12),f_(r,.50,1.12),f_(r,.60,1.10),f_(p,.60,1.10),C,1);q.quad(f_(p,.60,1.10),f_(r,.60,1.10),f_(r,.56,.86),f_(p,.56,.86),C,1);q.quad(f_(p,.50,1.12),f_(r,.50,1.12),f_(r,.50,.80),f_(p,.50,.80),C,1)
            m.a.append(out(smooth(q.arr(),45),(0,.6,z)));m.tube((s*.30,.52,z),(s*.80,.52,z),.07,S,3,0,8);m.tube((s*.62,.58,z-.10),(s*.66,1.0,z-.22),.045,(.86,.62,.10),1,0,8)
        m.tube((s*1.02,.50,-.82),(s*1.02,.50,.82),.045,S,3,0,8);[m.tube((s*1.02,.50,z),(s*.80,.62,z),.03,S,3,0,6) for z in(-.6,.6)]
    # bull bar, winch, lamps
    m.box((0,.74,2.25),(1.72,.24,.22),C,1);m.tube((-.36,.78,2.37),(.36,.78,2.37),.075,(.35,.35,.36),3,0,10);m.box((0,.72,2.39),(.24,.10,.04),(.75,.12,.08),1)
    for s in(-1,1):m.tube((s*.46,.80,2.35),(s*.40,1.36,2.29),.032,C,3,0,8);m.tube((s*.70,.84,2.31),(s*.62,1.18,2.27),.028,C,3,0,8);m.tube((s*.62,1.18,2.27),(s*.40,1.20,2.31),.028,C,3,0,8);m.tube((s*.22,1.24,2.27),(s*.22,1.24,2.37),.105,C,1,0,14,cap=True);m.tube((s*.22,1.24,2.37),(s*.22,1.24,2.38),.088,(1,1,.92),15,0,14,cap=True);m.box((s*.62,.72,2.38),(.09,.13,.05),(.80,.12,.08),1)
    m.tube((-.40,1.36,2.29),(.40,1.36,2.29),.032,C,3,0,8);m.box((0,.74,-2.26),(1.7,.22,.24),C,1);m.box((0,.74,2.12),(1.5,.20,.30),C,1)
    # snorkel, rack with a bar of lamps, bags, spare wheel, ladder
    m.tube((-.98,1.02,1.20),(-.98,1.30,1.02),.045,C,1,0,8);m.tube((-.98,1.30,1.02),(-.80,2.10,.42),.045,C,1,0,8);m.box((-.80,2.20,.44),(.12,.17,.15),C,1)
    y=2.22
    for s in(-1,1):m.tube((s*.68,y,.30),(s*.68,y,-1.9),.024,C,3,0,6);m.tube((s*.68,y+.17,.30),(s*.68,y+.17,-1.9),.024,C,3,0,6);[m.tube((s*.68,y-.10,z),(s*.68,y+.17,z),.020,C,3,0,5) for z in(.30,-.43,-1.16,-1.9)]
    for z in np.linspace(.30,-1.9,9):m.tube((-.68,y,z),(.68,y,z),.016,C,3,0,5)
    for z in(.30,-1.9):m.tube((-.68,y+.17,z),(.68,y+.17,z),.024,C,3,0,6)
    m.box((0,y+.12,.38),(1.30,.13,.09),C,1);[m.box((x,y+.12,.428),(.115,.095,.012),(1,1,.92),15) for x in np.linspace(-.56,.56,9)]
    m.box((-.30,y+.17,-.50),(.55,.28,.80),(.30,.34,.20),33);m.box((.34,y+.13,-.55),(.50,.20,.66),(.70,.30,.12),33);m.box((.05,y+.14,-1.40),(.95,.22,.60),(.22,.30,.44),33);[m.box((x,y+.15,-1.40),(.04,.24,.62),(.06,.05,.05),1) for x in(-.25,.35)]
    b=wheel(.46,.30,'mud');b=b.copy();P=b[:,:3].copy();N=b[:,3:6].copy();b[:,0],b[:,2]=P[:,2],-P[:,0];b[:,3],b[:,5]=N[:,2],-N[:,0];b[:,:3]+=(.12,1.36,-2.40);m.a.append(b);m.box((.12,1.36,-2.24),(.20,.20,.16),C,1)
    for x in(-.52,-.78):m.tube((x,.86,-2.34),(x,2.20,-1.96),.018,C,3,0,5)
    for k in range(6):u=(k+.5)/6;m.tube((-.52,.86+1.34*u,-2.34+.38*u),(-.78,.86+1.34*u,-2.34+.38*u),.015,C,3,0,5)
    return m.arr()
# ---------------------------------------------------------------- the army truck
def blob(r,c,R):n=9;A=np.sort(r.uniform(0,2*pi,n));q=R*r.uniform(.62,1.15,n);return[(c[0]+q[i]*math.cos(A[i])*1.35,c[1]+q[i]*math.sin(A[i])*.8) for i in range(n)]
def camo(m,r,f,x0,x1,y0,y1,n,o,R=.24,keep=lambda x,y:True):   # blots lying on a face; f(x,y) -> place
    for k in range(n):
        c=(r.uniform(x0,x1),r.uniform(y0,y1));B=[(np.clip(a,x0,x1),np.clip(b,y0,y1)) for a,b in blob(r,c,R*r.uniform(.6,1.2))]
        if not keep(*c):continue
        T=[];cc=f(np.clip(c[0],x0,x1),np.clip(c[1],y0,y1))
        for a,b in zip(B,B[1:]+B[:1]):T+=[cc,f(*a),f(*b)]
        T=np.array(T,float);nn=np.cross(T[1]-T[0],T[2]-T[0]);nn/=max(np.linalg.norm(nn),1e-9);nn=nn if nn@np.array(o)>0 else -nn;m.raw(T+nn*.004*(1+k%3),nn,0,((.10,.12,.06),(.30,.24,.13),(.055,.06,.045))[k%3],1)
def mili():
    r=np.random.default_rng(12);m=M();O=(.30,.35,.18);D=(.13,.15,.08);H=1.05
    def slab(pts,x,c=O):   # a side outline (z,y), drawn out across the car
        P=[np.array((z,y)) for z,y in pts];o=np.mean(P,0)
        for a,b in zip(P,P[1:]+P[:1]):quadp(m,[(-x,a[1],a[0]),(x,a[1],a[0]),(x,b[1],b[0]),(-x,b[1],b[0])],c,1,0,(0,o[1],o[0]))
        for s in(-1,1):
            for a,b in zip(P,P[1:]+P[:1]):pm=M();pm.raw([(s*x,o[1],o[0]),(s*x,a[1],a[0]),(s*x,b[1],b[0])],(s,0,0),0,c,1);m.a.append(pm.arr())
    m.box((0,.72,0),(1.30,.42,4.2),D,1);[m.box((s*.45,.64,0),(.12,.14,4.62),D,1) for s in(-1,1)];m.box((0,.62,-.05),(1.6,.16,1.9),D,1)
    slab([(2.10,1.02),(2.10,1.10),(.90,1.30),(.90,1.0)],H);slab([(.90,.66),(.90,.84),(-1.00,.84),(-1.00,.66)],H-.02);[m.box((s*(H-.045),1.06,-.05),(.05,.48,1.90),O,1) for s in(-1,1)];slab([(-1.00,1.0),(-1.00,1.32),(-2.22,1.32),(-2.22,1.0)],H)
    for s in(-1,1):   # wings over the wheels
        m.box((s*.97,1.0,2.02),(.18,.10,.22),O,1);m.box((s*.90,.90,-2.12),(.32,.24,.20),O,1)
        for z in(1.42,-1.52):m.tube((s*.40,.50,z),(s*.80,.50,z),.09,D,1,0,8);m.tube((s*.55,.56,z-.16),(s*.62,1.0,z-.10),.05,(.10,.10,.10),1,0,7)
    m.box((0,.90,2.14),(1.24,.40,.10),O,1);[m.box((x,.92,2.20),(.075,.28,.03),(.02,.025,.02),1) for x in np.linspace(-.42,.42,7)]
    for s in(-1,1):m.tube((s*.80,.98,2.10),(s*.80,.98,2.17),.105,D,1,0,14,cap=True);m.tube((s*.80,.98,2.17),(s*.80,.98,2.18),.088,(1,1,.92),15,0,14,cap=True);m.box((s*.98,.98,2.15),(.09,.08,.04),AMB,15);m.box((s*.80,1.14,2.13),(.30,.03,.16),D,1);m.box((s*.90,1.06,-2.235),(.12,.12,.02),(.85,.05,.05),15)
    m.box((0,.64,2.24),(1.96,.22,.18),D,1);[m.tube((s*.62,.64,2.32),(s*.62,.64,2.41),.045,(.55,.10,.06),1,0,8) for s in(-1,1)];m.box((0,.66,-2.30),(1.90,.18,.14),D,1)
    # cab: two flat screens, posts, roof, sloping back
    y0,y1=1.30,1.86;zf0,zf1=.88,.62;x0,x1=H-.05,.90;g=M()
    def pane(P,al):g.quad(*P,(al,.5,.5),G)
    for s in(-1,1):pane([(s*.05,y0+.03,zf0),(s*(x0-.08),y0+.03,zf0),(s*(x1-.06),y1-.04,zf1),(s*.05,y1-.04,zf1)],.20)
    def bar(a,b,w=.05,c=O):m.tube(a,b,w,c,1,0,6)
    bar((0,y0,zf0),(0,y1,zf1),.035)
    for s in(-1,1):
        for (za,zb) in((zf0,zf1),(-.10,-.10),(-1.0,-.92)):bar((s*x0,y0,za),(s*x1,y1,zb),.045)
        bar((s*x1,y1,zf1),(s*x1,y1,-.92),.045);pane([(s*x0,y0+.02,-.06),(s*x0,y0+.02,zf0-.06),(s*x1,y1-.04,zf1-.06),(s*x1,y1-.04,-.06)],.34);pane([(s*x0,y0+.02,-.96),(s*x0,y0+.02,-.14),(s*x1,y1-.04,-.14),(s*x1,y1-.04,-.88)],.45)
        for a,b in((-.08,.84),(-.98,-.12)):   # doors with their pressed cross and handle
            X=s*(H-.008);[m.box((X,y,(a+b)/2),(.02,.035,b-a-.06),D,1) for y in(.74,1.24)];[m.box((X,.99,z),(.02,.50,.03),D,1) for z in(a+.03,b-.03)];m.tube((X,.78,a+.10),(X,1.20,b-.10),.018,D,1,0,5);m.tube((X,1.20,a+.10),(X,.78,b-.10),.018,D,1,0,5);m.box((X+s*.02,1.10,a+.12),(.03,.04,.12),(.05,.05,.05),1)
        m.tube((s*1.0,1.36,.80),(s*1.24,1.44,.86),.016,D,1,0,5);m.box((s*1.26,1.48,.86),(.17,.24,.05),D,1);m.box((s*1.26,1.48,.832),(.14,.20,.008),(.72,.78,.82),16)
    bar((-x0,y0,zf0),(x0,y0,zf0),.045);bar((-x1,y1,zf1),(x1,y1,zf1),.045)
    quadp(m,[(-x1,y1+.03,zf1+.02),(x1,y1+.03,zf1+.02),(x1,y1+.05,-.94),(-x1,y1+.05,-.94)],O,33);quadp(m,[(-x1,y1,zf1),(x1,y1,zf1),(x1,y1+.01,-.94),(-x1,y1+.01,-.94)],D,1,0,(0,3,0));bk=lambda x,t:(x,y1+.05-(y1+.05-1.33)*t,-.94-1.26*t);quadp(m,[(-x1,*bk(0,0)[1:]),(x1,*bk(0,0)[1:]),(H-.03,*bk(0,1)[1:]),(-H+.03,*bk(0,1)[1:])],O,33)
    for s in(-1,1):pm=M();pm.raw([(s*x1,y1+.05,-.94),(s*(H-.03),1.33,-.94),(s*(H-.03),1.33,-2.20)],(s,.2,0),0,O,33);m.a.append(pm.arr())
    camo(m,r,lambda x,z:(x,1.10+(2.10-z)/1.20*.20,z),-H,H,.92,2.08,11,(0,1,0));camo(m,r,lambda x,z:(x,y1+.035,z),-x1,x1,-.9,.58,10,(0,1,0));camo(m,r,lambda x,t:(x*(x1+(H-.03-x1)*t),*bk(0,t)[1:]),-.98,.98,.04,.96,9,(0,1,-.4),.20)
    for s in(-1,1):camo(m,r,lambda z,y:(s*(H-.018),y,z),-.98,.86,.70,1.28,9,(s,0,0),.17);camo(m,r,lambda z,y:(s*(H+.002),y,z),-2.2,-1.02,1.01,1.31,5,(s,0,0),.13);camo(m,r,lambda z,y:(s*(H+.002),y,z),.95,1.9,1.02,1.12,3,(s,0,0),.10)
    # inside: floor, dash, seats, column
    m.box((0,.80,-.05),(1.9,.05,1.9),D,1);
    for x,z in((-.46,-.20),(.46,-.20),(-.46,-.88),(.46,-.88)):__import__('cabin').seat(m,x,1.02,z,.52,(.30,.32,.19),back=.50)
    m.box((0,1.02,-.4),(.36,.40,1.6),D,1)
    # outside gear
    m.tube((-.95,1.26,1.10),(-.95,2.05,1.02),.055,D,1,0,8);m.tube((-.95,2.05,1.02),(-.95,2.16,1.02),.085,D,1,0,10,cap=True)
    for s in(-1,1):[m.box((s*1.02,1.12,-1.98+k*.24) if 0 else (s*(.60-k*.26),.96,-2.33),(.22,.42,.15),(.24,.28,.14),1) for k in range(1)];m.tube((s*.98,1.34,-2.10),(s*1.04,3.5,-2.55),.010,(.06,.06,.06),1,0,4)
    m.tube((.70,1.36,1.90),(.70,1.40,1.0),.018,(.42,.30,.18),1,0,5);m.box((.70,1.365,1.92),(.17,.02,.22),(.16,.17,.15),3)
    b=wheel(.46,.30,'army').copy();P=b[:,:3].copy();N=b[:,3:6].copy();b[:,0],b[:,2]=P[:,2],-P[:,0];b[:,3],b[:,5]=N[:,2],-N[:,0];b[:,:3]+=(0,1.16,-2.40);m.a.append(b)
    K.sign(m,'@mno',(0,.64,2.336),.62,.17,0,mat=38);[K.sign(m,'@mno',(s*(H+.010),1.17,-1.60),.70,.19,s*pi/2,mat=38) for s in(-1,1)]
    m.a.append(g.arr());a=m.arr().copy();w=(np.abs(a[:,8:11]-np.array(O))<1e-4).all(1);a[w,8:11]=1;a[w,12]=1;return a
# ---------------------------------------------------------------- painted lorries
def flower(m,f,r,c,n=8,s=1):   # flower of paint on a flat face; f(u,v) -> place, s: which way it looks
    P=np.array(f(0,0),float);nn=np.cross(np.array(f(1,0),float)-P,np.array(f(0,1),float)-P);nn=nn/np.linalg.norm(nn)*s
    def poly(Q,col,o):T=[];cc=np.mean([f(*q) for q in Q],0);[T.extend([cc,f(*a),f(*b)]) for a,b in zip(Q,Q[1:]+Q[:1])];m.raw(np.array(T,float)+nn*o,nn,0,col,1)
    for k in range(n):a=k*2*pi/n;u,v=math.cos(a),math.sin(a);poly([(r*(u*t-v*w),r*(v*t+u*w)) for t,w in((.22,0),(.55,.20),(.86,.16),(1,0),(.86,-.16),(.55,-.20))],c,.004)
    poly([(r*.30*math.cos(a),r*.30*math.sin(a)) for a in np.arange(9)*2*pi/9],(.98,.86,.20),.007);poly([(r*.14*math.cos(a),r*.14*math.sin(a)) for a in np.arange(7)*2*pi/7],(.60,.10,.08),.010)
PAL=[(.90,.16,.12),(.98,.74,.12),(.10,.46,.30),(.12,.34,.66),(.92,.44,.12),(.80,.20,.46)]
def cab(m,g,z0,W=1.16):
    """the forward cab of a lorry between z0 and z0+1.95: rounded corners, a painted face, a sun board, seats"""
    L=1.95;zF=z0+L;yb,yw,yt=.92,1.86,2.78;q=M();n=9
    def out_(t,y):   # outline of the cab seen from above
        X=[(-1,0),(-1,.55),(-1,.86),(-.97,.95),(-.86,.995),(-.5,1.005),(0,1.01),(.5,1.005),(.86,.995),(.97,.95),(1,.86),(1,.55),(1,0)];x,z=X[t];k=ss((y-yw)/(yt-yw));return(x*W*(1-.05*k),y,z0+z*L-(z>.5)*.16*k)
    for ya,yb_ in((yb,1.15),(1.15,1.5),(1.5,yw)):
        for t in range(12):q.quad(out_(t,ya),out_(t+1,ya),out_(t+1,yb_),out_(t,yb_),W1,3,1)
    for t in range(12):q.quad(out_(t,yt-.02),out_(t+1,yt-.02),tuple(np.array(out_(t+1,yt))*(.90,1,1)+(0,.10,-.04*(zF-out_(t+1,yt)[2]<.3))),tuple(np.array(out_(t,yt))*(.90,1,1)+(0,.10,-.04)),W1,3,1)
    T=[tuple(np.array(out_(t,yt))*(.90,1,1)+(0,.10,-.04)) for t in range(13)];c=(0,yt+.13,z0+L*.5);q.raw([p for a,b in zip(T,T[1:]+T[:1]) for p in(c,a,b)],(0,1,0),0,W1,3,1);q.quad((-W,yb,z0),(W,yb,z0),(W*.95,yt,z0),(-W*.95,yt,z0),W1,3,1);q.quad((-W*.95,yt-.02,z0),(W*.95,yt-.02,z0),T[12],T[0],W1,3,1);m.a.append(out(smooth(q.arr(),50),(0,1.8,z0+.9)))
    pane=lambda P,al:g.quad(*P,(al,.5,.5),G)
    for t in range(4,8):pane([out_(t,yw+.03),out_(t+1,yw+.03),out_(t+1,yt-.06),out_(t,yt-.06)],.14)
    for a,b in((3,4),(8,9),(2,3),(9,10)):quadp(m,[out_(a,yw),out_(b,yw),out_(b,yt),out_(a,yt)],W1,3,1,(0,2.3,z0+1))
    m.tube(tuple(np.array(out_(6,yw))),tuple(np.array(out_(6,yt))),.022,BK,1,0,5)
    for s,t0 in((-1,0),(1,12)):
        f=lambda u,y:(s*W*(1-.05*ss((y-yw)/(yt-yw)))*1.001,y,z0+u*L);pane([f(.32,yw+.02),f(.84,yw+.02),f(.80,yt-.10),f(.32,yt-.10)],.28)
        for a,b,c_,d in((0,.32,yw,yt),(.32,.86,yt-.10,yt)):quadp(m,[f(a,c_),f(b,c_),f(b,d),f(a,d)],W1,3,1,(0,2.3,z0+1))
        for u in(.30,.86):m.box(tuple(np.array(f(u,1.38))+(s*.004,0,0)),(.008,.92,.014),(.10,.10,.10),1)
        m.box(tuple(np.array(f(.40,1.72))+(s*.015,0,0)),(.03,.035,.16),CH,3);m.tube(f(.98,2.5),tuple(np.array(f(1.06,2.56))+(s*.26,0,0)),.018,CH,3,0,5);m.box(tuple(np.array(f(1.06,2.36))+(s*.27,0,0)),(.20,.42,.06),BK,1);m.box(tuple(np.array(f(1.045,2.36))+(s*.27,0,0)),(.17,.38,.01),(.72,.78,.82),16)
        flower(m,lambda u,v:(s*W*1.002,1.38+v,z0+1.0-u*s),.20,PAL[1],8,1 if s>0 else 1);[m.quad(f(.02,y),f(.94,y),f(.94,y+.05),f(.02,y+.05),c,1) if s>0 else m.quad(f(.94,y),f(.02,y),f(.02,y+.05),f(.94,y+.05),c,1) for y,c in((1.05,PAL[0]),(1.11,PAL[1]),(1.17,PAL[2]))] if 0 else None
    # face: grille, lamps, bumper, painted eyes of flowers, sun board with a fringe of tassels
    zf=lambda x:zF+.012-.03*(abs(x)/W)**4;m.box((0,1.42,zF+.02),(1.34,.42,.05),(.08,.08,.085),1);[m.box((0,1.27+k*.075,zF+.05),(1.30,.028,.03),CH,3) for k in range(5)];m.box((0,1.42,zF+.055),(.34,.18,.03),PAL[0],1);disc(m,(0,1.42,zF+.075),.07,PAL[1],1,1,16)
    for s in(-1,1):
        m.box((s*.88,1.40,zF+.0),(.38,.30,.06),(.08,.08,.085),1)
        for x in(.78,.97):m.tube((s*x,1.40,zF+.02),(s*x,1.40,zF+.055),.085,CH,3,0,14,cap=True);m.tube((s*x,1.40,zF+.055),(s*x,1.40,zF+.062),.070,(1,1,.94),15,0,14,cap=True)
        m.box((s*1.10,1.14,zF-.03),(.10,.12,.10),AMB,15);flower(m,lambda u,v:(s*.86+u,1.70+v,zF+.012),.11,PAL[(0 if s>0 else 3)],7)
    m.box((0,.86,zF+.10),(2.36,.30,.20),(.90,.90,.88),1);[m.box((-1.05+k*.30,.86,zF+.205),(.15,.30,.012),PAL[0] if k%2 else (.08,.08,.08),1) for k in range(8)];m.box((0,.66,zF+.02),(1.9,.12,.12),BK,1)
    m.box((0,yt+.06,zF+.16),(2.30,.05,.42),PAL[3],1,0,Rm(0,.16));[m.box((-1.12+k*.098,yt-.045,zF+.35),(.05,.10,.01),PAL[k%6],1) for k in range(24)]
    m.box((0,yt+.30,zF-.10),(2.30,.46,.08),PAL[1],1);m.box((0,yt+.30,zF-.052),(2.20,.36,.02),(.06,.06,.07),1);[m.ball((-1.10+k*.22,yt+.56,zF-.10),.045,PAL[k%6],23,0,7) for k in range(11)]
    for s in(-1,1):m.tube((s*.80,yt+.10,zF-.4),(s*.80,yt+.10,zF-.05),.035,CH,3,0,7);m.lathe([(.10,0),(.05,.10),(.03,.22)],CH,3,0,12,(0,0,0)) if 0 else None
    # rubber round the glass, wipers, seams, steps, flares over the wheels, lamps, plate, handles
    RB=(.03,.03,.032);LG=(.36,.35,.33)
    m.box((0,yw+.015,zF-.01),(2.06,.05,.05),RB,23);m.box((0,yt-.05,zF-.11),(1.96,.05,.05),RB,23)
    for s in(-1,1):
        m.tube((s*1.045,yw,zF-.06),(s*1.0,yt-.05,zF-.18),.024,RB,23,0,6);m.tube((s*.22,yw+.03,zF+.045),(s*.74,yw+.085,zF+.03),.010,RB,1,0,5);m.tube((s*.40,yw+.05,zF+.035),(s*.96,yw+.125,zF+.0),.013,RB,1,0,5);m.ball((s*.22,yw+.02,zF+.04),.026,RB,1,0,6)
        A=np.linspace(-.22,pi+.22,15);q=M()
        for p_,r_ in zip(A[:-1],A[1:]):f_=lambda t,R,x:(s*x,.52+R*math.sin(t),z0+.85+R*math.cos(t));q.quad(f_(p_,.60,1.235),f_(r_,.60,1.235),f_(r_,.70,1.225),f_(p_,.70,1.225),RB,23);q.quad(f_(p_,.60,1.235),f_(r_,.60,1.235),f_(r_,.60,.92),f_(p_,.60,.92),RB,23);q.quad(f_(p_,.70,1.225),f_(r_,.70,1.225),f_(r_,.70,1.15),f_(p_,.70,1.15),RB,23)
        m.a.append(out(smooth(q.arr(),40),(0,.52,z0+.85)));m.box((s*1.08,.62,z0+1.72),(.20,.05,.36),(.40,.41,.42),3);m.box((s*1.06,.86,z0+1.72),(.20,.05,.34),(.40,.41,.42),3);m.tube((s*1.185,1.45,z0+.60),(s*1.175,2.05,z0+.60),.016,CH,3,0,6)
        m.box((s*.64,.87,zF+.207),(.20,.12,.02),(1,1,.94),15);m.box((s*1.17,1.98,z0+1.12),(.02,.035,1.02),RB,23);[m.box((s*1.168,y_,z0+.31),(.03,.10,.03),RB,1) for y_ in(1.2,1.65)]
        m.box((s*1.045,2.28,zF-.16),(.09,.98,.11),LG,1);m.box((s*1.085,1.40,z0+1.05),(.05,.86,1.10),LG,1);m.box((s*1.03,1.62,z0+1.1),(.07,.05,.50),RB,1);m.box((s*1.04,2.72,z0+1.0),(.08,.10,1.7),LG,1)
    m.box((0,2.74,zF-.20),(2.0,.12,.12),LG,1);m.box((0,2.80,z0+.95),(2.06,.03,1.6),LG,1);None
    K.sign(m,'@jplate',(0,.87,zF+.214),.52,.13,0,mat=38);m.tube((-1.02,yt+.05,zF-.3),(-1.06,yt+.95,zF-.55),.007,RB,1,0,4);None
    # inside
    m.box((0,1.0,z0+.95),(2.2,.08,1.8),BK,1);None
    for x,w in((-.56,.56),(.42,1.05)):__import__('cabin').seat(m,x,1.47,z0+.60,w,(.52,.15,.12),back=.62,head=w<1)
    None
def chassis(m,z0,z1,ax):
    for s in(-1,1):m.box((s*.42,.80,(z0+z1)/2),(.12,.24,z1-z0),BK,1);[m.box((s*1.06,.78,z-.72),(.42,.62,.03),BK,1) for z in ax[1:]]
    q=M();q.tube((1.0,.66,-.55),(1.0,.66,.65),.27,(.62,.63,.65),3,0,18);m.a.append(q.arr());[disc(m,(1.0,.66,z_),.27,(.55,.56,.58),1 if z_>0 else -1,3,18) for z_ in(-.55,.65)];[m.tube((1.0,.66,z_),(1.0,.66,z_+.05),.278,BK,23,0,18) for z_ in(-.32,.38)];m.tube((1.02,.90,.45),(1.02,.99,.45),.05,CH,3,0,10,cap=True)
    m.box((-1.0,.68,.62),(.36,.36,.52),(.07,.07,.075),1);m.box((-1.0,.87,.62),(.38,.03,.54),(.16,.16,.17),1);m.tube((-.92,.60,-.55),(-.92,.60,.20),.12,(.10,.10,.105),3,0,12);m.tube((-.86,.46,1.4),(-.86,.46,-1.35),.045,(.30,.27,.24),3,0,8);m.tube((-.86,.46,-1.35),(-1.12,.44,-1.55),.045,(.30,.27,.24),3,0,8)
    m.tube((0,.56,ax[0]-.6),(0,.52,ax[1]),.06,(.13,.13,.14),1,0,8);m.ball((0,.50,ax[1]),.19,(.11,.11,.115),1,0,9)
    for s in(-1,1):
        for y_ in(.52,.80):m.tube((s*1.17,y_,ax[1]+.95),(s*1.17,y_,ax[1]+1.75),.022,(.72,.73,.75),3,0,6)
        for z_ in(ax[1]+1.05,ax[1]+1.65):m.box((s*1.14,.80,z_),(.04,.62,.05),BK,1)
        A=np.linspace(-.05,pi+.05,13);fq=M()
        for p_,r_ in zip(A[:-1],A[1:]):f_=lambda t,R,x:(s*x,.50+R*math.sin(t),ax[1]+R*math.cos(t));fq.quad(f_(p_,.58,1.20),f_(r_,.58,1.20),f_(r_,.58,.84),f_(p_,.58,.84),(.05,.05,.053),23)
        m.a.append(out(smooth(fq.arr(),40),(0,.5,ax[1])))
    for z in ax:m.tube((-.95,.50,z),(.95,.50,z),.09,BK,1,0,8);[m.box((s*.62,.58,z),(.09,.09,1.1),(.18,.17,.16),1) for s in(-1,1)]
def tail(m,z,y=1.0):
    for s in(-1,1):m.box((s*.96,y,z-.02),(.34,.16,.04),BK,1);m.box((s*1.04,y,z-.045),(.14,.12,.02),(.95,.04,.04),15);m.box((s*.88,y,z-.045),(.12,.12,.02),AMB,15)
    m.box((0,.74,z+.02),(2.2,.14,.10),(.90,.90,.88),1);[m.box((-1.0+k*.29,.74,z-.032),(.145,.14,.01),PAL[0],1) for k in range(0,8,2)]
def truck():   # open lorry with painted plank sides and a load of sacks under a net of rope
    m=M();g=M();r=np.random.default_rng(5);z0=2.25;cab(m,g,z0);chassis(m,-4.2,2.2,(3.10,-2.55));Y0,Y1,z1,W=1.10,2.22,2.10,1.22;L0=-4.35
    m.box((0,Y0,(z1+L0)/2),(W*2,.12,z1-L0),(.42,.28,.17),5)
    for s in(-1,1):
        n=5;h=(Y1-Y0-.08)/n
        for k in range(n):m.box((s*W,Y0+.06+h*(k+.5),(z1+L0)/2),(.05,h*.93,z1-L0),W1,1,1 if k!=2 else 2)
        for z in np.linspace(L0+.05,z1-.05,8):m.box((s*(W+.04),(Y0+Y1)/2+.05,z),(.05,Y1-Y0+.14,.09),PAL[1],1)
        for i,z in enumerate(np.linspace(L0+.05,z1-.05,8)[:-1]+.46):
            if i in(0,6):flower(m,lambda u,v:(s*(W+.030),1.66+v,z-u*s),.34,PAL[(i*2)%6],10)
        m.box((s*W,Y1+.05,(z1+L0)/2),(.10,.07,z1-L0+.05),PAL[0],1);[m.box((s*(W+.035),Y0+.02,L0+.1+k*.215),(.012,.12,.11),PAL[k%6],1) for k in range(30)]
    m.box((0,(Y0+Y1)/2+.35,z1),(W*2,1.85,.06),W1,1,1);flower(m,lambda u,v:(u,2.62+v,z1+.035),.22,PAL[1],9)
    m.box((0,(Y0+Y1)/2,L0),(W*2,Y1-Y0,.06),W1,1,1);[flower(m,lambda u,v:(x-u,1.78+v,L0-.034),.24,PAL[j],9) for x,j in((-.85,0),(.85,3))]
    for iy in range(3):   # sacks
        for iz in range(9):
            for ix in range(4):
                if iy==2 and(iz in(0,8) or r.random()<.12):continue
                q=M();q.ball((0,0,0),1,tuple(np.array((.78,.70,.52))*r.uniform(.82,1.06)),33,0,6);a=smooth(q.arr(),80);a=a.copy();a[:,:3]=np.sign(a[:,:3])*np.abs(a[:,:3])**.72*(.31,.19,.36)+(-.88+ix*.587+r.normal()*.02,Y0+.25+iy*.36+r.normal()*.01,L0+.52+iz*.66+r.normal()*.03);m.a.append(a)
    for z in np.linspace(L0+.7,z1-.7,6):m.tube((-W,Y1+.08,z),(-.5,2.44,z),.014,(.30,.24,.14),1,0,4);m.tube((-.5,2.44,z),(.5,2.44,z),.014,(.30,.24,.14),1,0,4);m.tube((.5,2.44,z),(W,Y1+.08,z),.014,(.30,.24,.14),1,0,4)
    for s_ in(-1,1):
        m.box((s_*(W+.03),(Y0+Y1)/2,L0),(.10,Y1-Y0+.22,.12),(.42,.43,.45),3);m.tube((s_*(W-.12),Y1-.10,L0-.05),(s_*(W+.03),Y1-.42,L0-.09),.014,CH,3,0,5);m.box((s_*(W-.30),Y0+.02,L0-.05),(.16,.08,.06),(.42,.43,.45),3);m.box((s_*.96,.42,L0+.5),(.52,.50,.02),(.03,.03,.032),23);[m.tube((s_*(W+.07),Y0-.04,z_),(s_*(W+.07),Y0+.04,z_),.018,CH,3,0,5) for z_ in np.linspace(L0+.4,z1-.4,7)]
    tail(m,L0-.05,.96);K.sign(m,'@tk2',(0,1.32,L0-.036),1.9,.24,pi,mat=38);m.a.append(g.arr());return m.arr()
def truckc():   # covered van: a box of folded steel, doors behind with locking bars
    m=M();g=M();z0=2.25;cab(m,g,z0);chassis(m,-4.4,2.2,(3.10,-2.65));L0,z1,W,Y0,Y1=-4.6,2.08,1.24,1.08,3.42;ST=(.70,.71,.73);RB=(.03,.03,.032);w=W-.035
    m.box((0,(Y0+Y1)/2,(L0+z1)/2),((w-.02)*2,Y1-Y0-.06,z1-L0-.06),W1,3,2);m.box((0,Y1-.01,(L0+z1)/2),(W*2-.06,.04,z1-L0-.04),W1,3,2);[m.box((0,Y1+.014,z),(W*2-.1,.018,.05),W1,3,2) for z in np.arange(L0+.4,z1,.62)]
    # folds of the sides and of the front
    def folds(f,x0,x1,o,st=.24):
        n=int((x1-x0)/st);e=(x1-x0)/n
        for i in range(n):
            a=x0+i*e;P=[(a,0),(a+e*.34,0),(a+e*.46,.034),(a+e*.88,.034),(a+e,0)]
            for (u0,d0),(u1,d1) in zip(P[:-1],P[1:]):quadp(m,[f(u0,Y0+.14,d0),f(u1,Y0+.14,d1),f(u1,Y1-.13,d1),f(u0,Y1-.13,d0)],W1,3,2,o)
    for s in(-1,1):
        folds(lambda u,y,d:(s*(w+d),y,u),L0+.10,-3.72,(0,2.2,-4));folds(lambda u,y,d:(s*(w+d),y,u),1.30,z1-.10,(0,2.2,1.6));q=lambda u,y,d:(s*(w+d),y,u)
        for lo,hi in((Y0+.14,1.98),(2.70,Y1-.13)):
            n=int(4.98/.24)
            for i in range(n):
                a=-3.70+i*5./n;e=5./n;P=[(a,0),(a+e*.34,0),(a+e*.46,.034),(a+e*.88,.034),(a+e,0)]
                for (u0,d0),(u1,d1) in zip(P[:-1],P[1:]):quadp(m,[q(u0,lo,d0),q(u1,lo,d1),q(u1,hi,d1),q(u0,hi,d0)],W1,3,2,(0,2.2,-1.2))
        m.box((s*(w+.008),2.34,-1.2),(.03,.74,5.02),W1,3,2);m.box((s*W,Y0+.07,(L0+z1)/2),(.07,.16,z1-L0),PAL[0],3);m.box((s*W,Y1-.06,(L0+z1)/2),(.07,.14,z1-L0),PAL[1],3)
        for z in(L0+.05,z1-.05):m.box((s*W,(Y0+Y1)/2,z),(.09,Y1-Y0,.10),ST,3)
        for y in(Y0+.05,Y1-.05):
            for z in(L0+.05,z1-.05):m.box((s*W,y,z),(.12,.13,.13),(.42,.43,.45),3)
        [m.box((s*(W+.042),Y0+.07,z),(.008,.06,.26),(.95,.95,.92) if k%2 else (.90,.06,.05),15 if 0 else 1) for k,z in enumerate(np.arange(L0+.35,z1-.2,.52))];[m.box((s*(W+.05),Y1-.05,z),(.03,.05,.09),AMB,15) for z in(-4.3,-1.2,1.8)]
        [flower(m,lambda u,v:(s*(W+.006),1.60+v,z-u*s),.17,PAL[j],8) for z,j in((-3.9,0),(1.62,3))] if 0 else None
    folds(lambda u,y,d:(u,y,z1-.03+d),-W+.08,W-.08,(0,2.2,0))
    # doors
    for s in(-1,1):
        x0,x1=s*.025,s*(W-.07);c=(x0+x1)/2;m.box((c,(Y0+Y1)/2+.02,L0-.005),(abs(x1-x0),Y1-Y0-.16,.05),W1,3,2);[m.box((c,y,L0-.036),(abs(x1-x0)-.10,.20,.016),W1,3,2) for y in np.arange(Y0+.55,Y1-.15,.42) if not 2.45<y<2.98 and y>1.55]
        m.tube((s*.022,Y0+.1,L0-.02),(s*.022,Y1-.06,L0-.02),.012,RB,23,0,5)
        for x in(.20,.74):
            m.tube((s*x,Y0+.05,L0-.075),(s*x,Y1-.03,L0-.075),.017,ST,3,0,8);[m.box((s*x,y,L0-.055),(.09,.08,.05),(.45,.46,.48),3) for y in(Y0+.10,1.85,2.42,Y1-.08)];m.tube((s*x,1.72,L0-.085),(s*(x+.30 if x<.5 else x-.26),1.70,L0-.085),.013,ST,3,0,6);m.box((s*(x+.28 if x<.5 else x-.24),1.70,L0-.06),(.05,.09,.05),(.45,.46,.48),3)
        [m.box((s*(W-.02),y,L0-.03),(.13,.12,.07),(.45,.46,.48),3) for y in(1.35,2.0,2.65,3.2)];[m.box((s*x,Y0-.0,L0-.045),(.24,.055,.01),((.90,.06,.05),(.95,.95,.92))[k%2],1) for k,x in enumerate((.15,.41,.67,.93))];m.box((s*.95,Y1-.04,L0-.05),(.10,.05,.03),(.95,.04,.04),15)
        m.box((s*.96,.42,L0+.55),(.52,.50,.02),RB,23)
    m.box((0,Y1-.03,L0-.02),(W*2,.10,.07),ST,3);m.box((0,Y0+.03,L0-.02),(W*2,.10,.08),ST,3);tail(m,L0-.06,.90);K.sign(m,'@tk2',(0,1.40,L0-.10),1.5,.19,pi,mat=38);m.box((0,1.40,L0-.093),(1.54,.23,.01),BK,1);m.a.append(g.arr());return m.arr()
# ---------------------------------------------------------------- the two coaches
BUSN=("A=np.linspace(0,2*math.pi,15);c0=np.array((-.62,1.74,F-.88))","A=[];c0=np.array((-.62,1.74,F-.88))"),("m.tube(c0,c0+(0,-.25,.16),.03,BK,1,0,6);m.box(c0,(.40,.03,.03),BK,1)","m.tube(c0,c0+(0,-.25,.16),.03,BK,1,0,6)")
def side_(m,z0,y0,z1,y1,h0,h1,c,W=1.262,o=0):   # a slanting band of paint on both flanks
    for s in(-1,1):quadp(m,[(s*(W+o),y0,z0),(s*(W+o),y1,z1),(s*(W+o),y1+h1,z1),(s*(W+o),y0+h0,z0)],c,3,0,(0,1,0))
def rack(m,y,z0,z1,r,load=True):
    for s in(-1,1):
        for h in(.06,.30):m.tube((s*.95,y+h,z0),(s*.95,y+h,z1),.022,CH,3,0,5)
        for z in np.linspace(z0,z1,8):m.tube((s*.95,y-.12,z),(s*.95,y+.30,z),.018,CH,3,0,5)
    for z in np.linspace(z0,z1,10):m.tube((-.95,y+.05,z),(.95,y+.05,z),.016,CH,3,0,5)
    if load:
        for k in range(13):z=r.uniform(z0+.4,z1-.4);x=r.uniform(-.55,.55);s=(r.uniform(.5,.8),r.uniform(.26,.46),r.uniform(.4,.7));m.box((x,y+.08+s[1]/2,z),s,[(.40,.14,.10),(.14,.24,.42),(.62,.52,.34),(.16,.34,.22),(.22,.20,.20)][k%5],33 if k%2 else 1)
def ladder(m,x,z,y0,y1):[m.tube((x+d,y0,z),(x+d,y1,z),.018,CH,3,0,5) for d in(-.17,.17)];[m.tube((x-.17,y,z),(x+.17,y,z),.014,CH,3,0,5) for y in np.arange(y0+.1,y1,.28)]
def bdbus():
    f=dry(nc.bus,*BUSN);m=M();m.a.append(f(0));r=np.random.default_rng(9);W=1.258
    side_(m,-2.12,.72,1.78,.72,.46,.46,(.97,.97,.95),W,.004)   # white field for the name
    for i,(z,c) in enumerate(((-5.2,PAL[1]),(-4.9+.02,PAL[0]),(4.05,PAL[1]),(4.4,PAL[0]))):side_(m,z,.66,z+.42,1.42,.0,.0,c) if 0 else [quadp(m,[(s*(W+.004+i*.001),.68,z),(s*(W+.004+i*.001),.68,z+.26),(s*(W+.004),1.42,z+.62),(s*(W+.004),1.42,z+.36)],c,3,0,(0,1,0)) for s in(-1,1)]
    y=3.36;rack(m,y,-4.9,-.2,r);ladder(m,.85,-5.86,.8,3.6);m.box((0,3.30,5.45),(1.9,.05,.6),PAL[0],1,0,Rm(0,.12))
    for s in(-1,1):[m.tube((s*(.25+k*.16),3.36,5.1),(s*(.25+k*.16),3.36,5.4),.03,CH,3,0,8,cap=True) for k in range(2)];m.box((s*.98,.30,5.78),(.12,.08,.05),(1,1,.92),15)
    K.sign(m,'@bb1',(0,1.08,-5.845),1.9,.24,pi,mat=38);return m.arr()
def inbus():   # bright painted bus of the Indian roads: open windows with bars, a big visor, garlands, horns
    f=dry(nc.bus,*BUSN,("pane=lambda P,al:g.quad(*P,(al,.5,.5),G) if l==0 else g.quad(*P,(.05,.065,.075),16)","pane=lambda P,al:g.quad(*P,(al,.5,.5),G) if al<.2 else None"));m=M();m.a.append(f(0));r=np.random.default_rng(21);W=1.258;P=PAL
    for y,h,c in((.66,.05,P[1]),(.71,.05,P[4]),(1.17,.05,P[2]),(1.22,.08,P[1]),(1.30,.05,P[0])):side_(m,-5.0,y,4.9,y,h,h,c,W,.004)
    side_(m,-2.02,.74,1.68,.74,.44,.44,PAL[1],W,.005)
    for s in(-1,1):
        for z in np.linspace(-5.1,4.4,62):m.tube((s*1.225,1.47,z),(s*1.215,2.72,z),.010,(.70,.72,.74),3,0,4)
        for y in(1.75,2.05):m.tube((s*1.225,y,-5.2),(s*1.22,y,4.5),.012,(.70,.72,.74),3,0,4)
        for z,j in((4.55,0),(-3.75,3)) :pass
        for k in range(24):z=-5.2+k*.42;pm=M();a=W+.006;pm.raw([(s*a,2.80,z),(s*a,2.80,z+.42),(s*a,2.96,z+.21)],(s,0,0),0,P[k%6],1);m.a.append(pm.arr())
        [flower(m,lambda u,v:(s*(W+.012),.96+v,z-u*s),.19,P[j],10) for z,j in((4.38,0),(2.62,1),(-5.28,4))]
    f_=lambda x,y:5.8-(.30*(abs(x)/1.25)**4+.10*ss((y-1.2)/1.9))   # the face: fans of colour, eyes, a crown board
    for s in(-1,1):
        for k in range(6):
            a,b=k*pi/11,(k+1)*pi/11;R0,R1=.16,.42;c=(s*.80,.94);pt=lambda R,t:(c[0]+s*R*math.cos(t+.3),c[1]+R*math.sin(t+.3));Q=[pt(R0,a),pt(R1,a),pt(R1,b),pt(R0,b)];quadp(m,[(x,y,f_(x,y)+.026) for x,y in Q],P[k],1,0,(0,1,0))
        m.lathe([(.12,0)],CH) if 0 else None;m.tube((s*.55,3.42,5.0),(s*.55,3.42,5.55),.03,CH,3,0,7);m.tube((s*.55,3.42,5.55),(s*.55,3.42,5.68),.03,CH,3,0,12,.10)
    m.box((0,2.98,5.92),(2.36,.05,.50),P[0],1,0,Rm(0,.20));[m.box((-1.15+k*.10,2.87,6.12),(.052,.11,.01),P[k%6],1) for k in range(24)];m.box((0,3.42,5.50),(2.1,.40,.10),P[1],1)
    A=np.linspace(-1.02,1.02,29);[m.ball((x,2.74-.22*(1-(x/1.02)**2)-.02,f_(x,2.6)+.06),.045,((.99,.60,.08),(.99,.80,.14))[k%2],1,0,6) for k,x in enumerate(A)]
    for s in(-1,1):[m.ball((s*1.06,2.70-k*.085,f_(1.06,2.4)+.05),.043,((.99,.60,.08),(.99,.80,.14))[k%2],1,0,6) for k in range(9)]
    rack(m,3.36,-5.1,4.2,r);ladder(m,-.85,-5.86,.7,3.6);K.sign(m,'@ib1',(0,1.08,-5.845),1.9,.24,pi,mat=38);return m.arr()
# ---------------------------------------------------------------- the garage
def garaj():
    """five bays under a wide tin roof, brick to the sill, tool wall, office, sign; the open side looks to +z"""
    m=M();W,D,H=30.,13.,5.4;S=(.40,.42,.45);m.box((0,.03,0),(W+.6,.10,D+.6),(.66,.65,.62),7)
    BR=(.70,.42,.34);m.box((0,1.0,-D/2),(W,2.0,.24),BR,7);Y=(2.0,H)
    def tin(a,b,c):l=math.hypot(b[0]-a[0],b[1]-a[1]);pm=M();pm.raw([(a[0],Y[0],a[1]),(b[0],Y[0],b[1]),(b[0],Y[1],b[1]),(a[0],Y[0],a[1]),(b[0],Y[1],b[1]),(a[0],Y[1],a[1])],(0,0,1),[(0,0),(l,0),(l,1),(0,0),(l,1),(0,1)],c,13);q=pm.arr();n=np.cross(q[1,:3]-q[0,:3],q[2,:3]-q[0,:3]);n/=np.linalg.norm(n);q[:,3:6]=n;m.a.append(q);q2=q.copy();q2[:,3:6]=-n;q2[:,:3]-=n*.02;m.a.append(q2)
    tin((-W/2,-D/2),(W/2,-D/2),(.36,.52,.58))
    for s in(-1,1):m.box((s*W/2,1.0,0),(.24,2.0,D),BR,7);tin((s*W/2,-D/2),(s*W/2,D/2),(.36,.52,.58))
    for x in np.linspace(-W/2,W/2,6):
        for z in((D/2-.1,) if abs(x)<W/2-1 else(D/2-.1,-D/2+.1)):m.box((x,H/2,z),(.22,H,.22),(.80,.34,.12),3)
        m.box((x,H-.1,0),(.14,.26,D),S,3);[m.tube((x,H,z0),(x,H+1.6*(1-abs(z0)/(D/2)),z0),.05,S,3,0,5) for z0 in(-3.2,0,3.2)]
    g=M();K.gable(g,W,D,H+.05,1.7,1.0,(.74,.30,.20),13);m.a.append(g.arr());m.box((0,H-.12,D/2-.1),(W,.34,.20),S,3)
    m.box((0,H+.95,D/2+.75),(11.2,2.0,.16),(.10,.12,.14),1);K.sign(m,'@grj',(0,H+.95,D/2+.84),9.6,1.73,0,mat=38);[m.tube((x,H,D/2),(x,H+1.7,D/2+.68),.06,S,3,0,6) for x in(-5,-2,2,5)]
    for x in np.linspace(-12,12,5):
        for z in(-3.,2.4):m.box((x,H-.36,z),(1.6,.06,.16),(1,1,.95),15)
        for k in range(2):m.box((x-2.7+(k*5.4),.09,0),(.10,.012,D-1.),(.95,.78,.16),1)
    r=np.random.default_rng(3)   # back wall: boards with tools, shelves with tins, tyres in stacks, a chain hoist, an engine on a stand
    for x in(-10,-3.6,3.6,10):
        m.box((x,2.0,-D/2+.18),(3.6,1.3,.05),(.16,.30,.44),1);[m.box((x-1.6+k*.27,1.75+.32*(k%3),-D/2+.23),(.05+.04*(k%2),.26+.1*(k%4)/3,.03),((.75,.76,.78),(.80,.20,.12))[k%2],3) for k in range(12)];m.box((x,.95,-D/2+.55),(3.4,.08,.70),(.50,.36,.24),5);[m.box((x+s*1.6,.5,-D/2+.55),(.08,.9,.6),S,3) for s in(-1,1)]
        [m.tube((x-1.4+k*.34,.99,-D/2+.5),(x-1.4+k*.34,1.22,-D/2+.5),.09,PAL[k%6],1,0,9,cap=True) for k in range(9)]
    t=low(wheel(.42,.26,'mud'),.72).copy();P=t[:,:3].copy();N=t[:,3:6].copy();t[:,1],t[:,0]=P[:,0],-P[:,1];t[:,4],t[:,3]=N[:,0],-N[:,1]
    for x,z,n in((-13.9,-4.6,4),(13.9,-4.6,3),(13.9,-3.5,5)):
        for k in range(n):q=t.copy();q[:,:3]+=(x,.22+k*.27,z);m.a.append(q)
    for s in(-1,1):m.box((s*14.0,1.0,1.4),(1.0,1.75,.55),(.78,.16,.12),3);[m.box((s*14.0-s*.0,.45+k*.30,1.70),(.90,.02,.02),(.10,.10,.10),1) for k in range(5)];[m.tube((s*13.7+.4*k*-s,0.08,4.6),(s*13.7+.4*k*-s,.95,4.6),.28,((.10,.30,.60),(.80,.16,.10))[k%2],3,0,14,cap=True) for k in range(2)]
    return m.arr()
def gyard():   # the yard: concrete in squares, yellow bays, a drive out to the road
    m=M();C=(.60,.60,.58)
    for i in range(14):
        for j in range(6):k=.94+.10*((i*7+j*5)%4)/3;m.box((-26+i*4,.03,-10+j*4),(3.97,.06,3.97),(C[0]*k,C[1]*k,C[2]*k),7)
    for j in range(5):z=-10.2+j*4.6;m.box((20.5,.066,z),(13.6,.006,.12),(.95,.78,.16),1)
    for i in range(5):m.box((-29.6-i*3.2,.028,0),(3.17,.056,7.),C,7)
    A=np.linspace(0,2*pi,41);[m.quad((-10+R0*math.cos(a),.068,R0*math.sin(a)),(-10+R0*math.cos(b),.068,R0*math.sin(b)),(-10+R1*math.cos(b),.068,R1*math.sin(b)),(-10+R1*math.cos(a),.068,R1*math.sin(a)),(.95,.78,.16),1,n=(0,1,0)) for R0,R1 in((6.9,7.1),) for a,b in zip(A[:-1],A[1:])]
    return m.arr()
SN=['কালা ভাই পরিবহন','মাল পরিবহন','সোনার তরী পরিবহন','বাঘা বাহাদুর পরিবহন','মায়ের দোয়া পরিবহন','দখিনা বাতাস পরিবহন','কুয়াকাটা মাল্টিমিডিয়া পরিবহন','লাল কাঁকড়া পরিবহন','রুপালি ইলিশ পরিবহন','সাগর পাড়ের বাস','বঙ্গ তরঙ্গ ট্রাভেলস','গঙ্গা সাগর ট্রাভেলস','রঙিলা বাস সার্ভিস']
ST=[((196,20,24),(255,226,60)),((12,70,150),(255,255,255)),((10,96,60),(255,226,80)),((230,140,10),(60,10,10)),((120,16,80),(255,236,120)),((16,120,130),(255,255,255)),((186,14,36),(255,255,255)),((214,60,20),(255,240,120)),((20,60,130),(200,236,255)),((0,120,110),(255,240,150)),((90,20,120),(255,220,70)),((200,40,20),(255,230,90)),((10,100,70),(255,200,50))]
def boards(E,pic):
    for i,(t,(b,f)) in enumerate(zip(SN,ST)):pic(f'nb{i}',500,62,b,tuple(int(c*.72) for c in b),[(31,t,42,f)],b);m=M();K.sign(m,f'@nb{i}',(0,0,0),1,1,0,mat=38);E.mesh(f'nb{i}',m.arr())
    import cabin;pic.put('dial',cabin.dialpic());cabin.parts();import rescue;rescue.boards(pic)
    pic('nb13',500,62,(20,90,70),(14,64,50),[(31,'নিজের নাম',42,(255,226,60))],(20,90,70));m=M();K.sign(m,'@nb13',(0,0,0),1,1,0,mat=38);E.mesh('nb13',m.arr())
    pic('fpm',240,120,(14,96,62),(8,70,46),[(38,'ফুয়েল',50,(255,226,70)),(88,'FUEL',42,(255,255,255))],(255,226,70));pic('fpn',400,49,(14,96,62),(8,70,46),[(24,'অকটেন  •  পেট্রোল  •  ডিজেল',32,(255,255,255))],(255,226,70))
    pic('mno',200,54,(40,46,26),(34,40,22),[(27,'৭১-০৩২১',34,(236,236,220))],(236,236,220));pic('tk2',400,50,(250,206,20),(240,186,10),[(25,'১০০ হাত দূরে থাকুন',31,(150,10,10))],(150,10,10));pic('bb1',400,50,(20,60,120),(14,46,96),[(25,'কুয়াকাটা - বরিশাল - ঢাকা',29,(255,255,255))],(255,226,60));pic('ib1',400,50,(200,30,20),(170,20,16),[(25,'কলকাতা - দিঘা - কুয়াকাটা',29,(255,230,80))],(255,230,80));pic('grj',500,90,(18,60,46),(10,40,32),[(46,'কুয়াকাটা গ্যারেজ',62,(255,184,40))],(255,184,40))
WH=dict(whs=(.345,.27,'sport'),who=(.50,.34,'mud'),whm=(.50,.32,'army'),wht=(.50,.30,'truck'),whb=(.50,.30,'bus'))
AX=dict(truck=((3.10,1.02),(-2.55,1.02)),truckc=((3.10,1.02),(-2.65,1.02)),bdbus=((3.3,1.08),(-3.2,1.08),(-4.3,1.08)),inbus=((3.3,1.08),(-3.2,1.08),(-4.3,1.08)))
NB=dict(truck=[((0,3.08,4.165),2.10,.30,0),((1.292,1.66,-1.10),3.6,.43,pi/2),((-1.292,1.66,-1.10),3.6,.43,-pi/2)],truckc=[((0,3.08,4.165),2.10,.30,0),((1.240,2.34,-1.2),4.7,.60,pi/2),((-1.240,2.34,-1.2),4.7,.60,-pi/2),((0,2.72,-4.70),2.0,.40,pi)],bdbus=[((0,2.99,5.735),2.0,.30,0),((1.268,.95,-.17),3.7,.42,pi/2),((-1.268,.95,-.17),3.7,.42,-pi/2),((0,2.98,-5.80),1.9,.30,pi)],inbus=[((0,3.42,5.556),2.0,.34,0),((1.270,.96,-.17),3.5,.40,pi/2),((-1.270,.96,-.17),3.5,.40,-pi/2),((0,2.98,-5.80),1.9,.30,pi)])
def fpump():
    """a small roadside filling station: pad, canopy, two dispensers, a hut and a price board; the road lies at +z"""
    m=M();R=(.78,.08,.06);Wh=(.92,.92,.90);S=(.74,.75,.77);m.box((0,-1.17,1.0),(17.,2.46,14.),(.62,.62,.60),7)
    for z in(5.6,):m.box((0,.068,z),(15.,.008,.12),(.95,.78,.16),1)
    for s in(-1,1):m.box((s*4.0,2.65,.2),(.34,5.2,.34),Wh,3);m.box((s*4.0,.45,.2),(.40,.6,.40),R,1)
    m.box((0,5.42,.9),(12.2,.62,7.6),Wh,3);m.box((0,5.42,4.715),(12.24,.26,.03),R,1);m.box((0,5.42,-2.915),(12.24,.26,.03),R,1)
    for s in(-1,1):m.box((s*6.115,5.42,.9),(.03,.26,7.6),R,1)
    for x in(-3,3):
        for z in(-.8,2.4):m.box((x,5.10,z),(1.2,.03,.5),(1,1,.95),15)
    m.box((0,.20,.2),(6.2,.26,1.1),(.80,.79,.75),7)
    for x in(-1.7,1.7):
        m.box((x,1.13,.2),(.86,1.62,.56),R,3);m.box((x,2.05,.2),(.92,.26,.60),Wh,3)
        for s in(-1,1):m.box((x,1.55,.2+s*.285),(.62,.42,.02),(.03,.05,.05),1);m.box((x,1.62,.2+s*.298),(.46,.12,.01),(.55,1,.45),15);m.box((x+.47,1.18,.2+s*.14),(.08,.26,.10),(.05,.05,.05),1);m.tube((x+.50,1.05,.2+s*.14),(x+.64,.62,.2+s*.20),.022,(.04,.04,.04),1,0,5);m.tube((x+.64,.62,.2+s*.20),(x+.46,.42,.2+s*.16),.022,(.04,.04,.04),1,0,5)
    m.box((0,1.55,-4.6),(6.2,3.0,2.6),(.90,.86,.74),7);m.box((0,3.13,-4.5),(6.8,.18,3.2),R,3);m.box((-1.4,1.65,-3.285),(2.3,1.2,.04),GL,16);m.box((1.7,1.15,-3.285),(1.0,2.1,.05),(.20,.30,.36),1)
    for s in(-1,1):m.tube((7.3+s*.9,0,-4.6),(7.3+s*.9,6.3,-4.6),.08,S,3,0,7)   # the price board stands at the back, clear of the way in
    m.box((7.3,6.9,-4.6),(2.9,1.55,.18),(.10,.36,.26),1)
    for s in(-1,1):K.sign(m,'@fpm',(7.3,6.9,-4.6+s*.14),2.8,1.44,0 if s>0 else pi,mat=38)
    K.sign(m,'@fpn',(0,3.62,-2.93),4.6,.56,0,mat=38);m.box((0,3.62,-2.98),(4.7,.64,.06),(.05,.24,.18),1);return m.arr()
X0,Z0=50.,-179.5   # the middle of the yard
def place(B,add):
    for n in list(B):
        if n[:3]=='gnd' or n in('road','sea'):continue
        a=B[n];x,z=a[:,3],a[:,11];w=(x>19)&(x<82)&(z>-207)&(z<-164.5)|(x>4)&(x<=19)&(np.abs(z-Z0)<5.5)
        if n in('nwire','nwirx','nroad'):continue
        if n=='epole':a[w,11]=-184.2;continue
        if w.any():B[n]=a[~w]
        if not len(B[n]):del B[n]
    B['gyard']=np.zeros((0,18)) if 0 else row(X0,4.0,Z0);B['garaj']=row(X0,4.04,Z0-19.2)
def row(x,y,z,yaw=0.):
    from cap import W;return W.I(x,y,z,yaw,1,(1,1,1),(1,1,1))[None]
def dash():   # two round dials under a hood; the needles are drawn apart
    m=M();BL=(.035,.035,.038);m.box((0,0,.03),(.40,.175,.05),BL,1);n=12;A=np.linspace(.42,pi-.42,n+1);q=M()
    P=lambda a,z:(.225*math.cos(a)*1.0,-.02+.125*math.sin(a),z)
    for a,b in zip(A[:-1],A[1:]):q.quad(P(a,-.055),P(b,-.055),P(b,.055),P(a,.055),BL,1);q.quad(tuple(np.array(P(a,-.055))*(.955,.94,1)),tuple(np.array(P(b,-.055))*(.955,.94,1)),tuple(np.array(P(b,.0))*(.955,.94,1)),tuple(np.array(P(a,.0))*(.955,.94,1)),(.02,.02,.022),1);q.quad(P(a,-.055),P(b,-.055),tuple(np.array(P(b,-.055))*(.955,.94,1)),tuple(np.array(P(a,-.055))*(.955,.94,1)),(.09,.09,.095),1)
    m.a.append(q.arr());K.sign(m,'@dial',(0,0,.003),.36,.1473,pi,mat=38);a=m.arr().copy();a[a[:,11]==38,8:11]=1.4;return a
def needle():
    m=M();m.raw([(-.0030,-.012,-.004),(.0030,-.012,-.004),(0,.052,-.004)],(0,0,-1),0,(1,.10,.04),15);disc(m,(0,0,-.006),.0085,(.04,.04,.042),-1,1,10);return m.arr()
def dialpic():
    from PIL import Image,ImageDraw;import signs
    S=4;w,h=440,180;im=Image.new('RGB',(w*S,h*S),(8,9,11));d=ImageDraw.Draw(im);f=lambda z:signs.font(z*S)
    def dial(cx,cy,R,n,lab,red,big):
        d.ellipse([(cx-R)*S,(cy-R)*S,(cx+R)*S,(cy+R)*S],fill=(14,16,20),outline=(150,156,164),width=2*S);d.ellipse([(cx-R+5)*S,(cy-R+5)*S,(cx+R-5)*S,(cy+R-5)*S],outline=(34,38,46),width=S)
        for i in range(n+1):
            a=math.radians(-120+240*i/n);sx,sy=math.sin(a),-math.cos(a);M_=i%2==0;r0=R-(17 if M_ else 12);c=(255,60,40) if i/n>red else (240,244,248);d.line([(cx+sx*r0)*S,(cy+sy*r0)*S,(cx+sx*(R-7))*S,(cy+sy*(R-7))*S],fill=c,width=int((3.6 if M_ else 2.)*S))
            if M_ and(n<20 or i%4==0):d.text(((cx+sx*(R-31))*S,(cy+sy*(R-31))*S),str(lab(i)),font=f(17),fill=c,anchor='mm')
        d.text((cx*S,(cy+34)*S),big,font=f(11),fill=(255,184,56),anchor='mm')
    dial(92,90,84,20,lambda i:i*10,.8,'km/h');dial(348,90,84,16,lambda i:i//2,.76,'x1000 rpm')
    cx,cy,R=220,112,38;d.arc([(cx-R)*S,(cy-R)*S,(cx+R)*S,(cy+R)*S],215,325,fill=(240,244,248),width=2*S);d.arc([(cx-R)*S,(cy-R)*S,(cx+R)*S,(cy+R)*S],215,240,fill=(255,60,40),width=4*S);d.text(((cx-34)*S,(cy-8)*S),'E',font=f(12),fill=(255,90,70),anchor='mm');d.text(((cx+34)*S,(cy-8)*S),'F',font=f(12),fill=(240,244,248),anchor='mm');d.text((cx*S,(cy+24)*S),'FUEL',font=f(11),fill=(255,184,56),anchor='mm')
    return im.resize((w,h),Image.LANCZOS)
NAMES=[];SOLID=['garaj','gyard','fpump']
def low(a,q):t=a[:,:3].reshape(-1,3,3);ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2;w=ar>=np.quantile(ar,q);return a.reshape(-1,3,14)[w].reshape(-1,14)
def meshes(E):
    from cap import W as W_
    B=dict(sport=sport(),offr=offr(),mili=mili(),truck=truck(),truckc=truckc(),bdbus=bdbus(),inbus=inbus());WM={k:wheel(*v) for k,v in WH.items()}
    # a steering wheel for lorries and buses lies flatter and is larger; the jeep's own serves the others
    for k,v in B.items():E.m[k]=[v,low(v,.80)];E.d[k]=(45,);NAMES.append(k)
    for k,v in WM.items():E.m[k]=[v,low(v,.75)];E.d[k]=(45,);NAMES.append(k)
    # for the road traffic: one piece with wheels and name
    for n,b,i,wk in(('trkA','truck',0,'wht'),('trkB','truckc',1,'wht'),('busA','bdbus',6,'whb')):
        m=M();m.a.append(low(B[b],.52));w=low(WM[wk],.60)
        for z,x in AX[b]:
            for s in(-1,1):
                q=w.copy();q[:,[0,2]]*=s;q[:,[3,5]]*=s;q[:,:3]+=(s*x,.5,z);m.a.append(q)
        for c,ww,hh,yw in NB[b]:K.sign(m,f'@nb{i}',c,ww,hh,yw,mat=38)
        a=m.arr();E.m[n]=[a,low(a,.72)];E.d[n]=(40,);NAMES.append(n)
    import rescue,sites;NAMES.extend(rescue.meshes(E));NAMES.extend(sites.meshes(E));import roads;NAMES.extend(roads.meshes(E));SOLID.extend(['hosp','dyard']);import cabin;[(E.m.__setitem__('cab_'+k,[cabin.cabin(k)]),E.d.__setitem__('cab_'+k,()),NAMES.append('cab_'+k)) for k in cabin.CFG];E.m['dash']=[dash()];E.m['ndl']=[needle()];E.d['dash']=E.d['ndl']=();NAMES.extend(['dash','ndl']);E.m['fpump']=[fpump()];E.d['fpump']=();NAMES.append('fpump');E.m['garaj']=[garaj()];E.m['gyard']=[gyard()];E.d['garaj']=E.d['gyard']=();NAMES.extend(['garaj','gyard']);NAMES.extend(f'nb{i}' for i in range(len(SN)+1));print('garage',{n:[len(a)//3 for a in E.m[n]] for n in NAMES if n in E.m})

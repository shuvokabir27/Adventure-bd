# finer traffic: the battery car rebuilt, more detail on cars and buses
import math,numpy as np,sys;sys.path[:0]=['/home/claude/k/src']
from kit import M,Rm,smooth,wheel as disc
BK=(.05,.05,.055);DK=(.11,.11,.12);CH=(.82,.83,.85);RUB=(.06,.06,.065);AMB=(.98,.50,.08);RED=(.88,.05,.05);GL=(1,1,.94)
def tyre(m,x,y,z,r,w,spokes=5,hub=(.74,.75,.77)):
    q=M();A=np.linspace(0,2*math.pi,21);pr=[(r*.62,-w/2),(r*.90,-w/2),(r,-w*.32),(r,w*.32),(r*.90,w/2),(r*.62,w/2)]
    for (r0,u0),(r1,u1) in zip(pr[:-1],pr[1:]):
        for a,b in zip(A[:-1],A[1:]):f=lambda t,R,u:(x+u,y+R*math.sin(t),z+R*math.cos(t));q.quad(f(a,r0,u0),f(b,r0,u0),f(b,r1,u1),f(a,r1,u1),RUB,1)
    m.a.append(smooth(q.arr(),45))
    for s in(-1,1):
        X=x+s*w*.30;m.tube((X-s*.004,y,z),(X+s*.004,y,z),r*.62,(.16,.16,.17),1,0,16,cap=True);m.tube((X,y,z),(X+s*w*.16,y,z),r*.15,hub,3,0,8,cap=True)
        for k in range(spokes):a=k*2*math.pi/spokes;d=np.array([0,math.sin(a),math.cos(a)]);m.box(np.array([X+s*w*.10,y,z])+d*r*.36,(w*.10,r*.50,r*.17),hub,3,0,Rm(0,math.pi/2-a+math.pi/2*0) if 0 else rx(math.pi/2-a))
        for a,b in zip(A[:-1:2],A[2::2]):f=lambda t,R,u:(X+s*u,y+R*math.sin(t),z+R*math.cos(t));m.quad(f(a,r*.54,w*.14),f(b,r*.54,w*.14),f(b,r*.64,w*.19),f(a,r*.64,w*.19),hub,3)
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,s],[0,-s,c]])
def lampr(m,c,r,d=1,col=GL):
    x,y,z=c;m.tube((x,y,z-.03*d),(x,y,z+.02*d),r*1.22,CH,3,0,14,cap=True);m.ball((x,y,z+.018*d),r,col,15,0,10,r)
def ebar():   # handlebar about its own stem: steel tube, rubber grips, brake levers, mirror stubs, a small lamp switch
    m=M();m.tube((-.27,0,0),(.27,0,0),.013,DK,3,0,10)
    for s in(-1,1):
        m.tube((s*.17,0,0),(s*.33,-.015,-.012),.020,BK,23,0,12,cap=True);m.tube((s*.165,0,0),(s*.178,0,0),.026,BK,1,0,12,cap=True);m.tube((s*.165,.0,.012),(s*.20,-.005,.052),.006,CH,3,0,6);m.tube((s*.20,-.005,.052),(s*.325,-.02,.050),.006,CH,3,0,6);m.box((s*.150,.012,.004),(.030,.035,.035),BK,1)
    m.tube((0,-.05,.02),(0,.015,0),.022,DK,3,0,10,cap=True);m.box((0,.028,.02),(.12,.035,.07),BK,1);m.box((0,.047,.018),(.075,.004,.045),(.55,.75,.62),8)
    return m
BAR=(0,1.16,.13)
def erick(bar=1):
    m=M();q=M()
    # nose: a rounded cowl
    q.loft([[(-w*math.cos(t),y0+(y1-y0)*abs(math.sin(t))**.55,z) if 0 else (-w*math.cos(t),y0+(y1-y0)*math.sin(t)**.6,z) for t in np.linspace(.0,math.pi,11)] for z,w,y0,y1 in((.88,.56,.42,1.07),(1.12,.52,.42,1.06),(1.34,.42,.44,1.00),(1.50,.28,.50,.90),(1.57,.10,.60,.76))],(1,1,1),3,1,False);m.a.append(smooth(q.arr(),60))
    m.box((0,.50,-.22),(1.12,.10,2.36),BK,1);m.box((0,.57,-.22),(1.08,.03,2.30),(.40,.40,.42),7)
    m.tube((-.48,1.07,1.005),(.48,1.07,1.005),.018,CH,3,0,7);m.tube((-.46,1.74,.862),(.46,1.74,.862),.018,CH,3,0,7);m.box((0,1.70,.85),(.90,.07,.012),(.10,.35,.30),1)
    for s in(-1,1):
        m.tube((s*.48,1.05,1.01),(s*.46,1.80,.85),.022,CH,3,0,7);m.tube((s*.10,1.10,1.02),(s*.26,1.42,.96),.007,BK,1,0,4)
        # side panels with a painted band and flowers
        p=M();p.loft([[(s*.555,.50,z),(s*.585,.56,z),(s*.590,.90,z),(s*.565,.985,z)] for z in(-.10,-.16,-1.36,-1.42)],(1,1,1),3,1,False);m.a.append(smooth(p.arr(),40));m.box((s*.592,.74,-.76),(.010,.12,1.18),(1,1,1),3,2);m.box((s*.594,.86,-.76),(.008,.022,1.18),(.95,.78,.22),1);m.box((s*.594,.63,-.76),(.008,.022,1.18),(.95,.78,.22),1)
        for z in(-.36,-.76,-1.16):
            for k in range(6):a=k*math.pi/3;m.box((s*.600,.74+.034*math.sin(a),z+.034*math.cos(a)),(.006,.036,.036),(.95,.92,.86) if k%2 else (.90,.20,.24),1)
            m.box((s*.602,.74,z),(.006,.026,.026),(.98,.80,.18),1)
        for z in(.84,-.10,-1.38):m.tube((s*.545,.56,z),(s*.545,1.82,z),.020,CH,3,0,7)
        m.tube((s*.545,1.12,-.10),(s*.545,1.12,-1.38),.016,CH,3,0,6);m.tube((s*.545,1.30,-.10),(s*.545,1.30,-1.38),.012,CH,3,0,6)
        for z in np.arange(-.24,-1.3,-.18):m.tube((s*.545,.98,z),(s*.545,1.12,z),.009,CH,3,0,5)
        m.box((s*.545,.52,.36),(.10,.05,.62),DK,1);tyre(m,s*.55,.26,-.95,.26,.11,8)
        w=M()
        for a,b in zip(np.linspace(.1,3.04,8)[:-1],np.linspace(.1,3.04,8)[1:]):f=lambda t,x:(s*x,.26+.33*math.sin(t),-.95+.33*math.cos(t));w.quad(f(a,.46),f(a,.65),f(b,.65),f(b,.46),(1,1,1),3,1)
        m.a.append(smooth(w.arr(),50));m.box((s*.46,.80,-1.475),(.10,.17,.03),RED,23);m.box((s*.46,.68,-1.475),(.10,.06,.03),AMB,23);lampr(m,(s*.33,.86,1.40),.075);m.box((s*.45,.74,1.30),(.07,.05,.06),AMB,15);m.tube((s*.46,1.36,.94),(s*.68,1.44,.98),.012,DK,1,0,5);m.box((s*.71,1.44,.98),(.11,.17,.035),DK,1);m.box((s*.71,1.44,.958),(.09,.145,.006),(.8,.86,.9),16);m.box((s*.60,.20,-1.30),(.16,.22,.015),BK,1)
    tyre(m,0,.26,1.22,.26,.11,8);g=M()
    for a,b in zip(np.linspace(.15,2.99,8)[:-1],np.linspace(.15,2.99,8)[1:]):f=lambda t,x:(x,.26+.34*math.sin(t),1.22+.34*math.cos(t));g.quad(f(a,-.10),f(a,.10),f(b,.10),f(b,-.10),(1,1,1),3,1)
    m.a.append(smooth(g.arr(),50))
    lampr(m,(0,.80,1.555),.085);m.tube((0,.95,1.40),(0,1.11,.15),.018,DK,3,0,8)
    if bar:a=ebar().arr().copy();a[:,:3]+=np.array(BAR);m.a.append(a)
    # benches: soft cushions with piping
    for z,y in((-.25,.83),(-1.20,.83)):
        c=M();c.loft([[(x,y-.07,z-.21),(x,y+.03,z-.225),(x,y+.075,z-.17),(x,y+.085,z),(x,y+.075,z+.17),(x,y+.03,z+.225),(x,y-.07,z+.21)] for x in(-.51,-.17,.17,.51)],(.72,.10,.10),1,0,False);m.a.append(smooth(c.arr(),60));m.box((0,.66,z),(1.0,.20,.36),(.34,.34,.36),1)
        for x in(-.17,.17):m.box((x,y+.084,z),(.012,.006,.40),(.45,.05,.05),1)
    c=M();c.loft([[(x,.94,-1.42),(x,.94,-1.34),(x,1.18,-1.32),(x,1.40,-1.36),(x,1.42,-1.42)] for x in(-.51,-.17,.17,.51)],(.72,.10,.10),1,0,False);m.a.append(smooth(c.arr(),60))
    # canopy: curved cloth over hoops, a scalloped fringe, a load rail
    X=np.linspace(-1,1,9);cv=lambda z,k=0:[(.62*x,1.83+.15*(1-abs(x)**2.6)+k,z) for x in X];c=M();c.loft([cv(1.08,-.05),cv(.95),cv(.4,.02),cv(-.4,.02),cv(-1.2,.02),cv(-1.52),cv(-1.60,-.05)],(1,1,1),3,2,False);m.a.append(smooth(c.arr(),60));m.quad((-.60,1.82,1.05),(-.60,1.82,-1.55),(.60,1.82,-1.55),(.60,1.82,1.05),(.62,.55,.42),1)
    for s in(-1,1):
        for k in range(14):z=1.0-k*.185;m.raw([(s*.622,1.835,z),(s*.622,1.835,z-.18),(s*.622,1.755,z-.09)],(s,0,0),0,(.95,.78,.20) if k%2 else (.88,.14,.18),1)
    for k in range(7):x=-.54+k*.18;[m.raw([(x-.09,1.80,z),(x+.09,1.80,z),(x,1.725,z)],(0,0,1 if z>0 else -1),0,(.95,.78,.20) if k%2 else (.88,.14,.18),1) for z in(1.085,-1.605)]
    m.box((0,.60,1.60),(.30,.09,.015),(.04,.38,.24),1);m.box((0,.56,-1.485),(.34,.10,.015),(.04,.38,.24),1);m.box((0,.48,-1.44),(1.12,.09,.06),DK,3);return m
def nohub(a):   # the plain white discs go, the new wheels have spokes
    a=np.asarray(a);t=a.reshape(-1,3,14);w=(np.abs(t[:,0,8:11]-(.72,.73,.75)).max(1)<.012)&(t[:,0,11]==3);return t[~w].reshape(-1,14)
def dressbus(a):
    a=nohub(a)
    m=M();m.a.append(smooth(a,38));L,W=11.6,2.5
    for s in(-1,1):
        x=s*(W/2+.012)
        for z in(L/2-2.5,-L/2+2.6,-L/2+3.7):
            tyre(m,s*1.15,.5,z,.5,.30,8)
            for p,q in zip(np.linspace(0,math.pi,9)[:-1],np.linspace(0,math.pi,9)[1:]):f=lambda t,r:(x+s*.01,.5+r*math.sin(t),z+r*math.cos(t));m.quad(f(p,.52),f(q,.52),f(q,.62),f(p,.62),BK,1)
        for k in range(9):m.box((x*1.004,.86,L/2-1.3-k*1.05),(.008,.62,.012),(.12,.12,.13),1)
        m.box((x*1.004,.60,0),(.014,.05,L-1.4),CH,3);lampr(m,(s*.86,.86,L/2+.03),.12);m.box((s*1.08,.98,L/2-.02),(.13,.12,.06),AMB,15)
        for y,c in((1.32,RED),(1.14,AMB),(.98,(.95,.95,.92))):m.box((s*1.0,y,-L/2-.035),(.17,.14,.03),c,23)
        m.tube((s*.18,1.66,L/2+.03),(s*.62,2.15,L/2-.03),.012,BK,1,0,4);m.box((s*.45,.36,-L/2-.03),(.44,.36,.02),BK,1)
    m.box((0,.52,L/2+.05),(2.2,.24,.14),DK,1)
    for k in range(5):m.box((0,.82+.05*k,L/2+.035),(.95,.018,.03),CH,3)
    m.box((0,.55,L/2+.125),(.6,.14,.01),(.04,.38,.24),1);m.box((0,.72,-L/2-.035),(.6,.14,.012),(.04,.38,.24),1);m.quad((1.0,1.75,-L/2-.03),(-1.0,1.75,-L/2-.03),(-.95,2.80,-L/2-.0),(.95,2.80,-L/2-.0),(.42,.52,.58),2)
    for z in np.arange(-L/2+1,L/2-1,.9):m.tube((-1.0,3.42,z),(1.0,3.42,z),.018,CH,3,0,4)
    for s in(-1,1):m.tube((s*1.0,3.52,-L/2+.9),(s*1.0,3.52,L/2-1.2),.018,CH,3,0,4)
    return m.arr()
def dresscar(a,suv):
    m=M();m.a.append(nohub(a));b=.98 if suv else .88
    for s in(-1,1):
        for z in(.52,-.36,-1.06):m.box((s*.912,(.30+b)/2,z),(.012,b-.34,.012),(.08,.08,.09),1)
        m.box((s*.915,.50,-.2),(.018,.05,2.1),(.09,.09,.10),1)
        for z in(1.40,-1.40):
            for p,q in zip(np.linspace(-.1,math.pi+.1,11)[:-1],np.linspace(-.1,math.pi+.1,11)[1:]):f=lambda t,r,x:(s*x,.34+r*math.sin(t),z+r*math.cos(t));m.quad(f(p,.40,.925),f(q,.40,.925),f(q,.455,.915),f(p,.455,.915),(.10,.10,.11) if suv else (.09,.09,.10),1)
            tyre(m,s*.845,.335,z,.335,.205,7)
        lampr(m,(s*.60,b-.21,2.20),.075);m.box((s*.44,b-.21,2.262),(.12,.05,.02),AMB,15);m.box((s*.60,.44,2.24),(.17,.08,.04),(1,1,.95),15);m.tube((s*.05,b+.075,1.03),(s*.46,b+.20,.84),.008,BK,1,0,4);m.box((s*.60,b-.12,-2.262),(.16,.06,.02),AMB,23)
        if suv:m.tube((s*.60,1.82,.05),(s*.60,1.82,-1.62),.02,CH,3,0,6)
    for k in range(4):m.box((0,b-.42+.045*k,2.285),(.86,.014,.03),CH,3)
    m.box((0,.36,2.26),(1.36,.13,.10),(.10,.10,.11),1);m.box((0,.40,-2.27),(1.40,.17,.10),(.10,.10,.11),1);m.box((0,.40,2.318),(.46,.11,.008),(.04,.38,.24),1);m.box((0,.66,-2.30),(.46,.11,.012),(.04,.38,.24),1);m.tube((-.42,.27,-2.2),(-.42,.27,-2.36),.03,(.4,.4,.42),3,0,8);m.box((0,b+.05,-1.9),(.9,.02,.03),(.8,.8,.82),3)
    if suv:tyre(m,0,.82,-2.36,.30,.16,5) if 0 else None
    return m.arr()
def meshes(E):
    E.m['erick']=[erick().arr()];E.mesh('erickp',erick(0).arr());E.mesh('ebar',ebar().arr());import newcar;newcar.meshes(E)
def after(E):
    E.m['rick'][0]=smooth(E.m['rick'][0],50)

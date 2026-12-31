# Kuakata, Zero Point as it stands today: tarpaulin stalls, tin sheds, the half-built tower, the flood light, the wires. Every piece stands on y=0 and looks to +z
import sys,os,json;sys.path[:0]=['/home/claude/kk','/home/claude/kk/orig'];os.chdir('/home/claude/kk')
import math,numpy as np,base64
import kit as K
from kit import M,Rm
pi=math.pi;TAU=2*pi
CC=(.74,.71,.65);CD=(.58,.55,.50);BR=(.80,.44,.32);DK=(.09,.09,.10);RUST=(.52,.36,.27);TIN=(.66,.66,.64);WD=(.60,.46,.33);BB=(.70,.58,.38);STL=(.70,.72,.74);RED=(.74,.12,.11);GL=(.20,.24,.26)
TP={'or':(.86,.42,.18),'bl':(.17,.35,.58),'bk':(.16,.16,.20),'rd':(.78,.20,.17),'yl':(.95,.77,.12),'gn':(.20,.46,.32),'gy':(.55,.55,.53),'be':(.80,.72,.58),'nv':(.20,.22,.36),'wh':(.88,.87,.83)}
def pole(m,x,z,h,r,rng,c=BB):dx,dz=rng.uniform(-.07,.07,2);m.tube((x,-.45,z),(x+dx,h,z+dz),r,c,5,0,5)
def tarp(m,x0,x1,z0,z1,y0,y1,c,rng,sag=.22,nx=6,nz=4,hang=.25):   # a cloth over poles: hangs between them, both sides seen; z0 back at y0, z1 front at y1
    P=np.zeros((nx+1,nz+1,3))
    for i in range(nx+1):
        for j in range(nz+1):
            u,v=i/nx,j/nz;P[i,j]=(x0+(x1-x0)*u,y0+(y1-y0)*v-sag*(4*u*(1-u)*.6+4*v*(1-v)*.5)+rng.uniform(-.035,.035),z0+(z1-z0)*v+rng.uniform(-.03,.03))
    c=np.array(c)
    for i in range(nx):
        for j in range(nz):
            a,b,d,e=P[i,j],P[i,j+1],P[i+1,j+1],P[i+1,j];k=rng.uniform(.88,1.06);m.quad(a,b,d,e,tuple(c*k),1);m.quad(e-(0,.012,0),d-(0,.012,0),b-(0,.012,0),a-(0,.012,0),tuple(c*k*.55),1)
    if hang:
        for i in range(nx):
            a,b=P[i,nz],P[i+1,nz];h=hang*rng.uniform(.5,1.25);q=[a-(0,h,-.03),b-(0,h*rng.uniform(.8,1.1),-.03),b,a];m.quad(*q,tuple(c*.92),1);m.quad(*[p-(0,0,.012) for p in q[::-1]],tuple(c*.6),1)
def goods(m,x0,x1,y,z0,z1,rng,kind):   # what lies on the table
    n=int((x1-x0)/.24)
    for i in range(n):
        for z in np.arange(z0+.12,z1-.05,.24):
            x=x0+(i+.5)*(x1-x0)/n
            if rng.random()<.14:continue
            if kind=='water':m.tube((x,y,z),(x,y+.23,z),.035,(.55,.75,.92),1,0,5);m.tube((x,y+.23,z),(x,y+.25,z),.018,(.1,.35,.8),1,0,4)
            elif kind=='fruit':m.ball((x,y+.07,z),.085,[(.90,.55,.10),(.30,.55,.16),(.85,.75,.20)][i%3],1,0,6)
            elif kind=='jar':m.tube((x,y,z),(x,y+.17,z),.07,[(.72,.30,.12),(.85,.62,.20),(.52,.20,.10)][(i+int(z*9))%3],1,0,6);m.tube((x,y+.17,z),(x,y+.20,z),.075,(.85,.12,.12),1,0,6,cap=True)
            else:h=rng.uniform(.06,.24);m.box((x,y+h/2,z),(.19,h,.18),[(.85,.22,.18),(.20,.42,.75),(.95,.80,.25),(.92,.90,.86),(.25,.55,.35),(.85,.45,.65)][rng.integers(6)],1)
def hung(m,x0,x1,y,z,rng,k=9):   # clothes, bags, hats on a line
    for x in np.linspace(x0+.15,x1-.15,k):
        h=rng.uniform(.45,.85);w=(x1-x0)/k*.92;c=[(.86,.20,.22),(.16,.36,.70),(.95,.76,.18),(.92,.92,.88),(.18,.55,.42),(.80,.36,.62),(.12,.12,.16),(.95,.50,.18)][rng.integers(8)];q=[(x-w/2,y-h,z),(x+w/2,y-h,z+.02),(x+w*.42,y,z),(x-w*.42,y,z)];m.quad(*q,c,1);m.quad(*[(a,b,d-.012) for a,b,d in q[::-1]],tuple(v*.6 for v in c),1)
def stool(m,x,z,c=RED):
    m.box((x,.43,z),(.30,.04,.30),c,1)
    for a in(-.12,.12):
        for b in(-.12,.12):m.box((x+a,.20,z+b),(.05,.46,.05),c,1)
def stall(k):
    r=np.random.default_rng(700+k);m=M();w=[3.2,3.8,2.8,3.4,4.2,3.0,3.6,3.2,3.0,4.4][k];d=2.3;y0,y1=[(2.0,2.55),(2.5,2.1),(1.9,2.4),(2.5,2.0),(2.3,2.6),(2.1,2.3),(2.45,2.1),(2.0,2.5),(1.5,1.35),(2.4,2.2)][k]
    c1,c2=[('or','rd'),('bl','be'),('rd','or'),('bk','bl'),('be','gn'),('yl','rd'),('rd','nv'),('gn','gy'),('bl','bk'),('gy','bl')][k]
    for x in(-w/2,w/2)+((0,) if w>3.5 else ()):pole(m,x,-d/2,y0+.08,.035,r);pole(m,x,d/2,y1+.08,.035,r)
    tarp(m,-w/2-.25,w/2+.25,-d/2-.2,d/2+.45,y0,y1,TP[c1],r)
    if k in(0,4,6):tarp(m,-w*.1,w/2+.5,-d/2-.35,d*.1,y0+.10,y0+.02,TP[c2],r,.12,4,2,0)   # a second cloth laid over the first
    if k==8:   # shut: everything under a sheet tied with rope
        tarp(m,-w/2,w/2,-.75,.75,1.2,1.12,TP['bl'],r,-.12,6,3,1.0);m.box((0,.55,0),(w*.92,1.05,1.3),TP['nv'],1)
        for x in np.linspace(-w*.4,w*.4,4):m.box((x,.6,.80),(.03,1.1,.03),BB,1)
        return m
    # back and side cloths
    q=[(-w/2,.25,-d/2),(w/2,.25,-d/2),(w/2,y0,-d/2),(-w/2,y0,-d/2)];cb=TP[c2];m.quad(*q,cb,1);m.quad(*[(a,b,z-.012) for a,b,z in q[::-1]],tuple(v*.7 for v in cb),1)
    if k%3==0:q=[(-w/2,.4,d/2-.2),(-w/2,.4,-d/2),(-w/2,y0,-d/2),(-w/2,y1,d/2-.2)];m.quad(*q,TP['be'],1);m.quad(*[(a-.012,b,z) for a,b,z in q[::-1]],(.5,.45,.36),1)
    tb=.80+r.uniform(-.08,.08);m.box((0,tb,.35),(w*.92,.06,1.15),WD,5);kd=['mix','water','fruit','jar','mix','jar','mix','water','x','fruit'][k]
    cl=TP[['rd','yl','gn','bl','or','yl','rd','wh','bl','bl'][k]];q=[(-w*.46,.12,.94),(w*.46,.12,.94),(w*.46,tb,.93),(-w*.46,tb,.93)];m.quad(*q,cl,1)
    for x in(-w*.44,w*.44):
        for z in(-.15,.85):m.box((x,tb/2-.2,z),(.06,tb+.4,.06),WD,5)
    goods(m,-w*.44,w*.44,tb+.03,-.12,.85,r,kd)
    if k in(4,6,9):hung(m,-w/2,w/2,y1-.12,d/2-.05,r,int(w*2.6))
    if k in(1,5):hung(m,-w/2,w/2,y0-.12,-d/2+.10,r,int(w*2.2))
    m.box((-w*.30,.22,-.7),(.6,.44,.5),(.66,.52,.36),1);m.box((w*.25,.17,-.75),(.5,.34,.4),(.20,.42,.75),1)
    if k in(2,5,7):stool(m,-w*.3,1.55);stool(m,w*.1,1.75);stool(m,w*.38,1.5)
    return m
def wood():   # an empty stand of boards, yellow oilcloth over its counter
    r=np.random.default_rng(3);m=M()
    for x in(-1.6,0,1.6):
        for z in(-.9,.9):pole(m,x,z,2.35,.045,r,WD)
    m.box((0,.78,.55),(3.4,.05,.9),WD,5)
    for y in(.25,.5,.72):m.box((-.85,y,.98),(1.7,.16,.03),(.52,.42,.32),5)
    for y in(1.25,1.65):m.box((0,y,-.88),(3.3,.07,.04),WD,5)
    m.quad((0,.02,1.04),(1.75,.02,1.06),(1.72,.84,1.02),(0,.84,1.02),TP['yl'],1);m.quad((0,.845,1.02),(1.72,.845,1.02),(1.72,.845,.1),(0,.845,.1),(1.,.84,.2),1)
    for i in range(6):x=-1.9+i*.64;m.box((x+.3,2.42+.02*(i%2),0),(.6,.03,2.3),(.50+.03*(i%3),.42,.34),13,R=Rm(0,.03*(i%3-1),0))
    return m
def tinshop(k):   # a small shop of rusty tin, no two sheets of one colour
    r=np.random.default_rng(40+k);m=M();w,d,h=[(3.6,3.2,2.5),(4.4,3.4,2.7),(3.0,2.8,2.3),(5.2,3.6,2.6)][k];n=int(w/.8)
    def sheets(a,b,y0,y1,nrm):
        a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);k_=max(1,int(L/.8))
        for i in range(k_):
            p,q=a+(b-a)*i/k_,a+(b-a)*(i+1)/k_;c=np.array([TIN,RUST,(.50,.56,.58),(.60,.52,.44),(.42,.50,.46)][r.choice(5,p=[.36,.22,.2,.12,.1])])*r.uniform(.85,1.08);t=np.array(nrm)*.012*(i%2);m.quad((p[0]+t[0],y0,p[1]+t[2]),(q[0]+t[0],y0,q[1]+t[2]),(q[0]+t[0],y1,q[1]+t[2]),(p[0]+t[0],y1,p[1]+t[2]),tuple(c),13,uv=[(0,0),(L/k_*1.6,0),(L/k_*1.6,h),(0,h)]);m.quad((q[0],y0,q[1]),(p[0],y0,p[1]),(p[0],y1,p[1]),(q[0],y1,q[1]),tuple(c*.5),13)
    sheets((w/2,-d/2),(-w/2,-d/2),-.3,h-.3,(0,0,-1));sheets((-w/2,-d/2),(-w/2,d/2),-.3,h-.1,(-1,0,0));sheets((w/2,d/2),(w/2,-d/2),-.3,h-.1,(1,0,0))
    # roof of overlapping sheets, bricks to hold it down
    for i in range(n+1):
        x0=-w/2-.3+i*(w+.6)/(n+1);x1=x0+(w+.6)/(n+1)+.05;c=np.array([TIN,RUST,(.56,.50,.44),(.70,.70,.68)][r.integers(4)])*r.uniform(.85,1.05);y=.012*(i%2);m.quad((x0,h+.12+y,d/2+.75),(x1,h+.12+y,d/2+.75),(x1,h-.28+y,-d/2-.3),(x0,h-.28+y,-d/2-.3),tuple(c),13,uv=[(0,0),(1.3,0),(1.3,d),(0,d)]);m.quad((x1,h+.10+y,d/2+.75),(x0,h+.10+y,d/2+.75),(x0,h-.30+y,-d/2-.3),(x1,h-.30+y,-d/2-.3),tuple(c*.45),13)
    for i in range(5):m.box((r.uniform(-w/2,w/2),h+.0,r.uniform(-.8,1.)),(.24,.10,.12),BR,1)
    m.box((0,.10,.1),(w-.05,.5,d),CD,1);m.box((0,.75,d/2-.35),(w*.9,.8,.5),[(.20,.42,.52),(.62,.50,.36),(.72,.30,.22),(.30,.46,.34)][k],5);m.box((0,1.17,d/2-.35),(w*.94,.05,.62),WD,5);goods(m,-w*.42,w*.42,1.2,d/2-.62,d/2-.08,r,['mix','jar','water','mix'][k])
    for y in(1.35,1.8):m.box((0,y,-d/2+.25),(w*.9,.04,.36),WD,5);goods(m,-w*.42,w*.42,y+.02,-d/2+.08,-d/2+.42,r,'mix')
    hung(m,-w/2+.1,w/2-.1,h-.05,d/2+.45,r,int(w*2.2)) if k in(1,3) else None
    m.box((0,h+.02,d/2+.5),(w*.9,.05,.05),WD,5);q=[(-w/2-.2,h-.45,d/2+1.9),(w/2+.2,h-.45,d/2+1.9),(w/2+.2,h+.02,d/2+.6),(-w/2-.2,h+.02,d/2+.6)]
    if k!=2:tarp(m,-w/2-.2,w/2+.2,d/2+.5,d/2+1.9,h-.02,h-.42,TP[['bl','or','be','bk'][k]],r,.10,5,2,.2);pole(m,-w/2,d/2+1.8,h-.38,.035,r);pole(m,w/2,d/2+1.8,h-.38,.035,r)
    return m
def cart(k):   # a box on wheels, shut or with its flap up
    r=np.random.default_rng(90+k);m=M();c=[(.84,.84,.80),(.16,.36,.66),(.36,.46,.38),(.20,.21,.22)][k];w,h=[(1.5,1.25),(1.7,1.5),(1.3,1.45),(1.2,1.9)][k]
    y=.42 if k!=3 else .08;m.box((0,y+h/2,0),(w,h,.85),c,1);m.box((0,y+h+.03,0),(w+.16,.05,1.02),tuple(v*.8 for v in c),13)
    for x in np.linspace(-w/2+.1,w/2-.1,4):m.box((x,y+h/2,.43),(.03,h,.015),tuple(v*.7 for v in c),1)
    if k!=3:
        for s in(-1,1):K.wheel(m,s*(w/2-.12),.24,-.1,.24,.06)
        m.box((w/2+.35,.60,0),(.7,.04,.04),STL,3)
    if k==2:   # round green top, as the ice sellers have
        A=np.linspace(0,pi,7)
        for a,b in zip(A[:-1],A[1:]):m.quad((w/2*math.cos(a),y+h+.38*math.sin(a),.46),(w/2*math.cos(b),y+h+.38*math.sin(b),.46),(w/2*math.cos(b),y+h+.38*math.sin(b),-.46),(w/2*math.cos(a),y+h+.38*math.sin(a),-.46),(.42,.52,.42),1,n=(0,1,0))
    if k==1:m.box((0,y+h*.32,.44),(w*.98,h*.5,.02),(.20,.50,.40),1)
    return m
def umb(k):
    m=M();C=[[(.82,.16,.18),(.20,.42,.70),(.95,.85,.55),(.22,.52,.38)],[(.86,.70,.48),(.90,.76,.54)],[(.94,.72,.14),(.96,.80,.30)]][k];R=1.45;H=2.25;n=8;m.tube((0,-.3,0),(.05,H+.45,0),.028,STL,3,0,6)
    for i in range(n):
        a,b=i/n*TAU,(i+1)/n*TAU;p=(R*math.cos(a),H-.06,R*math.sin(a));q=(R*math.cos(b),H-.06,R*math.sin(b));t=(0,H+.45,0);pm=(R*.6*math.cos(a),H+.24,R*.6*math.sin(a));qm=(R*.6*math.cos(b),H+.24,R*.6*math.sin(b));c=C[i%len(C)]
        for P in([qm,pm,t],[q,p,pm],[q,pm,qm]):
            P=np.array(P,float);g=np.cross(P[1]-P[0],P[2]-P[0]);g/=np.linalg.norm(g);g=g if g[1]>0 else -g;P=P if np.cross(P[1]-P[0],P[2]-P[0])[1]>0 else P[::-1];m.raw(P,g,0,c,1);m.raw(P[::-1]-(0,.01,0),-g,0,tuple(v*.6 for v in c),1)
    m.box((.1,.72,.1),(1.3,.05,.8),WD,5);[m.box((.1+x,.33,.1+z),(.05,.8,.05),WD,5) for x in(-.6,.6) for z in(-.35,.35)];goods(m,-.5,.7,.75,-.25,.45,np.random.default_rng(k),['fruit','jar','water'][k]);return m
def shed():   # the long shed of tin beyond the stalls, its wide side to the road
    r=np.random.default_rng(8);m=M();w,d,h,rg=27.,11.,3.7,5.7
    def wall(x0,x1,z,s):
        n=int((x1-x0)/.85)
        for i in range(n):
            a=x0+(x1-x0)*i/n;b=x0+(x1-x0)*(i+1)/n;c=np.array([(.63,.65,.65),(.58,.60,.61),(.68,.68,.66),(.55,.50,.45)][r.choice(4,p=[.4,.3,.24,.06])])*r.uniform(.9,1.05);p=[(a,-.4,z),(b,-.4,z),(b,h,z),(a,h,z)];m.quad(*(p if s>0 else p[::-1]),tuple(c),13,uv=[(0,0),(1.5,0),(1.5,h),(0,h)] if s>0 else [(1.5,h),(0,h),(0,0),(1.5,0)])
    wall(-w/2,w/2,d/2,1);wall(-w/2,w/2,-d/2,-1)
    for s in(-1,1):
        n=13
        for i in range(n):
            a=-d/2+d*i/n;b=a+d/n;ya,yb=[h+(rg-h)*(1-abs(q)/(d/2)) for q in(a,b)];c=np.array((.61,.63,.63))*r.uniform(.88,1.05);p=[(s*w/2,-.4,b),(s*w/2,-.4,a),(s*w/2,ya,a),(s*w/2,yb,b)];m.quad(*(p if s>0 else [p[1],p[0],p[3],p[2]]),tuple(c),13,uv=[(0,0),(1.5,0),(1.5,h),(0,h)])
        n=30
        for i in range(n):
            a=-w/2-.5+(w+1)*i/n;b=a+(w+1)/n+.04;c=np.array([(.74,.72,.66),(.68,.66,.61),(.78,.76,.71),(.60,.48,.38)][r.choice(4,p=[.4,.3,.24,.06])])*r.uniform(.92,1.04);z=s*(d/2+.6);y=h-.35;p=[(a,y,z),(b,y,z),(b,rg,0),(a,rg,0)];p=p if s>0 else [p[1],p[0],p[3],p[2]];m.quad(*p,tuple(c),13,uv=[(0,0),(1.6,0),(1.6,6),(0,6)]);m.quad(*[(x,q-.03,zz) for x,q,zz in p[::-1]],(.3,.3,.3),1)
    m.box((0,rg+.03,0),(w+1,.06,.5),(.60,.58,.54),3);m.box((-8,1.35,d/2+.02),(3.2,2.9,.05),(.30,.36,.38),13);m.box((5,1.5,d/2+.02),(1.1,2.2,.05),(.34,.28,.24),5)
    for x in(-2,9):m.box((x,2.3,d/2+.02),(1.4,.9,.05),DK,1)
    return m
def win(m,x,y,z,w,h,c=GL,fr=(.52,.50,.46),grill=1):
    m.box((x,y,z+.02),(w,h,.05),c,2);m.box((x,y-h/2-.04,z+.10),(w+.24,.08,.24),fr,1);m.box((x,y+h/2+.10,z+.20),(w+.36,.07,.46),fr,1)
    if grill:[m.box((x+a,y,z+.06),(.025,h,.02),(.30,.30,.30),3) for a in np.linspace(-w/2+.1,w/2-.1,max(3,int(w/.28)))]
def cream():   # the small two-storey house on the corner, stair painted red up its side
    m=M();C=(.93,.86,.68);w,d=8.2,6.4;m.box((0,1.45,0),(w,3.7,d),C,1);m.box((0,4.75,0),(w,2.9,d),C,1);m.box((0,3.30,0),(w+.5,.20,d+.5),(.86,.79,.62),1);m.box((0,6.26,0),(w+.9,.18,d+.9),(.88,.81,.64),1)
    for s in(-1,1):m.box((s*(w/2+.3),6.55,0),(.12,.5,d+.8),C,1);m.box((0,6.55,s*(d/2+.3)),(w+.7,.5,.12),C,1)
    for x in(-2.7,0,2.7):win(m,x,1.75,d/2,1.7,1.35)
    for x in(-2.7,0,2.7):m.box((x,4.75,d/2+.02),(1.9,1.35,.05),(.10,.09,.08),1);m.box((x,4.75,d/2+.05),(.10,1.35,.05),C,1);m.box((x,4.00,d/2+.12),(2.1,.08,.26),(.80,.72,.55),1)
    for z in(-1.5,1.5):m.box((w/2+.02,4.75,z),(.05,1.3,1.6),(.10,.09,.08),1);m.box((w/2+.02,1.7,z),(.05,1.2,1.4),GL,2)
    n=17   # stair on the left, up to the door of the first floor
    for i in range(n):y=(i+1)*3.35/n;z=d/2+1.6-i*.30;m.box((-w/2-.75,y-.42,z),(1.3,.84,.31),RED,1)
    for z0,z1,y0,y1 in((d/2+1.8,d/2+1.8-n*.30,.9,4.3),):
        for x in(-w/2-1.4,):m.tube((x,y0,z0),(x,y1,z1),.03,RED,3,0,5);[m.tube((x,y0+(y1-y0)*t-.95,z0+(z1-z0)*t),(x,y0+(y1-y0)*t,z0+(z1-z0)*t),.018,RED,3,0,4) for t in np.linspace(0,1,9)]
    m.box((-w/2-.02,4.4,-1.6),(.06,2.1,1.),(.30,.20,.14),5)
    for x in(-3.4,3.4):m.tube((x,6.3,d/2),(x,8.0,d/2),.02,STL,3,0,4);m.quad((x,7.35,d/2),(x+.85,7.30,d/2+.1),(x+.85,7.85,d/2+.1),(x,7.9,d/2),(.02,.42,.29),1);m.quad((x,7.9,d/2-.01),(x+.85,7.85,d/2+.09),(x+.85,7.30,d/2+.09),(x,7.35,d/2-.01),(.02,.42,.29),1)
    for x in(-3.4,3.4):   # the red disc of the flag
        for s in(1,-1):n=14;c=np.array((x+.40,7.60,d/2+.045+.018*s));A=np.linspace(0,TAU,n+1)*s;m.raw(np.array([q for i in range(n) for q in(c,c+(.17*math.cos(A[i]),.17*math.sin(A[i]),.02*math.cos(A[i])),c+(.17*math.cos(A[i+1]),.17*math.sin(A[i+1]),.02*math.cos(A[i+1])))]),(0,0,s),0,(.80,.08,.12),1)
    [m.box((x,6.95,-1),(.9,.9,.3),STL,3,R=Rm(0,-.5,0)) for x in(-.6,.6)];return m
def low():   # grey long house with red bands behind the wall
    m=M();C=(.56,.62,.62);w,d=27.,9.5;m.box((0,1.6,0),(w,4.0,d),C,1);m.box((0,4.9,-.4),(w,2.7,d-1.),C,1)
    for y,z in((3.62,.2),(6.35,-.2)):m.box((0,y,z),(w+1.6,.26,d+1.4),(.62,.66,.66),1);m.box((0,y,z+d/2+.72),(w+1.64,.30,.06),(.66,.22,.18),1);m.box((w/2+.82,y,z),(.06,.30,d+1.44),(.66,.22,.18),1);m.box((-w/2-.82,y,z),(.06,.30,d+1.44),(.66,.22,.18),1)
    for x in np.linspace(-w/2+1.8,w/2-1.8,8):
        for y,z in((1.85,d/2),(4.95,d/2-.9)):m.box((x,y,z+.02),(2.3,1.35,.05),(.13,.17,.19),2);m.box((x,y,z+.05),(.07,1.35,.03),(.5,.5,.5),3)
        m.box((x+1.55,2.0,d/2+.03),(.30,3.4,.10),(.66,.22,.18),1);m.box((x+1.55,4.9,d/2-.87),(.30,2.6,.10),(.66,.22,.18),1)
    m.box((-7,7.2,-1),(5.4,1.5,4.6),C,1);m.quad((-10,7.9,1.7),(-4,7.9,1.7),(-4,9.0,-1),(-10,9.0,-1),(.66,.22,.18),1);m.quad((-4,7.9,-3.7),(-10,7.9,-3.7),(-10,9.0,-1),(-4,9.0,-1),(.6,.20,.16),1)
    for s in(-1,1):m.raw([(-7+s*3,7.9,1.7),(-7+s*3,7.9,-3.7),(-7+s*3,9.0,-1)][::s],(s,0,0),0,C,1)
    return m
def tower(lod=0):   # a hotel that is still being built: bare frame, bricks here and there, iron standing out at the top, bamboo and blue net
    r=np.random.default_rng(12);m=M();C=(.62,.61,.58);w,d,fh,nf=17.,14.,3.25,9;X=np.linspace(-w/2,w/2,5);Z=np.linspace(-d/2,d/2,4)
    for f in range(nf+1):
        y=f*fh;m.box((0,y,0),(w+1.6,.28,d+1.6) if f else (w+.6,.8,d+.6),tuple(v*r.uniform(.93,1.05) for v in C),1)
        if f==nf:break
        for x in X:
            for z in Z:
                if not lod or abs(x)>w/2-1 or abs(z)>d/2-1:m.box((x,y+fh/2,z),(.48,fh,.48),tuple(v*r.uniform(.9,1.05) for v in C),1)
        # filled panels: the more the lower
        for i in range(4):
            for s in(-1,1):
                if r.random()<.78-.06*f:
                    x=(X[i]+X[i+1])/2;L=X[1]-X[0]-.5;z=s*(d/2-.1);op=r.random()<.55;c=tuple(np.array(BR)*r.uniform(.9,1.08))
                    if op:m.box((x,y+.65,z),(L,1.0,.2),c,7);m.box((x,y+fh-.42,z),(L,.55,.2),c,7);m.box((x-L/2+.4,y+1.7,z),(.8,1.4,.2),c,7);m.box((x+L/2-.4,y+1.7,z),(.8,1.4,.2),c,7)
                    else:m.box((x,y+fh/2,z),(L,fh-.3,.2),c,7)
        for i in range(3):
            for s in(-1,1):
                if r.random()<.80-.05*f:z=(Z[i]+Z[i+1])/2;L=Z[1]-Z[0]-.5;c=tuple(np.array(BR)*r.uniform(.9,1.08));h=fh-.3 if r.random()<.6 else 1.1;m.box((s*(w/2-.1),y+.14+h/2,z),(.2,h,L),c,7)
        m.box((0,y+fh/2,0),(w*.34,fh-.3,d*.36),(.40,.39,.37),1)
        if f>=nf-3 and not lod:   # props under the wet slabs
            for x in np.arange(-w/2+1,w/2-.5,1.15):
                for z in(d/2-.6,-d/2+.6):m.tube((x,y,z),(x+r.uniform(-.1,.1),y+fh,z),.045,BB,1,0,4)
    H=nf*fh
    for x in X:
        for z in Z:
            h=r.uniform(.5,1.6);m.box((x,H+h/2,z),(.46,h,.46),C,1) if r.random()<.6 else None
            for a in(-.16,.16):
                for b in(-.16,.16):m.box((x+a+r.uniform(-.05,.05),H+1.6,z+b),(.035,3.2+r.uniform(-.8,.9),.035),(.42,.28,.20),1)
    m.box((5.4,H+2.0,-3.4),(4.6,3.8,4.6),C,1);m.box((5.4,H+4.0,-3.4),(5.4,.25,5.4),C,1);[m.box((5.4+a,H+5.2,-3.4+b),(.04,2.4,.04),(.42,.28,.20),1) for a in(-2,-.7,.7,2) for b in(-2,2)]
    for s,q in((1,0),(-1,1)):   # blue net
        for i in range(5):x=-w/2+i*w/5;h=r.uniform(1.2,3.0);y=H-r.uniform(.2,3.4);c=(.25,.42,.60);z=s*(d/2+.95);p=[(x,y-h,z),(x+w/5,y-h*.8,z),(x+w/5,y,z),(x,y,z)];m.quad(*p,c,1);m.quad(*[(a,b,e-.02*s) for a,b,e in p[::-1]],c,1)
    if not lod:
        for x in np.arange(-w/2-.4,w/2+.5,1.9):m.tube((x,0,d/2+1.05),(x+r.uniform(-.2,.2),H+1.6,d/2+1.05),.05,BB,1,0,4)
        for f in range(1,nf+1):m.tube((-w/2-.8,f*fh-.8,d/2+1.12),(w/2+.8,f*fh-.8+r.uniform(-.2,.2),d/2+1.12),.045,BB,1,0,4)
    return m
def blue():   # pale blue three-storey office with tanks on the roof
    m=M();C=(.52,.62,.80);w,d=15.,11.;H=3*3.2;m.box((0,H/2-.2,0),(w,H+.4,d),C,1)
    for f in range(1,4):m.box((0,f*3.2,0),(w+.7,.22,d+.7),(.60,.69,.85),1)
    for f in range(3):
        for x in np.linspace(-w/2+1.7,w/2-1.7,5):
            if f==0 and abs(x)<1:m.box((x,1.25,d/2+.03),(1.5,2.5,.06),(.24,.20,.18),5);continue
            win(m,x,f*3.2+1.75,d/2,1.7,1.35,GL,(.62,.70,.85))
        for z in(-3,0,3):m.box((w/2+.02,f*3.2+1.75,z),(.05,1.2,1.5),GL,2);m.box((-w/2-.02,f*3.2+1.75,z),(.05,1.2,1.5),GL,2)
    m.box((0,H+.55,d/2+.2),(w+.6,.8,.12),C,1);m.box((0,H+.55,-d/2-.2),(w+.6,.8,.12),C,1);[m.box((s*(w/2+.2),H+.55,0),(.12,.8,d+.4),C,1) for s in(-1,1)];m.box((-3,H+1.5,-1),(5,2.6,4.4),C,1);m.box((-3,H+2.9,-1),(5.6,.2,5),(.6,.68,.84),1)
    for x in(-4.6,-3,-1.4):m.tube((x,H+3,-1.4),(x,H+4.2,-1.4),.58,DK,1,0,12,cap=True)
    return m
def wall():   # four metres of the old boundary wall, stained, a coping gone here and there
    m=M();r=np.random.default_rng(5);C=(.70,.67,.61);m.box((0,.75,0),(4.,2.3,.14),C,1);[m.box((x,.85,0),(.26,2.6,.26),(.66,.63,.57),1) for x in(-1.98,)];m.box((0,1.94,0),(4.,.08,.22),(.62,.60,.55),1);m.box((0,-.1,0),(4.02,.6,.18),(.48,.45,.40),1)
    for i in range(3):x=r.uniform(-1.6,1.6);m.box((x,.6+r.uniform(0,.8),.075),(r.uniform(.4,.9),r.uniform(.3,.6),.012),tuple(np.array(BR)*.9),7)
    return m
def fence():
    m=M();r=np.random.default_rng(6)
    for x in np.arange(-1.9,2.,.22):m.tube((x,-.4,0),(x+r.uniform(-.03,.03),1.15+r.uniform(-.12,.10),0),.016,(.30,.27,.24),3,0,4)
    for y in(.35,.95):m.tube((-2,y,0),(2,y+.02,0),.018,(.30,.27,.24),3,0,4)
    return m
def epole(k):   # concrete pole, arms of iron, white bells; 1: transformer
    m=M();m.tube((0,-.6,0),(0,9.6,0),.17,(.66,.64,.59),1,0,10,.10,cap=True)
    for y,w in((9.3,1.9),(8.35,2.4)):
        m.box((0,y,.12),(w,.10,.09),(.36,.33,.30),3);[m.tube((x,y+.05,.12),(x,y+.24,.12),.045,(.42,.24,.18),1,0,6,cap=True) for x in(-w/2+.1,0,w/2-.1)]
    for y in(7.2,6.9,6.6,6.3):m.tube((0,y,.12),(0,y,.24),.04,(.80,.78,.74),1,0,6,cap=True)
    m.box((.14,3.0,.02),(.03,6.0,.03),DK,1);m.box((0,2.1,.17),(.3,.42,.05),(.80,.76,.70),1)
    if k:
        for x in(-1.2,1.2):m.tube((x,-.6,0),(x,8.,0),.15,(.66,.64,.59),1,0,8,.10) if x>0 else None
        m.box((.6,4.7,.0),(1.6,.12,.8),(.34,.32,.30),3);m.box((.6,5.4,0),(.95,1.2,.62),(.50,.52,.50),3);[m.box((.6+a,5.35,.34),(.04,1.0,.10),(.42,.44,.42),3) for a in np.linspace(-.4,.4,7)];[m.tube((.6+a,6.0,0),(.6+a,6.35,0),.05,(.42,.24,.18),1,0,6) for a in(-.3,0,.3)]
    for i in range(5):a=i*1.3;m.tube((.20*math.cos(a),5.6+.1*i,.20*math.sin(a)),(.24*math.cos(a+2.4),5.5+.1*i,.24*math.sin(a+2.4)),.02,DK,1,0,4)
    return m
def mast():   # the tall light over the crossing
    m=M();H=17.5;m.tube((0,-.6,0),(0,H,0),.24,(.42,.38,.35),3,0,12,.13);m.box((0,.05,0),(1.3,.5,1.3),CD,1);n=16
    for R,y in((1.15,H-.35),(.62,H-.2)):
        for i in range(n):a,b=i/n*TAU,(i+1)/n*TAU;m.tube((R*math.cos(a),y,R*math.sin(a)),(R*math.cos(b),y,R*math.sin(b)),.035,(.34,.33,.32),3,0,5)
    for i in range(8):
        a=i/8*TAU;c,s=math.cos(a),math.sin(a);m.tube((0,H-.1,0),(1.15*c,H-.35,1.15*s),.028,(.34,.33,.32),3,0,4);R=Rm(-a+pi/2,.55,0);p=np.array((1.28*c,H-.05,1.28*s));m.box(p,(.46,.40,.16),(.13,.13,.14),3,R=R);q=p+R@np.array((0,0,.09));m.box(q,(.40,.34,.02),(1.,.96,.82),15,R=R)
    m.lathe([(0,H+.35),(.5,H+.22),(.62,H-.05),(.5,H-.1)],(.36,.34,.32),3,0,12);m.box((.1,2.2,.24),(.42,.6,.16),(.50,.50,.48),3);return m
def solar():   # its post has begun to lean
    m=M();T=lambda y:(.10*y,y,0);m.tube((0,-.4,0),T(5.4),.07,(.42,.30,.24),3,0,7);R=Rm(.5,-.55,0);m.box((T(5.4)[0],5.62,0),(1.5,.05,.95),(.80,.82,.84),3,R=R);m.box((T(5.4)[0],5.65,0),(1.4,.05,.87),(.07,.10,.20),2,R=R);m.box((T(4.9)[0]+.12,4.9,0),(.34,.40,.26),(.44,.32,.26),3);m.tube(T(4.5),(-.75,5.0,.1),.028,(.42,.30,.24),3,0,5);m.box((-.95,5.02,.1),(.5,.07,.2),(.6,.6,.6),3);m.box((-.95,4.98,.1),(.42,.02,.15),(1.,.98,.9),15);return m
def barrier():
    m=M();m.box((0,1.0,0),(2.5,1.55,.05),(.86,.86,.82),1)
    for x in(-1.28,1.28):m.box((x,.92,0),(.07,1.75,.07),(.55,.10,.09),3);m.box((x,.18,0),(.08,.08,1.0),(.55,.10,.09),3);[K.wheel(m,x,.08,z,.08,.05) for z in(-.45,.45)]
    m.box((0,1.80,0),(2.6,.06,.07),(.55,.10,.09),3);m.box((0,.20,0),(2.6,.06,.07),(.55,.10,.09),3);return m
def board(w,h,y):
    m=M();[m.tube((x,-.4,-.05),(x,y+h,-.05),.035,(.45,.42,.38),3,0,5) for x in(-w*.38,w*.38)];m.box((0,y+h/2,0),(w,h,.05),(.80,.79,.75),1);return m
def drums():
    m=M()
    for x,z,c in((0,0,(.30,.30,.28)),(.66,.1,(.38,.34,.28)),(1.3,-.05,(.26,.30,.34))):m.tube((x-.6,0,z),(x-.6,.92,z),.30,c,3,0,12,cap=True);[m.tube((x-.6,y,z),(x-.6,y+.03,z),.315,c,3,0,12) for y in(.28,.60)]
    return m
def seats():   # red plastic seats round a low table
    m=M();m.box((0,.62,0),(1.5,.05,.8),(.76,.16,.14),1);[m.box((x,.3,z),(.06,.62,.06),(.7,.14,.12),1) for x in(-.65,.65) for z in(-.3,.3)]
    for x,z in((-.6,.75),(0,.8),(.6,.72),(-.55,-.75),(.1,-.8),(.95,-.05)):stool(m,x,z,(.86,.12,.12))
    return m
def van():   # battery van: a flat deck under a red printed cloth, the driver's box in front
    m=M();r=np.random.default_rng(2);C=(.86,.26,.20);m.box((0,.64,-.55),(1.30,.10,2.05),WD,5)
    m.box((0,.70,-.55),(1.36,.03,2.12),C,1)
    for i in range(5):
        for j in range(8):m.box((-.52+i*.26,.717,-1.45+j*.26),(.10,.004,.10),(.62,.10,.16) if (i+j)%2 else (.98,.72,.30),1,R=Rm(.78))
    for s in(-1,1):
        for z in np.arange(-1.55,.48,.12):m.quad((s*.685,.52-.03*(int(z*50)%2),z+(.06 if s<0 else -.06)*-1),(s*.685,.52,z+(.06 if s<0 else -.06)),(s*.68,.71,z+(.06 if s<0 else -.06)),(s*.68,.71,z-(.06 if s<0 else -.06)),tuple(np.array(C)*(.85 if int(round(z/.12))%2 else 1.)),1)
        K.wheel(m,s*.62,.30,-.95,.30,.10);m.box((s*.62,.62,-.95),(.16,.03,.62),STL,3);m.tube((s*.15,.45,.3),(s*.05,.62,1.05),.03,(.14,.16,.20),3,0,5)
    m.box((0,.42,-.5),(.9,.22,1.5),(.13,.14,.16),1);m.box((0,.62,.62),(.44,.46,.40),(.13,.14,.16),1);m.box((0,.88,.62),(.46,.09,.42),(.74,.66,.40),1);m.box((0,1.16,.42),(.44,.44,.06),(.74,.66,.40),1)
    K.wheel(m,0,.32,1.45,.32,.10);m.tube((0,.32,1.45),(0,1.08,1.18),.032,STL,3,0,6);m.tube((-.36,1.12,1.10),(.36,1.12,1.10),.018,DK,3,0,5);m.box((0,.70,1.50),(.18,.03,.6),STL,3,R=Rm(0,.15));m.box((0,1.0,1.26),(.22,.20,.12),(.82,.12,.12),1);m.tube((0,1.0,1.32),(0,1.0,1.36),.07,(1,1,.9),1,0,8,cap=True)
    return m
def litter(k):   # what people let fall: paper, polythene, bottles, the shells of green coconuts
    r=np.random.default_rng(60+k);m=M()
    for i in range(64):
        a=r.random()*TAU;q=2.6*math.sqrt(r.random());x,z=q*math.cos(a),q*math.sin(a);R=Rm(r.random()*TAU,r.uniform(-.12,.12),r.uniform(-.12,.12));t=r.random()
        if t<.55:s=r.uniform(.07,.23);m.box((x,.018,z),(s,.006,s*r.uniform(.5,1.2)),[(.92,.92,.90),(.80,.76,.66),(.30,.50,.80),(.85,.25,.22),(.95,.82,.30),(.12,.12,.13),(.72,.74,.72)][r.integers(7)],1,R=R,faces='YxXzZ')
        elif t<.72:d=R@np.array((.10,0,0));m.tube((x-d[0],.035,z-d[2]),(x+d[0],.035,z+d[2]),.03,(.62,.76,.86),1,0,5)
        elif t<.86:m.ball((x,.06,z),.10,(.40,.42,.18) if r.random()<.5 else (.48,.36,.22),1,0,6,.075)
        else:m.box((x,.02,z),(r.uniform(.08,.18),.04,.07),BR,1,R=R)
    return m
def heap(k):   # a pile at the roadside
    r=np.random.default_rng(80+k);m=M();m.lathe([(1.35,0),(1.0,.16),(.55,.32),(0,.42)],(.40,.35,.27),1,0,12,(0,-.02,0),1.2,.9)
    for i in range(130):
        a=r.random()*TAU;q=math.sqrt(r.random())*1.45;x,z=1.2*q*math.cos(a),.9*q*math.sin(a);y=max(0,.42*(1-(q/1.4)**1.4));R=Rm(*r.uniform(-1,1,3)*(3,.7,.7));s=r.uniform(.07,.24);m.box((x,y+.03,z),(s,.012 if r.random()<.6 else .08,s*r.uniform(.4,1.)),[(.90,.90,.88),(.12,.12,.13),(.25,.46,.78),(.82,.22,.20),(.93,.80,.30),(.30,.52,.32),(.70,.62,.50),(.82,.82,.80)][r.integers(8)],1,R=R)
    for i in range(7):a=r.random()*TAU;m.ball((1.3*math.cos(a),.09,1.1*math.sin(a)),.12,(.42,.42,.18),1,0,6,.10)
    for i in range(3):x,z=r.uniform(-.7,.7,2);m.ball((x,.38,z),r.uniform(.2,.32),[(.13,.13,.14),(.62,.64,.62),(.15,.30,.55)][i],1,0,7)
    return m
L={**{'zs%d'%i:(lambda i=i:stall(i)) for i in range(10)},'zwood':wood,**{'ztin%d'%i:(lambda i=i:tinshop(i)) for i in range(4)},**{'zcart%d'%i:(lambda i=i:cart(i)) for i in range(4)},**{'zumb%d'%i:(lambda i=i:umb(i)) for i in range(3)},'zshed':shed,'zcream':cream,'zlow':low,'ztower':tower,'zblue':blue,'zwall':wall,'zfence':fence,'zpole0':lambda:epole(0),'zpole1':lambda:epole(1),'zmast':mast,'zsolar':solar,'zbarr':barrier,'zbd0':lambda:board(1.25,2.7,1.5),'zbd1':lambda:board(2.4,1.5,1.7),'zbd2':lambda:board(1.7,1.15,1.9),'zdrum':drums,'zseat':seats,'zvan':van,**{'zlit%d'%i:(lambda i=i:litter(i)) for i in range(3)},**{'zheap%d'%i:(lambda i=i:heap(i)) for i in range(2)}}
# ---- the street from the crossing to Alipur: houses of every kind shoulder to shoulder
import numpy as _np
def shut(m,x,z,w,h,c,op,r):   # a shop front: rolled shutter down, or open with goods inside
    if op:
        m.box((x,h/2,z-.9),(w,h,.05),(.16,.14,.12),1);m.box((x,.45,z-.15),(w*.92,.9,.5),[(.62,.50,.36),(.22,.42,.52),(.72,.30,.22)][int(r.integers(3))],5);goods(m,x-w*.44,x+w*.44,.92,z-.38,z+.08,r,['mix','jar','water','mix'][int(r.integers(4))])
        for y in(1.35,1.85):m.box((x,y,z-.72),(w*.94,.04,.3),WD,5);goods(m,x-w*.44,x+w*.44,y+.02,z-.86,z-.58,r,'mix')
    else:
        m.box((x,h/2,z-.06),(w,h,.05),c,1)
        for y in np.arange(.15,h,.22):m.box((x,y,z-.03),(w,.03,.02),tuple(v*.72 for v in c),1)
SHC=[(.44,.50,.54),(.30,.42,.58),(.56,.56,.52),(.34,.46,.38),(.60,.34,.28)]
def awn(m,x0,x1,y,z,r,out=1.7):   # tin eaves over the shops, each sheet its own colour
    n=max(1,int((x1-x0)/.85))
    for i in range(n):
        a=x0+(x1-x0)*i/n;b=x0+(x1-x0)*(i+1)/n+.03;c=np.array([TIN,RUST,(.72,.68,.58),(.56,.50,.44)][r.integers(4)])*r.uniform(.86,1.05);k=.012*(i%2);p=[(a,y-.42+k,z+out),(b,y-.42+k,z+out),(b,y+k,z),(a,y+k,z)];m.quad(*p,tuple(c),13,uv=[(0,0),(1.4,0),(1.4,1.7),(0,1.7)]);m.quad(*[(u,v-.02,w) for u,v,w in p[::-1]],tuple(c*.45),13)
    for x in np.arange(x0+.1,x1,2.6):pole(m,x,z+out-.1,y-.42,.035,r)
def bld(k):   # origin: middle of the house on the ground, front +z
    r=np.random.default_rng(300+k);m=M()
    w,d,nf,C,wc=[(8.,11.,5,(.66,.52,.40),(.13,.15,.18)),(11.,12.,5,(.80,.62,.55),(.16,.30,.66)),(12.,10.,3,(.80,.81,.80),(.14,.30,.72)),(9.,11.,5,(.24,.36,.66),(.20,.28,.36)),(9.5,9.,2,(.60,.56,.50),(.16,.24,.44)),(8.5,10.,4,(.82,.72,.50),(.18,.28,.30)),(10.,11.,4,(.60,.70,.62),(.16,.20,.24))][k];fh=3.05;H=nf*fh+.35
    m.box((0,1.55,-.55),(w,3.1,d-1.1),tuple(v*.92 for v in C),1);m.box((0,3.3,0),(w+.3,.28,d+.3),(.62,.60,.56),1);n=3 if w>8.6 else 2;u=w/n
    for i in range(n+1):m.box((-w/2+i*u,1.55,d/2-.30),(.30,3.1,.5),(.62,.59,.54),1)
    for i in range(n):shut(m,-w/2+(i+.5)*u,d/2-.25,u-.32,2.65,SHC[int(r.integers(5))],r.random()<.62,r)
    m.box((0,(3.4+H)/2,-.2),(w,H-3.4,d-.4),C,1)
    if k in(0,5):   # glazed tiles in rows of two tones
        for f in range(1,nf):
            y=f*fh+.4;c2=tuple(np.array(C)*(1.22 if f%2 else .80));m.box((0,y+1.5,d/2-.19),(w-.02,2.3,.02),c2,7);m.box((w/2+.01,y+1.5,-.2),(.02,2.3,d-.42),c2,7);m.box((-w/2-.01,y+1.5,-.2),(.02,2.3,d-.42),c2,7)
    for f in range(1,nf):
        y=f*fh+.35;m.box((0,y,0),(w+.24,.16,d+.1),tuple(v*.84 for v in C),1)
        bal=k in(3,5,6) and f<nf
        for i in range(n):
            x=-w/2+(i+.5)*u
            if k==4 and r.random()<.4:m.box((x,y+1.6,d/2-.17),(1.2,1.3,.05),DK,1);continue
            win(m,x,y+1.65,d/2-.2,1.35,1.4,wc,(.86,.86,.84),0);m.box((x,y+1.65,d/2-.13),(.05,1.4,.03),(.86,.86,.84),1)
        for z in np.linspace(-d/2+1.8,d/2-2.2,3):
            for s in(-1,1):
                if r.random()<.72:m.box((s*(w/2+.03),y+1.65,z),(.06,1.25,1.2),wc,2);m.box((s*(w/2+.08),y+2.4,z),(.3,.07,1.5),tuple(v*.8 for v in C),1)
        if bal:
            m.box((0,y+.02,d/2+.45),(w*.96,.14,1.3),(.70,.68,.64),1);[m.box((x,y+.55,d/2+1.06),(.035,1.0,.035),STL,3) for x in np.linspace(-w*.47,w*.47,15)];m.box((0,y+1.05,d/2+1.06),(w*.96,.06,.06),STL,3)
            for i in range(int(r.integers(1,5))):x=r.uniform(-w*.4,w*.4);c=[(.80,.24,.24),(.24,.40,.68),(.90,.88,.82),(.88,.70,.24)][int(r.integers(4))];m.quad((x-.25,y+.35,d/2+1.12),(x+.25,y+.35,d/2+1.12),(x+.25,y+1.06,d/2+1.12),(x-.25,y+1.06,d/2+1.12),c,1)
        if r.random()<.75:x=-w/2+(r.integers(n)+.5)*u+.95;m.box((x,y+.75,d/2+.02),(.75,.52,.34),(.88,.88,.85),1);m.box((x,y+.75,d/2+.20),(.40,.40,.02),(.30,.32,.34),1)
    if k in(4,2):   # bricks bare on the flank
        for i in range(5):m.box((r.choice([-1,1])*(w/2+.01),r.uniform(1.2,H-1),r.uniform(-d/2+1,d/2-1.6)),(.03,r.uniform(.8,2.),r.uniform(1.,2.6)),tuple(np.array(BR)*.92),7)
    m.box((0,H+.05,-.1),(w+.4,.2,d+.2),(.64,.62,.58),1)
    if k in(1,2,4,6):   # the next floor is meant to come: posts with their iron
        for x in np.linspace(-w/2+.3,w/2-.3,4):
            for z in(-d/2+.5,0,d/2-.5):
                h=r.uniform(.5,1.5);m.box((x,H+h/2,z),(.32,h,.32),(.60,.57,.52),1);[m.box((x+a+r.uniform(-.03,.03),H+h+.6,z+b),(.028,1.5+r.uniform(-.4,.5),.028),(.46,.28,.18),1) for a in(-.10,.10) for b in(-.10,.10)]
    else:m.box((0,H+.5,d/2-.1),(w+.2,.8,.12),C,1);[m.box((s*(w/2+.04),H+.5,-.1),(.12,.8,d),C,1) for s in(-1,1)]
    m.tube((w*.22,H,-d*.22),(w*.22,H+1.35,-d*.22),.6,DK,1,0,11,cap=True);m.tube((w*.22+1.3,H,-d*.22),(w*.22+1.3,H+1.2,-d*.22),.52,DK,1,0,11,cap=True);m.tube((-w*.25,H,-d*.2),(-w*.25,H+2.6,-d*.2),.02,STL,3,0,4)
    if k==1:   # the flank wrapped in printed cloth of a steel maker: red and white bands
        for f in range(1,nf):
            y=f*fh+.35
            for s in(-1,1):m.box((s*(w/2+.10),y+1.5,-.2),(.02,3.0,d-.5),(.90,.90,.89),1);m.box((s*(w/2+.12),y+.45,-.2),(.02,1.15,d-.5),(.80,.12,.13),1);[m.box((s*(w/2+.14),y+1.9,z),(.05,1.1,1.0),(.14,.26,.66),2) for z in(-3.2,.2,3.)]
        m.box((w/2+.12,H-.35,-.2),(.02,.75,d-.5),(.80,.12,.13),1)
    awn(m,-w/2-.2,w/2+.2,3.05,d/2-.05,r,1.5) if k!=3 else m.box((0,3.02,d/2+.7),(w,.12,1.4),(.62,.60,.56),1)
    for x in(-w*.38,w*.1):stool(m,x,d/2+.8) if r.random()<.5 else m.box((x,.22,d/2+.7),(.55,.44,.45),[(.20,.40,.72),(.66,.52,.36)][int(r.integers(2))],1)
    return m
def row_(k):   # three or four shops under one roof
    r=np.random.default_rng(400+k);m=M();n=[3,4,3][k];u=3.1;w=n*u;d=5.4;C=[(.74,.70,.60),(.62,.66,.68),(.70,.56,.46)][k];h=3.1
    m.box((0,h/2,-d/2+.1),(w,h,.2),C,1);[m.box((-w/2+i*u,h/2,0),(.22,h,d),C if i in(0,n) else (.60,.57,.52),1) for i in range(n+1)];m.box((0,.06,.2),(w+.1,.4,d+.6),CD,1)
    for i in range(n):shut(m,-w/2+(i+.5)*u,d/2-.1,u-.28,2.6,SHC[int(r.integers(5))],r.random()<.7,r)
    m.box((0,2.88,d/2-.1),(w,.5,.12),C,1)
    if k==1:m.box((0,h+.1,0),(w+.8,.18,d+1),(.60,.58,.54),1);[m.box((x,h+.7,z),(.28,1.1,.28),(.58,.55,.50),1) for x in np.linspace(-w/2+.3,w/2-.3,4) for z in(-2,2)]
    else:
        nn=int((w+.8)/.9)
        for i in range(nn):
            a=-w/2-.4+(w+.8)*i/nn;b=a+(w+.8)/nn+.03;c=np.array([TIN,RUST,(.72,.68,.58),(.62,.62,.60)][r.integers(4)])*r.uniform(.86,1.05)
            for s in(-1,1):p=[(a,h-.05,s*(d/2+.5)),(b,h-.05,s*(d/2+.5)),(b,h+1.15,0),(a,h+1.15,0)];p=p if s>0 else [p[1],p[0],p[3],p[2]];m.quad(*p,tuple(c),13,uv=[(0,0),(1.4,0),(1.4,3),(0,3)]);m.quad(*[(x,y-.03,z) for x,y,z in p[::-1]],(.3,.29,.27),1)
        for s in(-1,1):m.raw([(s*w/2,h-.05,s*d/2),(s*w/2,h-.05,-s*d/2),(s*w/2,h+1.05,0)],(s,0,0),0,C,1)
    awn(m,-w/2-.1,w/2+.1,2.72,d/2+.05,r,1.8)
    for i in range(4):x=r.uniform(-w/2+.4,w/2-.4);stool(m,x,d/2+.9) if i%2 else m.box((x,.3,d/2+.5),(.5,.6,.4),[(.20,.40,.72),(.78,.18,.16),(.66,.52,.36)][int(r.integers(3))],1)
    return m
def press():   # the long low club house of the newspaper men, tin on its roof
    m=M();w,d,h=14.,7.,3.1;C=(.44,.52,.62);m.box((0,h/2-.1,0),(w,h+.2,d),C,1);m.box((0,.1,0),(w+.6,.4,d+.6),CD,1);n=17
    for i in range(n):
        a=-w/2-.5+(w+1)*i/n;b=a+(w+1)/n+.03;c=np.array((.80,.76,.62))*(.94+.08*(i%2))
        for s in(-1,1):p=[(a,h-.15,s*(d/2+.7)),(b,h-.15,s*(d/2+.7)),(b,h+1.7,0),(a,h+1.7,0)];p=p if s>0 else [p[1],p[0],p[3],p[2]];m.quad(*p,tuple(c),13,uv=[(0,0),(1.4,0),(1.4,4),(0,4)]);m.quad(*[(x,y-.03,z) for x,y,z in p[::-1]],(.3,.3,.3),1)
    for s in(-1,1):m.raw([(s*w/2,h,s*d/2),(s*w/2,h,-s*d/2),(s*w/2,h+1.55,0)],(s,0,0),0,C,1)
    for x in(-4.2,4.2):win(m,x,1.75,d/2,2.8,1.5,(.14,.20,.46),(.86,.86,.84),0);[m.box((x+a,1.75,d/2+.06),(.05,1.5,.03),(.86,.86,.84),1) for a in(-.7,0,.7)]
    m.box((0,1.25,d/2+.03),(1.3,2.5,.06),(.30,.22,.16),5);[m.tube((x,0,d/2+1.4),(x,6.2,d/2+1.4),.03,STL,3,0,5) for x in(-1.4,-.6)];return m
def motel():   # the state's motel: two floors of arches, a round stair tower of green glass at the street end
    m=M();C=(.90,.84,.70);n=14;u=4.0;w=n*u;d=11.;fh=3.4
    m.box((0,3.6,-1.2),(w,7.4,d-2.4),C,1);[m.box((0,y,0),(w+.6,.26,d+.4),(.84,.78,.64),1) for y in(.12,fh+.1,2*fh+.2)];m.box((0,7.55,d/2+.1),(w+.8,.75,.2),(.92,.87,.75),1);m.box((0,7.55,-d/2),(w+.8,.75,.2),(.92,.87,.75),1)
    for i in range(n+1):m.box((-w/2+i*u,3.6,d/2-.15),(.42,7.2,.5),C,1)
    for f in range(2):
        y=f*fh+.25
        for i in range(n):
            x=-w/2+(i+.5)*u;m.box((x,y+1.25,d/2-2.36),(1.1,2.4,.05),(.52,.24,.18),5) if i%2 else win(m,x,y+1.6,d/2-2.4,1.7,1.3,(.16,.40,.42),(.80,.75,.62),0)
            if i%2:m.box((x+1.25,y+1.6,d/2-2.36),(.9,1.2,.05),(.16,.40,.42),2)
            R=u/2-.21;Y=y+fh-.35;A=np.linspace(0,pi,9);q=1.55   # the arch: wall above a flat round
            for a,b in zip(A[:-1],A[1:]):
                p=[(x+R*math.cos(a),Y-q+q*math.sin(a),d/2),(x+R*math.cos(b),Y-q+q*math.sin(b),d/2),(x+R*math.cos(b),Y+.1,d/2),(x+R*math.cos(a),Y+.1,d/2)];m.quad(p[1],p[0],p[3],p[2],C,1);m.quad(*[(e,f_,g-.3) for e,f_,g in p],tuple(v*.8 for v in C),1)
            m.box((x,y+.45,d/2),(u-.42,.75,.16),(.95,.91,.80),1)
    X=-w/2-2.4;m.lathe([(2.7,0),(2.7,10.6)],C,1,0,20,(X,0,d/2-2.6))
    for f in range(3):m.lathe([(2.76,f*3.3+.9),(2.76,f*3.3+3.0)],(.16,.44,.42),2,0,20,(X,0,d/2-2.6));[m.box((X+2.8*math.cos(a),f*3.3+1.95,d/2-2.6+2.8*math.sin(a)),(.09,2.1,.09),(.90,.90,.88),1) for a in np.linspace(0,TAU,17)[:-1]]
    m.lathe([(0,11.2),(3.6,10.95),(3.6,10.6),(2.7,10.6)],(.86,.80,.66),1,0,20,(X,0,d/2-2.6));return m
def lowall():
    m=M();m.box((0,.35,0),(4.,1.1,.22),(.74,.62,.50),7);m.box((0,.93,0),(4.,.06,.26),(.66,.60,.52),1);m.box((-1.95,.55,0),(.34,1.6,.34),(.66,.60,.52),1);return m
def gate():   # a gate post with a round lamp
    m=M();m.box((0,1.2,0),(.55,3.0,.55),(.70,.62,.50),1);m.box((0,2.74,0),(.80,.12,.80),(.64,.58,.48),1);m.ball((0,3.06,0),.27,(.96,.90,.76),1,0,12);return m
def fridge():
    m=M();m.box((0,.98,0),(.72,1.9,.68),(.78,.08,.10),1);m.box((0,1.0,.35),(.58,1.35,.02),(.16,.20,.24),2)
    for y in(.5,.85,1.2,1.5):[m.box((x,y,.33),(.09,.2,.03),c,1) for x,c in zip((-.2,-.07,.07,.2),((.8,.2,.1),(.9,.6,.1),(.2,.6,.3),(.8,.2,.1)))]
    return m
def water():
    m=M()
    for i in range(4):
        for j in range(2):
            for k in range(2 if i%3 else 3):m.box((-.75+i*.5,.16+k*.33,-.2+j*.42),(.46,.30,.38),(.42+.05*((i+k)%2),.62,.82),1);m.box((-.75+i*.5,.32+k*.33,-.2+j*.42),(.44,.02,.36),(.12,.34,.72),1)
    return m
def pole3():   # the pole with its three white cans
    m=M();m.add(epole(0));m.box((0,6.9,.0),(2.3,.12,.12),(.40,.37,.33),3);m.box((0,5.9,.0),(2.3,.12,.12),(.40,.37,.33),3)
    for x,z in((-1.0,.12),(0,.42),(1.0,.12)):m.tube((x,5.75,z),(x,6.85,z),.29,(.84,.85,.83),1,0,12,cap=True);m.tube((x,6.85,z),(x,7.12,z),.05,(.30,.20,.16),1,0,6);m.tube((x,6.72,z),(x,6.78,z),.31,(.70,.72,.70),1,0,12)
    return m
def vboard(w,h,y):   # hangs at right angles from a house or stands on one leg: read from both sides
    m=M();m.tube((-w/2-.05,-.4,0),(-w/2-.05,y+h,0),.045,(.42,.38,.34),3,0,6);m.box((0,y+h/2,0),(w,h,.08),(.20,.20,.22),1);return m
def muni():   # the town hall: three floors, a porch on two round columns, fins between the windows
    m=M();w,d,fh=22.,12.,3.4;C=(.88,.84,.74);T=(.18,.42,.34);H=3*fh+.6;W_=(.12,.24,.34)
    m.box((0,.05,0),(w+1.2,.9,d+1.2),(.62,.60,.56),1);m.box((0,H/2+.2,0),(w,H-.2,d),C,1)
    for f in range(4):m.box((0,f*fh+.5,0),(w+.5,.24,d+.5),(.78,.73,.62),1)
    n=7;u=w/n
    for f in range(3):
        y=f*fh+.62
        for i in range(n):
            x=-w/2+(i+.5)*u
            if i==3:continue
            win(m,x,y+1.65,d/2,1.9,1.5,W_,(.92,.91,.88),0);m.box((x,y+1.65,d/2+.05),(.05,1.5,.04),(.92,.91,.88),1);m.box((x,y+2.55,d/2+.35),(2.3,.10,.7),(.78,.73,.62),1);m.box((x,y+1.65,-d/2-.02),(1.8,1.4,.05),W_,2)
        for z in(-3.6,0,3.6):
            for s in(-1,1):m.box((s*(w/2+.02),y+1.65,z),(.05,1.4,1.7),W_,2)
    for i in range(1,n):
        if i not in(3,4):m.box((-w/2+i*u,H/2+.3,d/2+.2),(.24,H-.6,.42),T,1)
    m.box((0,H/2+.8,d/2+.15),(u+.5,H+1.0,.36),T,1)
    for f in(1,2):m.box((0,f*fh+2.2,d/2+.36),(u-.7,2.2,.05),W_,2);[m.box((x,f*fh+2.2,d/2+.40),(.06,2.2,.05),(.92,.91,.88),1) for x in(-.75,0,.75)]
    m.box((0,1.85,d/2+.36),(2.4,2.5,.05),W_,2);m.box((0,1.85,d/2+.40),(.08,2.5,.05),(.92,.91,.88),1)
    m.box((0,3.72,d/2+1.05),(6.6,.95,2.1),C,1);m.box((0,4.24,d/2+1.05),(6.9,.12,2.3),(.78,.73,.62),1)
    for x in(-2.7,2.7):m.tube((x,.3,d/2+1.7),(x,3.3,d/2+1.7),.24,(.92,.90,.84),1,0,12)
    for i in range(3):m.box((0,.36-.15*i,d/2+1.6+.35*i),(6.4,.30,1.9),(.66,.64,.60),1)
    m.box((0,H+.45,d/2+.02),(w+.3,.95,.16),C,1);[m.box((s*(w/2+.06),H+.45,0),(.16,.95,d+.2),C,1) for s in(-1,1)];m.box((0,H+.45,-d/2),(w+.3,.95,.16),C,1);m.box((0,10.75,d/2+.18),(10.4,2.5,.30),(.94,.93,.90),1)
    for x in(-6,-4.4):m.tube((x,H,-3),(x,H+1.6,-3),.68,DK,1,0,12,cap=True)
    return m
def terminal():   # the hall of the bus stand: ticket windows below, a deep roof before them, offices above
    m=M();w,d=46.,11.;C=(.90,.87,.80);B_=(.16,.38,.58);n=14;u=w/n
    m.box((0,.05,.8),(w+2,.7,d+5),(.64,.62,.58),1);m.box((0,3.9,-.6),(w,7.4,d-1.2),C,1)
    for i in range(n):
        x=-w/2+(i+.5)*u
        if i in(4,9):m.box((x,1.75,d/2-1.18),(2.3,2.7,.05),DK,1);m.box((x,1.75,d/2-1.14),(.07,2.7,.05),(.8,.8,.78),1)
        else:m.box((x,1.95,d/2-1.18),(2.4,1.35,.05),(.13,.17,.20),2);m.box((x,1.2,d/2-1.0),(2.6,.09,.5),(.55,.42,.30),5);m.box((x,2.95,d/2-1.10),(2.9,.52,.12),[(.72,.14,.14),(.12,.32,.62),(.10,.42,.28),(.86,.62,.12),(.42,.16,.42)][i%5],1);[m.box((x+a,1.95,d/2-1.12),(.03,1.35,.03),(.7,.7,.68),3) for a in(-.8,-.4,0,.4,.8)]
        win(m,x,5.75,d/2-1.2,1.9,1.35,(.14,.28,.38),(.90,.89,.85),0);m.box((x,5.75,-d/2-.02),(1.8,1.3,.05),(.14,.28,.38),2)
    m.box((0,3.75,d/2+1.0),(w+1.6,.26,4.6),(.78,.76,.70),1);m.box((0,3.75,d/2+3.32),(w+1.6,.62,.12),B_,1)
    for i in range(0,n+1,2):m.box((-w/2+i*u,2.0,d/2+2.8),(.34,3.5,.34),(.86,.83,.76),1)
    m.box((0,7.65,-.5),(w+1,.24,d+.1),(.74,.70,.62),1);m.box((0,8.0,d/2-1.0),(w+.6,.62,.16),B_,1);m.box((0,8.9,d/2+1.9),(14.,3.2,.24),(.94,.93,.90),1);[m.box((x,6.2,d/2+1.75),(.22,5.,.22),(.6,.6,.58),3) for x in(-6.2,6.2)]
    for x in np.arange(-w/2+3,w/2-2,6.2):m.box((x,.74,d/2+1.2),(2.6,.09,.5),(.20,.40,.62),1);m.box((x,1.05,d/2+.96),(2.6,.5,.06),(.20,.40,.62),1);[m.box((x+a,.5,d/2+1.2),(.08,.5,.4),STL,3) for a in(-1,1)]
    return m
def tgate():   # two pillars and a beam over the way in
    m=M()
    for s in(-1,1):m.box((s*4.7,2.7,0),(.62,6.1,.62),(.90,.87,.80),1);m.box((s*4.7,.35,0),(.86,1.3,.86),(.16,.38,.58),1)
    m.box((0,5.75,0),(10.2,1.75,.40),(.94,.93,.90),1);m.box((0,6.70,0),(10.8,.16,.66),(.16,.38,.58),1);m.box((0,4.82,0),(10.0,.12,.5),(.16,.38,.58),1);return m
def bam(k):   # a fence of branches pushed into the bank, three crooked rails tied to them
    r=np.random.default_rng(60+k);m=M();c=lambda:tuple(np.array((.50,.43,.34))*r.uniform(.72,1.15))
    for x in np.arange(-1.45,1.5,.29):h=r.uniform(.85,1.45);dx,dz=r.uniform(-.13,.13,2);m.tube((x,-.55,0),(x+dx,h,dz),r.uniform(.015,.028),c(),1,0,3)
    for y in(.32,.68,1.0):
        P=[(x,y+r.uniform(-.07,.07) if -1.4<x<1.4 else y,r.uniform(-.03,.03)) for x in np.linspace(-1.52,1.52,4)]
        for a,b in zip(P[:-1],P[1:]):m.tube(a,b,.02,c(),1,0,3)
    return m
def bamfar():
    r=np.random.default_rng(61);m=M();c=(.44,.38,.30)
    for x in np.arange(-1.3,1.5,.52):h=r.uniform(.9,1.4);m.quad((x-.03,-.3,0),(x+.03,-.3,0),(x+.03+.08,h,0),(x+.08,h,0),c,1);m.quad((x+.03,-.3,0),(x-.03,-.3,0),(x+.08,h,0),(x+.11,h,0),c,1)
    for y in(.4,.95):m.quad((-1.52,y-.03,0),(1.52,y-.03,0),(1.52,y+.03,0),(-1.52,y+.03,0),c,1);m.quad((1.52,y-.03,0),(-1.52,y-.03,0),(-1.52,y+.03,0),(1.52,y+.03,0),c,1)
    return m
def pad(m,w,d,dz=0):m.box((0,-.72,dz),(w,1.5,d),(.62,.52,.38),1)
def corr(m,x0,x1,z0,z1,y0,y1,cs,r,u=.8):   # a tin roof, back z0 at y0, front z1 at y1
    n=max(2,int((x1-x0)/u))
    for i in range(n):
        a=x0+(x1-x0)*i/n;b=x0+(x1-x0)*(i+1)/n+.04;c=np.array(cs[r.integers(len(cs))])*r.uniform(.9,1.06);t=.012*(i%2);m.quad((a,y1+t,z1),(b,y1+t,z1),(b,y0+t,z0),(a,y0+t,z0),tuple(c),13,uv=[(0,0),(1.3,0),(1.3,z1-z0),(0,z1-z0)]);m.quad((b,y1+t-.02,z1),(a,y1+t-.02,z1),(a,y0+t-.02,z0),(b,y0+t-.02,z0),tuple(c*.45),13)
def vshop(k):
    r=np.random.default_rng(80+k);m=M()
    if k in(0,3):pad(m,[4.4,0,0,5.6][k],4.6,.3);m.add(tinshop(0 if k==0 else 3));return m
    if k==1:   # the stand of the photograph: open, posts and rails of wood, a big worn tin roof, blue and red cloth under its eaves
        pad(m,4.4,3.4,-.1);PST=(.50,.42,.32)
        for x in(-1.8,0,1.8):
            for z,h in((-1.3,2.05),(1.25,2.0)):m.box((x,h/2-.3,z),(.11,h+.6,.11),PST,5)
        for y in(.42,1.12):m.box((0,y,1.27),(3.75,.13,.05),(.56,.48,.38),5)
        corr(m,-2.2,2.2,-1.75,0,2.0,2.75,[(.80,.76,.62),(.76,.72,.60),(.70,.62,.48)],r);corr(m,-2.2,2.2,0,1.85,2.75,1.98,[(.82,.78,.64),(.78,.73,.60),(.70,.60,.46)],r)
        for x0,x1,c in((-1.85,-.35,'bl'),(-.4,1.0,'or'),(.9,1.85,'bl')):q=[(x0,1.98,1.45),(x1,1.98,1.45),(x1,1.98-r.uniform(.12,.42),1.52),(x0,1.98-r.uniform(.12,.42),1.52)];m.quad(q[3],q[2],q[1],q[0],TP[c],1);m.quad(*[(a,b,z-.01) for a,b,z in q],tuple(v*.6 for v in TP[c]),1)
        m.box((.2,1.0,-1.32),(3.3,1.9,.04),(.46,.40,.32),13);m.box((0,.45,-.75),(2.6,.07,.5),WD,5);m.box((-1.0,.2,-.75),(.1,.5,.4),WD,5);m.box((1.0,.2,-.75),(.1,.5,.4),WD,5)
        m.box((1.2,2.52,.75),(.95,.04,.62),(.10,.14,.26),2,R=Rm(.40,0,0));return m
    # a tin box painted blue and white, on short legs, its front let down on stays
    pad(m,3.4,3.0);m.box((0,1.25,-.2),(2.8,2.1,2.0),(.78,.80,.80),13)
    for y,h in((.52,.55),(1.98,.52)):m.box((0,y,-.2),(2.84,h,2.04),(.16,.38,.66),13)
    m.box((0,1.35,.82),(2.1,.95,.04),(.10,.09,.09),1);m.box((0,.90,1.0),(2.2,.06,.5),WD,5);goods(m,-1.0,1.0,.93,.80,1.2,r,'jar');corr(m,-1.65,1.65,-1.45,1.75,2.42,2.52,[(.62,.60,.56),(.52,.40,.30)],r);m.box((-1.1,.18,1.35),(1.5,.08,.34),WD,5);[m.box((x,.02,1.35),(.07,.4,.3),WD,5) for x in(-1.7,-.5)];return m
def khoa():   # broken red brick laid on the earth
    r=np.random.default_rng(5);m=M();n=16;P=[]
    for i in range(n):a=TAU*i/n;R=r.uniform(.82,1.12);P.append((1.85*R*math.sin(a),1.35*R*math.cos(a)))
    for i in range(n):
        a,b=P[i],P[(i+1)%n];c=(.66*r.uniform(.9,1.08),.30,.22);A=(a[0]*.6,.075,a[1]*.6);B=(b[0]*.6,.075,b[1]*.6);m.raw([(0,.085,0),A,B],(0,1,0),0,c,7);m.quad(A,(a[0],-.03,a[1]),(b[0],-.03,b[1]),B,c,7)
    for i in range(46):a,q=r.uniform(0,TAU),r.uniform(0,.98)**.5;s=r.uniform(.05,.11);m.box((1.8*q*math.sin(a),.07*(1.1-q),1.3*q*math.cos(a)),(s,s*.8,s*1.2),(.70*r.uniform(.8,1.15),.30*r.uniform(.8,1.2),.22),1,R=Rm(r.uniform(0,2),r.uniform(0,3),0))
    return m
def blamp():   # a lamp of the bridges: a slim grey mast that bends over the road
    m=M();c=(.62,.64,.66);m.box((0,.10,0),(.34,.22,.34),(.55,.54,.51),1);m.tube((0,.1,0),(0,6.2,0),.085,c,3,0,8,.065);P=[(0,6.2,0)]
    for t in np.linspace(.18,1,6):a=t*1.35;P.append((0,6.2+1.75*math.sin(a),2.1*(1-math.cos(a))))
    for a,b in zip(P[:-1],P[1:]):m.tube(a,b,.055,c,3,0,6)
    x,y,z=P[-1];m.box((0,y-.02,z+.28),(.24,.11,.66),(.42,.44,.46),3);m.box((0,y-.09,z+.30),(.18,.03,.5),(.96,.95,.88),1);return m
def blamps():   # the straight tall lamp of the Payra bridge, its arm a little raised
    m=M();c=(.66,.68,.70);m.box((0,.1,0),(.36,.24,.36),(.58,.57,.54),1);m.tube((0,.1,0),(0,9.,0),.10,c,3,0,8,.06);m.tube((0,8.9,0),(0,9.25,2.0),.045,c,3,0,6);m.box((0,9.27,2.35),(.26,.10,.85),(.34,.36,.38),3);m.box((0,9.205,2.35),(.20,.03,.7),(.96,.95,.88),1);return m
def grail():   # two and a half metres of guard: a post of concrete, one thick beam, red and white
    m=M();W_=(.93,.92,.88);R_=(.82,.13,.10);m.box((-1.12,.30,0),(.20,1.35,.20),W_,1);m.box((-1.12,.90,0),(.215,.17,.215),R_,1)
    for i in range(3):m.box((-.83+i*.833,.70,.13),(.835,.24,.10),R_ if i%2 else W_,1)
    return m
L.update({'zgr':grail,'zblp':blamp,'zbls':blamps,**{'zbam%d'%i:(lambda i=i:bam(i)) for i in(0,1)},**{'zvs%d'%i:(lambda i=i:vshop(i)) for i in range(4)},'zkhoa':khoa,'zmuni':muni,'zterm':terminal,'ztgate':tgate,**{'zb%d'%i:(lambda i=i:bld(i)) for i in range(7)},**{'zrow%d'%i:(lambda i=i:row_(i)) for i in range(3)},'zpress':press,'zmotel':motel,'zlwal':lowall,'zgate':gate,'zfrg':fridge,'zwat':water,'zpole2':pole3,'zvb':lambda:vboard(1.0,3.4,2.2)})
def rjyard():   # the big yard of the filling station: red earth and brick dust, driven smooth in broad tracks; edges run out into the grass
    r=np.random.default_rng(21);m=M();st=1.5;U=np.arange(-25.5,31.6,st);V=np.arange(-17,29.6,st)
    ph=r.uniform(0,TAU,12)
    def nz(x,z):return (math.sin(x*.21+ph[0])*math.sin(z*.26+ph[1])+.6*math.sin(x*.47+z*.31+ph[2])+.4*math.sin(x*.9-z*.7+ph[3]))/2
    B0=np.array((.56,.41,.32));B1=np.array((.66,.52,.41));B2=np.array((.46,.32,.25));GRY=np.array((.66,.60,.52));GN=np.array((.36,.40,.20))
    TR=[[(-24,30),(-19,24),(-15,13),(-8,8),(8,8),(14,13),(17,22),(24,30)],[(-19,30),(-16,20),(-12,16.4),(6,16.6),(12,19),(18,30)],[(-18,14),(-8,.2),(8,.4),(20,8),(22,20)],[(-15,28),(-17,10),(-21,2)]]
    def dl(x,z):
        b=9.
        for L_ in TR:
            for (x0,z0),(x1,z1) in zip(L_[:-1],L_[1:]):
                d=np.array((x1-x0,z1-z0));t=np.clip(((x-x0)*d[0]+(z-z0)*d[1])/(d@d),0,1);b=min(b,math.hypot(x-x0-t*d[0],z-z0-t*d[1]))
        return b
    def col(x,z):
        n=nz(x,z);c=B0*(1-max(0,n))+B1*max(0,n) if n>0 else B0*(1+n*.8)+B2*(-n*.8);d=dl(x,z);t=math.exp(-((d-.85)/.45)**2);c=c*(1-.42*t)+GRY*.42*t;c=c*(1+.05*math.sin(x*3.1+z*2.3))
        e=min(x+25.5,31-x,z+17,29.6-z)+1.2*nz(x*1.7,z*1.7);g=np.clip(1-(e-.3)/2.4,0,1)
        if z>25 and -6.5<x<6.5:g=max(g,np.clip((z-25)/.9,0,1)*np.clip(1-(abs(x)-5.6)/.9,0,1))
        return c*(1-g*.75)+GN*g*.75
    for u in U[:-1]:
        for v in V[:-1]:m.quad((u,0,v+st),(u+st,0,v+st),(u+st,0,v),(u,0,v),(1,1,1),1)
    f=m.arr
    def arr():
        a=f()
        for i in range(len(a)):a[i,8:11]=col(a[i,0],a[i,2])
        return a
    m.arr=arr;return m
def rjextra():   # what else belongs to the station: bright discs of light under the roofs, the red-roofed gateway beside the office, bare columns and beams on top, tank, clock, planters, steps, cans in the window
    m=M();CO=(.70,.67,.62);RF=(.70,.27,.22);WH=(.93,.93,.90);HC=6.3
    def disc(x,y,z,r,c,k=15,n=12,up=-1):
        A=np.linspace(0,TAU,n+1);m.raw([q for a,b in zip(A[:-1],A[1:]) for q in((x,y,z),(x+r*math.cos(a),y,z+r*math.sin(a)),(x+r*math.cos(b),y,z+r*math.sin(b)))],(0,up,0),0,c,k)
    for z in(1.4,4.4,8.,11.6,13.9):
        for x in(-3,0,3):disc(x,HC-.05,z,.24,(1,.98,.92));m.tube((x,HC,z),(x,HC-.045,z),.27,(.86,.86,.84),1,0,12)
    for z in(3.,8.,12.6):   # white tubes along the ceiling
        for s in(-1,1):m.box((s*4.9,HC-.07,z),(.10,.06,1.5),(1,1,.97),15)
    # upstairs nothing is finished: columns, beams, iron ends
    for x in(-6.6,-2.2,2.2):
        for z in(-4.4,-8.4,-12.4):m.box((x,9.55,z),(.34,2.9,.34),CO,1);[m.tube((x+a,11.0,z+b),(x+a*1.3,11.7,z+b*1.2),.014,(.42,.26,.18),1,0,4) for a in(-.1,.1) for b in(-.1,.1)]
    for z in(-4.4,-8.4,-12.4):m.box((-2.2,10.9,z),(9.2,.32,.30),CO,1)
    for x in(-6.6,-2.2,2.2):m.box((x,10.9,-8.4),(.30,.32,8.3),CO,1)
    m.box((-4.4,8.45,-12.4),(4.1,.7,.16),(.74,.40,.30),7);m.box((-6.6,8.45,-10.4),(.16,.7,3.7),(.74,.40,.30),7)
    # face of the office: clock, cans in the window, steps, planters
    m.tube((8.,5.15,-3.36),(8.,5.15,-3.24),.34,(.10,.12,.16),1,0,18,cap=True);disc_=np.linspace(0,TAU,19)
    m.raw([q for a,b in zip(disc_[:-1],disc_[1:]) for q in((8.,5.15,-3.22),(8.+.29*math.cos(a),5.15+.29*math.sin(a),-3.22),(8.+.29*math.cos(b),5.15+.29*math.sin(b),-3.22))],(0,0,1),0,WH,1)
    m.box((8.,5.24,-3.21),(.03,.20,.01),DK,1);m.box((8.07,5.15,-3.21),(.15,.03,.01),DK,1)
    for i in range(9):
        x=1.3+i*.42;c=[(.12,.36,.66),(.80,.16,.14),(.90,.66,.12),(.12,.48,.30)][i%4]
        for y in(1.32,1.98):m.box((x,y+.17,-3.2),(.26,.34,.16),c,3);m.box((x,y+.37,-3.2),(.10,.06,.08),WH,1)
    for y in(1.30,1.96,2.62):m.box((3.0,y,-3.2),(4.1,.04,.26),(.80,.80,.78),1)
    for i in range(2):m.box((-6.,.14-.14*i+.07,-3.05+.32*i),(2.6,.28-.0*i,.4),(.70,.68,.62),1)
    m.box((-6.,1.55,-3.33),(1.5,2.5,.06),(.34,.22,.16),5);m.box((-6.,1.55,-3.29),(.04,2.5,.03),(.75,.60,.40),1)
    for x in(-3.6,3.8):
        m.box((x,.25,-2.2),(1.2,.5,.5),WH,1);m.add(K.shrub(int(x*3)%7+1,8),x,.42,-2.2,0,.55)
    # grass strip of the front: a low kerb round it
    for x,z,w,d in((0,28.4,12.,.18),(0,25.4,12.,.18),(-6.,26.9,.18,3.1),(6.,26.9,.18,3.1)):m.box((x,.10,z),(w,.22,d),(.86,.85,.80),1)
    return m
def rjgate():
    m=M();RF=(.70,.27,.22);WH=(.93,.93,.90)
    # gateway between the white house and the office
    for x in(-2.15,2.15):m.box((x,1.7,0),(.42,3.4,.42),WH,1);m.box((x,.45,0),(.50,.9,.50),(.62,.30,.24),7)
    m.box((0,3.25,0),(4.7,.5,.34),WH,1)
    for s in(-1,1):m.quad(*[(-2.75,3.5,s*1.1),(2.65,3.5,s*1.1),(2.65,4.5,0),(-2.75,4.5,0)][::s],RF,13)
    for x in(-2.55,2.45):m.raw([(x,3.5,1.),(x,3.5,-1.),(x,4.4,0)],(1 if x>0 else -1,0,0),0,WH,1)
    for x in np.arange(-1.8,1.9,.24):m.tube((x,.1,0),(x,2.5,0),.022,(.20,.36,.30),3,0,5)
    for y in(.3,1.3,2.4):m.box((0,y,0),(3.9,.06,.05),(.20,.36,.30),3)
    return m
def rjrope():   # two old drums with a rope between them
    m=M();WH=(.93,.93,.90)
    for i,x in enumerate((-1.3,1.3)):
        c=(.74,.12,.10) if i%2 else (.12,.12,.13);m.tube((x,0,0),(x,.88,0),.29,c,3,0,14,cap=True)
        for y in(.30,.60):m.tube((x,y-.02,0),(x,y+.02,0),.305,c,3,0,14)
        m.tube((x,.88,0),(x,1.3,0),.03,WH,1,0,6)
    P=[(-1.3+2.6*t,1.25-1.2*t*(1-t),0) for t in np.linspace(0,1,9)]
    for i in range(8):m.tube(P[i],P[i+1],.02,(.86,.20,.16) if i%2 else WH,1,0,5)
    return m
def rjweed():   # duckweed, thick on the pond, open in a few places
    r=np.random.default_rng(9);m=M();st=.8
    for i in np.arange(-6.8,6.8,st):
        for j in np.arange(-10.4,10.4,st):
            d=((i/6.9)**4+(j/10.6)**4)**.25;n=math.sin(i*.6+1)*math.sin(j*.45)+.5*math.sin(i*1.4-j*1.1)
            if d>.97 or n>.72:continue
            q=[(i+a*st*.56+r.uniform(-.12,.12),0,j+b*st*.56+r.uniform(-.12,.12)) for a,b in((-1,1),(1,1),(1,-1),(-1,-1))];g=r.uniform(.88,1.12);m.quad(*q,(.42*g,.58*g,.16*g),1)
    return m
L.update({'zrjg':rjgate,'zrjd':rjrope,'zrjw':rjweed,'zrjy':rjyard,'zrjx':rjextra})
def cubes(k):   # cubes of concrete thrown down at the foot of the dyke, half sunk in the sand
    r=np.random.default_rng(60+k);m=M()
    for i in range(9+k):
        s=r.uniform(.42,.56);c=np.array((.60,.59,.55))*r.uniform(.78,1.08);y=r.uniform(-.12,.20) if i<7 else r.uniform(.42,.6);c=c*(1,1.03,.92) if y<0 else c
        m.box((r.uniform(-2.9,2.9),y,r.uniform(-.9,1.1)),(s,s,s),tuple(c),1,R=Rm(r.uniform(-.25,.25),r.uniform(0,3),r.uniform(-.25,.25)))
    return m
L.update({'zcbk%d'%i:(lambda i=i:cubes(i)) for i in range(3)})
def amb_():   # the ambulance of Moon with its new inside; its tail door stays as it was
    import moon;L['ambu']=lambda:type('A',(),{'arr':lambda s,q=moon.ambu()[0]:q})();L['ambu'].lo=lambda:moon.ambu(1)
    import rescue
    for n in('strch','cotw','shet'):L[n]=lambda n=n:type('A',(),{'arr':lambda s:getattr(rescue,n)()})()
amb_()
def clus():   # the housing of the instruments: a black hood, a rim, the lit panel (its picture is drawn by the game). It looks to -z; his left is +x
    m=M();T=np.linspace(0,TAU,49);W,H=.186,.0775;sg=lambda v,e:np.sign(v)*abs(v)**e
    def P(o,z,a):c,s=math.cos(a),math.sin(a);return(sg(c,.34)*(W+o),sg(s,.34)*(H+o),z)
    for a,b in zip(T[:-1],T[1:]):   # the panel: a fan, u runs from his left to his right
        p,q=P(0,-.004,a),P(0,-.004,b);uv=lambda v:(.5-v[0]/(2*W),.5-v[1]/(2*H));m.raw([(0,0,-.004),p,q],(0,0,-1),[(.5,.5),uv(p),uv(q)],(1,1,1),17)
    q=M();q.loft([[P(o,z,a) for a in T] for o,z in((-.002,-.003),(.001,-.012),(.004,-.016))],(.42,.43,.45),3,0,False);m.a.append(K.smooth(q.arr(),50))
    q=M();q.loft([[P(o,z,a) for a in T] for o,z in((.004,-.016),(.010,-.019),(.017,-.014),(.020,.0),(.018,.030),(.006,.060))],(.045,.045,.050),1,0,False);m.a.append(K.smooth(q.arr(),50));m.box((0,-.004,.045),(.34,.13,.02),(.045,.045,.05),1)
    A=np.linspace(.16,math.pi-.16,25)   # the hood against the sun
    def V(o,z,a):k=math.sin(a)**.55;return P(o,-.012-(z*k),a)
    for o,s in((.021,1),(.012,-1)):
        q=M();q.loft([[V(o,z,a) for a in A] for z in(-.05,0,.012,.022)],(.055,.055,.060) if s>0 else (.025,.025,.028),1,0,False);b=K.smooth(q.arr(),60);d=b[:,1]*b[:,4]+b[:,0]*b[:,3];b[(d*s)<0,3:6]*=-1;m.a.append(b)
    q=M();q.loft([[V(o,.022+(.002 if o in(.016,) else 0),a) for a in A] for o in(.021,.016,.012)],(.075,.075,.08),1,0,False);m.a.append(q.arr())
    return m
L['clus']=clus
def low(a,mn):q=a[:,:3].reshape(-1,3,3);e=np.stack([np.linalg.norm(q[:,i]-q[:,(i+1)%3],axis=1) for i in range(3)],1);ar=.5*np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);return a[np.repeat(ar>mn,3)]
if __name__=='__main__':
    src=open('coach_export.py').read();exec(src[src.index("OUT="):src.index('E={};D={}')].replace('uv[w]=0','uv[~np.isin(a[:,11],(47,5,33,13,17))]=0'))
    F='/home/claude/kuakata-game/kuakata/shop.json';B='/home/claude/kk/shop_base.json'
    if not os.path.exists(B):open(B,'w').write(open(F).read())
    S=json.load(open(B))
    def rows(s,w):a=np.frombuffer(base64.b64decode(s),np.uint8);n=len(a)//w;return a.reshape(w,n).T.copy()
    V=[rows(S['v'],20)];di=np.frombuffer(rows(S['i'],2).tobytes(),np.int16);I=[(np.cumsum(di.astype('i8'))&65535).astype('u2')];vo=len(V[0]);io=len(I[0]);MM=S['mesh'];tot=0;BX={}
    for n,f in L.items():
        a=f().arr();lods=[a]
        if n.startswith(('zs','zt','zc','zu','zw','zb')) and n not in('ztower','zterm','zbarr'):q=a[:,8:11];g=q.mean(1,keepdims=True);a[:,8:11]=q*.76+g*.24*np.array([1.12,1.,.82])   # dusty: sun and sand have been at every colour
        if n=='ambu':lods.append(L['ambu'].lo())
        elif n[:4]=='zbam':lods.append(bamfar().arr())
        elif n=='ztower':lods.append(tower(1).arr())
        elif n[:2]=='zb' and n[2:].isdigit() or n[:4]=='zrow' or n in('zmotel','zmuni','zterm'):lods.append(low(a,.10))
        elif n[:4]=='ztin' or n[:3]=='zvs' or n[:2]=='zs' and n[2:].isdigit():lods.append(low(a,.03))
        r=[]
        for q in lods:p=pack(q);r.append([vo,p['n'],io,len(p['i']),round(p['s'],6)]);V.append(p['v']);I.append(p['i']);vo+=p['n'];io+=len(p['i']);tot+=len(p['i'])//3
        MM[n]=dict(l=r,d=[70 if n=='ztower' else 45 if n=='ambu' else 22 if n[:4]=='zbam' else 45 if n[:2]=='zb' or n in('zmotel','zmuni','zterm') else 34] if len(r)>1 else [],r=round(float(np.linalg.norm(a[:,:3],axis=1).max()),3),h=round(float(a[:,1].max()),2));q=a[(a[:,1]>.15)&(a[:,1]<1.6)] if len(a[(a[:,1]>.15)&(a[:,1]<1.6)]) else a;BX[n]=[round(float(v),2) for v in(q[:,0].min(),q[:,0].max(),q[:,2].min(),q[:,2].max())]
    VV=np.concatenate(V);II=np.concatenate(I);d=np.diff(II.astype('i4'),prepend=0).astype('i2').view('u1').reshape(-1,2);pl=lambda a:np.ascontiguousarray(a.T)
    json.dump(dict(mesh=MM,v=b64(pl(VV)),i=b64(pl(d))),open(F,'w'),separators=(',',':'));print('new tris',tot,'verts',vo,os.path.getsize(F)/1e6);json.dump(BX,open('/tmp/w/o/zbox.json','w'));print(BX)

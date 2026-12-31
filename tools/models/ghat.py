# the old road north of the welcome gate, the real Alipur-Mohipur bridge, tin-roofed settlements on both banks and the trawlers. after the owner's photographs
import math,numpy as np,kit as K,signs
from kit import M,Rm
from PIL import Image,ImageDraw
import world as W
from terra import ter,hgt,deck
R=np.random.default_rng(77);pi=math.pi;TAU=2*pi
WD=(.34,.27,.21);WD2=(.46,.36,.27);BAM=(.74,.62,.40);DK=(.09,.09,.10);WH=(.95,.95,.92);RED=(.84,.12,.12);CC=(.72,.71,.67)
SH=[('মায়ের দোয়া মৎস্য আড়ত',(20,70,150)),('বরফ কল',(16,120,150)),('চা ও নাস্তা',(170,40,30)),('জাল ও সুতার দোকান',(20,110,60)),('মুদি দোকান',(190,110,20)),('ইঞ্জিন মেরামত',(60,60,72))]
def pics(put):
    for i,(t,c) in enumerate(SH):im=Image.new('RGB',(330,64),c);d=ImageDraw.Draw(im);d.rectangle([3,3,326,60],outline=(240,230,190),width=2);signs.text(d,(165,34),t,46,(255,255,255),304,1);put(f'ts{i}',im)
def roof(m,w,d,y,h,ov=.5,sl=2,patch=()):   # corrugated tin, ridge along x
    for s in(-1,1):
        a=np.array([-w/2-ov,y-ov*h/(d/2),s*(d/2+ov)]);b=np.array([w/2+ov,a[1],a[2]]);c=np.array([w/2+ov,y+h,0]);e=np.array([-w/2-ov,y+h,0])
        if s<0:a,b,c,e=b,a,e,c
        m.quad(a,b,c,e,(1,1,1),13,sl);m.quad(b,a,e,c,(.45,.42,.40),13)
        for u,v,g in patch:   # sheets of another age
            o=np.array([0,.03,0]);p=lambda i,j:a+(b-a)*i+(e-a)*j+o;m.quad(p(u,0),p(u+g,0),p(u+g,v),p(u,v),(.62,.36,.24),13)
    for x in(-w/2,w/2):q=[(x,y,-d/2),(x,y,d/2),(x,y+h,0)];m.raw(q[::-1] if x>0 else q,(np.sign(x),0,0),[(0,0),(d,0),(d/2,h)],(.82,.82,.82),13,1);m.raw(q if x>0 else q[::-1],(-np.sign(x),0,0),0,(.5,.5,.5),13)
def home(k,st=False):   # tin house; st: on stilts over the bank
    r=np.random.default_rng(k+50);w=[7.2,8.4,6.4,7.8][k%4];d=[6.2,6.8,5.8,6.4][k%4];H=[2.6,2.8,2.5,5.0][k%4];m=M();m.box((0,H/2+.1,0),(w,H,d),(1,1,1),13,1,faces='xXzZ');m.box((0,.07,.5),(w+.4,.14,d+1.2),(.60,.52,.44) if not st else WD2,7 if not st else 5)
    roof(m,w,d,H+.1,1.35+.15*(k%3),.55,2,[(.15,.6,.14),(.62,.95,.12)] if k%2 else [(.4,.5,.2)])
    for f in range(1+(H>4)):
        y=f*2.45;m.box((-.6,y+1.12,d/2+.03),(.95,2.0,.06),[(.20,.34,.52),(.42,.26,.16),(.16,.40,.30)][k%3],5);m.box((1.7,y+1.55,d/2+.03),(.95,.85,.05),(.20,.16,.13),5);m.box((1.7,y+1.55,d/2+.06),(.06,.85,.03),WD2,5);m.box((0,y+1.5,-d/2-.03),(1.0,.85,.05),(.20,.16,.13),5)
        for s in(-1,1):m.box((s*(w/2+.03),y+1.55,.4),(.05,.8,.9),(.22,.17,.13),5)
    if H>4:   # upper gallery
        m.box((0,2.5,d/2+.75),(w,.12,1.5),WD2,5);m.quad((-w/2,2.44,d/2+1.5),(-w/2,2.44,d/2),(w/2,2.44,d/2),(w/2,2.44,d/2+1.5),WD,5)
        for x in np.linspace(-w/2+.1,w/2-.1,5):m.tube((x,0,d/2+1.45),(x,4.9,d/2+1.45),.06,WD2,5,0,5)
        for y in(3.0,3.4):m.tube((-w/2,y,d/2+1.45),(w/2,y,d/2+1.45),.03,(.22,.42,.62),5,0,4)
        m.quad((-w/2-.3,4.75,d/2+1.8),(w/2+.3,4.75,d/2+1.8),(w/2+.3,5.15,d/2),(-w/2-.3,5.15,d/2),(1,1,1),13,2)
    else:   # lean-to
        m.quad((-w/2-.2,2.1,d/2+1.6),(w/2+.2,2.1,d/2+1.6),(w/2+.2,2.55,d/2),(-w/2-.2,2.55,d/2),(.92,.86,.80),13,2);m.quad((w/2+.2,2.09,d/2+1.6),(-w/2-.2,2.09,d/2+1.6),(-w/2-.2,2.54,d/2),(w/2+.2,2.54,d/2),(.4,.38,.36),13)
        for x in(-w/2,0,w/2):m.tube((x,0,d/2+1.5),(x,2.15,d/2+1.5),.05,BAM,5,0,5)
    if st:
        for x in np.linspace(-w/2+.2,w/2-.2,5):
            for z in(d/2+.6,d/2-1.6,0):m.tube((x+r.normal()*.05,-5.2,z),(x,.05,z),.08,WD,5,0,5)
        for y in(-1.0,-2.2):m.tube((-w/2,y,d/2+.6),(w/2,y-.3,d/2+.6),.04,WD2,5,0,4)
    if k==1:m.quad((-w*.4,H+.55,d/2+.1),(w*.1,H+.55,d/2+.1),(w*.1,H+1.25,d*.12),(-w*.4,H+1.25,d*.12),(.10,.28,.72),1)   # plastic sheet
    if k==2:m.tube((w*.3,H+.6,0),(w*.3,H+3.4,0),.025,BAM,5,0,4);m.box((w*.3,H+3.2,0),(.9,.03,.03),(.8,.8,.82),3)
    return m
def shop(k):   # open-fronted tin shop with its own board
    r=np.random.default_rng(k+9);w,d,H=5.4,5.,2.9;m=M();c=[(.30,.46,.62),(.58,.64,.66),(.62,.40,.28),(.36,.52,.42)][k%4]
    m.box((0,.10,.3),(w+.2,.2,d+.8),(.62,.58,.52),7);m.box((0,H/2,-d/2),(w,H,.08),(1,1,1),13,1);[m.box((s*w/2,H/2,0),(.08,H,d),(1,1,1),13,1) for s in(-1,1)];roof(m,w,d,H,1.2,.6,2,[(.3,.8,.16)])
    m.quad((-w/2-.3,2.35,d/2+1.7),(w/2+.3,2.35,d/2+1.7),(w/2+.3,2.85,d/2),(-w/2-.3,2.85,d/2),(1,1,1),13,2);m.quad((w/2+.3,2.34,d/2+1.7),(-w/2-.3,2.34,d/2+1.7),(-w/2-.3,2.84,d/2),(w/2+.3,2.84,d/2),(.42,.40,.38),13)
    for x in(-w/2,w/2):m.tube((x,0,d/2+1.6),(x,2.4,d/2+1.6),.05,BAM,5,0,5)
    m.box((0,3.12,d/2+.72),(3.5,.70,.05),WH,1);K.sign(m,f'@ts{k}',(0,3.12,d/2+.75),3.4,.64,0,mat=24);m.box((-.5,.62,d/2-.5),(w-1.4,.84,.7),WD2,5)
    for y in(1.2,1.7,2.2):
        m.box((0,y,-d/2+.3),(w-.4,.05,.5),WD2,5)
        for i in range(9):m.box((-w/2+.5+i*.55,y+.18,-d/2+.3),(.36,.30,.3),[(.85,.2,.15),(.95,.75,.15),(.15,.45,.70),(.15,.55,.30),(.9,.9,.88)][r.integers(5)],1)
    if k==3:
        for i in range(4):m.ball((-1.8+i*1.0,1.28,d/2-.5),.30,[(.10,.45,.42),(.75,.35,.42),(.16,.32,.62),(.80,.76,.60)][i],1,0,7,.24)
    elif k==5:
        for i in range(3):m.tube((1.4+i*.5,.0,d/2+.8),(1.4+i*.5,.85,d/2+.8),.24,[(.2,.24,.3),(.55,.3,.2),(.12,.3,.55)][i],3,0,9,cap=True)
    elif k==2:
        m.box((-1.0,.48,d/2+1.1),(2.2,.07,.35),WD2,5);[m.box((x,.23,d/2+1.1),(.07,.46,.3),WD2,5) for x in(-1.9,-.1)];m.lathe([(.16,0),(.18,.28),(.05,.36)],(.72,.73,.74),16,0,9,(.6,1.04,d/2-.5))
    else:
        for i in range(5):m.ball((r.uniform(-2,2),.30,d/2+.75+r.uniform(-.1,.2)),.30,[(.90,.88,.80),(.80,.72,.54)][i%2],1,0,7,.24)
    return m
def trawl(k,l=0):   # wooden deep-sea trawler, bow = +z, waterline y=0
    r=np.random.default_rng(k+5);m=M();n=[13,8,5][l];P=[];L=7.4;D=1.05
    for q in range(n):
        t=q/(n-1)*2-1;w=2.15*(1-abs(t)**(2.6 if t<0 else 2.0))**.8*(1 if t>-.95 else .8)+(.55 if t<-.9 else .04);y=1.55+(2.3*max(0,t)**2.6+1.2*max(0,-t)**3.);z=t*L
        P.append([(-w,y,z),(-w*.94,y-.55,z),(-w*.66,-.1+.9*max(0,t)**4,z),(0,-.9+1.2*abs(t)**3,z),(w*.66,-.1+.9*max(0,t)**4,z),(w*.94,y-.55,z),(w,y,z)])
    P=np.array(P)
    m.loft(P[:,[1,2,3,4,5]],WD,5,0,False)
    for a,b in((0,1),(5,6)):m.loft(P[:,[a,b]],(1,1,1),5,1,False)
    m.loft(P[:,[6,5]]*(.97,1,.99),WD2,5,0,False) if 0 else None
    m.quad(P[0][0],P[0][6],P[0][5],P[0][1],(1,1,1),5,1);m.quad(P[0][1],P[0][5],P[0][4],P[0][2],WD,5)
    m.loft([[(q[0][0]*.94,D+max(0,q[0][1]-2.2)*.8,q[0][2]),(q[6][0]*.94,D+max(0,q[0][1]-2.2)*.8,q[0][2])] for q in P],(.52,.42,.32),5,0,False)
    if l<2:
        for a in range(1,n):
            for i in(0,6):m.tube(P[a-1][i],P[a][i],.09,WD2,5,0,5 if l==0 else 3)
    H=[(0,3.7,L-.1),(0,4.5,L+.55),(0,5.3,L+.8)]   # raked stem
    for a,b,q,w in((H[0],H[1],.17,.13),(H[1],H[2],.13,.06)):m.tube(a,b,q,WD2,5,0,6 if l<2 else 3,w)
    # wheelhouse aft
    m.box((0,D+.95,-4.3),(2.7,1.9,3.2),(1,1,1),5,2);m.box((0,D+1.98,-4.2),(3.3,.12,3.9),(.86,.84,.78),13)
    if l<2:
        for x in(-.75,0,.75):m.box((x,D+1.25,-2.68),(.55,.6,.03),(.10,.13,.15),2)
        for s in(-1,1):
            for z in(-3.6,-4.8):m.box((s*1.36,D+1.25,z),(.03,.6,.7),(.10,.13,.15),2)
    F=[(.06,.06,.07),(.80,.10,.10),(.95,.76,.10),(.08,.10,.12)]
    for i,(x,z,h) in enumerate([(0,-1.6,6.6),(-1.2,-5.8,4.6),(1.2,-5.8,4.9),(.9,3.8,4.2),(-.9,3.4,4.5)][:[5,5,2][l]]):   # masts with flags
        m.tube((x,D,z),(x+r.normal()*.2,D+h,z+r.normal()*.2),.055 if i else .10,BAM if i else WD2,5,0,5 if l==0 else 3);c=F[(i+k)%4];a=r.uniform(0,TAU);dx,dz=math.cos(a),math.sin(a);y=D+h-.05
        for s in(-1,1):q=[(x,y,z),(x+dx*.9,y-.22,z+dz*.9),(x,y-.62,z)];m.raw(q if s>0 else q[::-1],(-dz*s,0,dx*s),0,c,1)
    T=[(-1.6,2.0)]   # frames of bamboo along both sides, an awning in between
    if l<2:
        for s in(-1,1):
            for z in(-2,.2,2.4,4.4):m.tube((s*1.75,D,z),(s*1.65,D+1.9,z),.05,BAM,5,0,4)
            for y in(1.0,1.9):m.tube((s*1.7,D+y,-2.4),(s*1.55,D+y+.1,5.2),.05,BAM,5,0,4)
            m.tube((s*2.3,D+2.1,-5.6),(s*2.0,D+2.5,5.8),.055,BAM,5,0,4)
        for z in(-1,1.5,3.6):m.tube((-1.75,D+1.92,z),(1.75,D+1.92,z),.045,BAM,5,0,4)
    X=np.linspace(-1.7,1.7,5 if l==0 else 3);z0,z1=(-1.9,1.3) if k!=2 else(-1.9,3.8);yy=lambda x:D+2.05+.34*(1-(x/1.7)**2)
    for a,b in zip(X[:-1],X[1:]):m.quad((a,yy(a),z1),(b,yy(b),z1),(b,yy(b),z0),(a,yy(a),z0),(1,1,1) ,1,1);m.quad((b,yy(b)-.02,z1),(a,yy(a)-.02,z1),(a,yy(a)-.02,z0),(b,yy(b)-.02,z0),(.5,.5,.5),1,1)
    N=[(.80,.42,.46),(.20,.52,.46),(.62,.40,.34)][k]   # heap of nets, floats, drums, lifebuoys
    if l==2:m.box((0,D+.4,3.),(2.4,.8,2.4),N,1);return m
    for i in range([14,5][l]):m.ball((r.uniform(-1.1,1.1),D+.25+r.uniform(0,.35),r.uniform(1.8,4.6)),r.uniform(.35,.62) if l==0 else .7,tuple(np.array(N)*r.uniform(.8,1.15)),5,0,7 if l==0 else 5,r.uniform(.22,.36))
    if l==0:
        for i in range(30):m.ball((r.choice([-1,1])*r.uniform(.9,1.6),D+.45+r.uniform(0,.5),r.uniform(1.6,4.8)),.10,(.96,.96,.94) if i%4 else (.95,.45,.12),23,0,5)
        for x,z,c in((-1.3,.6,(.10,.30,.70)),(1.3,.1,(.10,.30,.70)),(1.3,-.7,(.14,.14,.16))):m.tube((x,D,z),(x,D+.9,z),.29,c,1,0,9,cap=True)
        for s,z in((1,-4.2),(-1,-3.4),(1,.8)):
            A=np.linspace(0,TAU,11);x=s*(1.42 if z<-2 else 1.78);[m.tube((x,D+1.5+.30*math.cos(a),z+.30*math.sin(a)),(x,D+1.5+.30*math.cos(b),z+.30*math.sin(b)),.07,(.95,.36,.10) if i%5 else WH,1,0,5) for i,(a,b) in enumerate(zip(A[:-1],A[1:]))]
        for i in range(7):x=-1.6+i*.5;m.quad((x,D+1.9,-.5),(x+.4,D+1.9,-.5),(x+.38,D+1.35,-.5),(x+.02,D+1.35,-.5),[(.8,.2,.2),(.2,.4,.7),(.9,.9,.9),(.2,.5,.3)][i%4],1);m.quad((x+.4,D+1.9,-.51),(x,D+1.9,-.51),(x+.02,D+1.35,-.51),(x+.38,D+1.35,-.51),[(.8,.2,.2),(.2,.4,.7),(.9,.9,.9),(.2,.5,.3)][i%4],1)
        for s in(-1,1):   # old tyres as fenders
            for z in(-2.4,1.6):A=np.linspace(0,TAU,9);[m.tube((s*2.24,.75+.3*math.cos(a),z+.3*math.sin(a)),(s*2.24,.75+.3*math.cos(b),z+.3*math.sin(b)),.08,DK,1,0,5) for a,b in zip(A[:-1],A[1:])]
    return m
def cargo():   # painted cargo boat with a green cabin and an orange and yellow awning
    m=M();n=9;P=[];L=8.4
    for q in range(n):t=q/(n-1)*2-1;w=2.3*(1-max(0,abs(t)-.55)**2*3.6)+.05;y=1.2+1.1*max(0,t)**3+.5*max(0,-t)**3;P.append([(-w,y,t*L),(-w,y-.4,t*L),(-w*.8,-.4,t*L),(w*.8,-.4,t*L),(w,y-.4,t*L),(w,y,t*L)])
    P=np.array(P);m.loft(P[:,[0,1]],(1,1,1),1,1,False);m.loft(P[:,[4,5]],(1,1,1),1,1,False);m.loft(P[:,[1,2,3,4]],(.52,.14,.12),1,0,False);m.quad(P[0][0],P[0][5],P[0][4],P[0][1],(1,1,1),1,1);m.quad(P[0][1],P[0][4],P[0][3],P[0][2],(.5,.14,.12),1);m.loft([[(q[0][0]*.95,.9,q[0][2]),(q[5][0]*.95,.9,q[0][2])] for q in P],(.52,.42,.34),5,0,False)
    m.box((0,1.9,-5.2),(3.4,2.0,3.4),(1,1,1),1,2);m.box((0,2.95,-5.2),(3.9,.12,4.0),WH,1)
    for x in(-1.1,0,1.1):m.box((x,2.2,-3.48),(.7,.7,.03),(.1,.13,.15),2)
    X=np.linspace(-2.1,2.1,7)
    for i,(a,b) in enumerate(zip(X[:-1],X[1:])):f=lambda x:2.7+.6*(1-(x/2.1)**2);c=(.96,.46,.10) if i%4<2 else(.96,.78,.14);m.quad((a,f(a),4.6),(b,f(b),4.6),(b,f(b),-3.2),(a,f(a),-3.2),c,1);m.quad((b,f(b)-.02,4.6),(a,f(a)-.02,4.6),(a,f(a)-.02,-3.2),(b,f(b)-.02,-3.2),tuple(v*.55 for v in c),1)
    for s in(-1,1):
        for z in(-3,-.4,2.2,4.5):m.tube((s*2.1,.9,z),(s*2.05,2.7,z),.05,WH,3,0,5)
        m.tube((s*2.1,1.8,-3),(s*2.1,1.8,4.5),.035,(.2,.5,.4),3,0,4)
    for i in range(8):m.ball((-1.2+(i%4)*.8,1.15+.35*(i//4),1+.7*(i%3)),.42,(.93,.92,.86),1,0,7,.26)
    return m
def dinghy():
    m=M();P=[]
    for t in np.linspace(-1,1,9):w=.62*(1-abs(t)**2.4)+.04;y=.30+.55*abs(t)**2.4;P.append([(-w,y,t*3.6),(-w*.6,y-.36,t*3.6),(w*.6,y-.36,t*3.6),(w,y,t*3.6)])
    m.loft(P,WD,5,0,False);m.loft([[(q[3][0]*.95,q[3][1],q[3][2]),(q[2][0]*.95,q[2][1]+.05,q[2][2]),(q[1][0]*.95,q[1][1]+.05,q[1][2]),(q[0][0]*.95,q[0][1],q[0][2])] for q in P],WD2,5,0,False)
    for z in(-1.6,0,1.6):m.box((0,.26,z),(1.0,.05,.25),WD2,5)
    return m
def bamboo():   # a raft of bamboo lying fanwise on the mud
    m=M();r=np.random.default_rng(4)
    for i in range(46):a=r.normal()*.16;x=(i%23-11)*.20+r.normal()*.06;y=.10+.16*(i//23)+r.uniform(0,.05);L=r.uniform(3.6,5.2);m.tube((x-math.sin(a)*L,y,-math.cos(a)*L),(x*1.25+math.sin(a)*L,y+.08,math.cos(a)*L),.055,tuple(np.array(BAM)*r.uniform(.7,1.05)),5,0,4)
    return m
def bjet():   # rickety landing stage, from the bank (z=0) out over the water
    m=M();r=np.random.default_rng(6);m.box((0,.05,6.5),(1.7,.10,15.),(.60,.48,.33),5)
    for z in np.arange(0,14.1,2.):
        for s in(-1,1):m.tube((s*.8+r.normal()*.05,-6,z),(s*.8,.0+(1.0 if s>0 else .2),z),.07,WD2,5,0,5)
    m.tube((.8,.95,0),(.8,.95,14),.035,BAM,5,0,4);return m
def tarp(k):   # plastic sheet over poles with sacks beneath
    m=M();c=[(.92,.93,.92),(.12,.30,.72),(.95,.45,.12)][k];h=[(-2.4,2.3,-1.8),(2.4,2.5,-1.8),(2.4,2.0,1.8),(-2.4,1.8,1.8)]
    for x,y,z in h:m.tube((x,0,z),(x,y,z),.045,BAM,5,0,5)
    o=(0,2.35,0)
    for i in range(4):a,b=h[i],h[(i+1)%4];m.raw([o,b,a],(0,1,0),0,c,1);m.raw([(0,2.33,0),a,b],(0,-1,0),0,tuple(v*.6 for v in c),1)
    for i in range(10):m.ball((-1.5+(i%5)*.75,.28+.40*(i//5),-.6),.42,(.93,.92,.86),1,0,7,.26)
    return m
def tal(k,l=0):   # palmyra palm
    r=np.random.default_rng(k);H=[9.5,7.5][k];m=M();q=[8,5,4][l];m.tube((0,0,0),(.1,H*.5,0),.34,(.62,.57,.52),10,0,q,.24);m.tube((.1,H*.5,0),(.25,H,0),.24,(.62,.57,.52),10,0,q,.24);top=np.array([.25,H+.25,0]);n=[34,26,14][l];s=[9,5,3][l]
    for i in range(n):
        a=i*2.39996;el=1.35-2.15*(i/n)+r.normal()*.1;d=np.array([math.cos(a)*math.cos(el),math.sin(el),math.sin(a)*math.cos(el)]);p=top+d*1.35;u=np.cross(d,(0,1,.01));u/=np.linalg.norm(u);v=np.cross(u,d);g=[(.44,.62,.30),(.52,.70,.34),(.40,.56,.28),(.74,.64,.36)][3 if i>n*.88 else i%3]
        if l==0:m.tube(top,p,.03,(.42,.46,.22),1,0,3)
        A=np.linspace(-1.9,1.9,s+1);c=(A[1:]+A[:-1])/2;Lf=1.25*(1+.25*(l==2))
        for b0,b1,bc in zip(A[:-1],A[1:],c):e=lambda b,R_:p+(d*math.cos(b)+u*math.sin(b))*R_-np.array([0,.10*R_*R_,0]);q_=[p,e(b0,Lf*.80),e(bc,Lf*1.12),p,e(bc,Lf*1.12),e(b1,Lf*.80)];w=1 if v[1]>0 else -1;m.raw(q_ if w<0 else q_[::-1],v*w,0,g,1);m.raw(q_[::-1] if w<0 else q_,v*w,0,tuple(x*.8 for x in g),1)
    if l==0:
        for i in range(8):a=i*.8;m.ball(top+(.42*math.cos(a),-.35,.42*math.sin(a)),.15,(.16,.11,.13),1,0,6)
    return m
BZ0,BZ1=-1930,-1690;BW=5.4
def bridge():
    m=M();Z=np.arange(BZ0,BZ1+1,6.);y=lambda z:float(deck(0,z));G=1.25
    for a,b in zip(Z[:-1],Z[1:]):
        ya,yb=y(a),y(b)
        for p,q in((-BW,-3.9),(-3.9,0),(0,3.9),(3.9,BW)):m.quad((p,yb,b),(q,yb,b),(q,ya,a),(p,ya,a),(1,1,1),0)
        for s in(-1,1):
            f=lambda x,z,h:(s*x,(ya if z==a else yb)+h,z);o=lambda *q:m.quad(*(q if s>0 else q[::-1]),CC,1)
            o(f(BW,b,-.42),f(BW,a,-.42),f(BW,a,.22),f(BW,b,.22));o(f(BW-.30,a,.22),f(BW-.30,b,.22),f(BW,b,.22),f(BW,a,.22)) if s<0 else o(f(BW-.30,b,.22),f(BW,b,.22),f(BW,a,.22),f(BW-.30,a,.22));m.quad(*((f(BW-.30,a,0),f(BW-.30,b,0),f(BW-.30,b,.22),f(BW-.30,a,.22)) if s>0 else (f(BW-.30,b,0),f(BW-.30,a,0),f(BW-.30,a,.22),f(BW-.30,b,.22))),CC,1)   # edge beam
            o(f(BW-.55,b,-G-.30),f(BW-.55,a,-G-.30),f(BW-.55,a,-.42),f(BW-.55,b,-.42));m.quad(*((f(BW,a,-.42),f(BW,b,-.42),f(BW-.55,b,-.42),f(BW-.55,a,-.42)) if s<0 else (f(BW,b,-.42),f(BW,a,-.42),f(BW-.55,a,-.42),f(BW-.55,b,-.42))),(.45,.44,.42),1)   # girder
            for h in(.45,.68,.91):m.tube(f(BW-.15,a,h),f(BW-.15,b,h),.055,(.96,.95,.93),1,0,5)
            for t in(0,2,4):z=a+t;m.box((s*(BW-.15),y(z)+.62,z),(.24,.98,.24),RED,1)
            m.box((s*(BW-.52),(ya+yb)/2-.85,a+3),(.10,1.0,.22),(.62,.61,.57),1)
        m.quad((-BW+.55,ya-G-.3,a),(BW-.55,ya-G-.3,a),(BW-.55,yb-G-.3,b),(-BW+.55,yb-G-.3,b),(.50,.49,.46),1)
    for e in(-1,1):   # approach: earth held by walls down to where one can walk beneath
        zz=np.linspace(-1810+e*120,-1810+e*88,9)
        for a,b in zip(zz[:-1],zz[1:]):
            for s in(-1,1):q=[(s*(BW-.05),3.4,a),(s*(BW-.05),3.4,b),(s*(BW-.05),y(b)-.40,b),(s*(BW-.05),y(a)-.40,a)];m.quad(*(q if (s>0)==(b<a) else q[::-1]),(.70,.68,.62),7)
        z=-1810+e*88;q=[(-BW,3.4,z),(BW,3.4,z),(BW,y(z)-.4,z),(-BW,y(z)-.4,z)];m.quad(*(q if e<0 else q[::-1]),(.62,.60,.55),1)
    for z in(-1876,-1849,-1826.5,-1793.5,-1771,-1744):
        t=y(z)-G-.3;m.box((0,t-.45,z),(9.2,.9,1.7),CC,1);m.quad((-4.6,t-.9,z+.85),(-2.9,t-1.5,z+.7),(2.9,t-1.5,z+.7),(4.6,t-.9,z+.85),CC,1);m.quad((4.6,t-.9,z-.85),(2.9,t-1.5,z-.7),(-2.9,t-1.5,z-.7),(-4.6,t-.9,z-.85),CC,1)
        for s in(-1,1):m.tube((s*2.6,-3,z),(s*2.6,t-.6,z),.72,(.74,.73,.69),1,0,14)
        if abs(z+1810)<60:m.box((0,.35,z),(8.4,1.5,3.6),(.64,.62,.58),1);m.box((0,3.6,z),(5.0,.7,.7),CC,1)
    for z in np.arange(-1918,-1695,24.):   # solar lamps, on both sides by turns
        for s in(-1,1):
            zz=z+(8 if s>0 else 0);yy=y(zz);x=s*(BW+.06);m.tube((x,yy-.5,zz),(x,yy+6.2,zz),.075,(.60,.62,.64),3,0,7);m.tube((x,yy+5.7,zz),(x-s*1.5,yy+5.9,zz),.04,(.60,.62,.64),3,0,5);m.box((x-s*1.6,yy+5.9,zz),(.8,.09,.26),(1,.95,.8),15);m.box((x,yy+6.35,zz),(1.7,.06,1.0),(1,1,1),14,0,Rm(0,.35));m.box((x,yy+5.2,zz),(.34,.42,.3),(.55,.56,.56),1)
    a=m.arr();a[:,2]+=1810;return a
def shops(E):   # after pics(): they carry sign boards
    for k in range(12):E.mesh(f'tshop{k}',shop(k).arr())
def meshes(E):
    E.mesh('hbridge',bridge())
    for k in range(4):E.mesh(f'thome{k}',home(k).arr());E.mesh(f'thstl{k}',home(k,True).arr())
    for k in range(3):E.mesh(f'trawl{k}',*[trawl(k,l).arr() for l in(0,1,2)]);E.mesh(f'tarp{k}',tarp(k).arr())
    E.mesh('cargo',cargo().arr());E.mesh('dinghy',dinghy().arr());E.mesh('bamboo',bamboo().arr());E.mesh('bjet',bjet().arr())
    for k in(0,1):E.mesh(f'tal{k}',*[tal(k,l).arr() for l in(0,1,2)])
    E.mesh('epole',K.pole_old().arr());m=M()
    for x in(-1,-.4,.4,1):K.sag(m,(x,8.28,0),(x,8.28,-45),1.1,.016,n=7)
    E.mesh('ewire',m.arr());m=M();m.box((0,.5,0),(.18,1.2,.18),(.66,.64,.60),1);E.mesh('cpost',m.arr())
    m=M();m.box((0,-1.72,6.6),(6.,.16,15.),(.66,.64,.58),7,0,Rm(0,.24));E.mesh('ramp',m.arr())   # landing slope of concrete
    m=M()   # phone mast
    for i in range(12):
        a,b=i*2.6,(i+1)*2.6;w=lambda y:1.5-.036*y
        for sx,sz in((1,1),(1,-1),(-1,-1),(-1,1)):m.tube((sx*w(a),a,sz*w(a)),(sx*w(b),b,sz*w(b)),.06,(.85,.3,.2) if (i//2)%2 else WH,3,0,4);tx,tz=(-sx,sz) if sx*sz>0 else(sx,-sz);m.tube((sx*w(a),a,sz*w(a)),(tx*w(b),b,tz*w(b)),.03,(.7,.7,.7),3,0,3)
    for a in range(3):m.box((.7*math.cos(a*2.1),29.5,.7*math.sin(a*2.1)),(.3,2.2,.3),WH,1)
    E.mesh('gsm',m.arr())
WALL=[(.62,.70,.74),(.56,.60,.62),(.30,.46,.64),(.60,.42,.32),(.72,.74,.72),(.36,.54,.50)]
ROOF=[(.70,.76,.80),(.60,.66,.72),(.58,.34,.25),(.46,.30,.25),(.80,.82,.82),(.42,.54,.70),(.64,.42,.32),(.66,.71,.75)]
CREW=[]
def place(B,add,put,kill,trees):
    C=lambda L,n:[L[i] for i in R.integers(len(L),size=n)]
    gone=('kerb','hedge','lamp1','rain','mango','krish','jhau','palm','sh_','banana','planter','hs','bench','tuft','bin')
    kill(lambda x,z:(np.abs(x)<62)&(z<-1246),gone,('ahat',))
    band=lambda x,z:(np.abs(z+1810)<176)&(x>-330)&(x<335);kill(lambda x,z:band(x,z)&~((x>20)&(x<205)&(np.abs(z+1810)<122)),gone)
    H={}
    def row(names,X,z,yaw,roofs=ROOF):
        for x in X:n=names[R.integers(len(names))];H.setdefault(n,[]).append((x,z,yaw+R.normal()*.03,WALL[R.integers(len(WALL))],roofs[R.integers(len(roofs))]))
    cross=lambda x:abs((x+16+31)%62-31)<4.1   # lanes that lead down to the river
    for s in(1,-1):   # s=1 Alipur (south bank), -1 Mohipur
        Zu=lambda u:-1810+s*(67+u);f=0 if s<0 else pi;b=pi-f   # f: front to the river
        for u,face,p,k in((1,b,.96,'thstl'),(15,b,.95,'thome'),(22.6,f,.92,'thome'),(37.5,b,.85,'thome'),(45,f,.8,'thome'),(60,b,.7,'thome')):
            for x0,x1 in((-318,-10),(206,330)):
                x=x0+4.
                while x<x1-4:
                    if R.random()<p*(1 if abs(x)<200 else .85) and not cross(x) and not(k=='thstl' and abs(x+40)<9):row([k+str(i) for i in range(4)],[x],Zu(u)+(R.uniform(-.5,.5)),face)
                    x+=R.uniform(8.2,9.3)
        for u,face in((62,f),(69.5,b),(84,f)):   # behind the auction sheds
            x=34.
            while x<330:
                if R.random()<.8 and not cross(x):row([f'thome{i}' for i in range(4)],[x],Zu(u)+R.uniform(-.6,.6),face)
                x+=R.uniform(8.8,10.5)
        # river front: landing stages, bamboo, sheets, sacks, a concrete slope
        q=[x for x in np.arange(-311,-8,31.) if not abs(x+40)<9]+[212,243,274,305];put('bjet',q,Zu(-1.),f,1.,y=4.)
        put('ramp',-40.,Zu(-1.),f,1.,y=3.75);put('bamboo',[-24,-10,10,17,-58,-120,-185],[Zu(-10)]*7,f+R.uniform(-.3,.3,7),1.2,y=.25)
        X=np.r_[R.uniform(-300,-20,10),R.uniform(208,325,4)];[put(f'tarp{i%3}',x,Zu(8.2)+R.uniform(-.4,.4),f,.8) for i,x in enumerate(X) if 0]
        put('tarp0',[-34,-46],Zu(6.5),f,1.);put('tarp1',[13.],Zu(9),f,1.);put('tarp2',[-12.],Zu(20),f,1.);put('drums',[-30,-49,-90,-160],Zu(5.8),[0,1,2,3.]);put('icebox',[-52,-100,-230],Zu(5.6))
        # trawlers, two and three deep, bows to the bank
        for dist,step,p,jz,jy in((49,4.75,.97,1.2,.07),(33,5.6,.72,2.2,.22)):
            x=-316.
            while x<326:
                if abs(x)>(9 if dist<40 else 7.5) and R.random()<(p if not 20<x<205 or dist<40 else .9) and not(abs(x+40)<5 and dist>40):
                    n='cargo' if R.random()<.06 else f'trawl{R.integers(3)}';z=-1810+s*(dist-(3.5 if dist>40 and 20<x<205 else 0)+R.uniform(-jz,jz));yw=(0 if s>0 else pi)+(pi if R.random()<.18 else 0)+R.normal()*jy
                    put(n,x,z,yw,R.uniform(.88,1.06),C([(.42,.32,.24),(.10,.34,.50),(.60,.18,.12),(.14,.44,.34),(.36,.30,.26),(.88,.50,.14),(.12,.30,.70),(.90,.90,.86)],1)[0],C([(.20,.50,.44),(.16,.40,.62),(.84,.80,.70),(.70,.30,.18),(.86,.64,.18),(.52,.40,.30)],1)[0],y=R.uniform(-.05,.10))
                    if R.random()<.16 and x<205 and x>-160:CREW.append((x+R.uniform(-.5,.5),1.12,z+R.uniform(-.6,1.0)))
                x+=step*R.uniform(.95,1.12)
        n=9;x=R.uniform(-240,300,n);x=x[np.abs(x)>14];z=np.full(len(x),-1810+s*21.)+R.uniform(-2,2,len(x));put('dinghy',x,z,R.uniform(0,TAU,len(x)),1.,y=.10);CREW.extend([(a,.42,b) for a,b in zip(x,z)][:5])
    for s in(1,-1):
        zq=lambda d:-1810+s*d;f=0 if s<0 else pi
        for i,x in enumerate(np.arange(36,196,17.)):put(f'tarp{i%3}',x+R.uniform(-3,3),zq(R.uniform(76.5,79)),f+R.normal()*.1,1.,y=4.03)
        x=R.uniform(32,192,34);put('drums',x[:12],zq(67.),R.uniform(0,6,12));put('icebox',x[12:20],zq(68.),R.uniform(-.2,.2,8));put('fheap',x[20:],zq(71.),0.,1.,y=4.05)
        for i in range(12):put(f'fcrate{i%3}',R.uniform(32,192),zq(R.uniform(68,72)),R.uniform(-.4,.4),1.,y=4.05)
    # both bazaars and the farms along the old road
    def side(x,z,s):return -pi/2 if s>0 else pi/2
    for s in(-1,1):
        for z0,z1 in((-1558,-1664),(-1966,-2084)):
            z=z0
            while z>z1:
                n=f'tshop{R.integers(6)}' if R.random()<.86 else 'thome3';H.setdefault(n,[]).append((s*(10.9+R.uniform(0,.5)),z,side(0,0,s),WALL[R.integers(6)],ROOF[R.integers(8)]));z-=R.uniform(6.4,7.6) if n!='thome3' else 9
            for z in np.arange(z0,z1,-11.):H.setdefault(f'thome{R.integers(4)}',[]).append((s*(24+R.uniform(-1,1)),z,side(0,0,s)+pi*(R.random()<.5),WALL[R.integers(6)],ROOF[R.integers(8)]))
        for z in np.r_[np.arange(-1290,-1540,-31.),np.arange(-2110,-2270,-29.),np.arange(-2400,-2900,-37.)]:
            if R.random()<.75:H.setdefault(f'thome{R.integers(4)}' if R.random()<.7 else f'tshop{R.integers(6)}',[]).append((s*R.uniform(17,27),z+R.uniform(-6,6),side(0,0,s)+R.normal()*.15,WALL[R.integers(6)],ROOF[R.integers(8)]))
    for n,L in H.items():put(n,[v[0] for v in L],[v[1] for v in L],np.array([v[2] for v in L]),1.,[v[3] for v in L],[v[4] for v in L],y=4.)
    houses=[(v[0],v[1]) for L in H.values() for v in L];hx=np.array(houses)
    ok=lambda x,z:(np.min(np.hypot(hx[:,0]-x,hx[:,1]-z))>7) and not(-104<x<-3 and -2388<z<-2278)
    for s in(-1,1):   # trees: palmyra, date, rain trees, bananas, thick behind
        for z in np.arange(-1262,-2950,-9.):
            if -1945<z<-1672:continue
            for x0,x1,ks,p in((7.6,11,['tal0','tal1','palm1','rain1'],.42),(14,24,['mango0','rain0','rain1','mango2','banana','tal0','palm0'],.85),(28,44,['mango0','rain2','mango1','palm2','tal1','banana'],.9)):
                x=s*R.uniform(x0,x1);v=z+R.uniform(-4,4)
                if R.random()<p and ok(x,v):trees([ks[R.integers(len(ks))]],[x],[v],(.75,1.15))
            x=s*R.uniform(7.2,13);v=z+R.uniform(-4,4)
            if ok(x,v) and R.random()<.6:trees(['sh_green','tuft'],[x],[v],(.7,1.3))
    for i in range(170):
        x,z=R.uniform(-330,335),-1810+(1 if i%2 else -1)*R.uniform(76,172)
        if ok(x,z) and abs(x)>16 and not(20<x<205 and abs(z+1810)<126) and not abs(abs(z+1810)-74.5)<3.6:trees([['mango0','palm0','palm1','rain0','banana','mango2'][R.integers(6)]],[x],[z],(.6,1.))
    zz=np.r_[np.arange(-1290,-1665,-45.),np.arange(-1952,-2900,-45.)];put('epole',7.4,0,0,1.) if 0 else None
    put('epole',np.full(len(zz),6.9),zz,0.,1.,y=4.);z=np.array([v for v in zz if v-45 in zz]);put('ewire',np.full(len(z),6.9),z,0.,1.,y=4.)
    put('gsm',[-96,150],[-1672,-1962]);put('erick',[-6.6,6.6,-6.7,6.7],[-1600,-1628,-2010,-2042],[pi,0,pi,0],1.,[W.RICK[i][0] for i in range(4)],[W.RICK[i][1] for i in range(4)])
FOLK=[('lungi tee shirt boy lungi','stand talk point',(-230,-10),(-1737.5,-1733),34),('lungi saree tee boy shirt','stand talk point',(-230,-10),(-1887,-1882.5),32),('lungi shirt tee panjabi','stand talk phone',(6.2,7.6),(-1662,-1560),16),('lungi shirt tee panjabi','stand talk',(-7.6,-6.2),(-1662,-1560),14),('lungi shirt tee panjabi saree','stand talk phone',(6.2,7.6),(-2080,-1966),14),('lungi shirt tee panjabi','stand talk',(-7.6,-6.2),(-2080,-1966),14),('lungi tee saree girl boy','stand talk',(-120,-14),(-1709,-1704),12),('lungi tee saree girl boy','stand talk',(-120,-14),(-1916,-1911),12)]
WALK=[(a,a+40,z) for a in(-220,-170,-120,-75) for z in(-1735.8,-1884.6)]+[(-60,18,-1735.4),(-60,18,-1884.8),(-110,-40,-1706.5),(-110,-40,-1913.6)]

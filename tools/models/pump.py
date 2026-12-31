# Raja Filling Station, Mohipur: built after the owner's three photographs. local axes: +z = towards the road (east), +x = north. origin in the middle of the yard
import math,numpy as np,kit as K,signs
from kit import M,Rm
from PIL import Image,ImageDraw
X0,Z0=-42.,-2330.;YAW=math.pi/2;R=np.random.default_rng(12);pi=math.pi
RED=(.80,.17,.20);PNK=(.90,.42,.46);WH=(.96,.95,.92);GRN=(.10,.50,.32);BLU=(.10,.20,.55);CR=(.80,.82,.84);DK=(.09,.09,.10);CRM=(.90,.86,.76);TER=(.72,.42,.30)
W3=(255,255,255)
def pics(put0):
    Q=[];put=lambda n,im:Q.append((n,im))
    def T(d,xy,t,s,c,room,w=1):signs.text(d,xy,t,s,c,room,w)
    # long side of the canopy
    im=Image.new('RGB',(1200,132),(196,46,54));d=ImageDraw.Draw(im);d.rectangle([0,0,330,132],fill=(222,226,228));d.rounded_rectangle([26,18,92,116],12,fill=(24,140,92));d.rectangle([44,8,76,24],fill=(24,140,92));d.ellipse([40,50,80,92],fill=(250,214,70));T(d,(212,44),'অকটেন • পেট্রোল',44,(196,46,54),220,1);T(d,(212,94),'ডিজেল • লুব্রিকেন্টস',40,(20,60,140),220,1);T(d,(760,46),'মেসার্স রাজা ফিলিং স্টেশন',74,W3,820,2);T(d,(760,104),'M/S. RAJA FILLING STATION',44,W3,760,1);put('pside',im)
    im=Image.new('RGB',(1100,150),(24,48,140));d=ImageDraw.Draw(im);d.rectangle([3,3,1096,146],outline=(200,212,236),width=3)
    d.ellipse([26,16,106,134],fill=W3);d.polygon([(66,30),(92,82),(80,112),(52,112),(40,82)],fill=(196,60,50));d.rounded_rectangle([994,16,1074,134],34,fill=W3)
    for y in(34,56,78,100):d.line([(1004,y),(1064,y)],fill=(24,48,140),width=8)
    T(d,(212,26),'মেসার্স',32,W3,150,1);T(d,(550,74),'রাজা ফিলিং স্টেশন',132,W3,860,4);T(d,(550,133),'মহিপুর, কলাপাড়া, পটুয়াখালী',25,(255,240,190),620,1);put('pfront',im)
    im=Image.new('RGB',(900,96),(196,46,54));d=ImageDraw.Draw(im);T(d,(450,32),'মেসার্স রাজা ফিলিং স্টেশন',56,W3,820,1);T(d,(450,74),'M/S. RAJA FILLING STATION',36,W3,760,1);put('pfront2',im)
    im=Image.new('RGB',(620,70),(74,80,86));d=ImageDraw.Draw(im);T(d,(310,37),'রাজা ফিলিং স্টেশন',62,(236,238,240),560,2);put('piron',im)
    # tall board by the road
    im=Image.new('RGB',(300,640),(226,228,230));d=ImageDraw.Draw(im);T(d,(150,46),'রাজা ফিলিং স্টেশন',52,(196,46,54),280,2);d.rounded_rectangle([88,96,212,232],20,fill=(24,140,92));d.rectangle([110,80,160,104],fill=(24,140,92));d.ellipse([116,132,184,200],fill=(250,214,70));d.rectangle([0,250,300,520],fill=(196,46,54))
    for i,t in enumerate(('অকটেন','পেট্রোল','ডিজেল','লুব্রিকেন্টস')):T(d,(150,286+i*66),t,56,W3,270,2);d.line([(24,320+i*66),(276,320+i*66)],fill=(230,150,150),width=2)
    T(d,(150,556),'২৪ ঘণ্টা খোলা',46,(20,60,140),280,2);d.rectangle([0,596,300,640],fill=(196,46,54));put('ppyl',im)
    im=Image.new('RGB',(330,250),(250,250,248));d=ImageDraw.Draw(im);T(d,(165,34),'ধূমপান মুক্ত এলাকা',44,(196,30,34),310,2)
    for i,t in enumerate(('পাম্পে মোবাইল ব্যবহার করবেন না','ইঞ্জিন বন্ধ করে তেল নিন','হেলমেট ছাড়া তেল দেওয়া হয় না')):T(d,(165,84+i*36),t,27,(40,40,50),312,1)
    d.rectangle([0,196,330,250],fill=(20,34,84));T(d,(165,222),'মেসার্স রাজা ফিলিং স্টেশন',34,W3,316,1);put('pnos',im)
    im=Image.new('RGB',(90,150),(236,240,244));d=ImageDraw.Draw(im);d.ellipse([20,8,70,58],outline=(200,30,34),width=6);d.line([(28,50),(62,16)],fill=(200,30,34),width=6);T(d,(45,78),'ধূমপান',28,(200,30,34),86,1);T(d,(45,104),'মুক্ত',28,(200,30,34),86,1);T(d,(45,130),'এলাকা',28,(200,30,34),86,1);put('psmk',im)
    for k,(t,c) in enumerate((('ডিজেল',(24,140,70)),('অকটেন',(214,60,40)),('পেট্রোল',(226,130,30)),('ডিজেল',(24,140,70)))):   # faces of the dispensers
        im=Image.new('RGB',(200,360),(238,239,236));d=ImageDraw.Draw(im);d.rectangle([0,0,200,26],fill=(214,50,44));d.rounded_rectangle([18,42,182,164],8,fill=(238,214,70));
        for i in range(3):d.rounded_rectangle([34,54+i*35,128,82+i*35],4,fill=(28,40,34));T(d,(81,68+i*35),('৭৫০.০০','৭.৩২','১০২.৪')[i],24,(130,250,150),90,1)
        d.ellipse([140,60,172,92],fill=(20,90,170));T(d,(100,196),t,50,c,180,2);d.polygon([(0,250),(200,218),(200,300),(0,360)],fill=c);d.polygon([(0,360),(200,300),(200,360)],fill=(248,196,60));d.line([(0,248),(200,216)],fill=W3,width=8);put(f'pdis{k}',im)
    # tiles: beige checks for the columns, black and white cubes for bands and frames
    im=Image.new('RGB',(60,430));d=ImageDraw.Draw(im)
    for j in range(43):
        for i in range(6):c=(214,198,170) if (i+j)%2 else (150,112,82);d.rectangle([i*10,j*10,i*10+9,j*10+9],fill=c);d.line([(i*10,j*10+5),(i*10+9,j*10+5)],fill=tuple(int(v*.92) for v in c))
    put('pchk',im)
    def cubes(w,h,s):
        im=Image.new('RGB',(w,h),(236,236,232));d=ImageDraw.Draw(im)
        for j in range(-1,h//s+2):
            for i in range(-1,w//(s)+2):x=i*s+(s//2 if j%2 else 0);y=j*s*.75;d.polygon([(x,y+s*.25),(x+s/2,y+s*.5),(x+s/2,y+s),(x,y+s*.75)],fill=(22,22,26));d.polygon([(x+s/2,y+s*.5),(x+s,y+s*.25),(x+s,y+s*.75),(x+s/2,y+s)],fill=(150,152,154))
        return im
    put('pcubh',cubes(640,44,22));put('pcubv',cubes(44,420,22));im=Image.new('RGB',(60,330),(240,240,236));d=ImageDraw.Draw(im)
    for j in range(34):
        for i in range(6):x=i*10+(5 if j%2 else 0);d.polygon([(x,j*10+5),(x+4,j*10),(x+8,j*10+5),(x+4,j*10+10)],fill=(30,30,36))
    put('pdia',im)
    O='ppyl pchk pcubv pdis0 pdis1 pdis2 pdis3 pdia pnos psmk pside pfront pfront2 pcubh piron'.split();[put0(n,im) for n,im in sorted(Q,key=lambda t:O.index(t[0]))]
def strip(m,name,P,y0,y1,out=1,mat=24):   # a picture bent along the points P (x,z)
    P=np.array(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];L/=L[-1];u0,v0,u1,v1=K.SG['@'+name]
    for i in range(len(P)-1):
        (xa,za),(xb,zb)=P[i],P[i+1];ua,ub=u0+(u1-u0)*L[i],u0+(u1-u0)*L[i+1];m.quad((xa,y0,za),(xb,y0,zb),(xb,y1,zb),(xa,y1,za),(1,1,1),mat,0,[(ua,v1),(ub,v1),(ub,v0),(ua,v0)])
S=lambda m,n,c,w,h,yaw=0:K.sign(m,'@'+n,c,w,h,yaw,mat=24)
HC=6.3   # underside of the canopy
def hw(z):t=np.clip((2.5-z)/5.5,0,1);return 5.6+2.2*t*t*(3-2*t)   # half width: flares out where it meets the building
def fz(x):return 14.2+1.5*math.cos(x/5.6*pi/2)**.8 if abs(x)<4.7 else 14.0   # bulging front edge with two flat ears
def column(m,x,z,h,n,w=.86):
    m.box((x,h/2,z),(w-.02,h,w-.02),CRM,1)
    for k in range(4):a=k*pi/2;S(m,n,(x+math.sin(a)*w/2,h/2,z+math.cos(a)*w/2),w,h,a)
ZF,ZB=11.6,4.4   # front and back row
def ring(x,z0,z1,r,n=9):   # outline of an island with round ends
    return [(x+r*math.cos(a),z1+r*math.sin(a)) for a in np.linspace(0,pi,n)]+[(x+r*math.cos(a),z0+r*math.sin(a)) for a in np.linspace(pi,2*pi,n)]
def island(m,P,h=.74):
    P=P+[P[0]];c=np.mean(P[:-1],0)
    for a,b in zip(P[:-1],P[1:]):m.quad((b[0],0,b[1]),(a[0],0,a[1]),(a[0],h-.24,a[1]),(b[0],h-.24,b[1]),TER,7)
    strip(m,'pcubh',P,h-.24,h);
    for a,b in zip(P[:-1],P[1:]):m.raw([(c[0],h,c[1]),(a[0],h,a[1]),(b[0],h,b[1])],(0,1,0),0,(.88,.86,.80),7)
def dispenser(m,x,z,k,y=.74):
    m.box((x,y+1.02,z),(.62,2.04,1.02),(.93,.93,.91),3)
    for s in(-1,1):S(m,f'pdis{k}',(x+s*.318,y+1.02,z),.98,2.0,s*pi/2)
    m.box((x,y+2.1,z),(.72,.10,1.12),RED,1);m.box((x,y+2.02,z),(.68,.07,1.08),WH,1)
    for s in(-1,1):   # hose and nozzle on both ends
        zz=z+s*.54;m.box((x,y+1.25,zz+s*.03),(.16,.34,.07),DK,1);P=[(x+.10,y+1.95,zz+s*.05),(x+.16,y+1.5,zz+s*.22),(x+.14,y+.75,zz+s*.30),(x+.02,y+.38,zz+s*.24),(x-.10,y+.62,zz+s*.14),(x-.04,y+1.18,zz+s*.09)]
        for a,b in zip(P[:-1],P[1:]):m.tube(a,b,.024,DK,1,0,6)
        m.tube((x-.04,y+1.18,zz+s*.09),(x+.02,y+1.42,zz+s*.10),.03,CR,3,0,6)
BC,BW=1.4,18.
def pump():
    m=M()
    # canopy: roof, underside with bulbs, stripes and boards round the edge
    zs=np.linspace(-3,13.6,24)
    for a,b in zip(zs[:-1],zs[1:]):
        for y,c in((HC,(.90,.87,.80)),(HC+1.15,(.70,.69,.66))):m.quad((-hw(a),y,a),(hw(a),y,a),(hw(b),y,b),(-hw(b),y,b),c,1)
    xs=np.linspace(-5.6,5.6,29)
    for a,b in zip(xs[:-1],xs[1:]):
        for y,c in((HC,(.90,.87,.80)),(HC+1.15,(.70,.69,.66))):m.quad((a,y,13.6),(b,y,13.6),(b,y,fz(b)),(a,y,fz(a)),c,1)
    side=lambda s:[(s*(hw(z)+.02),z) for z in(zs[::-1] if s>0 else zs)]
    F=[(x,fz(x)+.03) for x in xs];SD={1:[(5.62,fz(5.6)+.03)]+side(1),-1:side(-1)+[(-5.62,fz(5.6)+.03)]}
    for s in(-1,1):
        P=SD[s]
        for (y0,y1,c) in((HC-.05,HC+.12,GRN),(HC+.12,HC+.26,WH),(HC+.26,HC+.42,PNK)):
            for a,b in zip(P[:-1],P[1:]):m.quad((a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1]),c,1)
        q=[p for p in P if p[1]>1.4];r_=[p for p in P if p[1]<=1.6];
        if s>0:strip(m,'pside',q,HC+.42,HC+1.72)
        if s>0:   # the back of the red board and its stays
            for a,b in zip(q[:-1],q[1:]):m.quad((b[0]-.05,HC+.42,b[1]),(a[0]-.05,HC+.42,a[1]),(a[0]-.05,HC+1.72,a[1]),(b[0]-.05,HC+1.72,b[1]),(.45,.42,.40),3)
            for z in(3,7,11):m.tube((hw(z)-.1,HC+1.6,z),(hw(z)-1.3,HC+1.15,z),.03,DK,3,0,5)
    strip(m,'pfront',[(x,z+.10) for x,z in F],HC-.42,HC+.98);0
    for a,b in zip(F[:-1],F[1:]):m.quad((a[0],HC-.42,a[1]),(b[0],HC-.42,b[1]),(b[0],HC-.42,b[1]+.1),(a[0],HC-.42,a[1]+.1),DK,1);m.quad((b[0],HC-.42,b[1]-.0),(a[0],HC-.42,a[1]-.0),(a[0],HC+.98,a[1]+.06),(b[0],HC+.98,b[1]+.06),(.55,.55,.55),1)
    for z in np.arange(-1.6,14.6,2.0):
        for x in np.arange(-6,6.1,2.0):
            if abs(x)<hw(z)-.5 and z<fz(min(5.5,abs(x)))-.5:m.tube((x,HC,z),(x,HC-.10,z),.035,(.42,.28,.18),1,0,6);m.ball((x,HC-.16,z),.055,(1,.95,.80),15,0,7)
    # two islands, one behind the other, both lying along the road; columns at the ends and two machines on each
    for zi,ks in((ZF,(0,2)),(ZB,(0,3))):
        P=[(z,x) for x,z in ring(0,-4.35,4.35,1.0)][::-1];island(m,[(x,z+zi) for x,z in P])
        for x in(-4.5,4.5):
            column(m,x,zi,HC,'pchk')
            m.box((x,HC-.10,zi),(1.25,.20,1.25),(.34,.42,.30),1);m.box((x,HC-.24,zi),(1.02,.10,1.02),(.42,.34,.24),1)
            S(m,'psmk',(x,2.6,zi+.44),.62,1.0,0)
        for x,k in zip((-1.75,1.75),ks):d=M();dispenser(d,0,0,k,0);m.add(d,x,.74,zi,yaw=pi/2)
    # name in iron letters between the front columns
    for y in(4.62,5.42):m.tube((-4.1,y,ZF),(4.1,y,ZF),.035,CR,3,0,6)
    for x in np.linspace(-4.0,4.0,11):m.tube((x,4.62,ZF),(x,5.42,ZF),.018,CR,3,0,5)
    for s in(-1,1):S(m,'piron',(0,5.02,ZF+s*.03),7.4,.70,0 if s>0 else pi)
    # two storeys behind: green glass in tiled frames
    m.box((BC,3.9,-8.2),(BW,7.8,9.6),(.86,.60,.50),7);m.box((BC,7.95,-8.2),(BW+.4,.3,10.),CRM,1);zf=-3.38
    m.box((BC,.55,zf+.02),(BW,1.1,.12),TER,7);GL=(.02,.72,.17)
    XB=(-7.5,-4.4,.6,5.4,10.3)
    for a,b in zip(XB[:-1],XB[1:]):
        for y0,y1 in((1.1,3.55),(4.15,6.1)):m.quad((a+.2,y0,zf+.03),(b-.2,y0,zf+.03),(b-.2,y1,zf+.03),(a+.2,y1,zf+.03),GL,3)
    for x in XB:S(m,'pcubv',(x,3.6,zf+.06),.44,5.2,0)
    for y in(3.85,6.2):S(m,'pcubh',(BC,y,zf+.07),BW,.50,0)
    m.box((0,3.62,zf+.75),(5.4,.16,1.5),WH,1);m.box((0,3.62,zf+1.52),(5.5,.24,.06),RED,1)   # balcony
    for x in np.linspace(-2.65,2.65,19):m.tube((x,3.70,zf+1.45),(x,4.55,zf+1.45),.016,CR,3,0,5)
    for y in(3.95,4.25,4.56):m.tube((-2.7,y,zf+1.45),(2.7,y,zf+1.45),.022,CR,3,0,6)
    for x in(-2.7,2.7):
        for y in(4.25,4.56):m.tube((x,y,zf),(x,y,zf+1.45),.022,CR,3,0,6)
    for i in range(9):x=-2.4+i*.6;A=np.linspace(0,2*pi,11);[m.tube((x+.12*math.cos(a),4.10+.12*math.sin(a),zf+1.45),(x+.12*math.cos(b),4.10+.12*math.sin(b),zf+1.45),.011,CR,3,0,4) for a,b in zip(A[:-1],A[1:])]
    m.box((-1.,1.25,zf+.22),(4.6,.10,.5),(.55,.20,.16),1);m.box((-1.,1.75,zf+.06),(1.1,.8,.06),WH,3);m.box((-1.,1.75,zf+.10),(.9,.6,.02),(.12,.16,.18),2)   # cash window
    m.box((7.6,.35,zf+.75),(3.0,.7,1.1),WH,7)
    for y in(.86,1.02):m.tube((6.2,y,zf+1.25),(9.0,y,zf+1.25),.022,CR,3,0,6)
    for x in(6.8,7.6,8.4):m.add(K.shrub(int(x*3),8),x,.95,zf+.75,0,.75)
    for s in(-1,1):   # side windows, their hoods
        for y in(1.9,5.3):
            for z in(-6,-10.2):m.box((BC+s*(BW/2+.02),y,z),(.06,1.3,1.5),(.20,.24,.26),2);m.box((BC+s*(BW/2+.15),y+.78,z),(.5,.08,1.9),TER,1)
    m.box((6.4,9.1,-9.6),(5.4,2.3,4.6),CRM,1);m.box((6.4,10.32,-9.6),(6.2,.16,5.4),(.80,.76,.68),1)
    for x,z in((5.4,-10),(7.2,-9.2)):m.tube((x,10.4,z),(x,11.5,z),.62,DK,1,0,16,cap=True);m.tube((x,11.5,z),(x,11.62,z),.24,DK,1,0,10,cap=True)
    for s in(-1,1):m.box((BC+s*(BW/2+.1),8.4,-8.2),(.12,.7,9.8),CRM,1)
    return m
def small():   # the single dispenser under its own oval roof
    m=M();island(m,ring(0,-1.6,1.6,1.05));A=np.linspace(0,2*pi,33);P=[(1.7*math.copysign(abs(math.cos(a))**.8,math.cos(a)),3.0*math.copysign(abs(math.sin(a))**.8,math.sin(a))) for a in A]
    for y0,y1,c in((4.72,5.05,(.42,.16,.12)),(5.05,5.16,WH)):
        for a,b in zip(P[:-1],P[1:]):m.quad((b[0],y0,b[1]),(a[0],y0,a[1]),(a[0],y1,a[1]),(b[0],y1,b[1]),c,1)
    for y,c in((4.72,(.90,.87,.80)),(5.16,(.70,.69,.66))):
        for a,b in zip(P[:-1],P[1:]):m.raw([(0,y,0),(a[0],y,a[1]),(b[0],y,b[1])],(0,1 if y>5 else -1,0),0,c,1)
    for z in(-1.5,1.5):column(m,0,z,4.72,'pdia',.55)
    for z in(-2,-.7,.7,2):m.ball((.8,4.62,z),.05,(1,.95,.8),15,0,6);m.ball((-.8,4.62,z),.05,(1,.95,.8),15,0,6)
    dispenser(m,0,0,0);return m
def pylon():
    m=M()
    for x in(-1.15,1.15):m.tube((x,0,0),(x,7.9,0),.085,(.62,.50,.46),3,0,8)
    m.box((0,5.4,0),(2.5,5.2,.26),(.50,.14,.14),1)
    for s in(-1,1):S(m,'ppyl',(0,5.4,s*.14),2.42,5.1,0 if s>0 else pi)
    m.box((0,.1,0),(3.0,.2,.7),(.75,.73,.70),1);return m
def notice():
    m=M()
    for x in(-.75,.75):m.tube((x,0,0),(x,1.35,0),.03,DK,3,0,6)
    m.box((0,.82,0),(1.62,1.16,.04),WH,1);S(m,'pnos',(0,.82,.025),1.58,1.12);S(m,'pnos',(0,.82,-.025),1.58,1.12,pi);return m
def house():   # the white office with a red tin roof next door
    m=M();m.box((0,3.1,0),(9.,6.2,7.),(.88,.90,.93),1);g=M();K.gable(g,10.6,8.6,6.2,1.7,.5,(.74,.30,.28),13);m.add(g);m.box((0,3.15,3.9),(9.,.16,1.0),WH,1)
    for x in(-4.3,0,4.3):m.tube((x,0,4.3),(x,6.2,4.3),.13,(.80,.82,.86),1,0,10)
    for y in(3.7,4.1):m.tube((-4.4,y,4.32),(4.4,y,4.32),.025,CR,3,0,5)
    for x in np.linspace(-4.2,4.2,18):m.tube((x,3.2,4.32),(x,4.1,4.32),.014,CR,3,0,4)
    for y in(1.6,4.7):
        for x in(-2.6,2.4):m.box((x,y,3.52),(1.5,1.2,.06),(.16,.34,.30),2);m.box((x,y,3.55),(.05,1.2,.04),WH,1)
        m.box((0,y-.35,3.52),(.95,2.1,.06),(.42,.28,.20),5)
    return m
def shed():   # corrugated tin hut
    m=M();T=(.62,.68,.72);m.box((0,1.4,0),(5.,2.8,4.),T,13);m.quad((-2.8,2.75,2.5),(2.8,2.75,2.5),(2.8,3.4,-2.3),(-2.8,3.4,-2.3),(.70,.74,.77),13);m.box((-.8,1.05,2.03),(1.1,2.1,.04),(.36,.42,.46),13);return m
def moto():   # a 150 cc motorcycle, front = +z
    m=M();TY=(.07,.07,.075)
    for z in(.66,-.66):
        A=np.linspace(0,2*pi,19);[m.tube((0,.31+.275*math.sin(a),z+.275*math.cos(a)),(0,.31+.275*math.sin(b),z+.275*math.cos(b)),.052,TY,1,0,7) for a,b in zip(A[:-1],A[1:])];A=A[::3];[m.tube((0,.31,z),(0,.31+.235*math.sin(a),z+.235*math.cos(a)),.014,(.30,.31,.33),3,0,5) for a in A[:-1]];m.tube((-.05,.31,z),(.05,.31,z),.05,CR,3,0,8,cap=True);m.tube((.045,.31,z),(.06,.31,z),.12,(.55,.56,.58),3,0,12,cap=True)
    for s in(-1,1):m.tube((s*.085,.31,.66),(s*.085,.88,.44),.026,CR,3,0,7);m.tube((s*.10,.31,-.66),(s*.09,.60,-.32),.024,DK,3,0,6);m.tube((s*.06,.98,.40),(s*.36,1.03,.30),.017,DK,3,0,6);m.tube((s*.30,1.02,.32),(s*.40,1.035,.29),.024,TY,1,0,7);m.tube((s*.25,1.03,.34),(s*.28,1.20,.38),.008,DK,1,0,4);m.box((s*.29,1.23,.38),(.13,.08,.02),DK,1);m.tube((s*.10,.28,-.02),(s*.24,.28,-.02),.018,DK,1,0,6)
    m.loft([[(w*math.cos(a),y+h*math.sin(a),z) for a in np.linspace(0,2*pi,11)[:-1]] for z,w,y,h in((.42,.05,.80,.05),(.30,.13,.82,.11),(.08,.16,.83,.13),(-.14,.12,.80,.09),(-.20,.06,.78,.05))],(1,1,1),3,1)
    m.box((0,.80,-.42),(.22,.08,.62),DK,1);m.box((0,.86,-.62),(.18,.07,.26),DK,1);m.box((0,.42,.08),(.24,.34,.36),(.24,.25,.27),3);m.box((0,.62,.10),(.16,.10,.32),(.55,.56,.58),3);m.tube((-.14,.26,.10),(-.16,.36,-.72),.045,CR,3,0,8);m.tube((.0,.84,.42),(0,.40,.24),.035,DK,3,0,6);m.box((0,.90,.52),(.17,.16,.09),(1,1,1),3,1);m.box((0,.90,.572),(.13,.11,.01),(1,1,.92),15);m.box((0,.70,-.90),(.16,.05,.18),(1,1,1),3,1);m.box((0,.74,-.985),(.14,.06,.02),(.85,.05,.05),15);m.box((0,.60,.66),(.10,.03,.30),(1,1,1),3,1);return m
def helmet():
    m=M();m.ball((0,0,0),.148,(1,1,1),3,1,14,.150);m.quad((-.09,-.05,.132),(.09,-.05,.132),(.10,.055,.128),(-.10,.055,.128),(.05,.06,.08),2);m.box((0,-.11,.10),(.16,.06,.09),(1,1,1),3,1);return m
def truck():   # yellow lorry with a painted body, front = +z
    m=M();Y=(.95,.68,.08);m.box((0,.86,-.6),(.95,.22,7.4),DK,1)
    m.loft([[(-1.12,.95,z),(-1.14,1.7,z),(-w,t,z),(w,t,z),(1.14,1.7,z),(1.12,.95,z)] for z,w,t in((1.35,1.06,2.75),(2.6,1.05,2.78),(3.0,1.02,2.62),(3.35,.98,1.75))],Y,23)
    m.quad((-1.12,.95,3.35),(1.12,.95,3.35),(.98,1.75,3.36),(-.98,1.75,3.36),Y,23);m.quad((-1.06,.95,1.35),(1.06,.95,1.35),(1.06,2.75,1.35),(-1.06,2.75,1.35),Y,23);m.quad((-.96,1.80,3.36),(.96,1.80,3.36),(.94,2.55,3.05),(-.94,2.55,3.05),(.24,.32,.36),2);m.box((0,1.28,3.38),(1.5,.34,.04),DK,1);m.box((0,.78,3.42),(2.3,.30,.18),(.85,.60,.08),1);m.box((0,.86,3.53),(.7,.16,.02),(.94,.95,.92),1)
    for s in(-1,1):
        m.box((s*.86,1.28,3.40),(.34,.22,.05),(1,1,.92),15);m.quad((s*1.135,1.72,2.9),(s*1.135,1.72,1.7),(s*1.07,2.5,1.75),(s*1.07,2.5,2.7),(.22,.30,.34),2);m.tube((s*1.1,2.3,3.0),(s*1.38,2.2,3.2),.02,DK,1,0,5);m.box((s*1.42,2.0,3.2),(.06,.46,.22),DK,1)
        for z in(2.35,-1.9,-3.0):K.wheel(m,s*1.02,.50,z,.50,.30)
        for i in range(9):c=[(.10,.22,.62),(.86,.20,.18),(.12,.50,.32),(.95,.74,.16)][i%4];z=.75-i*.56;m.box((s*1.24,1.72,z),(.06,1.05,.52),c,1);q=[(s*1.275,1.72+.20*math.cos(a),z+.20*math.sin(a)) for a in np.linspace(0,2*pi,9)];[m.raw([(s*1.275,1.72,z),u,v],(s,0,0),0,(.98,.90,.62),1) for u,v in zip(q[:-1],q[1:])]
        m.box((s*1.24,2.30,-1.5),(.09,.10,5.1),(.62,.42,.22),5);m.box((s*1.24,1.15,-1.5),(.09,.10,5.1),(.62,.42,.22),5)
    m.box((0,1.12,-1.5),(2.44,.12,5.1),(.52,.36,.22),5);m.box((0,1.72,-4.02),(2.5,1.1,.08),(.12,.30,.60),1);m.box((0,1.72,1.02),(2.5,1.1,.08),(.75,.20,.18),1);m.box((0,1.55,-1.5),(2.3,.8,4.8),(.42,.40,.34),1);return m
def bits():
    m=M()   # stool and small table
    for x,z in((0,0),):m.box((x,.62,z),(.42,.05,.42),(.55,.45,.20),5);[m.tube((x+a*.17,.6,z+b*.17),(x+a*.24,0,z+b*.24),.02,(.62,.55,.22),3,0,5) for a in(-1,1) for b in(-1,1)]
    return m
def barrels():   # empty barrels lying in a heap, some standing, a blue sheet
    m=M()
    for j,n in enumerate((6,5,4,2)):
        for i in range(n):x=(i-(n-1)/2)*.62;y=.30+j*.53;c=[(.36,.28,.24),(.42,.34,.30),(.24,.23,.24)][(i+j)%3];m.tube((x,y,-.45),(x,y,.45),.29,c,3,0,11,cap=True);m.tube((x,y,-.02),(x,y,.02),.305,c,3,0,11)
    for i in range(5):m.tube((-3.1-i*.62,0,.1*(i%2)),(-3.1-i*.62,.9,.1*(i%2)),.29,[(.20,.20,.21),(.34,.26,.22)][i%2],3,0,11,cap=True)
    m.quad((1.9,0,.8),(3.6,0,.5),(3.2,1.5,-.4),(1.6,1.7,-.4),(.10,.34,.80),1);m.quad((3.6,0,.5),(3.7,0,-.9),(3.2,1.5,-.6),(3.2,1.5,-.4),(.08,.28,.66),1)
    for x in(-6.2,-5.7):m.tube((x,0,.9),(x+.1,4.2,-.5),.03,(.75,.72,.62),5,0,5)
    for i in range(11):y=.3+i*.36;t=y/4.2;m.tube((-6.2+.1*t,y,.9-1.4*t),(-5.7+.1*t,y,.9-1.4*t),.02,(.75,.72,.62),5,0,4)
    return m
def wall():   # low yard wall, a different colour on every length (slot 1)
    m=M();m.box((0,.6,0),(3.,1.2,.22),(1,1,1),1,1);m.box((0,1.23,0),(3.06,.08,.32),(.62,.32,.26),1);return m
def meshes(E):
    for n,f in dict(pump=pump,pumps=small,pylon=pylon,pnote=notice,phouse=house,pshed=shed,moto=moto,helmet=helmet,ptruck=truck,pstool=bits,pwall=wall,pbar=barrels).items():E.mesh(n,f().arr())
L=lambda x,z:(X0+z,Z0-x)   # yard -> world
MOTO=[(-1.6,9.9,-pi/2),(1.9,9.6,-pi/2+.1),(3.2,6.1,pi/2),(1.2,13.6,pi/2+.1),(-9.4,18.6,pi/2-.1)]
def place(B,add,put,kill,trees):
    kill(lambda x,z:(x<-3.6)&(x>-86)&(z>-2384)&(z<-2282));yw=YAW
    add('pump',*(lambda q:(q[0],4,q[1]))(L(0,0)),yw)
    def at(n,x,z,a=0.,s=1.,ca=(1,1,1),cb=(1,1,1),y=4.):u,v=L(x,z);put(n,u,v,yw+a,s,ca,cb,y=y)
    at('pumps',-9.5,21.5,pi/2);at('pylon',-6.5,33.8,pi/2);at('pnote',7.4,12.4,.25);at('pnote',-7.2,12.6,-.2);at('pnote',-7.4,5.2,-.3);at('phouse',-16.5,-6,0);at('pshed',-30,4,.15);at('ptruck',23,9,.35);at('bus',17.5,-1,pi/2+.05,1.,(.80,.74,.60),(.55,.40,.28));at('car',14,8,.2,1.,(.10,.13,.22));at('erick',-3,18.5,pi/2,1.,W.RICK[1][0],W.RICK[1][1])
    C=[(.12,.14,.18),(.10,.24,.62),(.62,.10,.12),(.16,.17,.19),(.75,.32,.08)]
    for i,(x,z,a) in enumerate(MOTO):at('moto',x,z,a,1.,C[i])
    for i,c in enumerate(((.82,.16,.18),(.90,.42,.56),(.94,.86,.22),(.12,.55,.30),(.92,.92,.88),(.82,.28,.24),(.25,.55,.80))):at('pwall',13+i*3.05,-9,0,1.,c)
    for i in range(6):at('pwall',34.5,-7.5+i*3.05,pi/2,1.,(.80,.44,.34))
    at('pbar',25.5,-6.2);at('drums',12.2,-5.2,1.);at('pstool',6.6,4.4,.3);at('pstool',6.4,2.0);at('bench',9.2,-1.6,0);at('bin3',8.6,1.2);at('lamp1',-10,33,pi/2)
    for x in(-13,-11,-9,-4,-2,0,1.5):at('cpost',x,35.2+.15*(x%3))
    P=['palm0','palm1','palm2'];Tr=['mango0','rain1','mango2']
    for x,z,k in((-33,-6,0),(-28,-12,1),(-4,-17,0),(9,-16,1),(24,-13,2),(-35,24,1)):u,v=L(x,z);trees([P[k]],[u],[v],(.95,1.2))
    for x,z in((-24,-14),(-17,-16),(3,-19),(16,-15),(28,-12),(36,-2),(38,12),(-41,4),(-41,18)):u,v=L(x,z);trees(Tr,[u],[v],(.7,1.))
    for x,z in((-22,-11),(-24.5,-6),(-23,-1),(-26,-9),(-25,-3),(-28,9),(-27,13),(12,-13),(-34,8)):u,v=L(x,z);trees(['banana'],[u],[v],(1.,1.35))
    for x,z,k in((-27,33,0),(-30,35,1),(-32,32.4,0)):u,v=L(x,z);trees([f'tal{k}'],[u],[v],(1.,1.2))
    for i in range(22):u,v=L(R.uniform(-14,2),R.uniform(30.5,35));trees(['tuft','sh_green'] if i%5==0 else ['tuft'],[u],[v],(.5,.9))
    for i in range(12):u,v=L(-37+i*1.9,R.uniform(26,34));trees(['sh_green','tuft'],[u],[v],(.7,1.4))
import world as W
# people: kind, pose, x, z, facing (yard axes), shirt, trousers, raise
RID=[(4,14),(3,14),(4,14),(3,14),(4,14)]
FOLK=[('shirt','stand',-1.6,8.2,pi,(214,240,60),(40,50,70)),('tee','talk',2.0,7.9,pi,(214,240,60),(50,50,56)),('shirt','stand',1.0,14.9,pi,(214,240,60),(40,50,70)),('tee','stand',8.6,9.2,2.2,(190,30,34),(40,40,48)),('lungi','talk',9.4,10.2,-1.2,(150,160,170),(60,90,130)),('panjabi','phone',-.6,-2.2,0,(200,210,220),(200,200,196)),('shirt','stand',-1.4,-2.6,0,(120,150,190),(40,44,60)),('tee','talk',20.4,14.4,-2.4,(210,120,40),(60,60,66)),('lungi','stand',19.3,13.5,.8,(90,120,90),(120,60,50)),('salwar','stand',-14,12.4,.4,(200,70,110),(90,40,80)),('girl','stand',-13.3,12.0,.2,(240,170,60),(90,110,170)),('shirt','stand',-8.6,19.9,pi,(214,240,60),(40,50,70))]

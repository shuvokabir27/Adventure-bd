# Kuakata as it is today: one narrow road down to the sea, crowded crossroads, hotels put up anyhow. Also the Tulatoli bus terminal (in both towns).
import math,numpy as np,kit as K,signs,terra
from kit import M,Rm
from PIL import Image,ImageDraw
import world as W
pi=math.pi;TAU=2*pi;W3=(255,255,255);DK=(.09,.09,.10);CC=(.72,.71,.67);STL=(.80,.82,.84)
HN=[('হোটেল সাগরপাড়',(20,70,150)),('আবাসিক হোটেল জোয়ার',(170,36,40)),('হোটেল বালুকাবেলা',(16,110,90)),('খাবার হোটেল ও রেস্তোরাঁ',(196,90,20)),('গেস্ট হাউস মোহনা',(110,40,110)),('হোটেল দখিনা',(20,110,60))]
SN=[('ঝিনুক মার্কেট',(20,110,140)),('আচার ও শুঁটকি',(150,60,20)),('ফিশ ফ্রাই',(190,40,36)),('ভাতের হোটেল',(30,100,50)),('ডাব ও শরবত',(30,130,70)),('মোটরসাইকেল ভাড়া',(40,60,130))]
BN=[('ঢাকা কাউন্টার',(180,30,34)),('বরিশাল কাউন্টার',(20,80,150)),('খুলনা কাউন্টার',(16,110,70)),('টিকিট ও চা',(200,110,20))]
def pics(put):
    def P(n,w,h,t,c,sub=None,s=None):
        im=Image.new('RGB',(w,h),c);d=ImageDraw.Draw(im);d.rectangle([3,3,w-4,h-4],outline=(244,236,200),width=2);signs.text(d,(w/2,h*(.53 if not sub else .40)),t,s or int(h*.72),W3,w-24,2 if h>70 else 1)
        if sub:signs.text(d,(w/2,h*.80),sub,int(h*.28),(255,224,120),w-40,1)
        put(n,im)
    for i,(t,c) in enumerate(HN):P(f'nh{i}',500,78,t,c)
    im=Image.new('RGB',(330,240),(236,246,250));d=ImageDraw.Draw(im);d.rectangle([0,170,330,240],fill=(40,140,190));signs.text(d,(165,48),'কুয়াকাটা পৌর এলাকায়',44,(30,120,70),310,1);signs.text(d,(165,112),'স্বাগতম',78,(214,150,20),300,2);signs.text(d,(165,205),'শহর পরিষ্কার রাখুন',42,W3,300,1);put('nbb',im)
    P('nbus',1000,128,'কুয়াকাটা পৌর বাস টার্মিনাল',(12,84,60),'তুলাতলী, কুয়াকাটা')
    for i,(t,c) in enumerate(SN):P(f'ts{i+6}',330,64,t,c)
    P('nsik',560,56,'সিকদার রিসোর্ট',(14,86,80));P('nmsj',330,58,'হোসেনপাড়া জামে মসজিদ',(14,96,70));P('nscl',500,50,'হোসেনপাড়া প্রাথমিক বিদ্যালয়',(140,40,34),None,36)
    for i,(t,c) in enumerate(BN):P(f'nc{i}',330,64,t,c)
    for i,t in enumerate(('হোটেল','রুম খালি আছে','এসি রুম')):   # upright boards beside the door
        im=Image.new('RGB',(236,76),[(200,30,34),(20,80,150),(20,120,70)][i]);d=ImageDraw.Draw(im);signs.text(d,(118,40),t,54,(255,240,120),220,1);put(f'nv{i}',im)
S=lambda m,n,c,w,h,yaw=0:K.sign(m,'@'+n,c,w,h,yaw,mat=24)
NH=[(10.5,12,4),(9.,13,5),(12.5,12,3),(11.,11,2),(8.5,12,6),(13.,13,4)]
def hotel(k):   # narrow concrete hotel, shops below, every one different
    w,d,nf=NH[k];r=np.random.default_rng(k+3);m=M();m.a.append(np.asarray(K.house(w,d,nf,k+20,True,k%2==0 or k==3)).copy());H=nf*3.1+.4
    # hoardings of the old model hang on z>d/2: keep, add ours
    m.box((0,3.72,d/2+1.42),(w*.92,1.05,.10),(.9,.9,.9),1);S(m,f'nh{k}',(0,3.72,d/2+1.48),w*.90,.98)
    x=-w/2-.02;m.box((x-.45,H*.55,d/2-.4),(.9,.10,.10),DK,3);[S(m,f'nv{k%3}',(x-.55,H*.55+j*.0,d/2-.4+s*.05),1.05,.36,0 if s>0 else pi) for s in(-1,1) for j in(0,)]
    for s in(-1,1):   # bare brick on the sides, patches of plaster come off
        for z in np.linspace(-d/2+1.6,d/2-1.8,3):
            if r.random()<.7:y=r.uniform(1.5,H-2);m.box((s*(w/2+.01),y,z),(.03,r.uniform(1.2,2.6),r.uniform(1.6,3.)),(.80,.46,.34),7)
        for y in np.arange(3.6,H,3.1):m.tube((s*(w/2+.10),0,-d/2+.6),(s*(w/2+.10),H,-d/2+.6),.06,(.55,.56,.56),1,0,5) if y<4 else None
    for f in range(1,nf):   # air conditioners, washing on the balconies
        y=f*3.1+.4
        if r.random()<.8:x=r.uniform(-.4,.4)*w;m.box((x,y+2.35,d/2+.24),(.85,.55,.36),(.92,.92,.90),1);m.tube((x,y+2.35,d/2+.43),(x,y+2.35,d/2+.45),.21,(.30,.32,.34),1,0,10,cap=True)
        for i in range(r.integers(2,6)):x=-w*.28+i*.62;c=[(.85,.25,.25),(.25,.45,.75),(.92,.90,.85),(.95,.75,.25),(.35,.60,.40)][r.integers(5)];z=d/2+1.33;h=r.uniform(.6,1.);m.quad((x-.24,y+1.05-h,z),(x+.24,y+1.05-h,z),(x+.24,y+1.05,z),(x-.24,y+1.05,z),c,1)
    for i in range(6):x=(-1 if i%2 else 1)*(w/2-.4);z=(i//2-1)*(d/2-.5);m.box((x,H+.75,z),(.34,1.5,.34),(.66,.64,.60),1);[m.tube((x+a,H+1.5,z+b),(x+a*1.1,H+2.3,z+b),.018,(.50,.30,.20),1,0,4) for a in(-.1,.1) for b in(-.1,.1)]
    m.tube((w*.2,H,-d*.2),(w*.2,H+1.5,-d*.2),.62,DK,1,0,12,cap=True)
    if k==3:   # restaurant: tables under a tin porch, a frying stove
        m.quad((-w/2,2.5,d/2+3.4),(w/2,2.5,d/2+3.4),(w/2,3.1,d/2+.1),(-w/2,3.1,d/2+.1),(.62,.40,.30),13)
    return m
def rick():   # cycle rickshaw, front = +z
    m=M();BL=(.07,.07,.075)
    def wh(x,z,r):
        A=np.linspace(0,TAU,21);[m.tube((x,r+r*.94*math.sin(a),z+r*.94*math.cos(a)),(x,r+r*.94*math.sin(b),z+r*.94*math.cos(b)),.025,BL,1,0,5) for a,b in zip(A[:-1],A[1:])];[m.tube((x,r,z),(x,r+r*.9*math.sin(a),z+r*.9*math.cos(a)),.006,STL,3,0,3) for a in A[:-1:2]];m.tube((x-.05,r,z),(x+.05,r,z),.035,STL,3,0,6)
    wh(0,1.12,.34);wh(-.52,-.62,.36);wh(.52,-.62,.36);t=lambda a,b,r=.02,c=(.12,.30,.50):m.tube(a,b,r,c,3,0,6)
    t((0,.34,1.12),(0,1.02,.92));t((0,.92,.95),(0,.30,.42));t((0,.30,.42),(0,.86,.26));t((0,.88,.30),(0,.90,.93));t((0,.30,.42),(0,.36,-.62));t((-.52,.36,-.62),(.52,.36,-.62),.025,STL);t((-.30,1.05,.86),(.30,1.05,.86),.016,STL);m.box((0,.90,.24),(.16,.07,.26),(.35,.18,.10),1)
    for s in(-1,1):t((s*.42,.42,-.30),(s*.42,.42,-1.05),.02)
    m.box((0,.50,-.36),(.86,.06,.52),(.62,.44,.28),5);m.box((0,.70,-.80),(.92,.42,.50),(1,1,1),1,1);m.box((0,.95,-.78),(.88,.10,.50),(.72,.12,.12),1);m.box((0,1.24,-1.06),(.90,.52,.08),(.72,.12,.12),1);m.box((0,.74,-1.08),(.94,.52,.04),(1,1,1),1,2)
    for s in(-1,1):m.box((s*.47,1.06,-.80),(.05,.18,.54),(1,1,1),1,2)
    A=np.linspace(.15,1.75,7);Q=[(-1.06+.86*math.sin(a)*1.0-.10,1.02+1.02*math.sin(min(a,1.57)) if a<1.57 else 2.04-(a-1.57)*.5,0) for a in A]   # folding hood
    P=[(-1.12,1.05),(-1.20,1.55),(-1.02,1.92),(-.70,2.06),(-.36,2.02),(-.12,1.84)]
    for (a,b),(c,d) in zip(P[:-1],P[1:]):
        m.quad((-.50,b,a),(.50,b,a),(.50,d,c),(-.50,d,c),(1,1,1),1,1);m.quad((.50,b,a),(-.50,b,a),(-.50,d-.01,c),(.50,d-.01,c),(.5,.5,.5),1,1)
        for s in(-1,1):q=[(s*.50,1.22,-.80),(s*.50,b,a),(s*.50,d,c)];m.raw(q,(s,0,0),0,(1,1,1),1,2);m.raw(q[::-1],(-s,0,0),0,(.5,.5,.5),1,2)
    return m
def van():   # battery van with a wooden platform
    m=M();m.box((0,.62,-.35),(1.25,.08,1.9),(.66,.46,.30),5);m.box((0,.52,-.35),(1.1,.10,1.8),(.14,.30,.44),3)
    for s in(-1,1):m.box((s*.62,.70,-.35),(.05,.12,1.9),(1,1,1),1,1);K.wheel(m,s*.58,.27,-.78,.27,.10)
    K.wheel(m,0,.27,1.12,.27,.09);m.tube((0,.27,1.12),(0,1.02,.92),.03,DK,3,0,6);m.tube((-.32,1.04,.86),(.32,1.04,.86),.018,STL,3,0,5);m.tube((0,.60,.55),(0,.86,.95),.03,(.14,.30,.44),3,0,6);m.box((0,.80,.42),(.34,.10,.34),DK,1);m.box((0,.70,.42),(.30,.16,.30),(1,1,1),1,1);m.box((0,.90,1.0),(.22,.18,.10),(1,1,1),1,2);return m
def terminal():   # municipal building with ticket windows, 46 m long, front = +z
    m=M();w=46.;m.box((0,2.,-4),(w,4.,8.),(.93,.91,.84),1);m.box((0,.12,1.2),(w+1,.24,3.6),(.78,.74,.68),7);m.box((0,4.1,-2.2),(w+1.4,.26,12.4),(.90,.88,.82),1);m.box((0,6.1,-4.2),(20,3.8,7.4),(.93,.91,.84),1);m.box((0,8.1,-4.),(21,.24,8.6),(.90,.88,.82),1)
    m.box((0,.55,.03),(w,.9,.06),(.16,.46,.40),1)
    for x in np.linspace(-w/2+.4,w/2-.4,13):m.box((x,2.05,3.6),(.42,4.1,.42),(.96,.95,.90),1);m.box((x,.6,3.6),(.46,.9,.46),(.16,.46,.40),1)
    for i,x in enumerate(np.linspace(-20,20,11)):
        if i==5:m.box((x,1.45,.06),(3.0,2.7,.05),(.12,.16,.18),2);m.box((x,1.45,.10),(.08,2.7,.04),STL,3);continue
        m.box((x,1.85,.06),(1.9,1.3,.05),(.12,.16,.18),2);[m.tube((x+a,1.2,.11),(x+a,2.5,.11),.012,STL,3,0,4) for a in np.linspace(-.85,.85,8)];m.box((x,1.15,.22),(2.1,.07,.40),(.70,.66,.60),1);S(m,f'nc{i%4}',(x,2.92,.10),2.6,.52)
    for x in np.linspace(-8.2,8.2,5):m.box((x,6.1,-.46),(1.9,1.5,.06),(.16,.24,.28),2);m.box((x,7.05,-.30),(2.3,.10,.5),(.90,.88,.82),1)
    m.box((0,9.1,-.1),(17.5,1.9,.2),(.9,.9,.9),1);S(m,'nbus',(0,9.1,.02),17,1.75);S(m,'nbus',(0,4.75,4.05),9.4,1.0);m.box((0,4.75,3.95),(9.6,1.1,.12),(.9,.9,.9),1)
    for x in(-15,-9,9,15):m.box((x,.50,2.3),(3.4,.08,.5),(.55,.36,.22),5);[m.box((x+a,.36,2.3),(.10,.30,.44),CC,1) for a in(-1.4,1.4)]
    for x in(6,8):m.tube((x,8.2,-6),(x,9.5,-6),.65,DK,1,0,12,cap=True)
    return m
def counter():   # row of four little ticket shops by the gate, front = +z
    m=M();m.box((0,.1,.4),(17,.2,6.2),(.72,.68,.62),7)
    for i in range(4):
        x=-6.3+i*4.2;c=[(.86,.80,.70),(.70,.80,.82),(.88,.74,.62),(.76,.82,.70)][i];m.box((x,1.5,-1.9),(4.1,2.9,.12),c,1);[m.box((x+s*2.05,1.5,-.6),(.12,2.9,2.7),c,1) for s in(-1,1)];m.box((x,.65,.6),(2.6,1.1,.6),[(.62,.20,.18),(.16,.36,.56),(.20,.46,.32),(.66,.44,.18)][i],1);m.box((x,1.23,.6),(2.8,.07,.75),(.55,.40,.28),5);S(m,f'nc{i}',(x,3.05,1.02),3.7,.72);m.box((x,3.05,.96),(3.9,.82,.10),(.9,.9,.9),1)
        for q in range(4):m.box((x-1.2+q*.8,2.0,-1.80),(.62,.8,.03),[(.80,.30,.25),(.25,.45,.70),(.90,.80,.35),(.35,.55,.40)][(q+i)%4],1)
        m.quad((x-2.1,2.35,3.4),(x+2.1,2.35,3.4),(x+2.1,2.75,1.0),(x-2.1,2.75,1.0),[(.14,.34,.70),(.88,.50,.16),(.14,.34,.70),(.20,.52,.36)][i],1);m.quad((x+2.1,2.33,3.4),(x-2.1,2.33,3.4),(x-2.1,2.73,1.0),(x+2.1,2.73,1.0),(.16,.20,.30),1);[m.tube((x+s*2,0,3.3),(x+s*2,2.38,3.3),.04,(.74,.62,.40),5,0,5) for s in(-1,1)]
        for q in(-.8,.8):m.box((x+q,.44,2.2),(.44,.05,.44),[(.80,.16,.14),(.14,.36,.70)][i%2],1);m.box((x+q,.72,1.99),(.44,.50,.05),[(.80,.16,.14),(.14,.36,.70)][i%2],1);[m.box((x+q+a,.21,2.2+b),(.05,.42,.05),[(.80,.16,.14),(.14,.36,.70)][i%2],1) for a in(-.18,.18) for b in(-.18,.18)]
    m.quad((-8.6,3.75,1.0),(8.6,3.75,1.0),(8.6,3.05,-2.6),(-8.6,3.05,-2.6),(.58,.62,.66),13);return m
def bwall():
    m=M();m.box((0,1.,0),(6.,2.,.22),(.90,.86,.76),1);m.box((0,.3,0),(6.02,.6,.26),(.62,.28,.22),1);m.box((0,2.05,0),(6.05,.12,.34),(.62,.28,.22),1);m.box((2.9,1.1,0),(.34,2.2,.36),(.90,.86,.76),1);return m
def bgate():
    m=M()
    for s in(-1,1):m.box((s*7.6,3.2,0),(1.0,6.4,1.0),(.92,.89,.80),1);m.box((s*7.6,.6,0),(1.08,1.2,1.08),(.62,.28,.22),1)
    m.box((0,6.3,0),(16.6,1.9,.6),(.12,.34,.26),1);S(m,'nbus',(0,6.3,.32),14.6,1.75);S(m,'nbus',(0,6.3,-.32),14.6,1.75,pi);return m
def wires():
    m=M();r=np.random.default_rng(2)
    for x,y in((-1,8.28),(-.4,8.28),(.4,8.28),(1,8.28),(-.8,7.3),(-.2,7.3),(.5,7.3),(.1,6.7)):K.sag(m,(x,y,0),(x+r.normal()*.1,y+r.normal()*.1,-30),r.uniform(.7,1.8),.018,n=6)
    return m
def cross():
    m=M();r=np.random.default_rng(5)
    for i in range(5):K.sag(m,(0,8.2-i*.3,0),(-13.4,r.uniform(5,8.4),r.uniform(-8,8)),r.uniform(.4,1.3),.018,n=6)
    return m
def block():   # concrete blocks thrown down against the waves
    m=M();r=np.random.default_rng(8)
    for i in range(12):m.box((r.uniform(-3,3),.15+r.uniform(0,.35),r.uniform(-1.6,1.6)),(.62,.42,.62),tuple(np.array(CC)*r.uniform(.75,1.05)),1,0,Rm(r.uniform(0,3),r.uniform(-.5,.5),r.uniform(-.5,.5)))
    return m
def meshes(E):
    for k in range(6):a=NH[k];E.mesh(f'nh{k}',hotel(k).arr(),K.house(a[0],a[1],a[2],k+20,True,True,lod=1))
    E.mesh('hots',resort().arr(),K.hotel(bays=8,nf=6,d=17,seed=5,rail='glass',step=0,lod=1),dist=(330,))
    for k in range(3):E.mesh(f'rest{k}',rest(k).arr())
    for n,f in dict(rick=rick,van=van,bterm=terminal,bcount=counter,bwall=bwall,bgate=bgate,nwire=wires,nwirx=cross,mosq=mosque,owall=oldwall,tfen=tinfence,epolt=polet,tmast=mast,sheap=heap,dump=dump,dogs=dogs,stub=stub,nbord=hoarding,wshop=whiteshop,villa=villa,npool=pool,sgate=sgate,schl=school,hay=hay,ccb=block).items():E.mesh(n,f().arr())
CB=[((.96,.96,.97),(.86,.10,.12)),((.10,.42,.75),(.95,.95,.95)),((.93,.30,.12),(.98,.85,.25)),((.12,.55,.36),(.95,.95,.92)),((.85,.08,.16),(.96,.94,.9)),((.95,.95,.92),(.12,.45,.75)),((.60,.12,.40),(.95,.80,.25)),((.94,.92,.86),(.12,.50,.36))]
BUS=(-122.,-9.5,-1466.,-1334.)   # yard of the terminal
R0=np.random.default_rng(31)
def busstand(put,kill,trees):
    R=R0;x0,x1,z0,z1=BUS;put_=put;kill_=kill;trees_=trees   # laid out west of the road, then turned half round about (0,-1400): it lies east of it, on the right hand towards Alipur
    kill=lambda f,*a:kill_(lambda x,z:f(-x,-2800-z),*a);trees=lambda n,x,z,s:trees_(n,[-v for v in x],[-2800-v for v in z],s)
    def put(n,x,z,yaw=0.,s=1.,ca=(1,1,1),cb=(1,1,1),**k):x,z=np.broadcast_arrays(np.atleast_1d(np.asarray(x,float)),np.asarray(z,float));put_(n,-x,-2800-z,np.asarray(yaw,float)+pi,s,ca,cb,**k)
    kill(lambda x,z:(x>x0-9)&(x<-3.7)&(z>z0-8)&(z<z1+8),None,('epole','ewire'));kill(lambda x,z:(x>3.7)&(x<21)&(z>z0-4)&(z<z1+4),None,('epole','ewire'))
    G=(-1372.,-1430.)
    put('bterm',-110,-1400,pi/2);put('bgate',x1,G[0],pi/2);put('bgate',x1,G[1],pi/2);put('bcount',-15.5,-1401,pi/2);put('bcount',-21,-1452.5,pi);put('bcount',-21,-1347,0.)
    z=[v for v in np.arange(z0+3,z1,6) if min(abs(v-g) for g in G)>11 and not -1411<v<-1391];put('bwall',x1,z,pi/2)
    x=np.arange(x0+3,x1,6.);put('bwall',x,z0,0.);put('bwall',x,z1,0.);put('bwall',x0,np.arange(z0+3,z1,6.),pi/2)
    def bus(x,z,yaw):c=CB[R.integers(8)];put('bus',x,z,yaw+R.normal()*.03,1.,c[0],c[1])
    for x in np.arange(-92,-34,4.5):
        for z,yw in((-1455,0),(-1345,pi)):
            if R.random()<.8:bus(x+R.uniform(-.3,.3),z+R.uniform(-.8,.8),yw+(pi if R.random()<.15 else 0))
    for x in np.arange(-78,-44,4.6):
        if R.random()<.62:bus(x,-1391+R.uniform(-1.5,1.5),.0)
        if R.random()<.5:bus(x,-1412+R.uniform(-1.5,1.5),pi)
    for i in range(9):c=W.RICK[i%4];put('erick',-30+R.uniform(-5,5),[-1384,-1418,-1389][i%3]+i*1.3-5,R.uniform(0,TAU),1.,c[0],c[1])
    for i in range(6):c=W.RICK[(i+1)%4];put('rick' if i%2 else 'van',-6.9+R.uniform(-.4,.3),-1385-i*4.4,R.choice([0,pi])+R.normal()*.2,1.,c[0],c[1])
    for i in range(7):put('moto',-33-i*1.1,-1437+R.uniform(-.3,.3),.3+R.normal()*.1,1.,W.CARC[i])
    for i,z in enumerate(np.arange(z1-4,z0+4,-7.2)):put(f'tshop{(i*5+2)%12}',12.2+R.uniform(0,.6),z,-pi/2+R.normal()*.03,1.,[(.62,.70,.74),(.30,.46,.64),(.60,.42,.32),(.72,.74,.72)][i%4],[(.70,.76,.80),(.58,.34,.25),(.46,.30,.25)][i%3])
    for z in(-1356,-1395,-1424):bus(8.4,z,0.)
    put('drums',[-19,-24],[-1388,-1442]);put('trash',R.uniform(-100,-14,16),R.uniform(-1460,-1340,16),R.uniform(0,6,16),.4);put('lamp1',[-60,-60,-24],[-1370,-1432,-1400],[0,0,pi]);put('bin3',-104,-1420)
    for x,z in((-98,-1462),(-116,-1342),(-116,-1460),(-128,-1370),(-128,-1400),(-128,-1432),(-60,-1470),(-90,-1331)):trees(['mango0','rain1','palm1'],[x],[z],(.7,1.))
BFOLK=[('shirt tee saree salwar panjabi boy lungi','stand phone talk',(-103,-98),(-1420,-1380),24),('shirt tee saree salwar lungi','stand phone talk',(-34,-20),(-1412,-1390),16),('shirt lungi tee panjabi','stand talk phone',(-9,-4.6),(-1440,-1362),18),('shirt tee lungi','stand talk point',(-90,-40),(-1382,-1366),16),('shirt tee lungi saree','stand talk',(-90,-40),(-1437,-1421),14),('lungi shirt','stand talk',(6,8),(-1450,-1340),12)]
BWALK=[(-95,-20,-1374),(-95,-20,-1378),(-92,-24,-1428),(-90,-22,-1431),(-60,-12,-1370)]
BFOLK=[(a,b,(-x[1],-x[0]),(-2800-z[1],-2800-z[0]),n) for a,b,x,z,n in BFOLK];BWALK=[(-b,-a,-2800-z) for a,b,z in BWALK]
# ------------------------------------------------------------------ the town
def bez(P,n=16):P=np.array(P,float);t=np.linspace(0,1,n+1)[:,None];return P[0]*(1-t)**3+3*P[1]*t*(1-t)**2+3*P[2]*t*t*(1-t)+P[3]*t**3
CZ,RZ=-230.,-360.   # the embankment road through the crossroads; the Rakhine market road, a little inland of it, that becomes the Panjupara road
RW=bez([(-16,CZ),(-105,CZ),(-105,-118),(-215,-118)])   # west: down to the sea at once, then dead straight to Lembur bon (the same curves stand in kuakata.js)
RE=bez([(1150,CZ),(1330,CZ),(1330,-118),(1510,-118)])   # east: straight along the embankment, then on by the marine drive
JX=1180.;RN=bez([(JX,RZ),(1330,RZ),(1330,-480),(1480,-480)])   # from the three-road corner to Mishripara
def near(P,x,z):
    x,z=np.asarray(x,float),np.asarray(z,float);d=np.full(x.shape,1e9)
    for a,b in zip(P[:-1],P[1:]):v=b-a;t=np.clip(((x-a[0])*v[0]+(z-a[1])*v[1])/(v@v),0,1);d=np.minimum(d,np.hypot(x-a[0]-t*v[0],z-a[1]-t*v[1]))
    return d
def mosque():
    m=M();G=(.10,.46,.34);m.box((0,2.1,0),(11,4.2,9),(.95,.94,.88),1);m.box((0,4.3,0),(11.8,.3,9.8),G,1);m.box((0,.3,0),(11.2,.6,9.2),G,1);m.box((0,.12,6),(11.4,.24,3.4),(.78,.74,.68),7)
    m.lathe([(2.5,4.4),(2.6,5.0),(2.35,6.0),(1.6,6.9),(.6,7.5),(.08,7.9)],G,3,0,20);m.lathe([(.08,7.8),(.16,8.1),(.05,8.5),(.0,9.)],(.95,.78,.25),16,0,8)
    for s in(-1,1):
        m.box((s*5.3,3.1,4.3),(.8,6.2,.8),(.95,.94,.88),1);m.lathe([(.6,6.2),(.55,6.7),(.05,7.4)],G,3,0,10,(s*5.3,0,4.3))
        for x in(2.6,4.):m.box((s*x-.0,2.0,4.53),(1.0,1.9,.06),(.18,.30,.32),2);m.lathe([(.5,0),(.5,.05)],G,1,0,10,(s*x,2.95,4.53))
        for z in(-2.5,0,2.5):m.box((s*5.53,2.1,z),(.06,1.7,1.),(.18,.30,.32),2)
    m.box((0,1.5,4.54),(1.7,2.8,.06),(.36,.22,.14),5);m.box((0,5.,4.6),(5.2,.95,.10),G,1);S(m,'nmsj',(0,5.,4.67),5.,.88)
    m.box((8.2,5.,-2),(1.7,10.,1.7),(.95,.94,.88),1)
    for y in(4.,7.,10.):m.box((8.2,y,-2),(2.3,.24,2.3),G,1)
    m.lathe([(1.1,10.1),(1.15,10.7),(.7,11.6),(.05,12.4)],G,3,0,14,(8.2,0,-2));[m.lathe([(.05,0),(.30,.5)],(.75,.76,.78),3,0,8,(8.2+a,8.6,-2+b)) for a,b in((1.1,0),(-1.1,0))]
    return m
def school():
    m=M();w=26.;m.box((0,1.8,-1),(w,3.6,6),(.92,.80,.56),1);m.box((0,.35,2.02),(w,.7,.06),(.55,.20,.16),1);m.box((0,.1,3.2),(w+.6,.2,3.),(.74,.70,.64),7)
    m.quad((-w/2-.6,3.2,5.0),(w/2+.6,3.2,5.0),(w/2+.6,4.7,-1),(-w/2-.6,4.7,-1),(.66,.40,.30),13);m.quad((w/2+.6,3.2,-5.0),(-w/2-.6,3.2,-5.0),(-w/2-.6,4.7,-1),(w/2+.6,4.7,-1),(.60,.38,.30),13);m.quad((w/2+.6,3.18,5.),(-w/2-.6,3.18,5.),(-w/2-.6,4.68,-1),(w/2+.6,4.68,-1),(.4,.32,.28),13)
    for x in np.linspace(-w/2+.3,w/2-.3,8):m.box((x,1.65,4.5),(.26,3.3,.26),(.95,.93,.86),1)
    for i,x in enumerate(np.linspace(-11,11,9)):m.box((x,1.3 if i%3==1 else 1.9,2.04),(1.1,2.4 if i%3==1 else 1.2,.06),(.20,.38,.50),5)
    m.box((0,3.75,4.9),(9.,.95,.10),(.9,.9,.9),1);S(m,'nscl',(0,3.75,4.96),8.8,.86);m.lathe([(.55,0),(.55,.22),(.36,.22),(.36,.42),(.05,.42)],(.90,.88,.84),1,0,12)if 0 else None;fx,fz=9.6,7.2;m.box((fx,.14,fz),(1.0,.28,1.0),(.90,.88,.84),1);m.box((fx,.36,fz),(.6,.18,.6),(.55,.20,.16),1);m.tube((fx,0,fz),(fx,6.9,fz),.045,STL,3,0,8)
    for q in(1,-1):   # green with the red disc a little toward the pole, seen from both sides
        A,B_=(fx+.05,fx+1.85) if q>0 else (fx+1.85,fx+.05);m.quad((A,5.7,fz+.006*q),(B_,5.7,fz+.006*q),(B_,6.78,fz+.006*q),(A,6.78,fz+.006*q),(0,.42,.30),1);cx,cy,R_,n=fx+.86,6.24,.36,20
        for i in range(0,n,2):
            P=lambda k:(cx+R_*math.cos(2*pi*k/n)*q,cy+R_*math.sin(2*pi*k/n),fz+.014*q);m.quad((cx,cy,fz+.014*q),P(i),P(i+1),P(i+2),(.95,.16,.25),1)
    return m
def oldwall():   # 8 m of an unfinished brick wall, concrete posts with bare rods (after the owner's photograph)
    m=M();r=np.random.default_rng(3);BR=(.62,.40,.33);m.box((0,.62,0),(8.,1.05,.22),BR,7);m.box((0,.10,0),(8.,.22,.34),(.52,.50,.47),1);m.box((0,1.17,0),(8.,.06,.26),(.42,.36,.33),1)
    for x,h in((-3.9,2.7),(-1.3,2.3),(1.3,2.45)):m.box((x,h/2,0),(.34,h,.34),(.50,.49,.47),1);[m.tube((x+a,h,b),(x+a*1.3,h+r.uniform(.25,.5),b),.012,(.45,.26,.18),1,0,4) for a in(-.09,.09) for b in(-.09,.09)]
    for i in range(7):m.add(K.shrub(i%5,(1,6,1)[i%3],.55,.45,12),r.uniform(-3.7,3.7),0,.42,0,r.uniform(.7,1.1))
    return m
def tinfence():   # patched sheets of old corrugated iron leaning on one another, 8 m
    m=M();r=np.random.default_rng(7);x=-4.
    while x<4:
        w=r.uniform(.55,1.0);h=r.uniform(1.75,2.35);t=r.normal()*.10;l=r.normal()*.05;c=[(.62,.65,.68),(.54,.57,.60),(.70,.72,.74),(.50,.36,.29),(.44,.47,.50),(.84,.84,.80)][r.integers(6)];z=r.uniform(-.05,.05);A=[(x+l,.05,z),(x+w+l,.05,z),(x+w,h+r.uniform(-.1,.1),z-t),(x,h,z-t)];m.quad(*A,c,13);m.quad(A[1],A[0],A[3],A[2],tuple(v*.7 for v in c),13)
        if r.random()<.45:y=r.uniform(.2,1.1);m.quad((x+.08,y,z+.03),(x+w*.8,y,z+.03),(x+w*.8,y+.6,z+.02),(x+.08,y+.6,z+.02),(.56,.33,.23),13)
        x+=w*r.uniform(.86,.98)
    for x in np.arange(-3.8,4,1.9):m.tube((x,0,-.14),(x+.05,2.3,-.2),.05,(.55,.44,.32),5,0,5)
    for i in range(6):m.add(K.shrub(i%5,1,.5,.35,10),r.uniform(-3.7,3.7),0,.45,0,r.uniform(.6,1.))
    return m
def polet():   # pole with two transformers, coils of cable and a street light
    m=M();m.a.append(np.asarray(K.pole_old().arr()).copy())
    for s,y in((-1,6.9),(1,6.2)):m.tube((s*.42,y,.1),(s*.42,y+1.0,.1),.27,(.80,.81,.80),3,0,14,cap=True);m.tube((s*.42,y+1.0,.1),(s*.42,y+1.3,.1),.05,(.35,.25,.2),1,0,6)
    for y,q in((4.3,.17),(3.7,.21),(3.5,.16)):A=np.linspace(0,TAU,13);[m.tube((q*math.cos(a)*.5+.18,y+q*math.sin(a),.17+j*.03),(q*math.cos(b)*.5+.18,y+q*math.sin(b),.17+j*.03),.022,DK,1,0,4) for j in(0,1) for a,b in zip(A[:-1],A[1:])]
    m.tube((0,5.2,0),(0,5.7,1.7),.035,(.6,.6,.62),3,0,6);m.box((0,5.72,1.9),(.22,.07,.6),(.75,.76,.78),3);m.box((0,5.68,1.9),(.16,.02,.45),(1,.95,.8),15);return m
def mast():   # tall lattice tower, red and white, wider at the foot
    m=M();H=46.;n=15;w=lambda y:.75+4.0*(1-y/H)**1.8;c=lambda i:(.84,.40,.38) if i%2 else(.90,.90,.90)
    for i in range(n):
        a,b=H*i/n,H*(i+1)/n
        for sx,sz in((1,1),(1,-1),(-1,-1),(-1,1)):
            tx,tz=(-sx,sz) if sx*sz>0 else(sx,-sz);m.tube((sx*w(a),a,sz*w(a)),(sx*w(b),b,sz*w(b)),.11,c(i),3,0,4);m.tube((sx*w(a),a,sz*w(a)),(tx*w(b),b,tz*w(b)),.05,c(i),3,0,3);m.tube((tx*w(a),a,tz*w(a)),(sx*w(b),b,sz*w(b)),.05,c(i),3,0,3);m.tube((sx*w(b),b,sz*w(b)),(tx*w(b),b,tz*w(b)),.06,c(i),3,0,3)
        if i in(6,9,11,13,14):m.box((0,b,0),(w(b)*2+1.4,.12,w(b)*2+1.4),(.84,.50,.46),3)
    for a in range(4):m.box((1.0*math.cos(a*1.57),H-2.4,1.0*math.sin(a*1.57)),(.3,2.4,.3),(.93,.93,.93),1)
    return m
def heap():   # sand tipped beside the road, a blue sheet under it
    m=M();r=np.random.default_rng(2);n=22;R_=[2.9,2.2,1.4,.6,0];Y=[0,.55,1.15,1.6,1.72];P=[[(q*(1+.10*math.sin(3*a+1)+.06*math.sin(5*a))*math.cos(a)*1.35,y,q*(1+.10*math.sin(3*a+1))*math.sin(a)) for a in np.linspace(0,TAU,n+1)[:-1]] for q,y in zip(R_,Y)]
    for A,B_ in zip(P[:-1],P[1:]):
        for i in range(n):j=(i+1)%n;m.quad(A[j],A[i],B_[i],B_[j],(.80,.66,.48),10)
    m.quad((-4.4,.03,1.6),(-1.6,.03,3.0),(-1.2,.05,1.6),(-3.6,.05,.4),(.10,.32,.82),1);return m
def dump():   # rubbish thrown down by the road
    m=M();r=np.random.default_rng(9)
    for i in range(90):q=r.uniform(0,TAU);d=2.6*r.random()**.6;h=.45*(1-d/2.8);c=[(.88,.88,.86),(.20,.42,.75),(.80,.25,.28),(.85,.80,.55),(.22,.22,.22),(.30,.55,.35),(.70,.70,.72),(.35,.30,.26)][r.integers(8)];m.box((d*math.cos(q)*1.3,h*r.uniform(.4,1)+.04,d*math.sin(q)),(r.uniform(.12,.38),.04,r.uniform(.1,.3)),c,1,0,Rm(r.uniform(0,6),r.uniform(-.6,.6),r.uniform(-.6,.6)))
    return m
def dogs():   # two brown puppies
    m=M();B_=(.70,.46,.24)
    for x,z,yaw in((0,0,.3),(.75,.25,1.5)):
        d=M();d.loft([[(q*math.cos(a),.30+q*math.sin(a)*.9,t) for a in np.linspace(0,TAU,9)[:-1]] for t,q in((-.24,.03),(-.20,.085),(0,.095),(.16,.10),(.24,.05))],B_,1);d.ball((0,.42,.30),.085,B_,1,0,8);d.lathe([(.045,0),(.03,.09)],B_,1,0,7,(0,.36,.37));d.ball((0,.405,.41),.02,DK,1,0,5)
        for s in(-1,1):d.box((s*.055,.50,.28),(.05,.08,.02),(.55,.34,.18),1);d.ball((s*.03,.44,.375),.012,DK,1,0,4);[d.tube((s*.06,.28,q),(s*.065,0,q+.01),.024,B_,1,0,5) for q in(-.16,.15)]
        d.tube((0,.34,-.22),(0,.50,-.33),.02,B_,1,0,5);d.tube((0,.50,-.33),(0,.56,-.25),.018,B_,1,0,5);m.add(d,x,0,z,yaw)
    return m
def stub():   # harvested rice, dry stalks
    m=M();r=np.random.default_rng(12)
    for i in range(760):x,z=round(r.uniform(-8,8)/.32)*.32+r.normal()*.05,r.uniform(-5,5);h=r.uniform(.14,.30);a=r.uniform(0,3.1);dx,dz=.030*math.cos(a),.030*math.sin(a);c=[(.86,.74,.46),(.78,.66,.40),(.92,.82,.56)][i%3];q=[(x-dx,0,z-dz),(x+dx,0,z+dz),(x+dx*1.4,h,z+dz*1.4),(x-dx*1.4,h,z-dz*1.4)];m.quad(*q,c,1);m.quad(q[1],q[0],q[3],q[2],c,1)
    return m
def hoarding():
    m=M()
    for s in(-1,1):m.tube((s*1.0,0,0),(s*1.0,1.1,0),.07,(.10,.42,.26),1,0,7);m.tube((s*1.0,1.1,0),(s*1.0,4.2,0),.07,(.80,.16,.14),1,0,7)
    m.box((0,3.2,0),(2.5,1.9,.08),(.8,.8,.8),1);S(m,'nbb',(0,3.2,.05),2.44,1.84);S(m,'nbb',(0,3.2,-.05),2.44,1.84,pi);return m
def whiteshop():   # low whitewashed shop under rusty tin, a porch on crooked posts
    m=M();m.box((0,1.35,0),(8.,2.7,4.2),(.86,.87,.84),22);m.box((0,.14,.9),(8.6,.28,6.6),(.66,.63,.57),7);m.quad((-4.6,2.2,3.9),(4.6,2.2,3.9),(4.6,3.5,-2.7),(-4.6,3.5,-2.7),(.70,.72,.73),13);m.quad((4.6,2.18,3.9),(-4.6,2.18,3.9),(-4.6,3.48,-2.7),(4.6,3.48,-2.7),(.40,.36,.33),13)
    for x,w in((-3.2,1.4),(-.4,.9),(2.3,1.7)):m.quad((x,2.23,3.9),(x+w,2.23,3.9),(x+w,3.02,0),(x,3.02,0),(.60,.32,.22),13)
    for x in(-4,-1.4,1.3,4):m.tube((x,0,3.6),(x+.08,2.25,3.6),.07,(.42,.36,.30),5,0,6)
    m.box((-1.9,1.5,2.12),(2.6,1.5,.06),(.16,.14,.13),5);m.box((2.0,1.2,2.12),(1.0,2.2,.06),(.30,.36,.42),13);m.box((-1.9,.65,2.4),(2.8,.7,.5),(.50,.34,.22),5);return m
def resort():   # six storeys, seen across the lawn
    m=M();m.a.append(np.asarray(K.hotel(bays=8,nf=6,d=17,seed=5,rail='glass',step=0,name=None)).copy());a=m.a[0];H=float(a[:,1].max());m.box((0,4.35,17/2+5.3),(13.5,1.35,.10),(.9,.9,.9),1);S(m,'nsik',(0,4.35,17/2+5.37),13.2,1.25);return m
def rest(k):   # open eating house on the way to the sea: tables, a stove in front
    m=M();w,d=9.,8.;r=np.random.default_rng(k+40);c=[(.86,.52,.24),(.24,.50,.62),(.72,.24,.22)][k];m.box((0,.10,.4),(w+.4,.2,d+1.6),(.70,.66,.60),7);m.box((0,1.5,-d/2),(w,3.,.12),(.90,.84,.70),1);[m.box((s*w/2,1.5,-1),(.12,3.,d-2),(.90,.84,.70),1) for s in(-1,1)]
    for x in(-4.3,-1.5,1.5,4.3):m.tube((x,0,d/2),(x,3.,d/2),.07,BAM_,5,0,6)
    m.quad((-w/2-.5,2.75,d/2+1.5),(w/2+.5,2.75,d/2+1.5),(w/2+.5,3.9,-d/2-.4),(-w/2-.5,3.9,-d/2-.4),(1,1,1),13,2);m.quad((w/2+.5,2.73,d/2+1.5),(-w/2-.5,2.73,d/2+1.5),(-w/2-.5,3.88,-d/2-.4),(w/2+.5,3.88,-d/2-.4),(.42,.38,.34),13)
    m.box((0,3.35,d/2+1.2),(6.4,.98,.10),(.9,.9,.9),1);S(m,('nh3','ts8','ts9')[k],(0,3.35,d/2+1.26),6.3 if k==0 else 4.7,.92)
    for x in(-2.9,0,2.9):
        for z in(-1.9,.7):
            m.box((x,.95,z),(1.5,.06,.8),c,1);[m.tube((x+a,.2,z+b),(x+a,.93,z+b),.03,STL,3,0,4) for a in(-.65,.65) for b in(-.32,.32)];m.lathe([(.09,.98),(.09,1.18)],(.75,.85,.92),3,0,7,(x+.3,0,z))
            for a in(-.42,.42):
                for b in(-.75,.75):m.box((x+a,.62,z+b),(.38,.05,.38),[(.78,.16,.14),(.14,.34,.66),(.12,.48,.34)][k],1);m.box((x+a,.88,z+b*1.24),(.38,.46,.04),[(.78,.16,.14),(.14,.34,.66),(.12,.48,.34)][k],1);[m.box((x+a+u,.40,z+b+v),(.04,.42,.04),(.3,.3,.32),1) for u in(-.15,.15) for v in(-.15,.15)]
    m.box((-3.1,.75,d/2+.5),(2.2,1.1,.9),(.52,.46,.42),7)
    for x in(-3.7,-2.6):m.lathe([(.30,1.3),(.36,1.55),(.33,1.62),(0,1.45)],(.25,.25,.26),3,0,12,(x,0,d/2+.5))
    m.box((2.9,.70,d/2+.5),(2.4,1.0,.8),(.85,.87,.88),3)
    for i in range(8):m.ball((1.95+i*.27,1.27,d/2+.5),.11,[(.92,.60,.26),(.80,.36,.20),(.95,.82,.45)][i%3],1,0,6,.07)
    return m
BAM_=(.74,.62,.40)
def villa():
    m=M();W_=(.95,.93,.88);m.box((0,1.7,0),(9,3.4,8),W_,1);m.box((1.2,5.0,-.6),(6.6,3.2,6.6),W_,1);m.box((0,3.45,0),(9.6,.18,8.8),(.62,.30,.22),1);g=M();K.gable(g,7.2,7.2,6.6,1.8,.7,(.68,.28,.20),13);m.add(g,1.2,0,-.6)
    for x in(-2.6,.6,3.2):m.box((x,1.6,4.03),(1.7,2.2,.06),(.22,.34,.38),2)
    for x in(-.4,2.8):m.box((x,5.1,2.73),(1.7,1.6,.06),(.22,.34,.38),2)
    for y in(4.0,4.5):m.tube((-4.4,y,4.2),(4.4,y,4.2),.03,STL,3,0,5)
    for x in np.linspace(-4.4,4.4,8):m.tube((x,3.5,4.2),(x,4.5,4.2),.025,STL,3,0,4)
    m.box((0,.08,8),(8.4,.16,6.4),(.86,.80,.70),7);m.box((0,.17,8),(6,.05,3.6),(1,1,1),12,faces='Y');m.box((0,.13,8),(6.3,.12,3.9),(.94,.95,.95),1,faces='xXzZ');return m
def pool():
    m=M();m.box((0,.08,0),(26,.16,15),(.88,.82,.72),7);m.box((0,.19,0),(18,.04,8),(1,1,1),12,faces='Y');[m.box((x,.16,z),sz,(.95,.96,.96),1) for x,z,sz in((0,4.15,(18.6,.18,.3)),(0,-4.15,(18.6,.18,.3)),(9.15,0,(.3,.18,8.6)),(-9.15,0,(.3,.18,8.6)))]
    for s in(-1,1):m.tube((s*.3+8.6,.1,1.2),(s*.3+8.6,1.0,1.2),.025,STL,3,0,5)
    return m
def sgate():
    m=M()
    for s in(-1,1):m.box((s*5.2,2.3,0),(1.1,4.6,1.1),(.90,.86,.76),1);m.box((s*5.2,4.75,0),(1.5,.3,1.5),(.62,.30,.22),1);m.box((s*8.4,1.1,0),(5.4,2.2,.3),(.90,.86,.76),1)
    m.box((0,5.4,0),(12.4,1.5,.5),(.10,.32,.30),1);S(m,'nsik',(0,5.4,.27),11.4,1.3);S(m,'nsik',(0,5.4,-.27),11.4,1.3,pi);m.box((7.4,1.5,-2.6),(2.6,3.,2.6),(.94,.92,.86),1);m.box((7.4,3.1,-2.6),(3.2,.2,3.2),(.62,.30,.22),1);return m
def hay():
    m=M();m.lathe([(1.5,0),(1.7,.9),(1.45,2.0),(.7,3.0),(.08,3.6)],(.86,.70,.36),10,0,14);m.tube((0,3.4,0),(0,4.1,0),.05,(.7,.6,.4),5,0,5);return m
TR=lambda x,z:(np.abs(x)<906)&(z>-1254)&(z<30)
SH=345.   # in the real town the Rakhine quarter lies east of the crossroads; the modern set has it in the west
QO=(-312.,-172.,-646.,-498.);SZQ=120.;QR=(QO[0]+SH,QO[1]+SH,QO[2]+SZQ,QO[3]+SZQ)   # temple, well, old boat, market
HL=((-345,0,-360),(-345,0,-480),(-345,345,-600),(-345,345,-720));VL=((-330,-130),(-150,-140),(150,CZ),(330,CZ))   # brick lanes
FK=[];WK=[]
def build(B,E):
    """instances of the present-day town, made from the finished modern set"""
    terra.NOW=True;R=np.random.default_rng(64);B={n:a.copy() for n,a in B.items()};hg=terra.hgt
    keep=('temple','pagoda','well','shed','jetty')
    for n in list(B):
        a=B[n];x,z=a[:,3],a[:,11];w=~TR(x,z)
        if n.startswith(keep):w[:]=True
        if n=='fishboat':w|=z<-500
        if n[:2] in('st','sv') and n[2:].isdigit():w|=(x>QO[0])&(x<QO[1])&(z>QO[2])&(z<QO[3])
        if n.startswith(('rain','mango','palm','banana','jhau','krish')) and n!='rainu':w|=TR(x,z)&(np.abs(x)>345)&(z<-135)&(n[:4]!='kris')
        if n.startswith('jhau'):w|=TR(x,z)&(np.abs(x)>640)
        if n[:2]!='ka' and n not in('wat','kbridge','fbridge','hbridge'):
            veg=n.startswith(('rain','mango','palm','banana','jhau','krish','sh_','tuft'))
            g=6.4 if veg else 11
            for P_ in(RW,RE,RN,np.array([(0,CZ),(1150,CZ)]),np.array([(0,RZ),(JX,RZ)]),np.array([(JX,RZ),(JX,CZ)]),np.array([(1480,-480),(1656,-480)])):w&=near(P_,x,z)>g
            if n not in('rack','fishboat','watchtower','jetty','geobag'):w&=~((x<-45)&(x>-1772)&(z>-108.5)&(z<-64))
        mar=(np.abs(z+118)<16)&(np.abs(x)>690)
        if n.startswith(('lamp','mrail','bench','sh_','kerb','bin','sg_')):w&=~mar
        if n in('viewdeck','lifetower','sg_ganga','sg_lebu','sg_eco'):w[:]=False
        if n=='jetty':w&=np.abs(x)>-1
        if n[0]=='z' and n!='zero':w[:]=False
        if n=='krish0' or n[:4]=='kris':w&=~mar
        a=a[w].copy();x,z=a[:,3],a[:,11];q=(x>QO[0]-1)&(x<QO[1]+1)&(z>QO[2])&(z<QO[3])
        if n.startswith(('temple','pagoda','well','shed','fishboat')) or n[:2] in('st','sv') and n[2:].isdigit():a[q,3]+=SH;a[q,11]+=SZQ
        B[n]=a
    def put(n,x,z,yaw=0.,s=1.,ca=(1,1,1),cb=(1,1,1),y=None,**k):
        x,z=np.broadcast_arrays(np.atleast_1d(np.asarray(x,float)),np.asarray(z,float));r=W.IV(x,hg(x,z) if y is None else np.broadcast_to(y,x.shape),z,yaw,s,ca,cb,**k);B[n]=np.concatenate([B[n],r]) if n in B else r
    def trees(ks,x,z,s=(.7,1.1)):
        for u,v in zip(np.atleast_1d(x),np.atleast_1d(z)):put(ks[R.integers(len(ks))],u,v,R.uniform(0,TAU),R.uniform(*s),W.GRN(1))
    OC=[];pick=lambda L:L[R.integers(len(L))]
    road=[(-6.6,6.6,-1262,-60),(-16,1156,CZ-6,CZ+6),(0,JX+6,RZ-6,RZ+6),(JX-6,JX+6,RZ,CZ),(1474,1660,-487,-473),QR,(-9,9,-140,0),(QR[0]+40,QR[1],-380,-366),(-700,700,-97,-60)]+[(a,b,z-2.9,z+2.9) for a,b,z in HL]+[(x-2.9,x+2.9,-760,z) for x,z in VL]
    for P_ in(RW,RE,RN):
        for a,b in zip(P_[:-1],P_[1:]):road.append((min(a[0],b[0])-5,max(a[0],b[0])+5,min(a[1],b[1])-6,max(a[1],b[1])+6))
    for a,b in zip(RW[:-1],RW[1:]):
        if b[0]<-45:road.append((b[0],a[0],max(a[1],b[1]),-60))   # seaward of the west road: nothing but concrete
    road.append((-1772,-215,-124,-60))
    def ok(b,g=.35):return not any(b[0]<q[1]+g and b[1]>q[0]-g and b[2]<q[3]+g and b[3]>q[2]-g for q in OC) and not any(b[0]<q[1] and b[1]>q[0] and b[2]<q[3] and b[3]>q[2] for q in road)
    WAL=[(.80,.76,.66),(.74,.68,.55),(.68,.72,.72),(.84,.70,.56),(.76,.78,.66),(.86,.82,.74),(.62,.72,.76),(.84,.62,.52),(.70,.76,.62),(.90,.86,.70)];TRM=[(.55,.35,.28),(.35,.45,.48),(.62,.58,.5),(.30,.50,.44),(.70,.52,.28)]
    TW=[(.62,.70,.74),(.56,.60,.62),(.30,.46,.64),(.60,.42,.32),(.72,.74,.72),(.36,.54,.50)];RF=[(.70,.76,.80),(.60,.66,.72),(.58,.34,.25),(.46,.30,.25),(.80,.82,.82),(.42,.54,.70)]
    SZ=dict(nh=[(a[0]+.9,a[1]+3.2) for a in NH],hs=[(11,12.6),(13,13.6),(10,12.6),(14,13.6),(12,14.6)],old=[(11,12.8),(13,13.8),(10,12.8),(14,13.8),(12,14.8)],hot=[(28,26),(24.5,28),(32,27),(28,26)],tshop=[(6.6,8.2)]*12,thome=[(8.4,9.4),(9.6,10),(7.6,9),(9,10)],rest=[(9.8,11)]*3)
    def b_(n,x,z,yaw,s=1.):   # stand a building; its front (+z) looks along yaw
        q=n.rstrip('0123456789');w,d=SZ[q][int(n[len(q):])];w*=s;d*=s;c=abs(math.cos(yaw))>.7;hx,hz=(w/2,d/2) if c else(d/2,w/2);b=(x-hx,x+hx,z-hz,z+hz)
        if not ok(b):return False
        OC.append(b);a,t=(pick(TW),pick(RF)) if q in('tshop','thome','rest') else(pick(WAL),pick(TRM));put(n,x,z,yaw+(0 if q=='hot' else R.normal()*.035),s,a,t);return True
    def front(line,axis,sgn,a0,a1,mix,near,jit=1.6,gap=(.2,1.4),skip=.0):
        """a row of buildings along a road; line = the road's middle, near = distance from it to the fronts"""
        t=a0;st=1 if a1>a0 else -1;yaw={('x',1):-pi/2,('x',-1):pi/2,('z',1):pi,('z',-1):0.}[(axis,sgn)]
        while (a1-t)*st>4:
            q=pick(mix);n=f'{q}{R.integers(len(SZ[q]))}';s=R.uniform(.88,1.06) if q in('nh','hs','old') else 1.;w,d=SZ[q][int(n[len(q):])];w*=s;d*=s
            if R.random()<skip:t+=st*R.uniform(5,12);continue
            c=t+st*w/2;o=line+sgn*(near+d/2+R.uniform(0,jit) );f=b_(n,o,c,yaw,s) if axis=='x' else b_(n,c,o,yaw,s)
            t+=st*(w+R.uniform(*gap)) if f else st*1.5
    for n,x,z,yw in SIGN:   # keep the boards in view
        if TR(x,z):OC.append((x-2.,x+2.,z-1.3,z+1.3) if abs(math.cos(yw))>.7 else(x-1.3,x+1.3,z-2.,z+2.))
    big=['nh']*6+['tshop']*3+['old'];mid=['nh']*3+['tshop']*3+['hs','old','thome'];low=['thome']*4+['tshop']*2+['hs','old','nh'];inn=['nh']*7+['old','tshop']
    def res(n_,x,z,yw,w,d,**k):
        c=abs(math.cos(yw))>.7;hx,hz=(w/2,d/2) if c else(d/2,w/2);b=(x-hx,x+hx,z-hz,z+hz)
        if any(b[0]<q[1] and b[1]>q[0] and b[2]<q[3] and b[3]>q[2] for q in OC):return False
        OC.append(b);put(n_,x,z,yw,**k);return True
    SX=965.;OC.append((SX-63,SX+63,-352,-238));OC.append((JX-14,JX+14,RZ-6,RZ+16))
    # from the crossroads down to the sea: one or two hotels, otherwise small eating houses
    b_('nh1',-15.,-206,pi/2,.95);b_('nh4',15.2,-190,-pi/2,.95)
    for s in(-1,1):front(0,'x',s,-140,CZ+13,['rest','rest','tshop'],8.,1.,(.4,1.6))
    # hotels one can enter: along the west road looking out to sea, and by the crossroads
    n=0
    for x,z in((-64,-262),(-98,-240),(-132,-222),(-182,-150),(-216,-146),(-250,-146),(-290,-146),(34,-257),(68,-257),(104,-257),(196,-257),(236,-257),(290,-257),(192,-388),(226,-388),(262,-388),(300,-388),(-62,-398),(-110,-400),(60,-642),(-64,-640),(206,-300),(-230,-240)):
        for dz in(0,-3,-6,3,-10):
            if b_(f'hot{(n*3+1)%4}',x,z+dz,0.):n+=1;break
    print('hotels one can enter',n)
    for s in(-1,1):   # the main road inland, and the first stretch of the Rakhine market road with hotels on both sides
        front(0,'x',s,CZ-15,-350,big,7.4);front(0,'x',s,-372,-760,big,7.6,2.4);front(0,'x',s,-764,-1240,low,8.6,7,(1.,9.),.22)
        front(RZ,'z',s,17,336,inn,7.4,2.,(.2,2.5));front(CZ,'z',-1,s*17,340 if s>0 else -20,mid,7.4,2.,(.5,5.),.1)
    front(CZ,'z',1,17,340,['thome','tshop','thome'],9,8,(4,16),.4)
    # --- the thinly built Rakhine market - Panjupara road, after two photographs of it
    X9=1160.;near9=lambda x:SX-70<x<SX+70
    res('wshop',392,RZ+9.,pi,9.4,5.5);res('wshop',786,RZ-9.5,0.,9.4,5.5);res('tmast',470,RZ-51,0.,11,11)
    for x,s_,q,cw,ct in((430,-1,'nh2',(.74,.40,.31),(.22,.38,.70)),(560,1,'nh0',(.86,.88,.88),(.16,.32,.70)),(742,-1,'nh3',(.72,.38,.30),(.90,.88,.82)),(1070,-1,'nh2',(.88,.88,.84),(.18,.36,.70))):
        w,d=SZ['nh'][int(q[2])];res(q,x,RZ+s_*(22+d/2),pi if s_>0 else 0.,w,d,ca=cw,cb=ct)
    for s in(-1,1):   # homes set well back, one here and one there
        t=350.
        while t<X9:
            k=f'thome{R.integers(4)}';w,d=SZ['thome'][int(k[5])];dz=R.uniform(13,44);x=t+w/2
            if R.random()<.55:res(k,x,RZ+s*(dz+d/2),(pi if s>0 else 0.)+R.normal()*.12,w,d,ca=pick(TW),cb=pick(RF))
            t+=R.uniform(20,40)
    V=[]   # what stands along the verge, stretch by stretch
    for s in(-1,1):
        t=352. if s>0 else 348.;last=''
        while t<X9-10:
            q=R.choice(['owall','tfen','open','open','grove']);q='open' if q==last!='open' else q;q=('owall' if s<0 else 'tfen') if not last else q;last=q;n_=int(R.integers(2,5));L_=n_*8.
            if q in('owall','tfen'):
                for i in range(n_):
                    x=t+4+i*8
                    if x<X9-12 and res(q,x,RZ+s*7.6,pi if s>0 else 0.,7.6,.8):V.append((q,x,s))
            else:V.append((q,t+L_/2,s,L_))
            t+=L_+R.uniform(3,9)
    for v in V:
        x,s=v[1],v[2]
        if v[0]=='owall' or v[0]=='grove':   # coconut palms and shade trees crowd behind the wall
            for i in range(5 if v[0]=='owall' else 16):
                u=x+R.uniform(-4,4) if v[0]=='owall' else x+R.uniform(-.5,.5)*v[3];z=RZ+s*R.uniform(9.6 if v[0]=='owall' else 8.2,19)
                if ok((u-1,u+1,z-1,z+1),.1):trees(['palm0','palm1','palm2','palm0','rain1','mango0','banana'],u,z,(.7,1.12))
        elif v[0]=='tfen':
            for i in range(3):
                u,z=x+R.uniform(-4,4),RZ+s*R.uniform(9.4,13)
                if ok((u-1,u+1,z-1,z+1),.1):trees(['mango0','mango1','mango2','mango0','rain0'],u,z,(.85,1.2))
        else:   # a cut field, a haystack, sand, bananas at the edge
            for i in range(int(v[3]//15)+1):res('stub',x-v[3]/2+8+i*16,RZ+s*15.5,0.,15.5,9.6)
            if R.random()<.6:res(R.choice(['hay','sheap','dump','hay']),x+R.uniform(-.3,.3)*v[3],RZ+s*8.6,R.choice([0.,pi]),3.4,2.6)
            for i in range(4):
                u,z=x+R.uniform(-.5,.5)*v[3],RZ+s*R.uniform(8,26)
                if ok((u-.8,u+.8,z-.8,z+.8),.1):trees(['banana','banana','mango1','palm2'],u,z,(.7,1.1))
    for x,s in((376,1),(646,-1),(850,1)):res('dump',x,RZ+s*8.4,0.,4,3)
    for x,s in((390,-1),(700,1)):res('sheap',x,RZ+s*7.6,0. if s<0 else pi,5,4)
    for x,z,a in((366,RZ+3.6,2.),(520,RZ-4.4,.6),(720,RZ+4,4.),(1100,RZ-4.2,1.),(640,CZ+4.2,2.)):put('dogs',x,z,a)
    put('nbord',382.5,RZ+6.6,pi/2+.35);put('nbord',770,RZ-7.4,-pi/2-.3)
    for x in np.arange(350,1170,30.):put('epolt' if int(x/30)%3==0 else 'epole',x,RZ-6.6,pi/2+R.normal()*.05)
    put('nwire',np.arange(350,1140,30.),RZ-6.6,-pi/2)
    # the three-road corner at Panjupara: a handful of shops, battery cars and motorcycles waiting
    for x,z,yw in((JX-22,RZ-13,0.),(JX-14,RZ-13,0.),(JX-6,RZ-13.4,0.),(JX+2,RZ-13,0.),(JX+14,RZ+20,-pi/2),(JX+14,RZ+28,-pi/2),(JX-14,RZ+22,pi/2),(JX-14,RZ+30,pi/2)):b_(f'tshop{R.integers(12)}',x,z,yw)
    for i,(x,z,a) in enumerate(((JX-9,RZ+7,1.4),(JX-12,RZ+7.4,1.7),(JX+9.4,RZ+13,.2),(JX+9,RZ+17,.1),(JX-8.4,RZ+13,3.),(JX-24,RZ-7.4,1.5),(JX-20,RZ-7.2,1.6))):put('erick' if i%2==0 else 'moto',x,z,a,1.,*(W.RICK[i%4] if i%2==0 else(W.CARC[i%8],(1,1,1))))
    for t in range(1,15):   # and the road on to Mishripara
        for s in(-1,1):
            a,b=RN[t],RN[t+1];v=(b-a)/np.hypot(*(b-a));q=np.array([v[1],-v[0]]);x,z=a+q*s*R.uniform(9,13)
            if ok((x-1,x+1,z-1,z+1),.1):trees(['rain0','palm1','mango1','tal0','banana'],x,z,(.7,1.1))
            if t%4==1:x,z=(a+b)/2+q*s*R.uniform(20,28);b_(f'thome{R.integers(4)}',x,z,pick([0,pi]))
    # --- the east road on the embankment: a few homes and jungle on the sea side, Hossainpara inland
    res('schl',604,CZ-27,0.,28,22);res('mosq',470,CZ+27,pi,19,14)
    for s,p_,dz0,dz1 in((1,.55,11,60),(-1,.4,11,42)):
        t=352.
        while t<1145:
            k=f'thome{R.integers(4)}' if R.random()<.88 else f'tshop{R.integers(12)}';w,d=SZ[k.rstrip('0123456789')][0];x=t+w/2;dz=R.uniform(dz0,dz1) if k[:2]=='th' else 8.5
            if R.random()<p_:b_(k,x,CZ+s*(dz+d/2),pi if s>0 else 0.)
            t+=R.uniform(22,46)
    for i in range(1500):   # jungle between the road and the beach
        x,z=R.uniform(120,1500),-R.uniform(124,220)
        if R.random()<min(1,(x-60)/500) and ok((x-1.,x+1.,z-1.,z+1.),.1):trees(['rain0','rain1','rain2','mango0','mango1','jhau0','jhau1','palm0','palm1','banana','tal0'],x,z,(.65,1.15));(trees(['sh_green'],x+2,z+1.5,(1.,1.7)) if i%3==0 else None)
    for x in np.arange(352,1150,30.):put('epole',x,CZ-6.6,pi/2+R.normal()*.05)
    put('nwire',np.arange(352,1120,30.),CZ-6.6,-pi/2)
    for i in range(700):
        x=R.uniform(345,1165);z=(RZ if i%2 else CZ)+R.choice([-1,1])*R.uniform(5.6,50)
        if ok((x-.6,x+.6,z-.6,z+.6),.05):trees(['sh_green','tuft','tuft','sh_green'],x,z,(.6,1.3))
    for i in range(330):
        x=R.uniform(345,1165);z=(RZ-R.uniform(18,80)) if i%2 else R.uniform(RZ+18,CZ-16)
        if ok((x-1.1,x+1.1,z-1.1,z+1.1),.1):trees(['banana','mango0','mango1','palm0','palm1','palm2','rain0','rain1','tal0'],x,z,(.7,1.15))
    for i in range(16):x,z=R.uniform(380,1140),pick([RZ-R.uniform(20,50),CZ-R.uniform(14,40)]);res('hay',x,z,0.,3.4,3.4)
    # --- the resort between the two roads: a gate on either
    for n_ in list(B):
        a=B[n_];x,z=a[:,3],a[:,11]
        if n_ not in('epole','nwire','epolt') and n_[:2]!='ka':B[n_]=a[~((x>SX-62)&(x<SX+62)&(z<-237)&(z>-353))]
    put('sgate',SX,-240.5,0.);put('sgate',SX,-349.5,pi);put('hots',SX,-318,0.,1.,(.95,.92,.84),(.16,.46,.44));put('npool',SX+2,-284)
    for x in(SX-46,SX+46):
        for z in(-262,-289,-316):put('villa',x,z,pi/2 if x<SX else -pi/2,.92)
    put('slab',np.full(10,SX),np.arange(-244,-273,-3.),0.,1.,(1.1,1.05,.95),y=3.94);put('slab',[SX,SX+4,SX+9,SX+14,SX+18],[-346,-343.6,-341.4,-339.4,-337.4],0.,1.,(1.1,1.05,.95),y=3.94);put('slab',np.full(11,SX+20.5),np.arange(-334,-303,3.),0.,1.,(1.1,1.05,.95),y=3.94)
    x=np.r_[np.arange(SX-57,SX-12,6.),np.arange(SX+14,SX+60,6.)];put('bwall',x,-240.5);put('bwall',x,-349.5);z=np.arange(-244,-348,-6.);put('bwall',np.full(len(z),SX-60),z,pi/2);put('bwall',np.full(len(z),SX+60),z,pi/2)
    for s in(-1,1):
        z=np.arange(-246,-270,-7.);trees(['palm0','palm1'],np.full(len(z),SX+s*5.),z,(.8,1.));put('lamp_prom',np.full(3,SX+s*3.6),[-248,-258,-268]);trees(['sh_pink','sh_gold','sh_white','sh_red'],SX+s*R.uniform(7,28,24),-R.uniform(245,272,24),(.8,1.2));put('lounger',SX+2+s*np.array([10.6,11.8]),np.full(2,-284.),0.);put('umbrella',SX+2+s*11.2,-286.);trees(['mango0','palm2','rain0'],SX+s*R.uniform(26,56,5),-R.uniform(334,345,5),(.7,1.))
    put('car',[SX-22,SX-26,SX-30],[-338,-338,-338],0.,1.,(.92,.92,.93),(.92,.92,.93));put('cpost',np.arange(SX-84,SX+96,5.),CZ+9.)
    # the west road: posts along the edge, blocks at the foot of the slope, hardly anything inland
    x=np.arange(-1764,-214,7.);put('cpost',x,-112.6);x=np.arange(-1760,-60,5.3);put('ccb',x,-65+2.*np.sin(x*.06)+R.uniform(-1.4,1.4,len(x)),R.uniform(0,TAU,len(x)));x=np.arange(-1755,-60,11.);put('ccb',x+R.uniform(-3,3,len(x)),-61+R.uniform(-1.5,1.5,len(x)),R.uniform(0,TAU,len(x)),.9)
    for x in(-440,-452,-640,-800,-812,-1010,-1236,-1262,-1274,-1530):b_(f'tshop{6+R.integers(6)}',x,-133,0.)
    for x in(-462,-830,-1030,-1290,-1550):put(['erick','van','rick','moto'][int(-x)%4],x,-126.6,pi/2+R.normal()*.2,1.,*W.RICK[int(-x)%4]);put('bench',x+8,-110.4,0.)
    for i in range(150):
        x,z=-R.uniform(350,700),-R.uniform(128,215)
        if ok((x-1.1,x+1.1,z-1.1,z+1.1),.1):trees(['palm0','palm1','rain0','mango0','jhau0','jhau1','banana'],x,z,(.7,1.1))
    for a,b,z in HL:
        for s in(-1,1):
            for sx in(-1,1):
                if sx<0 or b>0:front(z,'z',s,sx*22,sx*340,['nh','nh','old','hs','thome','thome','tshop'],3.6,3.,(1.,9.),.25 if z>-500 else .4)
    for i in range(900):   # everything in between, no plan at all
        x=R.choice([-1,1])*R.uniform(16,340);z=-R.uniform(240,900) if i%3 else -R.uniform(240,520);q=pick(['thome','thome','hs','old','nh','thome']);n_=f'{q}{R.integers(len(SZ[q]))}'
        if R.random()<np.exp(-abs(x)/260):b_(n_,x,z,pick([0,pi/2,pi,-pi/2]),R.uniform(.8,1.))
    # stalls on the way down to the sand
    for s in(-1,1):
        for z,yw in((-116.5,0.),(-104.2,0.)):
            x=13.
            while x<(150 if s>0 else 42):b_(f'tshop{6+R.integers(6) if R.random()<.8 else R.integers(6)}',s*x,z,yw,1.);x+=R.uniform(6.8,8.2) if x<95 else R.uniform(9,18)
    x=np.arange(-300,301,1.9);z=-79+3.*np.sin(x*.05)+1.5*np.sin(x*.17);w=(x>7);put('geobag',x[w],z[w],R.uniform(-.3,.3,w.sum()),R.uniform(.9,1.1,w.sum()));put('geobag',x[w]+.9,z[w]+1.3,R.uniform(-.5,.5,w.sum()),1.)
    x=np.arange(12,290,6.4);put('ccb',x,-74.5+2.5*np.sin(x*.05)+R.uniform(-1,1,len(x)),R.uniform(0,TAU,len(x)))
    for i in range(9):x=R.uniform(20,300);put('drift',x,-71+R.uniform(-2,3),R.uniform(0,6),.9) if abs(x)>12 else None;put('roots',x,-70+R.uniform(-2,3),R.uniform(0,6),1.1) if abs(x)>12 else None
    for i in range(74):   # beds and umbrellas set down anywhere
        x=R.uniform(-150,150);z=R.uniform(-52,-30)
        if abs(x)<6:continue
        c=pick([((.86,.24,.20),(.96,.90,.80)),((.16,.42,.72),(.95,.92,.86)),((.95,.62,.14),(.30,.45,.70)),((.20,.55,.40),(.95,.90,.80))]);put('umbrella',x,z,R.uniform(0,1),1.,c[0],c[1]);[put('lounger',x+d,z+.6,R.uniform(-.2,.2),1.,c[1],c[0]) for d in(-.85,.85)]
    for i in range(12):put('fishboat',R.choice([-1,1])*R.uniform(90,320),R.uniform(-48,-22),R.uniform(0,TAU),R.uniform(1.,1.3),pick(WAL),pick(TRM))
    # poles leaning over the road, a tangle of wires
    z=np.arange(-150,-1235,-30.);put('epole',np.full(len(z),6.1),z,R.normal(size=len(z))*.04);put('nwire',np.full(len(z)-1,6.1),z[:-1]);put('nwirx',np.full(len(z[:22]),6.1),z[:22]);x=np.arange(20,340,30.);put('epole',x,RZ-6.6,pi/2);put('nwire',x,RZ-6.6,-pi/2);put('epole',x,CZ-6.6,pi/2);put('nwire',x,CZ-6.6,-pi/2)
    # crossroads: battery cars, vans and motorcycles left standing all over
    RK=lambda i:W.RICK[i%4]
    for i in range(60):
        a=pi/4+(i%4)*pi/2+R.uniform(-.42,.42);r=R.uniform(9.5,19);x,z=r*math.cos(a),CZ+r*math.sin(a);n_=pick(['erick','erick','van','rick','moto','moto']);b=(x-1.,x+1.,z-1.4,z+1.4)
        if any(b[0]<q[1] and b[1]>q[0] and b[2]<q[3] and b[3]>q[2] for q in OC) or abs(x)<6.9 or abs(z-CZ)<7.2 or x<-8 and z>CZ-4:continue
        OC.append(b);put(n_,x,z,R.uniform(0,TAU),1.,*(RK(i) if n_!='moto' else(W.CARC[i%8],(1,1,1))))
    for i in range(60):
        z=-R.uniform(250,1100);s=R.choice([-1,1]);n_=pick(['erick','van','rick','moto','moto'])
        if min(abs(z+v) for v in(230,360,480,600,720))<6:continue
        put(n_,s*R.uniform(6.1,6.6),z,(0 if s>0 else pi)+R.normal()*.22,1.,*(RK(i) if n_!='moto' else(W.CARC[i%8],(1,1,1))))
    for i,z in enumerate((-812,-828,-846,-902,-921,-1012)):c=CB[i];put('bus',[-1,1,-1][i%3]*6.5,z,0. if i%3==1 else pi,1.,c[0],c[1])
    for i in range(8):put(['erick','rick','van','moto'][i%4],R.choice([-1,1])*R.uniform(5,9.5),-R.uniform(126,140),R.uniform(0,TAU),1.,*RK(i))
    n=230;put('trash',R.choice([-1,1],n)*R.uniform(4.4,8,n),-R.uniform(110,1200,n),R.uniform(0,6,n),R.uniform(.28,.5,n),(.8,.76,.7));n=80;put('trash',R.uniform(-200,200,n),R.uniform(-96,-40,n),R.uniform(0,6,n),.4);put('drums',R.choice([-1,1],14)*7.2,-R.uniform(150,700,14));n=16;put('lamp1',np.full(n,-6.2),np.linspace(-165,-1200,n)+5,0.)
    # green between the houses, thick towards the edge of the town
    P=[]
    while len(P)<560:
        x,z=R.uniform(-345,345),-R.uniform(128,1245);p=.35 if abs(x)<120 and z>-760 else .9
        if R.random()<p and ok((x-1.1,x+1.1,z-1.1,z+1.1),.1):P.append((x,z))
    P=np.array(P);trees(['mango0','mango1','rain0','rain1','palm0','palm1','palm2','banana','banana','mango2'],P[:,0],P[:,1],(.55,1.));trees(['palm0','palm1','palm2','jhau0'],R.uniform(160,640,100),-R.uniform(97,125,100),(.8,1.1));trees(['jhau0','jhau1','jhau2'],R.uniform(330,640,140),-R.uniform(99,130,140),(.7,1.1))
    # signs of this town
    # the wild edge of every road: long grass, ferns and bushes in clumps, thick close to the asphalt, thinner further off
    RD=[(np.array([(345.,CZ),(1150,CZ)]),3.9,1),(RE,3.9,1),(np.array([(345.,RZ),(JX,RZ)]),3.7,1),(RN,3.7,1),(np.array([(1480.,-480),(1650,-480)]),3.7,1),(np.array([(JX,RZ),(JX,CZ)]),3.7,1),(np.array([(1510.,-118),(3880,-118)]),4.2,1),(np.array([(-330.,-118),(-2600,-118)]),4.2,-1),(np.array([(0.,-770),(0,-1250)]),4.4,1)]
    rg=np.random.default_rng(77);GX={k:[] for k in('gras','gras2','fern0','fern1','sh_green','tuft')}
    for Q,hw,both in RD:
        D_=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];t=0.
        while t<D_[-1]:
            j=min(len(D_)-2,int(np.searchsorted(D_,t,'right'))-1);v=(Q[j+1]-Q[j])/(D_[j+1]-D_[j]);c=Q[j]+v*(t-D_[j]);n_=np.array([-v[1],v[0]])
            for s in((-1,1) if both>0 else (-1 if n_[1]>0 else 1,)):
                if rg.random()<.34:continue
                kind=rg.choice(['gras','gras','gras2','fern','mix']);o0=hw+rg.exponential(1.6)
                for k in range(int(rg.integers(2,6))):
                    u=t+rg.normal()*1.5;o=o0+abs(rg.normal())*1.3;x,z=c+v*(u-t)+n_*s*o;q={'fern':['fern0','fern1'],'mix':['fern0','gras2','sh_green','gras']}.get(kind,[kind,'gras2'])[rg.integers({'fern':2,'mix':4}.get(kind,2))]
                    if any(x+.3>q_[0] and x-.3<q_[1] and z+.3>q_[2] and z-.3<q_[3] for q_ in OC):continue
                    GX[q].append((x,z,rg.uniform(.65,1.25) if q!='sh_green' else rg.uniform(.8,1.5)))
            t+=rg.uniform(1.8,4.2)
    for k in range(1100):   # and round the feet of the trees
        T_=B[rg.choice(['rain0','rain1','rain2','mango0','mango1','mango2'])];q=T_[rg.integers(len(T_))];a=rg.uniform(0,TAU);d=rg.uniform(.7,3.2);x,z=q[3]+d*math.cos(a),q[11]+d*math.sin(a)
        if abs(x)<345 and z>-780 or z>-124:continue
        if ok((x-.3,x+.3,z-.3,z+.3),.0):GX[rg.choice(['fern0','fern1','gras','gras2','fern0'])].append((x,z,rg.uniform(.7,1.3)))
    for k in GX:   # never on any carriageway
        L=np.array(GX[k])
        if len(L):
            w=np.ones(len(L),bool)
            for Q,hw,_ in RD+[(np.array([(0,CZ),(345,CZ)]),5.,1),(RW,5.,1),(np.array([(0,RZ),(345,RZ)]),5.,1),(np.array([(1650,-480),(1650,-118)]),4.,1),(np.array([(0,-60),(0,-770)]),6.,1)]:w&=near(Q,L[:,0],L[:,1])>hw
            w&=~((L[:,1]>-114)&(L[:,0]<-200))&~((abs(L[:,0]-965)<5)&(L[:,1]>-366)&(L[:,1]<-224));GX[k]=list(map(tuple,L[w]))
    for k,L in GX.items():
        if L:
            L=np.array(L);tt=rg.uniform(.82,1.12,(len(L),1))*np.array([1.,1.,.94]);put(k,L[:,0],L[:,1],rg.uniform(0,TAU,len(L)),L[:,2],tt)
    print('verge',{k:len(L) for k,L in GX.items()})
    for n,x,z,yw in SIGN:
        for k in list(B):
            if len(B[k]) and k.startswith(('tshop','rick','erick','van','moto','thome','rain','mango','palm','banana','trash','epole')):a=B[k];B[k]=a[~((np.hypot(a[:,3]-x,a[:,11]-z)<(2.2 if k[:2] in('ri','er','va','mo') else 1.2)))]
        put(n,x,z,yw)
    # shift of the statue lettering at the zero point
    put('zero',-9.5,-97.5,0.12,.62)
    terra.NOW=False;return {n:a for n,a in B.items() if len(a)}
SIGN=[]
FOLK=[]
for a,b in((-13,-4),(4,13)):FOLK+=[('shirt tee saree salwar panjabi lungi boy girl shorts','stand phone talk point',(a,b),(CZ-14,CZ-6),16),('shirt tee lungi salwar','stand talk phone',(a,b),(CZ+6,CZ+14),14)]
for s in(-1,1):FOLK+=[('shirt tee saree salwar panjabi lungi boy girl abaya','stand phone talk',tuple(sorted((s*4.6,s*7.4))),(CZ+14,-140),34),('shirt tee saree salwar panjabi lungi boy girl abaya','stand phone talk',tuple(sorted((s*4.6,s*7.))),(-740,CZ-15),70),('lungi shirt boy','stand talk',tuple(sorted((s*5,s*7.5))),(-1230,-770),16),('shirt tee saree salwar lungi panjabi','stand talk phone',(16,330),tuple(sorted((RZ+s*4.8,RZ+s*6.6))),30),('lungi shirt saree boy girl tee','stand talk',(350,1160),tuple(sorted((RZ+s*4.6,RZ+s*6.4))),14),('lungi shirt saree boy girl tee','stand talk',(350,1140),tuple(sorted((CZ+s*4.6,CZ+s*6.6))),12)]
FOLK+=[('salwar tee saree shirt girl boy shorts','stand phone point',(10,110),(-112,-108.5),30),('salwar tee saree shirt girl boy shorts','stand phone point',(-40,-10),(-112,-108.5),14),('boy girl boy girl saree','stand talk cheer',(592,618),(CZ-14,CZ-8.5),16),('panjabi lungi shirt','stand talk',(462,478),(CZ+14,CZ+18),9),('shirt lungi tee','stand talk',(JX-24,JX+8),(RZ-8.6,RZ-6),12),('tee shirt salwar saree girl','stand phone point',(-1300,-1220),(-111,-108.6),12),('tee shirt lungi','stand talk',(-830,-790),(-125,-122.5),6),('tee shirt salwar saree girl','stand phone point',(-600,-240),(-111,-108.6),14)]
FOLK+=[('salwar tee saree shirt girl boy shorts abaya','stand phone cheer point',(-170,170),(-64,-14),150),('tee shorts boy girl shirt','cheer stand',(-140,140),(-10,8),90),('shirt tee saree salwar','stand talk phone',(-255+345,-185+345),(-420,-410),30)]
def walks(r):
    L=[]
    for s in(-1,1):
        for i in range(46):z=-r.uniform(135,760);L.append((s*r.uniform(4.2,5.4),z,s*r.uniform(4.2,5.4),z+r.choice([-1,1])*r.uniform(30,80)))
        for i in range(30):x=r.uniform(16,290);zz=RZ+s*r.uniform(4.2,5.2);L.append((x,zz,x+r.uniform(20,50),zz))
        for i in range(16):x=r.uniform(350,1100);zz=RZ+s*r.uniform(4.2,5.2);L.append((x,zz,x+r.uniform(20,60),zz));x=r.uniform(20,1080);zz=CZ+s*r.uniform(4.2,5.2);L.append((x,zz,x+r.uniform(20,60),zz))
    for a,b,z in HL:
        for i in range(8):x=r.uniform(a+30,b-20);L.append((x,z+r.uniform(-1.5,1.5),x+r.uniform(-30,30),z+r.uniform(-1.5,1.5)))
    for i in range(130):x=r.uniform(-230,230);z=r.uniform(-58,-8);L.append((x,z,x+r.choice([-1,1])*r.uniform(15,60),z+r.uniform(-2,2)))
    for i in range(26):x=r.uniform(-30,120);L.append((x,-110.5,max(-40,x+r.choice([-1,1])*r.uniform(15,40)),-110.5))
    for i in range(14):x=r.uniform(-4,4);L.append((x,-128,x+r.uniform(-2,2),-70))
    for i in range(30):x=r.uniform(-1700,-300);L.append((x,-113.6,x+r.uniform(20,60),-113.6))
    return L

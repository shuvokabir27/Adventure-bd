import numpy as np,math,kit as K,signs
from kit import M,Rm
from engine import I
R=np.random.default_rng(77);TAU=2*math.pi
ATLAS=signs.atlas(K.SG);SCREENS=signs.screens()
def IV(x,y,z,yaw=0.,s=1.,ca=(1,1,1),cb=(1,1,1),phase=0.,skin=.5,sy=None):
    x=np.atleast_1d(np.asarray(x,'f8'));n=len(x);o=np.zeros((n,20),'f4');c,q=np.cos(yaw),np.sin(yaw);s=np.broadcast_to(s,n);sy=s if sy is None else np.broadcast_to(sy,n)
    o[:,0]=c*s;o[:,2]=q*s;o[:,3]=x;o[:,5]=sy;o[:,7]=y;o[:,8]=-q*s;o[:,10]=c*s;o[:,11]=z;o[:,12:15]=ca;o[:,15]=skin;o[:,16:19]=cb;o[:,19]=phase;return o
def hgt(x,z):   # modern ground height
    x=np.asarray(x,float);z=np.asarray(z,float);inn=np.abs(x)<=640
    st=np.clip(4-.42*np.floor((z+78)/2),1.5,4)
    a=np.where(z<-78,4.,np.where(z<-66,st,np.where(z<0,-z*1.6/66,-z*.034)));b=np.interp(z,[-9000,-95,-66,0,60,300],[4,4,1.6,0,-2,-6]);return np.where(inn,a,b)
def edge(x):return -34+5*np.sin(x*.035)+2.5*np.sin(x*.09+1)+1.2*np.sin(x*.23+2)
def hgt_old(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);return np.where(z<edge(x),3.2,np.where(z<0,-z*1.0/34,-z*.034))
def strips(xs,zs,hf):
    m=[]
    X,Z=np.meshgrid(xs,zs);Y=hf(X,Z);P=np.stack([X,Y,Z],-1);a,b,c,d=P[:-1,:-1],P[:-1,1:],P[1:,1:],P[1:,:-1];q=np.stack([a,b,c,a,c,d],2).reshape(-1,3);o=np.zeros((len(q),14),'f4');o[:,:3]=q
    t=q.reshape(-1,3,3);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);n*=np.sign(n[:,1:2]+1e-9);o[:,3:6]=np.repeat(n,3,0);o[:,8:11]=1;o[:,13]=1;return o
def pick(a):return a[R.integers(len(a))]
WALL=[(.94,.90,.82),(.90,.77,.60),(.84,.58,.45),(.60,.76,.77),(.70,.79,.66),(.93,.85,.64),(.82,.70,.74),(.95,.94,.92),(.65,.75,.85),(.88,.68,.60)]
TRIM=[(.78,.38,.24),(.16,.46,.52),(.90,.72,.34),(.26,.46,.36),(.22,.38,.58),(.62,.25,.24),(.96,.95,.92)]
CARC=[(.92,.92,.93),(.75,.08,.07),(.10,.28,.62),(.12,.13,.15),(.62,.65,.68),(.95,.72,.10),(.10,.45,.40),(.85,.38,.10)]
BUSC=[((.96,.96,.97),(.86,.10,.12)),((.10,.42,.75),(.95,.95,.95)),((.93,.30,.12),(.98,.85,.25)),((.12,.55,.36),(.95,.95,.92)),((.85,.08,.16),(.96,.94,.9))]
RICK=[((.10,.52,.30),(.95,.78,.15)),((.12,.40,.75),(.92,.30,.15)),((.85,.18,.14),(.98,.80,.20)),((.10,.60,.62),(.96,.92,.86))]
GRN=lambda n,lo=.85,hi=1.15:np.clip(np.stack([R.uniform(lo,hi+.08,n),R.uniform(lo+.05,hi+.05,n),R.uniform(lo-.1,hi-.05,n)],1),0,1.4)
def meshes(E):
    c=E.ctx;import moderngl
    E.sg=c.texture((2048,2048),4,ATLAS.tobytes());E.sg.build_mipmaps();E.sg.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);E.sg.anisotropy=8
    E.scrs=[]
    for a in SCREENS:t=c.texture((a.shape[1],a.shape[0]),3,np.ascontiguousarray(a).tobytes(),alignment=1);t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);E.scrs.append(t)
    E.scr=E.scrs[0]
    H=np.load('/home/claude/k/humans.npz');ks=sorted({k.rsplit('|',1)[0] for k in H.files})
    for k in ks:E.mesh(k,H[k+'|0'],H[k+'|1'],H[k+'|2'],dist=(20,48))
    A=lambda x:x.arr() if isinstance(x,M) else x
    for s in range(3):
        E.mesh(f'rain{s}',*[K.broad(s+1,1,9.5,4.6,1.,.62,1.75,l) for l in(0,1,2)],dist=(55,190));E.mesh(f'mango{s}',*[K.broad(s+11,2,7.5,3.5,1.,.85,1.5,l) for l in(0,1,2)],dist=(50,170));E.mesh(f'krish{s}',*[K.broad(s+21,3,7.,3.9,1.,.5,1.5,l) for l in(0,1,2)],dist=(55,190))
        E.mesh(f'palm{s}',*[K.palm(s,l,8.2+s*1.3) for l in(0,1,2)],dist=(55,170));E.mesh(f'jhau{s}',*[K.jhau(s,l,9.5+s*1.5) for l in(0,1,2)],dist=(45,150))
    E.mesh('banana',K.banana(1));
    for n,l in(('pink',6),('gold',7),('white',9),('green',1),('red',3)):E.mesh('sh_'+n,K.shrub(l,l),K.shrub(l,l,lod=1),dist=(35,));
    E.mesh('hedge',K.hedge(1),K.hedge(1,lod=1),dist=(40,));E.mesh('hedgep',K.hedge(6,seed=5),K.hedge(6,seed=5,lod=1),dist=(40,));E.mesh('hedgey',K.hedge(7,seed=6),K.hedge(7,seed=6,lod=1),dist=(40,));E.mesh('tuft',K.tuft())
    for n in 'bus erick bike fishboat ecoboat lamp_solar lamp_prom bench umbrella lounger bin3 traffic tl_lamp geobag pole_old railing seawall planter lifetower watchtower viewdeck parking display fountain wavebase temple pagoda playground swing jetty cctv wifi'.split():E.mesh(n,A(getattr(K,n)()))
    E.mesh('lamp1',A(K.lamp_solar(1)));E.mesh('car',A(K.car()));E.mesh('suv',A(K.car(True)));E.mesh('gate',A(K.gatearch('gate')));E.mesh('flag',A(K.flag()))
    nm=['h1','h2','h3','h4']
    for k in range(4):
        a=dict(bays=[7,6,8,7][k],nf=[5,6,5,6][k],d=[16,18,17,16][k],rail=['glass','solid','bars','glass'][k],step=[3,0,3,0][k]);E.mesh(f'hot{k}',K.hotel(seed=k,name=nm[k],**a),K.hotel(seed=k,lod=1,**a),dist=(330,))
        a=dict(bays=[6,7,5,6][k],nf=[13,15,11,17][k],d=17,rail=['glass','bars','solid','glass'][k]);E.mesh(f'high{k}',K.hotel(seed=k+9,name=nm[3-k],**a),K.hotel(seed=k+9,lod=1,**a),dist=(260,))
    for k in range(5):
        a=dict(w=[11,13,10,14,12][k],d=[10,11,10,11,12][k],nf=[3,4,2,3,5][k]);E.mesh(f'hs{k}',K.house(seed=k,**a),K.house(seed=k,lod=1,**a),dist=(120,));a['nf']=[4,6,3,5,7][k];E.mesh(f'old{k}',K.house(seed=k+20,old=True,**a),K.house(seed=k+20,old=True,lod=1,**a),dist=(260,))
    for k in range(2):E.mesh(f'cot{k}',K.cottage(k,k))
    for n,t,cl in(('kh','help',0),('kw','wash',0),('kb','bath',0)):E.mesh(n,A(K.kiosk(t,w=8 if n!='kh' else 6.5,d=5)))
    for k in range(5):E.mesh(f'st{k}',A(K.stall([(.80,.20,.14),(.12,.45,.55),(.90,.58,.14),(.20,.52,.30),(.55,.20,.35)][k],[None,'mark',None,'mark',None][k],k,1)));E.mesh(f'sv{k}',A(K.stall([(.86,.34,.20),(.14,.50,.62),(.95,.70,.20),(.25,.58,.38),(.70,.25,.30)][k],'sou' if k==0 else None,k+9,0)))
    E.mesh('stop',A(K.shelter('rick',11)));m=M();m.box((0,.35,0),(11,.7,1.4),(.90,.86,.80),7);m.box((0,1.85,0),(10,2.3,.3),(.97,.97,.96),1);K.sign(m,'zero',(0,1.85,.17),9.6,2.2);K.sign(m,'zero',(0,1.85,-.17),9.6,2.2,math.pi);E.mesh('zero',A(m))
    for n in('ganga','lebu','park2','eco','rain','stp'):
        m=M();m.tube((-2,0,0),(-2,2.9,0),.09,(.8,.58,.36),5);m.tube((2,0,0),(2,2.9,0),.09,(.8,.58,.36),5);m.box((0,2.5,0),(4.4,.95,.12),(.95,.95,.93),1);K.sign(m,n,(0,2.5,.07),4.3,.82,back=True);E.mesh('sg_'+n,A(m))
    # statue: the sea maiden, white marble + gold drape, on the wave base
    a=H['saree|cheer|0'].copy();sl=a[:,12];g=(sl==2)|(sl==4);a[g,8:11]=(1.,.80,.30);a[~g,8:11]=(.97,.95,.92);a[g,11]=16;a[~g,11]=23;a[:,12]=0;E.mesh('maiden',a)
    # roadside furniture
    m=M();m.box((0,.10,0),(.30,.22,4.),(.93,.92,.90),1);E.mesh('kerb',A(m))
    m=M();r=np.random.default_rng(2)   # roots + fallen palm
    for k in range(26):an=r.uniform(0,6.28);m.tube((0,.4,0),(1.3*math.cos(an),.4+r.uniform(-.7,.9),1.3*math.sin(an)*.5),.05,(.42,.31,.22),10,0,5,.01)
    E.mesh('roots',A(m));m=M();m.box((0,.1,0),(3.2,.22,2.2),(.70,.67,.62),22);E.mesh('slab',A(m));m=M()
    for k in range(14):m.box((r.normal()*.5,.05+r.random()*.1,r.normal()*.5),(.25,.1,.2),pick([(.9,.9,.9),(.2,.4,.8),(.85,.2,.2),(.9,.75,.2),(.3,.5,.3)]),1,R=Rm(r.uniform(0,6),r.uniform(-.5,.5)))
    E.mesh('trash',A(m));m=M();m.tube((0,-.06,0),(0,.06,0),.36,(.95,.35,.12),1,0,12,cap=True);E.mesh('ball',A(K.M().ball((0,.22,0),.22,(.95,.35,.12),1,0,10)))
    m=M();m.box((0,0,0),(1,1,1),(1,1,1),1,1);E.mesh('cube',A(m));m=M();m.box((0,0,0),(1,1,1),(1,1,1),8,1);E.mesh('ecube',A(m));m=M();m.tube((0,0,0),(0,1,0),1,(1,1,1),1,1,10,cap=True);E.mesh('cyl',A(m))
class Bag:
    def __init__(s):s.d={}
    def add(s,n,rows):
        rows=np.atleast_2d(np.asarray(rows,'f4'))
        if len(rows):s.d.setdefault(n,[]).append(rows)
    def items(s):return [(n,np.concatenate(v)) for n,v in s.d.items()]
CLEAR=[(45,140,-490,-486),(45,170,-612,-500),(166,222,-103.5,-95),(-9,9,-1262,-1128),(-150,-55,-127,-113)]
def trees(b,kinds,x,z,y,s=(.85,1.2)):
    x=np.asarray(x,float);z=np.broadcast_to(np.asarray(z,float),x.shape);y=np.broadcast_to(y,x.shape);ok=np.ones(len(x),bool)
    if np.any(y>=4):
        for a,c,d,e in CLEAR:ok&=~((x>a)&(x<c)&(z>d)&(z<e))
    x,z,y=x[ok],z[ok],y[ok];n=len(x)
    if n==0:return
    k=R.integers(len(kinds),size=n)
    for i,q in enumerate(kinds):
        w=k==i;c=w.sum()
        if c:b.add(q,IV(x[w],np.broadcast_to(y,n)[w],np.asarray(z,float)[w],R.uniform(0,TAU,c),R.uniform(*s,c),GRN(c)))
RAIN=['rain0','rain1','rain2'];MAN=['mango0','mango1','mango2'];KR=['krish0','krish1','krish2'];PALM=['palm0','palm1','palm2'];JH=['jhau0','jhau1','jhau2']
SH=['sh_pink','sh_gold','sh_white','sh_green','sh_red']
def modern(E):
    b=Bag();zs=[-9000,-5000,-3000,-1500,-700,-300,-140,-95,-84,-78.001];xs=np.concatenate([[-9000,-3000,-1400],np.arange(-1000,1001,40.),[1400,3000,9000]]);xs=np.sort(np.concatenate([xs,[-640.01,640.01]]))
    g=strips(xs,np.array(zs+[-78,-72,-66,-40,-20,0,20,60,300]),lambda x,z:np.where(np.abs(x)<=640,np.interp(z,[-9000,-78.001,-78,-66,0,60,300],[4,4,1.4,1.55,0,-2,-6]),np.interp(z,[-9000,-95,-66,0,60,300],[4,4,1.6,0,-2,-6])));E.mesh('gnd0',g);b.add('gnd0',I());E.nosh.add('gnd0')
    b.add('seawall',[I(x,0,-78) for x in np.arange(-636,640,8)])
    # --- boulevard
    zz=np.arange(-512,-2600,-4.);b.add('kerb',np.concatenate([IV(np.full(len(zz),x),4,zz) for x in(-3.2,3.2,-11.1,11.1,-12.6,12.6,-15.2,15.2)]))
    for sx in(-2.35,2.35):
        for k,z in enumerate(zz[:430]):b.add(('hedge','hedgep','hedge','hedgey')[k%4],I(sx,4.1,z,0,1.,ca=GRN(1)[0]))
    z=np.arange(-520,-2600,-9.);trees(b,PALM,np.zeros(len(z[::2])),z[::2],4.1,(.95,1.15));trees(b,JH,np.zeros(len(z[1::2])),z[1::2],4.1,(.75,.95))
    z=np.arange(-535,-2600,-30.);b.add('lamp1',IV(np.full(len(z),11.8),4,z,math.pi));b.add('lamp1',IV(np.full(len(z),-11.8),4,z,0.))
    for sx in(-1,1):
        z=np.arange(-527,-2600,-15.);q=np.arange(len(z));trees(b,KR+['rain0'],np.full((q%2==0).sum(),sx*21.8),z[q%2==0],4,(.85,1.05));trees(b,RAIN,np.full((q%2==1).sum(),sx*22.6),z[q%2==1],4,(.8,1.05))
        z=np.arange(-530,-2000,-10.);
        for k,q in enumerate(z):b.add(SH[k%5],I(sx*11.85,4.05,q,k,.72,ca=GRN(1)[0]))
        b.add('bench',IV(np.full(12,sx*19.0),4,-560-np.arange(12)*30.,-sx*math.pi/2))
    b.add('gate',I(0,4,-1180))
    # --- plaza (z -430..-105)
    for sx in(-1,1):
        z=np.arange(-118,-432,-17.);trees(b,PALM,np.full(len(z),sx*12.6),z,4,(.85,1.));z2=z-8.5;trees(b,KR,np.full(len(z2[::2]),sx*12.4),z2[::2],4,(.62,.75))
        b.add('lamp_prom',IV(np.full(len(z),sx*9.6),4,z-4));b.add('bench',IV(np.full(len(z),sx*10.2),4,z+3.5,-sx*math.pi/2));b.add('planter',IV(np.full(len(z),sx*7.),4,z-12,math.pi/2,ca=GRN(len(z))))
        b.add('bin3',IV(np.full(5,sx*13.6),4,-150-np.arange(5)*60.,-sx*math.pi/2))
        for k,q in enumerate(np.arange(-135,-430,-34.)):b.add('umbrella',IV(np.array([sx*11.6,sx*11.6]),4,np.array([q,q-3.6]),0,1.,(.96,.95,.92),pick([(.92,.35,.2),(.1,.5,.62),(.95,.72,.2)])))
    b.add('display',I(0,4,-268));b.add('bench',[I(x,4,z,math.pi,1) for x in(-4.6,-1.6,1.6,4.6) for z in(-257.,-253.5)])
    b.add('zero',I(0,4,-95.5));
    # --- chourasta
    b.add('fountain',I(0,4,-480));b.add('wavebase',I(0,7.35,-480,0,1.25));b.add('maiden',I(0,9.0,-480,0,3.0))
    a=np.arange(40)/40*TAU
    for i,n in enumerate(('sh_pink','sh_gold')):b.add(n,IV(14.0*np.cos(a[i::2]),4,-480+14*np.sin(a[i::2]),0,.8,GRN(20)))
    for ang,yaw in((.62,math.pi),(math.pi-.62,math.pi),(-.62,0),(math.pi+.62,0)):b.add('traffic',I(31.5*math.cos(ang),4,-480+31.5*math.sin(ang),yaw))
    for k in range(20):
        an=k/20*TAU
        if abs(math.cos(an))>.88 or abs(math.sin(an))>.88:continue
        b.add('lamp_solar',I(35*math.cos(an),4,-480+35*math.sin(an),an));trees(b,PALM+KR,[41*math.cos(an+.1)],[-480+41*math.sin(an+.1)],4,(.85,1.))
    # --- EW road
    for sx in(-1,1):
        x=sx*np.arange(52,900,13.);trees(b,KR+RAIN+MAN,x,np.full(len(x),-487.8),4,(.62,.85));trees(b,KR+RAIN,x+6,np.full(len(x),-472.2),4,(.62,.85));x=sx*np.arange(58,900,26.);b.add('lamp1',IV(x,4,-471.9,-math.pi/2 if 0 else math.pi/2))
    b.add('parking',I(98,4,-528,0));b.add('stop',I(-62,4,-497,0));b.add('stop',I(-92,4,-497,0))
    for k in range(9):q=RICK[k%4];b.add('erick',I(-104+k*6.2,4,-490.0+.0*k,math.pi/2,1,q[0],q[1]))
    # hotels
    rows=[]
    for sx in(-1,1):
        for k in range(9):
            x=sx*(40+k*46);n=(k*3+(sx>0))%4;b.add(f'hot{n}',I(x,4,-256-(k%2)*5,0,1,WALL[(k*3+(sx>0)*4)%10],TRIM[(k*2+(sx>0)*3)%7]));trees(b,PALM+MAN+KR,x+R.uniform(-20,20,7),-235+R.uniform(-6,6,7),4,(.7,1.))
        for k in range(7):
            x=sx*(48+k*60);n=(k+(sx>0)*2)%4;b.add(f'high{n}',I(x,4,-372-(k%3)*6,0,1,WALL[(k*7+3+(sx>0))%10],TRIM[(k*3+1+(sx>0))%7]));trees(b,PALM+MAN+RAIN,x+R.uniform(-28,28,9),-344+R.uniform(-8,8,9),4,(.7,1.))
        # cottages
        for r_,z in enumerate((-146,-171,-196)):
            for k in range(18):
                x=sx*(33+k*20+(r_%2)*9)
                if r_==0 and ((sx>0 and 62<x<142) or (sx<0 and -146<x<-58)):continue
                b.add(f'cot{(k+r_)%2}',I(x,4,z,R.uniform(-.06,.06)));trees(b,PALM+['banana','mango0'],[x+10,x+9],[z+R.uniform(-9,9),z-10],4,(.7,1.))
                b.add(SH[(k+r_)%5],I(x-6,4,z+8,k,.9,ca=GRN(1)[0]));b.add(SH[(k+r_+2)%5],I(x+6,4,z+9,k,.9,ca=GRN(1)[0]))
    # town houses
    H=[]
    for z,yaw in((-446,math.pi),(-515,0)):
        for sx in(-1,1):
            x=60
            while x<900:
                X=sx*x;w=17+R.uniform(0,4)
                if not(z==-515 and -350<X<160) :b.add(f'hs{R.integers(5)}',I(X,4,z,yaw,1,pick(WALL),pick(TRIM)))
                x+=w
    for z0 in range(-560,-1000,-29):
        for sx in(-1,1):
            x=38+R.uniform(0,6)
            while x<760:
                X=sx*x
                res=(35<X<170 and z0>-610) or (-370<X<-120 and z0>-690) or R.random()<.18
                if not res:b.add(f'hs{R.integers(5)}',I(X,4,z0+R.uniform(-3,3),(0 if (z0//29)%2 else math.pi),R.uniform(.85,1.05),pick(WALL),pick(TRIM)))
                trees(b,MAN+RAIN+PALM+KR,[X+9],[z0+R.uniform(-11,11)],4,(.65,1.05));x+=R.uniform(17,27)
    for sx in(-1,1):
        n=230;x=sx*R.uniform(25.5,37,n);z=-R.uniform(530,1700,n);trees(b,MAN+RAIN+PALM+['banana']+KR,x[:110],z[:110],4,(.6,.95))
        for k in range(110,230):b.add(SH[k%5],I(x[k],4,z[k],k,R.uniform(.8,1.4),ca=GRN(1)[0]))
        z=-1015.
        while z>-1700:
            if R.random()<.8:b.add(f'hs{R.integers(5)}',I(sx*R.uniform(42,50),4,z,-sx*math.pi/2,R.uniform(.8,1.),pick(WALL),pick(TRIM)))
            z-=R.uniform(18,34)
    # temple + rakhine market
    b.add('temple',I(-232,4,-578,0));b.add('pagoda',I(-272,4,-586,0))
    for k in range(9):
        b.add(f'st{k%5}',I(-251+k*6.6,4,-543.5,0,1));b.add(f'st{(k+2)%5}',I(-251+k*6.6,4,-528.5,0) if 0 else I(-251+k*6.6,4,-526.,math.pi))
    for k in range(8):b.add(f'st{(k+1)%5}',I(-188+0,4,-552-k*6.6,-math.pi/2));b.add(f'st{(k+3)%5}',I(-202.5,4,-552-k*6.6,math.pi/2))
    trees(b,MAN+PALM+KR,R.uniform(-300,-190,30),R.uniform(-640,-600,30),4)
    # souvenir village by the promenade
    for k in range(10):
        x=-142+k*8.4;b.add(f'sv{k%5}',I(x,4,-112,math.pi));b.add(f'sv{(k+2)%5}',I(x,4,-128,0 if k%2 else 0))
    trees(b,PALM,-146+np.arange(10)*8.4,np.full(10,-119.5),4,(.75,.9))
    # park + playground
    b.add('playground',I(98,4,-119));b.add('sg_park2',I(72,4,-104.5));b.add('bench',[I(80+k*9,4,-108,0) for k in range(5)]);trees(b,KR+RAIN+MAN,R.uniform(64,140,14),R.uniform(-141,-131,14),4,(.6,.85));trees(b,KR+['rain0'],[66,68,136,139,128],[-112,-124,-113,-125,-106],4,(.65,.8))
    for k in range(40):b.add(SH[k%5],I(R.uniform(62,142),4,R.choice([-129,-105.5])+R.uniform(-1.5,1.5),k,.8,ca=GRN(1)[0]))
    # promenade
    x=np.arange(-624,630,16.);b.add('lamp_prom',IV(x[(x<166)|(x>222)],4,-98.5));b.add('lamp_prom',IV(x+8,4,-79.2));w=np.abs(x)>9;b.add('bench',IV(x[w]+3,4,-87.6));b.add('bench',IV(x[w]-3,4,-87.6));b.add('planter',IV(x[w]+8,4,-96.3,0,1,GRN(w.sum())))
    x=np.arange(-624,630,9.);w=np.abs(x)>16;trees(b,PALM,x[w],-101.8+0*x[w],4,(.85,1.15));x=np.arange(-600,600,64.);b.add('bin3',IV(x+12,4,-94.8));b.add('cctv',IV(x[(x+20<200)|(x+20>222)]+20,4,-99));b.add('wifi',IV(x[(x+44<200)|(x+44>222)]+44,4,-99))
    for x in(178,-330):b.add('kh',I(x,4,-105));b.add('kw',I(x+18,4,-105));b.add('kb',I(x+36,4,-105));b.add('wifi',I(x+9,4,-99.6));
    # lawn strip
    for k in range(260):
        x=R.uniform(-620,620)
        if abs(x)>18 and not(150<x<230):b.add(SH[k%5],I(x,4,-103.6+R.uniform(-.8,.8),k,R.uniform(.6,.9),ca=GRN(1)[0]))
    # beach
    cols=[((.96,.95,.92),(.90,.22,.18)),((.96,.95,.92),(.10,.45,.72)),((.98,.80,.20),(.92,.36,.14)),((.96,.95,.92),(.12,.58,.42)),((.98,.96,.90),(.98,.62,.12))]
    LOUNGE=[]
    for zi,z in enumerate((-50.5,-43.5,-36.5)):
        for k,x in enumerate(np.arange(-330,331,5.6)):
            if abs(x)<7 or (int(x+1000)//56)%5==4:continue
            c=cols[(int(x+1000)//56+zi)%5];x+=R.uniform(-.3,.3);y=float(hgt(x,z));b.add('umbrella',I(x,y,z,R.uniform(0,1),1,c[0],c[1],pitch=R.uniform(-.05,.05)))
            for d in(-.85,.85):b.add('lounger',I(x+d,y,z+.6,R.uniform(-.06,.06),1,c[1],c[0]));LOUNGE.append((x+d,y,z+.6))
    E.LOUNGE=np.array(LOUNGE)
    for x in(-275,-165,-58,58,165,275):b.add('lifetower',I(x,float(hgt(x,-27)),-27,0,1,(.95,.30,.14)));b.add('flag',I(x,float(hgt(x,-27))+7.5,-27,.3))
    # landscaped lawns: groves, shrubs, garden paths
    n=2600;x=R.uniform(-640,640,n);z=R.uniform(-1000,-142,n);ax=np.abs(x)
    def far(v,L,d):return np.min([np.abs(v-q) for q in L],0)>d
    ok=far(ax,(0,),24)&far(z,(-215,-318,-480,-585,-700),9)&far(ax,(150,330,560),8);ok&=~((z>-275)&(z<-238)&(ax<425))&~((z>-392)&(z<-355)&(ax<425))&~((np.abs(z+480)<27)&(ax>40))&(np.hypot(x,z+480)>52);ok&=~((ax<405)&(z>-208)&(R.random(n)<.72))&~((z<-545)&(R.random(n)<.6))&~((x>-300)&(x<-180)&(z<-520)&(z>-620))
    x,z=x[ok],z[ok];h=len(x)*3//5;trees(b,MAN+RAIN+PALM+KR+['banana'],x[:h],z[:h],4,(.6,1.05))
    for k in range(h,len(x)):b.add(SH[k%5],I(x[k],4,z[k],k,R.uniform(.9,1.5),ca=GRN(1)[0]))
    m=M();m.box((0,0,0),(1,.12,1),(.97,.91,.82),7);E.mesh('path',m.arr());m=M();m.box((0,0,0),(1,.12,1),(.27,.275,.285),1);E.mesh('tar',m.arr())
    P_=lambda x,z,w,d:b.add('path',I(x,4.03,z,0,(w,1,d)))
    for sx in(-1,1):P_(sx*215,-134.5,398,2.6) if sx<0 else (P_(265,-134.5,250,2.6));P_(sx*230,-159.5,420,2.2);P_(sx*230,-184.5,420,2.2)
    for sx in(-1,1):
        for x in np.arange(28,440,5.2):
            for zz in(-132.6,-136.4):
                if (sx<0 and x<152) or (sx>0 and x<142):continue
                b.add(SH[int(x)%5],I(sx*x,4,zz,x,.55,ca=GRN(1)[0]))
    P_(-224.5,-534.5,62,13.5);P_(-195,-577,9.5,60);P_(-104,-120,90,11.5);P_(196,-101,58,4.5);P_(-232,-560,30,14)
    b.add('tar',I(98,4.02,-500.5,0,(74,1,18)));b.add('tar',I(66,4.02,-489,0,(9,1,9)));b.add('tar',I(128,4.02,-489,0,(9,1,9)))
    for k in range(9):c=BUSC[k%5];b.add('bus',I(70+k*4.6,4.08,-503.5,math.pi,1,c[0],c[1]))
    for k in range(6):c=CARC[(k*3)%8];b.add('car' if k%2 else 'suv',I(114+k*3.0,4.08,-501.5,math.pi,1,c,c))
    for f in range(6):
        for k in range(-9,10):
            for zz,yw in((11.6,0),(-11.6,math.pi)):
                if R.random()<(.78 if f<5 else .5):c=CARC[R.integers(8)];b.add('car' if R.random()<.6 else 'suv',I(98+k*2.9+1.45,4+f*3.3+.33,-528+zz,yw+(math.pi if R.random()<.3 else 0),1,c,c))
    # natural east (Gangamati) / west (Lebur char)
    for sx in(-1,1):
        n=1500;x=sx*R.uniform(660,1900,n);z=-R.uniform(88,330,n)**1.0;c=sx*1250;w=~((np.abs(x-c)<48)&(z>-150));trees(b,JH+JH+PALM+MAN,x[w],z[w],hgt(x[w],z[w]),(.8,1.25));n=300;x=sx*R.uniform(660,1700,n);z=-R.uniform(80,97,n)
        w=np.abs(x-c)>13;b.add('tuft',IV(x[w],hgt(x[w],z[w])-.05,z[w],R.uniform(0,6,w.sum()),R.uniform(.7,1.2,w.sum()),GRN(w.sum())))
        b.add('viewdeck',I(c,2.0,-72,0,1,(.98,.97,.94),(.96,.52,.18) if sx>0 else(.12,.52,.68)));b.add('sg_ganga' if sx>0 else 'sg_lebu',I(c-14,3.2,-84,math.pi if 0 else 0))
        b.add('watchtower',I(c+30,2.6,-84))
        b.add('bench',[I(c+q,1.4,-52,0) for q in(-30,-24,22,28)])
    # hinterland
    n=5200;x=R.uniform(-3000,3000,n);z=-R.uniform(1010,4200,n);f=np.sin(x*.006+1)*np.sin(z*.005)+.5*np.sin(x*.017)*np.sin(z*.013+2)+R.normal(size=n)*.25;w=(np.abs(x)>32)&(f>.25);trees(b,MAN+RAIN+PALM+['banana'],x[w],z[w],4,(.8,1.3))
    n=1500;x=R.choice([-1,1],n)*R.uniform(900,3200,n);z=-R.uniform(340,1010,n);trees(b,MAN+RAIN+PALM,x,z,4,(.8,1.3))
    for k in range(150):
        x=R.uniform(-2500,2500);z=-R.uniform(1030,3300)
        if abs(x)>45:b.add(f'hs{R.integers(3)}',I(x,4,z,R.uniform(0,6),.7,pick(WALL),pick(TRIM)))
    # jetty and boats
    b.add('jetty',I(420,-.1,-14));b.add('jetty',I(1250-90,-.1,-14))
    return b.items()
PK=['saree','salwar','abaya','shirt','tee','panjabi','shorts','girl','boy','lungi']
TOPS=[(.70,.18,.18),(.18,.38,.60),(.86,.70,.30),(.22,.48,.36),(.90,.90,.88),(.48,.24,.42),(.82,.48,.28),(.28,.55,.60),(.80,.50,.56),(.24,.27,.45),(.62,.66,.42),(.92,.84,.68),(.45,.48,.52),(.94,.94,.92)]
BOTS=[(.16,.20,.34),(.22,.22,.24),(.72,.62,.46),(.30,.36,.46),(.90,.88,.84),(.12,.12,.15),(.45,.32,.24)]
SARI=[(.70,.14,.22),(.16,.42,.50),(.84,.55,.20),(.46,.18,.42),(.18,.44,.30),(.82,.42,.50),(.20,.28,.52),(.88,.76,.38)]
class People:
    """groups of standing/sitting (static pose) and walking people; vectorised"""
    def __init__(s,seed=3):s.r=np.random.default_rng(seed);s.st={};s.w=[]
    def look(s,k,n):
        r=s.r;t=np.array(TOPS)[r.integers(len(TOPS),size=n)];b=np.array(BOTS)[r.integers(len(BOTS),size=n)]
        if k=='saree':b=np.array(SARI)[r.integers(len(SARI),size=n)]
        if k in('salwar',):b=t*.55+.35*np.array(SARI)[r.integers(8,size=n)]
        if k=='lungi':b=np.array([(.20,.35,.60),(.20,.45,.32),(.55,.20,.22)])[r.integers(3,size=n)]
        if k=='panjabi':t=np.array([(.95,.94,.90),(.70,.82,.90),(.90,.80,.55),(.60,.75,.62),(.62,.20,.22)])[r.integers(5,size=n)];b=np.full((n,3),.93)
        if k=='abaya':t=np.array([(.12,.12,.15),(.30,.18,.28),(.14,.26,.36),(.45,.36,.28)])[r.integers(4,size=n)];b=t*1.6
        return np.clip(t*r.uniform(.9,1.1,(n,1)),0,1),np.clip(b,0,1),r.uniform(.1,1,n)
    def put(s,x,y,z,yaw,pose,kinds=None,sc=1.):
        x=np.atleast_1d(np.asarray(x,float));n=len(x);kinds=kinds or PK;k=s.r.integers(len(kinds),size=n);y,z,yaw=(np.broadcast_to(q,n) for q in(y,z,yaw));pose=[pose] if isinstance(pose,str) else pose;pi=s.r.integers(len(pose),size=n)
        for i,q in enumerate(kinds):
            for j,p in enumerate(pose):
                w=(k==i)&(pi==j)
                if w.any():a,b,c=s.look(q,w.sum());s.st.setdefault(f'{q}|{p}',[]).append(IV(x[w],y[w],z[w],yaw[w],sc*s.r.uniform(.95,1.05,w.sum()),a,b,0,c))
        return s
    def walk(s,x0,z0,x1,z1,hf,v=(.9,1.35),kinds=None):
        """each person walks back and forth between two points"""
        x0,z0,x1,z1=(np.atleast_1d(np.asarray(q,float)) for q in(x0,z0,x1,z1));n=len(x0);kinds=kinds or PK[:-1];k=s.r.integers(len(kinds),size=n)
        for i,q in enumerate(kinds):
            w=k==i
            if w.any():a,b,c=s.look(q,w.sum());s.w.append((q,x0[w],z0[w],x1[w],z1[w],hf,s.r.uniform(*v,w.sum())*(.75 if q in('girl','boy') else 1),s.r.uniform(0,1,w.sum()),a,b,c,s.r.uniform(.95,1.05,w.sum())))
        return s
    def items(s,t):
        o=[(k,np.concatenate(v)) for k,v in s.st.items()];d={}
        for q,x0,z0,x1,z1,hf,v,ph,a,b,c,sc in s.w:
            L=np.maximum(np.hypot(x1-x0,z1-z0),.1);u=ph*2*L+v*t;m=np.mod(u,2*L);bk=m>L;g=np.where(bk,2*L-m,m)/L;x=x0+(x1-x0)*g;z=z0+(z1-z0)*g;yaw=np.arctan2(x1-x0,z1-z0)+np.where(bk,math.pi,0);st=.72 if q in('girl','boy') else 1.28
            f=np.mod(u/st+ph*3,1)*8;k=f.astype(int)%8;fr=f-np.floor(f);y=hf(x,z)
            for i in range(8):
                w=k==i
                if w.any():d.setdefault(f'{q}|w{i}',[]).append(IV(x[w],y[w],z[w],yaw[w],sc[w],a[w],b[w],fr[w],c[w]))
        return o+[(k,np.concatenate(v)) for k,v in d.items()]
class Traffic:
    def __init__(s,seed=4):s.r=np.random.default_rng(seed);s.L=[]
    def lane(s,p0,p1,gap,v,kinds=('car','suv','car','bus','erick'),jit=.35,y=4.0):
        p0,p1=np.array(p0,float),np.array(p1,float);L=np.linalg.norm(p1-p0);n=int(L/gap);o=np.arange(n)*L/n+s.r.uniform(-jit,jit,n)*gap*.5;k=[kinds[i] for i in s.r.integers(len(kinds),size=n)];C=[]
        for q in k:C.append(BUSC[s.r.integers(5)] if q=='bus' else RICK[s.r.integers(4)] if q=='erick' else (CARC[s.r.integers(8)],)*2)
        s.L.append((p0,p1,L,o,np.array(k),np.array([c[0] for c in C]),np.array([c[1] for c in C]),v,y));return s
    def items(s,t):
        d={}
        for p0,p1,L,o,k,a,b,v,y in s.L:
            u=np.mod(o+v*t,L)/L;P=p0+(p1-p0)*u[:,None];yaw=math.atan2(p1[0]-p0[0],p1[1]-p0[1])
            for q in set(k):
                w=k==q;d.setdefault(q,[]).append(IV(P[w,0],y,P[w,1],yaw,1,a[w],b[w]))
                if q=='erick':d.setdefault('lungi|drive',[]).append(IV(P[w,0]+math.sin(yaw)*.0,y+.38,P[w,1]+math.cos(yaw)*.0,yaw,.92,(.2,.45,.7),(.3,.3,.5)))
        return [(k,np.concatenate(v)) for k,v in d.items()]
def crowd_modern():
    r=np.random.default_rng(8);P=People(5);H=hgt
    n=240;x=r.uniform(-420,420,n);z=r.uniform(-97,-81,n);P.walk(x,z,x+r.choice([-1,1],n)*r.uniform(40,120,n),z+r.uniform(-1,1,n),H)
    n=110;x=r.uniform(-9.,9.,n);z=r.uniform(-425,-110,n);P.walk(x,z,np.clip(x+r.uniform(-3,3,n),-9,9),z+r.choice([-1,1],n)*r.uniform(40,100,n),H)
    # keep the lane in front of the display free
    n=330;x=r.uniform(-330,330,n);z=r.uniform(-33,-6,n);P.walk(x,z,x+r.choice([-1,1],n)*r.uniform(15,60,n),z+r.uniform(-2,2,n),H,(.7,1.2))
    n=230;x=r.uniform(-300,300,n);z=r.uniform(-14,6,n);P.put(x,np.maximum(H(x,z),-.45),z,r.uniform(-1,1,n)*1.2,['stand','point','cheer','stand'])
    n=130;x=r.uniform(-300,300,n);z=r.uniform(6,20,n);P.put(x,np.maximum(H(x,z),-.75),z,r.uniform(0,6,n),['cheer','stand','stand'],['tee','shorts','boy','girl','shirt','salwar'])
    n=150;x=r.uniform(-300,300,n);z=r.uniform(-34,-16,n);P.put(x,H(x,z),z,r.uniform(0,6,n),['stand','phone','point'])
    # people lying on part of the loungers
    return P
def crowd_town():
    r=np.random.default_rng(9);P=People(6);H=hgt
    for sx in(-1,1):
        n=60;z=-r.uniform(520,1150,n);x=sx*r.uniform(16,19,n);P.walk(x,z,x,z+r.choice([-1,1],n)*r.uniform(30,80,n),H)
        for zz in(-490.6,-469.4):n=30;x=sx*r.uniform(48,350,n);P.walk(x,zz+r.uniform(-1.4,1.4,n),sx*np.maximum(np.abs(x)+r.uniform(-60,60,n),47),zz+r.uniform(-1.4,1.4,n),H)
    n=36;a=r.uniform(0,6.28,n);P.put(37*np.cos(a),4,-480+37*np.sin(a),r.uniform(0,6,n),['stand','phone','point'])
    return P
def traffic_modern():
    T=Traffic()
    for x,v in((-9.0,10.),(-5.4,13.)):T.lane((x,-2600),(x,-505),34 if x<-6 else 42,v,('car','suv','car','bus','erick','car') if x<-6 else('car','suv','bus','car'))
    for x,v in((9.0,10.),(5.4,13.)):T.lane((x,-505),(x,-2600),36 if x>6 else 44,v,('car','suv','car','bus','erick','car') if x>6 else('car','suv','bus','car'))
    K_=('erick','car','erick','suv','car');T.lane((-900,-476.6),(-30,-476.6),24,6.5,K_);T.lane((30,-476.6),(900,-476.6),24,6.5,K_);T.lane((900,-483.4),(30,-483.4),24,6.5,K_);T.lane((-30,-483.4),(-900,-483.4),24,6.5,K_);return T
def ring_traffic(t):
    o={}
    for k in range(9):
        a=-(t*.30+k*TAU/9+.12*math.sin(k*3));r=18.6 if k%2 else 25.;q=('car','erick','suv','bus','car','erick','car','suv','erick')[k];c=BUSC[k%5] if q=='bus' else RICK[k%4] if q=='erick' else (CARC[k%8],)*2
        o.setdefault(q,[]).append(I(r*math.cos(a),4,-480+r*math.sin(a),-a+math.pi if 0 else math.atan2(math.sin(a),-math.cos(a)),1,c[0],c[1]))
    return [(k,np.array(v)) for k,v in o.items()]
def cyclists(t,z0=-1150,z1=-515):
    o={};r=np.random.default_rng(12);n=26;L=z1-z0
    for k in range(n):
        sx=1 if k%2 else -1;v=r.uniform(3.6,4.8);u=(r.uniform(0,L)+v*t)%L;z=z0+u if sx<0 else z1-u;yaw=0. if sx<0 else math.pi;x=sx*(13.4 if k%3 else 14.5);c=TOPS[k%12];f=(t*1.1+k*.37)%1*4;i=int(f)
        o.setdefault('bike',[]).append(I(x,4,z,yaw,1,CARC[k%8]));kd=('tee','shirt','shorts','salwar')[k%4];o.setdefault(f'{kd}|c{i}',[]).append(I(x,4.02,z-.12*math.cos(yaw),yaw,.98,c,BOTS[k%7],f-i,r.random()))
    return [(k,np.array(v)) for k,v in o.items()]
def boats(t,L,kind='ecoboat'):
    o=[]
    for (x,z,yaw,vx,vz,a,b) in L:o.append(I(x+vx*t,.12*math.sin(t*1.1+x),z+vz*t,yaw+.03*math.sin(t*.5+x),1,a,b,pitch=.03*math.sin(t*1.3+z),roll=.05*math.sin(t*.9+x)))
    return [(kind,np.array(o))]
def old(E):
    b=Bag();xs=np.concatenate([[-6000,-1500,-600],np.arange(-400,401,3.),[600,1500,6000]]);X=xs
    # ground: town top, cliff, beach with an irregular edge
    P=[];rows=[lambda x:np.full(len(x),-6000.),lambda x:np.full(len(x),-1500.),lambda x:np.full(len(x),-500.),lambda x:np.full(len(x),-200.),lambda x:np.full(len(x),-60.),lambda x:edge(x)-.02,lambda x:edge(x)+.9,lambda x:edge(x)+6,lambda x:np.full(len(x),0.),lambda x:np.full(len(x),60.),lambda x:np.full(len(x),300.)]
    ys=[3.2,3.2,3.2,3.2,3.2,3.2,1.25,.85,0,-2,-6];G=np.stack([np.stack([X,np.full(len(X),y)+(.25*np.sin(X*.9)+.2*np.sin(X*.37) if i==7 else 0),f(X)],1) for i,(f,y) in enumerate(zip(rows,ys))])
    a_,b_,c_,d_=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];q=np.stack([a_,b_,c_,a_,c_,d_],2);
    def mk(q,mat,col):
        q=q.reshape(-1,3);o=np.zeros((len(q),14),'f4');o[:,:3]=q;t=q.reshape(-1,3,3);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);n*=np.where(n[:,1:2]<0,-1,1);o[:,3:6]=np.repeat(n,3,0);o[:,6]=q[:,0];o[:,7]=q[:,1]*1.6;o[:,8:11]=col;o[:,11]=mat;o[:,13]=1;return o
    E.mesh('gnd1',np.concatenate([mk(q[[i for i in range(10) if i!=5]],0,(1,1,1)),mk(q[5],10,(.78,.62,.46))]));b.add('gnd1',I());E.nosh.add('gnd1')
    OC=[(.78,.74,.66),(.72,.66,.54),(.66,.70,.70),(.80,.68,.56),(.74,.74,.62),(.70,.60,.56)];OT=[(.55,.35,.28),(.35,.45,.48),(.62,.58,.5)]
    for sx in(-1,1):
        z=-62.
        while z>-460:
            k=R.integers(5);b.add(f'old{k}',I(sx*(13+R.uniform(-1.5,3)),3.2,z,-sx*math.pi/2+R.uniform(-.09,.09),R.uniform(.85,1.12),pick(OC),pick(OT)));z-=R.uniform(12.2,15)
        for z in(-470+16,-480-16):
            x=26
            while x<330:k=R.integers(5);b.add(f'old{k}',I(sx*x,3.2,z+R.uniform(-2,1),math.pi if z>-480 else 0,R.uniform(.85,1.1),pick(OC),pick(OT)));x+=R.uniform(12.5,16)
        x=20
        while x<300:   # right at the edge of the sea
            k=R.integers(5);zz=float(edge(np.array([sx*x]))[0]);b.add(f'old{k}',I(sx*x,3.2,zz-8.5-R.uniform(0,2),R.uniform(-.12,.12),R.uniform(.9,1.15),pick(OC),pick(OT)));x+=R.uniform(14,25)
    n=130;x=R.choice([-1,1],n)*R.uniform(34,400,n);z=-R.uniform(75,440,n)
    for i in range(n):b.add(f'old{R.integers(5)}',I(x[i],3.2,z[i],R.uniform(0,6),R.uniform(.7,1),pick(OC),pick(OT)))
    trees(b,MAN+PALM+['banana'],R.choice([-1,1],260)*R.uniform(26,500,260),-R.uniform(60,900,260),3.2,(.6,1.));trees(b,MAN+RAIN+PALM,R.uniform(-1500,1500,900),-R.uniform(520,2500,900),3.2,(.8,1.2))
    rr=np.random.default_rng(99)
    for k in range(230):
        x=rr.uniform(-700,700);z=-rr.uniform(520,1500)
        if abs(x)>14:b.add(f'old{rr.integers(5)}',I(x,3.2,z,rr.uniform(0,6),rr.uniform(.45,.75),OC[rr.integers(6)],OT[rr.integers(3)]))
    w=M();PZ=np.arange(-52,-470,-26.)
    for sx in(-1,1):b.add('pole_old',IV(np.full(len(PZ),sx*6.6),3.2,PZ,0));[K.sag(w,(sx*6.6+dx,3.2+hh,a),(sx*6.6+dx+.0,3.2+hh,c),s_) for a,c in zip(PZ,PZ[1:]) for dx,hh,s_ in((-1,8.28,.6),(-.4,8.28,.8),(.4,8.28,.5),(1,8.28,.9),(-.8,7.3,1.1),(0,7.3,1.3),(.8,7.3,.9),(.1,6.7,1.6))]
    for z in PZ:[K.sag(w,(-6.6,3.2+7.6+k*.25,z),(6.6,3.2+7.4+k*.3,z+R.uniform(-6,6)),.5+.4*k) for k in range(3)];[K.sag(w,(s*6.6,10.4,z),(s*11.5,3.2+R.uniform(4,8),z+R.uniform(-8,8)),.5) for s in(-1,1) for _ in range(2)]
    for x0 in np.arange(-300,300,28.):
        if abs(x0+14)>20:[K.sag(w,(x0,11.2+k*.3,-487),(x0+28,11.2+k*.3,-487),.6+.3*k) for k in range(4)]
    b.add('pole_old',IV(np.arange(-300,301,28.),3.2,-487,math.pi/2));E.mesh('wires1',w.arr());b.add('wires1',I());E.nosh.add('wires1')
    x=np.arange(-190,190,1.75);z=edge(x)+2.6;b.add('geobag',IV(x,1.0,z,R.uniform(-.25,.25,len(x)),R.uniform(.9,1.1,len(x)),np.ones((len(x),3))));b.add('geobag',IV(x+.8,.8,z+1.2,R.uniform(-.5,.5,len(x)),R.uniform(.9,1.1,len(x))));x=x[R.random(len(x))<.7];b.add('geobag',IV(x,1.55,edge(x)+2.,R.uniform(-.4,.4,len(x)),1.))
    for k in range(26):x=R.uniform(-170,170);b.add('slab',I(x,1.0+R.uniform(0,.5),float(edge(np.array([x]))[0])+R.uniform(2.5,7),R.uniform(0,6),R.uniform(.6,1.2),pitch=R.uniform(-.6,.6),roll=R.uniform(-.5,.5)))
    for k in range(12):
        x=-160+k*28+R.uniform(-8,8);zz=float(edge(np.array([x]))[0]);y=R.uniform(-.5,.5);b.add(PALM[k%3],I(x,1.5,zz+1.5,y,.85,ca=(1.1,.95,.6),pitch=1.35));b.add('roots',I(x,1.4,zz+1.6,y,1.2))
    n=170;x=R.uniform(-170,170,n);b.add('trash',IV(x,hgt_old(x,edge(x)+5+R.uniform(0,20,n)*0),edge(x)+5,R.uniform(0,6,n),1.));n=160;b.add('trash',IV(R.choice([-1,1],n)*R.uniform(4.5,8,n),3.2,-R.uniform(50,470,n),R.uniform(0,6,n),1.3))
    return b.items()
def jam_old(t):
    d={};r=np.random.default_rng(33)
    def put(x,z,yaw,kd):
        c=BUSC[r.integers(5)] if kd=='bus' else RICK[r.integers(4)] if kd=='erick' else (CARC[r.integers(8)],)*2;s=.35*math.sin(t*.5+x+z);d.setdefault(kd,[]).append(I(x+math.sin(yaw)*s,3.2,z+math.cos(yaw)*s,yaw,1,c[0],c[1]))
        if kd=='erick':d.setdefault('lungi|drive',[]).append(I(x+math.sin(yaw)*s,3.58,z+math.cos(yaw)*s,yaw,.92,(.6,.5,.3),(.3,.3,.5)))
    for x,yaw in((-3.6,0.),(-1.1,.04),(1.6,math.pi),(4.0,math.pi)):
        z=-60.-r.uniform(0,6)
        while z>-466:
            kd=('erick','car','erick','bus','suv','erick')[r.integers(6)];L={'bus':12.4,'car':5.3,'suv':5.4,'erick':4.0}[kd];put(x+r.uniform(-.3,.3),z-L/2,yaw+r.uniform(-.14,.14),kd);z-=L+r.uniform(.3,1.4)
    for k in range(34):
        a=r.uniform(0,6.28);q=r.uniform(3,17);put(q*math.cos(a),-480+q*math.sin(a),r.uniform(0,6.28),('erick','erick','car','erick','suv')[r.integers(5)]) if k<17 else None
    for sx in(-1,1):
        for z,yaw in((-477.6,sx*math.pi/2),(-482.4,-sx*math.pi/2)):
            x=22.
            while x<190:kd=('erick','car','bus','erick','suv')[r.integers(5)];L={'bus':12.4,'car':5.3,'suv':5.4,'erick':4.0}[kd];put(sx*(x+L/2),z,yaw+r.uniform(-.1,.1),kd);x+=L+r.uniform(.4,1.5)
    return [(k,np.array(v)) for k,v in d.items()]
def crowd_old():
    r=np.random.default_rng(10);P=People(7);n=170;sx=r.choice([-1,1],n);z=-r.uniform(55,470,n);x=sx*r.uniform(5.2,7.8,n);P.walk(x,z,x,z+r.choice([-1,1],n)*r.uniform(8,40,n),hgt_old,(.5,1.),['shirt','lungi','salwar','abaya','saree','tee','panjabi','lungi'])
    n=70;x=r.uniform(-160,160,n);z=r.uniform(-20,-4,n);P.walk(x,z,x+r.uniform(-30,30,n),z,hgt_old,(.6,1.1));n=40;a=r.uniform(0,6,n);q=r.uniform(10,20,n);P.put(q*np.cos(a),3.2,-480+q*np.sin(a),r.uniform(0,6,n),['stand','point','phone'],['shirt','lungi','panjabi','tee']);return P
# ---- bridge over the Payra (generic cable-stayed form, river along z, road along x)
DECK=24.
def deck_y(x):x=np.abs(np.asarray(x,float));return np.where(x<420,DECK,np.maximum(3.,DECK-(x-420)*.032))
def bridge(E):
    b=Bag();xs=np.array([-9000,-4000,-1600,-1000,-700,-560,-520,-480,480,520,560,700,1000,1600,4000,9000.]);g=strips(xs,np.linspace(-9000,9000,37),lambda x,z:np.interp(np.abs(x+0*z),[0,480,520,9000],[-5,-5,3,3]));E.mesh('gnd2',g);b.add('gnd2',I());E.nosh.add('gnd2')
    m=M();W=(.93,.93,.91);X=np.arange(-1200,1201,20.)
    for a,c in zip(X,X[1:]):
        ya,yc=float(deck_y(a)),float(deck_y(c));f=lambda x,y,z:(x,y,z)
        m.quad((a,ya,10.5),(c,yc,10.5),(c,yc,-10.5),(a,ya,-10.5),(.30,.31,.33),1)
        for sg in(-1,1):
            m.quad((a,ya+.02,sg*9.6),(c,yc+.02,sg*9.6),(c,yc+.02,sg*9.45),(a,ya+.02,sg*9.45),(.95,.95,.95),1);m.quad((a,ya-2.4,sg*6.5),(c,yc-2.4,sg*6.5),(c,yc,sg*10.5),(a,ya,sg*10.5),W,1);m.quad((a,ya,sg*10.5),(c,yc,sg*10.5),(c,yc+1.1,sg*10.5),(a,ya+1.1,sg*10.5),W,1);m.quad((a,ya,sg*10.2),(c,yc,sg*10.2),(c,yc+1.1,sg*10.2),(a,ya+1.1,sg*10.2),W,1);m.quad((a,ya+1.1,sg*10.5),(c,yc+1.1,sg*10.5),(c,yc+1.1,sg*10.2),(a,ya+1.1,sg*10.2),W,1)
            m.quad((a,ya+.02,sg*5.),(a+9,ya+.02+(yc-ya)*.45,sg*5.),(a+9,ya+.02+(yc-ya)*.45,sg*5.18),(a,ya+.02,sg*5.18),(.95,.95,.95),1)
        m.quad((a,ya-2.4,6.5),(c,yc-2.4,6.5),(c,yc-2.4,-6.5),(a,ya-2.4,-6.5),W,1);m.box(((a+c)/2,(ya+yc)/2+.3,0),(20,.6,1.4),W,1)
    for x in np.arange(-1160,1161,40.):
        y=float(deck_y(x))
        if y>6 and min(abs(x-q) for q in(-240,0,240))>110:m.box((x,y/2-4,0),(2.6,y+4,7.),W,1);m.box((x,y-2.9,0),(3.2,1.2,12),W,1)
    for x in(-240,0,240):
        m.box((x,DECK/2-5,0),(7,DECK+6,14),W,1);m.lathe([(13,-6),(13,2.5),(0,2.6)],(.82,.80,.76),1,0,28,(x,0,0),.7,1)
        m.loft([[(x-2.1,DECK,-1.3),(x+2.1,DECK,-1.3),(x+2.1,DECK,1.3),(x-2.1,DECK,1.3)],[(x-1.4,DECK+36,-1.0),(x+1.4,DECK+36,-1.0),(x+1.4,DECK+36,1.),(x-1.4,DECK+36,1.)]],W,1);m.box((x,DECK+36.6,0),(3.4,1.2,2.6),(.90,.30,.16),3)
        for k in range(12):
            for sg in(-1,1):m.tube((x,DECK+34-k*1.7,0),(x+sg*(112-k*8.2),DECK+.5,0),.13,(.98,.80,.24),3,0,6)
    E.mesh('bridge',m.arr());b.add('bridge',I())
    x=np.arange(-900,901,30.);b.add('lamp1',IV(x,deck_y(x),9.9,math.pi/2));b.add('lamp1',IV(x,deck_y(x),-9.9,-math.pi/2))
    n=3600;x=R.choice([-1,1],n)*(530+R.exponential(500,n));z=R.uniform(-2600,1300,n);f=np.sin(x*.011+z*.004)+np.sin(z*.012+1)+R.normal(size=n)*.4;w=((f>.3)|(np.abs(x)<600))&(np.abs(z)>22);trees(b,MAN+RAIN+PALM+['banana'],x[w],z[w],3,(.8,1.3))
    for k in range(120):x=R.choice([-1,1])*(600+R.exponential(500));z=R.uniform(-1800,900);abs(z)>40 and b.add(f'hs{R.integers(3)}',I(x,3,z,R.uniform(0,6),.75,pick(WALL),pick(TRIM)))
    return b.items()
def bridge_traffic(t):
    o={};r=np.random.default_rng(14)
    for z,v,sg in((3.4,15,1),(7.4,12.5,1),(-3.4,-15,-1),(-7.4,-12.5,-1)):
        n=46
        for k in range(n):
            u=(k*2200/n+r.uniform(-9,9)+v*t)%2200-1100;kd=('bus','car','bus','suv','car')[r.integers(5)];c=BUSC[r.integers(5)] if kd=='bus' else (CARC[r.integers(8)],)*2;y=float(deck_y(u));sl=0 if abs(u)<420 else .032*(-1 if u*sg>0 else 1);o.setdefault(kd,[]).append(I(u,y,z,sg*math.pi/2,1,c[0],c[1],pitch=-sl))
    return [(k,np.array(v)) for k,v in o.items()]
# ---- street section (cut-away): z<0 is the street, cut face at z=0
def section(E):
    b=Bag();xs=np.array([-400,-60,-22.6,-19.6,-15.2,-12.6,-11.1,-3.2,3.2,11.1,12.6,15.2,19.6,22.6,60,400.]);g=strips(xs,np.array([-900,-300,-100,-40,-10,0.]),lambda x,z:0*x*z);E.mesh('gnd3',g);b.add('gnd3',I());E.nosh.add('gnd3')
    m=M();f=lambda x0,x1,y0,y1,c,mt=10,z=0:m.quad((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),c,mt)
    f(-400,400,-60,-1.3,(.66,.47,.32));f(-400,400,-1.3,-.75,(.80,.62,.42))
    f(-11.1,-3.2,-.75,-.35,(.72,.70,.68));f(3.2,11.1,-.75,-.35,(.72,.70,.68));f(-11.1,-3.2,-.35,0,(.22,.22,.24),1);f(3.2,11.1,-.35,0,(.22,.22,.24),1);f(-400,-11.1,-.75,0,(.55,.40,.26));f(11.1,400,-.75,0,(.55,.40,.26));f(-3.2,3.2,-.75,0,(.50,.36,.23))
    for sx in(-1,1):f(sx*12.6 if sx>0 else -15.2,15.2 if sx>0 else -12.6,-.3,0,(.62,.30,.22),1,.005);f(15.2 if sx>0 else -19.6,19.6 if sx>0 else -15.2,-.3,0,(.80,.77,.72),1,.005)
    # utility duct (right) and storm drain (both sides)
    m.box((17.4,-1.75,-.9),(3.6,2.3,2.2),(.80,.80,.78),1);m.box((17.4,-1.75,.02),(3.1,1.8,.06),(.10,.11,.12),1)
    for i,c in enumerate(((.95,.30,.12),(.98,.76,.12),(.12,.48,.88),(.16,.68,.36))):
        for j in range(2):m.tube((16.35+i*.70,-2.25+j*.95,-.2),(16.35+i*.70,-2.25+j*.95,.7),.24,c,3,0,14);m.tube((16.35+i*.70,-2.25+j*.95,.7),(16.35+i*.70,-2.25+j*.95,.72),.17,(.95,.60,.28),16,0,12,cap=True)
    for sx in(-1,1):m.tube((sx*9.6,-2.2,-2),(sx*9.6,-2.2,.12),1.15,(.82,.82,.80),1,0,28);m.tube((sx*9.6,-2.2,.0),(sx*9.6,-2.2,.125),.98,(.12,.14,.16),1,0,28,cap=True);m.box((sx*10.6,-.55,-.4),(.5,1.2,.9),(.80,.80,.78),1);m.box((sx*10.6,.02,-.55),(.7,.05,1.0),(.35,.37,.40),3)
    for sx in(-1,1):
        th=np.linspace(math.pi*1.12,math.pi*1.88,18);c=(sx*9.6,-2.2+.98*math.sin(math.pi*1.12),.15)
        m.raw([p for a_,b_ in zip(th,th[1:]) for p in(c,(sx*9.6+.98*math.cos(a_),-2.2+.98*math.sin(a_),.15),(sx*9.6+.98*math.cos(b_),-2.2+.98*math.sin(b_),.15))],(0,.3,.95),0,(.16,.50,.66),3)
    E.mesh('cut',m.arr());b.add('cut',I())
    zz=np.arange(-2,-400,-4.);b.add('kerb',np.concatenate([IV(np.full(len(zz),x),0,zz) for x in(-3.2,3.2,-11.1,11.1,-12.6,12.6,-15.2,15.2)]))
    for sx in(-2.35,2.35):
        for k,z in enumerate(zz[:60]):b.add(('hedge','hedgep','hedge','hedgey')[k%4],I(sx,.1,z,0,1,ca=GRN(1)[0]))
    z=np.arange(-5,-400,-9.);trees(b,PALM,np.zeros(len(z[::2])),z[::2],.1);trees(b,JH,np.zeros(len(z[1::2])),z[1::2],.1,(.75,.95))
    for sx in(-1,1):
        z=np.arange(-9,-400,-26.);b.add('lamp1',IV(np.full(len(z),sx*11.8),0,z,math.pi if sx>0 else 0.));z=np.arange(-6,-400,-14.);trees(b,KR+RAIN,np.full(len(z),sx*23.),z,0,(.75,1.));z=-12.
        while z>-330:b.add(f'hs{R.integers(5)}',I(sx*37,0,z,-sx*math.pi/2,1,pick(WALL),pick(TRIM)));z-=R.uniform(16,20)
        for k in range(20):b.add(SH[k%5],I(sx*11.85,.05,-4-k*8,k,.72,ca=GRN(1)[0]))
    w=M();PZ=np.arange(-3,-200,-24.)
    for a,c in zip(PZ,PZ[1:]):
        for sx in(-1,1):[K.sag(w,(sx*16+dx,hh,a),(sx*16+dx,hh,c),s_,.03) for dx,hh,s_ in((-1,8.28,.6),(-.4,8.28,.9),(.4,8.28,.5),(1,8.28,1.),(-.8,7.3,1.2),(0,7.3,1.5),(.8,7.3,.9))]
    for a in PZ:[K.sag(w,(-16,7.4+k*.3,a),(16,7.2+k*.3,a-4),.7+.4*k,.03) for k in range(4)]
    E.mesh('wires3',w.arr());return b.items()

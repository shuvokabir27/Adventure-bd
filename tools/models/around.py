# everything outside the old town: marine drive, jungles, islands, hills, fishing port, Mishripara. meshes + where they stand
import math,numpy as np,kit as K
from kit import M,Rm
import world as W,terra
from terra import ter,hgt,deck
R=np.random.default_rng(2024);TAU=2*math.pi;pi=math.pi
def meshes(E):
    m=M();m.box((0,0,0),(1,.02,1),(.05,.16,.20),12,faces='Y');E.mesh('wat',m.arr())
    import ghat;ghat.meshes(E)
    # small bridge of the marine drive; decks carry the painted ground (material 0)
    m=M();X=np.arange(-28,28.1,4.)
    for a,b in zip(X[:-1],X[1:]):
        ya,yb=float(deck(2610+a,-118)),float(deck(2610+b,-118));m.quad((a,ya,9.5),(b,yb,9.5),(b,yb,-9.5),(a,ya,-9.5),(1,1,1),0)
        for s in(-1,1):
            m.quad((a,ya-1.1,s*9.5),(b,yb-1.1,s*9.5),(b,yb+.35,s*9.5),(a,ya+.35,s*9.5),(.95,.94,.90),1)
            for h in(.6,1.0):m.tube((a,ya+h,s*9.4),(b,yb+h,s*9.4),.05,(.95,.95,.95),3,0,6)
            m.tube((a,ya,s*9.4),(a,ya+1.05,s*9.4),.06,(.08,.46,.62),3,0,6)
    for x in(-12,12):
        for z in(-7,0,7):m.tube((x,-3,z),(x,4.2,z),.6,(.80,.79,.75),1,0,10)
    E.mesh('kbridge',m.arr())
    m=M();Z=np.arange(-62,119,3.)   # wooden footbridge to Bashudha
    for i,(a,b) in enumerate(zip(Z[:-1],Z[1:])):
        ya,yb=float(deck(2900,a)),float(deck(2900,b));m.quad((-1.6,yb,b),(1.6,yb,b),(1.6,ya,a),(-1.6,ya,a),(.80,.57,.37),5);m.quad((-1.6,ya-.16,a),(1.6,ya-.16,a),(1.6,yb-.16,b),(-1.6,yb-.16,b),(.45,.31,.20),5)
        for s in(-1,1):
            m.quad((s*1.6,ya-.16,a),(s*1.6,yb-.16,b),(s*1.6,yb,b),(s*1.6,ya,a),(.62,.42,.27),5);m.tube((s*1.55,-4,a),(s*1.55,ya+1.1,a),.08,(.52,.35,.22),5,0,6);m.tube((s*1.55,ya+1.05,a),(s*1.55,yb+1.05,b),.045,(.92,.88,.78),5,0,5);m.tube((s*1.55,ya+.55,a),(s*1.55,yb+.55,b),.03,(.92,.88,.78),5,0,4)
    a_=m.arr();a_[:,2]-=28;E.mesh('fbridge',a_)
    m=M();m.box((0,-1.9,0),(10,3.9,10.6),(.80,.79,.76),1)   # quay, 10 m along x, its face to +z
    for x in(-3,3):m.tube((x,.0,-4.6),(x,.42,-4.6),.17,(.95,.75,.10),3,0,8,cap=True);m.box((x,-1.1,-5.35),(.5,1.6,.2),(.10,.10,.11),1)
    E.mesh('quay',m.arr())
    m=M()   # auction shed, open on all sides
    for x in np.arange(-21,21.1,7):
        for s in(-1,1):m.box((x,2.4,s*6.4),(.4,4.8,.4),(.92,.91,.86),1)
    g=M();K.gable(g,46.,15.,4.8,2.3,.7,(.20,.50,.78),13);m.add(g);m.box((0,.06,0),(45,.14,14.4),(.74,.75,.74),7)
    m.quad((-22,4.72,-6.9),(22,4.72,-6.9),(22,4.72,6.9),(-22,4.72,6.9),(1.35,1.38,1.4),1)
    for z in(-3.2,3.2):
        for x in(-14,0,14):m.tube((x,4.3,z),(x+1.4,4.3,z),.05,(1,1,.95),15,0,5)
    E.mesh('ahat',m.arr())
    def fish(m,x,y,z,a,l,c):
        r=Rm(a);P=lambda *q:r@np.array(q)+np.array([x,y,z]);n=6;secs=[]
        for t,w,h in((-.5,.02,.04),(-.25,.10,.20),(.1,.13,.25),(.38,.08,.16),(.5,.02,.03)):secs.append([P(w*l*.8*math.cos(q),h*l*.42*math.sin(q)*.6,t*l) for q in np.linspace(0,TAU,n+1)[:-1]])
        m.loft(secs,c,3);m.raw([P(0,.0,-.46*l),P(.12*l,.01,-.68*l),P(-.12*l,.01,-.68*l)],(0,1,0),0,tuple(v*.8 for v in c),3)
    for k in range(3):   # baskets of fish: hilsa, rupchanda, mixed with crushed ice
        m=M();c=[(.12,.36,.72),(.86,.24,.16),(.95,.62,.12)][k];m.box((0,.03,0),(1.0,.05,.66),c,1)
        for s in(-1,1):m.box((s*.49,.18,0),(.04,.32,.66),c,1);m.box((0,.18,s*.32),(1.0,.32,.04),c,1)
        m.box((0,.24,0),(.94,.06,.6),(.93,.96,.98),1)
        for i in range(9):fish(m,R.uniform(-.34,.34),.30+.015*i,R.uniform(-.14,.14),pi/2+R.uniform(-.35,.35)+(pi if i%2 else 0),.46,[(.86,.88,.92),(.92,.86,.78),(.76,.80,.86)][k])
        E.mesh(f'fcrate{k}',m.arr())
    m=M()   # the day's catch laid out on the floor in heaps
    for i in range(34):q=R.uniform(0,TAU);d=R.uniform(0,.9);fish(m,d*math.cos(q),.08+.22*(1-d),d*math.sin(q)*.7,R.uniform(0,TAU),.55,[(.86,.88,.92),(.80,.84,.90),(.93,.80,.74)][i%3])
    E.mesh('fheap',m.arr())
    m=M()
    for x,z,c in((0,0,(.10,.34,.70)),(.66,.1,(.10,.34,.70)),(.3,.6,(.85,.30,.12))):m.tube((x,0,z),(x,.92,z),.29,c,1,0,12,cap=True)
    E.mesh('drums',m.arr());m=M();m.box((0,.4,0),(1.5,.8,.9),(.95,.42,.12),1);m.box((0,.84,0),(1.56,.1,.96),(.97,.96,.94),1);E.mesh('icebox',m.arr())
    m=M()   # net hung up to dry
    for x in(-4,0,4):m.tube((x,0,0),(x,2.3,0),.05,(.55,.38,.24),5,0,6)
    m.tube((-4,2.2,0),(4,2.2,0),.03,(.55,.38,.24),5,0,5)
    for i in range(33):x=-4+i*.25;m.tube((x,2.2,0),(x+.12*math.sin(i),.35+.15*math.sin(i*1.7),.12*math.sin(i*2.3)),.012,(.10,.45,.42),23,0,3)
    for i in range(8):m.tube((-4,2.1-i*.23,.02),(4,2.1-i*.23,.02),.010,(.10,.45,.42),23,0,3)
    E.mesh('net',m.arr())
    for k,c in enumerate([(.95,.42,.10),(.10,.55,.62),(.96,.80,.14)]):   # ridge tent
        m=M();w,l,h=1.25,1.6,1.7;d=tuple(v*.78 for v in c)
        for s in(-1,1):m.quad((s*w,0,l),(s*w,0,-l),(0,h,-l*.9),(0,h,l*.9),c,1);m.tube((s*w*1.45,0,l*1.2),(0,h,l*.9),.012,(.95,.95,.9),23,0,3);m.tube((s*w*1.45,0,-l*1.2),(0,h,-l*.9),.012,(.95,.95,.9),23,0,3)
        m.raw([(-w,0,-l),(0,h,-l*.9),(w,0,-l)],(0,.1,-1),0,d,1);m.raw([(-w,0,l),(-.35,0,l*.98),(0,h,l*.9)],(0,.1,1),0,d,1);m.raw([(w,0,l),(0,h,l*.9),(.35,0,l*.98)],(0,.1,1),0,d,1);m.raw([(-.35,0,l*.9),(.35,0,l*.9),(0,h,l*.85)],(0,.1,1),0,(.10,.10,.12),1);E.mesh(f'tent{k}',m.arr())
    m=M()   # camp fire with logs to sit on
    for i in range(7):q=i*TAU/7;m.tube((.34*math.cos(q),.03,.34*math.sin(q)),(.05*math.cos(q+1),.42,.05*math.sin(q+1)),.045,(.36,.23,.14),10,0,6)
    for i in range(10):q=i*TAU/10;m.ball((.55*math.cos(q),.07,.55*math.sin(q)),.11,(.56,.54,.50),1,0,6)
    m.lathe([(.16,.05),(.12,.35),(0,.72)],(1.,.50,.10),8,0,7)
    for q in(.4,2.5,4.6):m.tube((1.7*math.cos(q)-.8*math.sin(q),.2,1.7*math.sin(q)+.8*math.cos(q)),(1.7*math.cos(q)+.8*math.sin(q),.2,1.7*math.sin(q)-.8*math.cos(q)),.19,(.48,.32,.20),10,0,8,cap=True)
    E.mesh('camp',m.arr())
    # gulls: one standing, one flying in two parts (the wings are beaten by squeezing them flat and over)
    WHT,GRY,BLK,YL=(.97,.97,.96),(.62,.66,.71),(.10,.10,.12),(.96,.62,.12)
    def body(m,y,p):
        S=[(-.24,.015),(-.14,.05),(0,.075),(.10,.062),(.16,.045),(.21,.048),(.255,.02)];m.loft([[(r*math.cos(a)*.9,y+r*math.sin(a)+(z*p if z<.12 else .12*p+(z-.12)*(p+.35)),z) for a in np.linspace(0,TAU,7)[:-1]] for z,r in S],WHT,23);yy=y+.12*p+.10*(p+.35);m.tube((0,yy,.22),(0,yy-.012,.30),.011,YL,23,0,4,.003)
        for s in(-1,1):m.ball((s*.034,yy+.016,.215),.007,BLK,23,0,4)
    m=M();body(m,.20,.25)
    for s in(-1,1):m.quad((s*.075,.23,.09),(s*.05,.25,.09),(s*.012,.20,-.30),(s*.05,.15,-.24),GRY,23);m.tube((s*.03,.0,.0),(s*.03,.15,.0),.007,YL,23,0,4);m.box((s*.03,.005,.02),(.03,.01,.05),YL,23)
    E.mesh('gulls',m.arr());m=M();body(m,0,.05);E.mesh('gullb',m.arr());m=M()
    for s in(-1,1):m.quad((s*.05,.02,.09),(s*.05,.02,-.08),(s*.36,.17,-.07),(s*.36,.17,.10),WHT,23);m.quad((s*.36,.17,.10),(s*.36,.17,-.07),(s*.70,.10,-.13),(s*.66,.11,-.02),GRY,23);m.raw([(s*.66,.11,-.02),(s*.70,.10,-.13),(s*.82,.06,-.16)],(0,1,0),0,BLK,23)
    E.mesh('gullw',m.arr())
    m=M()   # driftwood: a dead tree on the sand, roots up
    m.tube((0,.45,0),(.4,.35,5.2),.30,(.52,.43,.34),10,0,8,.16);m.tube((.25,.5,2.6),(1.6,1.5,3.7),.11,(.50,.41,.32),10,0,6,.04);m.tube((.3,.45,3.6),(-1.0,1.3,4.6),.09,(.50,.41,.32),10,0,6,.03)
    for i in range(15):q=i*TAU/15;d=R.uniform(.8,1.35);m.tube((0,.45,0),(d*math.cos(q),.45+d*math.sin(q)*.8,-.35+R.uniform(-.3,.2)),.075,(.46,.37,.29),10,0,5,.015)
    E.mesh('drift',m.arr())
    m=M()   # breathing roots of the mangrove
    for i in range(26):x,z=R.normal(0,.8,2);m.tube((x,-.1,z),(x+R.normal()*.03,R.uniform(.16,.42),z),.022,(.40,.32,.24),10,0,4,.008)
    E.mesh('pneu',m.arr())
    m=M()   # low rail beside the marine drive
    for x in(-6,-2,2):m.box((x,.36,0),(.22,.72,.22),(.95,.95,.93),1);m.box((x,.74,0),(.26,.06,.26),(.08,.46,.62),1)
    for h in(.32,.56):m.tube((-6,h,0),(6,h,0),.045,(.95,.95,.93),3,0,6)
    E.mesh('mrail',m.arr());m=M()
    for x in(-2,0,2):m.box((x,.55,0),(.10,1.1,.10),(.95,.94,.90),5)
    for h in(.45,.88):m.box((0,h,0),(4.0,.11,.05),(.95,.94,.90),5)
    E.mesh('fence',m.arr())
GAPS=(752,1000,1250,1500,1650,1900,2200,2500,2900,3200,3520,3880,-1000,-1250,-1500,-1950,-2300)
def sboat(E):   # open speedboat one steers oneself
    m=M();P=[];n=12
    for k in range(n):
        t=k/(n-1);z=-3.4+t*7.2;w=1.22*(1-max(0,t-.45)**2.2*3.55)+.0;w=max(w,.03);u=max(0,t-.4);P.append([(-w,.98+.75*u*u,z),(-w*.90,.42+.8*u*u,z),(-w*.45,-.10+.9*u*u,z),(0,-.30+1.15*u*u,z),(w*.45,-.10+.9*u*u,z),(w*.90,.42+.8*u*u,z),(w,.98+.75*u*u,z)])
    P=np.array(P)
    for a,b in((0,1),(5,6)):m.loft(P[:,[a,b]],(.96,.97,.97),3,0,False)
    m.loft(P[:,[1,2,3,4,5]],(.06,.36,.62),3,0,False);m.quad(P[0][0],P[0][6],P[0][5],P[0][1],(.96,.97,.97),3);m.quad(P[0][1],P[0][5],P[0][4],P[0][2],(.06,.36,.62),3)
    m.loft([[(q[0][0]*.93,.50+(q[0][1]-.98)*.6,q[0][2]),(q[6][0]*.93,.50+(q[0][1]-.98)*.6,q[0][2])] for q in P],(.80,.62,.42),5,0,False)
    m.loft([[(q[0][0],q[0][1]+.02,q[0][2]),(0,q[0][1]+.08,q[0][2]),(q[6][0],q[0][1]+.02,q[0][2])] for q in P[8:]],(.96,.97,.97),3,0,False)
    for k in range(1,n):
        for i in(0,6):m.tube(P[k-1][i],P[k][i],.06,(.95,.42,.10),3,0,6)
    m.box((0,.86,.95),(1.0,.74,.36),(.94,.95,.95),3);m.box((0,1.42,1.06),(1.05,.42,.03),(.25,.40,.46),3)
    A=np.linspace(0,TAU,13);[m.tube((.17*math.cos(a),1.16+.17*math.sin(a)*.8,.70-.17*math.sin(a)*.5),(.17*math.cos(b),1.16+.17*math.sin(b)*.8,.70-.17*math.sin(b)*.5),.018,(.08,.08,.09),23,0,5) for a,b in zip(A[:-1],A[1:])]
    for z in(-1.5,-2.5):m.box((0,.72,z),(1.9,.40,.50),(.92,.34,.14),1);m.box((0,.96,z-.2),(1.9,.30,.10),(.95,.93,.88),1)
    m.box((0,1.05,-3.62),(.46,.62,.50),(.12,.12,.14),3);m.box((0,.35,-3.64),(.16,.9,.22),(.20,.20,.22),3);m.tube((-1.0,.98,-3.2),(-1.0,2.5,-3.2),.02,(.9,.9,.9),3,0,5);m.quad((-1.,2.05,-3.2),(-1.,2.05,-3.95),(-1.,2.5,-3.95),(-1.,2.5,-3.2),(.02,.42,.30),1);m.lathe([(.13,.0),(.13,.012)],(.92,.10,.12),1,0,10) if 0 else None
    a=m.arr();a[:,7]=a[:,7];E.mesh('sboat',a);m=M()
    for s in(-1,1):
        for i in range(90):
            t=(i/90)**1.25;x=s*(1.0+3.4*t)+R.normal()*.16*(1+t);z=1.7-12*t+R.normal()*.25;q=R.uniform(.05,.15)*(1.2-.75*t);m.lathe([(q,0),(q*.5,.05*(1-t)+.01),(0,.06*(1-t)+.012)],(1.25,1.3,1.3),23,0,6,(x,0,z),R.uniform(.6,1.),R.uniform(1.,1.9))
    for i in range(80):t=(i/80)**1.2;q=R.uniform(.05,.17)*(1.1-.7*t);m.lathe([(q,0),(0,.03)],(1.25,1.3,1.3),23,0,6,(R.normal()*(.32+.3*t),0,-3.9-9*t),1,1.5)
    E.mesh('wake',m.arr())
def place(B,add):
    def put(n,x,z,yaw=0.,s=1.,ca=(1,1,1),cb=(1,1,1),y=None,**k):
        x=np.atleast_1d(np.asarray(x,float));z=np.broadcast_to(np.asarray(z,float),x.shape);r=W.IV(x,hgt(x,z) if y is None else np.broadcast_to(y,x.shape),z,yaw,s,ca,cb,**k);B[n]=np.concatenate([B[n],r]) if n in B else r
    # --- make room
    def kill(f,only=None,no=()):
        for n in list(B):
            if n in no or only and not n.startswith(only):continue
            a=B[n];B[n]=a[~f(a[:,3],a[:,11])]
    road=lambda x,z:((np.abs(x)>655)&(np.abs(z+118)<9.8)&(x>-2665)&(x<3930));kill(road)
    kill(lambda x,z:(np.abs(z+1810)<78)&(x>-2990)|(np.abs(x+2850)<122)|(np.abs(x-2610)<44)&(z>-450)&(z<30))
    kill(lambda x,z:(np.abs(x)<24)&(z<-1684)&(z>-1936));kill(lambda x,z:(x>20)&(x<205)&(z<-1672)&(z>-1955));kill(lambda x,z:(x>3190)&(x<3860)&(z>-560)&(z<-100))
    for x0,z0 in((705,-215),(-705,-215),(1650,-486)):kill(lambda x,z:(np.abs(x-x0)<6.5)&(z>z0)&(z<-100))
    kill(lambda x,z:(np.abs(x-1585)<48)&(z<-487)&(z>-560));kill(lambda x,z:(np.abs(x)>1000)&(np.abs(z+480)<10.5));kill(lambda x,z:(np.abs(x-3905)<20)&(np.abs(z+118)<20)|(np.abs(np.abs(x)-705)<14)&(np.abs(z+118)<14)|(np.abs(x+2640)<18)&(np.abs(z+118)<18))
    # --- water of rivers, creek and lake
    add('wat',600,.08,-1810,0,(6900,1,150));add('wat',-2850,.09,-1330,0,(226,1,2664));add('wat',2610,.08,-219,0,(66,1,446));add('wat',3520,3.2,-330,0,(180,1,104))
    add('hbridge',0,0,-1810);add('kbridge',2610,0,-118);add('fbridge',2900,0,28)
    # --- trees
    G=W.GRN;pal=['palm0','palm1','palm2'];jh=['jhau0','jhau1','jhau2'];br=['mango0','mango1','mango2','rain0','rain1','rain2']
    def trees(ks,x,z,s=(.85,1.2),t=(1,1,1)):
        x,z=np.asarray(x,float),np.asarray(z,float);k=R.integers(len(ks),size=len(x))
        for i,q in enumerate(ks):
            w=k==i
            if w.any():n=int(w.sum());put(q,x[w],z[w],R.uniform(0,TAU,n),R.uniform(*s,n),G(n)*np.array(t))
    def scat(x0,x1,z0,z1,d,ok=lambda x,z:np.ones(len(x),bool)):   # jittered grid
        X,Z=np.meshgrid(np.arange(x0,x1,d),np.arange(z0,z1,d));x=(X+R.uniform(-.45,.45,X.shape)*d).ravel();z=(Z+R.uniform(-.45,.45,Z.shape)*d).ravel();w=ok(x,z);return x[w],z[w]
    dry=lambda x,z:(ter(x,z)>3.6)&(np.abs(x-1650)>6.5)
    # palms and lamps down both sides of the marine drive
    E_=np.concatenate([np.arange(735,2575,13.),np.arange(2650,3885,13.)]);Wt=-np.arange(735,2610,13.)
    for X in(E_,Wt):
        trees(pal,X+R.uniform(-.6,.6,len(X)),np.full(len(X),-107.2),(.85,1.1));trees(pal,X[::2]+6.5,np.full(len(X[::2]),-126.6),(.85,1.1));q=X[1::3]+6.5;put('lamp_prom',q,-113.1);q=X[::1]+0.;q=X[[i%3!=0 for i in range(len(X))]];q=q[[min(abs(v-c) for c in GAPS)>11 for v in q]];put('mrail',q,-108.4);x=X[::4]+4;put('bench',x,-109.7,0.)
        n=len(X);k=R.integers(5,size=n*2);x=np.concatenate([X+3.5,X+9]);z=np.full(n*2,-125.4)
        for i,c in enumerate(('pink','gold','white','green','red')):put('sh_'+c,x[k==i],z[k==i],R.uniform(0,TAU,int((k==i).sum())),R.uniform(.8,1.2,int((k==i).sum())))
    # Gangamati jungle: thick on both sides of the road, a trail inside, jhau towards the sea
    trail=lambda cx:(lambda x,z:(np.abs(x-cx-6*np.sin(z/22))>3.2)|(z<-262));tg=trail(1900)
    w=lambda x,z:dry(x,z)&tg(x,z)&(np.hypot(x-1900,z+240)>15)
    trees(br+['mango0','mango1'],*scat(1690,2560,-250,-131,8.6,w),s=(.75,1.25),t=(.86,.95,.84));trees(br,*scat(1690,2560,-430,-250,15,w),s=(.9,1.35),t=(.86,.95,.84));trees(['banana'],*scat(1690,2560,-200,-130,27,w));trees(['sh_green','sh_green','sh_white'],*scat(1690,2560,-215,-130,7.4,w),s=(1.,1.9),t=(.8,.95,.75))
    trees(jh,*scat(1560,2560,-104,-92,7.5,dry),s=(.7,1.15));trees(jh+br,*scat(1690,2560,-103,-93,17,dry),s=(.6,.85))
    for x,z in scatpt(R,1700,2540,-92,-86,26):put('pneu',x,z,R.uniform(0,TAU),R.uniform(.8,1.3))
    # Lembur bon: keora and bain trees down to the sand, roots, fallen trunks washed by the tide
    tl=trail(-1950);w=lambda x,z:dry(x,z)&tl(x,z)&(np.hypot(x+1950,z+240)>15)
    trees(br[:3]+['rain1','jhau1'],*scat(-2560,-1560,-240,-131,8.8,w),s=(.7,1.05),t=(.95,1.0,.78));trees(br,*scat(-2560,-1560,-420,-240,15,w),s=(.85,1.2),t=(.9,1,.8));trees(['sh_green'],*scat(-2560,-1560,-205,-130,7.6,w),s=(1.,1.8),t=(.85,.98,.7))
    ls=lambda x,z:(ter(x,z)>1.4)&(np.abs(x+1950)>16)&(np.abs(z+118)>11);x,z=scat(-2520,-1600,-104,-74,11.5,ls);trees(['mango1','jhau0','jhau2','mango2'],x,z,(.5,.85),(.95,1.,.78));put('pneu',x+1.2,z+1.,R.uniform(0,TAU,len(x)),1.2);x,z=scat(-2520,-1600,-66,-34,27);put('drift',x,z,R.uniform(0,TAU,len(x)),R.uniform(.7,1.2,len(x)));x,z=scat(-2520,-1600,-70,-30,24);put('roots',x,z,R.uniform(0,TAU,len(x)),R.uniform(.7,1.2,len(x)))
    # Fatrar bon beyond the river mouth
    f=lambda x,z:(ter(x,z)>1.3)&(np.abs(x+3080)>6+0*z)&~((np.hypot(x+3080,z+130)<16))
    trees(br[:3]+['rain0','jhau1','palm1'],*scat(-3500,-2966,-250,-78,10,f),s=(.7,1.15),t=(.82,.95,.76));trees(br,*scat(-3620,-2966,-900,-250,24,f),s=(.95,1.35),t=(.82,.95,.76));trees(['sh_green'],*scat(-3400,-2966,-190,-84,9,f),s=(1.1,2.),t=(.8,.95,.7));x,z=scat(-3400,-2966,-84,-56,11,f);put('pneu',x,z,0,1.3)
    # mini Switzerland: open grass hills, thin rows of jhau, a lake, tents, a white fence
    h=lambda x,z:(np.hypot((x-3520)/75,(z+330)/42)>1.35)&(np.abs(x-3520)>5)
    trees(jh,*scat(3215,3850,-545,-485,9,h),s=(.8,1.3));trees(jh,*scat(3240,3830,-470,-140,46,h),s=(.65,1.1));trees(jh,*scat(3850,4150,-520,-140,13,dry),s=(.7,1.2));trees(jh,*scat(2660,3215,-230,-131,14,dry),s=(.7,1.2));trees(br+pal,*scat(2660,3200,-520,-230,24,dry))
    x=np.concatenate([np.arange(3244,3512,4.),np.arange(3530,3806,4.)]);put('fence',x,-132.);trees(['tuft'],*scat(3240,3830,-480,-150,9,h),s=(.7,1.3))
    for c in('pink','gold','white'):trees(['sh_'+c],*scat(3250,3820,-300,-140,30,h),s=(.7,1.))
    for i,(x,z) in enumerate([(3488,-272),(3496,-262),(3545,-268),(3556,-276),(3470,-284),(3572,-290),(3440,-268)]):put(f'tent{i%3}',x,z,R.uniform(-.7,.7),1.2)
    put('camp',3520,-276);put('camp',3462,-272);put('bench',[3505,3535,3590],[-287.5,-287.5,-306],pi);put('cot0',[3282,3318],-152.,0.,1.);put('cot1',[3722,3758],-152.,0.,1.);put('umbrella',[3500,3540],-284.)
    trees(['mango0','rain1'],[3420,3605,3700],[-262,-292,-262],(.8,1.))
    # Kauar char: the far eastern beach
    trees(jh,*scat(3830,4170,-104,-88,8,lambda x,z:(np.hypot(x-3905,z+118)>21)&(np.abs(x-3880)>8)),s=(.7,1.1));put('umbrella',[3850,3860,3890,3900],-50.);put('lounger',[3848,3851.,3858.,3861.],-49.,0.);put('fishboat',[3950,3972,4010],[-22,-26,-20],[.3,-.4,.2],1.2,[(.13,.42,.66),(.75,.2,.14),(.95,.65,.14)],(.95,.92,.85),y=1.0)
    # Bashudha island: palms, cottages, hammocks' shade, a ring of flowers
    cx,cz=2900,175;isl=lambda x,z:(ter(x,z)>2.0)&(np.abs(x-2900)>4.5)&(np.hypot(x-2900,z-165)>9)
    trees(pal,*scat(2770,3030,100,250,12.5,lambda x,z:(ter(x,z)>1.3)&isl(x,z+0)|(ter(x,z)>1.0)&(ter(x,z)<2.0)&(np.abs(x-2900)>5)),s=(.8,1.2));trees(['mango0','mango2','jhau1'],*scat(2800,3000,140,230,21,isl),s=(.6,.9))
    for c in('pink','gold','red'):trees(['sh_'+c],*scat(2790,3010,120,230,19,isl),s=(.8,1.2))
    put('cot0',[2852,2948],[168,168],[.5,-.5]);put('cot1',[2858,2942],[202,202],[.3,-.3]);put('bench',[2888,2912,2900],[150,150,214],[0,0,0]);put('umbrella',[2826,2976,2890,2910],[150,150,226,226]);put('lounger',[2824.6,2974.6,2888.6,2908.6],[151,151,227,227]);put('lamp_prom',[2894,2906,2894,2906],[128,128,190,190]);put('camp',2900,182)
    # Char Bijoy: bare sand far out at sea; young jhau planted in rows, flags, a few tents
    X,Z=np.meshgrid(np.arange(1010,1130,6.),np.arange(1425,1490,7.));trees(jh,X.ravel(),Z.ravel(),(.16,.34));put('flag',[888,912],1352.,0,2.);m_=[888,912]
    x,z=scat(690,1100,1370,1530,38,lambda x,z:ter(x,z)>.9);trees(['tuft'],x,z,(.6,1.1));put('drift',[760,1015,842],[1400,1382,1520],[1.,2.4,4.],.9);put('tent0',[930],1392,.3,1.2);put('tent2',[942],1396,-.3,1.2);put('umbrella',[868,860],[1382,1388]);put('camp',936,1384)
    add('jetty',900,-.1,1352,pi);add('jetty',-2640,-.1,-14);add('jetty',-3080,-.1,-14)
    # three rivers' mouth: deck and seats
    put('bench',[-2652,-2646,-2634,-2628],-92.,0.);put('umbrella',[-2656,-2624],-88.)
    # Alipur (south bank) and Mohipur (north bank)
    for k,(x0,z0,yw,s) in enumerate(((110,-1747.6,0,1),(110,-1872.4,pi,-1))):
        x=np.arange(31,192,10.);put('quay',x,z0,yw,1.,y=4.03);put('ahat',[70,128],-1716. if s>0 else -1904.,yw);C=[(.13,.42,.66),(.75,.20,.14),(.95,.65,.14),(.12,.50,.34),(.55,.22,.50),(.92,.90,.84)]
        zc=-1716. if s>0 else -1904.
        for cx in(70,128):
            for r_ in(-4.6,-1.5,1.6,4.7):
                for j in range(12):
                    if abs(j-5.5)<1:continue
                    x=cx-20+j*3.4+R.uniform(-.3,.3);q=R.random();n_=f'fcrate{R.integers(3)}' if q<.62 else 'fheap' if q<.88 else 'icebox'
                    put(n_,x,zc+r_,R.uniform(-.15,.15),1.,y=4.14)
        put('drums',R.uniform(35,185,9),zc+s*R.uniform(-14.5,-11,9),R.uniform(0,TAU,9));put('net',[40,54,176,188],zc+s*16.,0.,1.);put('icebox',[48,96,150,182],zc-s*11.);x=np.arange(48,190,15.);n=len(x);put('erick',x,zc+s*22.5,R.uniform(-.1,.1,n)+(0 if s<0 else pi),1.,[W.RICK[i][0] for i in R.integers(4,size=n)],[W.RICK[i][1] for i in R.integers(4,size=n)]);put('lamp1',[48,92,136,180],zc+s*18.5)
    # Mishripara: the big Buddha temple of the Rakhine village
    put('temple',1600,-522,0,1.05);put('pagoda',[1560,1640],-528.,0,.9);trees(pal,[1545,1550,1622,1652,1656],[-506,-540,-500,-510,-545]);put('bench',[1590,1610],-498.);put('st1',[1548],-497,0,.9);put('fence',np.concatenate([np.arange(1552,1592,4.),np.arange(1610,1650,4.)]),-494.)
    import ghat;ghat.place(B,add,put,kill,trees)
    import nowtown;nowtown.busstand(put,kill,trees)
    import pump;pump.place(B,add,put,kill,trees)
import ghat as _g
def scatpt(R,x0,x1,z0,z1,n):return zip(R.uniform(x0,x1,n),R.uniform(z0,z1,n))
# people: kind, how, where, how many (x0,x1,z0,z1)
FOLK=[('lungi tee shirt lungi','stand point stand',(48,152),(-1722,-1710),46),('lungi shirt tee','stand talk',(32,190),(-1742,-1728),20),('lungi tee shirt lungi','stand point stand',(48,152),(-1910,-1898),42),('lungi shirt','stand',(32,190),(-1892,-1878),16),
('salwar tee saree shirt girl boy panjabi','stand phone point',(3470,3580),(-296,-262),24),('salwar tee saree shirt girl boy','stand phone cheer',(3510,3530),(-250,-150),6),('salwar tee saree boy','phone stand',(2860,2940),(140,225),14),('tee salwar shirt saree girl boy','stand phone cheer',(850,960),(1370,1410),16),('tee shirt salwar','stand phone',(-2662,-2618),(-90,-74),12),('salwar tee saree shirt','stand phone',(-1975,-1925),(-86,-40),16),('tee salwar panjabi saree','stand phone',(1575,1625),(-506,-498),10),('tee shirt saree salwar','stand phone cheer',(3850,3910),(-64,-36),14),('shirt tee salwar','stand phone',(1892,1908),(-250,-230),6),('lungi','stand',(-3090,-3070),(-90,-60),4),('saree shirt salwar tee','stand phone',(740,820),(-111.5,-109.5),8)]
WALK=[(x0,x1,-110.8+R.uniform(-.8,.8)) for x0 in list(range(730,2500,120))+list(range(2660,3800,110))+list(range(-2560,-760,120)) for x1 in[x0+R.uniform(60,115)]]+[(x0,x0+R.uniform(50,90),z+R.uniform(-9,9)) for x0,z in((1700,-45),(1900,-40),(2200,-44),(-1700,-42),(-1900,-46),(-2200,-40),(-2450,-44),(3300,-42),(3600,-45),(3850,-40),(800,1400),(900,1420),(960,1390),(840,1470),(2860,150),(2870,215),(3440,-272),(3540,-262),(40,-1735),(110,-1732),(60,-1886),(130,-1888))]

import nowtown as _n
FOLK+=_g.FOLK+_n.BFOLK;WALK+=_g.WALK+_n.BWALK

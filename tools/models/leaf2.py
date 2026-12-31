# Leaves and flowers seen close by: every leaf is a small picture of its own (midrib, side veins, a bent surface, a worn edge), laid leaf over leaf with its shadow
import numpy as np,cv2,math
S=1024
def _mesh(w=360,h=200):
    y,x=np.mgrid[:h,:w].astype('f4');return (x+.5)/w,((y+.5)/h*2-1)
def shape(kind,t):   # half width of the leaf along its length, 0..1
    s=np.sin(np.pi*np.clip(t,0,1))
    return dict(mango=lambda:np.maximum(s,0)**.85*(.92-.10*t),jack=lambda:np.clip(np.sin(np.pi*np.clip(t,0,1)**1.35),0,1)**.62,bodhi=lambda:np.where(t<.80,np.sqrt(np.clip(1-((t-.30)/.52)**2,0,1))*np.clip(t/.05,0,1)**.3*np.where(t<.3,1,1),0)+np.clip((1-t)/.22,0,1)**2.2*.20*(t>.70),badam=lambda:np.clip(np.sin(np.pi*np.clip(t,0,1)**1.75),0,1)**.70,oval=lambda:np.maximum(s,0)**.70,petal=lambda:np.clip(np.sin(np.pi*np.clip(t,0,1)**1.55),0,1)**.55)[kind]()
def leafpic(kind,C,seed,nv=9,gloss=.35,asp=.30,spots=.0,edge=None,wavy=.02,curl=.35):
    """C: colours from the shaded to the lit side; returns BGRA-free RGBA uint8, stalk at the left, tip at the right"""
    r=np.random.default_rng(seed);u,v=_mesh();W=shape(kind,u)*(1+wavy*np.sin(u*40+seed)+wavy*np.sin(u*23+seed*2)*np.sign(v));W=np.maximum(W,1e-4);q=v/W;aq=np.abs(q)
    al=np.clip((1-aq)*W*100*asp/.3,0,1)
    # surface: a fold along the midrib, a soft swelling between the side veins
    ph=(u*nv-aq*W*1.15*nv*.42+.12*np.sign(v)*0);fr=ph-np.floor(ph);vein=np.exp(-((fr-.5)/.055)**2)*np.clip(1.25-aq,0,1)*np.clip(aq*9,0,1)*np.clip(u*8,0,1)*np.clip((1-u)*7,0,1);puff=np.cos((fr-.5)*2*np.pi)*-.5
    mid=np.exp(-(v/(.030*(1.25-u)+.006))**2)
    lit=.56+np.where(v<0,.17,-.15)*curl*2+.12*puff*np.clip(aq*3,0,1)-.16*aq**3+.10*(u-.5)
    n=cv2.GaussianBlur(r.normal(size=u.shape).astype('f4'),(0,0),9)*9;n2=cv2.GaussianBlur(r.normal(size=u.shape).astype('f4'),(0,0),2.2)*2.2;lit=lit+.07*n+.05*n2
    lit=np.clip(lit+gloss*np.exp(-((aq-.46)/.20)**2)*(v<0)*np.clip(np.sin(u*np.pi),0,1)*.42,0,1)
    C=np.asarray(C,float);k=np.linspace(0,1,len(C));col=np.stack([np.interp(lit,k,C[:,i]) for i in range(3)],-1)
    pale=np.clip(C[-1]*1.06+10,0,255);col+=((pale-col)*(.40*vein+.72*mid)[...,None]);col*=(1-.22*np.exp(-((fr-.60)/.06)**2)*np.clip(aq*6,0,1)*np.clip(1.1-aq,0,1))[...,None]
    if edge is not None:e=np.clip((aq-.72+.25*n+.35*np.clip(u-.75,0,1))/.25,0,1)[...,None];col=col*(1-e*.75)+np.asarray(edge,float)*e*.75
    if spots:
        for _ in range(int(spots)):
            a,b=r.uniform(.1,.95),r.uniform(-.8,.8);R=r.uniform(.006,.022);d=np.exp(-(((u-a)*1.7)**2+((v-b*W)*.55)**2)/R**2)[...,None];col=col*(1-d*.8)+np.array((104,72,40.))*d*.8
    # stalk
    st=(np.abs(v)<.035)&(u<.06);al=np.where(st,1,al);return np.dstack([np.clip(col,0,255),al*255]).astype('u1')
class Sheet:
    def __init__(s,bg,seed):s.r=np.random.default_rng(seed);s.im=np.zeros((S,S,3),'f4');s.im[:]=bg;s.al=np.zeros((S,S),'f4')
    def put(s,pic,x,y,a,L,asp,k=1.,sh=.55,flip=False,tint=None,fore=1.):
        """stalk at x,y; the leaf points along a; k: how lit; fore: foreshortened length"""
        h,w=pic.shape[:2];W=L*asp;c,q=math.cos(a),math.sin(a);sx=L*fore/w;sy=W/h*(-1 if flip else 1)
        M=np.array([[c*sx,-q*sy,x+q*sy*h/2],[q*sx,c*sy,y-c*sy*h/2]]);P=M@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1.]]);o=L*.05+3
        x0,y0=np.floor(P.min(1)-2).astype(int);x1,y1=np.ceil(P.max(1)+o+3).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,S),min(y1,S)
        if x1-x0<2 or y1-y0<2:return
        M[:,2]-=(x0,y0);f=cv2.INTER_AREA if L<w*.7 else cv2.INTER_LINEAR
        pc=pic if L>150 else cv2.resize(pic,(max(12,int(w*L/150*.75)),max(8,int(h*L/150*.75))),interpolation=cv2.INTER_AREA);M=M@np.diag([w/pc.shape[1],h/pc.shape[0],1.]);t=cv2.warpAffine(pc,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype('f4');A=t[...,3:]/255
        if sh<1:
            D=M.copy();D[:,2]+=(o*.55,o);g=cv2.warpAffine(pc[...,3],D,(x1-x0,y1-y0)).astype('f4')/255;g=cv2.GaussianBlur(g,(0,0),max(1.,L*.02));s.im[y0:y1,x0:x1]*=(1-(1-sh)*g)[...,None]
        c_=t[...,:3]*k*(np.asarray(tint) if tint is not None else 1.);s.im[y0:y1,x0:x1]=s.im[y0:y1,x0:x1]*(1-A)+c_*A;s.al[y0:y1,x0:x1]=np.maximum(s.al[y0:y1,x0:x1],A[...,0])
    def twig(s,P,c,w):P=[np.round(np.array(P)*16).astype('i4')];cv2.polylines(s.im,P,False,tuple(float(v) for v in c),max(1,int(w)),cv2.LINE_AA,4);cv2.polylines(s.al,P,False,1.,max(1,int(w)),cv2.LINE_AA,4)
    def disc(s,x,y,R,c):p=(int(x*16),int(y*16));cv2.circle(s.im,p,int(R*16),tuple(float(v) for v in c),-1,cv2.LINE_AA,4);cv2.circle(s.al,p,int(R*16),1.,-1,cv2.LINE_AA,4)
    def out(s,round_=True):
        if round_:yy,xx=np.mgrid[:S,:S];s.al*=np.hypot(xx-S/2,yy-S/2)<S*.488
        return np.clip(s.im,0,255).astype('u1'),(np.clip(s.al,0,1)*255).astype('u1')
GM=[(26,46,18),(52,88,30),(84,126,42),(122,160,60),(176,200,104)];GD=[(20,42,20),(40,78,32),(66,110,42),(100,144,58),(168,196,112)];GJ=[(18,40,18),(36,74,28),(60,106,36),(98,142,52),(182,206,128)]
YE=[(120,84,20),(176,132,30),(212,172,48),(236,202,84),(250,232,150)];RD=[(84,20,14),(138,34,22),(184,52,30),(214,86,48),(240,150,104)];OR=[(120,56,18),(178,88,26),(214,122,40),(236,158,70),(250,206,140)];CO=[(74,30,24),(122,54,38),(160,84,54),(190,120,76),(224,176,130)]
def set_(kind,C,seed,n=4,**k):return [leafpic(kind,C,seed+i,**k) for i in range(n)]
def boughs(sh,pics,n=(8,8,7),L=(.17,.23),asp=.30,reach=(.24,.34),per=9,whorl=6,pick=None,dark=.42,flower=None,tw=(92,76,52),droop=.35):
    """boughs in three depths, far ones dark; leaves stand in turn along the twig and in a whorl at its tip"""
    r=sh.r;c0=S/2;pick=pick or (lambda d:pics[r.integers(len(pics))]);T=[]
    for d,m in enumerate(n):
        for k in range(m):
            a=k*6.283/m+d*.9+r.normal()*.2;R=S*r.uniform(*reach)*(1.02-.10*d);st=S*(.02+.10*r.random());x,y=c0+st*math.cos(a),c0+st*math.sin(a);b=a;P=[]
            for i in range(9):P.append((x,y));b+=.13*droop*math.cos(b)+r.normal()*.05;x+=R/9*math.cos(b);y+=R/9*math.sin(b)
            q=dark+(1-dark)*(d+.55)/2.55;sh.twig(P,np.array(tw)*q,5);T.append((P,b,q))
            J=[(P[1+j*7//per],a*.5+b*.5+(1 if j%2 else -1)*r.uniform(.65,1.15)) for j in range(per)]+[(P[-1],b+(j-(whorl-1)/2)*(2.6/whorl)+r.normal()*.12) for j in r.permutation(whorl)]
            for p,an in J:sh.put(pick(d),*p,an,S*r.uniform(*L),asp*r.uniform(.85,1.12),q*r.uniform(.88,1.10)*(1.08 if math.sin(an)<0 else .93),.50,r.random()<.5,fore=r.uniform(.72,1.0))
            if flower:flower(sh,P,b,d,q)
    return sh
def bloom(sh,x,y,R,pet,n=5,k=1.,heart=(236,190,60),hr=.17,turn=None,asp=.72,fore=1.):
    a0=sh.r.uniform(0,6.283) if turn is None else turn
    for j in range(n):sh.put(pet[j%len(pet)],x,y,a0+j*6.283/n+sh.r.normal()*.08,R,asp,k*sh.r.uniform(.90,1.08),.62,fore=fore)
    if hr:sh.disc(x,y,R*hr,np.array(heart)*k);sh.disc(x-R*.04,y-R*.05,R*hr*.55,np.array(heart)*k*1.18)
def feather(sh,P,q,pic,L=.040,m=15,r=None):
    r=sh.r;P=np.array(P)
    for j in range(m):
        u=j/m*7.9;i=int(u);p=P[i]+(P[min(i+1,8)]-P[i])*(u-i);t=P[min(i+1,8)]-P[max(i-1,0)];h=math.atan2(t[1],t[0])
        for s in(-1,1):an=h+s*(1.15-.03*j)+r.normal()*.05;sh.put(pic[r.integers(len(pic))],*p,an,S*L*r.uniform(.9,1.1)*(1.15-.5*abs(j/m-.45)),.36,q*(1.08 if math.sin(an)<0 else .92)*r.uniform(.92,1.08),.72)
def sprays(sh,pic,n=(24,22,18),reach=(.18,.27),L=.040,after=None):
    r=sh.r
    for d,m in enumerate(n):
        for k in range(m):
            a=k*6.283/m+d*.9+r.normal()*.22;R=S*r.uniform(*reach)*(1.02-.08*d);st=S*.24*r.random()**.7;x,y=S/2+st*math.cos(a),S/2+st*math.sin(a);b=a;P=[]
            for i in range(9):P.append((x,y));b+=.05*math.cos(b)+r.normal()*.05;x+=R/9*math.cos(b);y+=R/9*math.sin(b)
            q=.42+.58*(d+.5)/2.5;sh.twig(P,np.array((104,96,56))*q,3);feather(sh,P,q,pic,L)
            if after:after(sh,P,b,d,q)
    return sh
def krishna():
    sh=Sheet((34,44,18),5);g=set_('oval',[(34,58,20),(64,96,34),(100,134,46),(142,166,66),(190,204,110)],50,3,nv=6,asp=.36);p=set_('petal',[(120,18,8),(182,34,14),(222,58,22),(244,92,44),(252,150,96)],60,3,nv=11,gloss=.2,wavy=.05)
    def fl(s,P,b,d,q):
        if d==0 and s.r.random()<.5:return
        for j in range(6 if d else 3):x,y=np.array(P[-1])+s.r.normal(size=2)*S*.036;bloom(s,x,y,S*s.r.uniform(.034,.046),p,5,min(1.06,q+.12),(250,206,120),.10,fore=s.r.uniform(.6,1.))
        for j in range(3):s.disc(*(np.array(P[-1])+s.r.normal(size=2)*S*.042),S*.006,np.array((150,60,30))*q)
    return sprays(sh,g,(20,18,17),after=fl).out()
def sonalu():   # golden shower: long hanging chains of yellow flowers
    sh=Sheet((88,84,22),16);g=set_('oval',GM,70,3,nv=8);p=set_('petal',[(168,112,10),(214,162,20),(242,200,36),(252,222,78),(255,240,160)],80,3,nv=7,gloss=.15,wavy=.03);r=sh.r
    boughs(sh,g,(7,6),(.13,.17),.42,(.20,.30),7,4)
    for i in range(30):
        d=i/30;x=S*(.5+.40*np.clip(r.normal()*.55,-1,1));e=1-((x/S-.5)/.46)**2;y=S*(.07+.30*r.random()*max(e,.1)+.10*(1-e));L=S*r.uniform(.30,.48)*(.55+.45*e);q=.62+.40*d;m=int(L/19);sw=r.normal()*.10
        P=[(x+sw*L*(j/m)**2+S*.004*math.sin(j),y+L*j/m) for j in range(m+1)];sh.twig(P,np.array((140,150,50))*q,3)
        for j,(a,b) in enumerate(P[1:]):
            t=j/m;R=S*.030*(1.12-.75*t)
            for s in(-1,1):
                if t<.86:bloom(sh,a+s*S*.024*(1-.5*t),b+r.normal()*4,R,p,5,q*r.uniform(.92,1.06),(196,150,40),.14,fore=r.uniform(.65,1))
                else:sh.disc(a+s*S*.010,b,S*.0065,np.array((206,196,70))*q)
    return sh.out()
def jarul():   # crape flowers in upright mauve heads
    sh=Sheet((44,48,40),17);g=set_('oval',GD,90,4,nv=10);p=set_('petal',[(74,30,120),(116,54,172),(152,86,212),(188,130,236),(226,192,252)],95,3,nv=9,gloss=.12,wavy=.10)
    def fl(s,P,b,d,q):
        if d==0:return
        for j in range(8):t=j/8;x,y=np.array(P[-1])+np.array((math.cos(b),math.sin(b)))*S*(.10*t-.03)+s.r.normal(size=2)*S*.026*(1.1-t);bloom(s,x,y,S*.040*(1.05-.35*t),p,6,q*1.04,(236,206,90),.18,asp=.80,fore=s.r.uniform(.7,1))
    return boughs(sh,g,(7,7,6),(.15,.20),.42,(.22,.32),7,4,flower=fl).out()
def badam():   # Indian almond: great leaves, some turned yellow, orange and red
    sh=Sheet((58,40,20),18);G=set_('badam',GJ,100,3,nv=10,gloss=.4);Y=set_('badam',YE,110,2,nv=10,spots=5,edge=(196,120,40));O=set_('badam',OR,115,2,nv=10,spots=6,edge=(150,44,24));R=set_('badam',RD,120,3,nv=10,spots=4);r=sh.r;pk=lambda d:(lambda t:(G if t<.36 else Y if t<.50 else O if t<.68 else R))(r.random())
    return boughs(sh,G,(8,7,6),(.145,.20),.52,(.22,.32),5,6,pick=lambda d:(lambda L:L[r.integers(len(L))])(pk(d)),droop=.1).out()
def flush():   # new leaves of mango and jam: copper red among the green
    sh=Sheet((52,40,24),19);G=set_('mango',GD,130,3,nv=14);R=set_('mango',CO,140,3,nv=14,gloss=.45);K=set_('mango',RD,145,2,nv=14,gloss=.4);r=sh.r
    def fl(s,P,b,d,q):
        if d==0:return
        L=R if r.random()<.6 else K
        for j in range(7):an=b+(j-3)*.36+r.normal()*.1;s.put(L[r.integers(len(L))],*P[-1],an,S*r.uniform(.12,.17),.22,min(1.1,q*1.12),.55,r.random()<.5,fore=r.uniform(.75,1))
    return boughs(sh,G,(8,8,7),(.15,.20),.24,(.24,.34),7,3,flower=fl).out()
def mango():
    sh=Sheet((28,44,18),8);G=set_('mango',GM,20,4,nv=15,gloss=.42,spots=1);Y=set_('mango',YE,30,1,nv=15,spots=5);r=sh.r;return boughs(sh,G,(10,9,8),(.145,.19),.25,(.23,.32),8,7,pick=lambda d:Y[0] if r.random()<.03 else G[r.integers(4)]).out()
def jack():
    sh=Sheet((22,42,20),17);G=set_('jack',GJ,150,4,nv=9,gloss=.5);Y=set_('jack',YE,160,1,nv=9,spots=4);r=sh.r;return boughs(sh,G,(9,8,7),(.12,.16),.50,(.22,.33),6,5,pick=lambda d:Y[0] if r.random()<.04 else G[r.integers(4)]).out()
def shrub(seed,pet,heart,n=5,R=.055,hr=.16,G=GD,k=(4,5),asp=.72,every=.75,pets=5,hrow=1):
    sh=Sheet((26,44,22),seed);g=set_('oval',G,seed*7,4,nv=9,gloss=.4);r=sh.r
    def fl(s,P,b,d,q):
        if d==0 or r.random()>every:return
        for j in range(hrow):x,y=np.array(P[-1])+r.normal(size=2)*S*.03*(hrow>1);bloom(s,x,y,S*R*r.uniform(.85,1.12),pet,pets,min(1.05,q*1.08),heart,hr,asp=asp,fore=r.uniform(.75,1))
    return boughs(sh,g,(9,8,8),(.10,.14),.46,(.22,.36),8,3,flower=fl).out()
W_=[(150,150,140),(200,200,190),(232,232,222),(248,248,240),(255,255,250)]
def bougan():return shrub(6,set_('oval',[(120,16,70),(178,30,104),(216,54,136),(238,100,170),(252,176,212)],200,3,nv=7,gloss=.1,wavy=.05),(250,240,200),R=.050,hr=.08,pets=3,asp=.80,every=1.,hrow=5)
def allam():return shrub(7,set_('petal',[(170,112,8),(216,160,16),(244,198,30),(253,222,70),(255,242,160)],210,3,nv=6,gloss=.15),(214,130,20),R=.062,hr=.20,every=.9,hrow=2)
def togor():return shrub(9,set_('petal',W_,220,3,nv=6,gloss=.1),(240,204,90),R=.060,hr=.17,every=.95,hrow=2)
def joba():   # hibiscus with its long red column
    p=set_('petal',[(96,6,14),(156,12,24),(204,24,36),(230,58,62),(248,130,124)],230,3,nv=9,gloss=.15,wavy=.06);sh=Sheet((24,42,20),20);g=set_('oval',GJ,240,4,nv=9,gloss=.5);r=sh.r
    def fl(s,P,b,d,q):
        if d==0 or r.random()<.22:return
        x,y=P[-1];R=S*r.uniform(.070,.090);bloom(s,x,y,R,p,5,min(1.06,q*1.08),(110,8,20),.13,asp=.86);a=r.uniform(0,6.283);e=(x+R*.95*math.cos(a),y+R*.95*math.sin(a));s.twig([(x,y),e],(238,90,80),5)
        for j in range(9):t=r.uniform(.55,1.05);s.disc(x+(e[0]-x)*t+r.normal()*5,y+(e[1]-y)*t+r.normal()*5,4.2,(252,216,90))
    return boughs(sh,g,(9,8,8),(.11,.15),.52,(.22,.35),8,3,flower=fl).out()
def genda():   # marigolds: ruffled orange and yellow heads over ferny leaves
    sh=Sheet((28,48,22),21);r=sh.r;g=set_('mango',GM,250,3,nv=10);o=set_('petal',[(160,60,4),(214,96,8),(242,130,18),(253,166,48),(255,208,110)],260,3,nv=5,gloss=.1,wavy=.08);y=set_('petal',[(176,120,4),(222,170,12),(248,206,30),(255,226,80),(255,244,160)],265,3,nv=5,gloss=.1,wavy=.08);sprays(sh,g,(20,18,14),(.18,.28),.050)
    for i in range(26):
        a=r.uniform(0,6.283);q=S*.42*math.sqrt(r.random());x,yy=S/2+q*math.cos(a),S/2+q*math.sin(a);p=o if r.random()<.6 else y;R=S*r.uniform(.050,.070);k=.72+.32*i/26
        for ring,(f,m) in enumerate(((1.,14),(.76,12),(.52,9),(.30,6))):
            for j in range(m):an=j*6.283/m+ring*.3+r.normal()*.08;sh.put(p[j%3],x,yy,an,R*f,.52,k*(.86+.09*ring),.70)
    return sh.out()
def shimul():   # silk cotton in spring: bare twigs, fleshy red cups
    sh=Sheet((120,40,24),26);r=sh.r;p=set_('petal',[(110,14,10),(170,28,18),(212,50,30),(236,88,54),(250,156,116)],270,3,nv=6,gloss=.55);P0=[]
    for d,m in enumerate((9,9,8)):
        for k in range(m):
            a=k*6.283/m+d*.7+r.normal()*.2;x,y=S/2,S/2;b=a;P=[];R=S*r.uniform(.28,.42)
            for i in range(9):P.append((x,y));b+=r.normal()*.16;x+=R/9*math.cos(b);y+=R/9*math.sin(b)
            q=.55+.45*(d+.5)/2.5;sh.twig(P,np.array((128,112,94))*q,7-d);P0+=[(P[i],q) for i in((4,8) if d else (8,))]
    for (x,y),q in P0:
        if r.random()<.85:bloom(sh,x,y,S*r.uniform(.052,.070),p,5,q*1.06,(80,26,22),.24,asp=.62,fore=r.uniform(.7,1))
        else:sh.disc(x,y,S*.014,np.array((96,84,50))*q)
    return sh.out()
def upright(seed,n,C,h=(.55,.95),w=7.,head=None,lean=.45,bg=.35,spread=.30):
    """a tuft that stands on the lower edge: blades and, on top, ears, plumes or flowers"""
    C=np.asarray(C,float);sh=Sheet(C[1]*bg*2,seed);r=sh.r
    for i in range(n):
        d=i/n;o=np.clip(r.normal()*.5,-1,1);x=S*(.5+spread*o);H=S*r.uniform(*h)*(1-.18*abs(o));a=-math.pi/2+o*lean*.7+r.normal()*.10;b=(1 if o>0 else -1)*r.uniform(.04,.34)*lean*2;T=np.linspace(0,1,10);u=np.array((math.cos(a),math.sin(a)));v=np.array((-u[1],u[0]));P=np.array((x,S-1.))+T[:,None]*H*u+(b*H*T**2.2)[:,None]*v;t=np.clip(.15+.75*d+r.normal()*.08,0,1);c=np.array([np.interp(t,np.linspace(0,1,len(C)),C[:,k]) for k in range(3)])
        for j in range(9):
            q=w*(1-T[j])**.7+1.4;q2=w*(1-T[j+1])**.7+1.4;z=[np.round(np.array([P[j]-v*q,P[j]+v*q,P[j+1]+v*q2,P[j+1]-v*q2])*16).astype('i4')];cv2.fillPoly(sh.im,z,tuple(float(e) for e in np.clip(c*(.42+.70*T[j]),0,255)),cv2.LINE_AA,4);cv2.fillPoly(sh.al,z,1.,cv2.LINE_AA,4)
        if head and i%head[1]==0 and d>head[2]:head[0](sh,P,.72+.36*d)
    return sh.out(False)
def ear(sh,P,q):   # a bowed ear of ripe rice
    r=sh.r;p=np.array(P[-1]);a=math.atan2(*(P[-1]-P[-3])[::-1]);s=1 if math.cos(a)>0 else -1
    if not hasattr(sh,'gr'):sh.gr=set_('oval',[(128,92,30),(176,134,48),(208,168,72),(230,198,108),(246,226,160)],300,3,nv=4,gloss=.2)
    for j in range(15):
        a+=s*.10;p=p+np.array((math.cos(a),math.sin(a)))*S*.0135
        for e in(-1,1):sh.put(sh.gr[j%3],*p,a+e*.42,S*.034,.36,q*r.uniform(.9,1.1),.7)
def must(sh,P,q):
    r=sh.r;p=np.array(P[-1])
    if not hasattr(sh,'gr'):sh.gr=set_('petal',[(180,140,6),(222,186,14),(248,220,34),(255,236,90),(255,248,170)],310,3,nv=4,gloss=.1)
    for j in range(9):x,y=p+(r.normal()*S*.034,r.uniform(-.02,.075)*S);bloom(sh,x,y,S*.019,sh.gr,4,q*r.uniform(.92,1.08),(214,190,40),.2,asp=.8)
def plume(sh,P,q):   # kans grass: a silver plume
    r=sh.r;p=np.array(P[-1]);a=math.atan2(*(P[-1]-P[-3])[::-1]);L=S*r.uniform(.24,.34);
    for j in range(150):
        t=j/150;b=p+np.array((math.cos(a),math.sin(a)))*L*(t-.35);s=1 if j%2 else -1;l=S*.052*math.sin(math.pi*min(1,t*.86+.12));an=a+s*r.uniform(.25,.62);e=b+np.array((math.cos(an),math.sin(an)))*l;c=np.array((238,234,222))*q*r.uniform(.86,1.05);sh.twig([b,e],np.clip(c,0,255),2)
PG=[(38,64,20),(66,104,30),(100,142,42),(138,176,62),(188,208,110)];PR_=[(96,84,28),(142,122,42),(178,152,62),(206,180,88),(230,210,136)]
def banana():   # one great leaf: fine ribs, a pale midrib, torn by the wind, dry at the edge
    r=np.random.default_rng(33);u,v=_mesh(1024,1024);v=v*1.0;W=np.clip(np.sin(np.pi*np.clip(u,0,1)**.92),0,1)**.42*.47;W=np.maximum(W,1e-4);q=v/W;aq=np.abs(q);ph=u*120+aq*W*34;rib=np.sin(ph*2*np.pi)*.5;n=cv2.GaussianBlur(r.normal(size=u.shape).astype('f4'),(0,0),30)*30;band=np.interp((u*22+aq*W*6)%1,[0,.5,1],[-.5,.5,-.5])
    lit=np.clip(.52+np.where(v<0,.16,-.10)+.06*rib+.10*band+.10*n+.10*np.exp(-((aq-.45)/.25)**2)*(v<0),0,1);C=np.array([(30,60,16),(58,98,26),(94,138,40),(138,174,64),(196,212,122)],float);col=np.stack([np.interp(lit,np.linspace(0,1,5),C[:,i]) for i in range(3)],-1);mid=np.exp(-(v/(.017*(1.15-u)+.004))**2)[...,None];col=col*(1-mid)+np.array((206,206,128.))*mid*(1-.25*np.exp(-((v-.012)/.006)**2))[...,None]
    e=np.clip((aq-.93+.10*n)/.06,0,1)[...,None];col=col*(1-e*.8)+np.array((150,112,58.))*e*.8;al=(aq<1).astype('f4')
    for k in range(26):
        t=r.uniform(.08,.95);s=1 if k%2 else -1;d=r.uniform(.25,.82);x=(u-t)-aq*W*.28*1.;al*=1-((np.abs(x)<.0045*np.clip((aq-(1-d))/d,0,1)*r.uniform(.5,2.2))&(np.sign(v)==s)&(aq>1-d))
    return np.clip(col,0,255).astype('u1'),(cv2.GaussianBlur(al.astype('f4'),(0,0),.8)*255).astype('u1')
# layer -> picture; 0-15 replace the older ones, the rest is new
NEW={2:mango,3:krishna,6:bougan,7:allam,8:banana,9:togor,15:jack,16:sonalu,17:jarul,18:badam,19:flush,20:joba,21:genda,22:lambda:upright(22,150,PG,(.42,.80),6.,(must,2,.25),.5),23:lambda:upright(23,190,PR_,(.45,.80),7.,(ear,3,.35),.7),24:lambda:upright(24,230,PG,(.55,.96),7.,None,.7),25:lambda:upright(25,170,[(60,70,34),(96,104,48),(134,138,66),(168,168,92),(200,196,130)],(.35,.72),5.,(plume,6,.30),.6),26:shimul}
N=27
if __name__=='__main__':
    import sys;from PIL import Image;K=[int(a) for a in sys.argv[2:]] or list(NEW);M=Image.new('RGB',(6*340,((len(K)+5)//6)*340),(150,180,210))
    for i,k in enumerate(K):
        c,a=NEW[k]();c=cv2.resize(c,(334,334),interpolation=cv2.INTER_AREA);a=cv2.resize(a,(334,334),interpolation=cv2.INTER_AREA);M.paste(Image.fromarray(c),(i%6*340,i//6*340),Image.fromarray(a))
    M.save(sys.argv[1])

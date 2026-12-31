# Three long-distance coaches of our own drawing: Baluka Express (high deck), Jonaki (semi chair, engine in front), Meghbalika (sleeper). Names and pictures are cut from paint, not from a sign sheet.
import math,numpy as np,cv2,mapbox_earcut as ec,cabin,garage as gr
from kit import M,Rm,smooth
from newcar import ss,out,G,AMB
from autos import put,rbox,plate,arc,lamp,pipe,bend,glass,seat,axle,pi,W1,BK,DK,ST,CH,RUB,RED,LMP
from PIL import Image,ImageDraw,ImageFont
FP='/usr/share/fonts/coach.ttf';import glob
FB=glob.glob('/root/.claude/skills/synced/*/*/fonts/HindSiliguri-Bold.ttf')[0]
W=1.25;ZB=-5.90;ZS=5.36;ZF=5.90;CREAM=(.97,.94,.86);SC=260
def tri2(mask,eps=.8,amin=20):   # a picture in black and white -> triangles (px)
    C,H=cv2.findContours(mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    if H is None:return
    H=H[0]
    for i,c in enumerate(C):
        if H[i][3]>=0 or cv2.contourArea(c)<amin:continue
        R=[cv2.approxPolyDP(c,eps,True)[:,0]];j=H[i][2]
        while j>=0:
            if cv2.contourArea(C[j])>=amin:R.append(cv2.approxPolyDP(C[j],eps,True)[:,0])
            j=H[j][0]
        R=[r for r in R if len(r)>2]
        if not R:continue
        v=np.concatenate(R).astype('f8');e=np.cumsum([len(r) for r in R]).astype('u4');t=ec.triangulate_float64(v,e);yield v[t.astype(int)]
def text(t,h,sp=0):   # height of the letters in metres -> mask, scale px/m
    f=ImageFont.truetype(FB,int(h*SC*1.25),layout_engine=ImageFont.Layout.RAQM);b=f.getbbox(t);im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(im).text((4-b[0],4-b[1]),t,font=f,fill=255);a=np.array(im);return ((a>127)*255).astype('u1')
def lay(m,mask,f,n,col,mt=3,sl=0,eps=.8,amin=20):   # f(px,py)->place
    P=[np.array([f(*q) for q in T.reshape(-1,2)]) for T in tri2(mask,eps,amin)]
    if not P:return
    p=np.concatenate(P).reshape(-1,3,3);g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);n=np.asarray(n,float);k=(g@n)<0;p[k]=p[k][:,::-1];m.raw(p.reshape(-1,3),n,0,col,mt,sl)
def side(m,mask,z0,y1,col,mt=3,sl=0,o=.004,S=(1,-1),flip=False,eps=.8):   # picture on the flanks; z0: rear edge of the picture, y1 its top. flip: words, read from left to right on both sides
    w=mask.shape[1]
    for s in S:
        g=(lambda x,y,s=s:(s*(W+o),y1-y/SC,z0+(w-x)/SC)) if flip and s>0 else (lambda x,y,s=s:(s*(W+o),y1-y/SC,z0+x/SC));lay(m,mask,g,(s,0,0),col,mt,sl,eps)
class Art:   # a sheet over the whole flank, z from ZB to ZS, y from .40 up
    def __init__(a,top):a.top=top;a.w=int((ZS-ZB)*SC);a.h=int((top-.40)*SC);a.new()
    def new(a):a.im=Image.new('L',(a.w,a.h));a.d=ImageDraw.Draw(a.im);return a
    def p(a,z,y):return((z-ZB)*SC,(a.top-y)*SC)
    def poly(a,P,v=255):a.d.polygon([a.p(*q) for q in P],fill=v)
    def disc(a,z,y,r,v=255):x,Y=a.p(z,y);a.d.ellipse([x-r*SC,Y-r*SC,x+r*SC,Y+r*SC],fill=v)
    def band(a,lo,hi,z0=ZB,z1=ZS,n=160,v=255):Z=np.linspace(z0,z1,n);a.poly([(z,lo(z)) for z in Z]+[(z,hi(z)) for z in Z[::-1]],v)
    def put(a,m,col,mt=3,sl=0,o=.004,eps=.9):
        k=np.array(a.im);side(m,((k>127)*255).astype('u1'),ZB,a.top,col,mt,sl,o,eps=eps);a.new()
def cut_arches(a,ax):   # nothing is painted in the air over the wheels
    for z in ax:a.disc(z,.50,.615,0);x0,y0=a.p(z-.615,.50);x1,_=a.p(z+.615,.5);a.d.rectangle([x0,y0,x1,a.h],fill=0)
def shell(c):
    """c: yb belt, yt top of the panes, roof, screen (foot, head), rake, ax axles, win list of (z0,z1,y0,y1), cab (y0,y1) of the driver's pane"""
    m=M();g=M();yt=c['yt'];ys,yh=c['scr'];rk=c['rake'];zfy=lambda y:ZF-rk*(max(0,(y-ys+.05))/(yt-ys))**1.7+c.get('nose',0)*max(0,1-abs(y-.95)/.55)
    N=9;A=[pi/2*i/N for i in range(N+1)]
    def ol(y,d=0.,top=False):   # the outline at a height, from the left door post round the nose to the right one
        zf=zfy(y);R=[]
        for a in A:R.append((W*math.cos(a)**(2/3.6),ZS+(zf-ZS)*math.sin(a)**(2/3.6)))
        return R+[(-x,z) for x,z in R[-2::-1]]
    def skin(y0,y1,col,mt,sl,i0=0,i1=2*N,k=1,o=0.):
        q=M();Y=np.linspace(y0,y1,k+1)
        for a,b in zip(Y[:-1],Y[1:]):
            P,Q=ol(a),ol(b)
            for i in range(i0,i1):q.quad((P[i][0],a,P[i][1]+o),(P[i+1][0],a,P[i+1][1]+o),(Q[i+1][0],b,Q[i+1][1]+o),(Q[i][0],b,Q[i][1]+o),col,mt,sl)
        m.a.append(out(smooth(q.arr(),40),(0,(y0+y1)/2,2.5)))
    fz=lambda x,y:ZS+(zfy(y)-ZS)*max(0,1-(min(abs(x),W-1e-4)/W)**3.6)**(1/3.6)   # the nose as a height field
    skin(.40,ys,W1,3,1,k=5);skin(yh,yt,c.get('brow',W1),3,1 if 'brow' not in c else 0,k=2)
    skin(ys,yh,BK,3,0,0,2,k=6);skin(ys,yh,BK,3,0,2*N-2,2*N,k=6)
    Y=np.linspace(ys,yh,9)
    for a,b in zip(Y[:-1],Y[1:]):
        P,Q=ol(a),ol(b);[glass(g,[(P[i][0],a,P[i][1]),(P[i+1][0],a,P[i+1][1]),(Q[i+1][0],b,Q[i+1][1]),(Q[i][0],b,Q[i][1])],.13) for i in range(2,2*N-2)]
    P=ol(ys);pipe(m,[(x,ys,z+.006) for x,z in P[1:-1]],.020,RUB,1,0,5);P=ol(yh);pipe(m,[(x,yh,z+.006) for x,z in P[1:-1]],.020,RUB,1,0,5)
    # flanks: paint with the wheel arches cut out; the band of panes
    ax=c['ax'];yb=c['yb'];y0c,y1c=c['cab'];zc=4.30;S_=600
    def flat(rings,col,mt,sl,S=(1,-1),o=0.,liner=None):
        v=np.concatenate([np.array(r,float) for r in rings]);e=np.cumsum([len(r) for r in rings]).astype('u4');t=ec.triangulate_float64(v,e).reshape(-1,3).astype(int)
        for s in S:
            p=np.array([[(s*(W+o),v[i][1],v[i][0]) for i in k] for k in t]);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])[:,0]*s;p[n<0]=p[n<0][:,::-1];m.raw(p.reshape(-1,3),(s,0,0),0,col,mt,sl)
            if liner:q=p.copy();q[:,:,0]=s*(W-.05);m.raw(q[:,::-1].reshape(-1,3),(-s,0,0),0,liner,1,0)
    zr=ZB+.10;arch=lambda z,r=.605,n=16:[(z+r*math.cos(t),.50+r*math.sin(t)) for t in np.linspace(0,pi,n)]
    bot=[(zr,.40)]
    for z in sorted(ax):bot+=[(z-.605,.40)]+arch(z)[::-1]+[(z+.605,.40)] if 1 else []
    bot+=[(ZS,.40)];flat([bot+[(ZS,y0c),(zc,y0c),(zc,yb),(zr,yb)]],W1,3,1,liner=(.42,.43,.45))
    hol=[[(a,p),(b,p),(b,q),(a,q)] for a,b,p,q in c['win']]
    bandpaint=c.get('band');flat([[(zr,yb),(zc,yb),(zc,yt),(zr,yt)]]+hol,bandpaint[0] if bandpaint else BK,3,bandpaint[1] if bandpaint else 0,liner=(.10,.10,.11))
    for s in(-1,1):   # beside the driver: a low pane, over it the band runs on
        flat([[(zc,y0c),(ZS,y0c),(ZS,yt),(zc,yt)],[(4.67,y0c+.05),(ZS-.05,y0c+.05),(ZS-.05,y1c),(4.67,y1c)]],BK,3,0,(s,),liner=(.10,.10,.11));glass(g,[(s*(W-.012),y0c+.05,4.67),(s*(W-.012),y0c+.05,ZS-.05),(s*(W-.012),y1c,ZS-.05),(s*(W-.012),y1c,4.67)],.24)
        for a,b,p,q in c['win']:
            glass(g,[(s*(W-.014),p,a),(s*(W-.014),p,b),(s*(W-.014),q,b),(s*(W-.014),q,a)],.40)
            if b-a>1.2:m.box((s*(W-.008),(p+q)/2,(a+b)/2),(.014,q-p,.035),BK,1)
        for z in ax:arc(m,s*.74,s*(W+.018),z,.50,.605,-.02,pi+.02,.022,(.06,.06,.065),3,0,16)
        m.box((s*(W+.004),.415,-.2 if len(ax)==2 else -.0),(.012,.03,5.2),DK,1)
    # stern
    R=[(W,ZB+.10),(W*.985,ZB+.035),(W*.93,ZB)];q=M();F=R+[(-x,z) for x,z in R[::-1]]
    for a,b in zip(F[:-1],F[1:]):
        for y0,y1,co,sl in((.40,yt,W1,1),):q.quad((a[0],y0,a[1]),(a[0],y1,a[1]),(b[0],y1,b[1]),(b[0],y0,b[1]),co,3,sl)
    m.a.append(out(smooth(q.arr(),40),(0,1.9,0)))
    # roof: the outline drawn together step by step
    full=[(W,ZB+.10)]+ol(yt)+[(-W,ZB+.10)]+[(x,z) for x,z in F[::-1]][1:-1];q=M();rf=c['roof']-yt;L=[]
    for d,h in((0,0),(.035,.34),(.11,.64),(.27,.86),(.60,.97),(W,1.)):
        L.append([(math.copysign(max(abs(x)-d,0),x),yt+rf*h,(z-d*1.0*ss((z-4.6)/.6) if z>0 else z+d*.45)) for x,z in full])
    q.loft(L,W1,3,c.get('rsl',1),True);m.a.append(out(smooth(q.arr(),48),(0,yt-.6,0)))
    # inside
    fl=c['floor'];m.box((0,fl,-1.0),(2.40,.05,9.6),(.20,.21,.24),1);m.box((0,1.16,4.6),(2.40,.05,1.9),(.10,.10,.11),1);m.box((0,(1.16+fl)/2,3.72),(2.3,fl-1.16+.02,.06),(.14,.14,.16),1);m.box((0,yt+.02,-.6),(2.3,.03,10.4),(.80,.80,.78),1)
    m.box((0,.78,-.2),(1.44,.60,10.6),(.045,.045,.05),1)
    for s in(-1,1):m.box((s*.98,.585,4.99),(.50,.05,.76),(.16,.16,.18),1);m.box((s*.88,.87,4.99),(.32,.05,.76),(.16,.16,.18),1);m.box((s*.73,.80,4.99),(.03,.72,.80),(.09,.09,.10),1);[m.box((s*(.98 if y<.7 else .88)+s*(.245 if y<.7 else .155),y,4.99),(.02,.055,.74),(.95,.76,.12),1) for y in(.585,.87)]
    for s in(-1,1):rbox(m,(s*.98,yt-.13,-.9),(.44,.20,9.2),.05,(.70,.70,.70),1);m.box((s*.78,yt-.24,-.9),(.02,.015,9.0),(.95,.93,.80),15)
    seat(m,-.62,1.47,4.35,.54,(.10,.10,.12),True,.64);m.box((-.62,1.24,4.33),(.36,.36,.36),BK,1);m.box((-.62,1.75,3.86),(1.1,1.1,.04),(.14,.14,.16),1)
    for z in ax:m.tube((-.95,.50,z),(.95,.50,z),.09,BK,1,0,8)
    return m,g,zfy,fz,F
def onface(m,mask,x0,y1,fz,col,mt=3,sl=0,o=.010,eps=.8,s=SC):   # a picture on the nose; seen from the front, x runs to the right
    lay(m,mask,lambda x,y:(x/s-x0,y1-y/s,fz(x/s-x0,y1-y/s)+o),(0,0,1),col,mt,sl,eps)
LITE=0
def seats(m,c,rows,cols,col,trim):
    if LITE:rows=list(rows)[::2]
    q=M();seat(q,0,0,0,.46,col,True,.66);m0=gr.low(q.arr(),.80 if LITE else .45);b=M();b.box((0,-.24,.02),(.30,.26,.34),DK,1);b.box((0,.53,-.33),(.34,.16,.02),trim,1)
    for z in rows:
        for x in cols:put(m,m0,(x,c['floor']+.46,z));put(m,b,(x,c['floor']+.46,z))
def common(m,g,c,fz,F):
    yt=c['yt'];ys,yh=c['scr']
    for s in(-1,1):   # mirrors on long arms, wipers, side lamps, steps, stern lamps
        zt=fz(1.0,yh);pipe(m,bend([(s*1.10,yh+.04,zt-.02),(s*1.36,yh+.02,zt+.34),(s*1.40,yh-.16,zt+.40)],.12,4),.032,c.get('arm',BK),3,0 if 'arm' not in c else c['arm_sl'],8);rbox(m,(s*1.40,yh-.46,zt+.40),(.21,.56,.13),.05,W1 if c.get('msl') else BK,3,c.get('msl',0));m.box((s*1.40,yh-.42,zt+.333),(.17,.40,.008),(.66,.72,.77),16);m.box((s*1.40,yh-.67,zt+.333),(.17,.09,.008),(.66,.72,.77),16)
        x0=s*.16;P=[(x0+s*.0,ys+.03)]+[(x0-s*.62*t,ys+.05+.62*t) for t in(.3,.6,1.)] if 0 else [(s*.72,ys-.02),(s*.20,ys+.26),(s*.02,ys+.80)];pipe(m,[(x,y,fz(x,y)+.035) for x,y in P],.012,BK,1,0,5);a,b=(s*.02,ys+.10),(s*.06,ys+1.0);m.tube((a[0],a[1],fz(*a)+.03),(b[0],b[1],fz(*b)+.03),.014,BK,1,0,5)
        for z in np.linspace(-5.0,4.0,7):
            if min(abs(z-a) for a in c['ax'])>.8:rbox(m,(s*(W+.012),.66,z),(.02,.045,.10),.008,AMB,15)
        rbox(m,(s*1.04,1.18,ZB-.012),(.20,.62,.05),.03,(.10,.02,.02),1);[m.box((s*1.04,y,ZB-.040),(.15,.15,.01),k,15) for y,k in((1.38,RED),(1.18,AMB),(1.00,(.92,.92,.88)))];m.box((s*1.04,yt-.05,ZB-.008),(.16,.05,.02),RED,15)
        rbox(m,(s*.86,yt+.02,fz(.86,yt)-.10),(.14,.05,.10),.02,AMB,15)
    # stern: pane, grille, plate, bumper
    m.box((0,(c.get('rb',c['yb'])+.12+yt-.16)/2,ZB-.006),(2.02,yt-.16-c.get('rb',c['yb'])-.12,.012),(.05,.06,.07),16);rbox(m,(0,.52,ZB-.02),(2.36,.24,.10),.05,DK,1);rbox(m,(0,.86,ZB-.012),(1.30,.44,.03),.03,DK,1)
    [rbox(m,(0,.70+k*.065,ZB-.03),(1.22,.028,.02),.008,(.20,.20,.22),3) for k in range(6)];m.box((0,1.24,ZB-.010),(.56,.15,.015),(.90,.90,.86),1);t=text('ঢাকা মেট্রো-ব ১৫-৭৮৬০',.050);lay(m,t,lambda x,y:(t.shape[1]/SC/2-x/SC,1.24+t.shape[0]/SC/2-y/SC,ZB-.021),(0,0,-1),(.06,.06,.07),1,0,.7,6)
    # the pane and the lines of the front door on the left, locker lids along the belly
    s=1;m.quad((s*(W+.003),.62,4.70),(s*(W+.003),.62,5.31),(s*(W+.003),c['cab'][0]-.05,5.31),(s*(W+.003),c['cab'][0]-.05,4.70),(.05,.06,.07),16,n=(s,0,0))
    for s in(-1,1):
        [m.box((s*(W+.001),(.50+c['cab'][1])/2,z),(.006,c['cab'][1]-.50,.014),BK,1) for z in((4.62,ZS-.005) if s>0 else(4.62,ZS-.005))]
        for a,b in c['lids']:[m.box((s*(W+.001),(.46+1.02)/2,z),(.005,.56,.012),(.05,.05,.055),1) for z in(a,b)];m.box((s*(W+.001),1.02,(a+b)/2),(.005,.012,b-a),(.05,.05,.055),1);rbox(m,(s*(W+.006),.92,(a+b)/2),(.014,.05,.12),.006,BK,1)
    t=text('ঢাকা মেট্রো-ব ১৫-৭৮৬০',.050);k=.52;m.box((0,k,fz(0,k)+.045),(.62,.15,.02),(.90,.90,.86),1);lay(m,t,lambda x,y:(x/SC-t.shape[1]/SC/2,k+t.shape[0]/SC/2-y/SC,fz(0,k)+.057),(0,0,1),(.06,.06,.07),1,0,.7,6)
def cluster(m,fz,s,x,y,w=.40,h=.20,tilt=.25):   # eyes: a dark slanting glass with two round lamps and a line of light
    z=fz(x,y);R=Rm(s*.52*min(1,(x/W)**3),0,0)@np.eye(3) if 0 else None;ya=math.atan2(fz(x-.15,y)-fz(x+.15,y),.30);RR=Rm(s*ya)
    q=M();rbox(q,(0,0,0),(w,h,.07),.05,(.04,.045,.05),16);[lamp(q,(u*w,-.01,.036),.062 if h>.17 else .05) for u in(-.24,.20)];rbox(q,(0,h/2-.015,.034),(w*.92,.022,.02),.008,(1,1,.96),15);rbox(q,(s*w*.42,-.02,.030),(.05,h*.6,.02),.01,AMB,15);put(m,q,(s*x,y,z+.0),RR);return z
def bird(A,z,y,k,t=0.,part='all'):   # a sea eagle on the wing, seen from below: body, two long wings with fingers, a fan of a tail
    R=lambda P:[(z+k*(a*math.cos(t)-b*math.sin(t)),y+k*(a*math.sin(t)+b*math.cos(t))) for a,b in P]
    wing=[(.10,.05),(.16,.34),(.10,.62),(-.02,.86),(-.13,1.02),(-.12,.90),(-.20,.98),(-.18,.84),(-.27,.88),(-.23,.74),(-.32,.74),(-.24,.58),(-.24,.34),(-.16,.05)]
    if part!='head':
        A.poly(R(wing));A.poly(R([(a*.96-.02,-b*.80) for a,b in wing]));A.poly(R([(.22,.05),(.10,.085),(-.20,.07),(-.30,.03),(-.52,.17),(-.58,.06),(-.60,-.04),(-.54,-.13),(-.30,-.03),(-.20,-.07),(.10,-.085),(.22,-.05)]))
    if part!='wing':A.poly(R([(.08,.082),(.20,.085),(.31,.055),(.36,.015),(.43,-.015),(.36,-.035),(.28,-.065),(.18,-.085),(.08,-.082),(.03,0)]))
def shellp(A,z,y,k,t=0.,ribs=False):   # a scallop: a fan with a wavy edge and a small hinge
    R=lambda P:[(z+k*(a*math.cos(t)-b*math.sin(t)),y+k*(a*math.sin(t)+b*math.cos(t))) for a,b in P]
    if not ribs:
        T=np.linspace(-1.12,1.12,80);A.poly(R([(0,-.62)]+[((1+.055*math.cos(a*7*pi/1.12))*math.sin(a),-.62+(1+.055*math.cos(a*7*pi/1.12))*1.32*math.cos(a*.86)) for a in T]));A.poly(R([(-.34,-.70),(.34,-.70),(.22,-.46),(-.22,-.46)]))
    else:
        for i in range(-3,4):
            a=i*.30;u,v=math.sin(a),1.32*math.cos(a*.86);A.poly(R([(u*.24-.012,-.62+v*.24),(u*.24+.012,-.62+v*.24),(u*.90+.030,-.62+v*.90),(u*.90-.030,-.62+v*.90)]))
def curl(A,z,y,L,k,w,s=1):   # a gust of wind: a long line that rolls up at its end
    P=[(z-L+L*u,y+.05*k*math.sin(u*5)) for u in np.linspace(0,1,24)];cx,cy=P[-1][0],P[-1][1]+s*k;n=30
    for i in range(1,n+1):a=-s*pi/2+s*i/n*4.4;r=k*(1-.62*i/n);P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    for i,(p,q) in enumerate(zip(P[:-1],P[1:])):
        e=min(1,i/8)*min(1,(len(P)-i)/10+.25)*w;d=math.hypot(q[0]-p[0],q[1]-p[1])+1e-9;nx,ny=-(q[1]-p[1])/d*e,(q[0]-p[0])/d*e;A.poly([(p[0]+nx,p[1]+ny),(q[0]+nx,q[1]+ny),(q[0]-nx,q[1]-ny),(p[0]-nx,p[1]-ny)])
        A.disc(q[0],q[1],e)
def coral(A,z,y,h,seed,w=.045):   # a branching coral
    r=np.random.default_rng(seed)
    def br(x,y,a,l,w,d):
        X,Y=x+l*math.cos(a),y+l*math.sin(a);nx,ny=-math.sin(a),math.cos(a);A.poly([(x+nx*w,y+ny*w),(X+nx*w*.8,Y+ny*w*.8),(X-nx*w*.8,Y-ny*w*.8),(x-nx*w,y-ny*w)]);A.disc(X,Y,w*.84)
        if d:
            for q in(-1,1):br(X,Y,a+q*(.36+.22*r.random()),l*(.66+.2*r.random()),w*.80,d-1)
    br(z,y,pi/2+r.normal()*.08,h*.36,w,3)
def fish(A,z,y,k,s=1,part=0):
    P=lambda L:[(z+s*k*a,y+k*b) for a,b in L]
    if not part:T=np.linspace(0,2*pi,30);A.poly(P([(.50*math.cos(a),.27*math.sin(a)*(1-.25*math.cos(a))) for a in T]));A.poly(P([(-.40,0),(-.80,.30),(-.68,0),(-.80,-.30)]));A.poly(P([(-.12,.22),(.14,.42),(.24,.18)]))
    else:
        for a,b in((-.10,.02),(.16,.26)):A.poly(P([(a,-.29),(b,-.27),(b,.27),(a,.29)]))
def baluka():   # the tall one, engine behind
    c=dict(yb=2.02,yt=3.20,roof=3.62,scr=(1.36,3.02),rake=.52,nose=.05,ax=(3.3,-3.2,-4.3),cab=(1.42,2.50),floor=1.52,win=[(-5.62+i*1.40,-5.62+i*1.40+1.33,2.09,3.12) for i in range(7)],lids=[(-2.5,-1.3),(-1.3,-.1),(-.1,1.1),(1.1,2.3)],msl=1)
    m,g,zf,fz,F=shell(c);common(m,g,c,fz,F);seats(m,c,np.arange(-5.0,3.3,.92),(-.93,-.47,.47,.93),(.30,.06,.09),(.90,.88,.82))
    for s in(-1,1):cluster(m,fz,s,.88,.92,.46,.20);k=fz(.86,.60);rbox(m,(s*.86,.60,k+.01),(.26,.09,.05),.03,DK,1);lamp(m,(s*.86,.60,k+.045),.04,LMP,1,BK,.02)
    # golden blade across the nose, a wave for a badge, the trip board
    a=Image.new('L',(int(2.4*SC),int(.7*SC)));d=ImageDraw.Draw(a);X=np.linspace(0,a.width,90);y=lambda x,k:(.36+.13*math.cos((x/a.width-.5)*2*pi)*1.0-k)*SC;d.polygon([(x,y(x,0)) for x in X]+[(x,y(x,-.055*math.sin(pi*x/a.width)**.5-.004)) for x in X[::-1]],fill=255);onface(m,np.array(a),1.2,1.42,fz,W1,3,2,.010,.7)
    b=Image.new('L',(300,150));d=ImageDraw.Draw(b);d.polygon([(150,132),(118,92),(70,74),(6,20),(84,42),(130,62),(150,46),(170,62),(216,42),(294,20),(230,74),(182,92)],fill=255);onface(m,np.array(b),.26,1.22,fz,CREAM,3,0,.030,.7,580)
    t=text('শঙ্খচিল পরিবহন',.115);onface(m,t,t.shape[1]/SC/2,3.19,fz,CREAM,3,0,.012);lcd(m,fz,'কুয়াকাটা - ঢাকা',2.905)
    # the flank: dunes and a long wave, palms at the stern, birds
    A=Art(2.02);ax=c['ax'];e=lambda z:(z-ZB)/(ZS-ZB)
    w1=lambda z:.80+.20*math.sin(e(z)*7.2+.4)+.42*(1-e(z))**2;A.band(lambda z:.38,w1);cut_arches(A,ax);A.put(m,W1,3,2,.004)
    w2=lambda z:w1(z)-.10-.05*math.sin(e(z)*11);A.band(lambda z:.38,w2);cut_arches(A,ax);A.put(m,(.05,.30,.42),3,0,.0055)
    w3=lambda z:w2(z)-.13-.06*math.sin(e(z)*13+1.4);A.band(lambda z:w3(z)-.030-.02*math.sin(e(z)*30),w3);A.band(lambda z:.38,lambda z:w3(z)-.14);cut_arches(A,ax);A.put(m,(.62,.86,.88),3,0,.007)
    B=[(-4.62,1.50,.60,1.02),(-3.20,1.74,.27,.92),(-3.05,1.36,.19,1.2),(2.75,1.62,.30,.98)]
    [bird(A,*q,part='wing') for q in B];A.put(m,(.60,.24,.09),3,0,.0085,.7);[bird(A,*q,part='head') for q in B];A.put(m,CREAM,3,0,.0100,.6)
    t=text('শঙ্খচিল পরিবহন',.38);side(m,t,-1.05,1.90,CREAM,3,0,.010,flip=True);t=text('কুয়াকাটা • বরিশাল • ঢাকা',.12);side(m,t,.62,1.36,W1,3,2,.010,flip=True)
    rbox(m,(0,3.70,-1.6),(1.75,.24,2.6),.10,W1,3,1);rbox(m,(0,3.68,2.2),(1.5,.16,1.3),.07,W1,3,1);sternname(m,'শঙ্খচিল পরিবহন',c);m.a.append(g.arr());return m.arr()
def lcd(m,fz,t,y,col=(1.,.62,.10)):   # the lit board behind the screen
    k=text(t,.12);w,h=k.shape[1]/SC,k.shape[0]/SC;z=fz(0,y)-.10;rbox(m,(0,y,z-.02),(w+.16,h+.10,.03),.02,(.02,.02,.025),1);lay(m,k,lambda x,Y:(x/SC-w/2,y+h/2-Y/SC,z),(0,0,1),col,15)
def sternname(m,t,c,col=CREAM):
    k=text(t,.20);w,h=k.shape[1]/SC,k.shape[0]/SC;y=c['yb']-.06;lay(m,k,lambda x,Y:(w/2-x/SC,y-Y/SC,ZB-.008),(0,0,-1),col,3)
def jonaki():   # the chair coach with its engine in front: upright face, a wide mouth
    c=dict(yb=1.74,yt=2.84,roof=3.20,scr=(1.44,2.63),rake=.24,nose=.09,ax=(3.3,-3.2),cab=(1.46,2.46),floor=1.24,win=[(-5.66+i*1.24,-5.66+i*1.24+1.16,1.81,2.76) for i in range(8)],lids=[(-2.4,-1.0),(-1.0,.4),(.4,1.8)])
    m,g,zf,fz,F=shell(c);common(m,g,c,fz,F);seats(m,c,np.arange(-5.1,3.3,.84),(-.93,-.47,.47,.93),(.10,.22,.34),(.90,.80,.40))
    z=fz(0,1.0)
    a=Image.new('L',(int(1.5*SC),int(.5*SC)));d=ImageDraw.Draw(a);d.rounded_rectangle([4,4,a.width-5,a.height-5],60,fill=255);onface(m,np.array(a),.75,1.24,fz,DK,1,0,.010)
    for k in range(5):y=1.17-k*.085;w=1.30-.10*abs(k-2);pipe(m,[(x,y,fz(x,y)+.028) for x in np.linspace(-w/2,w/2,9)],.017,CH if k%2 else W1,3,0 if k%2 else 2,6)
    for s in(-1,1):cluster(m,fz,s,.98,1.02,.30,.30);k=fz(.84,.58);rbox(m,(s*.84,.58,k+.0),(.36,.12,.07),.04,DK,1);[lamp(m,(s*x,.58,fz(x,.58)+.045),.045,LMP,1,CH,.02) for x in(.76,.92)]
    b=Image.new('L',(240,240));d=ImageDraw.Draw(b);T=np.linspace(-1.12,1.12,70);d.polygon([(120,205)]+[(120+95*(1+.055*math.cos(a*7*pi/1.12))*math.sin(a),205-150*(1+.055*math.cos(a*7*pi/1.12))*math.cos(a*.86)) for a in T],fill=255);d.polygon([(88,214),(152,214),(140,190),(100,190)],fill=255);[d.line([(120+95*.26*math.sin(a),205-150*.26*math.cos(a*.86)),(120+95*.92*math.sin(a),205-150*.92*math.cos(a*.86))],fill=0,width=7) for a in np.arange(-3,4)*.30];onface(m,np.array(b),.13,1.46,fz,CREAM,3,0,.034,.7,900)   # a shell for a badge
    t=text('ঝিনুক এক্সপ্রেস',.085);onface(m,t,t.shape[1]/SC/2,2.80,fz,CREAM,3,0,.012);lcd(m,fz,'কুয়াকাটা - খুলনা',2.44)
    A=Art(1.74);ax=c['ax'];r=np.random.default_rng(12);e=lambda z:(z-ZB)/(ZS-ZB)
    f1=lambda z:.66+.11*math.sin(e(z)*8.5)+.42*(1-e(z))**2;A.band(lambda z:.38,f1);cut_arches(A,ax);A.put(m,W1,3,2,.004)   # wet sand, and the edge of the water on it
    A.band(lambda z:f1(z)-.150-.03*math.sin(e(z)*24),lambda z:f1(z)-.105-.03*math.sin(e(z)*24));A.band(lambda z:f1(z)-.215-.02*math.sin(e(z)*31+1),lambda z:f1(z)-.195-.02*math.sin(e(z)*31+1));cut_arches(A,ax);A.put(m,CREAM,3,0,.0055)
    S=[(-4.55,1.30,.34,.22),(-5.35,1.10,.20,-.3),(-3.75,1.02+.10,.17,-.35),(-2.55,1.42,.16,.3),(2.52,1.44,.19,.25),(3.95,1.36,.24,-.18),(2.85,1.12,.12,-.4)]
    [shellp(A,*q) for q in S];A.put(m,(.96,.74,.66),3,0,.007,.7);[shellp(A,*q,ribs=True) for q in S];A.put(m,(.72,.36,.34),3,0,.0085,.6)
    P=[(-4.05,1.52,.050),(-3.90,1.42,.030),(-5.05,1.56,.036),(-3.25,1.28,.040),(-3.05,1.38,.024),(-2.20,1.22,.028),(2.86,1.56,.034),(2.05,1.12,.026),(3.42,1.46,.034),(3.55,1.32,.022),(4.22,1.10,.030),(1.95,1.56,.020)]
    [A.disc(*p) for p in P];A.put(m,(.97,.95,.92),16,0,.007,.5);[A.disc(z-q*.3,y+q*.3,q*.28) for z,y,q in P];A.put(m,(1,1,1),15,0,.0085,.4)
    t=text('ঝিনুক এক্সপ্রেস',.36);side(m,t,-1.75,1.62,CREAM,3,0,.010,flip=True);t=text('চেয়ার কোচ সার্ভিস',.12);side(m,t,1.06,1.46,CREAM,3,0,.010,flip=True)
    for z in(-3.6,0.4):rbox(m,(0,3.22,z),(.9,.14,.9),.05,W1,3,1)
    sternname(m,'ঝিনুক এক্সপ্রেস',c,CREAM);m.a.append(g.arr());return m.arr()
def megh():   # two rows of small panes: beds above and below
    Z=[(-5.60+i*1.93,-5.60+i*1.93+1.72) for i in range(5)];c=dict(yb=1.42,yt=3.52,roof=3.88,scr=(1.40,3.02),rake=.40,nose=.04,ax=(3.3,-3.2,-4.3),cab=(1.42,2.50),floor=1.24,win=[(a,b,1.62,2.24) for a,b in Z]+[(a,b,2.78,3.36) for a,b in Z],lids=[(-2.3,-.9),(-.9,.5),(.5,1.9)],rb=1.86,band=(W1,1),brow=(.05,.055,.065),msl=2)
    m,g,zf,fz,F=shell(c)
    for s in(-1,1):   # each pane in its dark frame
        for a,b,p,q in c['win']:
            for y0,y1,z0,z1 in((p-.05,p,a-.05,b+.05),(q,q+.05,a-.05,b+.05),(p,q,a-.05,a),(p,q,b,b+.05)):m.quad((s*(W+.003),y0,z0),(s*(W+.003),y0,z1),(s*(W+.003),y1,z1),(s*(W+.003),y1,z0),BK,3,n=(s,0,0))
            [m.box((s*(W-.06),(p+q)/2,z),(.03,q-p,.20),(.72,.30,.36),33) for z in(a+.10,b-.10)]
        for a,b in ([] if LITE else Z):
            for y in(1.44,2.60):   # beds, pillow, blanket
                x=s*.86;m.box((x,y,(a+b)/2),(.72,.08,b-a+.1),(.30,.30,.33),1);rbox(m,(x,y+.10,(a+b)/2),(.68,.12,b-a+.04),.04,(.86,.86,.84),33);rbox(m,(x,y+.20,b-.20),(.50,.10,.30),.045,(.95,.95,.93),33);rbox(m,(x,y+.18,a+.55),(.70,.06,.95),.025,(.16,.36,.56),33);m.tube((s*.50,y+.30,a+.2),(s*.50,y+.30,b-.4),.014,CH,3,0,5)
    common(m,g,c,fz,F)
    for s in(-1,1):cluster(m,fz,s,.90,.98,.42,.18);k=fz(.86,.60);lamp(m,(s*.86,.60,k+.03),.05,LMP,1,BK,.03)
    pipe(m,[(x,1.16,fz(x,1.16)+.016) for x in np.linspace(-1.02,1.02,17)],.013,(1,1,.96),15,0,5)
    class F_(Art):
        def __init__(a):a.top=.60;a.w=int(1.2*SC*2);a.h=int(.6*SC*2);a.new()
        def p(a,z,y):return(z*SC*2,(a.top-y)*SC*2)
    q=F_();curl(q,.62,.16,.50,.10,.020);curl(q,.78,.10,.44,.075,.017,-1) if 0 else curl(q,.80,.09,.60,.065,.016);onface(m,np.array(q.im),.52,1.38,fz,(1,1,1),3,0,.030,.6,SC*2)
    t=text('নোনা হাওয়া',.20);onface(m,t,t.shape[1]/SC/2,3.40,fz,(1,1,1),3,0,.012);lcd(m,fz,'কুয়াকাটা - চট্টগ্রাম',2.80)
    A=Art(1.55);ax=c['ax'];r=np.random.default_rng(5)
    e=lambda z:(z-ZB)/(ZS-ZB)
    def swell(y,k,n,ph):   # a sea of crests that lean before the wind
        Z=np.linspace(ZB,ZS,900);u=lambda z:((e(z)*n+ph)%1);A.poly([(ZB,.38)]+[(z,y+k*(u(z)**2.2 if u(z)<.90 else (1-u(z))/.10*.79)) for z in Z]+[(ZS,.38)]);cut_arches(A,ax)
    swell(.80,.24,11,.3);A.put(m,W1,3,2,.004);swell(.60,.20,14,.75);A.put(m,(1.,1.,1.),3,0,.0055)
    for z,y,L,k,w,s_ in((-2.7,1.20,2.3,.13,.020,1),(-1.3,1.06,1.9,.09,.015,1),(1.5,1.22,2.2,.12,.019,1),(4.1,1.10,1.4,.12,.018,1)):curl(A,z,y,L,k,w,s_)
    cut_arches(A,ax);A.put(m,(1,1,1),3,0,.007,.6)
    B=Art(3.52)
    def kite(z,y,h,cols,o):
        for i,q in enumerate(cols):
            a=i*pi/2;P=[(z,y),(z+h*.62*math.cos(a),y+h*math.sin(a)),(z+h*.62*math.cos(a+pi/2),y+h*math.sin(a+pi/2))];B.poly(P);B.put(m,q,3,0,o)
        T=[(z-.25*u-.10*math.sin(u*7),y-h-.42*u) for u in np.linspace(0,1,24)];w=.012;B.poly([(a+w,b) for a,b in T]+[(a-w,b) for a,b in T[::-1]]);[B.poly([(T[i][0]+q*.055,T[i][1]+.03),(T[i][0],T[i][1]),(T[i][0]+q*.055,T[i][1]-.03)]) for i in(8,14,20) for q in(-1,1)];B.put(m,(.85,.16,.20),3,0,o,.6)
    kite(4.20,3.05,.24,((.92,.24,.20),(.98,.76,.12),(.92,.24,.20),(.98,.76,.12)),.006);kite(4.02,2.02,.17,((.20,.62,.40),(1,1,1),(.20,.62,.40),(1,1,1)),.007)
    t=text('নোনা হাওয়া পরিবহন',.30);side(m,t,-1.75,2.72,(1,1,1),3,0,.010,flip=True);t=text('রাতের ঘুম, ভোরে সাগর',.13);side(m,t,-4.85,2.58,W1,3,2,.010,flip=True)
    rbox(m,(0,3.94,-1.2),(1.7,.20,2.4),.09,(.95,.95,.95),3);sternname(m,'নোনা হাওয়া পরিবহন',dict(yb=1.86),(1,1,1));m.a.append(g.arr());return m.arr()
def probal():   # a touring coach: one long pane from end to end, white roof, the reef on its flanks
    c=dict(yb=1.88,yt=3.04,roof=3.44,scr=(1.30,2.92),rake=.62,nose=.06,ax=(3.3,-3.2),cab=(1.40,2.48),floor=1.40,win=[(-5.60+i*1.98,-5.60+i*1.98+1.92,1.95,2.97) for i in range(5)],lids=[(-2.4,-1.0),(-1.0,.4),(.4,1.8)],msl=2,brow=(.05,.055,.065))
    m,g,zf,fz,F=shell(c);common(m,g,c,fz,F);seats(m,c,np.arange(-5.0,3.3,.90),(-.93,-.47,.47,.93),(.06,.30,.34),(.98,.60,.36))
    for s in(-1,1):   # three round lamps in a slanting row, a line of light over them
        for x,y,r in((.98,1.04,.075),(.80,.97,.068),(.64,.91,.058)):z=fz(x,y);rbox(m,(s*x,y,z-.01),(r*2.7,r*2.7,.06),r*.9,BK,1);lamp(m,(s*x,y,z+.03),r,LMP,1,CH,.03)
        pipe(m,[(s*x,1.17-.16*(1.06-x),fz(x,1.17-.16*(1.06-x))+.018) for x in np.linspace(.50,1.08,8)],.012,(1,1,.96),15,0,5);k=fz(.86,.58);rbox(m,(s*.86,.58,k+.0),(.30,.10,.06),.04,DK,1);lamp(m,(s*.86,.58,k+.035),.04,LMP,1,BK,.02);rbox(m,(s*1.10,1.00,fz(1.10,1.0)+.0),(.05,.13,.05),.015,AMB,15)
    class F_(Art):
        def __init__(a):a.top=.60;a.w=int(1.2*SC*2);a.h=int(.6*SC*2);a.new()
        def p(a,z,y):return(z*SC*2,(a.top-y)*SC*2)
    q=F_();fish(q,.62,.30,.42);onface(m,np.array(q.im),.62,1.32,fz,(.99,.52,.22),3,0,.028,.6,SC*2);q.new();fish(q,.62,.30,.42,1,1);onface(m,np.array(q.im),.62,1.32,fz,(1,1,1),3,0,.034,.6,SC*2)
    t=text('প্রবাল দ্বীপ পরিবহন',.10);onface(m,t,t.shape[1]/SC/2,3.045,fz,(1,1,1),3,0,.012);lcd(m,fz,'কুয়াকাটা - কক্সবাজার',2.815)
    A=Art(1.88);ax=c['ax'];e=lambda z:(z-ZB)/(ZS-ZB);r=np.random.default_rng(4)
    b1=lambda z:.72+.13*math.sin(e(z)*10+.6)+.20*(1-e(z))**2;A.band(lambda z:.38,b1);cut_arches(A,ax);A.put(m,W1,3,2,.004)
    for col,o,L in(((.96,.40,.34),.0055,((-5.45,.62,.86,1),(-3.95,.55,.62,2),(-1.75,.42,.55,3),(1.05,.42,.52,4),(2.42,.50,.66,5),(4.48,.50,.66,6))),((.99,.70,.30),.0070,((-4.95,.55,.62,7),(-2.15,.42,.42,8),(.55,.42,.40,9),(4.15,.46,.50,10),(-.62,.42,.34,15))),((.88,.30,.56),.0085,((-5.72,.50,.50,11),(-4.45,.52,.50,12),(1.55,.42,.38,13),(4.72,.44,.42,14)))):
        [coral(A,z,y,h,sd,.030+.022*h) for z,y,h,sd in L];cut_arches(A,ax);A.put(m,col,3,0,o,.8)
    b2=lambda z:.52+.05*math.sin(e(z)*22);A.band(lambda z:.38,b2);cut_arches(A,ax);A.put(m,(.96,.88,.70),3,0,.0100)
    K=[(-4.55,1.62,.22,1),(-5.10,1.44,.15,1),(-3.55,1.42,.18,1),(-2.95,1.64,.12,1),(2.55,1.60,.17,1),(3.55,1.46,.21,1),(4.10,1.28,.12,1),(2.05,1.36,.12,1)]
    [fish(A,*q) for q in K];A.put(m,(.99,.80,.20),3,0,.0100,.6);[fish(A,*q,1) for q in K];A.put(m,(.05,.14,.30),3,0,.0112,.5)
    P=[(-4.1+r.random()*8.2,1.05+r.random()*.70,.014+.020*r.random()) for _ in range(44)];P=[p for p in P if not(-2.1<p[0]<1.9 and p[1]>1.16)];[A.disc(*p) for p in P];[A.disc(z,y,q*.62,0) for z,y,q in P];A.put(m,(.88,.98,1.),3,0,.0085,.5)
    t=text('প্রবাল দ্বীপ পরিবহন',.36);side(m,t,-1.85,1.78,(1,1,1),3,0,.0112,flip=True)
    rbox(m,(0,3.52,-1.4),(1.7,.20,2.4),.09,W1,3,2);sternname(m,'প্রবাল দ্বীপ পরিবহন',c,(1,1,1));m.a.append(g.arr());return m.arr()
COACH=dict(baluka=baluka,jonaki=jonaki,megh=megh,probal=probal)

def lite(a,q):   # small things go, the pictures and words on the skin stay
    t=a.reshape(-1,3,14);ar=np.linalg.norm(np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]),axis=1)/2;x=np.abs(t[:,:,0]).min(1);k=(x>W+.0035)&(x<W+.0125)|(t[:,:,2].max(1)<ZB-.006)&(np.abs(t[:,:,0]).max(1)<1.2)&(t[:,:,1].min(1)>1.3)|(t[:,:,2].min(1)>5.28)&(t[:,:,1].min(1)>.3);n=~k;w=k|(ar>=np.quantile(ar[n],q));return t[w].reshape(-1,14)

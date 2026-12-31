# cars and buses of the road: pressed bodies, real glass (material 47, blended), seats and a dashboard inside
import math,numpy as np
from kit import M,Rm,smooth

BK=(.045,.045,.05);DK=(.10,.10,.11);CH=(.84,.85,.87);SEAT=(.20,.19,.19);TR=(.13,.13,.135);HEAD=(.62,.60,.56);RED=(.80,.03,.03);AMB=(.98,.46,.06)
G=47
def ss(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def tyre(m,x,y,z,r,w,n=7,hub=(.66,.67,.69)):   # rubber with a shoulder, a dished rim, spokes, a cap
    s=1 if x>0 else -1;A=np.linspace(0,2*math.pi,25);RB=(.055,.055,.058);q=M();pr=[(r*.64,w*.46),(r*.80,w*.52),(r*.93,w*.48),(r,w*.34),(r,-w*.34),(r*.92,-w*.5),(r*.6,-w*.5)]
    f=lambda t,R,u:(x+s*u,y+R*math.sin(t),z+R*math.cos(t))
    for (r0,u0),(r1,u1) in zip(pr[:-1],pr[1:]):
        for a,b in zip(A[:-1],A[1:]):q.quad(f(a,r0,u0),f(b,r0,u0),f(b,r1,u1),f(a,r1,u1),RB,1)
    m.a.append(out(smooth(q.arr(),40),(x,y,z)));N=(s,0,0)
    for a,b in zip(A[:-1],A[1:]):
        m.raw([(x+s*w*.10,y,z),f(a,r*.62,w*.10),f(b,r*.62,w*.10)],N,0,(.05,.05,.055),1);m.quad(f(a,r*.565,w*.40),f(b,r*.565,w*.40),f(b,r*.655,w*.49),f(a,r*.655,w*.49),hub,3,n=N);m.quad(f(a,r*.565,w*.40),f(b,r*.565,w*.40),f(b,r*.60,w*.10),f(a,r*.60,w*.10),tuple(np.array(hub)*.55),3)
    for k in range(n):
        a=k*2*math.pi/n+.2;h=.62/n*2.2;c,e=h*.55,h*.42;P=[f(a-c*1.9,r*.13,w*.36),f(a+c*1.9,r*.13,w*.36),f(a+e,r*.58,w*.42),f(a-e,r*.58,w*.42)];m.quad(*P,hub,3,n=N)
        for i,j in((0,3),(1,2)):m.quad(P[i],P[j],tuple(np.array(P[j])-(s*w*.16,0,0)),tuple(np.array(P[i])-(s*w*.16,0,0)),tuple(np.array(hub)*.6),3)
    m.tube((x+s*w*.34,y,z),(x+s*w*.40,y,z),r*.15,hub,3,0,12,cap=True)
def out(a,c):   # normals away from the axis of the body
    d=a[:,:3]-np.array(c(a[:,2]) if callable(c) else c);f=(a[:,3:6]*d).sum(1)<0;a[f,3:6]*=-1;return a
def car(suv=0,l=0):
    m=M();BL=1.02 if suv else .91;HT=1.76 if suv else 1.455;HW=.915;zF,zR=(2.30,-2.24) if suv else (2.32,-2.30)
    cow,rb=1.02,(-2.12 if suv else -1.46);hood=.96 if suv else .84;deck=.96
    ZW=(1.40,-1.40);WR=.335
    # ---- the shell below the windows
    fr=np.array([0,.05,.18,.36,.54,.70,.82,.92,1.]);fx=np.array([.90,.955,.985,.998,1.,.988,.985,.965,.92]);NT=5 if l==0 else 2
    def shoulder(z):
        if z>cow:return hood+(BL-hood)*(1-ss((z-cow)/.55))-(.10 if suv else .13)*ss((z-1.55)/.75)
        if z<rb+.10 and not suv:return BL+(deck-BL)*ss((rb+.10-z)/.25)-.05*ss((rb-.35-z)/.5)
        return BL
    wid=lambda z:HW*(1-.085*ss((z-1.5)/.85)**1.4-.07*ss((-1.6-z)/.75)**1.4)
    def bot(z):return .235+.05*ss((z-1.85)/.45)+.10*ss((-1.8-z)/.5)
    def nose(x,y,s):   # how far the ends are drawn back at a height and a side
        u=abs(x)/HW;r=.20*u**3.2+(.012*u if 1 else 0)
        if s>0:return r+.10*ss((y-.52)/.42)**1.3+.05*ss((.34-y)/.12)
        return r*.8+(.02 if suv else .05)*ss((y-.62)/.35)+.05*ss((.42-y)/.12)
    step=[.055,.16,.4][min(l,2)];Z=list(np.arange(zR,zF+1e-6,step))
    if Z[-1]<zF-1e-3:Z.append(zF)
    def ring(z):
        y0,ys,w=bot(z),shoulder(z),wid(z);P=[(w*fx[i],y0+(ys-y0)*fr[i]) for i in range(9)];cab=rb-.02<z<cow+.02
        cr=.045 if z>cow else .03
        for k in range(1,NT+1):u=1-k/NT;P.append((w*.92*u,ys+cr*(1-u**2.4)))
        Q=[]
        for i,(x,y) in enumerate(P):
            zz=z;b=ss((z-(zF-.50))/.50)
            if b>0:zz=z-nose(x,y,1)*b
            b=ss(((zR+.45)-z)/.45)
            if b>0:zz=z+nose(x,y,-1)*b
            Q.append((x,y,zz))
        return Q
    q=M();RS=[ring(z) for z in Z];n=len(RS[0])
    for a,b,za,zb in zip(RS[:-1],RS[1:],Z[:-1],Z[1:]):
        zc=(za+zb)/2
        for i in range(n-1):
            if i>=8 and rb<zc<cow:continue
            yc=(a[i][1]+a[i+1][1]+b[i][1]+b[i+1][1])/4
            if any((yc-WR)**2+((a[i][2]+b[i][2])/2-w)**2<.405**2 for w in ZW) and i<8:continue
            for s in(1,-1):f=lambda p:(p[0]*s,p[1],p[2]);q.quad(f(a[i]),f(b[i]),f(b[i+1]),f(a[i+1]),(1,1,1),3,1)
    for R,s in((RS[-1],1),(RS[0],-1)):   # the two ends, closed across
        NX=8 if l==0 else 3
        for i in range(8):
            y0,y1=R[i][1],R[i+1][1]
            for k in range(NX):
                x=[R[i][0]*(2*(k+e)/NX-1) for e in(0,1)]+[R[i+1][0]*(2*(k+e)/NX-1) for e in(1,0)];y=[y0,y0,y1,y1];ez=(zF if s>0 else zR);q.quad(*[(X,Y,ez-s*nose(X,Y,s)) for X,Y in zip(x,y)],(1,1,1),3,1)
        for k in range(NX):   # up to the crown
            x=[2*(k+e)/NX-1 for e in(0,1)];xs,ys=R[8][0],R[8][1];ez=(zF if s>0 else zR);cr=.045 if s>0 else .03;f=lambda u,t:(xs*u,ys+(cr*(1-abs(u)**2.4) if t else 0),ez-s*nose(xs*u,ys,s));q.quad(f(x[0],0),f(x[1],0),f(x[1],1),f(x[0],1),(1,1,1),3,1)
    b=smooth(q.arr(),52);m.a.append(out(b,lambda z:np.stack([0*z,0*z+.55,np.clip(z,-1.9,1.9)],1)))
    side=lambda z,y:wid(z)*np.interp((y-bot(z))/(shoulder(z)-bot(z)),fr,fx)
    # ---- wheel arches, sills, wheels
    for s in(-1,1):
        for z in ZW:
            A=np.linspace(-.18,math.pi+.18,[17,9,5][min(l,2)]);arch=M()
            for p,r in zip(A[:-1],A[1:]):
                f=lambda t,R,dx:(s*(side(z+R*math.cos(t),max(.30,WR+R*math.sin(t)))+dx),WR+R*math.sin(t),z+R*math.cos(t));arch.quad(f(p,.375,-.01),f(r,.375,-.01),f(r,.395,.012),f(p,.395,.012),(1,1,1),3,1) if not suv else arch.quad(f(p,.375,-.01),f(r,.375,-.01),f(r,.39,.020),f(p,.39,.020),TR,1);arch.quad(f(p,.395,.012),f(r,.395,.012),f(r,.455,.004),f(p,.455,.004),(1,1,1) if not suv else TR,3 if not suv else 1,0 if suv else 1)
                g=lambda t,x:(s*x,WR+.385*math.sin(t),z+.385*math.cos(t));m.quad(g(p,.55),g(r,.55),g(r,.90),g(p,.90),BK,1)
            m.a.append(out(smooth(arch.arr(),50),(0,.4,z)));m.tube((s*.55,WR,z),(s*.56,WR,z),.33,BK,1,0,12,cap=True)
            if l==0:tyre(m,s*.80,WR,z,WR,.215,10 if suv else 7,hub=(.66,.67,.69))
            else:m.tube((s*.70,WR,z),(s*.905,WR,z),WR,BK,1,0,[0,12,7][min(l,2)],cap=True);m.tube((s*.905,WR,z),(s*.912,WR,z),WR*.62,(.60,.61,.63),3,0,9,cap=True)
        m.box((s*.86,.235,0),(.10,.09,2.0),TR,1)
    # ---- the roof and its posts
    hw=.665 if suv else .625;rf,rr=(.36,-1.92) if suv else (.22,-.86);ry=HT-.045
    NR=7 if l==0 else 3;roof=M();X=np.linspace(-1,1,9 if l==0 else 5);Zs=np.linspace(rr,rf,NR)
    def RP(x,z):t=(z-rr)/(rf-rr);w=hw*(1-.05*ss((t-.6)/.4)-.06*ss((.4-t)/.4));return(x*w,ry+.05*(1-abs(x)**2.6)+.03*(1-(2*t-1)**2)-.012*abs(x)**6,z+(.05*(1-x*x) if t>.5 else -.04*(1-x*x)))
    roof.loft([[RP(x,z) for x in X] for z in Zs],(1,1,1),3,1,False);m.a.append(out(smooth(roof.arr(),60),(0,.8,-.4)))
    m.a.append((lambda a:(a.__setitem__((slice(None),slice(8,11)),HEAD),a.__setitem__((slice(None),11),1),a.__setitem__((slice(None),12),0),a.__setitem__((slice(None),1),a[:,1]-.03),a.__setitem__((slice(None),slice(3,6)),-a[:,3:6]),a)[-1])(roof.arr().copy()))
    def post(a,b,w0,w1,d=.035,c=(1,1,1),mt=3,sl=1):   # flat post from belt to roof, w along z
        for s in(-1,1):
            A=[(s*a[0],a[1],a[2]-w0/2),(s*a[0],a[1],a[2]+w0/2)];B=[(s*b[0],b[1],b[2]-w1/2),(s*b[0],b[1],b[2]+w1/2)];I=lambda p:(p[0]-s*d,p[1],p[2]);pm=M();pm.quad(A[0],A[1],B[1],B[0],c,mt,sl);m.a.append(out(pm.arr(),(0,.9,a[2])))
            pm=M();pm.quad(A[1],I(A[1]),I(B[1]),B[1],c,mt,sl);pm.quad(A[0],I(A[0]),I(B[0]),B[0],c,mt,sl);pm.quad(I(A[0]),I(A[1]),I(B[1]),I(B[0]),DK,1);m.a.append(pm.arr())
    bx=.835;be=lambda z:BL+.005;rx_=lambda z:RP(1,z)[0];g=M()
    zA0,zA1=cow-.10,rf+.02;zB=-.24;zC0,zC1=((-1.16,-1.12) if suv else (-1.20,-.80));zD0,zD1=((rb+.12,rr+.10) if suv else (None,None))
    post((bx,be(0),zA0+.03),(rx_(rf),ry,zA1-.02),.10,.075);post((bx,be(0),zB),(rx_(zB),ry,zB),.085,.075,c=BK,mt=1,sl=0)
    if suv:post((bx,be(0),zC0),(rx_(zC1),ry,zC1),.09,.08,c=BK,mt=1,sl=0);post((bx,be(0),zD0),(rx_(rr),ry,zD1),.24,.19)
    else:post((bx,be(0),(zC0+rb)/2+.02),(rx_(rr),ry,rr+.05),.30,.14)
    # ledge under the windows, black weather strip, drip rail
    for s in(-1,1):
        m.quad((s*.845,BL-.004,rb),(s*.845,BL-.004,cow),(s*.76,BL+.004,cow),(s*.76,BL+.004,rb),BK,1);m.box((s*.842,BL+.006,(rb+cow)/2-.03),(.014,.022,cow-rb-.12),CH if not suv else BK,3 if not suv else 1);m.tube((s*(rx_(rf)+.004),ry-.008,rf),(s*(rx_(rr)+.004),ry-.008,rr),.012,BK,1,0,5)
    tint=lambda a:(.10,.14,.14,a)
    def pane(P,al,n=1):g.quad(*P,(al,.5,.5),G) if l==0 else g.quad(*P,(.05,.065,.075),16)
    for s in(-1,1):
        F=lambda z0,z1,t0,t1,al:pane([(s*bx,be(0),z0),(s*bx,be(0),z1),(s*rx_(t1),ry-.004,t1),(s*rx_(t0),ry-.004,t0)],al)
        F(zB+.035,zA0-.01,zB+.03,zA1-.05,.30)
        if suv:F(zC0+.04,zB-.04,zC1+.035,zB-.035,.42);F(zD0+.11,zC0-.04,zD1+.09,zC1-.035,.55)
        else:F(zC0-.02,zB-.04,rr+.11,zB-.035,.42)
    # front and back screens, bowed
    K=6 if l==0 else 2
    def screen(zb,yb,wb,zt,yt,wt,bow,al,s):
        for k in range(K):
            u=[2*(k+e)/K-1 for e in(0,1)];f=lambda u,t:((wb if t==0 else wt)*u,(yb if t==0 else yt+.03*(1-u*u)),(zb if t==0 else zt)+s*bow*(1-u*u));pane([f(u[0],0),f(u[1],0),f(u[1],1),f(u[0],1)],al)
        for t in(0,1):   # black band round the glass
            for k in range(K):
                u=[2*(k+e)/K-1 for e in(0,1)];h=.045;f=lambda u,d:((wb+(wt-wb)*abs(t-d))*u,yb+(yt-yb)*abs(t-d)+.03*(1-u*u)*abs(t-d),zb+(zt-zb)*abs(t-d)+s*bow*(1-u*u)+s*.004);m.quad(f(u[0],0),f(u[1],0),f(u[1],h),f(u[0],h),BK,1)
    screen(cow-.02,BL+.012,.80,rf+.03,ry,.605 if not suv else .64,.07,.16,1)
    if suv:screen(rb+.02,BL+.06,.76,rr-.02,ry-.03,.62,.03,.55,-1);m.box((0,BL+.02,rb-.01),(1.60,.08,.05),(1,1,1),3,1)
    else:screen(rb+.02,BL+.012,.79,rr-.02,ry,.58,.06,.42,-1)
    if l>1:m.a.append(g.arr());return m.arr()
    # ---- inside
    if l==0:
        m.box((0,.36,-.25),(1.56,.03,2.7),BK,1);m.box((0,.62,rb+.05 if not suv else -2.0),(1.5,.5,.03),DK,1);m.box((0,.66,cow-.03),(1.56,.5,.03),BK,1)
        for s in(-1,1):m.quad((s*.755,.36,rb),(s*.755,.36,cow),(s*.765,BL,cow),(s*.765,BL,rb),(.17,.165,.16),1)
        d=M();d.loft([[(-.76,BL-.17,z0) if 0 else (x,y,z) for x,y,z in((X,BL-.22,.62),(X,BL-.06,.64),(X,BL-.005,.72),(X,BL+.0,.98))] for X in(-.76,-.38,0,.38,.76)],(.12,.12,.125),1,0,False);m.a.append(out(smooth(d.arr(),60),(0,BL-.3,.95)));m.box((0,BL-.13,.63),(.24,.12,.02),(.05,.06,.07),16)
        for s in(-1,1):
            for z,w in(((-.28,.52),)):
                import cabin;cabin.seat(m,s*.38,.645,z+.02,.48,back=.52)
        for z in((-1.12,-1.75) if suv else(-.90,)):
            c=M();c.loft([[(x,.56,z-.2),(x,.64,z-.22),(x,.65,z+.2),(x,.56,z+.25)] for x in(-.70,-.25,.25,.70)],SEAT,1,0,False);c.loft([[(x,.60,z-.18),(x,1.02,z-.30),(x,1.05,z-.36),(x,.60,z-.32)] for x in(-.70,-.25,.25,.70)],SEAT,1,0,False);m.a.append(out(smooth(c.arr(),55),(0,.8,z-.2)))
            for s in(-1,1):m.box((s*.40,1.11,z-.34),(.22,.11,.08),SEAT,1)
        A=np.linspace(0,2*math.pi,15);c0=np.array((-.38,.96,.42));U=np.array((1,0,0));V=np.array((0,.90,-.436));[m.tube(c0+.175*(math.cos(a)*U+math.sin(a)*V),c0+.175*(math.cos(b)*U+math.sin(b)*V),.014,BK,1,0,6) for a,b in zip(A[:-1],A[1:])];m.tube(c0,c0+(0,-.09,.20),.03,BK,1,0,6);m.box(c0,(.30,.035,.03),BK,1);m.box((0,HT-.20,cow-.62),(.22,.06,.02),BK,1)
    # ---- doors, handles, mirrors
    for s in(-1,1):
        if l==0:
            for z in((.90,zB+.02,-1.06 if not suv else -1.10)):
                Y=np.linspace(.29 if abs(z)<.95 else .72,BL-.01,7);[m.quad(*[(s*(side(zz,y)+.0025),y,zz) for y,zz in((a,z-.005),(a,z+.005),(b,z+.005),(b,z-.005))],BK,1) for a,b in zip(Y[:-1],Y[1:])]
            Zl=np.linspace(-1.92,1.90,24);[m.quad(*[(s*(side(z_,y)+.003),y,z_) for z_,y in((a,.735),(b,.735),(b,.743),(a,.743))],(.30,.30,.31),3) for a,b in zip(Zl[:-1],Zl[1:]) if not any(abs((a+b)/2-w)<.10 for w in ZW)]
            for z in(-.06,-.90):m.box((s*(side(z,.80)+.012),.80,z),(.026,.030,.17),(1,1,1) if not suv else CH,3,1 if not suv else 0);m.box((s*(side(z,.80)+.002),.80,z),(.008,.05,.20),BK,1)
        q=M();q.ball((0,0,0),1,(1,1,1),3,1,10 if l==0 else 5);a=q.arr().copy();a[:,:3]=a[:,:3]*(.105,.075,.075)+(s*.985,BL+.075,.74);m.a.append(a);m.box((s*.985,BL+.075,.672),(.165,.10,.012),(.72,.78,.82),16);m.box((s*.885,BL+.03,.75),(.10,.025,.05),BK,1)
    # ---- the face: grille, lamps under clear covers, bumper, plate
    fz=lambda x,y:zF-nose(x,y,1);bz=lambda x,y:zR+nose(x,y,-1)
    def patch(x0,x1,y0,y1,d,c,mt=1,sl=0,s=1,nx=4,sk=0,al=None):   # a piece lying on the nose or the tail
        F=fz if s>0 else bz
        for k in range(nx):
            a,b=x0+(x1-x0)*k/nx,x0+(x1-x0)*(k+1)/nx;ua,ub=k/nx,(k+1)/nx;P=[(a,y0+sk*ua),(b,y0+sk*ub),(b,y1+sk*.35*ub),(a,y1+sk*.35*ua)];pp=M();pp.quad(*[(x,y,F(x,y)+s*d) for x,y in P],c,mt,sl);m.a.append(out(pp.arr(),(0,.5,0)))
    T=.30 if suv else .27;y0=shoulder(1.9)-T+.02;gy0,gy1=y0+.0,y0+.135
    patch(-.36,.36,gy0-.02,gy1+.02,.006,CH,3,nx=6);patch(-.34,.34,gy0-.005,gy1+.005,.010,BK,1,nx=6)
    if l==0:
        for k in range(4 if suv else 5):y=gy0+.012+k*(.034 if suv else .027);patch(-.33,.33,y,y+.010,.022,CH,3,nx=6)
        A=np.linspace(0,2*math.pi,13);yc=(gy0+gy1)/2;[m.tube((.075*math.cos(a),yc+.048*math.sin(a),fz(0,yc)+.035),(.075*math.cos(b),yc+.048*math.sin(b),fz(0,yc)+.035),.008,CH,3,0,5) for a,b in zip(A[:-1],A[1:])]
    for s in(-1,1):
        ly0,ly1=gy0-.015,gy1+.02;patch(s*.40,s*.835,ly0,ly1,.006,(.07,.07,.075),1,sk=.05)
        for x,r in((.50,.050),(.635,.046)):
            y=(ly0+ly1)/2+.022;z=fz(x,y);m.tube((s*x,y,z-.02),(s*x,y,z+.016),r*1.18,CH,3,0,12 if l==0 else 6,cap=True);m.ball((s*x,y,z+.016),r*.80,(.96,.97,1.),15,0,8,r*.8)
        patch(s*.725,s*.80,ly0+.035,ly1+.01,.014,AMB,23,nx=2,sk=.02)
        if l==0:
            for k in range(4):
                a,b=.40+.435*k/4,.40+.435*(k+1)/4;ua,ub=k/4,(k+1)/4;g.quad(*[(s*x,y,fz(x,y)+.034) for x,y in((a,ly0+.05*ua),(b,ly0+.05*ub),(b,ly1+.0175*ub),(a,ly1+.0175*ua))],(.10,.5,.5),G)
        patch(s*.56,s*.76,.345,.425,.008,BK,1,nx=2);y=.385;m.ball((s*.66,y,fz(.66,y)+.006),.030,(.97,.96,.90),15,0,8)
    patch(-.50,.50,.315,.415,.008,BK,1,nx=6);patch(-.84,.84,.455,.463,.004,(.25,.25,.26),1,nx=8)
    if l==0:
        for k in range(3):patch(-.48,.48,.33+k*.028,.338+k*.028,.018,(.20,.20,.21),1,nx=6)
        for x in(-.62,-.12):   # wipers
            m.tube((x+.30,BL+.03,cow+.015),(x-.20,BL+.085,cow-.055),.007,BK,1,0,4)
        for s in(-1,1):m.quad((s*.70,shoulder(2.05)+.0,2.05) if 0 else (s*.30,hood+.038,1.95),(s*.306,hood+.038,1.95),(s*.606,BL+.022,1.10),(s*.60,BL+.022,1.10),BK,1) if 0 else None
    # ---- the back: lamps, lid, bumper
    ty=shoulder(-2.0 if not suv else rb)-.16
    for s in(-1,1):
        y0,y1=(ty-.10,ty+.07) if not suv else (.66,.98);x0=.50 if not suv else .66
        patch(s*x0,s*.845,y0,y1,.006,(.05,.05,.05),1,s=-1,nx=3);patch(s*(x0+.02),s*.83,y0+.07 if not suv else y0+.15,y1-.012,.013,RED,23,s=-1,nx=3);patch(s*(x0+.05),s*.80,(y0+y1)/2+.022,(y0+y1)/2+.046,.017,(.95,.03,.03),15,s=-1,nx=3);patch(s*(x0+.02),s*(x0+.15),y0+.012,y0+.055 if not suv else y0+.12,.013,(.92,.92,.90),23,s=-1,nx=2);patch(s*(x0+.16),s*.83,y0+.012,y0+.055 if not suv else y0+.12,.013,AMB,23,s=-1,nx=2)
        if l==0:g.quad(*[(s*x,y,bz(x,y)-.024) for x,y in((x0,y0),(.845,y0),(.845,y1),(x0,y1))],(.08,.5,.5),G)
        patch(s*.55,s*.74,.40,.43,.010,RED,23,s=-1,nx=2)
    patch(-.60,.60,.30,.395,.008,TR,1,s=-1,nx=6);patch(-.84,.84,.50,.507,.004,(.20,.20,.21),1,s=-1,nx=8);patch(-.36,.36,ty-.045 if not suv else .80,ty-.015 if not suv else .83,.012,CH,3,s=-1,nx=5)
    m.tube((-.50,.28,zR+.20),(-.50,.28,zR-.01),.028,(.45,.45,.46),3,0,9)
    if suv:
        for s in(-1,1):m.tube((s*.56,HT+.045,.18),(s*.56,HT+.045,-1.75),.016,CH,3,0,6);[m.box((s*.56,HT+.015,z),(.03,.06,.05),BK,1) for z in(.15,-.8,-1.72)]
    else:m.tube((.0,HT+.02,-.72),(.0,HT+.10,-.90),.006,BK,1,0,4)
    m.a.append(g.arr());return m.arr()
def bus(l=0):
    m=M();g=M();L,W=11.6,1.25;F,R_=L/2,-L/2;ZW=(3.3,-3.2,-4.3);BL,TP=1.46,2.74;WR=.50
    st=[.105,.5][min(l,1)];Z=np.arange(R_,F+1e-6,L/round(L/st))
    prof=[(1.0-.03,.40),(1.0-.005,.55),(1.,.80),(1.,1.10),(1.,1.34),(.99,BL)]
    if l==0:prof=[(float(np.interp(y,[p[1] for p in prof],[p[0] for p in prof])),float(y)) for y in list(np.linspace(.40,1.12,10))+[1.34,BL]]
    def ends(x,y,s):u=abs(x)/W;return (.30*u**4+(.10*ss((y-1.2)/1.9) if s>0 else .04*ss((y-1.2)/1.9)))
    def pt(z,x,y):
        b=ss((z-(F-.6))/.6);zz=z-ends(x,y,1)*b if b>0 else z;b=ss((R_+.6-z)/.6);return(x,y,zz+ends(x,y,-1)*b if b>0 else zz)
    q=M()
    for a,b in zip(Z[:-1],Z[1:]):
        for (x0,y0),(x1,y1) in zip(prof[:-1],prof[1:]):
            if any(((y0+y1)/2-WR)**2+((a+b)/2-w)**2<.60**2 for w in ZW):continue
            for s in(-1,1):q.quad(pt(a,s*x0*W,y0),pt(b,s*x0*W,y0),pt(b,s*x1*W,y1),pt(a,s*x1*W,y1),(1,1,1),3,1)
    NX=10 if l==0 else 4
    for s in(-1,1):
        E_=F if s>0 else R_
        for (x0,y0),(x1,y1) in zip(prof[:-1],prof[1:]):
            for k in range(NX):u,v=2*k/NX-1,2*(k+1)/NX-1;q.quad(*[(x,y,E_-s*ends(x,y,s)) for x,y in((u*x0*W,y0),(v*x0*W,y0),(v*x1*W,y1),(u*x1*W,y1))],(1,1,1),3,1)
    m.a.append(out(smooth(q.arr(),50),lambda z:np.stack([0*z,0*z+.95,np.clip(z,-5.2,5.2)],1)))
    X=np.concatenate([[-1.,-.985,-.93,-.80],np.linspace(-.5,.5,3),[.80,.93,.985,1.]]);Y=[TP,TP+.22,TP+.40,TP+.52,TP+.58,TP+.60,TP+.58,TP+.52,TP+.40,TP+.22,TP];q=M();Zr=np.linspace(R_,F,15 if l==0 else 5)
    q.loft([[pt(z,x*W*.985,y) for x,y in zip(X,Y)] for z in Zr],(1,1,1),3,1,False)
    for s in(-1,1):
        E_=F if s>0 else R_;R=[(x*W*.985,y) for x,y in zip(X,Y)]
        for a,b in zip(R[:-1],R[1:]):q.quad(*[(x,y,E_-s*ends(x,y,s)) for x,y in(a,b,(b[0],TP),(a[0],TP))],(1,1,1),3,1)
    m.a.append(out(smooth(q.arr(),50),lambda z:np.stack([0*z,0*z+2.2,np.clip(z,-5.2,5.2)],1)))
    pane=lambda P,al:g.quad(*P,(al,.5,.5),G) if l==0 else g.quad(*P,(.05,.065,.075),16)
    N=7;zs=np.linspace(R_+.55,F-1.25,N+1)
    for s in(-1,1):
        x0,x1=s*W*.988,s*W*.980
        for k in range(N):pane([(x0,BL,zs[k]),(x0,BL,zs[k+1]),(x1,TP,zs[k+1]),(x1,TP,zs[k])],.46)
        pane([(x0,BL,F-1.25),(x0,BL,F-.42),(x1,TP,F-.52),(x1,TP,F-1.25)],.30)
        for k,z in enumerate(list(zs)+[F-.45]):
            w=.10 if 0<k<=N else .20;pm=M();a=[(x0*1.004,BL-.02,z-w/2),(x0*1.004,BL-.02,z+w/2),(x1*1.004,TP+.02,z+w/2),(x1*1.004,TP+.02,z-w/2)];pm.quad(*a,(1,1,1) if k in(0,N+1) else BK,3 if k in(0,N+1) else 1,1 if k in(0,N+1) else 0);m.a.append(out(pm.arr(),(0,2,z)));m.quad(*[(x*.95,y,zz) for x,y,zz in a],DK,1)
        z=R_+.27;m.quad((x0,BL-.02,R_+.55),(x0,BL-.02,z-.1),(x1,TP+.02,z-.1),(x1,TP+.02,R_+.55),(1,1,1),3,1)
        if l==0:
            for k in range(N):zz=(zs[k]+zs[k+1])/2;m.box((x0*1.003,(BL+TP)/2-.03,zz),(.012,TP-BL-.05,.022),(.55,.56,.58),3);m.box((x0*1.003,BL+.02,zz),(.014,.035,zs[1]-zs[0]-.1),(.55,.56,.58),3)
            for k in range(9):z=F-1.9-k*1.03;(abs(z+3.75)<1.3 or abs(z-3.3)<.7) or m.box((s*W*1.001,.80,z),(.006,.62,.010),(.10,.10,.11),1)
            [m.box((s*W*1.002,.56,(a+b)/2),(.014,.040,b-a),CH,3) for a,b in((R_+.7,-4.98),(-2.52,2.62),(3.98,F-.7))]
        for a,b,c in((1.16,1.27,2),(1.30,1.34,0)):m.quad((s*W*1.0025,a,R_+.7),(s*W*1.0025,a,F-.7),(s*W*1.0025,b,F-.7),(s*W*1.0025,b,R_+.7),(1,1,1) if c else (.95,.80,.24),3,c)
        for w in ZW:
            A=np.linspace(-.1,math.pi+.1,13 if l==0 else 7);[m.quad(*[(s*W*x,WR+r*math.sin(t),w+r*math.cos(t)) for t,r,x in((a,.57,1.006),(b,.57,1.006),(b,.64,1.003),(a,.64,1.003))],BK,1) for a,b in zip(A[:-1],A[1:])];[m.quad(*[(s*x,WR+.585*math.sin(t),w+.585*math.cos(t)) for t,x in((a,.7),(b,.7),(b,W),(a,W))],BK,1) for a,b in zip(A[:-1],A[1:])]
            if l==0:tyre(m,s*1.08,WR,w,WR,.30,8,hub=(.62,.63,.65))
            else:m.tube((s*.9,WR,w),(s*1.235,WR,w),WR,BK,1,0,10,cap=True);m.tube((s*1.235,WR,w),(s*1.24,WR,w),.30,(.6,.61,.63),3,0,8,cap=True)
    m.box((0,.47,0),(2.2,.16,L-1.),BK,1)
    # screens
    fz=lambda x,y:F-ends(x,y,1);bz=lambda x,y:R_+ends(x,y,-1);K=8 if l==0 else 3
    for k in range(K):
        u,v=2*k/K-1,2*(k+1)/K-1;P=lambda f,s,ww,y0,y1,d:[(x*ww,y,f(x*ww,y)+s*d) for x,y in((u,y0),(v,y0),(v,y1),(u,y1))];pane(P(fz,1,1.17,BL-.02,TP+.02,-.01),.14);pane(P(bz,-1,1.0,BL+.20,TP-.08,.006),.5)
        for y0,y1 in((BL-.05,BL+.02),(TP-.03,TP+.06)):m.quad(*P(fz,1,1.205,y0-.02,y1,.022),BK,1)
        m.quad(*P(bz,-1,1.14,BL-.02,BL+.20,0),(1,1,1),3,1);m.quad(*P(bz,-1,1.14,TP-.08,TP+.03,0),(1,1,1),3,1);m.quad(*P(fz,1,1.0,TP+.08,TP+.40,.012),BK,1)
    for s in(-1,1):   # front corner posts
        pm=M();[pm.quad(*[(x,y,fz(x,y)+.004) for x,y in((s*a*W,BL-.03),(s*b*W,BL-.03),(s*b*W*.99,TP+.03),(s*a*W*.99,TP+.03))],(1,1,1),3,1) for a,b in((.935,.965),(.965,.99))];pm.quad((s*W*.99,BL-.03,F-.45),(s*W*.99,BL-.03,fz(W*.99,BL)),(s*W*.98,TP+.03,fz(W*.98,TP)),(s*W*.98,TP+.03,F-.55),(1,1,1),3,1);m.a.append(out(pm.arr(),(0,2,F-1.2)))
    for s in(-1,1):m.quad(*[(x,y,bz(x,y)) for x,y in((s*1.0,BL),(s*1.2,BL),(s*1.2,TP),(s*1.0,TP))],(1,1,1),3,1)
    m.box((0,(BL+TP)/2,F-.02),(.035,TP-BL,.02),BK,1)
    def patch(f,s,x0,x1,y0,y1,d,c,mt=1,sl=0,nx=4):
        for k in range(nx):a,b=x0+(x1-x0)*k/nx,x0+(x1-x0)*(k+1)/nx;pm=M();pm.quad(*[(x,y,f(x,y)+s*d) for x,y in((a,y0),(b,y0),(b,y1),(a,y1))],c,mt,sl);m.a.append(out(pm.arr(),(0,1,0)))
    patch(fz,1,-.52,.52,.86,1.20,.008,BK,1,0,5)
    for k in range(6):patch(fz,1,-.50,.50,.885+k*.052,.905+k*.052,.022,CH,3,0,5)
    patch(fz,1,-1.12,1.12,.40,.66,.05,TR,1,0,10);patch(fz,1,-1.12,1.12,.66,.68,.05,CH,3,0,10)
    for s in(-1,1):
        patch(fz,1,s*.58,s*1.13,.80,1.10,.010,(.06,.06,.065),1,0,5)
        for x,r in((.70,.085),(.92,.075)):m.tube((s*x,.95,fz(x,.95)-.02),(s*x,.95,fz(x,.95)+.03),r*1.15,CH,3,0,14 if l==0 else 7,cap=True);m.ball((s*x,.95,fz(x,.95)+.03),r*.85,(.96,.97,1.),15,0,10 if l==0 else 5,r*.8)
        patch(fz,1,s*1.02,s*1.11,.84,1.06,.022,AMB,23,0,2);m.ball((s*.80,.53,fz(.8,.53)+.055),.055,(.97,.96,.88),15,0,8)
        for y,c in((1.24,RED),(1.06,AMB),(.90,(.94,.94,.92))):m.tube((s*1.0,y,bz(1.,y)+.01),(s*1.0,y,bz(1.,y)-.03),.075,c,15 if c==RED else 23,0,12 if l==0 else 6,cap=True)
        m.tube((s*1.18,2.72,F-.42),(s*1.42,2.62,F-.05),.022,BK,1,0,6);m.tube((s*1.42,2.62,F-.05),(s*1.42,2.45,F-.05),.018,BK,1,0,6);m.box((s*1.42,2.24,F-.05),(.20,.42,.09),BK,1);m.box((s*1.42,2.24,F-.10),(.17,.38,.01),(.72,.78,.82),16)
        if l==0:m.tube((s*.12,BL+.03,F+.012),(s*.62,BL+.50,F-.045),.011,BK,1,0,4)
    patch(bz,-1,-1.1,1.1,.42,.62,.04,TR,1,0,8);patch(bz,-1,-.45,.45,.95,1.25,.010,(.09,.09,.10),1,0,3);[patch(bz,-1,-.43,.43,.97+k*.05,.985+k*.05,.02,(.25,.25,.26),1,0,3) for k in range(6)]
    m.box((0,TP+.66,-1.6),(1.5,.20,2.4),(.90,.90,.90),3)
    if l==0:
        m.box((0,.96,-.1),(2.36,.05,L-1.1),(.24,.24,.25),7);m.box((0,TP+.42,-.1),(2.0,.03,L-1.2),(.80,.79,.75),1);m.box((0,1.28,F-.62),(2.2,.62,.34),(.13,.13,.135),1)
        for z in np.arange(F-2.15,R_+.9,-.86):
            for s in(-1,1):
                for x in(.42,.90):c=((.10,.18,.40),(.42,.08,.10))[int(z*7)%2] if 0 else (.12,.19,.38);m.box((s*x,1.36,z),(.44,.12,.42),c,1);m.box((s*x,1.72,z-.22),(.44,.70,.11),c,1);m.box((s*x,2.00,z-.225),(.36,.16,.125),(.88,.87,.82),1)
            m.tube((-.2,TP+.18,z),(-.2,TP+.18,z-.86),.016,CH,3,0,5)
        __import__('cabin').seat(m,-.62,1.47,F-1.45,.50,(.20,.24,.34),back=.66);A=np.linspace(0,2*math.pi,15);c0=np.array((-.62,1.74,F-.88));U=np.array((1,0,0));V=np.array((0,.6,-.8));[m.tube(c0+.23*(math.cos(a)*U+math.sin(a)*V),c0+.23*(math.cos(b)*U+math.sin(b)*V),.016,BK,1,0,6) for a,b in zip(A[:-1],A[1:])];m.tube(c0,c0+(0,-.25,.16),.03,BK,1,0,6);m.box(c0,(.40,.03,.03),BK,1)
    m.a.append(g.arr());return m.arr()
def meshes(E):
    E.m['car']=[car(0,0),car(0,1)];E.m['suv']=[car(1,0),car(1,1)];E.m['bus']=[bus(0),bus(1)]
    for n in('car','suv','bus'):print(n,[len(a)//3 for a in E.m[n]],E.m[n][0][:,:3].min(0),E.m[n][0][:,:3].max(0));E.d[n]=(24,) if hasattr(E,'d') else None

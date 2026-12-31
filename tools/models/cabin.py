# What one sees from the driver's seat, and the wheels with deep lugs. metres in the place of the jeep's driver: front = +z, left = +x, he sits at x -.40, his wheel at (-.40,1.18,.09)
import math,numpy as np,kit as K
from kit import M,Rm,smooth
from newcar import out
pi=math.pi;BK=(.040,.040,.044);RB=(.028,.028,.031);PAD=(.62,.525,.42);LOW=(.50,.425,.345);TAN=(.62,.53,.42);DK=(.075,.075,.082);LV=(.62,.61,.57);ST=(.60,.61,.63);W1=(1,1,1);TILT=.55;CL=(-.40,1.186,.222)
# centre and half width of the cab at the foot and at the head of the windscreen, its foot (y,z) and its head (y,z), mirrors outside, doors
CFG=dict(jeep=(0,.70,.65,1.075,.47,1.79,.17,1,0),offr=(-.02,.76,.63,1.165,.95,1.88,.32,1,1),mili=(.06,.92,.84,1.165,.73,1.66,.47,1,1),truck=(.16,1.02,.96,1.25,.97,2.04,.83,0,1),bus=(.22,1.17,1.12,1.10,.93,2.06,.88,0,0),sport=(.088,.92,.66,1.335,1.20,1.77,.10,0,1))
def turn(a,ang,p):   # the array turned about x and set down at p
    c,s=math.cos(ang),math.sin(ang);R=np.array([[1,0,0],[0,c,-s],[0,s,c]]);a=a.copy();a[:,:3]=a[:,:3]@R.T+np.array(p);a[:,3:6]=a[:,3:6]@R.T;return a
def disc(m,c,r,col,s=-1,mt=1,n=24):A=np.linspace(0,2*pi,n+1);f=lambda a:(c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]);m.raw([p for a,b in zip(A[:-1],A[1:]) for p in(c,f(a),f(b))],(0,0,s),0,col,mt)
def ring(m,c,r0,r1,z0,z1,col,mt=1,n=28):   # a turned ring whose axis is z
    A=np.linspace(0,2*pi,n+1);q=M();q.loft([[(c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]+z) for a in A] for r,z in((r0,z0),((r0+r1)/2,z1),(r1,z1),(r1*1.02,z0),(r1*1.02,z0+.03))],col,mt,0,False);m.a.append(out(smooth(q.arr(),50),(c[0],c[1],c[2]+.06)))
def knob(m,c,r,d,col=BK,n=18):
    A=np.linspace(0,2*pi,n+1);q=M();q.loft([[(c[0]+k*math.cos(a),c[1]+k*math.sin(a),c[2]-z) for a in A] for k,z in((r*1.05,0),(r,d*.75),(r*.85,d),(.0005,d))],col,1,0,False);m.a.append(out(smooth(q.arr(),50),(c[0],c[1],c[2])));m.box((c[0]+r*.3,c[1]+r*.45,c[2]-d-.001),(r*.12,r*.6,.003),(.85,.85,.80),1,0,Rm(0,0,-.5))
def dialpic():
    from PIL import Image,ImageDraw;import signs
    S=4;w,h=440,180;im=Image.new('RGB',(w*S,h*S),(7,8,10));d=ImageDraw.Draw(im);f=lambda z:signs.font(z*S)
    def dial(cx,n,lab,big,red,t,u):
        cy,R=90,87;d.ellipse([(cx-R)*S,(cy-R)*S,(cx+R)*S,(cy+R)*S],fill=(15,16,19))
        for i in range(n*2+1):
            a=math.radians(-125+250*i/(n*2));sx,sy=math.sin(a),-math.cos(a);b=i%2==0;c=(255,78,52) if i/(n*2)>=red else (236,232,218);d.line([(cx+sx*(R-(17 if b else 11)))*S,(cy+sy*(R-(17 if b else 11)))*S,(cx+sx*(R-4))*S,(cy+sy*(R-4))*S],fill=c,width=int((3.2 if b else 1.7)*S))
            if b and lab(i//2) is not None:d.text(((cx+sx*(R-30))*S,(cy+sy*(R-30))*S),str(lab(i//2)),font=f(big),fill=c,anchor='mm')
        d.text((cx*S,(cy-31)*S),t,font=f(12),fill=(206,202,188),anchor='mm')
        if u:d.text((cx*S,(cy+36)*S),u,font=f(11),fill=(206,202,188),anchor='mm')
    dial(90,8,lambda i:i,22,.74,'x1000 r/min','');dial(270,20,lambda i:i*10 if i%2==0 else None,18,.8,'km/h','4x4')
    d.arc([(90-26)*S,(128-26)*S,(90+26)*S,(128+26)*S],215,325,fill=(236,232,218),width=2*S);d.arc([(90-26)*S,(128-26)*S,(90+26)*S,(128+26)*S],215,240,fill=(255,78,52),width=4*S);d.text((63*S,121*S),'E',font=f(11),fill=(255,110,80),anchor='mm');d.text((117*S,121*S),'F',font=f(11),fill=(236,232,218),anchor='mm')
    x=360;d.rectangle([x*S,0,440*S,46*S],fill=(12,17,14));d.text(((x+7)*S,9*S),'FM',font=f(9),fill=(150,190,150),anchor='lm');d.text(((x+37)*S,25*S),'88.0',font=f(24),fill=(168,226,166),anchor='mm');d.text(((x+75)*S,37*S),'MHz',font=f(8),fill=(150,190,150),anchor='rm')
    for i in range(14):d.line([((x+6+i*5)*S,(41)*S),((x+6+i*5)*S,(44)*S)],fill=(110,150,110),width=S)
    d.rectangle([x*S,50*S,(x+40)*S,90*S],fill=(120,14,14));d.polygon([((x+20)*S,56*S),((x+6)*S,82*S),((x+34)*S,82*S)],outline=(255,235,225),width=int(2.4*S));d.polygon([((x+20)*S,64*S),((x+13)*S,78*S),((x+27)*S,78*S)],outline=(255,235,225),width=int(1.6*S))
    d.rectangle([x*S,94*S,440*S,174*S],fill=(22,27,38));cx,cy=x+40,134;d.ellipse([(cx-36)*S,(cy-36)*S,(cx+36)*S,(cy+36)*S],outline=(58,82,116),width=2*S);d.ellipse([(cx-26)*S,(cy-26)*S,(cx+26)*S,(cy+26)*S],outline=(58,82,116),width=2*S);d.pieslice([(cx-12)*S,(cy-15)*S,(cx+12)*S,(cy+9)*S],180,360,fill=(150,176,206))
    for k in range(3):d.line([((cx-15+k*2)*S,(cy+2+k*5)*S),((cx+15-k*2)*S,(cy+2+k*5)*S)],fill=(150,176,206),width=2*S)
    return im.resize((w,h),Image.LANCZOS)
def parts():   # the places of the pieces inside the picture
    u0,v0,u1,v1=K.SG['@dial'];px=lambda a,b,c,d:(u0+(u1-u0)*(a-2)/436,v0+(v1-v0)*(b-2)/176,u0+(u1-u0)*(c-2)/436,v0+(v1-v0)*(d-2)/176)
    K.SG['@dt']=px(3,3,177,177);K.SG['@ds']=px(183,3,357,177);K.SG['@rad']=px(361,3,438,45);K.SG['@haz']=px(361,51,399,89);K.SG['@hub']=px(362,96,438,172)
def swheel():   # leather rim with stitches, two flat arms with holes, a broad pad; about its own centre as the old one
    import jeep;n=jeep.N(jeep.SWN);u=np.array([1.,0,0]);v=jeep.N(np.cross(n,u));e=lambda a:math.cos(a)*u+math.sin(a)*v;R,T=jeep.SWR,jeep.SWT+.0015;m=M();q=M();A=np.linspace(0,2*pi,61);B=np.linspace(0,2*pi,13)
    q.loft([[R*e(a)+T*(math.cos(b)*e(a)+math.sin(b)*n) for b in B] for a in A],(.060,.058,.060),23,0,False);m.a.append(smooth(q.arr(),70))
    for k in range(64):
        a=k*2*pi/64;p=R*e(a)-e(a)*T*.72+n*T*.74;t=-math.sin(a)*u+math.cos(a)*v;m.raw([p-t*.0045-e(a)*.0009,p+t*.0045-e(a)*.0009,p+t*.0045+e(a)*.0009,p-t*.0045-e(a)*.0009,p+t*.0045+e(a)*.0009,p-t*.0045+e(a)*.0009],n,0,(.46,.42,.36),1)
    P=lambda r,h,z:r*u+h*v+z*n
    for s in(-1,1):   # arms: broad at the pad, narrow at the rim, bent back a little
        up=1 if (v[1]>0) else -1;S=[(.040,.034,-.030,-.016),(.090,.026,-.024,-.012),(.135,.018,-.024,-.006),(R-.006,.010,-.026,-.001)];q=M()
        q.loft([[P(s*r,up*a,z+.0035),P(s*r,up*b,z+.0035),P(s*r,up*b,z-.0035),P(s*r,up*a,z-.0035),P(s*r,up*a,z+.0035)] for r,a,b,z in S],(.60,.54,.46),3,0,False);m.a.append(q.arr())
        for r in(.083,.118):
            C=np.linspace(0,2*pi,17);h=up*.000;f=lambda a,k,z:P(s*r+k*math.cos(a),h+k*math.sin(a),z);[m.raw([f(0,0,-.0095),f(a,.0085,-.0095),f(b,.0085,-.0095)],n,0,(.015,.016,.02),1) for a,b in zip(C[:-1],C[1:])]
            qq=M();qq.loft([[f(a,k,z) for a in C] for k,z in((.0085,-.0085),(.0105,-.0065),(.0125,-.0095))],(.10,.15,.23),1,0,False);m.a.append(smooth(qq.arr(),50))
    C=np.linspace(0,2*pi,33);q=M();q.loft([[r*e(a)+n*z for a in C] for r,z in((.050,-.040),(.060,-.030),(.062,-.010),(.056,.002),(.040,.006),(.001,.007))],(.085,.10,.135),1,0,False);m.a.append(smooth(q.arr(),50))
    a0,b0,a1,b1=K.SG['@hub'];h=.036;c=[-h*u-h*v*up*-1,0,0,0];X=[(-1,-1),(1,-1),(1,1),(-1,1)]   # the mark on the pad: seen from the driver, x runs to his left
    U={(-1,-1):(a1,b1),(1,-1):(a0,b1),(1,1):(a0,b0),(-1,1):(a1,b0)};V=[P(i*h,up*j*h,.0078) for i,j in X];I=[0,1,2,0,2,3];m.raw([V[i] for i in I],n,[U[X[i]] for i in I],(1.1,1.1,1.1),38);return m.arr()
def cabin(k):
    pad_,low_=((.115,.112,.115),(.10,.098,.10)) if k=='sport' else (PAD,LOW)
    xc,hb,ht,yw,zw,yt,zt,mir,door=CFG[k];m=M();z0=.275;yd=1.190;x0,x1=xc-hb+.02,xc+hb-.02;par=lambda y:y
    # the padded top, in one piece from side to side, with seams and slots for the warm air
    q=M();X=np.linspace(x0,x1,13);pr=[(z0+.03,yd-.075),(z0-.012,yd-.050),(z0-.018,yd-.022),(z0+.006,yd-.004),(z0+.07,yd+.004),(z0+.14,yd+.003),(zw-.05,yw+.012),(zw+.0,yw-.02)]
    q.loft([[(x,y,z) for z,y in pr] for x in X],pad_,1,0,False);m.a.append(out(smooth(q.arr(),58),(0,yd-.22,z0+.16)))
    up=lambda z:float(np.interp(z,[p[0] for p in pr[3:]],[p[1] for p in pr[3:]]))+.0022
    for x in(xc-.02,xc+hb*.5):[m.quad((x-.002,up(a),a),(x+.002,up(a),a),(x+.002,up(b),b),(x-.002,up(b),b),(.05,.045,.04),1) for a,b in zip(np.linspace(z0+.01,zw-.05,5)[:-1],np.linspace(z0+.01,zw-.05,5)[1:])]
    zs=z0+(zw-z0)*.52;[m.quad((a,up(zs),zs),(b,up(zs),zs),(b,up(zs+.004),zs+.004),(a,up(zs+.004),zs+.004),(.06,.055,.05),1) for a,b in zip(X[:-1],X[1:])]
    n=15
    for i in range(n):
        x=x0+.10+(x1-x0-.55)*i/(n-1)+.35*0;w=.030;a,b=zw-.115,zw-.070;m.quad((x,up(a),a),(x+w,up(a),a),(x+w+.010,up(b),b),(x+.010,up(b),b),(.035,.033,.03),1)
        m.quad((x-.004,up(a)-.0008,a-.005),(x+w+.004,up(a)-.0008,a-.005),(x+w+.014,up(b)-.0008,b+.005),(x+.006,up(b)-.0008,b+.005),(.42,.375,.32),1)
    # a painted band, then the lower panel with the glove box
    m.box((xc,yd-.092,z0+.045),(2*hb-.05,.052,.05),W1,3,1);m.box((xc,yd-.225,z0+.055),(2*hb-.05,.215,.05),low_,1);m.box((xc,yd-.121,z0+.022),(2*hb-.06,.012,.02),BK,1);m.box((xc,yd-.42,z0+.20),(2*hb-.06,.30,.05),BK,1)
    gx=(max(.20,xc+.05)+x1)/2+.02;gw=min(.44,x1-.26);m.box((gx,yd-.215,z0+.026),(gw,.150,.012),(.44,.375,.305),1);[m.box((gx+sx*gw/2,yd-.215,z0+.020),(.004,.150,.012),BK,1) for sx in(-1,1)];[m.box((gx,yd-.215+sy*.075,z0+.020),(gw,.004,.012),BK,1) for sy in(-1,1)];m.box((gx,yd-.165,z0+.010),(.085,.020,.020),(.12,.115,.11),1)
    # the round vents
    def vent(x,y,r=.050):
        c=(x,y,z0-.040);A=np.linspace(0,2*pi,25);q=M();q.loft([[(x+k*math.cos(a),y+k*math.sin(a),z) for a in A] for k,z in((r*1.00,z0+.035),(r*1.10,z0-.018),(r*1.12,z0-.040),(r*1.04,z0-.046),(r*.93,z0-.040),(r*.90,z0-.005))],DK,1,0,False);m.a.append(smooth(q.arr(),45));disc(m,(x,y,z0-.006),r*.92,(.012,.012,.014))
        for i in range(8):h=-r*.78+i*r*1.56/7;w=math.sqrt(max(0,(r*.90)**2-h*h));m.box((x,y+h,z0-.028),(2*w,.0045,.016),LV,1,0,Rm(0,-.55))
        m.box((x+.004,y-r*.12,z0-.045),(.009,r*1.45,.010),RB,1)
    vy=yd-.083;CX=.035 if k!='truck' and k!='bus' else .05
    for x in(x1-.075,CX+.075,CX-.050,x0+.065):vent(x,vy)
    # the bar to hold on to, before the passenger
    ba,bb=CX+.185,min(x1-.16,CX+.62);yb=vy-.030;q=M();q.tube((ba,yb,z0-.075),(bb,yb,z0-.075),.0125,(.13,.125,.12),1,0,10,cap=True);m.a.append(q.arr());[(m.tube((x,yb,z0-.078),(x,yb+.010,z0+.03),.0135,DK,1,0,10),m.ball((x,yb,z0-.075),.019,DK,1,0,9)) for x in(ba+.02,bb-.02)]
    # hazard switch
    hx=CX-.148;m.box((hx,vy-.012,z0-.012),(.050,.074,.060),(.095,.09,.088),1);m.box((hx,vy+.027,z0-.012),(.044,.010,.052),(.16,.15,.14),1);K.sign(m,'@haz',(hx,vy-.018,z0-.0435),.038,.044,pi,mat=38)
    # the middle: a box with the wireless, buttons, two levers
    cx=CX+.012;yt_,yb_=yd-.150,yd-.335;F=z0-.100;q=M();q.loft([[(x,yt_+.012,z0+.05),(x,yt_,z0-.03),(x,yt_-.012,F+.006),(x,yt_-.030,F-.004),(x,yb_+.02,F+.012),(x,yb_,F+.03),(x,yb_-.01,z0+.05)] for x in(cx-.145,cx-.138,cx+.138,cx+.145)],(.56,.48,.385),1,0,False);m.a.append(out(q.arr(),(cx,yt_-.09,z0+.02)))
    for s in(-1,1):m.raw([(cx+s*.145,yt_+.012,z0+.05),(cx+s*.145,yt_-.012,F+.006),(cx+s*.145,yb_,F+.03),(cx+s*.145,yt_+.012,z0+.05),(cx+s*.145,yb_,F+.03),(cx+s*.145,yb_-.01,z0+.05)],(s,0,0),0,low_,1)
    r=M();r.box((0,0,0),(.264,.106,.02),RB,1);r.box((0,.012,-.0105),(.150,.062,.004),(.02,.02,.022),1);K.sign(r,'@rad',(0,.012,-.0135),.142,.056,pi,mat=38)
    for s in(-1,1):knob(r,(s*.105,.004,-.010),.0185,.026);r.box((s*.105,-.030,-.0105),(.026,.004,.002),(.55,.54,.50),1)
    for i in range(6):r.box((-.0675+i*.027,-.036,-.012),(.0225,.013,.012),(.14,.14,.145),1);r.box((-.0675+i*.027,-.0325,-.0185),(.020,.004,.002),(.30,.30,.30),1)
    m.a.append(turn(r.arr(),.09,(cx,yt_-.088,F-.002)))
    for x in(cx-.075,cx,cx+.075):m.tube((x,yb_-.012,F+.05),(x,yb_-.016,F-.012),.008,ST,3,0,8);m.box((x,yb_-.017,F-.020),(.038,.016,.024),BK,1)
    # instruments: hood, panel, two dials in rings
    c=M();c.box((0,-.008,.030),(.350,.176,.030),RB,1);A=np.linspace(0,1,19);wv,hh=.190,.094
    def edge(t,o=0.):   # flat arch
        x=(1-2*t)*(wv+o);s=min(1,(1-abs(1-2*t))/.16);return(x,-.050+(hh+o+.050)*(1-(1-s)**2)**.5)
    q=M();q.loft([[(*edge(t,o),z) for t in A] for o,z in((-.010,.030),(-.010,-.004),(-.002,-.016),(.010,-.008),(.014,.030),(.014,.12))],pad_,1,0,False);h=smooth(q.arr(),60);m2=np.array(h);m2[(m2[:,2]<.03)&(np.hypot(m2[:,0]/.18,m2[:,1]/.084)<1.05),8:11]=BK;c.a.append(m2);q=M();q.loft([[(*edge(t,-.012),z) for t in A] for z in(.028,-.006)],BK,1,0,False);b=smooth(q.arr(),60);b[:,3:6]*=np.where(((b[:,3:6]*(b[:,:3]-(0,-.01,0)))[:,:2].sum(1)>0)[:,None],-1,1);c.a.append(b)
    for x,g in((.078,'@dt'),(-.078,'@ds')):
        K.sign(c,g,(x,0,.0125),.140,.140,pi,mat=38);ring(c,(x,0,0),.0665,.0735,.012,-.012,(.11,.115,.125),3);ring(c,(x,0,0),.0735,.0775,.013,-.004,(.030,.030,.034),1)
        for a in(.8,2.35,3.95,5.5):disc(c,(x+.0885*math.cos(a)*1.0,.0885*math.sin(a),.0145),.0035,(.35,.35,.36),-1,3,8) if abs(.0885*math.sin(a))<.075 else None
    C_=turn(c.arr(),TILT,CL);w=C_[:,11]==38;C_[w,8:11]=1.4;m.a.append(C_);m.box((CL[0],yd-.050,z0-.022),(.34,.11,.07),(.055,.055,.06),1)
    # column, stalks, gear lever, tunnel
    m.tube((-.40,1.16,.13),(-.40,1.02,.36),.034,DK,1,0,14);m.tube((-.40,1.150,.145),(-.40,1.095,.23),.046,(.06,.06,.065),1,0,14,cap=True);[(m.tube((-.40,1.140,.165),(-.40+s*.155,1.165,.150),.0055,BK,1,0,7),m.tube((-.40+s*.125,1.160,.153),(-.40+s*.165,1.167,.149),.0085,BK,1,0,8,cap=True)) for s in(-1,1)]
    m.tube((-.045,.56,.06),(-.035,.86,-.045),.010,(.22,.22,.23),3,0,8);A=np.linspace(0,2*pi,17);q=M();q.loft([[(-.045+k*math.cos(a),y,.05+k*math.sin(a)) for a in A] for k,y in((.075,.560),(.060,.60),(.050,.625),(.030,.70),(.013,.74))],(.05,.048,.046),1,0,False);m.a.append(smooth(q.arr(),50));q=M();q.ball((-.034,.885,-.052),.032,(.05,.05,.052),1,0,14);m.a.append(smooth(q.arr(),80))
    t=M();disc(t,(0,0,0),.022,(.10,.10,.105),1,1,18);ring(t,(0,0,0),.021,.0235,0,.0015,(.70,.69,.64),1,18);[t.box((x,0,.001),(.0016,.022,.001),(.85,.84,.78),1) for x in(-.009,0,.009)];t.box((0,0,.001),(.018,.0016,.001),(.85,.84,.78),1);m.a.append(turn(t.arr(),-1.89,(-.034,.909,-.0615)))
    q=M();q.loft([[(-.045+x,y,z) for x,y in((-.17,.50),(-.15,.545),(-.10,.565),(.10,.565),(.15,.545),(.17,.50))] for z in(-.75,z0+.2)],TAN,1,0,False);m.a.append(out(smooth(q.arr(),40),(-.045,.45,0)))
    # posts, head rail, inner mirror, sun flaps
    for s in(-1,1):
        a,b=np.array((xc+s*hb,yw-.10,zw-.005)),np.array((xc+s*ht,yt,zt));q=M();q.loft([[p+(s*.018,0,.028),p+(-s*.036,0,.016),p+(-s*.044,0,-.030),p+(s*.0,0,-.050),p+(s*.022,0,-.020),p+(s*.018,0,.028)] for p in(a,(a+b)/2,b)],BK,1,0,False);m.a.append(q.arr());m.tube(a+(-s*.052,0,.004),b+(-s*.052,0,.004),.0065,(.13,.13,.14),1,0,6)
        m.box((xc+s*ht*.52,yt-.030,zt-.085),(ht*.72,.018,.15),(.20,.18,.16),1,0,Rm(0,-.35))
    m.box((xc,yt-.006,zt-.02),(2*ht,.055,.085),BK,1);m.box((xc,yw+.006,zw-.004),(2*hb-.04,.026,.030),RB,1);m.tube((xc+.06,yt-.03,zt-.04),(xc+.06,yt-.075,zt-.085),.006,BK,1,0,6)
    r=M();r.box((0,0,.0),(.235,.074,.026),BK,1);r.box((0,.001,-.0145),(.215,.056,.003),(.62,.68,.72),16);m.a.append(turn(r.arr(),.10,(xc+.06,yt-.105,zt-.10)))
    if door:
        for s in(-1,1):
            X_=xc+s*(hb-.012);m.box((X_,.88,-.20),(.030,.42,1.10),(.085,.085,.095),1);m.box((X_-s*.020,.80,-.20),(.022,.20,1.00),TAN,1);m.box((X_-s*.045,.935,-.24),(.060,.034,.42),(.22,.20,.18),1);m.box((X_,1.105,-.18),(.036,.020,1.12),W1,3,1);m.tube((X_-s*.03,.985,.10),(X_-s*.075,.985,.10),.010,ST,3,0,8);m.tube((X_-s*.07,.985,.10),(X_-s*.07,.930,.02),.007,ST,3,0,6);m.ball((X_-s*.085,.930,.02),.014,BK,1,0,8)
    # wipers: long arms with a comb of clips, lying at the foot of the glass
    dz,dy=zt-zw,yt-yw;g=lambda x,h:(x,yw+.018+h,zw+.030+dz/dy*h)
    for a,b in((xc-.10,xc-hb*.86),(xc+hb*.80,xc+.14)):
        p,q_=np.array(g(a,.050)),np.array(g(b,.004));m.tube(p,q_,.0055,RB,1,0,6);d=q_-p;c=p+d*.55;m.ball(c+(0,.006,0),.013,RB,1,0,8);m.tube(c+(0,.006,0),g(c[0]-.10,-.012),.0065,RB,1,0,6)
        for i in range(13):t=.03+.42*i/12;e=p+d*t;m.box((e[0],e[1]-.008,e[2]+.004),(.020,.0055,.010),(.16,.12,.10),1)
    if mir:
        X_,Z_=(1.06,.45) if k=='jeep' else (xc+hb+.20,zw-.34)
        for s in(-1,1):
            c=np.array(((s*X_ if k=='jeep' else xc+s*(hb+.20)),1.205,Z_));q=M();q.loft([[(c[0]+sx*.5*w,c[1]+sy*.5*h,c[2]+z) for sx,sy in((-1,-1),(1,-1),(1,.86),(.8,1),(-.8,1),(-1,.86),(-1,-1))] for w,h,z in((.01,.01,.075),(.13,.20,.070),(.185,.275,.030),(.190,.280,-.018),(.170,.258,-.022))],(.085,.085,.095),1,0,False);m.a.append(out(q.arr(),c));m.box(tuple(c+(0,0,-.020)),(.158,.236,.006),(.60,.67,.70),16);m.tube(tuple(c+(-s*.02,-.115,.01)),(xc+s*(hb-.03),1.055,Z_+.03),.017,DK,1,0,9)
    a=m.arr();return a
# ---------------------------------------------------------------- wheels: turning about x, the same from both sides
def offroad(r,w,rim=(.50,.52,.54),lugs=20,holes=8):
    m=M();T=(.048,.048,.051);T2=(.036,.036,.039);q=M();n=30;A=np.linspace(0,2*pi,n+1);f=lambda a,R,x:(x,R*math.sin(a),R*math.cos(a));rr=r*.60
    pr=[(rr,-w*.36),(rr*1.04,-w*.46),(r*.72,-w*.525),(r*.83,-w*.52),(r*.915,-w*.485),(r*.945,-w*.40),(r*.945,w*.40),(r*.915,w*.485),(r*.83,w*.52),(r*.72,w*.525),(rr*1.04,w*.46),(rr,w*.36)]
    q.loft([[f(a,R,x) for a in A] for R,x in pr],T,1,0,False);b=smooth(q.arr(),50);m.a.append(out(b,lambda z:np.zeros((len(z),3))) if 0 else out2(b,r*.80))
    for s in(-1,1):   # raised rings on the walls
        for R in(r*.70,r*.80):q=M();q.loft([[f(a,R+d,s*(w*.525+h)) for a in A] for d,h in((-.007,-.004),(-.003,.0045),(.003,.0045),(.007,-.004))],T2,1,0,False);m.a.append(out2(smooth(q.arr(),50),r*.75))
    def lug(a,x0,x1,h,l,sk=0.,c=T2,y0=.93):   # a block of rubber standing on the tread
        c0,s0=math.cos(a),math.sin(a);X=(x0+x1)/2;P=[]
        for R,k in((r*y0,1.),(r+h,.86)):
            for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1)):x=X+sx*(x1-x0)/2*k;t=sz*l/2*k+sk*(x-X);P.append((x,R*s0+t*c0,R*c0-t*s0))
        c_=np.mean(P,0);q=M();[q.quad(*[P[i] for i in I],c,1) for I in((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))];m.a.append(out(q.arr(),c_))
    d=2*pi/lugs;L=r*d
    for k in range(lugs):
        a=k*d
        for s in(-1,1):
            lug(a+(d/2 if s>0 else 0),*sorted((s*w*.24,s*w*.535)),.0,L*.60,s*.10,T2,.90);lug(a+(d/2 if s>0 else 0),*sorted((s*w*.475,s*w*.560)),-r*.060,L*.50,0,T2,.80)
            lug(a+(0 if s>0 else d/2)+d*.1,*sorted((s*w*.015,s*w*.215)),.002,L*.56,s*.45)
    for s in(-1,1):   # pressed steel rim with round holes, nuts, cap
        q=M();q.loft([[f(a,R,s*x) for a in A] for R,x in((rr*1.05,w*.455),(rr*.985,w*.470),(rr*.93,w*.40),(rr*.88,w*.26),(rr*.80,w*.225),(rr*.60,w*.300),(rr*.48,w*.330),(rr*.40,w*.300),(rr*.355,w*.335),(rr*.32,w*.42),(rr*.18,w*.445),(.0008,w*.45))],rim,3,0,False);m.a.append(out2(smooth(q.arr(),42),0,s))
        for k in range(holes):a=(k+.5)*2*pi/holes;c=np.array(f(a,rr*.72,s*(w*.262)));m.tube(c-(s*.004,0,0),c+(s*.004,0,0),rr*.098,(.02,.02,.022),1,0,12,cap=True)
        for k in range(6):a=k*pi/3;c=np.array(f(a,rr*.50,s*w*.325));m.tube(c,c+(s*.016,0,0),rr*.045,(.30,.30,.31),3,0,6,cap=True)
        for k in range(12):a=k*pi/6;c=np.array(f(a,rr*.915,s*w*.385));m.tube(c-(s*.002,0,0),c+(s*.006,0,0),rr*.024,(.34,.34,.35),3,0,6,cap=True)
        c=np.array((s*w*.45,0,0));m.tube(c-(s*.01,0,0),c+(s*.010,0,0),rr*.11,(.16,.16,.17),3,0,12,cap=True)
    return m.arr()
def out2(a,R,s=0):   # normals away from the core of the tyre (or outward along x for a rim)
    a=a.copy()
    if s:f=a[:,3]*s<0;ang=np.hypot(a[:,4],a[:,5])>.93;f=f&~ang;a[f,3:6]*=-1;return a
    P=a[:,:3];r=np.hypot(P[:,1],P[:,2]);c=np.stack([0*r,P[:,1]/np.maximum(r,1e-6)*R,P[:,2]/np.maximum(r,1e-6)*R],1);f=((P-c)*a[:,3:6]).sum(1)<0;a[f,3:6]*=-1;return a
def seat(m,x,y,z,w=.50,col=(.46,.385,.31),head=True,back=.60):   # padded chair with bolsters, stitched flutes and a head rest; y = top of the cushion, z = its middle
    from kit import smooth
    E_=(.20,.18,.165);h=w/2
    def pad(P,n=9,b=.030,c=col):   # P: outline (y,z) front to back; bolsters rise at both sides
        q=M();L=[]
        for i in range(n):
            u=-1+2*i/(n-1);k=max(0,(abs(u)-.55)/.45);L.append([(x+u*h,yy+(b*math.sin(min(1,k*1.4)*pi*.75) if t==0 else 0)-(.03*k**4 if t==0 else 0),zz+(b*math.sin(min(1,k*1.4)*pi*.75)*1.3 if t==1 else 0)-(.03*k**4 if t==1 else 0)) for yy,zz,t in P])
        q.loft(L,c,1,0,False);o=(x,sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P));a=out(smooth(q.arr(),50),o);m.a.append(a)
        for s in(0,-1):R=L[s];S=[(sum(p[0] for p in R)/len(R),sum(p[1] for p in R)/len(R),sum(p[2] for p in R)/len(R))];m.raw([v for a_,b_ in zip(R,R[1:]+R[:1]) for v in(S[0],a_,b_)],(-1 if s==0 else 1,0,0),0,E_,1)
    pad([(y-.13,z+.25,2),(y-.05,z+.285,2),(y-.005,z+.24,0),(y-.012,z+.05,0),(y-.022,z-.18,0),(y-.13,z-.20,2),(y-.13,z+.25,2)])
    T=lambda v,d:(y-.04+v,z-.17-v*.22+d)   # the back leans
    pad([(*T(0,.05),2),(*T(.12,.065),1),(*T(back*.5,.055),1),(*T(back*.92,.045),1),(*T(back,.0),2),(*T(back*.95,-.05),2),(*T(.05,-.06),2),(*T(0,.05),2)],b=.035)
    for i in(-2,-1,0,1,2):   # flutes
        u=x+i*w*.11;q=.0025
        m.quad((u-q,y+.001,z+.20),(u+q,y+.001,z+.20),(u+q,y-.011,z-.14),(u-q,y-.011,z-.14),E_,1);a,b=T(.13,.0725),T(back*.86,.053);m.quad((u-q,*a),(u+q,*a),(u+q,*b),(u-q,*b),E_,1)
    if head:
        [m.tube((x+s*.06,*T(back-.02,0)),(x+s*.06,*T(back+.07,0)),.007,(.6,.6,.62),3,0,6) for s in(-1,1)];q=M();cy,cz=T(back+.125,.005);A=np.linspace(0,2*pi,13)
        q.loft([[(x+u*w*.30*1.0,cy+.075*k*math.sin(a),cz+.045*k*math.cos(a)) for a in A] for u,k in((-1,.55),(-.88,.92),(0,1),(.88,.92),(1,.55))],col,1,0,False);m.a.append(out(smooth(q.arr(),50),(x,cy,cz)));[m.raw([v for a,b in zip(A[:-1],A[1:]) for v in((x+s*w*.30,cy,cz),(x+s*w*.30,cy+.041*math.sin(a),cz+.025*math.cos(a)),(x+s*w*.30,cy+.041*math.sin(b),cz+.025*math.cos(b)))],(s,0,0),0,col,1) for s in(-1,1)]

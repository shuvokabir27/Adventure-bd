# the bicycle in parts, so wheels, cranks and handlebar can turn. metres, front = +z, x = left
import sys,math,numpy as np;sys.path[:0]=['/home/claude/k/src']
from kit import M,Rm
P=lambda *a:np.array(a,float);BLK=(.07,.07,.075);CHR=(.80,.81,.83);LTH=(.30,.17,.10)
def arc(m,c,r,a0,a1,n,w,col,mat=3,x=0,th=.012):   # curved strip (mudguard), angles in the wheel's plane
    for k in range(n):
        a,b=a0+(a1-a0)*k/n,a0+(a1-a0)*(k+1)/n;p=lambda t,q,rr:P(q,c[0]+rr*math.sin(t),c[1]+rr*math.cos(t))
        m.quad(p(a,x-w,r),p(a,x+w,r),p(b,x+w,r),p(b,x-w,r),col,mat,1)
        for s in(-1,1):m.quad(p(a,x+s*w,r),p(b,x+s*w,r),p(b,x+s*w*1.05,r-.018),p(a,x+s*w*1.05,r-.018),col,mat,1)
def wheel():
    m=M();n=26;R=.305
    for k in range(n):
        a,b=k/n*2*math.pi,(k+1)/n*2*math.pi;q=lambda t,r:P(0,r*math.sin(t),r*math.cos(t));m.tube(q(a,R),q(b,R),.0215,BLK,1,0,8);m.tube(q(a,R-.026),q(b,R-.026),.011,CHR,3,0,6)
    for k in range(18):a=k/18*2*math.pi;s=(-1)**k;m.tube((s*.022,.018*math.sin(a+.5),.018*math.cos(a+.5)),(0,(R-.03)*math.sin(a),(R-.03)*math.cos(a)),.0014,CHR,3,0,3)
    m.tube((-.045,0,0),(.045,0,0),.016,CHR,3,0,10,cap=True);m.tube((-.026,0,0),(-.018,0,0),.030,CHR,3,0,12,cap=True);return m
RA,FA,BB,SC,ST,HT,HB=P(0,.327,-.525),P(0,.327,.565),P(0,.285,-.05),P(0,.60,-.165),P(0,.745,-.215),P(0,.90,.335),P(0,.66,.415)
def frame():
    m=M();t=lambda a,b,r,c=(1,1,1),s=1,mt=3:m.tube(a,b,r,c,mt,s,10)
    t(BB,ST,.0165);t(BB,HB+P(0,.03,-.012),.0185);t(HB,HT,.021);t(SC+P(0,.10,-.03),HT-P(0,.055,-.012),.0150)
    for s in(-1,1):t(BB+P(s*.02,0,0),RA+P(s*.055,0,0),.0085);t(ST-P(0,.03,-.01)+P(s*.012,0,0),RA+P(s*.055,0,0),.0080);t(RA+P(s*.055,.01,0),P(s*.055,.715,-.60),.0045,CHR,0)
    m.tube(BB-P(.04,0,0),BB+P(.04,0,0),.024,CHR,3,0,12,cap=True)
    for x in(-.055,-.02,.02,.055):m.tube((x,.72,-.76),(x,.72,-.30),.0045,CHR,3,0,5)   # carrier
    for z in(-.76,-.60,-.45,-.30):m.tube((-.058,.72,z),(.058,.72,z),.0045,CHR,3,0,5)
    arc(m,(RA[1],RA[2]),.352,math.radians(48),math.radians(196),16,.030,(1,1,1));m.box((0,.60,-.80),(.06,.05,.015),(.85,.06,.05),23)
    # chain guard on the right
    a,b=BB+P(-.056,0,0),RA+P(-.056,0,0);m.quad(a+P(0,.075,.09),a+P(0,-.055,.09),b+P(0,-.035,-.03),b+P(0,.035,-.03),(1,1,1),3,1);m.quad(a+P(0,.075,.09),b+P(0,.035,-.03),b+P(.018,.035,-.03),a+P(.018,.075,.09),(1,1,1),3,1);m.quad(a+P(-.002,.030,.08),a+P(-.002,.008,.08),b+P(-.002,.004,0),b+P(-.002,.014,0),(.96,.90,.75),3)
    m.tube((.045,.292,-.235),(.075,.300,-.250),.009,CHR,3,0,8);m.tube((.075,.300,-.250),(.082,.312,-.505),.0065,CHR,3,0,8);m.tube((.082,.312,-.505),(.082,.298,-.535),.009,BLK,1,0,8,cap=True);return m   # last: the stand, folded back along the frame
def seat():   # origin: top of the saddle; the post below reaches into the frame
    m=M();S=[]
    for z,w,h,y in((-.135,.03,.02,-.005),(-.125,.085,.045,.004),(-.08,.105,.06,.006),(-.02,.085,.055,.0),(.05,.040,.045,-.004),(.11,.022,.035,-.004),(.14,.008,.02,-.012)):S.append([(w*math.cos(a),y+(h*.35 if math.sin(a)>0 else h)*math.sin(a)-.012,z) for a in np.linspace(0,2*math.pi,13)[:-1]])
    m.loft(S,LTH,23,0);m.tube((0,-.05,.02),(0,-.30,.075),.0125,CHR,3,0,8)
    for s in(-1,1):m.tube((s*.05,-.035,-.09),(s*.05,-.075,-.09),.016,CHR,3,0,8)
    return m
def fork():   # everything that turns with the bars, in bike coordinates less the pivot (0,0,.40)
    m=M();o=P(0,0,.40);t=lambda a,b,r,c=(1,1,1),s=1,mt=3,n=10:m.tube(a-o,b-o,r,c,mt,s,n)
    cr=HB+P(0,-.035,.012);t(cr-P(.055,0,0),cr+P(.055,0,0),.016)
    for s in(-1,1):t(cr+P(s*.052,0,0),P(s*.052,.44,.492),.0125);t(P(s*.052,.44,.492),FA+P(s*.050,0,0),.0085);t(FA+P(s*.05,0,0),P(s*.034,.60,.60),.003,CHR,0,3,5)
    t(HT,P(0,1.035,.292),.0125,CHR,0);t(P(0,1.035,.292),P(0,1.035,.345),.013,CHR,0)
    for s in(-1,1):
        L=[P(0,1.035,.345),P(s*.09,1.048,.362),P(s*.165,1.055,.335),P(s*.222,1.050,.274)];g0,g1=P(s*.225,1.050,.271),P(s*.322,1.038,.178)
        for a,b in zip(L,L[1:]):t(a,b,.0112,CHR,0)
        t(L[-1],g1,.0112,CHR,0);t(g0,g1,.0165,LTH,0,1);t(P(s*.150,1.050,.352),P(s*.255,1.012,.305),.0045,CHR,0,3,5)
    m.ball(P(-.11,1.075,.35)-o,.026,CHR,3,0,10)
    m.a.append((lambda q:(arc(q,(FA[1],FA[2]),.352,math.radians(28),math.radians(150),12,.030,(1,1,1)),q)[1])(M()).arr()-np.array([0,0,.40]+[0]*11,'f4'))
    b0,b1,z0,z1=.80,1.0,.425,.65   # cane basket
    for k in range(5):
        u=k/4;y=b0+(b1-b0)*u;w=.115+.035*u;d=.03*u;q=[P(-w,y,z0),P(w,y,z0),P(w,y,z1+d),P(-w,y,z1+d)]
        for i in range(4):t(q[i],q[(i+1)%4],.0045 if 0<k<4 else .008,(.74,.54,.32),0,5,5)
    for i in range(24):
        a=i/24*2*math.pi;c,s=math.cos(a),math.sin(a);k=1/max(abs(c),abs(s));t(P(.115*c*k,b0,(z0+z1)/2+(z1-z0)/2*s*k),P(.15*c*k,b1,(z0+z1+.03)/2+(z1-z0+.03)/2*s*k),.0035,(.74,.54,.32),0,5,4)
    m.quad(P(-.115,b0,z1)-o,P(.115,b0,z1)-o,P(.115,b0,z0)-o,P(-.115,b0,z0)-o,(.62,.44,.26),5);m.ball(P(0,.765,.56)-o,.038,(.95,.95,.90),15,0,10);return m
def crank():
    m=M();n=20
    for k in range(n):a,b=k/n*2*math.pi,(k+1)/n*2*math.pi;m.tube((-.045,.085*math.sin(a),.085*math.cos(a)),(-.045,.085*math.sin(b),.085*math.cos(b)),.007,CHR,3,0,5)
    for k in range(5):a=k/5*2*math.pi;m.tube((-.045,0,0),(-.045,.083*math.sin(a),.083*math.cos(a)),.006,CHR,3,0,5)
    for s in(-1,1):m.tube((s*.062,0,0),(s*.075,-s*.165,0),.0105,CHR,3,0,8);m.tube((s*.040,0,0),(s*.066,0,0),.014,CHR,3,0,8)
    return m
def pedal():m=M();m.box((0,0,0),(.095,.022,.085),BLK,1);m.box((0,0,0),(.10,.010,.095),(.9,.5,.1),23);return m
PARTS=dict(bk_wheel=wheel,bk_frame=frame,bk_seat=seat,bk_fork=fork,bk_crank=crank,bk_pedal=pedal)

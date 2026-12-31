# those who come after a crash: a fire engine and a flat-bed recovery lorry whose bed slides back and tips. metres, front = +z, left = +x
import math,numpy as np,inspect,kit as K
from kit import M,Rm,smooth
from newcar import out,BK,DK,CH,G
import garage as g_
pi=math.pi;W1=(1,1,1);ST=(.60,.62,.64);WT=(.92,.92,.90);YL=(.98,.78,.05)
def cab():   # the lorry's cab without its flowers and tassels
    s=inspect.getsource(g_.cab);L=[]
    for l in s.split('\n'):
        if 'flower(m,lambda u,v:(s*W*1.002' in l:continue
        if 'm.box((0,yt+.06,zF+.16)' in l or 'm.box((0,yt+.30,zF-.10)' in l:continue
        l=l.replace(";flower(m,lambda u,v:(s*.86+u,1.70+v,zF+.012),.11,PAL[(0 if s>0 else 3)],7)","").replace("PAL[0] if k%2 else (.08,.08,.08)","(.80,.05,.04) if k%2 else (.95,.95,.93)").replace("PAL[0],1);disc(m,(0,1.42,zF+.075),.07,PAL[1],1,1,16)","(.90,.90,.88),1)")
        L.append(l)
    ns=dict(g_.__dict__);exec('\n'.join(L),ns);return ns['cab']
def beacon(m,y,z,c1,c2,w=1.5):
    m.box((0,y,z),(w,.05,.24),BK,1)
    for s,c in((-1,c1),(1,c2)):m.box((s*w*.28,y+.085,z),(w*.40,.13,.20),c,15)
    m.box((0,y+.085,z),(w*.14,.12,.19),(.85,.86,.88),3)
def fire():
    m=M();g=M();cab()(m,g,2.25);g_.chassis(m,-4.2,2.2,(3.10,-2.55));L0,L1,W,Y0,Y1=-4.35,2.05,1.21,1.06,2.72;zc=(L0+L1)/2
    m.box((0,(Y0+Y1)/2,zc),(2*W-.10,Y1-Y0,L1-L0),W1,3,1);m.box((0,Y0-.02,zc),(2*W,.10,L1-L0+.02),(.80,.81,.82),3);m.box((0,Y1+.02,zc),(2*W,.06,L1-L0+.04),ST,3)
    for s in(-1,1):
        x=s*(W-.045)
        for i,(a,b) in enumerate(((L0+.12,-3.25),(-1.75,-.10),(.02,1.86))):   # roller shutters in frames
            c=(a+b)/2;m.box((x,1.86,c),(.03,1.18,b-a),(.42,.43,.45),3);[m.box((x+s*.018,1.32+k*.090,c),(.02,.078,b-a-.10),(.80,.81,.83),3) for k in range(13)];m.box((x+s*.034,1.34,c),(.02,.05,.42),BK,1)
        m.box((x+s*.01,2.58,zc),(.05,.17,L1-L0-.04),WT,1);m.box((x+s*.012,1.17,zc),(.05,.11,L1-L0-.04),YL,1);[m.box((x+s*.014,1.17,L0+.25+k*.52),(.05,.11,.16),(.85,.05,.04),1) for k in range(12)]
        m.box((s*1.0,.80,-.75),(.42,.40,1.3),(.30,.31,.33),3);K.sign(m,'@fsv',(s*(W-.018),2.585,zc),4.6,.155 if 0 else .16,s*pi/2,mat=38)
        m.box((s*1.17,1.62,3.05),(.02,.10,1.5),WT,1)
    # wheel arches cut a dark mouth in the body
    for s in(-1,1):m.box((s*(W-.03),1.05,-2.55),(.08,.30,1.30),(.05,.05,.055),1)
    # rear: hose reel, pump panel, dials, tail lamps
    m.box((0,1.86,L0-.01),(1.10,1.25,.04),(.40,.41,.43),3);q=M();q.tube((-.42,2.02,L0-.12),(.42,2.02,L0-.12),.30,(.72,.10,.07),23,0,18,cap=True);m.a.append(q.arr());[m.tube((s*.44,2.02,L0-.12),(s*.48,2.02,L0-.12),.36,(.80,.81,.82),3,0,18,cap=True) for s in(-1,1)]
    for k in range(4):m.tube((-.33+k*.22,1.48,L0-.02),(-.33+k*.22,1.48,L0-.07),.06,(.95,.95,.92),1,0,12,cap=True)
    for s in(-1,1):m.tube((s*.30,1.30,L0),(s*.30,1.30,L0-.14),.075,(.80,.68,.30),3,0,12,cap=True);m.box((s*1.04,1.16,L0-.03),(.16,.12,.05),(.95,.04,.04),15);m.box((s*.88,1.16,L0-.03),(.13,.12,.05),(.98,.46,.06),15);m.box((s*.88,1.85,L0-.02),(.42,1.2,.03),(.96,.76,.05),1);[m.box((s*.88,1.40+k*.3,L0-.04),(.42,.10,.02),(.85,.05,.04),1,0,Rm(0,0,s*.6)) for k in range(4)]
    m.box((0,.62,L0-.05),(2.3,.14,.16),(.85,.85,.85),3)
    # a ladder on the roof, hoses, beacons
    for s in(-1,1):
        for o in(0,.10):m.box((s*(.34-o*.8),Y1+.24+o*.9,-1.0+o*2),(.055,.09,6.2),(.80,.81,.83),3)
        for z in(-3.6,1.4):m.box((s*.36,Y1+.12,z),(.07,.18,.12),BK,1)
    for k in range(18):m.tube((-.33,Y1+.24,-3.95+k*.35),(.33,Y1+.24,-3.95+k*.35),.020,(.80,.81,.83),3,0,6)
    for s in(-1,1):m.box((s*.86,Y1+.14,-.9),(.36,.20,4.6),(.62,.60,.52),33);[m.box((s*.86,Y1+.15,-2.9+k*1.0),(.38,.21,.05),BK,1) for k in range(5)]
    beacon(m,2.92,3.55,(.05,.16,1.),(1.,.05,.04));beacon(m,Y1+.08,L0+.22,(.05,.16,1.),(1.,.05,.04),1.1)
    K.sign(m,'@fsv',(0,1.98,4.235),1.5,.17,0,mat=38);m.a.append(g.arr());return m.arr()
def tow():
    m=M();g=M();cab()(m,g,2.25);g_.chassis(m,-4.2,2.2,(3.10,-2.55))
    for s in(-1,1):m.box((s*.42,.90,-1.1),(.14,.16,6.3),BK,1);m.box((s*1.02,.78,.2),(.40,.44,1.5),(.30,.31,.33),3);m.box((s*1.02,.80,-1.1),(.36,.36,.8),W1,3,1);m.box((s*1.17,.98,-2.55),(.14,.05,1.36),BK,1);m.box((s*.98,.62,-4.30),(.16,.12,.05),(.95,.04,.04),15);m.box((s*.80,.62,-4.30),(.12,.12,.05),(.98,.46,.06),15)
    m.tube((0,.98,-.2),(0,.92,-3.2),.075,(.80,.81,.83),3,0,12);m.tube((0,.98,1.6),(0,.98,-.2),.11,DK,1,0,12)
    # rack behind the cab with lamps and a small folded crane
    for s in(-1,1):m.tube((s*1.05,1.0,2.12),(s*1.05,2.78,2.12),.045,W1,3,1,8)
    m.tube((-1.05,2.78,2.12),(1.05,2.78,2.12),.045,W1,3,1,8);m.tube((-1.05,1.9,2.12),(1.05,1.9,2.12),.035,W1,3,1,8);[m.tube((x,1.9,2.12),(x,2.78,2.12),.018,DK,3,0,6) for x in(-.6,-.2,.2,.6)]
    beacon(m,2.92,3.55,(1.,.50,.03),(1.,.50,.03));beacon(m,2.82,2.12,(1.,.50,.03),(1.,.50,.03),1.2)
    for s in(-1,1):K.sign(m,'@tsv',(s*1.172,1.38,3.05),1.55,.20,s*pi/2,mat=38)
    K.sign(m,'@tsv',(0,1.98,4.235),1.6,.19,0,mat=38);m.a.append(g.arr());return m.arr()
def towbed():   # origin: middle of its rear edge on the under side; the bed runs forward along +z
    m=M();L,W=6.25,1.17;m.box((0,.06,L/2),(2*W,.07,L),(.46,.47,.49),3);m.box((0,.02,L/2),(.95,.09,L-.3),DK,1)
    [m.box((0,.10,.35+k*.42),(2*W-.16,.012,.05),(.32,.33,.35),3) for k in range(14)]
    for s in(-1,1):m.box((s*(W-.01),.11,L/2),(.09,.16,L),W1,3,1);[m.box((s*(W+.038),.11,.4+k*.9),(.012,.06,.16),(.98,.46,.06),15) for k in range(7)];m.box((s*.52,.105,L/2),(.42,.014,L-.6),(.56,.57,.59),3)
    q=M();q.loft([[(x,.10,.0),(x,.02,-.34),(x,-.02,-.34),(x,-.02,0),(x,.10,0)] for x in(-W,W)],(.52,.53,.55),3,0,False);m.a.append(out(q.arr(),(0,.0,-.12)))
    m.box((0,.42,L-.03),(2*W,.62,.08),W1,3,1);m.box((0,.24,L-.42),(.62,.26,.42),(.25,.26,.28),3);m.tube((-.22,.27,L-.60),(.22,.27,L-.60),.10,(.62,.60,.55),3,0,12,cap=True);[m.box((-W+.16+k*.30,.42,L-.075),(.13,.62,.01),(.06,.06,.065),1,0,Rm(0,0,.5)) for k in range(8)]
    return m.arr()
def line():m=M();m.tube((0,0,0),(0,0,1),1.,W1,23,1,8);return m.arr()   # a piece of hose or rope: stretched to where it is needed
def branch():m=M();m.tube((0,0,-.22),(0,0,.10),.030,(.75,.10,.07),1,0,8);m.tube((0,0,.10),(0,0,.36),.026,(.85,.72,.32),3,0,8);m.tube((0,-.13,.0),(0,0,.0),.016,BK,1,0,6);return m.arr()
def fhat():   # the fireman's helmet: a dome with a comb, a brim that is long behind, a plate and a strap; origin: middle of the head
    m=M();A=np.linspace(0,2*pi,25);q=M();q.loft([[(r*.92*math.cos(a),y+(.012 if math.sin(a)>.5 else -.022*max(0,-math.sin(a))) ,r*1.10*math.sin(a)-(.045*max(0,-math.sin(a)) if r>.15 else 0)-.005) for a in A] for r,y in((.128,.020),(.182,.012),(.184,.020),(.134,.044),(.132,.085),(.112,.135),(.070,.168),(.0005,.180))],W1,3,1,False);m.a.append(out(smooth(q.arr(),60),(0,.06,0)))
    q=M();q.loft([[(x,y+.0,z) for x in(-.013,.013)] for z,y in((.135,.075),(.120,.130),(.070,.180),(0,.200),(-.070,.182),(-.125,.130),(-.140,.070))],W1,3,1,False);a=q.arr();m.a.append(out(a,(0,.05,0)));[m.box((s*.0,.135,z),(.024,.10,.03),W1,3,1) for s in(1,) for z in(.10,-.10)]
    m.box((0,.082,.146),(.075,.075,.012),(.86,.72,.30),3);m.box((0,.040,0),(.262,.012,.30),(.90,.92,.60),1)
    for s in(-1,1):m.box((s*.108,-.060,.020),(.010,.15,.020),BK,1)
    return m.arr()
def police():   # the pick-up of the police: the off-roader in blue with a white belt, lamps on the roof
    s=inspect.getsource(g_.offr);L=[l for l in s.split('\n') if 'm.box((-.30,y+.17,-.50)' not in l and '(1,1,.92),15) for x in np.linspace' not in l];ns=dict(g_.__dict__);exec('\n'.join(L),ns);m=M();m.a.append(ns['offr']());beacon(m,2.40,.10,(.05,.16,1.),(1.,.05,.04),1.35)
    for q in(-1,1):m.box((q*.945,.98,-.02),(.012,.30,1.86),WT,1);K.sign(m,'@pol',(q*.956,.98,-.02),1.62,.25,q*pi/2,mat=38);[m.box((q*.950,.80,-.9+k*.2),(.012,.055,.10),(.85,.05,.05) if k%2 else (.06,.16,.62),1) for k in range(10)]
    K.sign(m,'@pol',(0,1.40,1.58),1.05,.17,0,mat=38);return m.arr()
def cone():
    m=M();m.box((0,.02,0),(.36,.04,.36),(.05,.05,.055),1);A=np.linspace(0,2*pi,15);q=M()
    for (r0,y0),(r1,y1),c in(((.135,.04),(.098,.28),(.95,.28,.04)),((.098,.28),(.070,.46),(.95,.95,.93)),((.070,.46),(.048,.58),(.95,.28,.04)),((.048,.58),(.032,.68),(.95,.95,.93)),((.032,.68),(.0005,.70),(.95,.28,.04))):
        q.loft([[(r*math.cos(a),y,r*math.sin(a)) for a in A] for r,y in((r0,y0),(r1,y1))],c,1,0,False)
    m.a.append(out(smooth(q.arr(),50),(0,.2,0)));return m.arr()
def barr():   # a folding barrier, red and white
    m=M()
    for x in(-.95,.95):
        for z in(-.24,.24):m.tube((x,.0,z),(x,1.02,z*.1),.022,(.90,.90,.88),3,0,6)
    for y,h in((.86,.22),(.48,.18)):
        for k in range(8):m.box((-.963+k*.275,y,0),(.275,h,.05),(.86,.05,.05) if k%2 else (.96,.96,.94),1)
    for x in(-.95,.95):m.ball((x,1.08,0),.055,(1.,.35,.04),15,0,8)
    return m.arr()
def pcap():   # a policeman's peaked cap; origin: middle of the head
    m=M();A=np.linspace(0,2*pi,25);q=M();q.loft([[(r*.94*math.cos(a),y+.014*math.sin(a),r*1.08*math.sin(a)) for a in A] for r,y in((.118,.045),(.121,.095),(.150,.128),(.146,.146),(.0005,.160))],(.05,.07,.16),1,0,False);m.a.append(out(smooth(q.arr(),45),(0,.06,0)))
    B=np.linspace(.35,pi-.35,11);q=M();q.loft([[(r*.94*math.cos(a),y-.030*math.sin(a)*(r>.13),r*1.08*math.sin(a)) for a in B] for r,y in((.119,.055),(.185,.050))],(.03,.03,.04),1,0,False);m.a.append(out(q.arr(),(0,-.3,0)));m.box((0,.108,.142),(.045,.045,.012),(.90,.72,.25),3);return m.arr()
def strch():   # the cot of the ambulance: chrome rails, an orange mattress with a pillow; the head end is +z; origin: middle, under side
    m=M();CH_=(.52,.53,.55);OR=(1.,.36,.085)
    for s in(-1,1):
        m.tube((s*.27,.02,-1.12),(s*.27,.02,1.12),.019,CH_,16,0,8)
        for z in(-1.12,1.12):m.tube((s*.27,.02,z),(s*.27,.02,z*1.17),.016,CH_,16,0,8);m.tube((s*.27,.02,z*1.07),(s*.27,.02,z*1.175),.023,BK,1,0,8,cap=True)
        P=[(s*.300,.02,.06),(s*.318,.13,.075),(s*.318,.205,.115),(s*.318,.235,.18),(s*.318,.235,.52),(s*.318,.205,.585),(s*.318,.13,.625),(s*.300,.02,.64)];[m.tube(p,q,.0125,CH_,16,0,8) for p,q in zip(P[:-1],P[1:])];[m.box((s*.288,.03,z),(.045,.055,.05),(.62,.63,.65),3) for z in(.06,.64)]
    for z in(-1.12,-.4,.4,1.12):m.tube((-.27,.02,z),(.27,.02,z),.012,CH_,16,0,6)
    f=lambda v,k:np.sign(v)*abs(v)**k;A=np.linspace(0,2*pi,25);q=M();q.loft([[(.262*k*f(math.cos(a),.30),.060+.038*k*f(math.sin(a),.45),z) for a in A] for z,k in((-1.02,.001),(-1.02,.9),(-1.0,1),(1.0,1),(1.02,.9),(1.02,.001))],OR,23,0,False);m.a.append(out(smooth(q.arr(),50),(0,.06,0)));m.quad((-.245,.0985,.268),(.245,.0985,.268),(.245,.0985,.262),(-.245,.0985,.262),(.45,.09,.02),1)
    for s in(-1,1):m.box((s*.12,.02,-1.12),(.035,.036,.036),BK,1);m.box((s*.235,.055,-1.035),(.014,.018,.006),(.45,.09,.02),1)
    import moon;moon.rb(m,(0,.118,.80),(.44,.062,.34),(1.,.40,.11),23,.26,nu=20)
    for s in(-1,1):m.tube((s*.205,.10,.62),(s*.262,.07,.60),.004,BK,1,0,5)
    return m.arr()
def cotl():   # its crossed legs, one metre high, to be squeezed as the cot sinks; origin: on the ground
    m=M();CH_=(.52,.53,.55)
    for s in(-1,1):m.tube((s*.25,0,-.80),(s*.25,1,.62),.014,CH_,16,0,8);m.tube((s*.25,0,.80),(s*.25,1,-.62),.014,CH_,16,0,8)
    for z in(-.80,.80):m.tube((-.25,.0,z),(.25,.0,z),.012,CH_,16,0,6)
    m.tube((-.25,.5,0),(.25,.5,0),.012,CH_,16,0,6);return m.arr()
def cotw():   # its four wheels, origin on the ground
    m=M()
    for s in(-1,1):
        for z in(-.80,.80):m.tube((s*.25-.014,.07,z),(s*.25+.014,.07,z),.07,(.13,.17,.30),3,0,16,cap=True);m.tube((s*.25-.017,.07,z),(s*.25+.017,.07,z),.035,(.70,.71,.73),3,0,12,cap=True);m.tube((s*.25,.07,z),(s*.25,.17,z),.013,(.52,.53,.55),16,0,6)
    return m.arr()
def shet():   # the white sheet over him: the feet, the body and the head show under it; origin: middle of the mattress top, head +z
    q=M();Z=np.linspace(-1,1,25);L=[]
    hh=lambda z:float(np.interp(z,(-1,-.97,-.90,-.84,-.70,-.3,.0,.25,.50,.60,.68,.80,.90,.97,1),(.01,.17,.33,.28,.17,.21,.30,.305,.28,.215,.225,.27,.22,.10,.01)))
    ww=lambda z:float(np.interp(z,(-1,-.6,0,.45,.62,.8,1),(.24,.265,.300,.292,.262,.245,.235)))
    U=np.linspace(-1,1,21);r=np.random.default_rng(4);w=r.uniform(0,6.3,6)
    for z in Z:
        h,b=hh(z),ww(z);row=[]
        for u in U:
            k=max(0,1-abs(u/.80)**3.4);y=h*k**.62 if abs(u)<.8 else -.10*((abs(u)-.8)/.2);x=b*u/.80 if abs(u)<.8 else math.copysign(b+.012,u);y+=.006*math.sin(z*19+w[0]+u*5)+.004*math.sin(z*37+w[1]-u*9);row.append((x,y,z))
        L.append(row)
    q.loft(L,(.95,.96,.97),1,0,False);a=smooth(q.arr(),70);t=a.reshape(-1,3,14).copy();n=np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]);c=t[:,:,:3].mean(1)*(1,1,.1)-(0,-.12,0);f=(n*c).sum(1)<0;t[f]=t[f][:,[0,2,1]];g=t[:,:,3:6];b=(g*c[:,None]).sum(2)<0;g[b]*=-1;return t.reshape(-1,14)
def dcap():   # a white cloth tied round the head, a pale blue mask before mouth and nose; origin: middle of the head
    m=M();A=np.linspace(0,2*pi,29);WC=(.95,.96,.97);q=M()
    q.loft([[(r*.95*math.cos(a),y+.016*math.sin(a)+.003*math.sin(7*a),r*1.12*math.sin(a)-.004) for a in A] for r,y in((.116,.028),(.122,.032),(.1255,.056),(.1225,.062),(.127,.092),(.122,.130),(.099,.161),(.056,.179),(.0005,.183))],WC,1,0,False);m.a.append(out(smooth(q.arr(),48),(0,.06,0)))
    m.ball((0,.030,-.142),.020,WC,1,0,8)
    for s in(-1,1):
        P=[(s*.004,.030,-.146),(s*.030,-.010,-.158),(s*.034,-.060,-.150),(s*.040,-.095,-.140)]
        for a,b,w in zip(P[:-1],P[1:],(.012,.016,.018)):a=np.array(a);b=np.array(b);m.quad(a-(w,0,0),a+(w,0,0),b+(w*1.15,0,0),b-(w*1.15,0,0),WC,1)
    MC=(.60,.82,.93);B=np.linspace(-1.12,1.12,15);q=M();q.loft([[(r*.95*math.sin(a),y+.010*math.cos(a*1.3),r*1.10*math.cos(a)+.012*max(0,math.cos(a*2.2))) for a in B] for r,y in((.108,-.010),(.115,-.026),(.117,-.052),(.114,-.080),(.100,-.108))],MC,1,0,False);m.a.append(out(smooth(q.arr(),70),(0,-.06,0)))
    for s in(-1,1):m.tube((s*.094,-.045,.050),(s*.104,-.005,-.030),.0025,WC,1,0,4)
    return m.arr()
def blud():   # a pool on the ground: a crooked round with a few drops beside it; radius about 1
    r=np.random.default_rng(7);m=M()
    def blob(cx,cz,R,n,y):
        A=np.linspace(0,2*pi,n+1);k=np.array([1+.16*math.sin(3*a+cx)+.10*math.sin(5*a+1+cz)+.05*math.sin(9*a) for a in A]);k[-1]=k[0]
        for i in range(n):
            a,b=A[i],A[i+1];m.quad((cx,y,cz),(cx+R*k[i]*math.cos(a),y,cz+R*k[i]*math.sin(a)),(cx+R*k[i+1]*math.cos(b),y,cz+R*k[i+1]*math.sin(b)),(cx,y,cz),W1,3,1)
    blob(0,0,.82,36,0.);[blob(math.cos(a)*d,math.sin(a)*d,s,12,.001) for a,d,s in((.4,1.05,.13),(1.3,1.18,.07),(2.2,.98,.15),(3.5,1.12,.09),(4.4,1.0,.12),(5.5,1.2,.06),(5.1,.93,.10))]
    a=m.arr();a[:,3:6]=(0,1,0);return a
def boards(pic):
    import sites;sites.boards(pic);import roads;roads.boards(pic)
    pic('pol',400,62,(238,240,244),(228,230,236),[(31,'পুলিশ  POLICE',40,(16,34,110))],(238,240,244))
    pic('fsv',500,44,(236,236,232),(226,226,222),[(22,'ফায়ার সার্ভিস ও সিভিল ডিফেন্স',31,(190,10,14))],(236,236,232));pic('tsv',500,60,(24,26,30),(14,16,18),[(30,'কুয়াকাটা রেকার সার্ভিস',42,(255,200,30))],(255,200,30))
def meshes(E):
    import moon;AM=moon.ambu()
    N=['fire','tow','towbed','rope','branch','fhat','police','cone','barr','pcap','oil','gun','ambu','strch','blud','whv','ambg','cotl','cotw','shet','dcap']
    for n,a in zip(N,(fire(),tow(),towbed(),line(),branch(),fhat(),police(),cone(),barr(),pcap(),oil(),gun(),AM[0],strch(),blud(),moon.wheel(),AM[1],cotl(),cotw(),shet(),dcap())):
        if n in('ambu','whv'):E.m[n]=[a,moon.ambu(1) if n=='ambu' else moon.wheel(1)];E.d[n]=(45,)
        elif n in('fire','tow','police','oil'):E.m[n]=[a,g_.low(a,.80)];E.d[n]=(45,)
        else:E.m[n]=[a];E.d[n]=()
    print('rescue',{n:[len(a)//3 for a in E.m[n]] for n in N});return N
def oil():   # the tanker that brings fuel to those who stand on the road
    m=M();g=M();cab()(m,g,2.25);g_.chassis(m,-4.2,2.2,(3.10,-2.55));L0,L1,R=-4.05,1.95,1.02;Y=2.02;n=28;A=np.linspace(0,2*pi,n+1)
    q=M();q.loft([[(k*1.16*math.cos(a),Y+k*.86*math.sin(a),z) for a in A] for k,z in((.0005,L0-.10),(.70,L0-.06),(.95,L0+.04),(1.,L0+.18),(1.,L1-.18),(.95,L1-.04),(.70,L1+.06),(.0005,L1+.10))],W1,3,1,False);m.a.append(out(smooth(q.arr(),50),(0,Y,(L0+L1)/2)))
    for z in(-3.0,-1.05,.9):
        q=M();q.loft([[(1.172*math.cos(a),Y+.872*math.sin(a),z+d) for a in A] for d in(-.05,.05)],(.86,.87,.88),3,0,False);m.a.append(out(smooth(q.arr(),50),(0,Y,z)));m.tube((0,2.86,z),(0,2.98,z),.24,(.62,.63,.65),3,0,16,cap=True)
    for s in(-1,1):
        m.tube((s*.42,3.02,L0+.2),(s*.42,3.02,L1-.2),.022,(.82,.83,.85),3,0,6);m.box((s*.62,1.06,-1.05),(.30,.22,5.9),BK,1);m.box((s*1.0,.80,-.75),(.36,.40,1.5),(.30,.31,.33),3)
        q=M();q.loft([[(s*1.166*math.cos(a),Y+.866*math.sin(a),z) for a in np.linspace(-.10,.10,3)] for z in(L0+.25,L1-.25)],(.82,.05,.04),1,0,False)
        m.box((s*1.17,Y,-1.05),(.03,.50,4.6),WT,1);K.sign(m,'@fpn',(s*1.188,Y,-1.05),4.4,.46,s*pi/2,mat=38);m.box((s*1.04,1.0,L0-.02),(.16,.12,.05),(.95,.04,.04),15);m.box((s*.86,1.0,L0-.02),(.12,.12,.05),(.98,.46,.06),15)
        for k in range(6):m.tube((s*.16,1.05+k*.33,L0-.17),(s*.16-s*.32*(s>0),1.05+k*.33,L0-.17),.014,(.82,.83,.85),3,0,5) if s>0 else None
    # behind: cabinet with a reel and a meter
    m.box((.62,1.42,L0-.16),(.86,.86,.30),(.80,.81,.83),3);q=M();q.tube((.34,1.44,L0-.40),(.90,1.44,L0-.40),.24,(.04,.04,.045),23,0,16,cap=True);m.a.append(q.arr());[m.tube((x,1.44,L0-.40),(x+.03,1.44,L0-.40),.30,(.85,.08,.05),3,0,16,cap=True) for x in(.31,.90)]
    m.box((-.62,1.42,L0-.16),(.70,.86,.30),(.82,.05,.04),3);m.box((-.62,1.60,L0-.32),(.44,.22,.02),(.03,.05,.05),1);m.box((-.62,1.62,L0-.335),(.34,.10,.01),(.55,1.,.45),15);m.box((0,.60,L0-.05),(2.3,.14,.16),(.85,.85,.85),3)
    beacon(m,2.92,3.55,(1.,.50,.03),(1.,.50,.03));m.box((0,1.98,4.225),(1.3,.26,.012),(.05,.24,.18),1);K.sign(m,'@fpn',(0,1.98,4.238),1.26,.16,0,mat=38);m.a.append(g.arr());return m.arr()
def gun():   # the filling nozzle: origin at the grip, the spout along +z
    m=M();m.tube((0,-.02,-.10),(0,.03,.08),.026,(.85,.08,.05),1,0,8,cap=True);m.tube((0,.03,.08),(0,.0,.24),.012,(.80,.81,.83),3,0,8);m.tube((0,-.06,-.08),(0,-.05,.05),.008,BK,1,0,5);m.tube((0,-.05,.05),(0,.02,.07),.008,BK,1,0,5);return m.arr()

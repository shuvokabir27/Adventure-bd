# the open beach jeep one drives: body, one wheel. metres, front = +z, x = left, right-hand drive. colour slot 1 = paint
import math,numpy as np,sys;sys.path[:0]=['/home/claude/k/src']
from kit import M,Rm,smooth
import cabin
SEATX,SEATY,SEATZ=-.40,.80,-.34;SW=np.array([-.40,1.18,.09]);SWN=np.array([0,.50,-.866]);SWR=.180;SWT=.0155;SWA=.80   # driver's seat and steering wheel
def N(a):a=np.asarray(a,float);return a/np.linalg.norm(a)
def place(a,p):a=a.copy();a[:,:3]+=np.asarray(p);return a
def swheel():   # the steering wheel about its own centre, facing the driver: round rim with finger bumps behind, dished spokes, horn pad
    m=M();n=N(SWN);u=np.array([1.,0,0]);v=N(np.cross(n,u));e=lambda a:math.cos(a)*u+math.sin(a)*v;DK=(.07,.07,.075);CH=(.62,.63,.65);q=M();A=np.linspace(0,2*math.pi,73);B=np.linspace(0,2*math.pi,13)
    q.loft([[SWR*e(a)+SWT*(1+.035*max(0,-math.sin(b))*math.sin(a*36))*(math.cos(b)*e(a)+math.sin(b)*n) for b in B] for a in A],DK,23,0,False);m.a.append(smooth(q.arr(),70))
    for a in(0,math.pi,math.pi*1.5):   # spokes
        q=M();w=N(np.cross(n,e(a)));S=[]
        for r_,h,z,t in((.030,.022,-.020,.004),(.07,.018,-.019,.004),(.12,.013,-.010,.0035),(SWR-.004,.011,-.001,.0035)):c=e(a)*r_+n*z;S.append([c+w*h+n*t,c-w*h+n*t,c-w*h-n*t,c+w*h-n*t,c+w*h+n*t])
        q.loft(S,CH,3,0,False);m.a.append(q.arr())
    q=M();C=np.linspace(0,2*math.pi,25);q.loft([[r_*e(a)+n*z for a in C] for r_,z in((.046,-.034),(.052,-.022),(.052,-.008),(.046,.000),(.030,.004),(.001,.005))],(.05,.05,.055),23,0,False);m.a.append(smooth(q.arr(),50))
    q=M();q.loft([[r_*e(a)+n*z for a in C] for r_,z in((.021,.003),(.021,.007),(.018,.009),(.001,.0095))],(.70,.10,.08),23,0,False);m.a.append(smooth(q.arr(),50));return m.arr()
def body(sw=1):
    m=M();W1=(1,1,1);DK=(.09,.09,.10);GR=(.30,.31,.33);SE=(.36,.24,.16);CH=(.80,.81,.83)
    # tub and bonnet
    side(m,W1,DK)
    m.box((0,.50,-.62),(1.5,.07,2.36),GR,1);m.box((0,.77,-1.77),(1.62,.52,.06),W1,3,1)
    q=M();q.loft([[(-w,.55,z),(-w,.86,z),(-w*.97,t-.05,z),(-w*.86,t+.005,z),(-w*.45,t+.045,z),(0,t+.06,z),(w*.45,t+.045,z),(w*.86,t+.005,z),(w*.97,t-.05,z),(w,.86,z),(w,.55,z)] for z,w,t in((.50,.74,1.03),(.8,.68,1.04),(1.15,.63,1.035),(1.5,.59,1.005),(1.68,.575,.97),(1.75,.56,.92))],W1,3,1);m.a.append(smooth(q.arr(),48))
    m.box((0,.78,.52),(1.56,.52,.06),W1,3,1);m.box((0,.73,1.75),(1.22,.38,.05),DK,1)
    for s in(-1,1):m.box((s*.635,.72,1.715),(.16,.40,.05),W1,3,1)
    for k in range(7):m.box((-.30+k*.10,.74,1.785),(.045,.30,.03),CH,3)
    for s in(-1,1):
        m.lathe([(.001,0),(.125,0),(.135,-.02)],(1,1,.94),15,0,14) if 0 else None
        m.tube((s*.47,.78,1.74),(s*.47,.78,1.80),.125,CH,3,0,14,cap=True);m.tube((s*.47,.78,1.79),(s*.47,.78,1.815),.10,(1,1,.92),15,0,14,cap=True);m.box((s*.66,.60,1.72),(.12,.07,.05),(.98,.52,.10),15)
        m.box((s*.86,.44,-.02),(.16,.05,1.35),DK,1);m.box((s*.70,.82,-1.815),(.16,.12,.04),(.85,.05,.05),23)
        m.tube((s*.86,1.02,.50),(s*1.02,1.17,.46),.016,DK,1,0,5);None
        # windscreen frame, roll bar
        m.tube((s*.72,1.02,.50),(s*.67,1.80,.16),.028,DK,3,0,8);m.tube((s*.70,.98,-.80),(s*.66,1.80,-.86),.035,DK,3,0,8);m.tube((s*.66,1.80,-.86),(s*.68,1.02,-1.70),.03,DK,3,0,7)
    m.tube((-.72,1.06,.48),(.72,1.06,.48),.022,DK,3,0,6);m.tube((-.66,1.80,-.86),(.66,1.80,-.86),.035,DK,3,0,8);m.box((0,1.87,-.86),(.9,.09,.10),DK,1)
    for x in(-.33,-.11,.11,.33):m.box((x,1.87,-.80),(.15,.07,.03),(1,1,.92),15)
    m.box((0,.52,1.93),(1.62,.14,.12),DK,1);m.box((0,.52,-1.92),(1.5,.13,.12),DK,1);
    # seats, dashboard
    for x in(-.40,.40):cabin.seat(m,x,.755,-.40)
    cabin.seat(m,0,.77,-1.34,1.30,head=False,back=.46);m.box((-.40,1.02,.29),(.26,.12,.02),(.75,.9,.95),8) if 0 else None
    if sw:m.a.append(place(swheel(),SW))
    # spare wheel, jerrycan, flag
    m.add(wheel(),0,.96,-1.93,math.pi/2,.86);m.box((-.58,.86,-1.88),(.20,.38,.14),(.55,.14,.10),1)
    m.tube((.74,1.0,-1.72),(.74,2.25,-1.76),.012,CH,3,0,4);m.quad((.74,1.88,-1.76),(.74,1.88,-2.26),(.74,2.22,-2.26),(.74,2.22,-1.76),(.02,.42,.30),1);A=np.linspace(0,2*math.pi,13);m.raw([p for a,b in zip(A[:-1],A[1:]) for p in((.755,2.05,-1.99),(.755,2.05+.10*math.sin(a),-1.99+.10*math.cos(a)),(.755,2.05+.10*math.sin(b),-1.99+.10*math.cos(b)))],(1,0,0),0,(.90,.10,.12),1);m.raw([p for a,b in zip(A[:-1],A[1:]) for p in((.725,2.05,-1.99),(.725,2.05+.10*math.sin(a),-1.99+.10*math.cos(a)),(.725,2.05+.10*math.sin(b),-1.99+.10*math.cos(b)))],(-1,0,0),0,(.90,.10,.12),1)
    dress(m,W1,DK,GR,CH);return m
AR=.525
def wid(z,y):   # half width of the body at a height, swelling a little at the waist and out over the wheels
    w=np.interp(z,(-1.80,-1.70,-1.2,.5,1.0,1.45,1.70),(.755,.79,.805,.805,.785,.745,.70));t=np.clip((y-.46)/.58,0,1.1);w=w+.022-.075*(t-.52)**2*1.6
    for zc in(1.22,-1.22):
        q=math.hypot(z-zc,y-.40)-AR
        if q<.16:w=w+.135*(1-np.clip(q/.16,0,1))**2.2*np.clip((y-.36)/.12,0,1)
    return w
def side(m,W1,DK):
    from kit import smooth
    top=lambda z:np.interp(z,(-1.80,-.92,-.78,-.60,.08,.30,.50,1.2,1.55,1.72),(1.03,1.03,.98,.80,.80,.95,1.02,1.00,.955,.90));Z=np.unique(np.round(np.r_[np.linspace(-1.80,1.72,30),[zc+AR*math.cos(a) for zc in(1.22,-1.22) for a in np.linspace(0,math.pi,15)],-.78,-.60,.08,.30,.50],3));Z=Z[Z<=1.72]
    def bot(z):
        for zc in(1.22,-1.22):
            if abs(z-zc)<AR:return max(.46,.40+math.sqrt(AR*AR-(z-zc)**2))
        return .46
    for s in(-1,1):
        q=M();n=9
        for a,b in zip(Z[:-1],Z[1:]):
            A=[(s*wid(a,y),y,a) for y in np.linspace(bot(a),top(a),n)];B=[(s*wid(b,y),y,b) for y in np.linspace(bot(b),top(b),n)]
            for k in range(n-1):q.quad(A[k],B[k],B[k+1],A[k+1],W1,3,1)
            q.quad(A[-1],B[-1],(s*(wid(b,top(b))-.035),top(b)+.018,b),(s*(wid(a,top(a))-.035),top(a)+.018,a),W1,3,1)
            f=(lambda z:.56) if a>=.499 else (lambda z:wid(z,top(z))-.10);e=.020 if a>=.499 else .010;q.quad((s*(wid(a,top(a))-.035),top(a)+.018,a),(s*(wid(b,top(b))-.035),top(b)+.018,b),(s*f(b),top(b)+e,b),(s*f(a),top(a)+e,a),W1,3,1)
            if a<.49:
                for y0,y1 in((.46,.72),(.72,None)):m.quad((s*.735,y0,a),(s*.735,y0,b),(s*.735,y1 or top(b),b),(s*.735,y1 or top(a),a),(.20,.17,.15),1)
        m.a.append(smooth(q.arr(),52))
        for zc in(1.22,-1.22):   # a rolled edge and black lip round each arch, and the dark well behind it
            T=np.linspace(-.03,math.pi+.03,17);p=lambda t,R,x:(s*x,.40+R*math.sin(t),zc+R*math.cos(t))
            for a,b in zip(T[:-1],T[1:]):x0,x1=wid(zc+AR*math.cos(a),max(.46,.40+AR*math.sin(a))),wid(zc+AR*math.cos(b),max(.46,.40+AR*math.sin(b)));m.quad(p(a,AR,x0),p(b,AR,x1),p(b,AR-.03,x1-.012),p(a,AR-.03,x0-.012),(.07,.07,.075),1);m.quad(p(a,AR-.03,x0-.012),p(b,AR-.03,x1-.012),p(b,AR-.02,.56),p(a,AR-.02,.56),(.05,.05,.05),1)
        m.box((s*.76,.46,-.0),(.10,.06,1.36),DK,1)
def dials(m,DK,CH):
    import kit as K;q=M();q.loft([[(-.72,.90,z),(-.72,y,z),(-.40,y+.05,z),(0,y,z),(.40,y,z),(.72,y,z),(.72,.90,z)] for z,y in((.27,1.02),(.29,1.10),(.38,1.12),(.50,1.05))],(.10,.09,.085),1,0);from kit import smooth;m.a.append(smooth(q.arr(),50))
    for x,k in((-.49,1.1),(-.31,2.3)):   # two clocks before the driver, small ones and a radio in the middle
        m.tube((x,1.075,.262),(x,1.075,.285),.072,CH,3,0,18,cap=True);m.tube((x,1.075,.258),(x,1.075,.27),.064,(.03,.03,.035),1,0,18,cap=True)
        for j in range(9):a=-.6+j*.55;m.box((x+.052*math.cos(a),1.075+.052*math.sin(a),.2565),(.010,.010,.002),(.95,.95,.9),8)
        m.box((x+.02*math.cos(k),1.075+.02*math.sin(k),.255),(.045,.006,.002),(.95,.25,.08),8,0,Rm(0,0,k))
    m.box((.0,1.03,.262),(.24,.075,.02),(.05,.05,.05),1);m.box((.0,1.035,.25),(.13,.035,.004),(.25,.75,.60),8)
    for x in(-.09,.09):m.tube((x,1.03,.245),(x,1.03,.262),.017,CH,3,0,10,cap=True)
    for x in(.30,.56):
        m.box((x,1.03,.262),(.15,.09,.012),(.04,.04,.04),1)
        for j in range(4):m.box((x,1.0+j*.02,.254),(.13,.006,.006),(.22,.22,.22),1)
def dress(m,W1,DK,GR,CH):
    """what makes it a working beach four-by-four: canvas roof with a loaded rack, bull bar, mudflaps, lamps in rings, doors, plates"""
    import kit as K;from kit import smooth;TN=(.50,.44,.32);BK=(.05,.05,.055)
    q=M();q.loft([[(-.72,1.80+e*.3,z),(-.66,1.88+e,z),(-.30,1.93+e,z),(.30,1.93+e,z),(.66,1.88+e,z),(.72,1.80+e*.3,z)] for z,e in((.30,-.05),(.18,0),(-.80,.02),(-1.70,0),(-1.80,-.05))],W1,3,1,False);m.a.append(smooth(q.arr(),50))
    m.quad((-.70,1.79,.30),(.70,1.79,.30),(.70,1.79,-1.78),(-.70,1.79,-1.78),TN,1)
    for s in(-1,1):
        m.tube((s*.68,1.02,-1.74),(s*.69,1.82,-1.72),.035,W1,3,1,7);m.tube((s*.73,1.80,.25),(s*.73,1.80,-1.74),.018,DK,3,0,5)
        # doors: shut lines, a handle, hinges; a thin cream line follows the body
        for z,y0,y1 in((.20,.50,.99),(-.74,.50,.86)):
            for a,b in zip(np.linspace(y0,y1,7)[:-1],np.linspace(y0,y1,7)[1:]):m.quad((s*(wid(z,a)+.003),a,z-.007),(s*(wid(z,a)+.003),a,z+.007),(s*(wid(z,b)+.003),b,z+.007),(s*(wid(z,b)+.003),b,z-.007),BK,1)
        m.quad((s*(wid(0,.50)+.003),.497,.20),(s*(wid(0,.50)+.003),.497,-.74),(s*(wid(0,.51)+.003),.511,-.74),(s*(wid(0,.51)+.003),.511,.20),BK,1)
        m.box((s*(wid(-.6,.78)+.018),.78,-.60),(.022,.026,.15),CH,3);m.box((s*(wid(-.6,.78)+.004),.78,-.60),(.010,.06,.19),BK,1)
        for y in(.62,.84):m.box((s*(wid(.2,y)+.008),y,.225),(.02,.045,.075),DK,1)
        Z=np.linspace(-.66,.62,15)
        for a,b in zip(Z[:-1],Z[1:]):m.quad((s*(wid(a,.70)+.003),.690,a),(s*(wid(b,.70)+.003),.690,b),(s*(wid(b,.71)+.003),.712,b),(s*(wid(a,.71)+.003),.712,a),(.93,.88,.74),1)
        for zc in(1.22,-1.22):m.box((s*.82,.27,zc-.56),(.24,.30,.025),BK,1)
        # lamps: chrome ring, glass, small amber above; clusters behind
        m.lathe([(.10,0),(.15,.0),(.155,.03),(.13,.045)],CH,16,0,18) if 0 else None
        A=np.linspace(0,2*math.pi,19)
        for a,b in zip(A[:-1],A[1:]):f=lambda t,r,z:(s*.47+r*math.cos(t),.78+r*math.sin(t),z);m.quad(f(a,.155,1.79),f(b,.155,1.79),f(b,.115,1.825),f(a,.115,1.825),CH,16)
        m.ball((s*.47,.78,1.80),.105,(1,1,.95),15,0,12,.105);m.tube((s*.72,.83,1.60),(s*.72,.83,1.70),.052,(.98,.50,.08),15,0,10,cap=True)
        m.box((s*.725,.80,-1.815),(.15,.34,.05),DK,1)
        for y,c in((.91,(.98,.50,.08)),(.81,(.92,.05,.05)),(.70,(.92,.05,.05)),(.655,(.95,.95,.92))):m.box((s*.725,y,-1.845),(.125,.08 if c[0]<.95 or c[1]>.6 else .075,.02),c,23)
        # bull bar and mirrors
        m.tube((s*.34,.50,1.98),(s*.34,.98,1.96),.028,DK,3,0,7);m.tube((s*.34,.98,1.96),(s*.30,1.03,1.93),.028,DK,3,0,7);m.tube((s*.62,.50,1.98),(s*.34,.78,1.99),.022,DK,3,0,6);m.tube((s*.22,.86,2.0),(s*.22,.86,2.06),.075,DK,1,0,12,cap=True);m.tube((s*.22,.86,2.055),(s*.22,.86,2.068),.062,(1,1,.90),15,0,12,cap=True)
        # wipers on the glass, louvres in the bonnet
        m.tube((s*.10,1.09,.50),(s*.42,1.30,.40),.009,BK,1,0,4)
        for k in range(5):m.box((s*.36,1.055-.010*k,.72+.10*k),(.24,.016,.022),BK,1)
    m.tube((-.34,1.03,1.95),(.34,1.03,1.95),.028,DK,3,0,7);m.tube((-.34,.76,1.99),(.34,.76,1.99),.022,DK,3,0,6);m.box((0,.52,2.0),(1.66,.17,.10),BK,1);m.box((0,.52,2.06),(.34,.12,.06),GR,3)
    for s in(-1,1):m.box((s*.60,.50,2.06),(.14,.07,.03),(.95,.95,.90),15);m.box((s*.66,.50,-1.99),(.22,.06,.02),(.92,.06,.05),23)
    m.quad((-.64,1.05,.465),(.64,1.05,.465),(.60,1.54,.265),(-.60,1.54,.265),(.62,.74,.78),2) if 0 else None
    m.box((0,.52,-1.95),(1.62,.16,.12),BK,1);m.tube((-.52,.38,-1.80),(-.52,.36,-2.08),.035,GR,3,0,8);m.tube((.80,1.02,.62),(.80,1.86,.30),.035,BK,1,0,8);m.tube((.80,1.86,.30),(.80,1.90,.40),.05,BK,1,0,8,cap=True)
    # the rack, and what is tied on it
    for z in(.10,-.55,-1.20,-1.70):
        m.tube((-.70,2.00,z),(.70,2.00,z),.016,DK,3,0,5)
        for s in(-1,1):m.tube((s*.70,1.86,z),(s*.70,2.16,z),.016,DK,3,0,5)
    for y in(2.00,2.16):
        for s in(-1,1):m.tube((s*.70,y,.10),(s*.70,y,-1.70),.016,DK,3,0,5)
        for z in(.10,-1.70):m.tube((-.70,y,z),(.70,y,z),.016,DK,3,0,5)
    q=M();r=np.random.default_rng(4);T=np.linspace(0,math.pi,9)
    q.loft([[(.50*w*math.cos(t),2.02+(.27*h+.02*r.normal())*math.sin(t)**.7,z) for t in T] for z,w,h in((-.42,.80,.55),(-.50,1.,.92),(-.85,1.04,1.0),(-1.20,1.0,.96),(-1.50,1.02,.90),(-1.60,.82,.5))],TN,1,0,False);m.a.append(smooth(q.arr(),70))
    for z in(-.72,-1.32):
        for a,b in zip(T[:-1],T[1:]):f=lambda t:(.525*math.cos(t),2.02+.30*math.sin(t)**.7,z);m.tube(f(a),f(b),.012,(.85,.30,.10),1,0,4)
    m.box((-.40,2.15,-.12),(.44,.26,.32),(.42,.25,.14),1);m.box((-.40,2.15,-.12),(.46,.04,.34),(.75,.62,.30),1);m.box((.16,2.15,-.10),(.20,.28,.34),(.62,.14,.10),1);m.box((.44,2.15,-.10),(.20,.28,.34),(.16,.30,.18),1)
    for s in(-1,1):m.tube((s*.30,1.99,.34),(s*.30,1.99,.40),.07,DK,1,0,12,cap=True);m.tube((s*.30,1.99,.395),(s*.30,1.99,.41),.058,(1,1,.90),15,0,12,cap=True)
    # names and numbers
    m.box((0,1.84,-1.80),(1.30,.17,.03),W1,3,1);K.sign(m,'@jname',(0,1.84,-1.818),1.24,.15,math.pi,mat=38);m.box((0,1.86,.315),(1.16,.14,.02),W1,3,1);K.sign(m,'@jname',(0,1.86,.328),1.10,.13,0,mat=38)
    m.box((-.05,.53,-2.018),(.50,.13,.012),BK,1);K.sign(m,'@jplate',(-.05,.53,-2.026),.48,.115,math.pi,mat=38);K.sign(m,'@jplate',(0,.52,2.092),.46,.11,0,mat=38)
def wheel():   # centred, axle along x
    from kit import smooth
    m=M();R=.42;T=(.055,.055,.058);ST=(.72,.72,.70)
    q=M();q.lathe([(R*.58,-.13),(R*.80,-.150),(R*.95,-.140),(R*.985,-.10),(R*.985,.10),(R*.95,.140),(R*.80,.150),(R*.58,.13)],T,1,0,26);m.a.append(smooth(q.arr(),50))
    for s in(-1,1):
        m.lathe([(R*.60,s*.13),(R*.56,s*.125),(R*.53,s*.06),(R*.34,s*.05),(R*.27,s*.085),(R*.13,s*.09),(R*.12,s*.125),(.001,s*.13)],ST,3,0,20)
        for k in range(8):a=k*math.pi/4;c=np.array([R*.43*math.cos(a),s*.058,R*.43*math.sin(a)]);m.tube(c-(0,.006,0),c+(0,.006,0),.028,(.03,.03,.03),1,0,8,cap=True)
        for k in range(5):a=k*2*math.pi/5;c=np.array([R*.20*math.cos(a),s*.09,R*.20*math.sin(a)]);m.tube(c-(0,.02,0),c+(0,.02,0),.013,(.35,.35,.36),3,0,6,cap=True)
    for k in range(24):
        a=k*2*math.pi/24
        for j,(y,w) in enumerate(((-.105,.07),(-.035,.055),(.035,.055),(.105,.07))):b=a+(j%2)*math.pi/24;m.box(((R+.002)*math.cos(b),y,(R+.002)*math.sin(b)),(.032,w,.058),(.040,.040,.043),1,0,Rm(-b),'XyYzZ')
    a=m.arr().copy();a[:,[0,1]]=a[:,[1,0]]*(1,-1);a[:,[3,4]]=a[:,[4,3]]*(1,-1);return a

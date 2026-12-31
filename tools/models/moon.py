# the ambulance after the photographs of the owner of the game: a silver long van, white lettering on the dark panes, red and blue on the doors, chrome guards. front = +z, left = +x
import math,json,numpy as np,kit as K,triangle
from kit import M,Rm,smooth
from shapely.geometry import Polygon,Point,box,MultiPolygon
from shapely.ops import unary_union
pi=math.pi;SV=(.635,.64,.655);GL=(.018,.021,.026);BK=(.035,.035,.038);CH=(.52,.53,.55);RD=(.86,.05,.035);BL=(.045,.105,.50);W1=(.97,.97,.98);GAP=(.10,.10,.105)
TX=json.load(open('/home/claude/kk/ambu_text.json'))
T_=((-2.36,1.90),(-2.31,1.935),(-2.0,1.965),(0,1.985),(.85,1.972),(1.12,1.93),(1.30,1.835),(1.98,1.265),(2.09,1.19),(2.20,1.085),(2.26,.99),(2.30,.88))
top=lambda z:float(np.interp(z,[p[0] for p in T_],[p[1] for p in T_]));R_=lambda z:float(np.interp(z,(1.0,1.3,2.1,2.3),(.085,.055,.055,.03)))
def fac(y):u=min(max((y-1.02)/.85,0),1);d=max(0,(.55-y)/.3);return(1-.105*u**1.5)*(1-.03*d*d)
def W(z):
    if z>1.3:t=min((z-1.3)/1.15,.999);return .87*(1-t**2.8)**(1/2.8)
    if z<-2.0:t=min((-2.0-z)/.62,1);return .87*(1-t**2.6*.22)
    return .87
X=lambda y,z:W(z)*fac(y)
def lean(p):   # the back leans forward above the belt
    p=np.array(p,float);k=np.clip((-1.9-p[...,2])/.46,0,1)*np.clip((p[...,1]-1.05)/.9,0,1)**1.4*.13;p[...,2]+=k;return p
def tedge(z):return top(z)-.045
def side(z,y,o=0.,s=1):
    x=X(y,z);e=1e-3;dy=(X(y+e,z)-X(y-e,z))/(2*e);dz=(X(y,z+e)-X(y,z-e))/(2*e);n=np.array((1,-dy,-dz));n/=np.linalg.norm(n);p=np.array((x,y,z))+n*o;p[0]*=s;n[0]*=s;return p,n
def fz(x,y):
    q=min(abs(x)/(.87*fac(y)),.999);z=1.3+1.15*(1-q**2.8)**(1/2.8);ys=[p[1] for p in T_[::-1]];zs=[p[0] for p in T_[::-1]]
    return min(z,2.30,float(np.interp(y,ys,zs)) if y>.88 else 2.30)
def front(x,y,o=0.,s=1):
    e=4e-3;z=fz(x,y);dx=(fz(x+e,y)-fz(x-e,y))/(2*e);dy=(fz(x,y+e)-fz(x,y-e))/(2*e);n=np.array((-dx,-dy,1.));n/=np.linalg.norm(n);return np.array((x,y,z))+n*o,n
def roof(x,z,o=0.,s=1):
    f=lambda x,z:top(z)-.045*(x/max(X(tedge(z)-R_(z),z)-R_(z),.1))**2;e=1e-3;n=np.array((-(f(x+e,z)-f(x-e,z))/(2*e),1.,-(f(x,z+e)-f(x,z-e))/(2*e)));n/=np.linalg.norm(n);return np.array((x,f(x,z),z))+n*o,n
def back(x,y,o=0.,s=1):return np.array((x,y,-2.362-o)),np.array((0.,0,-1))
def geoms(g):return[q for q in(g.geoms if hasattr(g,'geoms') else[g]) if q.geom_type=='Polygon' and q.area>2e-7]
def lay(m,g,fn,col,mt,o,s=1,a=None,sl=0):   # a flat drawing laid on a face of the body
    if a is None and fn is side:g=g.segmentize(.06)
    for p in geoms(g):
        p=p.buffer(0)
        for p in geoms(p):
            V=[];S=[];H=[]
            for j,r in enumerate([p.exterior]+list(p.interiors)):
                c=list(r.coords)[:-1];k=len(V);n=len(c);V+=c;S+=[(k+i,k+(i+1)%n) for i in range(n)]
                if j:H.append(Polygon(r).representative_point().coords[0])
            d=dict(vertices=np.array(V),segments=np.array(S))
            if H:d['holes']=np.array(H)
            t=triangle.triangulate(d,'p' if a is None else f'pqa{a}');P=[fn(u,v,o,s) for u,v in t['vertices']];q=lean([w[0] for w in P]);n=np.array([w[1] for w in P])
            I=t['triangles'];A,B,C=q[I[:,0]],q[I[:,1]],q[I[:,2]];f=(np.cross(B-A,C-A)*n[I[:,0]]).sum(1)<0;I=I.copy();I[f]=I[f][:,[0,2,1]]
            m.raw(q[I].reshape(-1,3),n[I].reshape(-1,3),0,col,mt,sl)
P_=lambda n:unary_union([Polygon(p['o'],p['h']).buffer(0) for p in TX[n]])
rr=lambda x0,y0,x1,y1,r:box(min(x0,x1)+r,min(y0,y1)+r,max(x0,x1)-r,max(y0,y1)-r).buffer(r,quad_segs=5)
zy=lambda *q:Polygon([(2.6-x/400,2.1-y/400) for x,y in q])
def line(q,w):
    from shapely.geometry import LineString
    return LineString([(2.6-x/400,2.1-y/400) for x,y in q]).buffer(w/2,cap_style=2)
def word(t,font,h,x0,y0,it=0.,sx=1.):   # lettering from a font: height of a capital h, left end x0, foot y0
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen as RP
    f=TTFont(font);G=f.getGlyphSet();cm=f.getBestCmap();from fontTools.pens.boundsPen import BoundsPen;bp=BoundsPen(G);G[cm[ord('H')]].draw(bp);k=h/bp.bounds[3];x=0;out=[]
    for ch in t:
        g=G[cm[ord(ch)]];pen=RP(G);g.draw(pen);cs=[];c=[]
        for op,a in pen.value:
            if op=='moveTo':c=[a[0]]
            elif op=='lineTo':c.append(a[0])
            elif op=='qCurveTo':
                A=list(a);p0=c[-1]
                for i in range(len(A)-1):
                    c1=A[i];p1=A[i+1] if i==len(A)-2 else((A[i][0]+A[i+1][0])/2,(A[i][1]+A[i+1][1])/2)
                    for u in(.33,.67,1):c.append(tuple((1-u)**2*p0[j]+2*u*(1-u)*c1[j]+u*u*p1[j] for j in(0,1)))
                    p0=p1
            elif op=='curveTo':
                p0=c[-1];c+=[tuple((1-u)**3*p0[j]+3*u*(1-u)**2*a[0][j]+3*u*u*(1-u)*a[1][j]+u**3*a[2][j] for j in(0,1)) for u in(.25,.5,.75,1)]
            elif op in('closePath','endPath') and len(c)>2:cs.append(c)
        q=None
        for c in cs:
            z=Polygon(c).buffer(0);q=z if q is None else q.symmetric_difference(z)
        if q is not None:
            from shapely.affinity import affine_transform;out.append(affine_transform(q,[k*sx,k*it,0,k,x0+x*k*sx,y0]))
        x+=g.width
    return unary_union(out).simplify(.0004)
FN='/usr/share/fonts/truetype/';F1=FN+'liberation/LiberationSans-Bold.ttf'
def flip(g,c):from shapely.affinity import scale;return scale(g,-1,1,origin=(c,0))
FW=Polygon([(1.30,1.70),(1.18,1.765),(.725,1.778),(.755,1.62),(.862,1.352),(1.70,1.268),(1.62,1.40),(1.46,1.555)]).buffer(-.02).buffer(.02)
RW=zy((825,130),(1865,128),(1875,345),(925,345),(885,325),(862,285),(840,220)).buffer(-.04).buffer(.04)
WS=Polygon([(-.655,1.965),(.655,1.965),(.595,1.345),(-.595,1.345)]).buffer(-.03).buffer(.03)
GT=rr(-.728,.600,.728,1.905,.05);GW=rr(-.700,1.340,.700,1.870,.06)
LN_=(.80,.80,.78);HG=(0,1.905,-2.25)
def upper(m,ST,Y0,lo):   # one skin with holes where the panes are; inside a pale lining
    e=lambda z:tedge(z)-R_(z);xe=lambda z:X(e(z),z)-R_(z)
    sd=Polygon([(z,e(z)) for z in ST]+[(z,Y0) for z in ST[::-1]]);tp=Polygon([(xe(z),z) for z in ST]+[(-xe(z),z) for z in ST[::-1]])
    A=[(sd.difference(unary_union([FW,RW])),side,(-1,1)),(tp.difference(WS),roof,(1,))]
    for g,f,S in A:
        for s in S:
            lay(m,g,f,SV,3,0,s,.004)
            i=g.intersection(box(-2.3,.5,1.70,3) if f is side else box(-1,-2.3,1,1.33));lay(m,i,f,(.56,.57,.59) if f is side else (.075,.075,.08),3 if f is side else 1,-.022,s,.02)
    for s in(-1,1):   # the round edge along the roof
        q=M();n=6;L=[]
        for z in ST:
            r=R_(z);x1=X(e(z),z);L.append([tuple(lean((s*(x1-r+r*math.cos(a)),e(z)+r*math.sin(a),z))) for a in np.linspace(0,pi/2,n+1)])
        q.loft(L,SV,3,0,False);a=smooth(q.arr(),50).reshape(-1,3,14).copy();nn=np.cross(a[:,1,:3]-a[:,0,:3],a[:,2,:3]-a[:,0,:3]);o=np.array((s*1.,1.,0));f=(nn*o).sum(1)<0;a[f]=a[f][:,[0,2,1]];g=a[:,:,3:6];b=(g*o).sum(2)<0;g[b]*=-1;m.a.append(a.reshape(-1,14))
        q=M();q.loft([[tuple(np.array(p)-np.array((s*.02,.02,0))) for p in l] for l in L[:-14]],(.08,.08,.085),1,0,False);m.a.append(smooth(q.arr(),50))
LB=(.155,.155,.163);ST_=(.66,.66,.64);CX=-.38   # black leather, its white thread; the cot stands on the right side of the van
def rb(m,c,d,col=LB,mt=23,e=.22,R=None,nu=16,nv=8):   # a padded slab: a box whose edges are all round
    f=lambda t:np.sign(t)*np.abs(t)**e;U=np.linspace(0,2*pi,nu+1)+pi/nu;V=np.linspace(-pi/2,pi/2,nv+1);G=[]
    for v in V:G.append([np.array((d[0]/2*f(math.cos(v))*f(math.cos(u)),d[1]/2*f(math.sin(v)),d[2]/2*f(math.cos(v))*f(math.sin(u)))) for u in U])
    q=M()
    for a in range(nv):
        for b in range(nu):
            P=[G[a][b],G[a+1][b],G[a+1][b+1],G[a][b+1]]
            for t in((0,1,2),(0,2,3)):
                k=[P[w] for w in t];n=np.cross(k[1]-k[0],k[2]-k[0])
                if np.linalg.norm(n)<1e-9:continue
                if n@(k[0]+k[1]+k[2])<0:k=[k[0],k[2],k[1]]
                q.raw(k,tuple(sum(k)),0,col,mt)
    a=smooth(q.arr(),62).copy();w=(a[:,3:6]*a[:,:3]).sum(1)<0;a[w,3:6]*=-1
    if R is not None:R=np.array(R);a[:,:3]=a[:,:3]@R.T;a[:,3:6]=a[:,3:6]@R.T
    a[:,:3]+=np.array(c);m.a.append(a)
def path(m,P,r,c,mt=1,n=5):[m.tube(tuple(a),tuple(b),r,c,mt,0,n) for a,b in zip(P[:-1],P[1:])]
def armchair(m,x,s):   # a front seat: high back in one piece with its head rest, thread along every seam, the belt over it. s: side of the door
    global LB;K_=LB;LB=(.21,.21,.22);L=Rm(-.20,0,0);b=lambda u,v,w:tuple(np.array((x,.86,.63))+np.array(L)@np.array((u,v,w)))
    rb(m,(x,.80,.92),(.50,.16,.50),LB,e=.26);rb(m,(x,.815,1.03),(.36,.155,.24),LB,e=.35);[rb(m,(x+k*.21,.835,.92),(.10,.15,.46),LB,e=.45) for k in(-1,1)]
    rb(m,b(0,.27,0),(.48,.58,.12),LB,e=.26,R=L);[rb(m,b(k*.20,.26,.035),(.10,.50,.12),LB,e=.45,R=L) for k in(-1,1)];rb(m,b(0,.66,-.005),(.30,.30,.105),LB,e=.34,R=L);rb(m,b(0,.30,.03),(.30,.40,.09),LB,e=.3,R=L)
    for k in(-1,1):
        path(m,[b(k*.150,v,.074) for v in(.08,.25,.45)]+[b(k*.115,.55,.066),b(k*.105,.66,.054),b(k*.10,.76,.050)],.0022,ST_,1,4)
        path(m,[(x+k*.155,.884,z) for z in(.76,.9,1.05)]+[(x+k*.155,.862,1.14)],.0022,ST_,1,4)
    path(m,[b(-.15,.30,.080),b(.15,.30,.080)],.0022,ST_,1,4);path(m,[b(-.112,.53,.066),b(.112,.53,.066)],.0022,ST_,1,4);path(m,[(x-.15,.893,.93),(x+.15,.893,.93)],.0022,ST_,1,4)
    P=[np.array(b(s*.17,.62,.075)),np.array(b(s*.14,.30,.100)),np.array(b(-s*.06,.06,.10))]
    for p,q in zip(P[:-1],P[1:]):m.quad(tuple(p-(.022,0,0)),tuple(p+(.022,0,0)),tuple(q+(.022,0,0)),tuple(q-(.022,0,0)),(.075,.075,.08),1)
    m.box((x-s*.262,.86,.80),(.030,.10,.05),BK,1);m.box((x-s*.262,.915,.80),(.026,.014,.040),(.85,.05,.03),1);m.box((x,.68,.90),(.44,.14,.42),BK,1);LB=K_
def rowseat(m,x,w,hr):   # second row: straight backs with a seam round them, head rests on two steel pins
    rb(m,(x,.865,.40),(w,.14,.44),e=.24);L=Rm(-.13,0,0);b=lambda u,v,z:tuple(np.array((x,.90,.20))+np.array(L)@np.array((u,v,z)))
    rb(m,b(0,.25,0),(w,.54,.11),e=.20,R=L);k=w/2-.03
    path(m,[b(-k,.03,-.0555),b(-k,.475,-.0555),b(k,.475,-.0555),b(k,.03,-.0555)],.0022,(.20,.20,.20),1,4);m.box((x,.71,.36),(w-.06,.19,.34),BK,1)
    for u in hr:
        rb(m,b(u,.645,0),(.27,.17,.10),e=.34,R=L);[m.tube(b(u+t,.50,0),b(u+t,.60,0),.006,CH,16,0,6) for t in(-.06,.06)]
    for t in(-1,1):m.box((x+t*(w/2+.005),.83,.27),(.03,.16,.16),(.07,.07,.075),1)
def inside(m):
    AL=(.44,.45,.46);AH=(.70,.71,.72);DP=(.16,.16,.17);SL=(.60,.61,.63)
    # floor: chequered aluminium behind, a black mat with studs between bench and cot
    m.box((0,.60,-.80),(1.50,.03,3.05),AL,1);m.box((0,.66,1.22),(1.44,.03,1.05),(.05,.05,.052),1);m.box((0,.63,.72),(1.44,.09,.02),BK,1)
    n=0
    for i,z in enumerate(np.arange(-2.30,.0,.052)):
        for j,x in enumerate(np.arange(-.72,.73,.052)):
            if -.74<x<-.04 and z>-2.24 or -.05<x<.32 and -1.86<z<-.30 or x>.36 and z>-1.20:continue
            a=(.5 if (i+j)%2 else -.5);u,v=math.cos(a)*.020,math.sin(a)*.020;p,q=-v*.22,u*.22;m.quad((x-u-p,.6165,z-v-q),(x+u-p,.6165,z+v-q),(x+u+p,.6165,z+v+q),(x-u+p,.6165,z-v+q),AH,1);n+=1
    m.box((.135,.622,-1.08),(.37,.016,1.56),(.06,.06,.064),1);m.box((.135,.634,-1.08),(.30,.004,1.50),(.085,.085,.09),1)
    for z in np.arange(-1.80,-.34,.058):
        for x in(.05,.108,.166,.224):m.box((x,.638,z),(.030,.006,.030),(.17,.17,.18),1)
        for x in(-.028,.298):m.box((x,.638,z),(.045,.010,.030),(.24,.24,.25),1)
    m.box((0,.600,-2.335),(1.40,.05,.05),(.70,.71,.73),3)
    # walls: black panels below, the silver of the body above and between the panes
    for s in(-1,1):
        m.box((s*.752,.86,-.75),(.02,.50,3.05),DP,1);m.box((s*.748,1.14,-.75),(.03,.10,3.05),SL,3);m.box((s*.70,.70,-1.285),(.10,.22,.86),DP,1)
        m.box((s*.735,1.105,-.75),(.012,.012,3.0),(.10,.10,.105),1)
    # ---- the bench along the left side, three cushions in one skin
    rb(m,(.525,.895,-.93),(.43,.13,1.60),e=.16,nu=28);LQ=Rm(0,0,-.13);bq=lambda v,z,w=0:tuple(np.array((.672,.93,z))+np.array(LQ)@np.array((w,v,0)));rb(m,bq(.245,-.93),(.11,.52,1.60),e=.18,R=LQ,nu=28)
    for z in(-1.46,-.93,-.40):path(m,[(.318,.955,z),(.45,.9612,z),(.60,.9612,z)],.0022,(.30,.30,.29),1,4);path(m,[bq(.05,z,-.0562),bq(.25,z,-.0562),bq(.46,z,-.055)],.0022,ST_,1,4)
    path(m,[(.322,.944,-1.70),(.322,.944,-.16)],.0024,ST_,1,4);path(m,[(.34,.945,-1.722),(.62,.945,-1.722)],.0024,ST_,1,4);path(m,[bq(.03,-1.722,-.045),bq(.25,-1.728,-.045),bq(.47,-1.715,-.045)],.0024,ST_,1,4)
    m.box((.345,.735,-.72),(.03,.25,1.12),LB,1);m.box((.345,.74,-.72),(.034,.012,1.10),(.09,.09,.09),1)
    q=M();A=np.linspace(0,2*pi,21);q.loft([[(.545+r*math.cos(a),.765+r*math.sin(a),z) for a in A] for r,z in((.0005,-1.60),(.055,-1.594),(.10,-1.57),(.128,-1.53),(.138,-1.47),(.138,-.70),(.10,-.62),(.0005,-.60))],(.11,.11,.115),23,0,False);a=smooth(q.arr(),50);c=np.array((.545,.765,-1.1));w=((a[:,3:6]*(a[:,:3]-c)*(1,1,.35)).sum(1)<0);a=a.copy();a[w,3:6]*=-1;m.a.append(a)
    m.tube((.36,.62,-1.63),(.36,.84,-1.63),.013,BK,1,0,6);m.tube((.70,.62,-1.63),(.70,.84,-1.63),.013,BK,1,0,6);m.box((.53,.625,-1.63),(.36,.014,.05),BK,1);m.box((.69,.80,-1.74),(.10,.05,.06),(.42,.36,.24),3);m.tube((.69,.83,-1.74),(.70,.89,-1.77),.030,BK,1,0,10,cap=True)
    path(m,[(.69,.79,-1.76),(.66,.72,-1.80),(.60,.65,-1.82),(.54,.628,-1.80),(.50,.632,-1.74),(.52,.66,-1.67),(.58,.74,-1.63)],.010,(.05,.05,.05),1,6)
    m.box((.70,.99,-1.755),(.09,.24,.05),(.07,.07,.075),1);rb(m,(.70,.93,-1.76),(.12,.14,.06),(.07,.07,.075),1,.4)
    # ---- second row and the two in front, a tray between them
    rowseat(m,.50,.42,(0,));rowseat(m,-.355,.74,(-.17,))
    armchair(m,-.42,-1);armchair(m,.42,1)
    rb(m,(0,.80,.86),(.31,.16,.50),(.17,.17,.18),23,.24);m.box((0,.886,.90),(.25,.022,.34),(.24,.245,.255),1);m.box((.035,.900,.95),(.17,.008,.22),(.29,.295,.305),1)
    for x,z in((-.07,.78),(.02,.775)):K_disc(m,np.array((x,.8985,z)),np.array((0,1.,0)),.036,(.02,.02,.02),1);path(m,[(x+.038*math.cos(a),.900,z+.038*math.sin(a)) for a in np.linspace(0,2*pi,13)],.004,(.14,.14,.15),1,4)
    # ---- the board in front of the driver
    q=M();q.loft([[(x,y,z) for y,z in((.70,1.62),(1.05,1.52),(1.165,1.50),(1.205,1.56),(1.215,1.70),(1.235,1.93))] for x in(-.70,-.35,0,.35,.70)],(.19,.193,.20),1,0,False);a=smooth(q.arr(),50);m.a.append(a)
    m.box((.01,1.03,1.510),(.30,.34,.03),(.10,.102,.108),1);m.box((.01,1.115,1.490),(.235,.125,.012),(.02,.02,.022),1);m.box((.01,1.118,1.482),(.205,.098,.006),(.10,.34,.40),15)
    for x in(-.10,.12):
        [m.box((x,1.205-k*.011,1.500),(.085,.004,.012),(.17,.17,.18),1) for k in range(3)]
    for x in(-.62,.62,.40):[m.box((x,1.165-k*.013,1.497),(.11,.005,.012),(.17,.17,.18),1) for k in range(4)]
    for x in(-.065,.01,.085):m.tube((x,.965,1.500),(x,.965,1.470),.021,(.16,.16,.17),1,0,12,cap=True);m.tube((x,.965,1.471),(x,.965,1.466),.012,(.55,.56,.58),3,0,10,cap=True)
    m.box((-.115,1.03,1.488),(.028,.020,.014),(.90,.06,.03),1);m.box((.01,.90,1.492),(.12,.045,.012),(.02,.02,.022),1);m.box((.15,.80,1.50),(.13,.045,.03),(.03,.03,.032),1);[m.box((.11+k*.04,.80,1.482),(.026,.026,.012),(.95,.10,.04) if k else (.10,.35,.90),15) for k in range(3)]
    m.box((-.17,.98,1.485),(.07,.12,.03),(.10,.10,.105),1);m.tube((-.17,.98,1.48),(-.175,1.07,1.375),.008,(.6,.6,.62),3,0,6);m.ball((-.175,1.078,1.368),.024,BK,1,0,8)
    path(m,[(.735,1.62,1.30),(.70,1.56,1.33),(.685,1.45,1.39),(.72,1.38,1.45)],.012,(.06,.06,.065),1,6)
    m.tube((-.40,.98,1.62),(-.40,1.16,1.43),.028,BK,1,0,8);m.box((0,1.835,1.27),(.24,.065,.02),BK,1);m.box((0,1.835,1.257),(.22,.050,.004),(.45,.50,.55),3)
    for s in(-1,1):m.box((s*.36,1.835,1.21),(.44,.015,.13),(.07,.07,.075),1)
    for s_ in(-1,1):   # inside of the front doors: black, with an arm rest and a handle
        lay(m,Polygon([(.70,.63),(.70,1.235),(1.40,1.235),(1.52,1.10),(1.52,.95),(1.18,.80),(.98,.63)]),side,(.17,.17,.18),1,-.034,s_,.02)
        rb(m,(s_*.775,1.02,.93),(.07,.055,.42),(.13,.13,.138),23,.3);m.box((s_*.795,1.12,1.10),(.012,.022,.10),(.50,.51,.53),3);m.box((s_*.765,1.055,1.06),(.05,.012,.10),(.03,.03,.032),1)
    # ---- black ceiling: lamps, the vents of the cooler, a seam
    for z,y in((-.85,1.922),(1.0,1.888)):rb(m,(0,y,z),(.21,.030,.085),(.05,.05,.052),1,.3);m.box((0,y-.015,z),(.155,.010,.050),(.95,.97,1.),15)
    rb(m,(0,1.895,.12),(1.06,.075,.17),(.05,.05,.052),1,.2)
    for x in(-.33,0,.33):[m.box((x,1.915-k*.013,.032),(.20,.004,.008),(.17,.17,.18),1) for k in range(4)]
    for z in(-1.45,-.30):path(m,[roof(x,z,-.026)[0] for x in np.linspace(-.66,.66,9)],.006,(.10,.10,.105),1,4)
    for s in(-1,1):path(m,[(s*.66,1.86,-.75),(s*.64,1.80,-.75),(s*.64,1.80,-.60),(s*.66,1.86,-.60)],.008,(.09,.09,.095),1,5)
    # ---- what the cot rolls on: a tray of steel, guides, castors, the catch with its red lever
    m.box((CX,.628,-1.15),(.60,.012,2.16),(.38,.39,.40),3)
    for s in(-1,1):m.box((CX+s*.30,.650,-1.15),(.010,.055,2.16),(.52,.53,.55),3);m.box((CX+s*.262,.735,-1.06),(.030,.050,1.98),(.055,.055,.06),1);m.box((CX+s*.279,.735,-1.06),(.004,.016,1.98),(.62,.63,.65),3);[m.tube((CX+s*.262,.63,z),(CX+s*.262,.72,z),.012,(.80,.05,.04),1,0,6) for z in(-1.72,-.40)]
    for z in(-1.98,-1.2,-.25):m.tube((CX-.25,.735,z),(CX+.25,.735,z),.011,CH,16,0,6)
    for s in(-1,1):
        for z in(-2.06,-.22):
            m.tube((CX+s*.225-.015,.700,z),(CX+s*.225+.015,.700,z),.062,(.13,.17,.30),3,0,16,cap=True);m.tube((CX+s*.225-.018,.700,z),(CX+s*.225+.018,.700,z),.036,(.80,.81,.84),3,0,12,cap=True);m.box((CX+s*.225,.745,z),(.05,.02,.05),(.20,.20,.21),3)
    m.box((CX,.675,-2.10),(.20,.075,.05),(.50,.51,.53),3)
    for k in range(6):m.box((CX-.075+k*.030,.690,-2.127),(.0155,.034,.004),(.95,.76,.05) if k%2 else (.03,.03,.03),1)
    path(m,[(CX,.665,-2.12),(CX+.01,.650,-2.17),(CX-.02,.640,-2.215),(CX-.055,.632,-2.235)],.011,(.90,.05,.04),1,7)
    # ---- oxygen: a tall cylinder in its black cover with a silver shoulder, clamp, gauge, the blue-green bottle, the thin green pipe
    ox,oz=.105,.00;q=M();A=np.linspace(0,2*pi,21);sec=lambda r,y:[(ox+r*math.cos(a),y,oz+r*math.sin(a)) for a in A]
    for P,c,mt in(([(.070,.62),(.074,.63),(.074,.95),(.076,1.10),(.076,1.24)],(.155,.155,.163),23),([(.077,1.24),(.077,1.28),(.064,1.315),(.040,1.345),(.024,1.36)],(.55,.56,.57),3)):q=M();q.loft([sec(r,y) for r,y in P],c,mt,0,False);a=smooth(q.arr(),50).copy();w=((a[:,3:6]*(a[:,:3]-(ox,1.0,oz))*(1,.1,1)).sum(1)<0);a[w,3:6]*=-1;m.a.append(a)
    for y,r in((.64,.082),(.93,.081)):m.tube((ox,y-.014,oz),(ox,y+.014,oz),r,(.58,.59,.60),3,0,18)
    m.tube((ox,1.355,oz),(ox,1.42,oz),.016,(.66,.64,.58),3,0,10);m.tube((ox-.028,1.385,oz),(ox+.034,1.385,oz),.013,(.70,.69,.64),3,0,8);m.tube((ox,1.42,oz-.03),(ox,1.42,oz+.02),.014,(.70,.69,.64),3,0,8)
    m.tube((ox-.012,1.475,oz-.020),(ox-.012,1.475,oz+.004),.031,CH,16,0,16,cap=True);K_disc(m,np.array((ox-.012,1.475,oz-.0215)),np.array((0,0,-1.)),.026,(.93,.94,.92),1);m.box((ox-.006,1.482,oz-.023),(.003,.020,.001),(.85,.05,.04),1);m.tube((ox-.004,1.43,oz-.045),(ox-.004,1.43,oz-.025),.018,(.85,.06,.06),1,0,10,cap=True)
    m.tube((ox,1.43,oz),(ox+.095,1.43,oz),.007,(.70,.69,.64),3,0,6);m.tube((ox+.095,1.43,oz),(ox+.095,1.56,oz),.010,(.80,.84,.86),3,0,8);m.tube((ox+.095,1.28,oz),(ox+.095,1.375,oz),.024,(.05,.50,.52),3,0,12,cap=True);m.tube((ox+.095,1.375,oz),(ox+.095,1.42,oz),.027,(.04,.40,.26),3,0,12,cap=True)
    P=[(ox+.08,1.40,oz-.03),(ox+.02,1.38,oz-.075),(ox-.05,1.40,oz-.06),(ox-.03,1.43,oz-.04),(ox+.05,1.41,oz-.07),(ox+.10,1.34,oz-.05),(ox+.05,1.22,oz-.085),(ox-.04,1.14,oz-.09),(ox-.14,1.02,oz-.13),(ox-.24,.96,oz-.20)];path(m,P,.0035,(.25,.75,.55),1,4)
def body(m,lo=0):
    ST=np.r_[np.linspace(-2.36,-2.0,5 if lo else 8),np.linspace(-1.7,.7,3 if lo else 6),np.linspace(.85,1.3,4 if lo else 8),np.linspace(1.45,1.98,3 if lo else 6),np.linspace(2.02,2.30,5 if lo else 14)];Y0=.80;NS,NA=(5,3) if lo else(9,6)
    def sec(z):
        r=R_(z);e=tedge(z);ys=np.linspace(Y0,e-r,NS);q=[(X(y,z),y) for y in ys];x1=q[-1][0];q+=[(x1-r+r*math.cos(a),e-r+r*math.sin(a)) for a in np.linspace(0,pi/2,NA+1)[1:]];xe=x1-r
        q+=[(xe*k,top(z)-.045*k*k) for k in((.5,0) if lo else(.8,.55,.28,0))];return[(x,y,z) for x,y in q]+[(-x,y,z) for x,y in q[-2::-1]]
    if lo:
        q=M();G=[sec(z) for z in ST];q.loft([[tuple(lean(p)) for p in g] for g in G],SV,3,0,False);a=smooth(q.arr(),40);t=a.reshape(-1,3,14).copy()
        n=np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]);c=t[:,:,:3].mean(1)-np.array((0,1.1,0));c[:,2]*=.25;f=(n*c).sum(1)<0;t[f]=t[f][:,[0,2,1]]
        g=t[:,:,3:6];c2=np.repeat(c[:,None],3,1);w=(g*c2).sum(2)<0;g[w]*=-1;t[:,:,3:6]=g;m.a.append(t.reshape(-1,14))
    else:upper(m,ST,Y0,lo);inside(m)
    A=[(1.285,.345,.405),(-1.285,.345,.395)];lowr=box(-2.355,.27,2.29,Y0+.004).difference(unary_union([Point(z,y).buffer(r,quad_segs=6 if lo else 14) for z,y,r in A])).difference(box(-2.4,.2,-2.0,.40))
    for s in(-1,1):lay(m,lowr,side,SV,3,0,s,.03 if lo else .006)
    bp=Polygon([(-X(y,-2.36),y) for y in np.linspace(.40,1.80,12)]+[(X(y,-2.36),y) for y in np.linspace(1.80,.40,12)]).union(box(-.70,1.7,.70,1.872))
    if lo:lay(m,bp,back,SV,3,-.002)
    else:lay(m,bp.difference(GT.buffer(.004)),back,SV,3,-.002,1,.01);lay(m,bp.difference(GT.buffer(.004)),back,LN_,1,-.03,1,.02)
    xs=np.linspace(.27,.88,8);lay(m,Polygon([(-X(y,2.298),y) for y in xs]+[(X(y,2.298),y) for y in xs[::-1]]),lambda x,y,o,s:(np.array((x,y,2.297)),np.array((0,0,1.))),SV,3,0)
    for z,y,r in A:      # the wells
        for s in(-1,1):
            n=8 if lo else 18;an=np.linspace(-.25,pi+.25,n+1)
            for a,b in zip(an[:-1],an[1:]):
                p=lambda x,a:(s*x,y+r*math.sin(a),z+r*math.cos(a));xo=lambda a:X(y+r*math.sin(a),z+r*math.cos(a));m.quad(p(.50,a),p(.50,b),p(xo(b),b),p(xo(a),a),BK,1,0,n=(0,-math.sin((a+b)/2),-math.cos((a+b)/2)));m.raw([(s*.50,y,z),p(.50,a),p(.50,b)],(s,0,0),0,(.02,.02,.022),1)
                if not lo:m.tube(p(xo(a)+.001,a),p(xo(b)+.001,b),.011,SV,3,0,6)
    m.box((0,.33,0),(1.02,.14,4.5),(.045,.045,.05),1)
def dress(m,lo=0,gate=None):
    d=lambda g,c,mt,o,s,a=None:lay(m,g,side,c,mt,o,s,a)
    for s in(-1,1):
        L=.004;fw=FW;rw=RW
        d(fw,GL if lo else(.16,.5,.5),3 if lo else 47,L-.004 if not lo else L,s,.02);d(rw,GL if lo else(.50,.5,.5),3 if lo else 47,L-.004 if not lo else L,s,.02)
        if lo:continue
        d(fw.buffer(.014).difference(fw.buffer(-.001)),BK,1,L-.001,s);d(rw.buffer(.012).difference(rw.buffer(-.001)),BK,1,L-.001,s)
        d(Polygon([(1.27,1.715),(1.17,1.757),(.735,1.768),(.755,1.69),(1.20,1.665)]),(.05,.05,.055),1,.016,s)      # rain guard
        for q in(((775,118),(715,430),(635,572)),((800,118),(780,300),(778,440),(787,728)),((1343,118),(1334,300),(1330,440),(1332,728)),((1325,396),(1862,396),(1862,433),(1325,433)),((1325,414),(1818,414)),((300,336),(252,470),(248,668),(372,668))):d(line(q,.007),GAP,1,.0035 if q[0][0]!=1343 else .006,s)
        f=rr(2.6-705/400,2.1-452/400,2.6-757/400,2.1-535/400,.025);d(f.difference(f.buffer(-.005)),GAP,1,.0035,s)
        d(rr(1.045,1.198,.855,1.10,.02),(.50,.50,.52),3,.003,s);d(rr(.535,1.232,.415,1.085,.03),(.50,.50,.52),3,.003,s)
        for z0,z1,y0,y1 in((1.040,.850,1.155,1.200),(.525,.482,1.090,1.225)):
            c=side((z0+z1)/2,(y0+y1)/2,.022,s)[0];m.box(c,(.035,abs(y1-y0)*.9,abs(z1-z0)),BK,1)
        for z,c_ in((.785,1),(-1.79,1)):                                                             # mud flaps
            m.box((s*.77,.30,z),(.17,.24,.018),BK,1)
        # ---- the lettering, traced from the photographs; on the right side every word is turned round its own middle
        for k,c,o in(('kal',W1,.0095),('ban',RD,.005),('num',BL,.005),('air',BL,.005),('moon',BL,.005)):
            g=P_(k)
            if s<0:b=g.bounds;g=flip(g,(b[0]+b[2])/2)
            d(g,c,1,o,s)
        U=lambda g,c:flip(g,c) if s>0 else g                                                          # words run from front to back on the left side
        w=word('AMBULANCE',F1,.031,0,1.070,.18,1.42);b=w.bounds;w=__import__('shapely.affinity',fromlist=['x']).translate(w,1.42-(b[0]+b[2])/2,0);d(U(w,1.42),RD,1,.005,s)
        # ---- round the clock: the sticker by the headlamp
        cz=1.825;tr=__import__('shapely.affinity',fromlist=['x']).translate;ct=lambda t,h,x,y,sx=1.,it=0:(lambda w:tr(w,x-(w.bounds[0]+w.bounds[2])/2,0))(word(t,AN,h,0,y,it,sx))
        disc=Point(cz+.012,.838).buffer(.098,quad_segs=12);st=unary_union([disc,rr(cz-.125,.735,cz+.125,.790,.012),rr(cz-.075+.03,.665,cz+.125,.745,.012),rr(cz-.125,.79,cz-.03,.90,.015)])
        d(U(st.buffer(.004),cz),(.45,.62,.85),1,.0045,s);d(U(st,cz),W1,1,.0055,s);rg=Point(cz+.022,.838).buffer(.086).difference(Point(cz+.022,.838).buffer(.074)).difference(box(cz-.2,.7,cz-.005,1.));d(U(rg,cz),RD,1,.0065,s)
        d(U(ct('24',.074,cz-.078,.808,1.05,.15),cz),(.05,.05,.07),1,.007,s);d(U(ct('7',.074,cz+.012,.790,1.05,.15),cz),RD,1,.007,s);d(U(ct('Emergency',.034,cz,.746,.95),cz),(.05,.05,.07),1,.007,s);d(U(ct('Services',.029,cz+.045,.690,.95),cz),RD,1,.007,s)
    # ---- in front
    ws=Polygon([(-.655,1.285),(.655,1.285),(.62,1.0),(-.62,1.0)])
    lay(m,WS,roof,GL if lo else(.045,.5,.5),3 if lo else 47,.004 if lo else 0,1,.02)
    if not lo:lay(m,WS.buffer(.014).difference(WS.buffer(-.022)),roof,BK,1,.003,1,.004)
    for s in(-1,1):
        L=Polygon([(s*.45,.70),(s*.47,.92),(s*.60,.955),(s*.775,.965),(s*.80,.74),(s*.70,.715)]);lay(m,L,front,(.80,.82,.84),3,.006,1,.004)
        if lo:continue
        lay(m,L.buffer(.008).difference(L),front,BK,1,.004,1,.004)
        for x,y,r in((.535,.825,.075),(.665,.83,.068)):
            p,n=front(s*x,y,.012);K_disc(m,p,n,r,(.40,.41,.43),3);K_disc(m,p+n*.004,n,r*.55,(1.,.98,.90),15)
        lay(m,Polygon([(s*.735,.755),(s*.735,.945),(s*.768,.945),(s*.785,.755)]),front,(.95,.62,.30),1,.009,1,.004)
        p,n=front(s*.60,.475,.004);K_disc(m,p,n,.075,BK,1);K_disc(m,p+n*.01,n,.050,CH,16);K_disc(m,p+n*.014,n,.030,(1.,.98,.90),15)
    g=lambda x0,y0,x1,y1,c,mt,o,r=.012:lay(m,rr(x0,y0,x1,y1,r),front,c,mt,o,1,.004)
    g(-.42,.735,.42,.925,BK,1,.004)
    if not lo:
        g(-.44,.865,.44,.900,CH,16,.016);g(-.42,.720,.42,.748,CH,16,.016);[g(-.40,y,.40,y+.010,(.18,.18,.19),3,.010,.004) for y in(.765,.785,.805,.825,.845)]
        an=np.linspace(0,2*pi,25);p0,n0=front(0,.965,.010)                                              # a plain chrome ring, no maker's mark
        for a,b in zip(an[:-1],an[1:]):f=lambda a:front(.060*math.cos(a),.965+.042*math.sin(a),.010)[0];m.tube(f(a),f(b),.0075,CH,16,0,6)
        gA=P_('Ramb');gB=P_('Rlan');b=gA.bounds;b2=gB.bounds;tr=__import__('shapely.affinity',fromlist=['x']);w=unary_union([gA,tr.translate(gB,b[2]+.022-b2[0],0)]);b=w.bounds;w=tr.scale(tr.translate(w,-(b[0]+b[2])/2,-(b[1]+b[3])/2),1.02,.80,origin=(0,0));w=flip(tr.translate(w,0,1.155),0);w=flip(w,0)
        lay(m,w,front,RD,1,.006,1,.0008)
        for s in(-1,1):                                                                                 # wipers
            a,_=roof(s*.05+.25,1.955,.02);b,_=roof(s*.05-.28,1.93,.02);m.tube(a,b,.009,BK,1,0,5)
    g(-.40,.42,.40,.64,BK,1,.004);g(-.62,.30,.62,.345,BK,1,.003)
    if not lo:
        [g(-.38,y,.38,y+.008,(.16,.16,.17),1,.008,.003) for y in(.45,.48,.51,.60)];g(-.17,.515,.17,.595,(.70,.71,.73),3,.03);g(-.09,.53,.09,.585,(.03,.03,.035),1,.034)
        # the guard: two upright plates, a high hoop between them, three thin bars round each corner
        T=lambda P,r,c=CH:[m.tube(a,b,r,c,16 if c is CH else 1,0,8) for a,b in zip(P[:-1],P[1:])];Z=2.44
        for s in(-1,1):
            m.box((s*.42,.55,Z+.01),(.050,.52,.045),CH,16);m.box((s*.42,.55,Z-.016),(.060,.53,.012),BK,1)
            C=lambda y,x1=.90:[(s*.42,y,Z),(s*.70,y,Z-.03),(s*.80,y,Z-.09),(s*x1,y,Z-.25),(s*x1,y,Z-.42)]
            T(C(.66),.021);T(C(.42),.021);[T(C(y),.010) for y in(.60,.54,.48)];T([(s*.90,.66,Z-.42),(s*.905,.60,Z-.45),(s*.905,.48,Z-.45),(s*.90,.42,Z-.42)],.021);T([(s*.42,.335,Z),(s*.72,.335,Z-.05),(s*.86,.335,Z-.22),(s*.90,.335,Z-.40)],.020)
            T([(s*.42,.76,Z),(s*.33,.82,Z+.01),(s*.22,.835,Z+.015),(0,.835,Z+.015)],.019);T([(s*.42,.66,Z),(s*.24,.665,Z+.02),(s*.16,.625,Z+.03),(0,.62,Z+.03)],.024);T([(s*.42,.60,Z),(s*.30,.44,Z),(s*.26,.335,Z)],.013);m.tube((s*.30,.663,Z+.012),(s*.21,.65,Z+.024),.030,BK,1,0,10,cap=True);m.tube((s*.42,.45,Z),(s*.42,.45,2.25),.025,BK,1,0,6)
        T([(-.42,.335,Z),(.42,.335,Z)],.022)
    # ---- behind
    bk=lambda x0,y0,x1,y1,c,mt,o,r=.012:lay(m,rr(x0,y0,x1,y1,r),back,c,mt,o)
    m0=m
    if lo:bk(-.715,1.325,.715,1.885,GL,3,.004,.06)
    else:
        m=gate;bk=lambda x0,y0,x1,y1,c,mt,o,r=.012:lay(m,rr(x0,y0,x1,y1,r),back,c,mt,o)
        lay(m,GT.difference(GW),back,SV,3,0,1,.01);lay(m,GT.difference(GW),back,LN_,1,-.035,1,.02);lay(m,GW,back,(.52,.5,.5),47,.001,1,.02);lay(m,GW.buffer(.02).difference(GW.buffer(-.012)),back,BK,1,.003,1,.004);m=m0
    for s in(-1,1):   # tall lamps on the corners: red, clear, red
        for y0,y1,c,mt in((1.045,1.285,(.80,.02,.02),15),(.875,1.045,(.86,.86,.86),3),(.795,.875,(.78,.02,.02),15)):
            m.box((s*.792,(y0+y1)/2,-2.330),(.112,y1-y0-.004,.075),c,mt)
    if lo:
        m.box((0,.50,-2.40),(1.70,.24,.10),SV,3);lamp(m);return
    m=gate
    tr=__import__('shapely.affinity',fromlist=['x'])
    for k,c,o in(('Rmoon',W1,.009),('Ramb',RD,.005),('Rlan',RD,.005),('Rnum',BL,.005)):lay(m,tr.translate(tr.scale(flip(P_(k),0),.955,1,origin=(0,0)),(.028 if k in('Ramb','Rlan') else 0),.016 if k=='Rnum' else 0),back,c,1,o)
    an=np.linspace(0,2*pi,25);cy=1.175
    for a,b in zip(an[:-1],an[1:]):f=lambda a:(.056*math.cos(a),cy+.040*math.sin(a),-2.372);m.tube(f(a),f(b),.0075,CH,16,0,6)
    q=rr(-.40,.76,.40,1.01,.03);lay(m,q.difference(q.buffer(-.012)),back,(.40,.40,.42),3,.003);m.box((0,1.045,-2.378),(.79,.052,.03),CH,16)
    for x,y in((-.10,.955),(.10,.955),(-.13,.83),(.13,.83)):m.tube((x,y,-2.362),(x,y,-2.370),.012,BK,1,0,8,cap=True)
    lay(m0,GT.buffer(.007).difference(GT.buffer(.001)),back,GAP,1,.001)
    m0.box((0,1.928,-2.262),(.27,.030,.05),(.55,.02,.03),15);m.tube((-.30,1.90,-2.29),(.24,1.845,-2.31),.012,BK,1,0,6);m.tube((.24,1.845,-2.325),(-.26,1.835,-2.325),.008,BK,1,0,6)
    m.tube((.36,1.94,-2.25),(.36,1.93,-2.44),.018,BK,1,0,8);m.tube((.36,1.93,-2.44),(.31,1.80,-2.50),.018,BK,1,0,8);m.box((.28,1.72,-2.49),(.23,.16,.06),BK,1)
    m=m0   # step and guard
    m.box((0,.50,-2.385),(1.66,.20,.10),SV,3);m.box((0,.535,-2.415),(.82,.10,.09),BK,1)
    T=lambda P,r,c=CH:[m.tube(a,b,r,c,16 if c is CH else 1,0,8) for a,b in zip(P[:-1],P[1:])];Z=-2.52
    for s in(-1,1):
        T([(0,.395,Z),(s*.72,.395,Z),(s*.86,.395,Z+.06),(s*.915,.395,Z+.17),(s*.92,.395,Z+.42)],.026);T([(s*.44,.40,Z),(s*.50,.50,Z),(s*.58,.535,Z),(s*.76,.54,Z+.01),(s*.87,.54,Z+.08),(s*.91,.54,Z+.18),(s*.915,.54,Z+.42)],.017)
        [T([(s*.55,y,Z),(s*.78,y,Z+.02),(s*.89,y,Z+.10),(s*.91,y,Z+.42)],.009) for y in(.50,.455)];T([(s*.915,.54,Z+.42),(s*.90,.47,Z+.45),(s*.92,.395,Z+.42)],.017);m.tube((s*.24,.395,Z),(s*.12,.395,Z),.033,BK,1,0,10,cap=True);m.box((s*.60,.40,-2.44),(.05,.04,.16),BK,1)
        # mirrors on the doors
        m.box((s*.950,1.385,1.60),(.14,.225,.10),BK,1);m.box((s*.90,1.30,1.60),(.12,.05,.07),BK,1);m.box((s*.950,1.385,1.546),(.12,.195,.01),(.45,.50,.55),3)
    a=[(.62,1.28,2.02),(.70,1.30,2.17),(.72,1.42,2.24),(.68,1.52,2.24)];T(a,.012,BK);m.ball((.67,1.53,2.24),.055,BK,1,0,8)     # the round mirror on the left corner
    m.tube((-.30,1.98,-1.0),(-.30,2.14,-1.10),.006,BK,1,0,5);lamp(m)
def K_disc(m,p,n,r,col,mt,k=16):
    u=np.cross((0,1,0) if abs(n[1])<.9 else(0,0,1),n);u/=np.linalg.norm(u);v=np.cross(n,u);A=np.linspace(0,2*pi,k+1);f=lambda a:p+u*r*math.cos(a)+v*r*math.sin(a);m.raw([q for a,b in zip(A[:-1],A[1:]) for q in(p,f(a),f(b))],n,0,col,mt)
def lamp(m,y=2.085,z=.86):   # the bar on the roof: blue on the left, red on the right, white between
    A=np.linspace(0,2*pi,15);sec=lambda x,k:[(x,y+.052*k*math.sin(a),z+.13*k*math.cos(a)) for a in A]
    for x0,x1,c,mt in((.13,.66,(.03,.12,.95),15),(-.66,-.13,(.92,.03,.05),15),(-.13,.13,(.93,.93,.94),1)):
        q=M();e=[(x0,1),(x1,1)] if mt==1 else([(x0,1),(x1-.08,1),(x1-.02,.8),(x1,.35),(x1,.001)] if x0>0 else[(x0,.001),(x0,.35),(x0+.02,.8),(x0+.08,1),(x1,1)]);q.loft([sec(x,k) for x,k in e],c,mt,0,False);a=smooth(q.arr(),50).reshape(-1,3,14).copy();c0=np.array((0,y,z));n=np.cross(a[:,1,:3]-a[:,0,:3],a[:,2,:3]-a[:,0,:3]);w=a[:,:,:3].mean(1)-c0;w[:,0]*=.2;f=(n*w).sum(1)<0;a[f]=a[f][:,[0,2,1]];g=a[:,:,3:6];d=(a[:,:,:3]-c0)*(.2,1,1);b=(g*d).sum(2)<0;g[b]*=-1;m.a.append(a.reshape(-1,14))
    m.box((0,y-.058,z),(1.28,.02,.20),(.80,.81,.83),3);[m.box((s*.42,y-.085,z),(.10,.07,.16),BK,1) for s in(-1,1)]
import glob
AN=(glob.glob(FN+'google-fonts/ofl/anton/Anton-Regular.ttf')+[F1])[0]
def ambu(lo=0):
    m=M();body(m,lo)
    if lo:dress(m,1);return m.arr()
    g=M();dress(m,0,g);a=g.arr().copy();a[:,:3]-=HG;return m.arr(),a   # the tail door hangs from its upper edge
def wheel(lo=0,r=.345,w=.20):   # the steel wheel under a silver cap with seven windows; outer face towards +x
    m=M();n=16 if lo else 36;A=np.linspace(0,2*pi,n+1);P=lambda x,q,a:(x,q*math.cos(a),q*math.sin(a));h=w/2
    pr=[(-h,.21),(-h,r-.03),(-h+.025,r),(h-.025,r),(h-.004,r-.022),(h+.004,r-.07),(h-.002,.225),(h-.022,.205)]
    q=M();q.loft([[P(x,k,a) for a in A] for x,k in pr],(.030,.030,.033),1,0,False);a=smooth(q.arr(),42).reshape(-1,3,14).copy();nn=np.cross(a[:,1,:3]-a[:,0,:3],a[:,2,:3]-a[:,0,:3]);c=a[:,:,:3].mean(1);rad=np.hypot(c[:,1],c[:,2])[:,None];o=np.c_[c[:,0]*2.2,c[:,1:]*np.clip((rad-.2)/.145,.05,1)];f=(nn*o).sum(1)<0;a[f]=a[f][:,[0,2,1]];g=a[:,:,3:6];b=(g*o[:,None]).sum(2)<0;g[b]*=-1;m.a.append(a.reshape(-1,14))
    if not lo:
        for k in range(44):a_=k*2*pi/44;m.box(P(0,r+.001,a_),(w*.80,.006,.018),(.045,.045,.048),1,0,Rm(0,a_))
    m.raw([q for a,b in zip(A[:-1],A[1:]) for q in((h-.06,0,0),P(h-.06,.205,a),P(h-.06,.205,b))],(1,0,0),0,(.012,.012,.014),1)
    CP=(.66,.655,.64);full=Point(0,0).buffer(.207,quad_segs=4 if lo else 14);win=[]
    for k in range(7):
        a=pi/2+pi/7*0+k*2*pi/7;ca,sa=math.cos(a),math.sin(a);T=[(.122,-.026),(.122,.026),(.176,.041),(.182,.0),(.176,-.041)];win.append(Polygon([(q*ca-t*sa,q*sa+t*ca) for q,t in T]).buffer(-.007).buffer(.007,quad_segs=3))
    cap=full.difference(unary_union(win));fx=lambda q:h+.012-.030*max(0,(q-.10)/.107)**2
    def fn(u,v,o=0,s=1):q=math.hypot(u,v);e=1e-3;d=(fx(q+e)-fx(q-e))/(2*e);n=np.array((1,-d*v/max(q,1e-6),-d*u/max(q,1e-6)));n/=np.linalg.norm(n);return np.array((fx(q)+o,v,u)),n
    def lay2(g,c,mt,o,a):
        z=M();lay(z,g,fn,c,mt,o,1,a);m.a.append(z.arr())
    lay2(cap,CP,3,0,.003 if lo else .0006)
    if not lo:
        for g in win:      # depth of the windows
            c=list(g.exterior.coords);cx=g.centroid
            for p,q in zip(c[:-1],c[1:]):
                a=fn(*p)[0];b=fn(*q)[0];n=np.array((.25,cx.y-(p[1]+q[1])/2,cx.x-(p[0]+q[0])/2));n/=np.linalg.norm(n);m.quad(a,b,b-(.035,0,0),a-(.035,0,0),(.34,.34,.335),3,0,n=n)
        hub=Point(0,0).buffer(.053);rg=Point(0,0).buffer(.060).difference(hub);cuts=unary_union([Polygon([(0,0),(.1*math.cos(a-.20),.1*math.sin(a-.20)),(.1*math.cos(a+.20),.1*math.sin(a+.20))]) for a in np.arange(8)*pi/4])
        lay2(rg.difference(cuts),(.03,.03,.03),1,.002,None);lay2(hub.difference(Point(0,0).buffer(.048)),(.50,.50,.49),3,.003,None);lay2(Point(0,0).buffer(.030).difference(Point(0,0).buffer(.024)),(.42,.42,.41),3,.003,None)
        for g in win:lay2(g.buffer(.006).difference(g),(.80,.80,.79),3,.0012,None)
    return m.arr()

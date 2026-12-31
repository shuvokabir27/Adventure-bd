# Cars in the manner of many lands, and motor-bikes. All of our own drawing: no maker's face, badge or name.
# metres, front = +z, x = left; slots 1 and 2 are paint; wheels are apart
import math,inspect,numpy as np,kit as K,cabin,garage as gr,newcar as nc,autos as au
from kit import M,Rm,smooth
from newcar import ss,out,G,AMB,RED,CH,DK,TR,BK,HEAD
pi=math.pi;W1=(1,1,1);C=(.05,.05,.055);WL=(1,1,.96);TL=(.95,.03,.03);LTH=(.10,.09,.085);SILV=(.62,.63,.65)
rbox,pipe,bend,put,lamp,plate,arc=au.rbox,au.pipe,au.bend,au.put,au.lamp,au.plate,au.arc
SRC=inspect.getsource(nc.car)
def cutout(s,a,b,new):i=s.index(a);j=s.index(b,i);return s[:i]+new+s[j:]
def body(face,back,seat=None,**q):   # the pressed shell of newcar.car with other measures, another face and another tail
    d=dict(suv=0,BL=.91,HT=1.455,HW=.915,zF=2.32,zR=-2.30,cow=1.02,rb=-1.46,hood=.84,deck=.96,ZF=1.40,ZR=-1.40,WR=.335,hw=.625,rf=.22,rr=-.86,zB=-.24,bx=.835,doors=4,sy=.645,fl=.36,rear=1,nose=.20,drop=.13,roof=.05,mir=1,sill=1);d.update(q);p=type('P',(),d);s=SRC;v=lambda *a:repr(a[0]) if len(a)==1 else repr(a)
    R=[("BL=1.02 if suv else .91;HT=1.76 if suv else 1.455;HW=.915;zF,zR=(2.30,-2.24) if suv else (2.32,-2.30)",f"BL={p.BL};HT={p.HT};HW={p.HW};zF,zR={p.zF},{p.zR}"),
    ("cow,rb=1.02,(-2.12 if suv else -1.46);hood=.96 if suv else .84;deck=.96",f"cow,rb={p.cow},{p.rb};hood={p.hood};deck={p.deck}"),("ZW=(1.40,-1.40);WR=.335",f"ZW=({p.ZF},{p.ZR});WR={p.WR}"),
    ("-(.10 if suv else .13)*ss((z-1.55)/.75)",f"-{p.drop}*ss((z-({p.zF}-.77))/.75)"),("1-.085*ss((z-1.5)/.85)**1.4-.07*ss((-1.6-z)/.75)**1.4",f"1-.085*ss((z-({p.zF}-.82))/.85)**1.4-.07*ss((({p.zR}+.70)-z)/.75)**1.4"),
    (".05*ss((z-1.85)/.45)+.10*ss((-1.8-z)/.5)",f".05*ss((z-({p.zF}-.47))/.45)+.10*ss((({p.zR}+.50)-z)/.5)"),("r=.20*u**3.2",f"r={p.nose}*u**3.2"),
    ("hw=.665 if suv else .625;rf,rr=(.36,-1.92) if suv else (.22,-.86);",f"hw={p.hw};rf,rr={p.rf},{p.rr};"),("+.03*(1-(2*t-1)**2)",f"+{p.roof-.02}*(1-(2*t-1)**2)"),("bx=.835;",f"bx={p.bx};"),("zB=-.24;",f"zB={p.zB};"),
    (".48,back=.52)",f".48,{seat or (.10,.095,.09)},False,{.52 if p.HT>1.3 else .40})"),("s*.38,.645,z+.02",f"s*{.40 if p.HW>.93 else .38},{p.sy},z+.02"),("(0,.36,-.25),(1.56,.03,2.7)",f"(0,{p.fl},-.25),(1.56,.03,2.7)"),("(s*.755,.36,rb),(s*.755,.36,cow)",f"(s*.755,{p.fl},rb),(s*.755,{p.fl},cow)")]
    if not p.rear:R+=[("for z in((-1.12,-1.75) if suv else(-.90,)):","for z in():")]
    elif p.suv:R+=[("for z in((-1.12,-1.75) if suv else(-.90,)):",f"for z in((-1.12,-1.75) if {p.rr}<-1.85 else (-1.10,)):")]
    if p.doors==2:R+=[("for z in((.90,zB+.02,-1.06 if not suv else -1.10)):","for z in((.90,zB+.04)):"),("for z in(-.06,-.90):m.box",f"for z in({p.zB}+.18,):m.box")]
    R+=[('(0,.62,rb+.05 if not suv else -2.0),(1.5,.5,.03)',f'(0,{p.BL-.29},rb+.10),(1.44,.5,.03)'),('(0,.66,cow-.03),(1.56,.5,.03)',f'(0,{p.BL-.27},cow-.03),(1.50,.5,.03)')]
    zd=round(min(.90,p.cow-.12),3);p.zd=zd;R+=[('np.linspace(-1.92,1.90,24)','np.linspace(zR+.36,zF-.40,24)'),('for z in((.90,zB',f'for z in(({zd},zB')]
    R+=list(gr.NODASH)+list(gr.NOSTEER)
    for a,b in R:assert a in s,a;s=s.replace(a,b)
    s=cutout(s,"    patch(-.36,.36,gy0-.02","    if l==0:\n        for k in range(3):patch(-.48,.48,.33","    FACE(m,g,patch,fz,shoulder)\n") if 0 else s
    i=s.index("    patch(-.36,.36,gy0-.02");j=s.index("    if l==0:\n        for k in range(3):patch(-.48,.48,.33");s=s[:i]+"    FACE(m,g,patch,fz,shoulder)\n"+s[j:].replace("        for k in range(3):patch(-.48,.48,.33+k*.028,.338+k*.028,.018,(.20,.20,.21),1,nx=6)\n","",1)
    i=s.index("    ty=shoulder(-2.0 if not suv else rb)-.16");j=s.index("    m.tube((-.50,.28,zR+.20)");s=s[:i]+"    BACK(m,g,patch,bz,shoulder)\n"+s[j:]
    i=s.index("    if suv:\n        for s in(-1,1):m.tube((s*.56,HT+.045,.18)");j=s.index("    m.a.append(g.arr());return m.arr()",i);s=s[:i]+s[j:]
    ns=dict(nc.__dict__);ns['tyre']=lambda *a,**k:None;ns['FACE']=face;ns['BACK']=back;exec(s,ns);a=ns['car'](p.suv,0);m=M();m.a.append(a);m.p=p
    ry=p.HT-.045;rx=p.hw*(1-.06*ss(.4/.4))
    if not p.suv:
        for s in(-1,1):   # sheet between the last window and the back screen
            q=M();q.quad((s*p.bx,p.BL,-1.215),(s*p.bx,p.BL,p.rb+.01),(s*rx*.985,ry,p.rr-.03),(s*rx*.99,ry,p.rr+.115),W1,3,1);m.a.append(out(q.arr(),(0,.8,-1.2)));b=q.arr().copy();b[:,0]-=s*.02;b[:,3:6]*=-1;b[:,11]=1;b[:,12]=0;b[:,8:11]=(.10,.10,.11);m.a.append(b)
    return m
def roofskin(m,col,mt,sl,z0=0.,z1=1.):   # another skin on the roof, exactly as it is curved
    p=m.p;ry=p.HT-.045;q=M()
    def RP(x,t):z=p.rr+(p.rf-p.rr)*t;w=p.hw*(1-.05*ss((t-.6)/.4)-.06*ss((.4-t)/.4));return(x*w*.985,ry+.05*(1-abs(x)**2.6)+(p.roof-.02)*(1-(2*t-1)**2)-.012*abs(x)**6+.006,z+(.05*(1-x*x) if t>.5 else -.04*(1-x*x)))
    q.loft([[RP(x,t) for x in np.linspace(-1,1,11)] for t in np.linspace(z0,z1,9)],col,mt,sl,False);m.a.append(out(smooth(q.arr(),60),(0,.8,-.4)))
def strip(patch,x0,x1,y0,y1,d,col,mt=15,s=1,nx=5,sk=0,sl=0):
    for e in(-1,1):patch(e*x0,e*x1,y0,y1,d,col,mt,sl,s,nx,sk)
def rail(m,x,y,z0,z1,c=SILV):m.tube((x,y,z0),(x,y,z1),.017,c,3,0,6);[m.box((x,y-.03,z),(.03,.06,.06),C,1) for z in(z0+.05,(z0+z1)/2,z1-.05)]
def mesh(patch,x,y0,y1,n=5,c=(.17,.17,.18),d=.02):[patch(-x,x,y0+(y1-y0)*(k+.35)/n,y0+(y1-y0)*(k+.60)/n,d,c,1,nx=6) for k in range(n)]
def tails(m,z,xs=(.42,.56),y=.29):
    for s in(-1,1):
        for x in xs:m.tube((s*x,y,z+.20),(s*x,y,z-.02),.042,CH,3,0,12);m.tube((s*x,y,z-.018),(s*x,y,z-.022),.036,(.02,.02,.02),1,0,10,cap=True)
# ---------------------------------------------------------------- seven cars for the road and one for the hills
def hatch():   # a small town car, two colours
    def F(m,g,patch,fz,sh):
        patch(-.80,.80,.60,.66,.008,C,1,nx=8);patch(-.52,.52,.36,.50,.008,C,1,nx=6);mesh(patch,.50,.37,.49,3)
        for s in(-1,1):
            for x,r in((.62,.088),):y=.70;m.tube((s*x,y,fz(x,y)-.03),(s*x,y,fz(x,y)+.02),r*1.14,CH,3,0,18,cap=True);lamp(m,(s*x,y,fz(x,y)+.018),r*.86)
            patch(s*.60,s*.74,.40,.46,.012,AMB,23,nx=2)
    def B(m,g,patch,bz,sh):
        strip(patch,.62,.82,.70,.98,.008,C,1,-1,3);strip(patch,.65,.80,.80,.95,.014,TL,15,-1,3);strip(patch,.65,.80,.72,.78,.014,AMB,23,-1,3);patch(-.55,.55,.34,.46,.008,C,1,s=-1,nx=6)
    m=body(F,B,seat=(.34,.26,.18),suv=1,BL=.95,HT=1.52,HW=.86,zF=1.98,zR=-1.82,cow=1.06,rb=-1.62,hood=.90,ZF=1.22,ZR=-1.20,hw=.61,rf=.34,rr=-1.42,bx=.785,sy=.56,drop=.09,nose=.24)
    roofskin(m,W1,3,2);return m
def ecar():   # electric: no mouth, one line of light from side to side
    def F(m,g,patch,fz,sh):
        patch(-.80,.80,.655,.672,.012,WL,15,nx=12);strip(patch,.52,.82,.60,.65,.008,C,1);strip(patch,.56,.66,.612,.64,.016,WL,15,nx=2);strip(patch,.70,.80,.612,.64,.016,WL,15,nx=2);patch(-.62,.62,.33,.43,.008,C,1,nx=8);patch(-.36,.36,.345,.415,.016,(.12,.12,.13),1,nx=4)
    def B(m,g,patch,bz,sh):
        patch(-.82,.82,.80,.835,.010,C,1,s=-1,nx=12);patch(-.81,.81,.810,.826,.016,TL,15,s=-1,nx=12);patch(-.66,.66,.30,.42,.008,C,1,s=-1,nx=8)
    m=body(F,B,seat=(.60,.58,.55),HT=1.43,cow=1.16,rb=-2.02,hood=.80,deck=.94,rf=.30,rr=-.92,BL=.90,ZF=1.44,ZR=-1.44,zF=2.34,zR=-2.34,sy=.55,drop=.11,nose=.26)
    roofskin(m,(.02,.025,.03),16,0,.04,.97);m.box((0,.955,-2.28),(1.30,.022,.12),C,1,0,Rm(0,-.15));return m
def muscle():   # a long bonnet, a short tail, two stripes
    def F(m,g,patch,fz,sh):
        patch(-.80,.80,.56,.735,.008,C,1,nx=10);mesh(patch,.44,.575,.72,5)
        for s in(-1,1):
            for x in(.55,.705):y=.648;m.tube((s*x,y,fz(x,y)-.02),(s*x,y,fz(x,y)+.018),.066,SILV,3,0,16,cap=True);lamp(m,(s*x,y,fz(x,y)+.014),.052)
        patch(-.60,.60,.33,.44,.008,C,1,nx=8);patch(-.80,.80,.285,.31,.03,C,1,nx=8)
    def B(m,g,patch,bz,sh):
        patch(-.82,.82,.70,.84,.008,C,1,s=-1,nx=10)
        for s in(-1,1):
            for x in(.42,.56,.70):patch(s*x,s*(x+.10),.72,.82,.016,TL,15,s=-1,nx=2)
        patch(-.60,.60,.30,.44,.008,C,1,s=-1,nx=8)
    m=body(F,B,HT=1.345,HW=.95,BL=.90,cow=.72,rb=-1.52,hood=.865,deck=.95,rf=-.04,rr=-.92,zB=-.62,doors=2,zF=2.40,zR=-2.28,ZF=1.46,ZR=-1.36,bx=.865,hw=.63,sy=.46,fl=.28,rear=0,drop=.10,nose=.16)
    for s in(-1,1):   # stripes over the bonnet, the roof and the tail
        for L in([(z,.914-.0*z) for z in(.80,1.3)],):pass
        q=M()
        for x0,x1 in((.09,.27),):
            for Z,Y in((np.linspace(.86,2.22,14),lambda z:.865+(.90-.865)*(1-ss((z-.72)/.55))-.10*ss((z-1.63)/.75)+.060),(np.linspace(-.93,-.02,8),lambda z:1.345-.045+.05+.032*(1-(2*(z+.92)/.88-1)**2)+.004),(np.linspace(-2.14,-1.60,6),lambda z:.90+.05*ss((-1.42-z)/.25)-.05*ss((-1.87-z)/.5)+.036)):
                for a,b in zip(Z[:-1],Z[1:]):q.quad((s*x0,Y(a),a),(s*x1,Y(a)-.004,a),(s*x1,Y(b)-.004,b),(s*x0,Y(b),b),W1,3,2)
        m.a.append(out(q.arr(),(0,0,0)))
        m.box((s*.94,.24,0),(.06,.09,1.95),C,1)
    rbox(m,(0,.930,1.22),(.56,.075,.62),.03,W1,3,1);m.box((0,.932,1.535),(.46,.04,.02),(.01,.01,.01),1);m.box((0,1.04,-2.08),(1.62,.03,.20),W1,3,1,Rm(0,-.10));[m.box((s*.66,.995,-2.07),(.04,.08,.14),W1,3,1) for s in(-1,1)];tails(m,-2.24);return m
def lux():   # the great saloon: long, upright, much chrome
    def F(m,g,patch,fz,sh):
        patch(-.34,.34,.44,.80,.006,CH,3,nx=6);patch(-.31,.31,.465,.775,.012,(.02,.02,.022),1,nx=6)
        for x in np.linspace(-.28,.28,11):patch(x-.008,x+.008,.47,.77,.026,CH,3,nx=1)
        strip(patch,.42,.83,.64,.755,.008,(.07,.07,.075),1,sk=.03);strip(patch,.45,.60,.67,.735,.016,WL,15,nx=2,sk=.01);strip(patch,.64,.78,.685,.75,.016,WL,15,nx=2,sk=.01);strip(patch,.44,.82,.645,.657,.018,WL,15,sk=.03);strip(patch,.44,.82,.34,.42,.008,C,1);patch(-.84,.84,.315,.330,.014,CH,3,nx=8)
    def B(m,g,patch,bz,sh):
        strip(patch,.46,.83,.74,.90,.008,(.05,.01,.01),1,-1);strip(patch,.48,.82,.86,.885,.016,TL,15,-1);strip(patch,.48,.82,.77,.79,.016,TL,15,-1);strip(patch,.70,.82,.80,.85,.014,AMB,23,-1,2);patch(-.46,.46,.80,.825,.014,CH,3,s=-1,nx=6);patch(-.80,.80,.33,.345,.014,CH,3,s=-1,nx=8)
    m=body(F,B,seat=(.50,.36,.22),HT=1.50,BL=.95,cow=1.14,rb=-1.72,hood=.90,deck=.985,rf=.30,rr=-1.12,zF=2.52,zR=-2.52,ZF=1.56,ZR=-1.56,HW=.945,bx=.865,hw=.66,sy=.60,drop=.07,nose=.14)
    for s in(-1,1):m.tube((s*.868,.965,1.06),(s*.868,.965,-1.58),.012,CH,3,0,6);m.box((s*.945,.40,0),(.02,.022,2.1),CH,3)
    tails(m,-2.48,(.62,),.31);return m
def king():   # the high square one for the hills
    def F(m,g,patch,fz,sh):
        patch(-.80,.80,.76,1.00,.008,C,1,nx=10);patch(-.50,.50,.78,.98,.014,SILV,3,nx=6)
        for x in np.linspace(-.44,.44,8):patch(x-.035,x+.035,.795,.965,.022,(.02,.02,.022),1,nx=1)
        for s in(-1,1):y=.88;x=.655;m.tube((s*x,y,fz(x,y)-.03),(s*x,y,fz(x,y)+.022),.098,SILV,3,0,20,cap=True);lamp(m,(s*x,y,fz(x,y)+.018),.080)
        patch(-.62,.62,.42,.58,.008,C,1,nx=8);mesh(patch,.60,.43,.57,3)
    def B(m,g,patch,bz,sh):
        strip(patch,.66,.84,.70,1.06,.008,C,1,-1,3);strip(patch,.69,.82,.88,1.03,.016,TL,15,-1,2);strip(patch,.69,.82,.79,.86,.016,AMB,23,-1,2);strip(patch,.69,.82,.72,.775,.016,(.92,.92,.9),23,-1,2);patch(-.62,.62,.40,.54,.008,C,1,s=-1,nx=8)
    m=body(F,B,seat=(.42,.30,.19),suv=1,HT=1.82,BL=1.10,hood=1.055,HW=.95,cow=1.00,rb=-2.12,rf=.52,rr=-2.00,hw=.735,bx=.875,ZF=1.42,ZR=-1.42,zF=2.34,zR=-2.28,sy=.72,drop=.03,nose=.07,roof=.03)
    for s in(-1,1):rail(m,s*.62,1.90,-1.95,.42);m.tube((s*.93,.27,-1.0),(s*.93,.27,1.0),.042,SILV,3,0,8)
    a=np.concatenate(m.a);a=a.copy();a[:,1]+=.16;m2=M();m2.p=m.p;m2.a.append(a);m=m2
    w=gr.low(gr.wheel(.40,.24,'mud') if 0 else wheels()['wwk'],.0).copy();P=w[:,:3].copy();N=w[:,3:6].copy();w[:,0],w[:,2]=P[:,2],-P[:,0];w[:,3],w[:,5]=N[:,2],-N[:,0];w[:,:3]+=(0,1.12,-2.42);m.a.append(w);m.box((0,.52,-2.30),(1.76,.17,.16),C,1);m.box((0,.50,2.32),(1.70,.15,.16),C,1);m.box((0,.42,2.36),(.9,.10,.05),SILV,3)
    for s in(-1,1):m.box((s*.60,.52,2.41),(.09,.10,.05),(.80,.10,.06),1)
    return m
def low_nose(m,g,patch,fz,sh):pass
def wedge(F,B,hyp=0,**q):   # engine behind the seats
    return body(F,B,**{**dict(HT=1.19,HW=.985,BL=.80,cow=1.36,rb=-1.02,hood=.735,deck=.865,rf=.30,rr=-.66,zB=-.52,doors=2,zF=2.32,zR=-2.24,ZF=1.40,ZR=-1.36,bx=.885,hw=.60,sy=.33,fl=.20,rear=0,drop=.17,nose=.36,roof=.045),**q})
def sup():   # the wedge
    def F(m,g,patch,fz,sh):
        strip(patch,.30,.86,.30,.46,.008,C,1,sk=.03);[strip(patch,.34,.82,y,y+.012,.02,(.16,.16,.17),1,sk=.02) for y in(.34,.38,.42)];strip(patch,.50,.88,.545,.60,.010,(.06,.06,.065),1,sk=.05);strip(patch,.54,.86,.565,.582,.018,WL,15,sk=.05);patch(-.84,.84,.285,.305,.03,C,1,nx=10)
    def B(m,g,patch,bz,sh):
        patch(-.86,.86,.58,.76,.008,C,1,s=-1,nx=10);strip(patch,.44,.82,.69,.72,.018,TL,15,-1,sk=.02);strip(patch,.60,.82,.62,.645,.018,TL,15,-1);[patch(-.40,.40,y,y+.012,.018,(.18,.18,.19),1,s=-1,nx=4) for y in(.61,.65,.69,.73)];patch(-.70,.70,.24,.42,.008,C,1,s=-1,nx=8)
    m=wedge(F,B)
    for s in(-1,1):
        P=[(s*1.0,.36,-.42),(s*1.0,.36,-.92),(s*.955,.74,-.98),(s*.955,.66,-.56)];q=M();q.quad(*P,(.015,.015,.018),1);m.a.append(out(q.arr(),(0,.5,-.6)));m.box((s*.985,.21,0),(.07,.09,1.9),C,1)
        q=M();q.loft([[(s*(.55+.30*u),.80+.10*math.sin(pi*u)*(1-t*.3),-1.0-1.05*t) for u in np.linspace(0,1,6)] for t in np.linspace(0,1,8)],W1,3,1,False);m.a.append(out(smooth(q.arr(),60),(0,0,-1.5)))
    for k in range(5):m.box((0,.925-.012*k,-1.16-.17*k),(1.02,.018,.13),C,1,0,Rm(0,-.10))
    m.box((0,.31,-2.09),(1.40,.12,.26),C,1);[m.box((x,.275,-2.12),(.014,.10,.20),(.13,.13,.13),1) for x in np.linspace(-.55,.55,7)];tails(m,-2.24,(.12,),.50);return m
def hyper():   # the comet: two paints, a fin, a ring of light behind
    def F(m,g,patch,fz,sh):
        patch(-.26,.26,.27,.47,.008,C,1,nx=5);mesh(patch,.24,.28,.46,5);strip(patch,.42,.88,.27,.40,.008,C,1,sk=.05);[strip(patch,.52+.09*k,.585+.09*k,.545+.008*k,.60+.008*k,.016,WL,15,nx=1) for k in range(4)];patch(-.84,.84,.285,.305,.035,C,1,nx=10)
    def B(m,g,patch,bz,sh):
        patch(-.90,.90,.52,.74,.008,C,1,s=-1,nx=12);patch(-.88,.88,.665,.69,.02,TL,15,s=-1,nx=14);patch(-.72,.72,.24,.42,.008,C,1,s=-1,nx=8)
    m=wedge(F,B,HT=1.16,BL=.79,cow=1.42,rb=-1.10,rr=-.70,zF=2.30,zR=-2.30,HW=1.0,bx=.89,hw=.575,deck=.87,nose=.44)
    for s in(-1,1):   # a great crescent in the second paint behind the door
        A=np.linspace(-1.2,.42,11);q=M()
        for a,b in zip(A[:-1],A[1:]):
            f=lambda t,r:(s*(1.008-.035*max(0,-math.sin(t))**2-.02*max(0,math.sin(t))),.60+r*.40*math.sin(t),-.62+r*.52*math.cos(t)*1.0);q.quad(f(a,.86),f(b,.86),f(b,1.02),f(a,1.02),W1,3,2)
        m.a.append(out(smooth(q.arr(),60),(0,.55,-.7)));P=[(s*1.004,.38,-.50),(s*1.004,.38,-.95),(s*.96,.72,-.98),(s*.97,.72,-.58)];q=M();q.quad(*P,(.015,.015,.018),1);m.a.append(out(q.arr(),(0,.5,-.6)));m.box((s*1.0,.20,0),(.08,.08,1.95),C,1)
        q=M();q.loft([[(s*(.50+.36*u),.79+.12*math.sin(pi*u)*(1-t*.35),-1.05-1.05*t) for u in np.linspace(0,1,6)] for t in np.linspace(0,1,8)],W1,3,1,False);m.a.append(out(smooth(q.arr(),60),(0,0,-1.5)))
        m.box((s*.62,.98,-2.02),(.03,.22,.20),C,1)
    plate(m,[(-1.02,1.02),(-2.10,1.12),(-2.16,.86),(-1.10,.86)],-.012,.012,W1,3,2);rbox(m,(0,1.09,-2.10),(1.70,.03,.30),.012,W1,3,2,Rm(0,-.12));m.box((0,.31,-2.14),(1.44,.12,.26),C,1);[m.box((x,.27,-2.17),(.014,.11,.20),(.13,.13,.13),1) for x in np.linspace(-.6,.6,9)]
    for x in(-.18,-.06,.06,.18):m.tube((x,.56,-2.06),(x,.56,-2.30),.040,CH,3,0,12);m.tube((x,.56,-2.296),(x,.56,-2.302),.034,(.02,.02,.02),1,0,10,cap=True)
    return m
CARS=dict(hatch=hatch,ecar=ecar,muscle=muscle,lux=lux,king=king,sup=sup,hyper=hyper)
# ---------------------------------------------------------------- wheels, outer face towards +x
def cwheel(r,w,n,hub,disc=None):m=M();nc.tyre(m,.0001,0,0,r,w,n,hub=hub);gr.disc(m,(w*.12,0,0),r*.50,(.30,.31,.33),1,3,20,'x');m.box((w*.16,r*.30,0),(.05,r*.28,r*.46),disc or (.16,.16,.17),1);return m.arr()
def bwheel(r,w,sp=0,front=1):   # a motor-bike's: round tread, three double spokes or many thin ones, brake discs
    m=M();q=M();A=np.linspace(0,2*pi,33);S=[]
    pr=[(r-.115 if not sp else r-.085,-w*.42),(r-.06,-w*.50),(r-.018,-w*.36),(r,0),(r-.018,w*.36),(r-.06,w*.50),(r-.115 if not sp else r-.085,w*.42)]
    for (r0,x0),(r1,x1) in zip(pr[:-1],pr[1:]):
        for a,b in zip(A[:-1],A[1:]):f=lambda t,R,x:(x,R*math.sin(t),R*math.cos(t));q.quad(f(a,r0,x0),f(b,r0,x0),f(b,r1,x1),f(a,r1,x1),(.045,.045,.048),1)
    a=q.arr();c=a[:,:3].copy();c[:,0]=0;l=np.linalg.norm(c,axis=1,keepdims=True);c*= (r-.05)/l;d=((a[:,:3]-c)*a[:,3:6]).sum(1)<0;a[d,3:6]*=-1;m.a.append(smooth(a,50))
    ri=r-.105 if not sp else r-.08;hub=(.07,.07,.075) if not sp else (.82,.83,.85)
    for s in(-1,1):gr.ring(m,(s*w*.36,0,0),ri,.016,hub if not sp else (.84,.85,.87),3,28,'x')
    if not sp:
        for k in range(3):
            for e in(-.17,.17):t=k*2*pi/3+e;pipe(m,[(0,.045*math.sin(t),.045*math.cos(t)),(0,ri*math.sin(t*1.0+e*.5),ri*math.cos(t+e*.5))],.017,hub,3,0,6)
        gr.ring(m,(0,0,0),r-.112,.010,(1,1,1),3,28,'x') if 0 else None
    else:
        for k in range(28):t=k/28*2*pi;s=(-1)**k;m.tube((s*.045,.035*math.sin(t+.6),.035*math.cos(t+.6)),(0,ri*math.sin(t),ri*math.cos(t)),.0028,(.84,.85,.87),3,0,4)
    m.tube((-.06,0,0),(.06,0,0),.045,hub,3,0,14,cap=True)
    for s in((-1,1) if front and not sp else (-1,)):
        for k in range(24):a,b=k/24*2*pi,(k+1)/24*2*pi;R0,R1=(.135,.088) if front else (.105,.065);f=lambda t,R:(s*.062,R*math.sin(t),R*math.cos(t));m.quad(f(a,R1),f(b,R1),f(b,R0),f(a,R0),(.55,.56,.58),3,n=(s,0,0));m.quad(f(a,R1),f(b,R1),f(b,R0),f(a,R0),(.40,.41,.43),3,n=(-s,0,0))
    if not front:gr.ring(m,(.066,0,0),.10,.008,(.30,.28,.24),3,20,'x')
    return m.arr()
_W=None
def wheels():
    global _W
    if _W is None:_W=dict(wwa=cwheel(.335,.215,7,(.70,.71,.73)),wwe=cwheel(.345,.22,5,(.30,.31,.33)),wwm=cwheel(.345,.26,5,(.12,.12,.13),(.80,.10,.05)),wwl=cwheel(.36,.24,12,(.80,.81,.83)),wwk=cwheel(.42,.27,6,(.20,.20,.21)),wws=cwheel(.345,.29,10,(.16,.16,.17),(.90,.62,.05)),wwh=cwheel(.35,.31,9,(.74,.60,.36),(.05,.30,.75)),
        wbf=bwheel(.30,.105),wbr=bwheel(.305,.155,0,0),wbs=bwheel(.305,.19,0,0),wbc=bwheel(.325,.10,1),wbd=bwheel(.32,.13,1,0))
    return _W
# ---------------------------------------------------------------- motor-bikes. The axles stand at the z of the game's table; everything that turns with the bars is a piece by itself, about the foot of the front axle
ALU=(.50,.51,.53);ENG=(.13,.13,.14);BLK=(.045,.045,.05)
def shell(m,S,col=W1,mt=3,sl=1,ctr=None,ang=50):q=M();q.loft(S,col,mt,sl,False);m.a.append(out(smooth(q.arr(),ang),ctr if ctr is not None else (0,.6,0)));return m
def mirrored(f):
    for s in(-1,1):f(s)
def sheet(m,P,x,col=W1,mt=3,sl=1,th=.012):   # a side panel: outline (z,y,x offset) on both flanks
    for s in(-1,1):
        T=au.ear([(p[0],p[1]) for p in P]);q=M();q.raw([(s*(x+p[2]),p[1],p[0]) for t in T for p in(P[i] for i in t)],(s,0,0),0,col,mt,sl)
        a=q.arr();m.a.append(a);b=a.copy();b[:,0]-=s*th;b[:,3]*=-1;b[:,11]=1;b[:,12]=0;b[:,8:11]=(.05,.05,.055);m.a.append(b)
        for u,v in zip(P,P[1:]+P[:1]):m.quad((s*(x+u[2]),u[1],u[0]),(s*(x+v[2]),v[1],v[0]),(s*(x+v[2]-th),v[1],v[0]),(s*(x+u[2]-th),u[1],u[0]),col,mt,sl)
def sbike(big=0):   # full fairing, twin eyes, a high tail
    m=M();zf,zr=(.70,-.70) if big else (.66,-.66)
    # frame, engine, swing arm, chain, exhaust
    for s in(-1,1):
        pipe(m,bend([(s*.045,.86,.40),(s*.135,.80,.18),(s*.14,.62,-.10),(s*.12,.44,-.22)],.12,4),.030,ENG if not big else ALU,3,0,8)
        pipe(m,[(s*.10,.44,-.20),(s*.115,.32,zr)],.026,ALU,3,0,8);m.tube((s*.085,.305,zr),(s*.135,.305,zr),.024,CH,3,0,10,cap=True)
        pipe(m,[(s*.08,.72,-.20),(s*.07,.92,-.72)],.014,ENG,3,0,6)
        rbox(m,(s*.175,.395,-.235),(.10,.022,.05),.008,BLK,1);m.box((s*.135,.44,-.24),(.012,.13,.09),ALU,3);rbox(m,(s*.17,.60,-.57),(.08,.018,.04),.006,BLK,1);pipe(m,[(s*.10,.70,-.46),(s*.15,.60,-.57)],.010,ALU,3,0,6)
    rbox(m,(0,.43,.02),(.27,.27,.36),.05,ENG,3);rbox(m,(0,.62,.12),(.22,.20,.22),.03,(.20,.20,.21),3);[m.box((0,.56+.028*k,.12),(.235,.010,.235),(.30,.30,.31),3) for k in range(6)];m.tube((-.15,.42,-.05),(.15,.42,-.05),.085,ENG,3,0,16,cap=True);m.tube((-.14,.40,.12),(.14,.40,.12),.065,(.17,.17,.18),3,0,14,cap=True)
    m.box((.095,.375,(zr-.10)/2),(.012,.014,abs(zr)-.02),(.30,.28,.24),1);m.box((.095,.27,(zr-.10)/2),(.012,.014,abs(zr)-.02),(.30,.28,.24),1);pipe(m,bend([(-.05,.50,.24),(-.07,.26,.22),(-.10,.23,-.10),(-.13,.30,-.30)],.08,4),.022,(.55,.50,.44),3,0,8)
    if big:m.tube((-.155,.40,-.42),(-.175,.66,-.86),.052,(.32,.33,.35),3,0,14,cap=True);m.tube((-.175,.66,-.86),(-.1765,.672,-.88),.044,(.02,.02,.02),1,0,12,cap=True)
    else:rbox(m,(-.150,.36,-.50),(.085,.115,.42),.035,(.16,.16,.17),3,0,Rm(0,-.16));m.tube((-.15,.395,-.70),(-.15,.40,-.725),.026,(.02,.02,.02),1,0,10,cap=True)
    m.tube((0,.50,-.30),(0,.74,-.38),.030,(.85,.12,.06) if big else (.80,.62,.08),3,0,10)
    # tank
    T=[]
    for z,w,y0,y1 in((.27,.075,.80,.90),(.22,.125,.77,.965),(.12,.158,.76,1.005),(.0,.160,.755,1.0),(-.10,.130,.75,.94),(-.19,.085,.755,.865)):T.append([(w*math.copysign(abs(math.cos(a))**.72,math.cos(a)),(y0+y1)/2+(y1-y0)/2*math.copysign(abs(math.sin(a))**.80,math.sin(a)),z) for a in np.linspace(0,2*pi,21)])
    shell(m,T,W1,3,1,lambda z:np.stack([0*z,0*z+.87,z],1));m.tube((0,.995,.06),(0,1.012,.06),.032,ENG,3,0,16,cap=True)
    # seat, tail
    for zc,y,w,l,h in((-.27,.815,.225,.24,.055),(-.56,.915,.17,.21,.045)):rbox(m,(0,y,zc),(w,h,l),.022,LTH,1,0,Rm(0,.10 if zc>-.4 else .16))
    P=[]
    for z,w,y0,y1 in((-.14,.10,.70,.80),(-.32,.115,.74,.80),(-.50,.10,.80,.895),(-.70,.075,.875,.945),(-.86,.035,.925,.955)):P.append([(w*math.copysign(abs(math.cos(a))**.6,math.cos(a)),(y0+y1)/2+(y1-y0)/2*math.sin(a),z) for a in np.linspace(0,2*pi,17)])
    shell(m,P,W1,3,1,lambda z:np.stack([0*z,.80+.2*np.clip(-.3-z,0,1),z],1));m.box((0,.925,-.855),(.085,.022,.022),TL,15);pipe(m,[(0,.90,-.78),(0,.70,-.90)],.013,BLK,1,0,6);m.box((0,.665,-.915),(.15,.10,.008),(.86,.86,.84),1);m.tube((-.11,.79,-.85),(.11,.79,-.85),.007,BLK,1,0,5);mirrored(lambda s:m.box((s*.12,.79,-.85),(.05,.02,.02),AMB,23))
    # the fairing: flanks, belly, nose
    F=[(.70,.92,-.075),(.56,1.00,-.04),(.38,.97,.0),(.28,.80,.01),(.10,.70,.0),(-.02,.52,-.01),(-.12,.34,-.02),(.06,.225,-.045),(.28,.245,-.05),(.36,.40,-.02),(.42,.56,-.005),(.60,.70,-.05)]
    sheet(m,F,.195,W1,3,1);sheet(m,[(.40,.74,.004),(.28,.62,.006),(.02,.46,-.006),(-.06,.36,-.012),(.10,.33,-.012),(.30,.47,-.004)],.200,W1,3,2,.004);sheet(m,[(.34,.80,.004),(.24,.70,.006),(.16,.70,.006),(.24,.80,.006)],.200,(.02,.02,.022),1,0,.004)
    for z0,z1 in((-.12,.30),):q=M();q.loft([[(x*.155,.225+.045*x*x*0+.02*abs(x)**3+.03*ss((z-.18)/.12),z) for x in np.linspace(-1,1,9)] for z in np.linspace(z0,z1,6)],W1,3,1,False);m.a.append(out(q.arr(),(0,1,0)))
    N=[]
    for z,w,y0,y1 in((.52,.165,.74,1.0),(.64,.135,.76,.985),(.74,.095,.79,.945),(.82,.045,.825,.89),(.845,.012,.85,.868)):N.append([(w*math.copysign(abs(math.cos(a))**.75,math.cos(a)),(y0+y1)/2+(y1-y0)/2*math.sin(a),z) for a in np.linspace(0,2*pi,19)])
    shell(m,N,W1,3,1,lambda z:np.stack([0*z,0*z+.87,np.minimum(z,.7)],1))
    for s in(-1,1):
        q=M();q.quad((s*.030,.845,.838),(s*.118,.885,.728),(s*.128,.915,.690),(s*.040,.875,.815),(.03,.03,.035),1);q.quad((s*.044,.857,.832),(s*.108,.888,.748),(s*.112,.898,.736),(s*.050,.870,.822),WL,15);a=out(q.arr(),(0,.86,.5));a[:,2]+=.010;a[:,0]+=s*.006;m.a.append(a)
        pipe(m,[(s*.13,.98,.62),(s*.27,1.10,.54)],.009,BLK,1,0,5);rbox(m,(s*.30,1.115,.525),(.125,.07,.035),.02,BLK,1);m.box((s*.30,1.115,.505),(.105,.055,.004),(.66,.72,.78),16);m.box((s*.205,.93,.52),(.05,.022,.022),AMB,23)
    m.box((0,.80,.80),(.10,.03,.05),(.02,.02,.022),1)
    g=M();U=np.linspace(-1,1,7);S=[[(u*.135,.985-.02*u*u,.66-.10*u*u) for u in U],[(u*.125,1.07-.03*u*u,.55-.09*u*u) for u in U],[(u*.095,1.125-.03*u*u,.44-.07*u*u) for u in U]]
    for a,b in zip(S[:-1],S[1:]):
        for i in range(6):g.quad(a[i],a[i+1],b[i+1],b[i],(.34,.5,.5),G)
    m.box((0,1.0,.52),(.15,.075,.03),BLK,1,0,Rm(0,-.7));m.box((0,1.012,.506),(.12,.050,.012),(.10,.45,.60),15,0,Rm(0,-.7));m.a.append(g.arr())
    if big:[m.tube((s*.10,.30,-.44),(s*.13,.52,-.92),.0001,CH,3,0,4) for s in()] ;mirrored(lambda s:plate(m,[(.60,.60),(.72,.56),(.70,.53),(.58,.55)],s*.17,s*.27,C,1) if s>0 else plate(m,[(.60,.60),(.72,.56),(.70,.53),(.58,.55)],s*.27,s*.17,C,1))
    f=M();o=lambda p:(p[0],p[1],p[2]-zf)
    for s in(-1,1):
        f.tube(o((s*.095,.30,zf)),o((s*.095,.60,zf-.155)),.028 if big else .024,(.80,.62,.16) if big else ENG,3,0,10);f.tube(o((s*.095,.60,zf-.155)),o((s*.095,.93,zf-.325)),.022,CH if not big else (.80,.62,.16),3,0,10);rbox(f,o((s*.085,.36,zf-.09)),(.03,.09,.05),.01,(.75,.12,.08),1)
        f.tube(o((s*.09,.925,zf-.32)),o((s*.32,.905,zf-.42)),.0125,ENG,3,0,8);f.tube(o((s*.195,.915,zf-.366)),o((s*.33,.904,zf-.424)),.0185,BLK,1,0,10,cap=True);pipe(f,[o((s*.17,.925,zf-.32)),o((s*.30,.915,zf-.345))],.006,ALU,3,0,5)
    f.box(o((0,.93,zf-.325)),(.24,.035,.07),ALU,3);f.box(o((0,.68,zf-.20)),(.22,.03,.06),ALU,3);q=M()
    A=np.linspace(.42,2.5,11);W=np.linspace(-1,1,5);R=.325;q.loft([[(w*.068,.30+(R+.018*(1-w*w))*math.sin(a),(R+.018*(1-w*w))*math.cos(a)) for w in W] for a in A],W1,3,1,False);f.a.append(out(smooth(q.arr(),50),(0,.30,0)));return m,f
def cbike():   # the old kind: round lamp, drop tank, two humps of a saddle, chrome
    m=M();zf,zr=.70,-.68
    for s in(-1,1):
        pipe(m,bend([(s*.03,.84,.46),(s*.10,.50,.36),(s*.12,.26,.22),(s*.13,.26,-.20),(s*.12,.44,-.28)],.10,4),.017,BLK,3,0,8);pipe(m,[(s*.03,.86,.42),(s*.11,.72,-.10),(s*.11,.70,-.78)],.015,BLK,3,0,8);pipe(m,[(s*.12,.40,-.26),(s*.115,.32,zr)],.020,BLK,3,0,8);m.tube((s*.085,.32,zr),(s*.14,.32,zr),.022,CH,3,0,10,cap=True)
        m.tube((s*.125,.33,zr+.02),(s*.12,.68,zr+.10),.013,CH,3,0,8);[gr.ring(m,(s*(.1245-.0002*k),.40+.027*k,zr+.036+.0062*k),.026,.005,CH,3,10,'y') if 0 else m.tube((s*.1235,.40+.026*k,zr+.036+.006*k),(s*.1235,.412+.026*k,zr+.039+.006*k),.027,CH if k%2 else BLK,3,0,10) for k in range(10)]
        rbox(m,(s*.18,.345,-.06),(.11,.024,.06),.009,BLK,1);m.tube((s*.10,.345,-.06),(s*.16,.345,-.06),.010,CH,3,0,6);rbox(m,(s*.18,.42,-.52),(.08,.020,.045),.007,BLK,1);pipe(m,[(s*.12,.40,-.40),(s*.16,.42,-.52)],.009,CH,3,0,6)
        plate(m,[(-.02,.66),(-.26,.64),(-.30,.46),(-.10,.42),(-.01,.50)],s*.115,s*.135,W1,3,1) if s>0 else plate(m,[(-.02,.66),(-.26,.64),(-.30,.46),(-.10,.42),(-.01,.50)],s*.135,s*.115,W1,3,1)
        pipe(m,bend([(s*.05,.55,.20),(s*.10,.52,.34),(s*.14,.28,.24),(s*.155,.26,-.20),(s*.155,.28,-.34)],.08,5),.020,CH,3,0,10);m.tube((s*.155,.28,-.34),(s*.165,.34,-.92),.040,CH,3,0,14,cap=True);m.tube((s*.165,.34,-.92),(s*.165,.342,-.935),.030,(.02,.02,.02),1,0,10,cap=True)
        m.box((s*.13,.71,-.80),(.05,.03,.03),AMB,23);m.box((s*.155,.94,.44),(.03,.03,.03),AMB,23)
    rbox(m,(0,.37,.0),(.24,.20,.40),.07,ALU,3);m.tube((-.145,.37,.06),(.145,.37,.06),.095,CH,3,0,18,cap=True);m.tube((-.14,.37,-.12),(.14,.37,-.12),.07,ALU,3,0,16,cap=True);rbox(m,(0,.545,.06),(.13,.20,.15),.02,(.24,.24,.25),3);[rbox(m,(0,.475+.026*k,.06),(.19,.010,.21),.004,ALU,3,0) for k in range(7)];rbox(m,(0,.67,.06),(.15,.05,.14),.02,ALU,3)
    m.box((.10,.375,-.42),(.03,.05,.52),BLK,1)
    T=[]
    for z,w,y0,y1 in((.38,.035,.765,.83),(.34,.085,.745,.875),(.24,.135,.725,.925),(.12,.145,.72,.935),(.0,.115,.72,.90),(-.10,.07,.73,.845),(-.14,.03,.75,.80)):T.append([(w*math.copysign(abs(math.cos(a))**.8,math.cos(a)),(y0+y1)/2+(y1-y0)/2*math.sin(a),z) for a in np.linspace(0,2*pi,21)])
    shell(m,T,W1,3,1,lambda z:np.stack([0*z,0*z+.82,np.clip(z,-.05,.3)],1));m.tube((0,.93,.16),(0,.950,.16),.036,CH,3,0,16,cap=True)
    for s in(-1,1):
        q=M();A=np.linspace(0,2*pi,17);q.raw([(s*(.140-.0*t),.82+r*.052*math.sin(a),.20+r*.13*math.cos(a)) for a,b in zip(A[:-1],A[1:]) for a,r in((0,0),(a,1),(b,1)) for t in(0,)],(s,0,0),0,W1,3,2);m.a.append(q.arr())
    P=[]
    for z,w,y0,y1 in((-.10,.09,.745,.80),(-.16,.125,.735,.825),(-.30,.135,.73,.825),(-.42,.125,.73,.845),(-.58,.120,.735,.865),(-.72,.105,.74,.86),(-.78,.06,.755,.83)):P.append([(w*math.copysign(abs(math.cos(a))**.6,math.cos(a)),(y0+y1)/2+(y1-y0)/2*math.copysign(abs(math.sin(a))**.7,math.sin(a)),z) for a in np.linspace(0,2*pi,17)])
    shell(m,P,(.20,.12,.07),1,0,lambda z:np.stack([0*z,0*z+.78,np.clip(z,-.7,-.2)],1))
    q=M();A=np.linspace(.15,pi*.86,14);W=np.linspace(-1,1,5);q.loft([[(w*.085,.32+(.365+.020*(1-w*w))*math.sin(a),zr-(.365+.020*(1-w*w))*math.cos(a)) for w in W] for a in A],W1,3,1,False);m.a.append(out(smooth(q.arr(),50),(0,.32,zr)));rbox(m,(0,.612,-.935),(.09,.06,.05),.02,TL,15);m.box((0,.50,-1.03),(.17,.10,.008),(.86,.86,.84),1)
    f=M();o=lambda p:(p[0],p[1],p[2]-zf)
    for s in(-1,1):
        f.tube(o((s*.085,.325,zf)),o((s*.085,.62,zf-.13)),.026,ALU,3,0,10);f.tube(o((s*.085,.62,zf-.13)),o((s*.085,.94,zf-.27)),.020,CH,3,0,10);f.tube(o((s*.085,.62,zf-.13)),o((s*.085,.80,zf-.21)),.027,BLK,1,0,10)
        pipe(f,[o(p) for p in bend([(0,.985,zf-.27),(s*.12,1.02,zf-.28),(s*.24,1.055,zf-.36),(s*.37,1.035,zf-.47)],.08,4)],.0125,CH,3,0,8);f.tube(o((s*.255,1.054,zf-.373)),o((s*.375,1.034,zf-.474)),.0185,BLK,1,0,10,cap=True);pipe(f,[o((s*.21,1.05,zf-.31)),o((s*.35,1.04,zf-.40))],.006,CH,3,0,5)
        pipe(f,[o((s*.24,1.055,zf-.36)),o((s*.30,1.20,zf-.34))],.006,CH,3,0,5);f.tube(o((s*.30,1.215,zf-.345)),o((s*.30,1.215,zf-.325)),.055,CH,3,0,18,cap=True);f.tube(o((s*.30,1.215,zf-.348)),o((s*.30,1.215,zf-.347)),.048,(.66,.72,.78),16,0,18,cap=True)
    f.tube(o((0,.86,zf-.24)),o((0,.86,zf-.06)),.098,BLK,3,0,22,cap=True);lamp(f,o((0,.86,zf-.05)),.090);[(f.tube(o((x,.985,zf-.23)),o((x,1.015,zf-.262)),.040,CH,3,0,16,cap=True),f.tube(o((x,1.0145,zf-.2625)),o((x,1.017,zf-.265)),.033,(.92,.90,.82),1,0,16,cap=True)) for x in(-.05,.05)]
    q=M();A=np.linspace(.30,2.65,13);q.loft([[(w*.072,.325+(.35+.018*(1-w*w))*math.sin(a),(.35+.018*(1-w*w))*math.cos(a)) for w in W] for a in A],W1,3,1,False);f.a.append(out(smooth(q.arr(),50),(0,.325,0)));f.box(o((0,.93,zf-.265)),(.22,.03,.07),ALU,3);return m,f
BIKES=dict(jhor=lambda:sbike(0),ghurni=lambda:sbike(1),raja=cbike)

def door(k):   # where the driver's door is cut: outline (z,y), skin (y,x), depth, belt, handle; and the driver's place
    p=CARS[k]().p;u=.16 if k=='king' else 0;ry=p.HT-.055;zb=p.zB+(.02 if p.doors==4 else .04);zf=p.zd;A,B=p.cow-.135,p.rf-.04;y=p.BL+(ry-p.BL)*max(0,(A-zf)/(A-B));P=[(zb,.30+u),(zf,.30+u),(zf,round(max(y,p.BL-.0)+u,3)),(round(B,3),round(ry+u,3)),(zb,round(ry+u,3))]
    X=[(.28+u,p.HW*.955),(.42+u,p.HW*.99),(p.BL*.72+u,p.HW*.99),(p.BL-.02+u,p.HW*.945),(p.BL+u,p.bx),(ry+u,p.hw*.955)];f=dict(hatch=.94,ecar=.88,muscle=.88,lux=.90,king=1.,sup=.86,hyper=.84)[k];dl=[0.,round(p.sy-.80+u,3),.06];return dict(P=P,X=X,deep=round(p.HW-.745,3),b=p.BL+u,h=((zb+.14),(p.BL-.11+u)),f=f,dl=dl)

def cab(k,P):   # the ready-made inside, trimmed so that nothing of it stands out through glass or sheet: new places, and which corners are past help
    p=CARS[k]().p;u=.16 if k=='king' else 0;d=door(k);f=d['f'];T=np.array((-.40*(1-f)+d['dl'][0],.80*(1-f)+d['dl'][1],-.34*(1-f)+d['dl'][2]));Q=P*f+T;y=Q[:,1]-u;ry=p.HT-.045
    xl=np.interp(y,[p.BL-.02,p.BL+.02,ry],[.745,p.bx-.05,p.hw*.95-.035]);zl=np.interp(y,[p.BL-.02,p.BL,ry],[p.cow-.06,p.cow-.10,p.rf-.05]);R=Q.copy();R[:,0]=np.clip(Q[:,0],-xl,xl);R[:,2]=np.minimum(Q[:,2],zl);R[:,1]=np.minimum(Q[:,1],ry-.03+u);R[:,1]=np.maximum(R[:,1],p.fl+.02+u);bad=np.linalg.norm(R-Q,axis=1)>.20;return (R-T)/f,bad

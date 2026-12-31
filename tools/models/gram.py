# The country north of Mohipur: flowering trees, crops, mud houses, granaries, cattle, trellises, a bamboo bridge, the river port with its launch
import math,numpy as np
import kit as K,green
from kit import M,smooth,norm
from green import pipe,limb,broad
pi=math.pi;BAM=(.74,.62,.36);MUD=(.66,.54,.42);STR=(.78,.64,.36);WD=(.46,.32,.21)
def cardsV(m,C,O,RH,size,layer,r,shade,c0,c1,up=.14,tilt=.45):
    """leaf cards that keep their picture upright, for flowers that hang or stand"""
    k=len(C);out=norm((C-O)/RH[:,[0,1,0]]);d=out+r.normal(size=(k,3))*tilt;d[:,1]*=.35;d=norm(d);U=norm(np.array([0,1.,0])+r.normal(size=(k,3))*up);u=norm(np.cross(U,d));v=norm(np.cross(d,u));sz=size*r.uniform(.78,1.2,(k,1))/2;u=u*sz;v=v*sz
    P=np.stack([C-u-v,C+u-v,C+u+v,C-u-v,C+u+v,C-u+v],1);q=(P-O[:,None])/RH[:,None,[0,1,0]];N=norm(norm(q)*(1,1.15,1)+(0,.30,0));L=np.linalg.norm(q,axis=2);t=np.clip(q[...,1]*.55+.42,0,1);t=np.clip(t*.75+.25*shade[:,None],0,1)
    col=(np.asarray(c0)+(np.asarray(c1)-np.asarray(c0))*t[...,None])*r.uniform(.92,1.08,(k,1,1));ao=np.clip((.46+.56*t)*np.clip(.6+.45*L,.5,1),.34,1);m.raw(P.reshape(-1,3),N.reshape(-1,3),np.tile([(0,1),(1,1),(1,0),(0,1),(1,0),(0,0)],(k,1)),col.reshape(-1,3),4,layer,ao.reshape(-1))
def padsV(m,P,layer,r,n,size,c0,c1,low=.35):
    P=np.asarray(P);w=P[:,3]**2;k=r.choice(len(P),n,p=w/w.sum());D=norm(r.normal(size=(n,3)));f=r.random(n)<low;D[:,1]=np.where(f,-np.abs(D[:,1])*.6,np.abs(D[:,1])*.9);C=P[k,:3]+D*P[k][:,[3,4,3]]*r.uniform(.75,1.05,(n,1));lo,hi=P[:,1].min(),P[:,1].max()+1e-3;cardsV(m,C,P[k,:3],P[k][:,[3,4]],size,layer,r,np.clip((C[:,1]-lo)/(hi-lo+.5),0,1),c0,c1)
F0=(.66,.64,.60);F1=(1.16,1.12,1.0)
def tree(seed,H,W,lod,parts,style='dome',tc=(.80,.78,.74),dens=1.,th=.30,bare=False):
    """trunk, limbs and pads as in green.broad, but the pads may carry several pictures: parts = (layer, share, upright)"""
    r=np.random.default_rng(seed);m=M();fk=np.array([r.normal()*.25,H*th,r.normal()*.25]);R0=W*.058;P=[]
    if lod==0:
        t=np.linspace(0,1,7)[:,None];pipe(m,np.array([0,-.15,0])+(fk+(0,.15,0))*t+np.array([.12,0,.08])*np.sin(t*5+seed)*t*(1-t)*4,[R0*q for q in(1.75,1.22,1.02,.94,.88,.84,.62)],tc,10)
        for k in range(5):a=k*1.257+.3;c,s_=math.cos(a),math.sin(a);pipe(m,[(c*R0*.35,1.0,s_*R0*.35),(c*R0*.75,.45,s_*R0*.75),(c*R0*1.35,.12,s_*R0*1.35),(c*R0*2.2,-.12,s_*R0*2.2)],[R0*.40,R0*.48,R0*.40,R0*.20],tc,6)
    elif lod==1:limb(m,(0,-.1,0),fk,R0,R0*.66,tc,5,1,r,.0)
    else:m.tube((0,0,0),(0,H*.6,0),R0,tc,10,0,3,R0*.5)
    ST=dict(dome=((6,.58,.45,.40,.68),(5,.52,.66,.40,.68),(3,.26,.84,.38,.68)),storey=((5,.74,.40,.40,.20),(5,.60,.58,.40,.20),(4,.44,.76,.36,.20),(2,.16,.92,.30,.24)),umb=((5,.70,.60,.36,.46),(5,.42,.80,.36,.46),(1,.0,.92,.40,.46)))[style]
    for n_,q0,y0,rr,fl in ST:
        for k in range(n_):a=k*2*pi/n_+r.normal()*.25+y0*7;q=W*q0*r.uniform(.88,1.08);P.append((q*math.cos(a),H*(y0+r.normal()*.025),q*math.sin(a),W*rr*r.uniform(.85,1.12),W*rr*fl*r.uniform(.9,1.1)))
    if lod<2:
        for k,p in enumerate(P):
            if lod==0 and(k%2==0 or k<6 or bare) or lod and k%3==0:limb(m,fk*(1,min(.98,p[1]/H/th*.62) if style=='storey' else .92+.08*(k%2),1),(p[0]*.86,p[1]-p[4]*.35,p[2]*.86),R0*.40,R0*.07,tc,4 if lod==0 else 3,2 if lod==0 else 1,r)
    n,sz={0:(640,1.22),1:(160,2.25),2:(38,4.2)}[lod];sz*=W/5.*(1.12 if style!='dome' else 1.05)
    for layer,share,up in parts:
        q=max(6,int(n*dens*share))
        if up:padsV(m,P,layer,r,q,sz*1.1,F0,F1)
        else:green.pads(m,P,layer,r,q,sz,F0 if layer>2 and layer!=15 else (.62,.74,.66),F1 if layer>2 and layer!=15 else (1.20,1.14,.86))
    return m.arr()
def stand(layer,seed,s,h,n=3,lod=0,c0=(.60,.60,.56),c1=(1.14,1.12,1.0)):
    r=np.random.default_rng(seed);m=M();n=n if lod==0 else 2
    for k in range(n):
        a=k*pi/n+r.normal()*.12;u=np.array([math.cos(a),0,math.sin(a)])*s*.5;v=np.array([-math.sin(a),0,math.cos(a)])*r.uniform(-.10,.10)*s;H=np.array([0,h,0])+v;c,d=np.array(c0),np.array(c1)
        m.raw([-u,u,u+H,-u,u+H,-u+H],norm(np.array((0,1.,0))+v),[(0,1),(1,1),(1,0),(0,1),(1,0),(0,0)],np.array([c,c,d,c,d,d]),4,layer,np.array([.5,.5,1,.5,1,1]))
    return m.arr()
def supa(seed,lod=0,H=11.):   # betel palm: a thin ringed stem, a green shaft, a small crown
    r=np.random.default_rng(seed);m=M();n={0:9,1:3,2:1}[lod];b=r.uniform(-.5,.5);px=lambda t:np.array([b*t*t,H*t,0]);tc=np.array((.72,.72,.66))
    for k in range(n):m.tube(px(k/n),px((k+1)/n),.095*(1.25 if k==0 else 1.02),tuple(tc*(1-.12*(k%2))),10,0,{0:7,1:4,2:3}[lod],.09)
    top=px(1);m.tube(top,top+(0,.95,0),.12,(.40,.62,.24),1,0,6,.07);top=top+(0,.9,0);nf={0:9,1:7,2:5}[lod];ns={0:5,1:3,2:2}[lod]
    if lod==0:
        for k in range(7):a=k*.9;m.ball(px(1)+(math.cos(a)*.20,-.25-.1*(k%2),math.sin(a)*.20),.06,(.90,.52,.14),1,0,5)
    for k in range(nf):
        a=k*2.4;q=k/nf;d=np.array([math.cos(a),0,math.sin(a)]);sd=np.array([-d[2],0,d[0]]);p=top.copy();Q=[p.copy()];an=1.25-1.0*q;L=1.9*r.uniform(.9,1.1)
        for i in range(ns):p=p+(d*math.cos(an)+np.array([0,1,0])*math.sin(an))*L/ns;an-=1.7*(.5+i/ns)/ns;Q.append(p.copy())
        for i in range(ns):
            u=norm(np.cross(sd,Q[i+1]-Q[i]));u=u if u[1]>0 else -u;e=sd*.46;u0,u1=i/ns,(i+1)/ns;m.raw([Q[i]-e,Q[i+1]-e,Q[i+1]+e,Q[i]-e,Q[i+1]+e,Q[i]+e],u,[(u0,0),(u1,0),(u1,1),(u0,0),(u1,1),(u0,1)],(.92,1.08,.72),4,0,.92-.25*q)
    return m.arr()
def flat(m,x0,x1,z0,z1,y0,y1,step,yaw_,c,n=6):pass
def khut(kind=0):
    """a homestead house: a raised clay floor, mud walls with a painted foot, a thick straw roof on bamboo; kind 1: tin roof and plank walls painted"""
    m=M();r=np.random.default_rng(30+kind);W,D,H=6.6,4.2,2.35;m.box((0,.20,.55),(W+1.5,.56,D+3.0),tuple(np.array(MUD)*.86),1);m.box((0,.10,2.95),(2.2,.24,.7),tuple(np.array(MUD)*.80),1);y=.48;t=.22
    wall=tuple(np.array(MUD)*1.08) if kind==0 else (.34,.56,.62);foot=(.40,.30,.24) if kind==0 else (.24,.40,.44)
    def w(c,s):m.box(c,s,wall,1 if kind==0 else 5);m.box((c[0],y+.20,c[2]),(s[0]+.03,.40,s[2]+.03),foot,1)
    w((0,y+H/2,-D/2),(W,H,t));[w((sx*W/2,y+H/2,0),(t,H,D)) for sx in(-1,1)];w((-2.15,y+H/2,D/2),(2.3,H,t));w((2.15,y+H/2,D/2),(2.3,H,t));m.box((0,y+H-.18,D/2),(2.0,.36,t),wall,1)
    m.box((0,y+.98,D/2-.03),(1.14,1.96,.07),(.30,.20,.13) if kind==0 else (.70,.30,.16),5);[m.box((sx*.72,y+.98,D/2+.02),(.12,1.98,.12),WD,5) for sx in(-1,1)]
    for sx in(-2.1,2.1):
        m.box((sx,y+1.32,D/2+.05),(.86,.80,.08),(.10,.08,.06),1)
        for k in range(5):m.box((sx-.32+k*.16,y+1.32,D/2+.10),(.035,.80,.035),BAM,5)
    if kind==0:   # alpona-like white dots and band on the clay
        for k in range(17):x=-3.0+k*.375;(abs(x)>1.1) and m.box((x,y+.62,D/2+.115),(.10,.10,.01),(.94,.92,.86),1)
    for x in(-3.2,-1.6,1.6,3.2):m.tube((x,y,3.35),(x,y+2.0,3.35),.055,BAM,5,0,6)
    m.tube((-3.35,y+2.0,3.35),(3.35,y+2.0,3.35),.05,BAM,5,0,6)
    # roof: hipped straw with a thick ragged eave, or tin
    e=.62;R=[(-W/2-e,-D/2-e),(W/2+e,-D/2-e),(W/2+e,D/2+1.55+e*.5),(-W/2-e,D/2+1.55+e*.5)];yt=y+H-.12;top=yt+(2.05 if kind==0 else 1.45);ra,rb=np.array((-W*.24,top,.35)),np.array((W*.24,top,.35));A=[np.array((x,yt-(.42 if z>0 else .0),z)) for x,z in R]
    if kind==0:
        q=M();F=[(A[0],A[1],rb,ra),(A[2],A[3],ra,rb),(A[1],A[2],rb,rb),(A[3],A[0],ra,ra)]
        for a,b,c_,d in F:
            n=9
            for k in range(n):   # courses of straw, each a little proud of the one below
                u0,u1=k/n,(k+1.12)/n;l0,l1=a+(d-a)*u0,b+(c_-b)*u0;h0,h1=a+(d-a)*min(u1,1),b+(c_-b)*min(u1,1);o=norm(np.cross(b-a,(d+c_)/2-(a+b)/2))[0:3];o=o if o[1]>0 else -o;g=np.array(STR)*r.uniform(.80,1.06);m.quad(l0+o*.13,l1+o*.13,h1+o*.03,h0+o*.03,tuple(g),1);m.quad(l0+o*.13,l0-o*.03,l1-o*.03,l1+o*.13,tuple(g*.62),1)
        m.tube(ra+(-.15,.05,0),rb+(.15,.05,0),.17,tuple(np.array(STR)*.82),1,0,7)
        for k in range(7):x=ra[0]+(rb[0]-ra[0])*k/6;m.tube((x-.12,top+.02,.35-.42),(x+.12,top+.02,.35+.42),.03,BAM,5,0,4)
        m.quad(A[0],A[3],A[2],A[1],(.34,.27,.18),1)
    else:
        for a,b,c_,d in((A[1],A[0],ra,rb),(A[3],A[2],rb,ra)):l=np.linalg.norm(b-a);m.raw([a,b,c_,a,c_,d],norm(np.cross(b-a,d-a))*(1 if np.cross(b-a,d-a)[1]>0 else -1),[(0,0),(l,0),(l*.75,1),(0,0),(l*.75,1),(l*.25,1)],(.86,.40,.26),13)
        for a,b,c_ in((A[2],A[1],rb),(A[0],A[3],ra)):n=np.cross(b-a,c_-a);l=np.linalg.norm(b-a);m.raw([a,b,c_],norm(n)*(1 if n[1]>0 else -1),[(0,0),(l,0),(l/2,1)],(.80,.36,.24),13)
        m.tube(ra,rb,.07,(.70,.32,.22),3,0,6)
    return m.arr()
def gola():   # the round granary on stilts
    m=M();[m.tube((math.cos(a)*.95,0,math.sin(a)*.95),(math.cos(a)*.95,.62,math.sin(a)*.95),.09,WD,5,0,6) for a in np.arange(6)*pi/3];q=M();q.lathe([(1.0,.60),(1.38,1.0),(1.45,1.7),(1.36,2.5),(1.25,2.7)],BAM,6,0,20);m.a.append(smooth(q.arr(),60));m.lathe([(0,.62),(1.05,.62)],WD,5,0,14)
    for y in(.95,1.4,1.9,2.4):R=np.interp(y,[.6,1.,1.7,2.5],[1.02,1.40,1.47,1.38]);[m.tube((R*math.cos(a),y,R*math.sin(a)),(R*math.cos(a+.45),y,R*math.sin(a+.45)),.03,(.55,.42,.24),5,0,4) for a in np.arange(14)*2*pi/14]
    for k in range(5):a,b=k/5,(k+1.15)/5;m.lathe([(1.95*(1-a)+.04,2.45+1.45*a+.06),(max(.03,1.95*(1-b)),2.45+1.45*min(b,1))],tuple(np.array(STR)*(.84+.09*(k%3))),1,0,18)
    return m.arr()
def tubes(m,P,R,c,n):   # a bent limb of flesh: plain skin, no bark
    P=np.asarray(P,float);T=norm(np.gradient(P,axis=0));u=np.cross(T[0],(0,0,1) if abs(T[0][2])<.9 else (1,0,0));u/=np.linalg.norm(u);t=np.linspace(0,2*pi,n+1);RG=[];NG=[]
    for p,r_,d in zip(P,R,T):u=u-d*(u@d);u/=np.linalg.norm(u);v=np.cross(d,u);N=np.cos(t)[:,None]*u+np.sin(t)[:,None]*v;RG.append(p+N*r_);NG.append(N)
    for k in range(len(P)-1):
        A,B,Na,Nb=RG[k],RG[k+1],NG[k],NG[k+1];i=np.arange(n);j=i+1;m.raw(np.stack([A[i],A[j],B[j],A[i],B[j],B[i]],1).reshape(-1,3),np.stack([Na[i],Na[j],Nb[j],Na[i],Nb[j],Nb[i]],1).reshape(-1,3),0,c,1)
def plantain(seed,lod=0):
    """a clump of banana plants: sheathed stems, long torn leaves that arch over, dry ones hanging, a bunch with its purple bud"""
    r=np.random.default_rng(seed);m=M();S=((0,0,2.7,1.),(.55,.35,2.0,.8),(-.45,.5,1.3,.6)) if lod==0 else ((0,0,2.7,1.),(.5,.4,1.8,.75))
    for q,(x0,z0,H,s) in enumerate(S):
        o=np.array([x0,0,z0]);b=r.normal(size=2)*.10;top=o+(b[0],H,b[1]);n=9 if lod==0 else 5;m.tube(o,(o+top)/2,.17*s,(.52,.58,.30),1,0,n,.14*s);m.tube((o+top)/2,top,.14*s,(.56,.66,.32),1,0,n,.085*s)
        if lod==0:[m.tube(o+(top-o)*t,o+(top-o)*(t+.13),.175*s*(1-.35*t),(.46,.40,.24),1,0,7,.15*s*(1-.35*t)) for t in(.02,.22,.44)]
        nl=(10 if q==0 else 7) if lod==0 else 6;ns=6 if lod==0 else 3
        for k in range(nl):
            f=k/nl;dead=f>.84 and q==0;a=k*2.39996+q;d=np.array([math.cos(a),0,math.sin(a)]);sd=np.array([-d[2],0,d[0]]);an=1.38-1.15*f-(1.5 if dead else 0);L=2.5*s*r.uniform(.88,1.08);p=top.copy();P=[p.copy()]
            for i in range(ns):p=p+(d*math.cos(an)+np.array([0,1,0])*math.sin(an))*L/ns;an-=(1.5+.5*f)*(.45+1.1*i/ns)/ns;P.append(p.copy())
            tw=r.normal()*.25;c=(1.05,.74,.42) if dead else (1.02,1.08,.86) if f<.5 else (.90,.98,.80)
            for i in range(ns):
                t=P[i+1]-P[i];u=norm(np.cross(sd,t));u=u if u[1]>0 else -u;e0=norm(sd+u*tw)
                for sg in(-1,1):   # folded along the rib like a roof
                    e=(e0*sg-u*.38)*.62*s*(1.02 if not dead else .7);u0,u1=i/ns,(i+1)/ns;v0,v1=.5,.5+.5*sg;na=norm(u-e0*sg*.0);nb=norm(u+e0*sg*.55);g=.66+.36*u0;m.raw([P[i],P[i+1],P[i+1]+e,P[i],P[i+1]+e,P[i]+e],np.array([na,na,nb,na,nb,nb]),[(u0,v0),(u1,v0),(u1,v1),(u0,v0),(u1,v1),(u0,v1)],np.array(c)*(.80+.25*(1-f)),4,8,np.clip(g-.25*f,.35,1))
        if q==0 and lod==0:
            a=.8;d=np.array([math.cos(a),0,math.sin(a)]);C=[top,top+d*.35+(0,.18,0),top+d*.62+(0,-.15,0),top+d*.68+(0,-.75,0),top+d*.68+(0,-1.05,0)];tubes(m,C,[.05,.045,.04,.035,.03],(.52,.62,.26),6)
            for h in range(5):[m.ball(C[2]+(0,-.08-h*.125,0)+np.array([math.cos(k*.9+h),.02,math.sin(k*.9+h)])*(.15-.012*h),.045,(.56,.70,.20) if h>1 else (.80,.74,.22),1,0,5,.075) for k in range(7)]
            m.ball(C[4]+(0,-.10,0),.075,(.42,.12,.22),1,0,7,.15)
    return m.arr()
def cow(col=(.72,.50,.32),graze=False,sc=1.):
    m=M();q=M();c=np.array(col);sec=[]
    for z,y,rx,ry in((-.92,1.10,.10,.14),(-.86,1.06,.24,.30),(-.62,1.04,.31,.36),(-.20,.99,.34,.37),(.25,.99,.32,.38),(.55,1.04,.27,.37),(.78,1.10,.19,.27),(.90,1.14,.11,.17)):sec.append([(rx*math.cos(a),y+ry*math.sin(a),z) for a in np.arange(12)*pi/6])
    q.loft(sec,tuple(c),1);q.ball((0,1.33,.50),.20,tuple(c*.97),1,0,10,.17);m.a.append(smooth(q.arr(),70))
    hd=np.array((0,.52,1.30)) if graze else np.array((0,1.50,1.34));nk=np.array((0,1.18,.80));q=M()
    tubes(q,[nk,(nk+hd)/2+(0,-.02 if graze else .02,.02),hd],[.20,.155,.12],tuple(c),8);m.a.append(smooth(q.arr(),70));f=np.array((0,-.80,.42)) if graze else np.array((0,-.34,.80));f=f/np.linalg.norm(f);q=M();tubes(q,[hd-f*.10,hd+f*.10,hd+f*.30,hd+f*.42],[.11,.135,.095,.075],tuple(c*1.02),8);m.a.append(smooth(q.arr(),70));m.ball(hd+f*.44,.078,(.16,.12,.11),1,0,7)
    for s in(-1,1):
        m.tube(hd+(s*.08,.08,-.02),hd+(s*.17,.24,.02),.030,(.30,.26,.22),1,0,5,.016);m.tube(hd+(s*.17,.24,.02),hd+(s*.13,.36,.06),.016,(.22,.18,.16),1,0,4,.004);e=hd+(s*.10,.03,-.03);m.raw([e,e+(s*.20,.03,-.03),e+(s*.17,-.09,-.02)],(0,.2,1),0,tuple(c*.8),1);m.raw([e,e+(s*.17,-.09,-.02),e+(s*.20,.03,-.03)],(0,.2,-1),0,tuple(c*.7),1);m.ball(hd+f*.12+(s*.115,.03,0),.020,(.04,.03,.03),1,0,5)
        for z,b in((.60,.02),(-.66,-.06)):tubes(m,[(s*.17,.88,z),(s*.18,.48,z+b),(s*.17,.10,z)],[.095,.052,.045],tuple(c*.92),6);m.tube((s*.17,.10,z),(s*.17,0,z+.01),.055,(.14,.12,.11),1,0,6)
    tubes(m,[(0,1.24,-.92),(0,1.05,-1.06),(0,.62,-1.04)],[.028,.020,.014],tuple(c*.85),5);m.ball((0,.54,-1.04),.045,(.10,.08,.07),1,0,5,.11);m.ball((0,.66,-.42),.13,(.80,.60,.52),1,0,7,.09)
    a=m.arr();a[:,:3]*=sc;return a
def hash_():   # a duck on the water
    m=M();q=M();q.loft([[(rx*math.cos(a),y+ry*math.sin(a),z) for a in np.arange(8)*pi/4] for z,y,rx,ry in((-.22,.13,.02,.02),(-.15,.09,.07,.06),(0,.07,.10,.085),(.12,.08,.07,.07),(.17,.10,.02,.03))],(.94,.92,.86),1);m.a.append(smooth(q.arr(),70));tubes(m,[(0,.12,.12),(0,.23,.17),(0,.27,.18)],[.035,.026,.03],(.94,.92,.86),6);m.ball((0,.28,.19),.042,(.94,.92,.86),1,0,7);m.box((0,.27,.255),(.04,.018,.07),(.94,.60,.12),1);return m.arr()
def macha(seed=0,lod=0):   # a bamboo trellis with gourds
    r=np.random.default_rng(40+seed);m=M();L,D,H=6.,3.6,1.75
    if lod==0:
        for x in np.linspace(-L/2,L/2,4):
            for z in(-D/2,0,D/2):m.tube((x,0,z),(x+r.normal()*.05,H,z),.035,BAM,5,0,5)
        for z in np.linspace(-D/2,D/2,6):m.tube((-L/2-.2,H,z),(L/2+.2,H,z),.022,BAM,5,0,4)
        for x in np.linspace(-L/2,L/2,9):m.tube((x,H+.03,-D/2-.2),(x,H+.03,D/2+.2),.022,BAM,5,0,4)
    n=150 if lod==0 else 34;C=np.stack([r.uniform(-L/2,L/2,n),H+.10+r.normal(size=n)*.07,r.uniform(-D/2,D/2,n)],1);O=C-(0,.5,0);green.cards2(m,C,O,np.tile([1.,.55],(n,1)),.80 if lod==0 else 1.6,15,r,r.random(n),(.62,.74,.58),(1.18,1.16,.80),.5)
    if lod==0:
        for k in range(13):
            x,z=r.uniform(-L/2,L/2),r.uniform(-D/2,D/2);h=r.uniform(.30,.55);m.tube((x,H,z),(x,H-.12,z),.010,(.4,.5,.2),1,0,3);m.ball((x,H-.12-h*.62,z),.10,(.62,.78,.42),1,0,8,h*.42);m.ball((x,H-.16-h*.18,z),.055,(.66,.80,.46),1,0,6,h*.3)
        for k in range(10):x,z=r.uniform(-L/2,L/2),r.uniform(-D/2,D/2);m.ball((x,H+.32,z),.06,(.98,.86,.20),1,0,5,.03)
    return m.arr()
def shako():   # the one-pole bamboo bridge, twelve metres
    m=M();Z=np.linspace(-6,6,7);y=lambda z:.62-.012*z*z*.8
    for z in Z[1:-1]:m.tube((-.55,-4.6,z),(.32,y(z)+1.05,z),.055,BAM,5,0,6);m.tube((.55,-4.6,z),(-.32,y(z)+.12,z),.055,BAM,5,0,6)
    for a,b in zip(Z[:-1],Z[1:]):
        for x in(-.13,0.,.13):m.tube((x,y(a),a),(x,y(b),b),.062,tuple(np.array(BAM)*(.92+.1*(x>0))),5,0,6)
        m.tube((.32,y(a)+.98,a),(.32,y(b)+.98,b),.036,BAM,5,0,5)
    return m.arr()
def launch(lod=0):
    """a two-deck river launch: white steel, coloured bands, rows of windows, awning, funnel"""
    m=M();q=M();L,B=27.,3.3;n=15;S=[]
    for t in np.linspace(-1,1,n):w=B*(1-max(0,t)**3.2*.94)*(1-max(0,-t)**6*.18);b=.10+max(0,t)**3*.95;z=t*L/2;S.append([(-w,1.55+max(0,t)**2*.9,z),(-w*.96,.55+b*.3,z),(-w*.62,-.55+b,z),(w*.62,-.55+b,z),(w*.96,.55+b*.3,z),(w,1.55+max(0,t)**2*.9,z)])
    q.loft(S,(.60,.12,.10),3,1,False);m.a.append(smooth(q.arr(),50))
    for a,b in zip(S[:-1],S[1:]):
        for i in(0,5):
            p0,p1=np.array(a[i]),np.array(b[i]);m.tube(p0,p1,.07,(.95,.95,.93),1,0,5);u=np.array([0,-.42,0]);sg=(1 if i else -1)*.02;m.quad(p0+(sg,0,0),p1+(sg,0,0),p1+u+(sg,0,0),p0+u+(sg,0,0),(.94,.94,.92),3) if i else m.quad(p1+(sg,0,0),p0+(sg,0,0),p0+u+(sg,0,0),p1+u+(sg,0,0),(.94,.94,.92),3)
    m.box((0,1.50,-1.2),(6.1,.10,23.),(.46,.42,.38),3);C=(.95,.95,.93)
    for d,(y,z0,z1,w) in enumerate(((1.55,-12.2,7.4,5.3),(4.05,-11.6,5.6,5.0))):
        m.box((0,y+1.15,(z0+z1)/2),(w,2.3,z1-z0),C,3);m.box((0,y+2.38,(z0+z1)/2+.4),(w+1.3,.12,z1-z0+2.2),(.90,.90,.88),3);m.box((0,y+2.30,(z0+z1)/2+.4),(w+1.34,.10,z1-z0+2.24),((.10,.42,.66),(.86,.36,.12))[d],1)
        for s in(-1,1):
            k=int((z1-z0)/1.25)
            for i in range(k):zz=z0+.8+i*1.25;m.box((s*(w/2+.012),y+1.45,zz),(.03,.72,.80),(.08,.16,.20),16)
            m.box((s*(w/2+.02),y+.62,(z0+z1)/2),(.03,.20,z1-z0),((.10,.42,.66),(.86,.36,.12))[d],1)
            if lod==0:
                X=s*(w/2+.58)
                for h in(.45,.85):m.tube((X,y+h,z0),(X,y+h,z1+.9),.022,(.92,.92,.92),3,0,4)
                for zz in np.arange(z0,z1+1,1.7):m.tube((X,y,zz),(X,y+2.3,zz),.028,(.92,.92,.92),3,0,4)
    y=6.45;m.box((0,y+.95,3.4),(3.0,1.9,2.6),C,3);m.box((0,y+1.25,4.72),(2.6,.7,.04),(.06,.12,.16),16);[m.box((s*1.51,y+1.25,3.5),(.04,.7,1.6),(.06,.12,.16),16) for s in(-1,1)];m.box((0,y+1.98,3.4),(3.5,.12,3.2),(.10,.42,.66),1)
    m.tube((0,y,-6.),(0,y+2.0,-6.2),.42,(.86,.36,.12),3,0,12,.38);m.tube((0,y+1.4,-6.15),(0,y+1.75,-6.17),.44,(.96,.96,.94),1,0,12);m.tube((0,y+2.,3.2),(0,y+4.4,3.1),.05,(.9,.9,.9),3,0,5);[m.lathe([(.30,-.09),(.40,0),(.30,.09),(.20,0),(.30,-.09)],(.92,.34,.12),1,0,10,(s*1.6,y+.5,1.9)) for s in(-1,1)]
    m.box((0,2.05,11.2),(1.2,.35,.9),(.36,.34,.32),3);return m.arr()
def pontn():   # the floating stage with its roof and the gangway to the bank (towards -z)
    m=M();m.box((0,.35,0),(16.,1.1,6.),(.34,.36,.38),3);m.box((0,.93,0),(16.,.08,6.),(.58,.42,.28),5);[m.lathe([(.36,-.14),(.52,0),(.36,.14)],(.08,.08,.08),1,0,10,(x,.45,3.08)) for x in(-6,-3,0,3,6)]
    for x in(-6.5,-2.2,2.2,6.5):
        for z in(-2.2,2.2):m.tube((x,.95,z),(x,3.7,z),.07,(.90,.90,.88),3,0,6)
    g=M();K.gable(g,14.6,5.8,3.7,1.0,.4,(.30,.52,.66),13);m.a.append(g.arr());[m.box((x,1.25,-1.6),(2.6,.08,.5),(.60,.42,.26),5) for x in(-4.6,0,4.6)]
    for s in(-1,1):m.tube((s*1.05,1.0,-3.),(s*1.05,3.9,-13.),.07,(.40,.42,.44),3,0,5);m.tube((s*1.05,1.95,-3.),(s*1.05,4.85,-13.),.04,(.88,.88,.86),3,0,5);[m.tube((s*1.05,1.0+k*.483,-3-k*1.667),(s*1.05,1.95+k*.483,-3-k*1.667),.035,(.88,.88,.86),3,0,4) for k in range(7)]
    for k in range(24):z=-3.2-k*.41;m.box((0,1.0+(-z-3)*.29,z),(2.0,.06,.36),tuple(np.array((.60,.44,.28))*(.86+.2*(k%3)/2)),5)
    return m.arr()
def palnao(c=(.86,.42,.16)):   # a country boat under a patched sail
    m=M();q=M();S=[]
    for t in np.linspace(-1,1,13):w=.95*max(0,1-abs(t)**2.4)**.7+.03;y=.95*abs(t)**2.6;z=4.6*t;S.append([(-w,y+.55,z),(-w*.8,y+.12,z),(0,y-.18,z),(w*.8,y+.12,z),(w,y+.55,z)])
    q.loft(S,(.30,.20,.14),5,0,False);m.a.append(smooth(q.arr(),60));[m.tube(a[i],b[i],.045,(.44,.30,.18),5,0,4) for a,b in zip(S[:-1],S[1:]) for i in(0,4)];m.box((0,.40,0),(1.5,.05,6.2),(.56,.42,.28),5)
    q=M();q.loft([[(.86*math.cos(a),.5+.95*math.sin(a),z) for a in np.linspace(0,pi,9)] for z in(-3.2,-1.4,.0)],(.74,.60,.36),6,0,False);m.a.append(smooth(q.arr(),60));m.tube((0,.4,1.3),(0,6.2,1.2),.06,WD,5,0,6);m.tube((-1.9,2.0,1.35),(1.9,2.0,1.35),.035,WD,5,0,5);m.tube((-1.5,5.7,1.3),(1.5,5.7,1.3),.03,WD,5,0,5);n=6;P=lambda u,v:np.array([(u-.5)*(3.7-.8*v),2.0+3.7*v,1.35+.85*math.sin(pi*u)*math.sin(pi*(v*.8+.1))]);r=np.random.default_rng(4);cc=np.array([c,(.90,.84,.70),(.20,.40,.46),(.78,.24,.16)])
    for i in range(n):
        for j in range(n):k=tuple(cc[0 if r.random()<.62 else r.integers(1,4)]*r.uniform(.9,1.05));a,b,d,e=P(i/n,j/n),P((i+1)/n,j/n),P((i+1)/n,(j+1)/n),P(i/n,(j+1)/n);nn=norm(np.cross(b-a,e-a));m.quad(a,b,d,e,k,33);m.quad(b,a,e,d,k,33)
    return m.arr()
def kol():   # the tube well on its slab
    m=M();m.box((0,.08,0),(2.4,.16,2.0),(.66,.64,.60),7);m.box((0,.20,-.94),(2.4,.14,.12),(.62,.60,.56),7);C=(.20,.36,.30);m.tube((0,.1,0),(0,.82,0),.055,C,3,0,8);m.tube((0,.82,0),(0,1.22,0),.10,C,3,0,10);m.tube((0,1.02,0),(0,.94,.34),.045,C,3,0,7);m.tube((0,1.22,0),(0,1.40,0),.02,C,3,0,5);m.tube((0,1.36,.16),(0,1.44,-.10),.028,C,3,0,5);m.tube((0,1.44,-.10),(0,.98,-.72),.026,C,3,0,5);q=M();q.lathe([(.05,0),(.20,.06),(.24,.18),(.16,.32),(.10,.36),(.13,.42)],(.72,.74,.76),16,0,12,(.02,.16,.42));m.a.append(smooth(q.arr(),60));return m.arr()
def bera():   # a woven bamboo fence, four metres
    m=M();[m.tube((x,0,0),(x,1.25,0),.035,WD,5,0,5) for x in(-2,-.67,.67,2)];r=np.random.default_rng(3)
    for k in range(26):x=-1.95+k*.156;m.box((x,.60,.02*(-1)**k),(.115,1.05+.12*r.random(),.02),tuple(np.array(BAM)*r.uniform(.78,1.06)),5)
    [m.box((0,y,0),(4.05,.05,.07),tuple(np.array(BAM)*.8),5) for y in(.28,.92)];return m.arr()
def dori():   # washing on a line
    m=M();[m.tube((x,0,0),(x+.05,2.0,0),.04,BAM,5,0,5) for x in(-2.6,2.6)];m.tube((-2.6,1.92,0),(2.6,1.92,0),.012,(.8,.8,.7),1,0,3);x=-2.35
    for w,h,c in((.9,1.35,(.76,.12,.16)),(.7,.75,(.92,.90,.84)),(1.0,1.45,(.10,.40,.30)),(.6,.7,(.90,.62,.14)),(.75,1.0,(.16,.30,.58))):
        P=[(x,1.92,0),(x+w,1.92,0),(x+w-.02,1.92-h,.10),(x+.03,1.92-h,.05)];m.quad(*P,c,33);m.quad(P[1],P[0],P[3],P[2],c,33);x+=w+.12
    return m.arr()
def gudam():   # a long store by the river: brick to the sill, tin above
    m=M();W,D,H=16.,9.,4.2;m.box((0,.15,0),(W+1.2,.42,D+1.6),(.62,.60,.56),7);m.box((0,.95,0),(W,1.4,D),(.62,.34,.26),7)
    for s,c in((1,(.42,.56,.52)),(-1,(.40,.54,.50))):m.raw([(-W/2*s,1.6,s*D/2),(W/2*s,1.6,s*D/2),(W/2*s,H,s*D/2),(-W/2*s,1.6,s*D/2),(W/2*s,H,s*D/2),(-W/2*s,H,s*D/2)],(0,0,s),[(0,0),(W,0),(W,1),(0,0),(W,1),(0,1)],c,13);m.raw([(s*W/2,1.6,s*D/2),(s*W/2,1.6,-s*D/2),(s*W/2,H,-s*D/2),(s*W/2,1.6,s*D/2),(s*W/2,H,-s*D/2),(s*W/2,H,s*D/2)],(s,0,0),[(0,0),(D,0),(D,1),(0,0),(D,1),(0,1)],c,13)
    for x in(-5,0,5):m.box((x,1.75,D/2+.04),(2.6,3.,.10),(.26,.34,.36),3);[m.box((x,.6+k*.42,D/2+.10),(2.6,.05,.03),(.40,.48,.50),3) for k in range(7)]
    g=M();K.gable(g,W,D,H,2.0,.7,(.62,.36,.28),13);m.a.append(g.arr());return m.arr()
def thela():   # sacks and baskets waiting for the boat
    m=M();r=np.random.default_rng(8)
    for k in range(16):y=(k//7)*.34;m.ball((-1.3+(k%7)*.44+r.normal()*.03,.20+y,(k%2)*.55-.2),.27,tuple(np.array((.80,.72,.54))*r.uniform(.86,1.05)),1,0,7,.19)
    for k in range(4):q=M();q.lathe([(.30,0),(.42,.34),(.46,.36),(.40,.34),(.0,.32)],BAM,6,0,12,(1.9+(k%2)*.95,0,-.4+(k//2)*.95));m.a.append(q.arr());m.ball((1.9+(k%2)*.95,.36,-.4+(k//2)*.95),.34,((.36,.62,.20),(.86,.24,.14),(.52,.20,.42),(.94,.86,.72))[k],1,0,8,.13)
    return m.arr()
NAMES=[];SOLID=[]
def meshes(E):
    def T(n,f,d=None):E.m[n]=[f(0),f(1),f(2)];NAMES.append(n)
    def one(n,a,solid=True):E.m[n]=[a];NAMES.append(n);solid and SOLID.append(n)
    for i in range(2):
        T(f'sona{i}',lambda l:tree(201+i,(8.4,7.6)[i],(3.9,3.5)[i],l,((16,.62,1),(15,.38,0))));T(f'jaru{i}',lambda l:tree(211+i,(8.8,7.8)[i],(3.9,3.5)[i],l,((17,.80,0),(15,.20,0))))
        T(f'badam{i}',lambda l:tree(221+i,(9.,8.)[i],(4.4,3.9)[i],l,((18,.62,0),(15,.38,0)),'storey',dens=.9));T(f'lalp{i}',lambda l:tree(231+i,(8.2,7.4)[i],(4.0,3.6)[i],l,((19,.60,0),(2,.40,0))))
        T(f'supa{i}',lambda l:supa(251+i,l,(11.,9.4)[i]))
    E.m['banana']=[plantain(5,0),plantain(5,1)];E.d['banana']=(26,);NAMES.append('banana')
    T('shim0',lambda l:tree(241,15.,5.2,l,((26,1.,0),),'umb',(.74,.72,.68),.62,.40,True));T('jack0',lambda l:tree(245,8.6,3.9,l,((15,1.,0),)))
    for n,l in(('sh_joba',20),('sh_gend',21)):E.m[n]=[green.bush(260+l,l,1.0 if l==20 else .8,k) for k in(0,1)];E.d[n]=(26,);NAMES.append(n)
    for n,l,s,h in(('padi',23,1.25,1.0),('padg',24,1.2,.86),('must',22,1.25,1.02),('kash',25,2.0,2.3)):E.m[n]=[stand(l,270+l,s,h,3 if n!='kash' else 4,k) for k in(0,1)];E.d[n]=(24,) if n!='kash' else (40,);NAMES.append(n)
    one('khut0',khut(0));one('khut1',khut(1));one('gola',gola());one('cow0',cow());one('cow1',cow((.74,.70,.64),True));one('cow2',cow((.22,.18,.17),True));one('goat',cow((.16,.14,.14),False,.52));one('hash',hash_(),False);E.m['macha0']=[macha(0,k) for k in(0,1)];E.d['macha0']=(30,);NAMES.append('macha0');SOLID.append('macha0')
    one('shako',shako(),False);E.m['launch']=[launch(0),launch(1)];E.d['launch']=(60,);NAMES.append('launch');one('pontn',pontn(),False);one('palnao0',palnao(),False);one('palnao1',palnao((.90,.86,.76)),False);one('kol',kol());one('bera',bera());one('dori',dori(),False);one('gudam',gudam());one('thela',thela())
    print('gram',{n:[len(a)//3 for a in E.m[n]] for n in NAMES})

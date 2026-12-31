# speed breakers, the boards that warn of them, and small lanes that leave the road and end at somebody's house
import numpy as np,math,json
import kit as K,world as W
from sites import M
pi=math.pi
def boards(pic):
    from PIL import Image,ImageDraw;import signs
    def one(n,t1,t2,sym):
        S=3;im=Image.new('RGB',(420*S,430*S),(250,250,246));d=ImageDraw.Draw(im);q=lambda L:[(x*S,y*S) for x,y in L];d.rectangle([8*S,8*S,412*S,422*S],outline=(200,18,24),width=9*S)
        d.polygon(q([(210,28),(384,276),(36,276)]),fill=(206,16,22));d.polygon(q([(210,76),(338,252),(82,252)]),fill=(255,214,30));K_=(18,18,20)
        if sym=='hump':d.rectangle([112*S,226*S,308*S,236*S],fill=K_);d.pieslice([158*S,184*S,262*S,276*S],180,360,fill=K_);d.rectangle([150*S,236*S,270*S,280*S],fill=(255,214,30));d.polygon(q([(36,276),(384,276),(338,252),(82,252)]),fill=(206,16,22));d.rectangle([112*S,226*S,308*S,237*S],fill=K_)
        if sym=='school':
            for x,s in((178,1.),(236,.82)):d.ellipse([(x-11*s)*S,(140+30*(1-s)*2)*S,(x+11*s)*S,(162+30*(1-s)*2-4*(1-s))*S],fill=K_);d.line(q([(x,164+50*(1-s)),(x,206+16*(1-s))]),fill=K_,width=int(17*s*S));d.line(q([(x-14*s,240),(x,204),(x+15*s,240)]),fill=K_,width=int(10*s*S),joint='curve');d.line(q([(x-20*s,190+12*(1-s)),(x,174+24*(1-s)),(x+20*s,192+12*(1-s))]),fill=K_,width=int(9*s*S),joint='curve')
        if sym=='market':d.rectangle([203*S,132*S,217*S,206*S],fill=K_);d.ellipse([201*S,216*S,219*S,234*S],fill=K_)
        im=im.resize((420,430),Image.LANCZOS);d=ImageDraw.Draw(im)
        for y,t,z,c in((322,t1,54,(20,24,60)),(385,t2,46,(200,18,24))):
            while d.textlength(t,font=signs.font(z))>380:z-=1
            d.text((210,y),t,font=signs.font(z),fill=c,anchor='mm',stroke_width=1,stroke_fill=c)
        pic.put(n,im.resize((272,278),Image.LANCZOS))
    one('rsb0','সামনে স্পিড ব্রেকার','আস্তে চলুন','hump');one('rsb1','সামনে বাজার','আস্তে চলুন','market');one('rsb2','সামনে স্কুল','আস্তে চলুন','school')
def hump():   # a rounded bar of tar right across the road, painted
    m=M();n=8;w=3.52;P=lambda t:(-.62+1.24*t,.005+.098*math.sin(pi*t)**.8);bars=18
    for i in range(bars):
        x0=-w+2*w*i/bars;x1=-w+2*w*(i+1)/bars;c=(.98,.80,.10) if i%2 else (.07,.07,.08);sk=.16
        for j in range(n):
            (z0,y0),(z1,y1)=P(j/n),P((j+1)/n);a=lambda x,z,y:(min(max(x+sk*z,-w),w),y,z);nz=np.array((0,z1-z0,-(y1-y0)));nz=nz/np.linalg.norm(nz);m.quad(a(x0,z1,y1),a(x1,z1,y1),a(x1,z0,y0),a(x0,z0,y0),c,1,0,n=tuple(nz))
    for z in(-1.5,-1.95,-2.40,1.5,1.95,2.40):m.quad((-w+.2,.006,z+.07),(w-.2,.006,z+.07),(w-.2,.006,z-.07),(-w+.2,.006,z-.07),(.94,.94,.92),1,0,n=(0,1,0))
    return m.arr()
def board(k):
    m=M()
    for x in(-.42,.42):m.tube((x,-.2,-.05),(x,2.92,-.05),.032,(.80,.80,.80),3,0,7);[m.tube((x,.12+.5*i,-.05),(x,.37+.5*i,-.05),.035,(.10,.10,.10),1,0,7) for i in range(3)]
    m.box((0,2.24,0),(1.36,1.39,.035),(.60,.62,.62),3);K.sign(m,f'@rsb{k}',(0,2.24,.022),1.32,1.35,0,mat=38);return m.arr()
def meshes(E):
    L=dict(hump=hump(),rsgn0=board(0),rsgn1=board(1),rsgn2=board(2))
    for n,a in L.items():E.m[n]=[a];E.d[n]=()
    return list(L)
LANES=[]
# which town (1 modern, 2 as it is now), x, z, way the road runs, half width, board: 0 breaker 1 bazaar 2 school
HUMPS=[(3,0,-1484,0,-1,3.45,1),(3,0,-1612,0,-1,3.45,0),(3,0,-1962,0,-1,3.45,1),(3,0,-2212,0,-1,3.45,0),(3,0,-2482,0,-1,3.45,0),
 (1,858,-118,1,0,3.95,0),(1,1254,-118,1,0,3.95,0),(3,1578,-118,1,0,3.95,0),(3,2702,-118,1,0,3.95,0),(3,3042,-118,1,0,3.95,0),(3,-818,-118,1,0,3.95,0),(3,-1250,-118,1,0,3.95,0),(2,-520,-118,1,0,3.95,1),
 (2,0,-430,0,-1,3.45,1),(2,0,-820,0,-1,3.45,0),(2,0,-1090,0,-1,3.45,0),(2,566,-230,1,0,3.45,2),(2,880,-230,1,0,3.45,0)]
def spots():
    for t,x,z,dx,dz,w,b in HUMPS:
        for s in(-1,1):yield t,x-dx*s*40+dz*s*(w+1.35),z-dz*s*40-dx*s*(w+1.35),dx*s,dz*s
def strip(P,uo,wd,kx,base,yard=None):
    P=np.array(P,float);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];V=[]
    U=np.linspace(-1,1,5)
    def v(i,u):
        fl=1+.9*max(0,1-s[i]/3.2)**2;x=P[i,0]-d[i,1]*u*wd*fl;z=P[i,1]+d[i,0]*u*wd*fl;return [x-base[0],.042+.018*(1-u*u),z-base[1],0,1,0,uo+u*wd*kx,s[i]*kx,1,1,1,43,0,1]
    for i in range(len(P)-1):
        for a,b in zip(U[:-1],U[1:]):
            q=[v(i,a),v(i,b),v(i+1,b),v(i+1,a)];V+=[q[0],q[2],q[1],q[0],q[3],q[2]]
    if yard is not None:   # trodden yard before the house
        c,R=yard;n=22;A=np.linspace(0,2*pi,n+1);rad=[R*(1+.10*math.sin(3*a+uo+c[0])+.07*math.sin(5*a+c[1])) for a in A[:-1]];rad.append(rad[0])
        for k,(r0,r1) in enumerate(((0,.55),(.55,1.))):
            for a,b,ra,rb in zip(A[:-1],A[1:],rad[:-1],rad[1:]):
                g=lambda a,r,f:[c[0]-base[0]+r*f*math.cos(a),.034,c[1]-base[1]+r*f*math.sin(a),0,1,0,120+.95+f*1.05,r*f*math.cos(a)*.3+a,1,1,1,43,0,1];q=[g(a,ra,r0),g(b,rb,r0),g(b,rb,r1),g(a,ra,r1)];V+=[q[0],q[1],q[2],q[0],q[2],q[3]]
    a=np.array(V,float);t=a.reshape(-1,3,14);cr=np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3])[:,1];t[cr<0]=t[cr<0][:,::-1];return t[np.abs(cr)>1e-7].reshape(-1,14)
def build(E,B,B2,ter):
    """leave the road where there is room on both maps of the town"""
    R=np.random.default_rng(77);SZ=dict(nh=9.5,hs=9.5,ho=19,hi=19,ol=9.5,ts=4.7,th=5.8,re=8,bt=30,mo=11,sc=16,vi=12,ws=7,ga=14,gy=14,ph=9,ps=9,pu=9,kh=6,kw=6,kb=6,te=14,qu=20,ah=24)
    occ=[np.concatenate([np.c_[a[:,3],a[:,11],np.full(len(a),SZ[n[:2]])] for n,a in b.items() if n[:2] in SZ and n not in('moto','rest_')] ) for b in(B,B2)]
    TW=[(.62,.70,.74),(.56,.60,.62),(.30,.46,.64),(.60,.42,.32),(.72,.74,.72),(.36,.54,.50)];RF=[(.70,.76,.80),(.60,.66,.72),(.58,.34,.25),(.46,.30,.25),(.80,.82,.82),(.42,.54,.70)]
    def clear(P,c,yr,maps):
        Q=np.array(P)
        for o in[o for o,bb in zip(occ,(B,B2)) if any(bb is m for m in maps)]:
            for r,pts in((2.2,Q[2:]),(yr,np.array([c]))):
                if len(o) and (np.hypot(o[:,0][:,None]-pts[:,0],o[:,1][:,None]-pts[:,1])<o[:,2][:,None]+r).any():return False
        X=np.r_[Q[:,0],c[0]+np.array((-9,9,0,0,0))];Z=np.r_[Q[:,1],c[1]+np.array((0,0,-9,9,0))];h=ter(X,Z);return bool((np.abs(h-4)<.07).all())
    done=[];cand=[]
    for z in np.arange(-1500,-2600,-31.):
        if -2010<z<-1615 or -2390<z<-2270:continue
        for s in(-1,1):cand.append(((s*3.62,z+R.uniform(-6,6)),(s,0),'n'))
    for x in list(np.arange(760,1640,38.))+list(np.arange(2660,3180,38.))+list(np.arange(-760,-1530,-38.)):cand.append(((x+R.uniform(-8,8),-122.3),(0,-1),'e'))
    for x in np.arange(395,1110,40.):
        for s in(-1,1):cand.append(((x+R.uniform(-8,8),-230+s*3.55),(0,s),'m'))
    for z in np.arange(-520,-1240,-36.):
        for s in(-1,1):cand.append(((s*3.62,z+R.uniform(-6,6)),(s,0),'q'))
    R.shuffle(cand);bad=[(x,z) for t,x,z,*_ in HUMPS];FP=[(-1499,-103.5),(2592,-103.5),(12.5,-1694),(-22,-2330)]
    for b,o,k in cand:
        b=np.array(b,float);o=np.array(o,float)
        o1=k=='e' and 640<b[0]<1535;maps=(B,) if o1 else (B2,) if k in'mq' else (B,B2);yr_=8.2 if k in'em' else 6.6
        if min(np.hypot(b[0]-x,b[1]-z) for x,z in bad)<9 or min(np.hypot(b[0]-x,b[1]-z) for t,x,z,*_ in spots())<7:continue
        if any(np.hypot(*(b-q[0]))<(44 if q[1]==k else 60) and (q[2]*o).sum()>.5 for q in done) or any(np.hypot(b[0]-x,b[1]-z)<46 for x,z in FP):continue
        for t in range(16):
            L=R.uniform(20,62);am=R.uniform(-14,14);p=np.array((-o[1],o[0]));S=np.linspace(0,1,max(10,int(L/2.6)));sm=S*S*(3-2*S);P=[b+o*L*u+p*(am*w+1.1*math.sin(u*7+b[1])*u*(1-u)*2) for u,w in zip(S,sm)];e=P[-1];de=P[-1]-P[-2];de/=np.linalg.norm(de);c=e+de*5.5
            if clear(P,c,yr_,maps) and not(k=='q' and any(abs(c[1]-v)<15 or np.abs(np.array(P)[:,1]-v).min()<5 for v in(-480,-600,-720))):break
        else:continue
        i=len(done);done.append((b,k,o));brick=R.random()<.62;n=f'ln{i}';E.m[n]=[strip(P,40 if brick else 120,2.0 if brick else 2.3,1.55 if brick else .95,b,(c,8.6 if k in'em' else 6.8))];E.d[n]=();MK=1 if o1 else 2 if k in'mq' else 3;LANES.append([MK,[[round(float(q[0]),1),round(float(q[1]),1)] for q in P[::2]+[e,c]],8.6 if k in'em' else 6.8])
        yaw=math.atan2(-de[0],-de[1]);pp=np.array((-de[1],de[0]));H=[(c+de*(6.6 if k in'em' else 5.6)+pp*R.uniform(-1,1),yaw+R.normal()*.06)]
        if R.random()<.7:H.append((c+pp*9.2*(1 if R.random()<.5 else -1)+de*1.5,None))
        T=[]
        for q in range(int(R.integers(3,7))):
            a=R.uniform(0,2*pi);T.append((R.choice(['mango0','rain1','palm1','banana','banana','krish0','palm0']),c+np.array((math.cos(a),math.sin(a)))*R.uniform(11.5,17)))
        for bb in maps:
            Q=np.array(P);
            for m in list(bb):
                if m in('epole','ewire','nwire','nwirx','epolt','wat','road','sea') or m[:3]=='gnd' or not len(bb[m]) or m[:2]=='ln':continue
                a=bb[m];big=m.startswith(('rain','mango','krish','palm','tal','sona','jaru','badam','lalp','jack','shim','jhau','bamb','supa'));w=(np.hypot(a[:,3][:,None]-Q[:,0],a[:,11][:,None]-Q[:,1])<(3.9 if big else 2.7)).any(1)|(np.hypot(a[:,3]-c[0],a[:,11]-c[1])<(11 if big else 9.4))
                for h,_ in H:w|=np.hypot(a[:,3]-h[0],a[:,11]-h[1])<(7.5 if big else 6)
                if w.any():bb[m]=a[~w]
        def put(m,x,z,yw,s,ca,cb):
            r=W.I(x,4.0,z,yw,s,ca,cb)[None]
            for bb in maps:bb[m]=np.concatenate([bb[m],r]) if m in bb and len(bb[m]) else r
        put(n,b[0],b[1],0.,1.,(1,1,1),(1,1,1))
        for h,y in H:
            if y is None:v=c-h;y=math.atan2(v[0],v[1])
            put(f'thome{R.integers(4)}',h[0],h[1],y,R.uniform(.86,1.),TW[R.integers(6)],RF[R.integers(6)])
        for m,q in T:
            if all(m in bb for bb in maps) and all(np.hypot(*(q-h))>7.4 for h,_ in H) and np.hypot(np.array(P)[:,0]-q[0],np.array(P)[:,1]-q[1]).min()>4 and abs(q[0])>9 and (k!='e' or q[1]<-127) and (k!='m' or -350<q[1]<-238 or -222<q[1]<-136):put(str(m),q[0],q[1],R.uniform(0,6),R.uniform(.7,1.05),(1,1,1),(1,1,1))
    for t,x,z,dx,dz in spots():   # nothing in front of a board
        for f,bb in((1,B),(2,B2)):
            if not t&f:continue
            for m in list(bb):
                if m in('epole','ewire','nwire','nwirx','epolt','wat','road','sea','hbridge','bench') or m[:3]=='gnd' or m[:2] in('ln','th','ts','nh','hs') or not len(bb[m]):continue
                a=bb[m];big=m.startswith(('rain','mango','krish','palm','tal','sona','jaru','badam','lalp','jack','shim','jhau','bamb'));u=(a[:,3]-x)*dx+(a[:,11]-z)*dz;v=np.abs((a[:,3]-x)*dz-(a[:,11]-z)*dx);w=(u<2)&(u>-22)&(v<(3.2 if big else 1.5))
                if w.any():bb[m]=a[~w]
    json.dump(LANES,open('/tmp/lanes.json','w'));print('lanes',len(done),sum(1 for d in done if d[1]=='n'));return[f'ln{i}' for i in range(len(done))]

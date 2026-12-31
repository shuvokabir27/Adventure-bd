# foliage pictures, ground pictures and the plants made of them: small shaded leaves in depth, canopies built of pads that catch the light on top
import numpy as np,cv2,math,sys;sys.path[:0]=['/home/claude/k/src','/home/claude/kk']
from PIL import Image
from kit import M,norm,cards
B='/home/claude/k/bake/';O='/home/claude/kuakata-game/kuakata/'
SS=2;S=512*SS
def leafpoly(x,y,a,L,w,bend=0.):
    t=np.linspace(0,1,7);s=np.sin(np.pi*t**.8)*w;u=np.array([math.cos(a),math.sin(a)]);v=np.array([-u[1],u[0]]);c=np.array([x,y])+t[:,None]*L*u+(bend*L*t*t)[:,None]*v;return c,s,v
def leaf(im,al,x,y,a,L,w,c,k=.22,bend=0.):
    """two halves, one turned to the light"""
    m,s,v=leafpoly(x,y,a,L,w,bend);up=v[1]<0;q=np.array(c,float)
    for sg in(1,-1):
        p=np.concatenate([m,(m+sg*s[:,None]*v)[::-1]]).astype('f4');lit=(sg>0)==up;cv2.fillPoly(im,[np.round(p*16).astype('i4')],tuple(np.clip(q*(1+k if lit else 1-k),0,255)),cv2.LINE_AA,4)
    p=np.concatenate([m+s[:,None]*v,(m-s[:,None]*v)[::-1]]);cv2.fillPoly(al,[np.round(p*16).astype('i4')],255,cv2.LINE_AA,4)
ramp=lambda C,t:np.array([np.interp(t,np.linspace(0,1,len(C)),[c[i] for c in C]) for i in range(3)])
def cluster(seed,C,n,L,w,spread=.44,twigs=9):
    r=np.random.default_rng(seed);im=np.zeros((S,S,3),'u1');im[:]=ramp(C,.12);al=np.zeros((S,S),'u1');tw=[]
    for k in range(twigs):   # leaves sit along little twigs, in clumps with gaps between
        a=k*2.39996+r.normal()*.2;q=S*spread*math.sqrt((k+.6)/twigs)*.78;tw.append((S/2+q*math.cos(a),S/2+q*math.sin(a),r.uniform(.17,.25)*S))
    P=[]
    for i in range(n):
        x0,y0,R=tw[r.integers(twigs)];a=r.uniform(0,6.283);q=R*math.sqrt(r.random());x,y=x0+q*math.cos(a),y0+q*math.sin(a)*.86
        if math.hypot(x-S/2,y-S/2)>S*.455:continue
        P.append((r.random(),x,y,y0,R))
    P.sort()
    for d,x,y,y0,R in P:   # far leaves first and dark; the upper side of every clump is lit
        top=np.clip(.5-(y-y0)/(1.7*R),0,1);t=np.clip(d*.62+top*.40+r.normal()*.07-.03,0,1);c=ramp(C,t)*r.uniform(.90,1.10)
        if r.random()<.03:c=c*(1.25,1.05,.7)
        leaf(im,al,x,y,r.uniform(0,6.283),L*SS*r.uniform(.7,1.2),w*SS*r.uniform(.8,1.15),c,.20,r.normal()*.12)
    return im,al
def blade_(im,al,x,y,a,L,w,c,bend=0.,sh=.42,tip=.8):
    """one leaf as it is seen close by: its shadow on what lies behind, two halves, a pale midrib, a lighter tip"""
    m,s,v=leafpoly(x,y,a,L,w,bend);q=np.array(c,float);o=np.array([L*.030+(2.2*SS if L>S*.08 else .8*SS),L*.055+(3.*SS if L>S*.08 else 1.2*SS)]);p=np.concatenate([m+s[:,None]*v,(m-s[:,None]*v)[::-1]])
    cv2.fillPoly(im,[np.round((p+o)*16).astype('i4')],tuple(np.clip(q*sh,0,255)),cv2.LINE_AA,4);up=v[1]<0
    for sg in(1,-1):
        lit=(sg>0)==up
        for i0,i1,k in((0,4,.90),(3,7,1.08)):
            z=np.concatenate([m[i0:i1],(m+sg*s[:,None]*v)[i0:i1][::-1]]);cv2.fillPoly(im,[np.round(z*16).astype('i4')],tuple(np.clip(q*(1.11 if lit else .87)*k,0,255)),cv2.LINE_AA,4)
    if w>3.2*SS:cv2.polylines(im,[np.round(m[:6]*16).astype('i4')],False,tuple(np.clip(q*1.32+12,0,255)),max(1,int(w*.13)),cv2.LINE_AA,4)
    cv2.fillPoly(al,[np.round(p*16).astype('i4')],255,cv2.LINE_AA,4)
def stem(im,al,P,c,w):
    P=[np.round(np.array(P)*16).astype('i4')];cv2.polylines(im,P,False,tuple(c),w,cv2.LINE_AA,4);cv2.polylines(al,P,False,255,w,cv2.LINE_AA,4)
def sprig(seed,C,kind):
    """boughs in three depths, the far ones dark; leaves grow on twigs the way the plant grows them"""
    r=np.random.default_rng(seed);im=np.zeros((S,S,3),'u1');im[:]=ramp(C,.10);al=np.zeros((S,S),'u1');TW=(96,78,52);c0=S/2
    K=dict(mango=(3,(7,7,6)),teak=(3,(6,6,5)),rain=(3,(26,26,22)),flame=(3,(26,24,20)),bamboo=(3,(9,9,8)))[kind]
    for d,n in enumerate(K[1]):
        dep=(d+.4)/3
        for k in range(n):
            a=k*6.283/n+d*.9+r.normal()*.22;L=S*(r.uniform(.25,.35) if kind in('mango','teak') else r.uniform(.26,.36) if kind=='bamboo' else r.uniform(.17,.25))*(1.02-.08*d);st=S*(.02+.10*r.random() if kind not in('rain','flame') else .24*r.random()**.7);dr=.30 if kind!='bamboo' else .75;P=[];x,y=c0+st*math.cos(a),c0+st*math.sin(a);b=a
            for i in range(9):P.append((x,y));b+=(dr*math.cos(b))*.16+r.normal()*.05;x+=L/9*math.cos(b);y+=L/9*math.sin(b)
            stem(im,al,P,np.array(TW)*(.5+.55*dep),int((2.4 if kind in('rain','flame') else 3.4)*SS*.6)+1)
            def col(t):
                c=ramp(C,np.clip(t,0,1))*r.uniform(.92,1.08);return c*(1.22,1.06,.62) if r.random()<.035 else c
            base=.10+.62*dep
            if kind in('mango','teak'):
                m=8 if kind=='mango' else 7
                for j in range(m):   # alternate leaves, then a whorl at the tip
                    q=P[1+j*8//m];s=1 if j%2 else -1;an=b*.4+a*.6+s*r.uniform(.55,1.05)+.25*math.cos(a);LL=S*(r.uniform(.135,.185) if kind=='mango' else r.uniform(.115,.155));w=LL*(.135 if kind=='mango' else .29);lit=.14 if math.sin(an)<0 else -.05
                    blade_(im,al,*q,an,LL,w,col(base+lit+r.normal()*.07),r.normal()*.18+.12*math.cos(an))
                for j in range(6 if kind=='mango' else 4):
                    an=b+(j-(2.5 if kind=='mango' else 1.5))*.46+r.normal()*.1;LL=S*(r.uniform(.13,.18) if kind=='mango' else r.uniform(.11,.15));blade_(im,al,*P[-1],an,LL,LL*(.135 if kind=='mango' else .29),col(base+.16+r.normal()*.07),r.normal()*.18)
            elif kind=='bamboo':
                for j in range(1,9):
                    for s in(-1,1):
                        an=math.pi/2-(.95-.05*j)*s+.35*math.cos(b)+r.normal()*.16;LL=S*r.uniform(.13,.20);blade_(im,al,*P[j],an,LL,LL*.060,col(base+.10*r.random()+(.10 if s*math.cos(b)>0 else 0)),r.normal()*.14)
            else:   # feathered: small paired leaflets
                PP=np.array(P)
                for j in range(13):
                    u=j/13*7.9;i=int(u);q=PP[i]+(PP[min(i+1,8)]-PP[i])*(u-i);t_=PP[min(i+1,8)]-PP[max(i-1,0)];h=math.atan2(t_[1],t_[0])
                    for s in(-1,1):
                        an=h+s*(1.12-.03*j)+r.normal()*.05;LL=S*r.uniform(.034,.044)*(1.15-.5*abs(j/13-.45));c=col(base+(.13 if math.sin(an)<0 else -.04)+r.normal()*.06);blade_(im,al,*q,an,LL,LL*.17,c,0.,.6)
                if kind=='flame' and d>0 and r.random()<.85:
                    for j in range(9):q=PP[-1]+r.normal(size=2)*S*.030;blade_(im,al,*q,r.uniform(0,6.283),S*.030,S*.0105,np.array(((226,70,24),(246,120,44),(196,40,18))[r.integers(3)])*r.uniform(.8,1.1),0.,.5)
    m=np.zeros((S,S),'f4');yy,xx=np.mgrid[:S,:S];m=np.hypot(xx-c0,yy-c0)<S*.488;al=np.where(m,al,0).astype('u1');return im,al
def grass(seed,C,n,h0,h1,wd,lean=.5):
    r=np.random.default_rng(seed);im=np.zeros((S,S,3),'u1');im[:]=ramp(C,.2);al=np.zeros((S,S),'u1')
    for i in range(n):
        d=i/n;o=np.clip(r.normal()*.45,-1,1);x=S*(.5+.15*o);h=S*r.uniform(h0,h1)*(.72+.28*(1-abs(o)));a=-math.pi/2+o*lean*.72+r.normal()*.10;t=np.clip(.15+.75*d+r.normal()*.08,0,1);b=np.sign(a+math.pi/2)*r.uniform(.05,.35)
        T=np.linspace(0,1,9);u=np.array([math.cos(a),math.sin(a)]);v=np.array([-u[1],u[0]]);c=np.array([x,S-1.])+T[:,None]*h*u+(b*h*T*T)[:,None]*v;s=wd*SS*(1-T)**.8+.6
        for j in range(8):   # darker at the root, lighter and yellower at the tip
            q=np.array([c[j]-s[j]*v,c[j]+s[j]*v,c[j+1]+s[j+1]*v,c[j+1]-s[j+1]*v]);cl=ramp(C,t)*(.42+.72*T[j]);cv2.fillPoly(im,[np.round(q*16).astype('i4')],tuple(np.clip(cl,0,255)),cv2.LINE_AA,4);cv2.fillPoly(al,[np.round(q*16).astype('i4')],255,cv2.LINE_AA,4)
    return im,al
def frond(seed,C):   # a fern leaf: midrib from left to right, many toothed leaflets, longest near the base
    r=np.random.default_rng(seed);im=np.zeros((S,S,3),'u1');im[:]=ramp(C,.3);al=np.zeros((S,S),'u1')
    for k in range(46):
        x=S*(.03+.93*k/46);u=k/46;L=S*.47*math.sin(math.pi*min(1,(u*.86+.13)))**.75*(1-u*.25)
        for sg in(-1,1):
            a=sg*(math.pi/2-.38-.35*u)+r.normal()*.03;t=.35+.45*u+r.normal()*.07+(.12 if sg<0 else -.10);c=ramp(C,np.clip(t,0,1))
            for j in range(9):   # teeth
                q=j/9;p=np.array([x+L*q*math.cos(a),S/2+L*q*math.sin(a)]);leaf(im,al,*p,a+.75*(1 if j%2 else -1),S*.030*(1.15-q),S*.0075*(1.2-q*.6),c*(.92+.2*q),.12)
            leaf(im,al,x,S/2,a,L,S*.0088,c,.16,-sg*.05)
    cv2.line(im,(0,S//2),(int(S*.97),S//2),tuple(ramp(C,.55)*(1.05,1.,.8)),int(5*SS),cv2.LINE_AA);cv2.line(al,(0,S//2),(int(S*.97),S//2),255,int(5*SS),cv2.LINE_AA);return im,al
def needles(seed,C,n):   # casuarina: thin drooping tresses, ragged below, no straight edge
    r=np.random.default_rng(seed);im=np.zeros((S,S,3),'u1');im[:]=ramp(C,.25);al=np.zeros((S,S),'u1')
    for i in range(n):
        d=i/n;x=S*(.5+.40*np.clip(r.normal()*.5,-1,1));e=1-((x/S-.5)/.44)**2;y=S*(.04+.42*r.random()*max(e,.1)+.18*(1-e));L=S*r.uniform(.22,.52)*(.45+.55*e);P=[(x,y)];a=math.pi/2+(x/S-.5)*1.1+r.normal()*.22
        for j in range(7):a+=(math.pi/2-a)*.22+r.normal()*.05;x+=L/7*math.cos(a);y+=L/7*math.sin(a);P.append((x,y))
        P=np.array(P);c=ramp(C,np.clip(.10+.72*d+.18*(1-P[0,1]/S)+r.normal()*.07,0,1))
        for j in range(7):q=[tuple(np.round(P[j+k]*16).astype(int)) for k in(0,1)];w=int(round((2.9 if j<4 else 1.9)*SS*.62));cv2.line(im,*q,tuple(c*(1.06-.03*j)),w,cv2.LINE_AA,4);cv2.line(al,*q,255,w,cv2.LINE_AA,4)
    return im,al
def finish(im,al):   # colour runs on under the cut so that no halo shows
    a=cv2.resize(al,(512,512),interpolation=cv2.INTER_AREA);w=(al>8).astype('f4');n=im.astype('f4')*w[...,None];out=cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA).astype('f4');k=9
    acc=n.copy();ww=w.copy()
    f=None
    for z in(8,24,72):
        A=cv2.blur(n,(z*2+1,z*2+1));W=cv2.blur(w,(z*2+1,z*2+1))[...,None];g=A/np.maximum(W,1e-4);f=g if f is None else np.where(ok,f,g);ok=(W>1e-3) if z==8 else ok|(W>1e-3)
    q=np.where(w[...,None]>0,im,f);return np.clip(cv2.resize(q.astype('f4'),(512,512),interpolation=cv2.INTER_AREA),0,255).astype('u1'),a
G1=[(34,50,22),(66,90,34),(108,130,46),(156,172,72),(204,208,116)];G2=[(28,48,28),(54,86,40),(84,120,52),(126,154,68),(178,192,104)];GF=[(18,36,14),(44,82,26),(84,130,42),(134,172,66),(178,200,100)];GR=[(24,34,12),(62,78,26),(112,124,44),(160,162,72),(196,186,104)]
KF=[(22,30,14),(50,60,24),(150,40,16),(214,66,22),(246,120,50)]
def leaves():
    f=np.load(B+'fol.npz')['0'];c=[f[i,...,:3].copy() for i in range(len(f))];a=[f[i,...,3].copy() for i in range(len(f))]
    for i,q in((1,sprig(3,G1,'rain')),(2,sprig(8,G2,'mango')),(3,sprig(5,[(28,44,18),(56,80,28),(92,118,40),(130,150,58),(170,180,80)],'flame')),(5,grass(4,GR,190,.42,.93,4.2,.9)),(0,leafstrip(5,[(26,42,18),(50,76,28),(86,116,44),(132,152,62),(176,184,94)])),(4,needles(14,[(24,34,24),(42,58,38),(64,82,50),(88,106,62),(118,130,82)],430))):c[i],a[i]=finish(*q)
    for q in(frond(6,GF),grass(9,GR,260,.35,.96,2.7,1.15),fan(3,[(24,36,22),(44,64,34),(72,94,48),(108,124,66),(150,156,92)]),grass(21,[(52,78,28),(82,112,40),(110,142,52),(140,166,70),(172,186,96)],150,.40,.95,2.1,1.0),sprig(31,[(30,46,16),(66,92,30),(108,138,48),(154,176,74),(196,204,112)],'bamboo'),sprig(17,[(26,44,24),(50,80,36),(82,118,50),(122,152,68),(168,186,98)],'teak')):x,y=finish(*q);c.append(x);a.append(y)
    # casuarina, palm and banana: the same light, less poster green
    for i,k in((8,(.96,.86,.66)),):
        q=c[i].astype('f4');g=q@np.array([.3,.6,.1]);q=(g[...,None]*.30+q*.70)*k;q=128+(q-128)*1.18;c[i]=np.clip(q,0,255).astype('u1')
    import leaf2
    for i in range(16,leaf2.N):c.append(None);a.append(None)
    for i,f_ in leaf2.NEW.items():
        c[i],a[i]=finish(*f_())
        if i in(2,15,17,18,19,20,26):q=c[i].astype('f4')/255;c[i]=(np.clip(q**.86*1.08,0,1)*255).astype('u1')   # as bright as the older sheets
    Image.fromarray(np.concatenate(c)).save(O+'leaf.jpg',quality=86);Image.fromarray(np.concatenate(a)).save(O+'leafa.jpg',quality=84);return c,a
# ---------- ground: each tile repeats without a seam
def wrap(draw,im,x,y,m,N=1024):
    for dx in(0,-N,N):
        for dy in(0,-N,N):
            if -m<x+dx<N+m and -m<y+dy<N+m:draw(x+dx,y+dy)
def cloud(r,N,s):
    f=np.fft.fftfreq(N)[:,None]**2+np.fft.fftfreq(N)[None]**2;q=np.fft.ifft2(np.fft.fft2(r.normal(size=(N,N)))/(f+(1/s)**2)**.9).real;return (q-q.mean())/q.std()
def tile_grass():
    N=1024;r=np.random.default_rng(2);im=np.zeros((N,N,3),'f4');q=cloud(r,N,160);im[:]=np.array((66,76,34))+q[...,None]*np.array((7,7,3));im=np.clip(im,0,255).astype('u1')
    for i in range(15000):
        d=i/15000;x,y=r.uniform(0,N,2);a=r.uniform(0,6.283);L=r.uniform(14,34);c=ramp([(46,62,24),(78,102,36),(112,134,50),(150,160,74)],np.clip(d*.8+.10*q[int(y)%N,int(x)%N]+r.normal()*.10,0,1))
        if r.random()<.07:c=np.array((150,136,84))*r.uniform(.8,1.1)
        e=(L*math.cos(a),L*math.sin(a));wrap(lambda X,Y:cv2.line(im,(int(X*16),int(Y*16)),(int((X+e[0])*16),int((Y+e[1])*16)),tuple(c),int(r.integers(1,4)),cv2.LINE_AA,4),im,x,y,40)
    return im
def stones(im,r,n,s0,s1,C,q=None):
    for i in range(n):
        x,y=r.uniform(0,1024,2);R=s0*(s1/s0)**(r.random()**2.2);k=7;a=np.sort(r.uniform(0,6.283,k));p=np.stack([np.cos(a)*R*r.uniform(.8,1.1,k),np.sin(a)*R*r.uniform(.6,.95,k)],1);c=np.array(C[r.integers(len(C))])*r.uniform(.8,1.15)
        def f(X,Y):
            z=lambda o:np.round((p+(X+o,Y+o))*16).astype('i4');cv2.fillPoly(im,[z(R*.22)],tuple(np.array(im[int(Y)%1024,int(X)%1024],float)*.52),cv2.LINE_AA,4);cv2.fillPoly(im,[z(0)],tuple(c),cv2.LINE_AA,4);cv2.fillPoly(im,[np.round((p*.62+(X-R*.14,Y-R*.16))*16).astype('i4')],tuple(np.clip(c*1.16,0,255)),cv2.LINE_AA,4)
        wrap(f,im,x,y,R*2)
def tile_earth():
    r=np.random.default_rng(7);q=cloud(r,1024,120);z=cloud(r,1024,12);im=np.clip(np.array((150,126,96))+q[...,None]*np.array((13,12,10))+z[...,None]*7+r.normal(size=(1024,1024,1))*6,0,255).astype('u1');stones(im,r,3600,1.6,11,[(170,150,122),(140,120,98),(186,172,148),(122,106,90),(158,120,92)]);return im
def tile_tar():
    r=np.random.default_rng(9);q=cloud(r,1024,200);im=np.clip(np.array((62,62,65))+q[...,None]*4+r.normal(size=(1024,1024,1))*5,0,255).astype('u1');stones(im,r,9000,1.3,4.2,[(78,78,80),(92,90,88),(52,52,56),(108,104,98)])
    for k in range(7):   # hair cracks
        x,y=r.uniform(0,1024,2);a=r.uniform(0,6.283)
        for i in range(70):
            a+=r.normal()*.42;e=(9*math.cos(a),9*math.sin(a));wrap(lambda X,Y:cv2.line(im,(int(X),int(Y)),(int(X+e[0]),int(Y+e[1])),(28,28,30),2,cv2.LINE_AA),im,x,y,12);x=(x+e[0])%1024;y=(y+e[1])%1024
    return im
def tile_bark():
    r=np.random.default_rng(12);q=cloud(r,1024,60);g=np.zeros((1024,1024),'f4')
    for i in range(900):
        x,y=r.uniform(0,1024,2);L=r.uniform(60,240);w=int(r.integers(2,9));e=r.normal()*14;wrap(lambda X,Y:cv2.line(g,(int(X),int(Y)),(int(X+e),int(Y+L)),float(r.uniform(-1,1)),w,cv2.LINE_AA),g,x,y,250)
    g=cv2.GaussianBlur(np.tile(g,(3,3)),(0,0),1.6)[1024:2048,1024:2048];gx=np.roll(g,-2,1)-np.roll(g,2,1);return np.clip(np.array((116,108,98))*(1+.22*g+.55*gx+.06*q)[...,None]+r.normal(size=(1024,1024,1))*5,0,255).astype('u1')
def ground():
    t=np.load(B+'tex.npy')[...,:3];L=[t[i].copy() for i in range(len(t))];d=lambda a:cv2.resize(a,(512,512),interpolation=cv2.INTER_AREA);L[1]=d(tile_grass());L[2]=d(tile_tar());L[7]=d(tile_bark());L.append(d(tile_earth()));Image.fromarray(np.concatenate(L)).save(O+'tex.jpg',quality=86);return L
# ---------- plants
def cards2(m,C,O,RH,size,layer,r,shade,c0,c1,tilt=.75):
    """leaf cards round the pad centres O (radius, half height RH); every corner has the normal, tint and depth of its own place on the pad"""
    k=len(C);out=norm((C-O)/RH[:,[0,1,0]]);d=norm(out+r.normal(size=(k,3))*tilt);up=norm(r.normal(size=(k,3)));u=norm(np.cross(up,d));v=np.cross(d,u);sz=size*r.uniform(.72,1.25,(k,1))/2;u=u*sz;v=v*sz
    P=np.stack([C-u-v,C+u-v,C+u+v,C-u-v,C+u+v,C-u+v],1);q=(P-O[:,None])/RH[:,None,[0,1,0]];N=norm(norm(q)*(1,1.15,1)+(0,.30,0));L=np.linalg.norm(q,axis=2);t=np.clip(q[...,1]*.55+.42,0,1);t=np.clip(t*.75+.25*shade[:,None],0,1)
    col=(np.asarray(c0)+(np.asarray(c1)-np.asarray(c0))*t[...,None])*r.uniform(.90,1.10,(k,1,1))*np.array([1.,1.,1.]);ao=np.clip((.40+.62*t)*np.clip(.55+.50*L,.5,1),.30,1);uv=np.tile([(0,1),(1,1),(1,0),(0,1),(1,0),(0,0)],(k,1));m.raw(P.reshape(-1,3),N.reshape(-1,3),uv,col.reshape(-1,3),4,layer,ao.reshape(-1))
def pads(m,P,layer,r,n,size,c0=(.62,.74,.66),c1=(1.20,1.14,.86),under=.12):
    """P: centre, radius, half height of every pad; the leaves sit on its upper shell"""
    P=np.asarray(P);w=P[:,3]**2;k=r.choice(len(P),n,p=w/w.sum());D=norm(r.normal(size=(n,3)));f=r.random(n)<under;D[:,1]=np.where(f,-np.abs(D[:,1])*.5,np.abs(D[:,1])*.95+.02);q=r.uniform(.72,1.02,(n,1));C=P[k,:3]+D*P[k][:,[3,4,3]]*q
    lo,hi=P[:,1].min(),P[:,1].max()+1e-3;cards2(m,C,P[k,:3],P[k][:,[3,4]],size,layer,r,np.clip((C[:,1]-lo)/(hi-lo+.5),0,1),c0,c1)
def pipe(m,P,R,tc,n,cap=False):
    P=np.asarray(P,float);R=np.asarray(R,float);T=np.gradient(P,axis=0);T=norm(T);u=np.cross(T[0],(0,0,1) if abs(T[0][2])<.9 else (1,0,0));u/=np.linalg.norm(u);t=np.linspace(0,2*np.pi,n+1);RG=[];NG=[]
    for p,r_,d in zip(P,R,T):u=u-d*(u@d);u/=np.linalg.norm(u);v=np.cross(d,u);N=np.cos(t)[:,None]*u+np.sin(t)[:,None]*v;RG.append(p+N*r_);NG.append(N)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    for k in range(len(P)-1):
        A,B,Na,Nb=RG[k],RG[k+1],NG[k],NG[k+1];i=np.arange(n);j=i+1;w=t*R[0];f=lambda a,b:np.stack([a,b],1);p=np.stack([A[i],A[j],B[j],A[i],B[j],B[i]],1).reshape(-1,3);nn=np.stack([Na[i],Na[j],Nb[j],Na[i],Nb[j],Nb[i]],1).reshape(-1,3);o=np.ones(n);uv=np.stack([f(w[i],o*L[k]),f(w[j],o*L[k]),f(w[j],o*L[k+1]),f(w[i],o*L[k]),f(w[j],o*L[k+1]),f(w[i],o*L[k+1])],1).reshape(-1,2);m.raw(p,nn,uv,tc,10,0)
def limb(m,a,b,r0,r1,tc,n,k,r,sag=.12):
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);o=r.normal(size=3)*L*.05;t=np.linspace(0,1,k+1)[:,None];pipe(m,a+(b-a)*t+np.array([0,1,0])*np.sin(np.pi*t)*L*sag+o*np.sin(np.pi*t),(r0+(r1-r0)*t)[:,0],tc,n)
def broad(seed,layer,H=10.,W=5.,lod=0,style='umb'):
    r=np.random.default_rng(seed);m=M();tc=(.80,.78,.74);th=H*(.42 if style=='umb' else .30);fk=np.array([r.normal()*.25,th,r.normal()*.25]);sg={0:8,1:5,2:3}[lod];R0=W*.062
    if lod<2:
        if lod==0:
            t=np.linspace(0,1,7)[:,None];pipe(m,np.array([0,-.15,0])+(fk+(0,.15,0))*t+np.array([.10,0,.06])*np.sin(t*5+seed)*t*(1-t)*4,[R0*q for q in(1.75,1.22,1.02,.94,.88,.84,.62)],tc,10)
            for k in range(5):a=k*1.257+.3;c,s_=math.cos(a),math.sin(a);pipe(m,[(c*R0*.35,1.15,s_*R0*.35),(c*R0*.75,.50,s_*R0*.75),(c*R0*1.35,.12,s_*R0*1.35),(c*R0*2.3,-.12,s_*R0*2.3)],[R0*.40,R0*.48,R0*.40,R0*.20],tc,6)
        else:limb(m,(0,-.1,0),fk,R0,R0*.66,tc,sg,1,r,.0)
    else:m.tube((0,0,0),(0,H*.6,0),R0,tc,10,0,3,R0*.5)
    P=[];br=[]
    if style=='umb':   # spreading crown in storeys, open underneath
        for n_,q0,y0,rr in((5,.70,.60,.36),(5,.42,.80,.36),(1,.0,.92,.40),(3,.86,.70,.26)):
            for k in range(n_):a=k*6.283/n_+r.normal()*.28+q0*5;q=W*q0*r.uniform(.88,1.08);P.append((q*math.cos(a),H*(y0+r.normal()*.025),q*math.sin(a),W*rr*r.uniform(.85,1.15),W*rr*r.uniform(.40,.52)))
    else:   # a rounded dome
        for n_,q0,y0,rr in((6,.58,.45,.40),(5,.52,.66,.40),(3,.26,.84,.38)):
            for k in range(n_):a=k*6.283/n_+r.normal()*.25+y0*7;q=W*q0*r.uniform(.88,1.08);P.append((q*math.cos(a),H*(y0+r.normal()*.03),q*math.sin(a),W*rr*r.uniform(.85,1.12),W*rr*r.uniform(.62,.78)))
    if lod<2:
        for k,p in enumerate(P):
            if (k%2==0 or k<5) if lod==0 else k%3==0:limb(m,fk*(1,.92+.08*(k%2),1),(p[0]*.86,p[1]-p[4]*.35,p[2]*.86),R0*.40,R0*.07,tc,4 if lod==0 else 3,2 if lod==0 else 1,r)
    n,sz={0:(760,1.22),1:(180,2.25),2:(40,4.3)}[lod];sz*=W/5.;pads(m,P,layer,r,n,sz);return m.arr()
def gorj(seed,lod=0,H=19.):   # the tall tree of the hill forest: a straight pale bole, a small high crown in storeys
    r=np.random.default_rng(seed);m=M();tc=(1.02,.98,.90);R0=.40;bx,bz=r.normal(size=2)*.5;pt=lambda t:np.array([bx*t*t,H*.93*t,bz*t*t])
    if lod<2:
        t=np.linspace(0,1,(6,3)[lod]);pipe(m,[pt(q)-(0,.2*(q==0),0) for q in t],[R0*(1.55 if q==0 else 1.-.72*q) for q in t],tc,(9,5)[lod])
    else:m.tube((0,0,0),pt(1),R0,tc,10,0,3,R0*.3)
    P=[]
    for n_,q0,y0,rr in((4,.62,.62,.36),(5,.72,.73,.40),(4,.52,.85,.40),(1,0.,.96,.46)):
        for k in range(n_):a=k*6.283/n_+r.normal()*.35+q0*9;q=3.5*q0*r.uniform(.8,1.15);c=pt(y0);P.append((c[0]+q*math.cos(a),H*(y0+r.normal()*.022),c[2]+q*math.sin(a),3.5*rr*r.uniform(.85,1.15),3.5*rr*r.uniform(.48,.66)))
    if lod<2:
        for k,p in enumerate(P[:-1]):
            if lod==0 or k%3==0:limb(m,pt(min(.9,p[1]/H-.10)),(p[0]*.88,p[1]-p[4]*.3,p[2]*.88),R0*.30,R0*.06,tc,4 if lod==0 else 3,2 if lod==0 else 1,r)
    n,sz={0:(560,1.30),1:(140,2.35),2:(34,4.2)}[lod];pads(m,P,15,r,n,sz);return m.arr()
def bamb(seed,lod=0,H=10.5):   # a clump of bamboo: culms leaning out in arcs, leaves hanging from the upper half
    r=np.random.default_rng(seed);m=M();n={0:20,1:10,2:4}[lod];P=[]
    for k in range(n):
        a=k*2.39996+r.normal()*.2;q=.95*math.sqrt((k+.5)/n);h=H*r.uniform(.72,1.06);l=r.uniform(.9,2.9);d=np.array([math.cos(a),0,math.sin(a)]);t=np.linspace(0,1,(7,4,2)[lod]);C=[d*(q+l*u**2.3)+np.array([0,h*(u-.10*u**4),0]) for u in t];g=r.uniform(.85,1.1)
        pipe(m,C,[.062*(1-.80*u)+.004 for u in t],tuple(np.array((.92,1.06,.46))*g),(5,3,3)[lod])
        for u in(np.linspace(.42,.98,(7,4,2)[lod])):P.append((*(d*(q+l*u**2.3)+np.array([0,h*(u-.10*u**4),0])),.95*(1.15-.4*u),.72))
    n,sz={0:(330,1.30),1:(96,2.2),2:(26,3.9)}[lod];pads(m,P,14,r,n,sz,(.66,.76,.58),(1.18,1.14,.80),.30);return m.arr()
def bush(seed,layer,w=1.0,lod=0):
    r=np.random.default_rng(seed);m=M();P=[(r.normal()*.30*w,.30+r.random()*.32,r.normal()*.30*w,.55*w*r.uniform(.8,1.2),.46*r.uniform(.8,1.2)) for _ in range(4)];pads(m,P,layer,r,92 if lod==0 else 20,.46 if lod==0 else .95,c1=(.98,1.02,.80),under=.0);return m.arr()
def fern(seed,lod=0):
    r=np.random.default_rng(seed);m=M();nf=13 if lod==0 else 7;ns=4 if lod==0 else 2
    for k in range(nf):
        a=k*2.39996+r.normal()*.15;d=np.array([math.cos(a),0,math.sin(a)]);sd=np.array([-d[2],0,d[0]]);L=r.uniform(.85,1.25)*(1-.25*k/nf);ang=r.uniform(.75,1.35);p=d*.05;Q=[p.copy()]
        for i in range(ns):p=p+(d*math.cos(ang)+np.array([0,1,0])*math.sin(ang))*L/ns;ang-=(1.55 if lod==0 else 1.4)/ns;Q.append(p.copy())
        W=.24*L
        for i in range(ns):
            u=norm(np.cross(sd,Q[i+1]-Q[i]));u=u if u[1]>0 else -u;b0,b1=.55+.55*i/ns,.55+.55*(i+1)/ns;e=sd*W;x0,x1=i/ns,(i+1)/ns;c=(1,1.02,.92)
            m.raw([Q[i]-e,Q[i+1]-e,Q[i+1]+e,Q[i]-e,Q[i+1]+e,Q[i]+e],norm(u+(0,.4,0)),[(x0,0),(x1,0),(x1,1),(x0,0),(x1,1),(x0,1)],np.array([b0,b1,b1,b0,b1,b0])[:,None]*np.array(c)*1.05,4,10,np.array([.45+.5*x0,.45+.5*x1,.45+.5*x1,.45+.5*x0,.45+.5*x1,.45+.5*x0]))
    return m.arr()
def blades(seed,layer,s,h,n=4,lod=0):
    r=np.random.default_rng(seed);m=M()
    for k in range(n if lod==0 else 2):
        a=k*math.pi/n+r.normal()*.15;u=np.array([math.cos(a),0,math.sin(a)])*s*.5;v=np.array([-math.sin(a),0,math.cos(a)])*r.uniform(-.16,.16)*s;H=np.array([0,h*r.uniform(.85,1.1),0])+v;c0,c1=np.array((.62,.66,.58)),np.array((1.12,1.08,.9))
        m.raw([-u,u,u+H,-u,u+H,-u+H],(0,1,0),[(0,1),(1,1),(1,0),(0,1),(1,0),(0,0)],np.array([c0,c0,c1,c0,c1,c1]),4,layer,np.array([.5,.5,1,.5,1,1]))
    return m.arr()
def leafstrip(seed,C):   # a coconut frond: a stout midrib, long narrow leaflets with air between them
    r=np.random.default_rng(seed);im=np.zeros((S,S,3),'u1');im[:]=ramp(C,.3);al=np.zeros((S,S),'u1')
    for k in range(58):
        u=k/58;x=S*(.015+.95*u);L=S*.485*min(1,(u+.10)*3.2)**.7*(1-u**2.4*.62)
        for sg in(-1,1):
            a=sg*(math.pi/2-.30-.62*u+r.normal()*.035);t=np.clip(.32+.42*u+(.14 if sg<0 else -.06)+r.normal()*.08,0,1);c=ramp(C,t)*(1.12,1.0,.72) if r.random()<.05 else ramp(C,t);leaf(im,al,x,S/2,a,L*r.uniform(.88,1.04),S*.0066,c,.24,sg*r.uniform(.02,.12))
    for q,w,c in((im,9,(150,160,86)),(im,4,(188,190,116)),(al,9,255)):cv2.line(q,(0,S//2),(int(S*.985),S//2),c,int(w*SS*.6),cv2.LINE_AA)
    return im,al
def fan(seed,C):   # a palmyra leaf: stiff folded rays joined for half their length
    r=np.random.default_rng(seed);im=np.zeros((S,S,3),'u1');im[:]=ramp(C,.3);al=np.zeros((S,S),'u1');o=np.array([S/2,S*.62])
    for k in range(43):
        a=-math.pi/2+(k-21)*.098+r.normal()*.008;L=S*(.57-.11*abs(k-21)/21)*r.uniform(.94,1.03);u=np.array([math.cos(a),math.sin(a)]);v=np.array([-u[1],u[0]]);w=L*.052;t=np.clip(.45+(.16 if k%2 else -.10)+r.normal()*.05,0,1);c=ramp(C,t)
        for q,cc in(([o,o+u*L*.62+v*w,o+u*L],c*1.10),([o,o+u*L*.62-v*w,o+u*L],c*.84)):P=[np.round(np.array(q)*16).astype('i4')];cv2.fillPoly(im,P,tuple(np.clip(cc,0,255)),cv2.LINE_AA,4);cv2.fillPoly(al,P,255,cv2.LINE_AA,4)
    return im,al
def palm(seed=0,lod=0,H=9.):
    r=np.random.default_rng(seed);m=M();n={0:14,1:5,2:3}[lod];bend=r.uniform(.6,1.8);px=lambda t:np.array([bend*t*t,H*t,0]);tc=np.array((.74,.71,.66))
    for k in range(n):
        a,b=px(k/n),px((k+1)/n);R0=.165*(1-.38*k/n)+(.10 if k==0 else 0);m.tube(a,b,R0*(1.05 if lod==0 else 1),tuple(tc*(1.0-.10*(k%2))),10,0,{0:9,1:5,2:3}[lod],.165*(1-.38*(k+1)/n))
    top=px(1);nf={0:26,1:18,2:12}[lod];ns={0:7,1:4,2:2}[lod]
    if lod==0:
        for k in range(9):a=k*2.4;m.ball(top+(math.cos(a)*.24,-.22-.10*(k%2),math.sin(a)*.24),.125,(.46,.56,.22) if k%3 else (.62,.50,.24),1,0,7)
        for k in range(5):a=k*1.3;m.tube(top+(0,-.25,0),top+(math.cos(a)*.32,.25,math.sin(a)*.32),.05,(.56,.50,.36),10,0,4,.03)
    for k in range(nf):
        a=k*2.39996;q=k/nf;dead=q>.90;el=1.25-1.70*q+r.normal()*.10;L=3.7*r.uniform(.86,1.08)*(1-.18*(q>.8));d=np.array([math.cos(a),0,math.sin(a)]);side=np.array([-d[2],0,d[0]]);p=top.copy();pts=[p.copy()];ang=el
        for i in range(ns):
            p=p+(d*math.cos(ang)+np.array([0,1,0])*math.sin(ang))*L/ns;ang-=(1.15+.55*q)*(.55+.9*i/ns)/ns;pts.append(p.copy())
        tw=r.normal()*.22;W=.78*(1+.30*(lod==2));c0=np.array((1.10,.86,.50) if dead else (.92,1.0,.80) if q>.45 else (1.06,1.10,.82))
        for i in range(ns):
            t=pts[i+1]-pts[i];u=norm(np.cross(side,t));u=u if u[1]>0 else -u;sd=norm(side+u*tw);u0,u1=i/ns,(i+1)/ns;ao=.52+.46*(1-q);g0,g1=.72+.30*u0,.72+.30*u1
            for sg in((-1,1) if lod<2 else (0,)):
                if lod<2:e=sd*sg*W-u*(.30+.34*q);v0,v1=.5,.5+sg*.5;Q=[pts[i],pts[i+1],pts[i+1]+e,pts[i],pts[i+1]+e,pts[i]+e];na=norm(u+(0,.25,0));nb=norm(u*.8+sd*sg*.75+(0,.2,0));m.raw(Q,np.array([na,na,nb,na,nb,nb]),[(u0,v0),(u1,v0),(u1,v1),(u0,v0),(u1,v1),(u0,v1)],np.array([g0,g1,g1,g0,g1,g0])[:,None]*c0,4,0,ao)
                else:e=sd*W;m.raw([pts[i]-e,pts[i+1]-e,pts[i+1]+e,pts[i]-e,pts[i+1]+e,pts[i]+e],u,[(u0,0),(u1,0),(u1,1),(u0,0),(u1,1),(u0,1)],c0*.92,4,0,ao)
    return m.arr()
def tal(seed,lod=0,H=10.):   # palmyra: a black straight trunk and a round head of fans
    r=np.random.default_rng(seed);m=M();tc=(.46,.44,.42);n={0:9,1:4,2:2}[lod]
    for k in range(n):m.tube((0,H*k/n,0),(0,H*(k+1)/n,0),.24*(1-.28*k/n)+(.10 if k==0 else 0),tuple(np.array(tc)*(1-.10*(k%2))),10,0,{0:9,1:5,2:3}[lod],.24*(1-.28*(k+1)/n))
    top=np.array([0,H,0.]);nf={0:30,1:18,2:10}[lod]
    for k in range(nf):
        a=k*2.39996;q=k/nf;el=1.35-2.05*q+r.normal()*.10;d=np.array([math.cos(a)*math.cos(el),math.sin(el),math.sin(a)*math.cos(el)]);sd=norm(np.array([-math.sin(a),0,math.cos(a)])+r.normal(size=3)*.16);b=top+d*r.uniform(.75,1.05);z=1.5*r.uniform(.85,1.1)*(1.25 if lod==2 else 1);u=norm(np.cross(sd,d));u=u if u[1]>0 else -u;c=np.array((1.08,.88,.56) if q>.88 else (1,1.02,.88))*(1.05-.40*q)
        if lod==0:m.tube(top,b,.035,(.50,.52,.28),1,0,4)
        for sg in(-1,1):   # folded along the middle ray
            e=sd*sg*z*.62+u*.20*z;f=d*z*1.12;nn=norm(u-sd*sg*.35+(0,.2,0));m.raw([b-f*.1,b-f*.1+e,b+f*.9+e,b-f*.1,b+f*.9+e,b+f*.9],nn,[(.5,1),(.5+sg*.5,1),(.5+sg*.5,0),(.5,1),(.5+sg*.5,0),(.5,0)],c,4,12,.95-.5*q)
    return m.arr()
def jhau(seed=0,lod=0,H=11.):   # casuarina: feathery sprays hanging in whorls round a straight stem, light coming through
    r=np.random.default_rng(seed);m=M();tc=(.62,.58,.54);k_={0:8,1:3,2:2}[lod];t=np.linspace(0,1,k_+1);pipe(m,np.stack([.12*t+.05*np.sin(t*7+seed)*(lod==0),-.05+H*.98*t,.08*t],1),.24*(1-t)**.8+.018,tc,{0:9,1:5,2:3}[lod])
    n={0:430,1:110,2:26}[lod];y=H*(.17+.80*r.random(n)**.88);rad=((1.-(y/H)**1.7)*2.0+.22)*(1+.22*np.sin(y*2.3+seed));a=r.uniform(0,6.283,n);q=rad*np.sqrt(r.uniform(.05,1,n));C=np.stack([q*np.cos(a)+.01*y,y,q*np.sin(a)],1)
    if lod==0:
        for k in range(26):yy=H*(.18+.72*k/26);b=k*2.4;R=((1-(yy/H)**1.7)*2.0+.2)*.8;m.tube((.01*yy,yy,0),(R*math.cos(b),yy+.55,R*math.sin(b)),.035*(1.2-yy/H),tc,10,0,4,.008)
    d=norm(np.stack([np.cos(a+r.normal(size=n)*.8),r.normal(size=n)*.12,np.sin(a+r.normal(size=n)*.8)],1));up=norm(np.stack([.35*np.cos(a)+r.normal(size=n)*.45,np.ones(n),.35*np.sin(a)+r.normal(size=n)*.45],1));u=norm(np.cross(up,d));v=np.cross(d,u);sz=({0:1.12,1:2.1,2:4.}[lod]*r.uniform(.75,1.2,(n,1)))/2;u=u*sz*.85;v=v*sz
    P=np.stack([C-u-v,C+u-v,C+u+v,C-u-v,C+u+v,C-u+v],1);ax=P*(1,0,1);N=norm(norm(ax)+(0,.45,0));t=np.clip(np.linalg.norm(ax,axis=2)/np.maximum(rad,.3)[:,None],0,1.1);hy=np.clip((P[...,1]/H),0,1);col=(np.array((.86,.98,.86))+np.array((.55,.44,.18))*(.65*t+.35*hy)[...,None])*r.uniform(.88,1.12,(n,1,1))
    m.raw(P.reshape(-1,3),N.reshape(-1,3),np.tile([(0,1),(1,1),(1,0),(0,1),(1,0),(0,0)],(n,1)),col.reshape(-1,3),4,4,np.clip(.42+.55*t,.4,1).reshape(-1));return m.arr()
def meshes(E):
    L=lambda f:[f(0),f(1),f(2)]
    for i in range(3):
        E.m[f'rain{i}']=L(lambda l:broad(21+i,1,[10.,9.2,10.8][i],[5.2,4.8,5.6][i],l));E.m[f'mango{i}']=L(lambda l:broad(41+i,2,[8.,7.4,8.8][i],[3.9,3.6,4.3][i],l,'dome'));E.m[f'krish{i}']=L(lambda l:broad(61+i,3,[7.8,7.2,8.2][i],[4.2,3.9,4.5][i],l))
    for i in range(2):E.m[f'gorj{i}']=L(lambda l:gorj(81+i,l,[19.,16.5][i]));E.m[f'bamb{i}']=L(lambda l:bamb(91+i,l,[10.5,8.8][i]))
    for i in range(3):E.m[f'palm{i}']=L(lambda l:palm(i,l,[9.,8.2,9.8][i]))
    for i in range(3):E.m[f'jhau{i}']=L(lambda l:jhau(i,l,[9.5,11.,12.5][i]))
    b=blades(12,13,.42,.20,3);b[:,8:11]=np.where(b[:,1:2]>.02,(1.12,1.10,.86),(.96,1.0,.74));b[:,13]=1;E.mesh('lawnb',b)
    E.m['sh_green']=[bush(5,1,1.1),bush(5,1,1.1,1)];E.m['tuft']=[blades(2,5,.95,.72)];E.mesh('gras',blades(4,11,1.25,1.0,5));E.mesh('gras2',blades(8,5,1.1,.62,4));E.m['gras'].append(blades(4,11,1.25,1.0,5,1));E.m['gras2'].append(blades(8,5,1.1,.62,4,1));E.mesh('fern0',fern(3));E.m['fern0'].append(fern(3,1));E.mesh('fern1',fern(9));E.m['fern1'].append(fern(9,1))
if __name__=='__main__':
    c,a=leaves();g=ground();o=np.zeros((1024,2560,3),'u1');o[:]=(150,170,190)
    for i,k in enumerate((1,2,3,14,15)):q=cv2.resize(c[k],(512,512)).astype('f4');w=a[k][...,None]/255.;o[:512,i*512:i*512+512]=q*w+o[:512,i*512:i*512+512]*(1-w)
    for i,k in enumerate((1,2,7,10)):o[512:,i*512:i*512+512]=g[k]
    q=c[11].astype('f4');w=a[11][...,None]/255.;o[512:,2048:]=q*w+o[512:,2048:]*(1-w);Image.fromarray(o).save('/tmp/m1.png')

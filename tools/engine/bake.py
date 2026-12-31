import numpy as np,ctypes,cv2,cairocffi as C,math,threading
from PIL import Image,ImageDraw,ImageFont,features
O='/home/claude/k/bake/'
import os;os.makedirs(O,exist_ok=True)
lib=ctypes.CDLL('/home/claude/k/src/sky.so')
def sd(az,el):a,e=map(math.radians,(az,el));return np.array([math.sin(a)*math.cos(e),math.sin(e),-math.cos(a)*math.cos(e)],'f4')
SKY=dict(
 day=dict(az=215,el=50,sunc=(4.3,3.95,3.4),zen=(.085,.25,.72),hor=(.50,.72,.98),glow=(.35,.30,.22),lit=(1.75,1.70,1.62),dark=(.34,.42,.56),cov=.17,seed=3.3,cir=.35),
 day2=dict(az=150,el=42,sunc=(4.3,3.9,3.25),zen=(.075,.24,.70),hor=(.52,.74,.98),glow=(.40,.33,.22),lit=(1.75,1.68,1.58),dark=(.34,.42,.56),cov=.20,seed=11.7,cir=.3),
 sunrise=dict(az=118,el=7,sunc=(4.2,2.35,1.05),zen=(.16,.27,.52),hor=(.90,.52,.38),glow=(1.5,.72,.22),lit=(1.55,.85,.55),dark=(.34,.30,.42),cov=.20,seed=21.1,cir=.8),
 sunset=dict(az=242,el=6,sunc=(4.4,2.1,.75),zen=(.15,.22,.47),hor=(.98,.44,.22),glow=(1.9,.75,.16),lit=(1.75,.78,.38),dark=(.33,.25,.36),cov=.21,seed=31.9,cir=.9),
 dusk=dict(az=250,el=3,sunc=(.16,.19,.34),zen=(.018,.036,.115),hor=(.12,.13,.24),glow=(.50,.20,.09),lit=(.20,.15,.19),dark=(.03,.04,.085),cov=.28,seed=41.2,cir=.4),
 rain=dict(az=200,el=55,sunc=(.55,.58,.60),zen=(.34,.39,.45),hor=(.55,.60,.65),glow=(.05,.05,.05),lit=(.55,.58,.62),dark=(.24,.28,.33),cov=.80,seed=51.2,cir=.0),
)
def bake_sky(n):
    p=SKY[n];W,H=3072,1024;out=np.zeros((H,W,3),'f4');A=lambda *x:np.array(x,'f4').ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    s=sd(p['az'],p['el'])
    def job(a,b):lib.sky(out.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),W,H,A(*s),A(*p['sunc']),A(*p['zen']),A(*p['hor']),A(*p['glow']),A(*p['lit']),A(*p['dark']),ctypes.c_float(p['cov']),ctypes.c_float(p['seed']),ctypes.c_float(p['cir']),a,b)
    # interleave work across 2 threads
    st=[(k,k+64) for k in range(0,H,64)]
    def run(o):
        for a,b in st[o::2]:job(a,b)
    T=[threading.Thread(target=run,args=(o,)) for o in(0,1)];[t.start() for t in T];[t.join() for t in T]
    out=cv2.GaussianBlur(np.concatenate([out[:,-8:],out,out[:,:8]],1),(3,3),.6)[:,8:-8]
    np.save(O+f'sky_{n}.npy',out.astype('f2'));return out
rng=np.random.default_rng(1)
def noise(n,beta,seed,ax=1,ay=1):
    r=np.random.default_rng(seed);f=np.fft.fft2(r.normal(size=(n,n)));kx=np.fft.fftfreq(n)*n*ax;ky=np.fft.fftfreq(n)[:,None]*n*ay
    k=np.sqrt(kx**2+ky**2);k[0,0]=1e9;x=np.real(np.fft.ifft2(f/k**beta));x-=x.mean();x/=x.std();return x
def tone(base,*layers):   # base sRGB 0..1
    a=np.ones(layers[0][0].shape+(3,))*np.array(base)
    for n,amp in layers:a*=(1+n[...,None]*np.array(amp))
    return a
def tex():
    n=512;T=[]
    def put(rgb,h):T.append(np.dstack([np.clip(rgb,0,1),np.clip(h*.5+.5,0,1)]))
    a,b,c=noise(n,1.2,1),noise(n,.2,2),noise(n,.7,3)
    rip=np.sin((np.mgrid[:n,:n][0]*2*np.pi*14/n)+a*1.3)
    put(tone((.86,.755,.58),(a,.03),(b,.045),(c,.035)),.25*a+.35*b+.3*rip)        #0 sand
    g=noise(n,.35,5,1,.6);g2=noise(n,1.3,6);put(tone((.33,.50,.155),(g,(.17,.13,.2)),(g2,(.13,.06,.1))),.8*g*.5)     #1 grass
    put(tone((.27,.275,.285),(b,.07),(a,.04)),.3*b)                              #2 asphalt
    put(tone((.80,.79,.77),(a,.025),(c,.025),(b,.012)),.12*c)                      #3 plaster/concrete
    yy,xx=np.mgrid[:n,:n]                                                        #4 wood planks (8 planks)
    pl=(xx*8//n);tint=np.random.default_rng(4).normal(size=8)[pl]*.09;gr=noise(n,.9,8,6,.35);gap=((xx*8)%n)/n;ge=((gap<.035)|(gap>.965))
    w=tone((.66,.455,.275),(gr,.085))*(1+tint[...,None]);w[ge]*=.35;put(w,np.where(ge,-.9,gr*.2))
    th=noise(n,.55,9,3,.25);put(tone((.72,.565,.34),(th,.20),(a,.04)),th*.5)      #5 thatch
    # 6 paver: herring/brick 8x16
    r=yy*16//n;off=(r%2)*(n//16);u=(xx+off)%n;cu=u*8//n;fu=(u*8%n)/n;fv=(yy*16%n)/n;gp=(fu<.045)|(fv<.09)
    tn=np.random.default_rng(6).normal(size=(16,8))[r,cu];p=tone((.80,.77,.73),(b,.03),(a,.02))*(1+.07*tn[...,None]);p[gp]*=.62;put(p,np.where(gp,-.7,.15*b))
    rk=noise(n,1.0,10);put(tone((.56,.53,.49),(rk,.13),(b,.06)),rk*.6)            #7 rock
    # 8 brick
    br=np.array([.68,.33,.23]);q=np.ones((n,n,3))*br*(1+.13*tn[...,None])*(1+.05*b[...,None]);q[gp]=(.72,.68,.62);put(q,np.where(gp,-.6,.2*b))
    # 9 roof tin / tiles: horizontal waves
    wv=np.sin(xx*2*np.pi*16/n);put(tone((.86,.86,.86),(a,.03),(c,.04)),wv*.8)
    T=np.array(T);np.save(O+'tex.npy',(T*255).astype('u1'))
    N=np.dstack([noise(512,1.35,20),noise(512,1.0,21),noise(512,1.35,22),noise(512,.6,23)]);np.save(O+'noise.npy',(np.clip(N/6+.5,0,1)*255).astype('u1'))
def leafcanvas(n=512):
    s=C.ImageSurface(C.FORMAT_ARGB32,n,n);return s,C.Context(s)
def topix(s):
    a=np.frombuffer(s.get_data(),'u1').reshape(s.get_height(),s.get_width(),4).astype('f4')/255;al=a[...,3:];rgb=a[...,2::-1]/np.maximum(al,1e-3)
    # bleed colours outwards so mipmaps keep green edges
    m=al[...,0]>.4;bl=cv2.blur(rgb*m[...,None],(41,41));bw=cv2.blur(m.astype('f4'),(41,41))[...,None];fill=np.where(bw>0,bl/np.maximum(bw,1e-4),rgb[m].mean(0))
    rgb=np.where(m[...,None],rgb,fill);return np.dstack([rgb,al])
def leaf(c,x,y,L,w,ang,col,vein=True):
    c.save();c.translate(x,y);c.rotate(ang);c.move_to(0,0);c.curve_to(L*.3,-w,L*.7,-w*.8,L,0);c.curve_to(L*.7,w*.8,L*.3,w,0,0);c.set_source_rgb(*col);c.fill()
    if vein:
        c.move_to(0,0);c.line_to(L*.95,0);c.set_line_width(max(1,w*.12));c.set_source_rgb(*[min(1,k*1.25) for k in col]);c.stroke()
    c.restore()
def foliage():
    F=[];R=np.random.default_rng(3);n=512
    def g(h=.27,s=.62,v=.45,dh=.02,dv=.12):
        import colorsys;return colorsys.hsv_to_rgb(h+R.normal()*dh,np.clip(s+R.normal()*.06,0,1),np.clip(v+R.normal()*dv,.12,.9))
    # 0 palm frond half pair: rachis along +x (u), leaflets both sides
    s,c=leafcanvas()
    for k in range(70):
        x=10+k/70*490;L=(230*math.sin(min(1,k/14)*math.pi/2)*(1-.72*(k/70)**2.2))
        for sg in(-1,1):leaf(c,x,256,L*R.uniform(.9,1.05),6.5,sg*(math.radians(62-24*k/70)+R.normal()*.05),g(.235,.60,.50,.015,.09),False)
    c.set_source_rgb(.62,.60,.28);c.set_line_width(7);c.move_to(0,256);c.line_to(500,256);c.stroke();F.append(topix(s))
    def cluster(h,sv,v,nl,Lr,w,bl=None):
        s,c=leafcanvas()
        for k in range(nl):
            r=math.sqrt(R.random())*200;a=R.uniform(0,6.28);sh=.62+.38*k/nl
            col=g(h,sv,v*sh,.02,.05)
            if bl is not None and R.random()<bl[0] and k>nl*.35:col=[np.clip(q*R.uniform(.82,1.12),0,1) for q in bl[1]]
            leaf(c,256+r*math.cos(a),256+r*math.sin(a),R.uniform(*Lr),w,a+R.normal()*.9,col)
        F.append(topix(s))
    cluster(.265,.68,.52,330,(34,60),11)             #1 broadleaf mid green
    cluster(.29,.70,.40,300,(48,80),12)              #2 mango, darker
    cluster(.27,.62,.46,330,(28,46),10,(.62,(.93,.22,.08)))  #3 krishnachura
    # 4 casuarina needles: drooping wisps
    s,c=leafcanvas()
    for k in range(900):
        x=R.uniform(30,480);y=R.uniform(0,330);L=R.uniform(70,180)*(1-abs(x-256)/420);c.move_to(x,y);dx=R.normal()*16;c.curve_to(x+dx*.3,y+L*.4,x+dx,y+L*.7,x+dx*1.4,y+L)
        c.set_source_rgb(*g(.25,.42,.36+.18*k/900,.02,.05));c.set_line_width(R.uniform(1.6,3.2));c.stroke()
    F.append(topix(s))
    # 5 grass tuft
    s,c=leafcanvas()
    for k in range(150):
        x=R.uniform(60,450);h=R.uniform(180,470);dx=R.normal()*70;c.move_to(x-6,512);c.curve_to(x,512-h*.5,x+dx*.5,512-h*.8,x+dx,512-h);c.curve_to(x+dx*.5+6,512-h*.7,x+8,512-h*.4,x+7,512);c.set_source_rgb(*g(.24,.62,.50,.02,.1));c.fill()
    F.append(topix(s))
    cluster(.27,.6,.42,260,(26,42),11,(.55,(.92,.14,.42)))   #6 bougainvillea pink
    cluster(.27,.6,.42,260,(26,42),11,(.55,(.98,.68,.08)))   #7 marigold
    # 8 banana leaf along u
    s,c=leafcanvas();c.move_to(0,256);c.curve_to(120,90,380,90,512,250);c.curve_to(380,420,120,420,0,256);c.set_source_rgb(.36,.60,.17);c.fill()
    for k in range(60):
        x=20+k*8;c.set_source_rgb(*g(.26,.68,.58,.01,.06));c.set_line_width(5);c.move_to(x,256);c.line_to(x+26,100);c.move_to(x,256);c.line_to(x+26,412);
        c.save();c.set_operator(C.OPERATOR_ATOP);c.stroke();c.restore()
    c.set_source_rgb(.75,.80,.42);c.set_line_width(9);c.move_to(0,256);c.line_to(500,252);c.stroke();F.append(topix(s))
    cluster(.27,.6,.42,260,(26,42),11,(.5,(.97,.96,.93)))    #9 white flowers
    # mip chain with preserved coverage
    F=np.array(F);mips=[]
    cov=(F[...,3]>.5).mean((1,2));cur=F
    while True:
        m=cur.copy()
        for k in range(len(m)):
            lo,hi=.5,6
            for _ in range(14):
                q=(lo+hi)/2
                if (np.clip(m[k,...,3]*q,0,1)>.5).mean()<cov[k]:lo=q
                else:hi=q
            m[k,...,3]=np.clip(m[k,...,3]*(lo if cur is not F else 1),0,1)
        mips.append((m*255).astype('u1'))
        if cur.shape[1]==1:break
        cur=cur.reshape(len(cur),cur.shape[1]//2,2,cur.shape[2]//2,2,4).mean((2,4))
    np.savez(O+'fol.npz',**{str(i):m for i,m in enumerate(mips)})
if __name__=='__main__':
    import sys,time
    if 'tex' in sys.argv or len(sys.argv)==1:tex();foliage()
    if 'sky' in sys.argv or len(sys.argv)==1:
        for n in SKY:
            t=time.time();o=bake_sky(n);print(n,round(time.time()-t,1),flush=True)

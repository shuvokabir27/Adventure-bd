import sys,os,time,math,numpy as np,cv2,subprocess;sys.path.insert(0,'/home/claude/k/src')
from engine import *;import world as W,extra as X,mapshot;from light import L;from shots import S,END
FPS=25;XF=.12  # half a dissolve, seconds
class Show:
    def __init__(s):
        s.E=E=Engine(4,int(os.environ.get('SS','1600')));E.nosh=E.nosh|{'noban'};W.meshes(E);X.more_meshes(E);s.z={}
        s.z['mod']=(X.merge(W.modern(E),X.extras_modern(E)),0);s.z['old']=(W.old(E),1);s.z['brg']=(W.bridge(E),2);s.z['sec']=(W.section(E),3)
        s.P=[W.crowd_modern(),W.crowd_town(),X.seated(E)];s.PO=W.crowd_old();s.T=W.traffic_modern()
        r=np.random.default_rng(5);s.PS=W.People(31);H=lambda x,z:0*x
        for sx in(-1,1):n=16;x=sx*r.uniform(15.8,19,n);z=-r.uniform(6,90,n);s.PS.walk(x,z,x,z-30,H)
        s.TS=W.Traffic(9);[s.TS.lane((x,-380),(x,-14),30,8,('car','suv','erick','car'),y=0.) for x in(-9.,-5.4)];[s.TS.lane((x,-14),(x,-380),30,8,('car','suv','erick','car'),y=0.) for x in(9.,5.4)]
        s.PB=None
    def dyn(s,z,t,sh):
        if z=='mod':
            L_=[p.items(t) for p in s.P]+[s.T.items(t),W.ring_traffic(t),W.cyclists(t),W.boats(t%40,X.BOATM),W.boats(t%40,X.DOCK),W.boats(t,X.FISH,'fishboat'),X.boat_people(t%40),X.swings(t)]
            if sh.get('truck'):L_.append([('gtruck',np.array([I(64+(t-sh['t'])*-1.4,4,-216.5,-PI2,1,(.95,.95,.93))])),('bin3',np.array([I(56.5,4,-210.6,0),I(53.5,4,-210.6,0)]))])
            if sh.get('cyc'):
                g=t-sh['t'];B=[];
                for k,(x,dz,kd) in enumerate(((13.2,-7.5,'tee'),(14.5,-9.6,'salwar'),(13.3,-12.5,'shirt'),(14.4,-15.5,'shorts'))):
                    z_=-742-4.6*g+dz;f_=(t*1.1+k*.37)%1*4;i_=int(f_);L_.append([('bike',np.array([I(x,4,z_,math.pi,1,W.CARC[(k*3+1)%8])])),(f'{kd}|c{i_}',np.array([I(x,4.02,z_+.12,math.pi,.98,W.TOPS[k*2+1],W.BOTS[k],f_-i_,.6)]))])
            # traffic lights
            tl=[];st=int(t/3)%2
            for ang,yaw in((.62,math.pi),(math.pi-.62,math.pi),(-.62,0),(math.pi+.62,0)):
                px,pz=31.5*math.cos(ang),-480+31.5*math.sin(ang);c,q=math.cos(yaw),math.sin(yaw)
                for lx,ly in((-2.6,5.75),(-4.8,5.9),(0,3.2)):
                    for k,(col) in enumerate(((1,.06,.04),(1,.62,.05),(.06,.95,.30))):
                        on=(k==2) if st else (k==0);z0=.30;tl.append(I(px+c*lx+q*z0,4+ly+.35-.35*k,pz-q*lx+c*z0,yaw,1,np.array(col)*(1. if on else .16)))
            L_.append([('tl_lamp',np.array(tl))]);return X.merge(*L_)
        if z=='old':return X.merge(s.PO.items(t),W.jam_old(t))
        if z=='brg':return X.merge(W.bridge_traffic(t),W.boats(t,[(-120,130,2.6,.5,-.8,(.12,.42,.62),(.95,.75,.2)),(90,210,-.6,-.3,.8,(.75,.2,.15),(.95,.95,.9)),(170,60,.3,.2,.8,(.15,.5,.35),(.95,.75,.2)),(-60,40,1.2,.7,.2,(.75,.2,.15),(.95,.95,.9))],'fishboat'))
        if z=='sec':
            o=[s.PS.items(t),s.TS.items(t)]
            if sh.get('cable'):
                k=min(max((t-91.3)/1.9,0),1);k=k*k*(3-2*k);PZ=np.arange(-3,-200,-24.)
                if k<1:o.append([('wires3',np.array([I(0,-10.5*k,0)])),('pole_old',np.concatenate([W.IV(np.full(len(PZ),x),-10.5*k,PZ,0) for x in(-16.,16.)]))])
            return X.merge(*o)
    def cam(s,sh,t):
        u=(t-sh['t'])/(sh['e']-sh['t']);u=min(max(u,-.1),1.1)
        if sh.get('ease')=='in':
            q=min(max((u-.12)/.88,0),1);v=q*q*q*(q*(6*q-15)+10);a,b=np.array(sh['e0'],float),np.array(sh['e1'],float);H=math.exp(math.log(a[1])*(1-v)+math.log(b[1])*v);w=v;e=a+(b-a)*w;e[1]=H;tg=np.array(sh['t0'],float)+(np.array(sh['t1'],float)-sh['t0'])*w
            return e,tg,sh['f']
        if sh['e0'][2]=='boat':
            x=-820+1.7*(t%40);z=46+.05*(t%40);k=t-sh['t'];return np.array([x+11-1.0*k,3.2,z+8.5-.4*k]),np.array([x-1.5,1.3,z-2.]),sh['f']
        v=.5*u+.5*(u*u*(3-2*u)) if 0<=u<=1 else u
        e=np.array(sh['e0'])*(1-v)+np.array(sh['e1'])*v;tg=np.array(sh['t0'])*(1-v)+np.array(sh['t1'])*v;e[1]+=.05*math.sin(t*.9);return e,tg,sh['f']
    def one(s,sh,t):
        z=sh['z'];E=s.E
        if z=='map':
            return mapshot.frame((t-sh['t'])/(sh['e']-sh['t']))
        if z=='morph':
            m0,m1=sh['m0'],sh['m1'];k=(t-m0)/(m1-m0)
            if k<=0:return s.go(sh,'old',t)
            if k>=1:return s.go(sh,'mod',t)
            A=s.go(sh,'old',t).copy();B=s.go(sh,'mod',t);n=A.shape[0]
            if not hasattr(s,'rr'):
                y,x=np.mgrid[:n,:n].astype('f4');s.rr=np.sqrt((x-n*.5)**2+((y-n*.56)*1.25)**2)/n
            R=(k*k*(3-2*k))*1.0;m=np.clip((R-s.rr)*60+.5,0,1);g=np.exp(-((s.rr-R)*75)**2)
            o=A*(1-m[...,None])+B*m[...,None]+g[...,None]*np.array([110,225,190],'f4');return np.clip(o,0,255).astype('u1')
        return s.go(sh,z,t)
    def go(s,sh,z,t):
        E=s.E;st,zi=s.z[z];e,tg,f=s.cam(sh,t);l=L[sh['l']];d=s.dyn(z,t,sh);kw=dict(zone=zi,sr=sh['sr'],near=sh.get('near',.25));fx=[];lights=[];night=l.get('night',0)
        if sh['e0'][2]=='boat':a=b=tg
        else:a,b=np.array(sh['t0'],float),np.array(sh['t1'],float)
        e0,e1=(np.array(sh['e0'],float),np.array(sh['e1'],float)) if sh['e0'][2]!='boat' else(e,e)
        c=(a+b)/2;em=(e0+e1)/2;v=c-em;v[1]=0;L_=np.linalg.norm(v);sc=em+v*min(1,sh['sr']*.72/max(L_,1)) if L_>sh['sr']*.9 else c;sc=np.array([sc[0],0,sc[2]])
        if sh.get('ease')=='in':sc=np.array([0,0,-230.])
        kw['sc']=np.round(sc,1)
        if z=='brg':kw.update(sea='lake',calm=1.,refl=bool(sh.get('refl')))
        if z=='sec':kw['sea']=None
        if z=='mod' and em[2]<-260 and em[1]<60:kw['sea']=None if tg[2]<e[2] else 'sea'
        E.scr=E.scrs[0 if t<147.35 else 1 if t<148.35 else 2]
        if sh.get('scr') and t<146.5:E.scr=E.scrs[int(t/1.4)%2]
        if z=='mod' and np.hypot(e[0],e[2]+480)<150:fx.append(X.fountain_fx(t,e,tg,night))
        if sh.get('rain'):
            fx+= [X.rain_fx(t,e,tg),X.splash_fx(t,e,tg,3.3,11,-30,0,0.)];kw['wet']=1.
            q=X.FP[:500];zz=-(q[:,0]*26+(-t*0));xx=np.where(q[:,1]<.5,10.75-((t*1.2+q[:,2]*3)%3)*0,10.6);P=np.stack([10.55+q[:,3]*.35,np.full(500,.03),-((q[:,0]*30-t*2.2)%30)],1);fx.append(X.bill(P,.05,(.85,.93,1.,.40),e,tg))
        if sh.get('drain') or sh.get('cable'):
            q=X.FP[:900]
            for sx in(-1,1):
                if sh.get('cable'):continue
                y=(q[:260,1]+t*1.1)%1;P=np.stack([sx*10.45-sx*.25*y*y+.10*(q[:260,0]-.5),-.1-1.25*y,.10+.05*q[:260,2]],1);fx.append(X.bill(P,.035,(.55,.80,.95,.6),e,tg))
                y=(q[:300,1]+t*.9)%1;P=np.stack([sx*(4+6.4*y),np.full(300,.03),-q[:300,0]*1.4],1);fx.append(X.bill(P,.022,(.6,.82,.95,.35),e,tg))
        if sh.get('ban'):
            k=min(max((t-158.7)/1.5,0),1)
            if k>0:
                k2=k*k*(3-2*k);st=[(n,a.copy()) if n.startswith('old') and not n.startswith('oldx') else (n,a) for n,a in st];dst=[]
                for n,a in st:
                    if n[:3]=='old':
                        w=(a[:,11]>W.edge(a[:,3])-12)&(np.abs(a[:,3])<330);a[w,7]-=27*k2;dst+=[r for r in a[w][:,[3,11]] if abs(r[0])<90]
                kw['sc']=kw['sc']+(0,0,k*1e-3)
                if k<1:
                    q=X.FP[:60*len(dst)];n=len(q);D=np.repeat(np.array(dst),60,0)[:n];P=np.stack([D[:,0]+(q[:,0]-.5)*17,3.2+q[:,1]*4*math.sin(k*3.14),D[:,1]+(q[:,2]-.3)*12],1);fx.append(X.bill(P,1.6+1.8*k,(.72,.66,.56,.16*math.sin(k*3.14)),e,tg))
            j=min(max((t-157.2)/.45,0),1);j=1-(1-j)**3
            if j>0:
                f_=tg-e;f_/=np.linalg.norm(f_);p=e+f_*9;d.append(('noban',np.array([I(p[0],p[1]+.2,p[2],math.atan2(-f_[0],-f_[2]),1.35*j*(1+.03*math.sin(t*6)),pitch=math.asin(-f_[1])*-1)])))
        if sh.get('dist'):
            k=min(max((t-161.6)/2.2,0),1);k=k*k*(3-2*k);x=44.;pu=.75+.25*math.sin(t*5)
            Z=np.linspace(-2,-2-133*k,24);fx.append(X.ribbon([(x,max(float(W.hgt(x,z)),0)+.6,z) for z in Z],3.4,(.15*pu,1.6*pu,1.35*pu,.8)))
            for zz in ([-2] if k<1 else [-2,-135]):fx.append(X.ribbon([(x-13,float(W.hgt(x,zz))+.7,zz),(x+13,float(W.hgt(x,zz))+.7,zz)],2.4,(1.7,1.5,.3,.85)))
            for i,(za,zb,t0,cc) in enumerate(((-205,-138,165.,(.25,1.3,.4)),(-274,-244,165.6,(1.4,.9,.15)),(-388,-358,166.2,(.2,.8,1.6)))):
                q=min(max((t-t0)/.5,0),1)*.34
                if q>0:fx.append(X.quadfx((-420,4.6,za),(420,4.6,za),(420,4.6,zb),(-420,4.6,zb),(*cc,q)))
        if night:
            P=[]
            if sh.get('lampline'):
                x=np.arange(-624,630,16.);on=np.clip((t-227.6)*90-(np.abs(x+100)),0,60)/60 if t<229.5 else np.ones(len(x))
                P=[((a,8.25,-98.5),q) for a,q in zip(x,on)]+[((a+8,8.25,-79.2),q) for a,q in zip(x,on)]
                cc=e+(tg-e)*.35;P.sort(key=lambda p:np.hypot(p[0][0]-cc[0],p[0][2]-cc[2]));lights=[((p[0],p[1],p[2]),(1.0,.70,.38),17.*q) for p,q in P[:14]]
                fx.append(X.bill(np.array([p for p,_ in P]),1.7,np.array([(1.5*q,.95*q,.42*q,.34*q) for _,q in P]),e,tg))
            else:
                lights=[((6*math.cos(a),4.8,-480+6*math.sin(a)),c_,7.) for a,c_ in zip(np.arange(6)*1.047+t*.0,((.4,.9,1.4),(1.3,.4,.9),(1.4,.9,.3))*2)]+[((0,9.5,-474),(1.2,.9,.5),6.),((5,8,-474),(1.0,.8,.5),5.)]
        E.nosh.discard('x');out=E.render(st,d,e,tg,f,t,l,fx=np.concatenate(fx) if fx else None,lights=lights,cshift=t*.00025,**kw)
        if out.shape[0]!=1920:
            out=cv2.resize(np.ascontiguousarray(out),(1920,1920),interpolation=cv2.INTER_LANCZOS4);out=cv2.addWeighted(out,1.35,cv2.GaussianBlur(out,(0,0),1.1),-.35,0)
        return out
    def frame(s,t):
        i=max(k for k,q in enumerate(S) if q['t']<=t+1e-6);sh=S[i]
        f=s.one(sh,t)
        def mix(o,w):return cv2.addWeighted(f,1-w,o,w,0)
        if i+1<len(S) and S[i+1]['t']-t<XF:f=mix(s.one(S[i+1],t),.5*(1-(S[i+1]['t']-t)/XF))
        elif i>0 and t-sh['t']<XF:f=mix(s.one(S[i-1],t),.5*(1-(t-sh['t'])/XF))
        if t<.4:f=cv2.convertScaleAbs(f,alpha=t/.4)
        if t>END-.2:f=cv2.convertScaleAbs(f,alpha=max(0,min(1,(END+.28-t)/.48)))
        return f
PI2=math.pi/2
def enc(p,w,h):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',p],stdin=subprocess.PIPE)
if __name__=='__main__':
    A=Show();m=sys.argv[1]
    if m=='still':
        for a in sys.argv[2:]:
            i=None;t=float(a);q=time.time();f=A.frame(t);print(a,'%.2f'%(time.time()-q),A.E.tri if hasattr(A.E,'tri') else '',flush=True);cv2.imwrite(f'/home/claude/k/st_{a}.jpg',f[...,::-1])
    else:
        n0,n1=int(sys.argv[2]),min(int(sys.argv[3]),int(round((END+.32)*FPS)));D='/home/claude/k/seg/';os.makedirs(D,exist_ok=True)
        CH=125
        for c in range(n0,n1,CH):
            e=min(c+CH,n1);a,b=D+f'v_{c:05d}.mp4',D+f'h_{c:05d}.mp4'
            if os.path.exists(a) and os.path.exists(b):continue
            q=time.time();p1,p2=enc(D+f't{c}v.mp4',1080,1920),enc(D+f't{c}h.mp4',1920,1080)
            for k in range(c,e):
                f=np.ascontiguousarray(A.frame(k/FPS));p1.stdin.write(np.ascontiguousarray(f[:,420:1500]).tobytes());p2.stdin.write(f[420:1500].tobytes())
            for p in(p1,p2):p.stdin.close();assert p.wait()==0
            os.replace(D+f't{c}v.mp4',a);os.replace(D+f't{c}h.mp4',b);print(c,e,'%.2f s/f'%((time.time()-q)/(e-c)),flush=True)

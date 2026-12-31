# People of Kuakata, second build: the two playable people and ten kinds of visitors, all from one pipeline.
# 19 rigid groups (hands and curling fingers included), clean hems, painted faces, hands-on-the-bars cycling by inverse kinematics.
import sys,json,base64,math,numpy as np;sys.path[:0]=['/home/claude/k/src','/home/claude/kk']
import humans as H,fast_simplification as fs,cv2,scipy.sparse as sp,cairocffi as C
from scipy.spatial import cKDTree
from people import slice_,subdiv
from PIL import Image
r=math.radians;B=H.B;F=H.F;NG=43;N3=np.array
GR=['root','upper','head','uaL','laL','uaR','laR','ulL','llL','ftL','ulR','llR','ftR',*[g+S for S in 'LR' for g in ['hn','th','tj']+[f'f{i}{q}' for i in(2,3,4,5) for q in 'ABC']]];gid={}
for b in H.order:
    par=B[b]['parent'];g=gid[par] if par else 0;n,s=b[:-2],b[-1]
    if b=='spine03':g=1
    if b=='head':g=2
    if b.endswith(('.L','.R')):
        m={'upperarm01':'ua','lowerarm01':'la','upperleg01':'ul','lowerleg01':'ll','foot':'ft','wrist':'hn'}.get(n)
        if m:g=GR.index(m+s)
        elif n[:6]=='finger':g=GR.index((('th' if n[-1]=='1' else 'tj') if n[6]=='1' else 'f'+n[6]+'ABC'[int(n[-1])-1])+s)
    gid[b]=g
WG=np.zeros((len(H.V0),NG),'f4')
for b in H.order:WG[:,gid[b]]+=H.WM[:,H.bi[b]]
nm=lambda a:a/max(np.linalg.norm(a),1e-9)
def axis(a,t):a=nm(a);K=N3([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
E_=H.euler;rot=H.rot
class Body:   # joints of one person, and a soft natural curl put into the fingers
    def __init__(s,v,h):
        s.v=v;sk=H.skel(v);j=lambda n:sk[n][0];s.hand={}
        for S in 'LR':
            wr=j('wrist.'+S);k=[j(f'finger{i}-1.{S}') for i in(2,3,4,5)];d=nm(np.mean(k,0)-wr);w=k[3]-k[0];w=nm(w-d*(w@d));n=np.cross(d,w);th=sk[f'finger1-3.{S}'][1]-wr;n=n if th@n>0 else -n   # n: out of the palm
            ax=np.cross(n,d);sg=1. if np.cross(ax,d)@n>0 else -1.
            for f,cu in((2,(.10,.30,.22)),(3,(.16,.36,.26)),(4,(.22,.42,.30)),(5,(.28,.46,.32)),(1,(.05,.12,.12))):
                R=np.eye(3);p0=None
                for q in(1,2,3):
                    b=f'finger{f}-{q}.{S}';o=j(b);p1=o if p0 is None else p0+Rp@(o-op);R=R@axis(ax,sg*cu[q-1]);W=H.WM[:,H.bi[b]][:,None];ix=np.nonzero(W[:,0]>1e-4)[0]
                    if q==1:acc=np.zeros_like(v) if f==2 and S=='L' else acc
                    acc[ix]+=W[ix]*((v[ix]-o)@R.T+p1-v[ix]);p0,op,Rp=p1,o,R.copy();s.__dict__.setdefault('cj',{})[S,f,q]=p1
            s.hand[S]=dict(wr=wr,k=np.mean(k,0),d=d,w=w,n=n,ax=ax*sg,k2=np.mean([j(f'finger{i}-2.{S}') for i in(2,3,4,5)],0),k3=np.mean([j(f'finger{i}-3.{S}') for i in(2,3,4,5)],0),t0=j('finger1-1.'+S),ki=k[0])
        s.v=v=v+acc;y=v[F['body']].reshape(-1,3)[:,1];s.sc=h/(y.max()-y.min());s.low=y.min();s.sk=sk;s.legs=(np.linalg.norm(sk['lowerleg01.L'][0]-sk['upperleg01.L'][0])+np.linalg.norm(sk['foot.L'][0]-sk['lowerleg01.L'][0]))*s.sc;fz=v[F['body']].reshape(-1,3);fz=fz[(fz[:,1]<s.low+.45)&(fz[:,0]>0)][:,2]-sk['foot.L'][0][2];s.foot=((sk['foot.L'][0][1]-s.low)*s.sc+.006,fz.max()*s.sc*.86,-fz.min()*s.sc*.8)
        s.J={g:j(n) for g,n in dict(root='root',upper='spine03',head='head').items()}
        for S in 'LR':
            for g,n in dict(ua='upperarm01',la='lowerarm01',ul='upperleg01',ll='lowerleg01',ft='foot',hn='wrist').items():s.J[g+S]=j(n+'.'+S)
            s.J['th'+S]=s.cj[S,1,1];s.J['tj'+S]=s.cj[S,1,3];h_=s.hand[S];s.J.update({f'f{i}{c}'+S:s.cj[S,i,q] for i in(2,3,4,5) for q,c in((1,'A'),(2,'B'),(3,'C'))});h_['fx']={i:(lambda e:nm(e)*np.sign(e@h_['ax']))(np.cross(h_['n'],s.cj[S,i,2]-s.cj[S,i,1])) for i in(2,3,4,5)}
    def pose(s,p):
        J=s.J;R={};X={}
        def at(g,par,Rg=None):X[g]=X[par]+R[par]@(J[g]-J[par]);R[g]=R[par] if Rg is None else Rg
        R['root']=E_(p.get('rx',0),p.get('ry',0),p.get('rz',0));X['root']=J['root']+N3([p.get('dx',0),p.get('dy',0),p.get('dz',0)])
        at('upper','root',R['root']@E_(p.get('sx',0),p.get('sy',0),p.get('sz',0)));at('head','upper',R['upper']@E_(p.get('hx',0),p.get('hy',0),p.get('hz',0)))
        for S,sg in(('L',1),('R',-1)):
            for a,b,c,par in(('ua','la','hn','upper'),('ul','ll','ft','root')):
                for g,e in((a,b),(b,c)):
                    d=p.get(g+S);pa=par if g==a else a+S
                    if d is None:at(g+S,pa);continue
                    d=H.dirv(d[0],d[1],sg) if len(d)==2 else d;base=R[pa] if g==b and len(p.get(a+S,()))==3 else np.eye(3) if g==a else R[pa]
                    at(g+S,pa,rot(base@(J[e+S]-J[g+S]),N3(d))@base)
            at('ft'+S,'ll'+S,E_(p.get('ft'+S,0),p.get('ry',0)*.4+sg*.10,0));at('hn'+S,'la'+S,p.get('hn'+S) if p.get('hn'+S) is not None else R['la'+S]);h=s.hand[S];g=p.get('gr'+S,0.)
            if p.get('tw'+S):R['la'+S]=axis(X['hn'+S]-X['la'+S],p['tw'+S])@R['la'+S]   # the forearm takes its share of the turn of the wrist
            G_=p.get('grip'+S)
            for i in(2,3,4,5):
                for c,par,an_ in zip('ABC',('hn',f'f{i}A',f'f{i}B'),(g*.95,g*1.05,0.) if G_ is None else G_['f'][i]):at(f'f{i}{c}'+S,par+S,R[par+S]@axis(h['fx'][i],an_))
            at('th'+S,'hn'+S,R['hn'+S] if G_ is None else R['hn'+S]@frame(h)@G_['t']@frame(h).T);at('tj'+S,'th'+S,R['th'+S] if G_ is None else R['th'+S]@frame(h)@G_['j']@frame(h).T)
        o=np.zeros((NG,3,4))
        for i,g in enumerate(GR):o[i,:,:3]=R[g];o[i,:,3]=(X[g]-R[g]@J[g])*s.sc
        s.X=X;s.R=R;return o
def skin(o,P,W):
    q=np.zeros_like(P)
    for g in range(NG):
        ix=np.nonzero(W[:,g]>1e-3)[0]
        if len(ix):q[ix]+=W[ix,g,None]*(P[ix]@o[g,:,:3].T+o[g,:,3])
    return q
def ik(a,t,l1,l2,hint):   # the middle joint of a two-part limb
    d=t-a;L=min(np.linalg.norm(d),(l1+l2)*.999);d=nm(d);x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(l1*l1-x*x,0));u=nm(hint-d*(hint@d));return a+d*x+u*h
# ------------------------------------------------ the bicycle everything is fitted to (metres; front = +z)
BB=N3([0,.285,-.05]);CR=.165;GRIP=N3([.272,1.045,.225]);GAX=nm(N3([.72,-.09,-.69]));PIV=N3([0,0,.40]);SEATZ=-.255
def ride(b,k,st=0.,seat=.88,stop=0):
    s=b.sc;a=2*math.pi*k;q={'rx':.17,'sx':.15-.06*stop,'hx':-.27,'sy':.035*math.sin(a),'rz':.022*math.sin(a),'dx':.10*math.sin(a),'hy':-.10*st}
    # sit: the seat bones on the saddle
    b.pose(q);hips=(b.X['ulL']+b.X['ulR'])/2*s;t=N3([0,seat+.085,SEATZ+.045]);d=(t-hips)/s;q['dy'],q['dz']=float(d[1]),float(d[2]);b.pose(q)
    Rs=E_(0,st,0)
    for S,sg in(('L',1),('R',-1)):
        # foot: ball on the pedal, heel dropping a little at the bottom
        th=a+(math.pi if S=='L' else 0);pd=BB+N3([sg*.128,CR*math.cos(th),CR*math.sin(th)]);fp=.10+.20*math.sin(th-.5);an=pd+E_(fp,0,0)@N3([0,.100,-.105])
        if stop and S=='L':fp=0.;an=N3([.335,b.foot[0]+.050,-.03])
        hp=b.X['ul'+S]*s;l1=np.linalg.norm(b.J['ll'+S]-b.J['ul'+S])*s;l2=np.linalg.norm(b.J['ft'+S]-b.J['ll'+S])*s
        kn=ik(hp,an,l1,l2,N3([sg*.10,.25,1.]));q['ul'+S]=kn-hp;q['ll'+S]=an-kn;q['ft'+S]=fp
        # hand: palm over the grip, fingers closed round it
        g=PIV+Rs@(GRIP*(sg,1,1)-PIV);ax=Rs@(GAX*(sg,1,1));hold(b,q,S,g,ax,Rs@N3([-sg*.1,-.86,.5]),.0185,N3([sg*.75,-.8,-.35]))
    return b.pose(q)
GR_H=['hn','th','tj']+[f'f{i}{q}' for i in(2,3,4,5) for q in 'ABC']
def frame(h):return np.stack([h['d'],h['w'],h['n']],1)
def grip(b,rho):
    """Close a hand round a bar: palm, three finger joints and thumb are fitted until the skin lies on the bar and nothing sinks into it.
    Answer in the hand's own directions (d to the fingers, w to the little finger, n out of the palm), so both hands use it."""
    from scipy.optimize import minimize
    c=b.__dict__.setdefault('_grip',{})
    if rho in c:return c[rho]
    h=b.hand['L'];s=b.sc;Bf=frame(h);dt=np.linalg.det(Bf);ix=np.unique(F['body']);WA=WG[ix];L=lambda q:(q-h['wr'])@Bf*s;VA=L(b.v[ix]);jn={g:L(b.J[g+'L']) for g in GR_H};kd=L(h['k'])[0];ky=L(h['k'])[1]
    def sub(gs):W=WA[:,[GR.index(g+'L') for g in gs]];ok=(W.sum(1)>.6)&(W[:,1:].sum(1)>.25 if len(gs)>1 else True);W=W[ok];return VA[ok],W/W.sum(1,keepdims=True)
    def move(V,W,gs,Rs):   # a chain of joints
        Q=W[:,0,None]*V;R=np.eye(3);X=None
        for k,(g,r_) in enumerate(zip(gs[1:],Rs)):
            o=jn[g];X=o if X is None else X+R@(o-jn[gs[k]]);R=R@r_;Q=Q+W[:,k+1,None]*((V-o)@R.T+X)
        return Q
    pv,pw=sub(['hn']);sink=lambda d,m=.0010:(np.maximum(-d-m,0)**2).sum()*3e3;best=None
    for x0 in(.72,.80,.88,.95):
        for tau in(-.50,-.36,-.22,-.08):
            t=N3([math.sin(tau),math.cos(tau),0]);c0=N3([kd*x0,ky,0])
            def bar(Q,c0,t=t):q=Q-c0;r_=q-np.outer(q@t,t);return np.linalg.norm(r_,axis=1)-rho,r_,q@t
            pf=pv[pv[:,0]>kd*.45]
            for z in np.arange(.06,.0,-.0005):   # press the bar into the palm until the flesh meets it
                if (bar(pf,c0+(0,0,z))[0]<-.0015).sum()>3:break
            c1=c0+(0,0,z);tot=0;f={}
            for i in(2,3,4,5):
                gs=['hn',f'f{i}A',f'f{i}B',f'f{i}C'];V,W=sub(gs);a_=Bf.T@h['fx'][i]*dt;dom=W.argmax(1)
                def co(x):
                    d,r_,_=bar(move(V,W,gs,[axis(a_,q) for q in x]),c1);k=sink(d)
                    for m_,w_ in((1,.6),(2,1.),(3,1.)):q=np.sort(d[dom==m_])[:5];k+=w_*250*(np.maximum(q,0)**2).mean()*30
                    return k+.012*((x[0]-.95)**2+(x[1]-1.2)**2+(x[2]-.65)**2)+sum(5*max(0,q-hi)**2+5*max(0,lo-q)**2 for q,lo,hi in zip(x,(.25,1.1,.1),(1.45,1.75,1.2)))
                r_=min((minimize(co,N3(x_),method='Powell',options=dict(maxiter=8,xtol=1e-3,ftol=1e-5)) for x_ in((.9,1.1,.6),(.6,1.5,.7),(.92,1.75,.12))),key=lambda q:q.fun);f[i]=tuple(r_.x);tot+=r_.fun
            tot+=.8*(tau+.42)**2+.3*(x0-.85)**2
            if best is None or tot<best[0]:best=(tot,c1,tau,f,x0)
    tot,c1,tau,f,x0=best;t=N3([math.sin(tau),math.cos(tau),0]);V,W=sub(['hn','th','tj']);dom=W.argmax(1);tip=V[:,0]>np.quantile(V[dom==2][:,0],.55);tip&=dom==2;ta=nm(np.cross(nm(jn['tj']-jn['th']),N3([0,0,1.])));y2=jn['f2A'][1]
    def rv(x):q=np.linalg.norm(x);return axis(N3(x),q) if q>1e-9 else np.eye(3)
    def bar(Q):q=Q-c1;r_=q-np.outer(q@t,t);return np.linalg.norm(r_,axis=1)-rho,r_,q@t
    def ct(x):
        Q=move(V,W,['hn','th','tj'],[rv(x[:3]),rv(x[3:6])]);d,r_,al=bar(Q);d=d-.0025*(dom>0);k=sink(d,0.);q=np.sort(d[tip])[:8];k+=2*250*(np.maximum(q,0)**2).mean()*30;a=nm(r_[tip].mean(0))
        return k+.30*((a-nm(N3([-.25,0,1.])))**2).sum()+300*(al[tip].mean()+ky-y2+.014)**2+.03*(x[:3]**2).sum()+.05*((x[3:6]-ta*(x[3:6]@ta))**2).sum()+.02*(x[3:6]@ta)**2+2*max(0,np.linalg.norm(x[3:6])-.9)**2
    r_=min((minimize(ct,N3(x_+(0,0,0)),method='Powell',options=dict(maxiter=14,xtol=1e-3,ftol=1e-6)) for x_ in((0,0,0),(.4,0,.2),(-.4,0,-.2),(.3,.5,0),(-.3,-.5,0),(0,.4,.5),(0,-.4,-.5))),key=lambda q:q.fun);x=r_.x;d=bar(move(V,W,['hn','th','tj'],[rv(x[:3]),rv(x[3:6])]))[0]
    print('grip r=%.3f fingers %.3f thumb %.3f at %.2f tilt %.2f'%(rho,tot,r_.fun,x0,tau),{i:np.round(q,2).tolist() for i,q in f.items()},'thumb sink %.1f gap %.1f mm'%(-d.min()*1000,np.sort(d[tip])[:6].mean()*1000),flush=True)
    c[rho]=dict(o=c1,tau=tau,f=f,t=rv(x[:3]),j=rv(x[3:6]));return c[rho]
def hold(b,q,S,g,t,p,rho,hint):   # turn the palm round the bar to where the wrist is straightest
    t=nm(t);p=nm(p-t*(p@t));B_=None
    for w in np.radians(np.arange(-66,67,6)):
        q2=dict(q);r_,a=hold1(b,q2,S,g,t,axis(t,w)@p,rho,hint);k=(max(0,a-18)/30)**2+(w/1.0)**2*.55+30*max(0,r_-.95)
        if B_ is None or k<B_[0]:B_=(k,w)
    return (*hold1(b,q,S,g,t,axis(t,B_[1])@p,rho,hint),math.degrees(B_[1]))
def hold1(b,q,S,g,t,p,rho,hint):
    """One hand on a bar at g: t runs along the bar towards the little finger, p is the way the palm faces."""
    s=b.sc;h=b.hand[S];G=grip(b,rho);t=nm(t);p=nm(p-t*(p@t));Bf=frame(h);d=np.cross(t,p)*np.linalg.det(Bf);D=np.stack([d,t,p],1);c_,s_=math.cos(G['tau']),math.sin(G['tau']);Z=N3([[c_,-s_,0],[s_,c_,0],[0,0,1]])   # bar in the hand: (sin,cos,0) -> t
    R=D@Z@Bf.T;assert abs(np.linalg.det(R)-1)<1e-6;q['hn'+S]=R;q['grip'+S]=G;wr=g-R@Bf@G['o'];sh=b.X['ua'+S]*s;l1=np.linalg.norm(b.J['la'+S]-b.J['ua'+S])*s;l2=np.linalg.norm(b.J['hn'+S]-b.J['la'+S])*s;el=ik(sh,wr,l1,l2,hint);q['ua'+S]=el-sh;q['la'+S]=wr-el
    q.pop('tw'+S,None);b.pose(q);a=nm(wr-el);M_=R@b.R['la'+S].T;u=nm(np.cross(a,(0,1,.1)));z=M_@u;z=nm(z-a*(z@a));q['tw'+S]=.55*math.atan2(np.cross(u,z)@a,u@z);b.pose(q)
    return np.linalg.norm(wr-sh)/(l1+l2),math.degrees(math.acos(np.clip(a@(R@h['d']),-1,1)))
BAR=dict(seat=N3([0,.86,-.27]),c=N3([0,1.16,.13]),half=.25,rho=.020)   # the handlebar of the easy bike
def drivecar(b,st=0.,bar=0):   # behind the wheel of the jeep: hips on the seat, hands on the rim, feet to the pedals
    import jeep as JP
    s=b.sc;seat=BAR['seat'] if bar else N3([JP.SEATX,JP.SEATY+.06,JP.SEATZ]);x0=seat[0];q={'rx':-.06,'sx':.13 if not bar else .16,'hx':-.02,'hy':-.22*st,'sz':.04*st};b.pose(q);hips=(b.X['ulL']+b.X['ulR'])/2*s;d=(seat-hips)/s;q['dx'],q['dy'],q['dz']=map(float,d);b.pose(q)
    n=nm(JP.SWN);u=N3([1.,0,0]);v=nm(np.cross(n,u));v=v if v[1]>0 else -v;info=[]
    for S,sg in(('L',1),('R',-1)):
        an=N3([x0+sg*(.13 if not bar else .17),.64,.27 if S=='L' else .31]);hp=b.X['ul'+S]*s;l1=np.linalg.norm(b.J['ll'+S]-b.J['ul'+S])*s;l2=np.linalg.norm(b.J['ft'+S]-b.J['ll'+S])*s;kn=ik(hp,an,l1,l2,N3([sg*(.06 if not bar else .3),1.,.35]));q['ul'+S]=kn-hp;q['ll'+S]=an-kn;q['ft'+S]=-.22
    b.pose(q)
    for S,sg in(('L',1),('R',-1)):
        if bar:a=-st*BARA;ax=N3([sg*math.cos(a),-.12,-sg*math.sin(a)-.10]);g=BAR['c']+N3([sg*BAR['half']*math.cos(a),0,-sg*BAR['half']*math.sin(a)]);info.append(hold(b,q,S,g,ax,N3([0,-.80,.60]),BAR['rho'],N3([sg*.55,-.9,-.2])))
        else:
            a=(math.radians(17) if sg>0 else math.radians(163))+st*JP.SWA;ra=math.cos(a)*u+math.sin(a)*v;tan=nm((-math.sin(a)*u+math.cos(a)*v)*(-sg));info.append(hold(b,q,S,JP.SW+JP.SWR*ra,tan,-ra*.80-n*.60,JP.SWT,N3([sg*.80,-.75,-.25])))
    if abs(st) in(0.,1.):print('drive bar' if bar else 'drive',st,'reach, wrist',[(round(float(x_),2),round(y_),round(w_)) for x_,y_,w_ in info],flush=True)
    return b.pose(q)
BARA=.30
# ------------------------------------------------ how they move
def stride(b,run=0):return (2.45 if run else 1.40)*b.legs/.84
def gait(b,k,run=0,fem=0):
    """Feet lead: each one lands on the heel, stays put while the body passes over it, rolls off the toes and swings through.
    The knees and hips follow by inverse kinematics, so nothing slides and the body rises and falls only a little."""
    s=b.sc;ST=stride(b,run);a=2*math.pi*k;co,si=math.cos(a),math.sin(a);duty=.36 if run else .62;c2=math.cos(2*(a-2*math.pi*duty/2))
    q={'ry':-(.09+.02*fem)*co,'sy':(.19+.05*run)*co,'hy':-.09*co,'rz':(.030+.022*fem)*si*(1-.4*run),'sz':-(.035+.022*fem)*si*(1-.4*run),'rx':.02+.05*run,'sx':.02+.10*run,'hx':-.03-.10*run}
    b.pose(q);hips=(b.X['ulL']+b.X['ulR'])/2*s;L=b.legs;ah,bl,hl=b.foot   # ankle height, ankle to ball, ankle to heel
    H_=(b.low*s*0+L*(.945 if not run else .905))+ah+(.016 if not run else -.026)*c2;t=N3([(.018 if not run else .008)*si,H_,0]);d=(t-hips)/s;q['dx'],q['dy'],q['dz']=map(float,d);b.pose(q);front=.36*ST*duty/.62*(1. if not run else .80)+(.02 if not run else .0)
    def ankle(z,th):   # where the ankle is when the foot, flat at z, is tipped by th (toe down +)
        if th>0:return N3([0,0,z+bl])+E_(th,0,0)@N3([0,ah,-bl])
        return N3([0,0,z-hl])+E_(th,0,0)@N3([0,ah,hl])
    pit=(lambda u:np.interp(u,[0,.10,.36,.50,.62],[-.28,0,0,.20,.66])) if not run else (lambda u:np.interp(u,[0,.06,.17,.27,.36],[-.08,0,0,.24,.66]))
    for S,sg,ph in(('L',1,0.),('R',-1,.5)):
        u=(k+ph)%1.
        if u<duty:th=float(pit(u));an=ankle(front-ST*u,th)
        else:
            w=(u-duty)/(1-duty);e=.012;D=1-duty;p0,p1=ankle(front-ST*duty,float(pit(duty))),ankle(front,float(pit(0)));v0=(p0-ankle(front-ST*(duty-e),float(pit(duty-e))))/e*D;v1=(ankle(front-ST*e,float(pit(e)))-p1)/e*D;h=(2*w**3-3*w**2+1,w**3-2*w**2+w,-2*w**3+3*w**2,w**3-w**2);an=h[0]*p0+h[1]*v0+h[2]*p1+h[3]*v1
            an[1]=max(an[1],ah)+(.030 if not run else .17)*math.sin(math.pi*w)**2*(1 if not run else (1.15-w*.5));th=float(np.interp(w,[0,.18,.55,.85,1],[pit(duty),pit(duty)*.95,.12 if not run else .45,-.22 if not run else 0,pit(0)]))
        hp=b.X['ul'+S]*s;an=an+N3([sg*(.058-.022*fem)*(1-.45*run)+float(q['dx'])*s*.15,0,0]);l1=np.linalg.norm(b.J['ll'+S]-b.J['ul'+S])*s;l2=np.linalg.norm(b.J['ft'+S]-b.J['ll'+S])*s;kn=ik(hp,an,l1,l2,N3([sg*.05,.15,1.]));q['ul'+S]=kn-hp;q['ll'+S]=an-kn;q['ft'+S]=th
        sw=-math.cos(a+2*math.pi*ph);ar=r(17 if not run else 34)*sw+r(-2 if not run else -4)   # the arm goes with the other leg
        q['ua'+S]=(ar,.11+.03*fem);q['la'+S]=(ar+r(14 if not run else 84)+r(9)*max(0,sw),.04 if not run else -.14);q['gr'+S]=.12 if not run else .75
    return b.pose(q)
def idle(k,fem=0,lean=1):
    a=2*np.pi*k;w=lean*(.5+.12*np.sin(a));return {'dy':-.05+.012*np.sin(a),'dx':.16*w,'rz':.045*w,'sz':-.05*w,'sx':.012*np.sin(a),'sy':.03*np.sin(a),'hy':.16*np.sin(a),'hx':.03+.02*np.cos(a),'uaL':(r(-2)+.01*np.sin(a),.15+.02*fem),'laL':(r(13)+.02*np.sin(a),.05),'uaR':(r(-5),.13+.02*fem),'laR':(r(9)+.02*np.cos(a),.05),'ulL':(r(3),-.02-.03*fem),'llL':(r(-1),-.03-.02*fem),'ulR':(r(6),.13-.02*fem),'llR':(r(-9),.10-.02*fem),'grL':.08,'grR':.12}
def wave(k):
    a=2*np.pi*k;p=idle(0);p.update(uaR=(r(70),.75),laR=(r(168),.18+.38*np.sin(a*2)),hy=-.1,sx=-.03,grR=-.15);return p
def cheer(k):
    a=2*np.pi*k;p=idle(0);u=.12*np.sin(a*2);p.update(uaR=(r(118),.5+u),laR=(r(165),.18-u),uaL=(r(112),.55-u),laL=(r(160),.2+u),hx=-.15,dy=-.03+.05*abs(np.sin(a*2)),grR=-.1,grL=-.1);return p
def talk(k,fem=0):
    a=2*np.pi*k;p=idle(k,fem);p.update(uaR=(r(16)+.10*np.sin(a),.20+.05*np.cos(a)),laR=(r(78)+.30*np.sin(a*2),-.10+.22*np.sin(a)),uaL=(r(9)+.05*np.cos(a),.17),laL=(r(52)+.18*np.sin(a+1),-.12+.10*np.cos(a)),hy=.12*np.sin(a),hx=.05*np.sin(a*2),grR=.15+.12*np.sin(a*2),grL=.25);return p
def phone(k,fem=0):
    a=2*np.pi*k;p=idle(k,fem);p.update(uaR=(r(24),.10),laR=(r(112)+.02*np.sin(a),-.30),uaL=(r(12),.12),laL=(r(70),-.55),hx=.36+.02*np.sin(a),hy=-.06,grR=.55,grL=.35);return p
def jump(k):
    u=math.sin(k*math.pi);return {'dy':0,'sx':.10*u,'uaL':(r(20)*u,.2+.7*u),'laL':(r(40)*u,.2+.6*u),'uaR':(r(20)*u,.2+.7*u),'laR':(r(40)*u,.2+.6*u),'ulL':(r(38)*u,.06),'llL':(r(-34)*u,.04),'ulR':(r(12)*u,.06),'llR':(r(-58)*u,.04),'ftL':.4*u,'ftR':.5*u}
def sit(k,fem=0):
    a=2*np.pi*k;return {'dy':-3.9,'sx':.03+.01*np.sin(a),'hy':.25*np.sin(a),'hx':.05,'uaL':(r(20),.12),'laL':(r(70),-.10),'uaR':(r(22),.14),'laR':(r(72),-.16),'ulL':(r(86),.07-.05*fem),'llL':(r(6),.03),'ulR':(r(86),.09-.05*fem),'llR':(r(-4),.03),'grL':.1,'grR':.1}
def lie(k,fem=0):return dict(H.POSES['lie'])
def drive(k,fem=0):p=dict(H.POSES['drive']);p.update(grL=1.,grR=1.);return p
# ------------------------------------------------ dressing and painting
SKIN={'sari':(.905,.700,.575),'man':(.71,.50,.365),'woman':(.80,.60,.465),'arif':(.635,.468,.385)};BASE=(.74,.535,.40)
OUTV=[];OUTI=[];META={};PAL=[];TILE={};vo=io=0
def packp(P,s,nrm,W,rgb,slot,mat,ao=1.):
    n=len(P);v=np.zeros((n,24),'u1');v[:,0:6]=np.ascontiguousarray(np.round(P/s*32767),'<i2').view('u1').reshape(n,6);v[:,6]=mat;v[:,7]=np.round(255*np.asarray(ao));v[:,8:11]=np.round(np.clip(nrm,-1,1)*127).astype('i1').view('u1');v[:,11]=slot;v[:,12:15]=np.clip(rgb/1.4,0,1)*255
    ix=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,ix,1);w/=w.sum(1,keepdims=True);q=np.round(w*255).astype(int);q[:,0]+=255-q.sum(1);v[:,16:20]=ix;v[:,20:24]=q;return v
def push(name,L,**k):
    global vo,io;l=[]
    for v,f,s in L:l.append([vo,len(v),io,f.size,round(s,5)]);OUTV.append(v);OUTI.append(f.reshape(-1).astype('u2'));vo+=len(v);io+=f.size
    META[name]=dict(l=l,**k)
def akh_fit(v):   # the differences found by matching three photographs (akhfit.py)
    import pickle,os
    from scipy.interpolate import RBFInterpolator
    fn='/home/claude/kk/akh_fit.pkl'
    if not os.path.exists(fn):return v
    y=v[F['body']].reshape(-1,3)[:,1];sc=1.60/(y.max()-y.min());v=v*sc;bi=np.unique(F['body'])
    for X,d in pickle.load(open(fn,'rb')):
        q=v[bi];cy,cz=X[:,1].min(),X[:,2].min();top=X[:,1].max();an=q[((q[:,2]<cz-.035)&(q[:,1]>cy-.10))|((q[:,1]<cy-.045)&(q[:,1]>cy-.12)&(np.abs(q[:,0])<.1))|((q[:,1]>top+.05))];an=an[::max(1,len(an)//220)]
        f=RBFInterpolator(np.r_[X,an],np.r_[d,an*0],kernel='linear',smoothing=.0006,neighbors=160);hd=(v[:,1]>cy-.10)&(np.abs(v[:,0])<.13);w=v.copy();w[hd]+=f(v[hd])
        for e in('helper-l-eye','helper-r-eye'):ix=np.unique(F[e]);w[ix]=v[ix]+(w[ix]-v[ix]).mean(0)
        v=w
    return v/sc
KX=[1.]*8;DY=[0]*9;NW=0
def akh_shape(v,tg):   # Akhinur's own face: broad and full, short soft nose, wide closed mouth, heavy upper lids, low forehead
    v=v+tg('head/head-round',.45)+tg('head/head-fat-incr',.20)+tg('nose/nose-point-width-incr',.85)+tg('nose/nose-volume-incr',.45)+tg('nose/nose-nostrils-width-incr',.35)+tg('chin/chin-width-incr',.35)+tg('mouth/mouth-upperlip-volume-incr',.3)
    for S in 'lr':v=v+tg(f'eyes/{S}-eye-height2-decr',.24)+tg(f'eyes/{S}-eye-height1-decr',.24)+tg(f'eyes/{S}-eye-height3-decr',.24)+tg(f'eyes/{S}-eye-corner1-up',.20)+tg(f'cheek/{S}-cheek-volume-incr',.35)
    e=v[F['helper-l-eye']].reshape(-1,3);e=(e.min(0)+e.max(0))/2;I=2*e[0];x=v[:,0]/I;y=(v[:,1]-e[1])/I;f=np.clip((v[:,2]-(e[2]-1.1))/.8,0,1);f=f*f*(3-2*f);hd=(y>-2)&(np.abs(x)<2)
    dy=np.interp(y,[-2.,-1.68,-1.4,-1.13,-.74,-.35,.35,1.,2.2],[0,-.02,.0,.05,.045,-.015,0,-.05,-.20])*np.where(y<.35,f,1.)
    g=lambda c,w:np.exp(-((y-c)/w)**2);k=1+f*(.20*g(-.64,.22)*np.clip(1-np.abs(x)/.6,0,1)+.17*g(-1.13,.22)*np.clip(1-(x/.9)**2,0,1)+.085*g(-1.25,.38))
    v=v.copy();v[hd,0]*=k[hd];v[hd,1]+=dy[hd]*I
    Fb=F['body'].reshape(-1,F['body'].shape[-1]);ab=np.concatenate([Fb[:,[i,(i+1)%Fb.shape[1]]] for i in range(Fb.shape[1])]);n=len(v);M_=sp.coo_matrix((np.ones(len(ab)*2),(np.r_[ab[:,0],ab[:,1]],np.r_[ab[:,1],ab[:,0]])),shape=(n,n)).tocsr();M_.data[:]=1;dg=np.maximum(np.asarray(M_.sum(1)).ravel(),1)   # round the corner of the jaw
    m=(np.clip((np.abs(x)-.62)/.25,0,1)*np.clip((y+1.75)/.3,0,1)*np.clip((-.48-y)/.25,0,1)*np.clip((v[:,2]-(e[2]-1.9*I))/.3,0,1)*(np.abs(x)<1.6))[:,None]
    for _ in range(14):
        for l in(.55,-.50):v=v+l*m*(np.asarray(M_@v)/dg[:,None]-v)
    w0=v[:,0].copy()
    for _ in range(22):v=v+.5*m*(np.asarray(M_@v)/dg[:,None]-v)
    v[:,0]+=m[:,0]*np.sign(v[:,0])*.0*I*np.exp(-((y+.98)/.42)**2)
    x=v[:,0]/I;y=(v[:,1]-e[1])/I;f=np.clip((v[:,2]-(e[2]-1.5*I))/(.9*I),0,1);f=f*f*(3-2*f);f2=np.clip((v[:,2]-(e[2]-2.7*I))/(1.2*I),0,1);f2=f2*f2*(3-2*f2);hd=(y>-2.6)&(np.abs(x)<2)
    kx=np.interp(y,[-2.3,-1.75,-1.45,-1.0,-.5,0,.6,1.2],KX);nz_=np.exp(-((y+.66)/.17)**2)*np.clip(1-(np.abs(x)/.52)**4,0,1)
    dy=np.interp(y,[-2.6,-2.1,-1.70,-1.35,-1.0,-.70,-.52,-.25,.4],DY)
    v0_=v
    v[hd,0]*=(1+f2*(kx-1)*np.clip((np.abs(x)-.0)/.5,0,1)+f*NW*nz_)[hd];v[hd,1]+=(f*dy*I)[hd];return akh_fit(v)
def arif_shape(v,tg):   # Arif Apon's own face, measured on his four photographs (unit: the distance between his eyes)
    v=v+tg('head/head-round',.35)+tg('head/head-fat-incr',.10)+tg('nose/nose-point-width-incr',.55)+tg('nose/nose-nostrils-width-incr',.55)+tg('nose/nose-volume-incr',.35)+tg('mouth/mouth-lowerlip-volume-incr',.35)+tg('torso/torso-scale-horiz-decr',.35)+tg('measure/measure-upperarm-circ-decr',.8)+sum(tg(f'armslegs/{S}-upperarm-shoulder-muscle-decr',.9)+tg(f'armslegs/{S}-upperarm-muscle-decr',.6)+tg(f'armslegs/{S}-upperarm-scale-horiz-decr',.5)+tg(f'armslegs/{S}-upperarm-scale-depth-decr',.5) for S in 'lr')+tg('torso/torso-muscle-dorsi-decr',.5)
    for S in 'lr':v=v+tg(f'eyes/{S}-eye-height2-decr',.30)+tg(f'ears/{S}-ear-scale-vert-incr',.45)+tg(f'ears/{S}-ear-wing-incr',.25)
    v=v.copy();e=v[F['helper-l-eye']].reshape(-1,3);e=(e.min(0)+e.max(0))/2;I=2*e[0];x=v[:,0]/I;y=(v[:,1]-e[1])/I;s=(e[2]-v[:,2])/I;hd=(y>-3.0)&(np.abs(x)<2.2);ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1));ax=np.abs(x)
    ny=np.interp(y,[-3.0,-2.45,-2.02,-1.6,-1.19,-.84,-.68,-.1,0,.4,2.2],[-3.0,-2.27,-1.76,-1.37,-1.0,-.70,-.53,-.1,0,.4,2.2]);bk=ss(1.35,2.2,s);ny=ny+(y-ny)*bk*.55   # the back of the head and the nape keep their height
    k=np.interp(ny,[-1.76,-1.55,-1.37,-1.19,-1.0,-.75,-.4,0,.4,.8,1.2,2.0],[.66,.72,.77,.82,.86,.85,.84,.84,.86,.91,.94,1.]);nk=np.interp(ny,[-3.0,-2.5,-1.8,-1.2],[1.,.92,.88,.90]);nw=ss(.5,1.3,s)*ss(-1.35,-1.75,ny);k=k+(nk-k)*nw
    W=np.interp(ny,[-1.7,-1.0,0,1.2,2.],[.7,1.1,1.32,1.05,.6]);inn=np.where(ax<W,ax-(1-k)*W*ss(.42,1.,ax/W),ax-(1-k)*W);low=ss(-1.05,-1.35,ny);nx=(inn*(1-low)+ax*k*low)*np.sign(x)
    ns=s.copy();f=ss(1.1,.2,s);ns=ns+f*.12*ss(-.35,-.95,ny)*ss(-2.3,-1.7,ny);ns=np.where((s<-.42)&(ax<.45)&(ny>-.80)&(ny<.1),-.42+(s+.42)*.80,ns)
    v[hd,0]=nx[hd]*I;v[hd,1]=e[1]+ny[hd]*I;v[hd,2]=e[2]-ns[hd]*I
    sc=1+.055*ss(-2.6,-1.75,ny);o=N3([0,e[1]-2.3*I,e[2]-1.6*I]);v[hd]=o+(v[hd]-o)*sc[hd][:,None];v[hd,1]-=.24*I*ss(-2.9,-2.0,ny)[hd];return v
def arif_uv(p,ec,e):   # the photographs' own frame: x to his left, y up, s behind the front of the eye
    I=2*ec[0];return p[:,0]/I,(p[:,1]-ec[1])/I,(e[:,2].mean()-p[:,2])/I+.20
# kind: female, child, height, top, sleeve, bottom, hair, face
K=dict(
 man=(0,0,1.74,'shirt','roll','jeans','short',dict(beard=1,mous=1)),woman=(1,0,1.63,'kameez','3q','salwar','long',dict(teep=1,lip=(.66,.17,.20))),
 arif=(0,0,1.71,'shirt','full','jeans','short',dict(beard=0)),
 sari=(1,0,1.60,'suit','half','suit','tied',dict(lip=(.62,.30,.32),dot=1,brow=1.5,kohl=1,rosy=1)),
 saree=(1,0,1.57,'saree','short','','bun',dict(teep=1,lip=(.68,.20,.20))),salwar=(1,0,1.59,'kameez','3q','salwar','long',dict(lip=(.70,.30,.28))),abaya=(1,0,1.58,'abaya','full','','hijab',dict(lip=(.70,.36,.32))),
 shirt=(0,0,1.70,'shirt','roll','jeans','short',dict(mous=1,beard=.4)),tee=(0,0,1.73,'tee','tee','jeans','short',dict(beard=.25)),panjabi=(0,0,1.71,'panjabi','full','pajama','tupi',dict(beard=1.8,mous=.6)),
 lungi=(0,0,1.66,'tee','tee','lungi','short',dict(mous=1.2,beard=.5,old=1)),shorts=(0,0,1.72,'tee','tee','shorts','short',dict(beard=.3)),
 girl=(1,1,1.14,'frock','short','','bob',dict(lip=(.74,.40,.37))),boy=(0,1,1.20,'tee','tee','shorts','short',dict()))
def person(name):
    fem,kid,h,top_,slv,bot,hr,face=K[name];hero=name in('man','woman','sari','arif');g='female' if fem else 'male';v=H.shape(g,age='child' if kid else 'young')
    def tg(n,k):
        d=np.zeros_like(v)
        for l in open(H.D+'targets/'+n+'.target'):
            p=l.split()
            if len(p)==4 and p[0]!='#':d[int(p[0])]=[float(x) for x in p[1:]]
        return d*k
    if not kid:
        for q,k in(('minweight',(.75 if fem else .45) if name not in('saree','panjabi','sari') else 0),('averageweight',-(.75 if fem else .45) if name not in('saree','panjabi','sari') else 0)):v=v+k*H.target(f'universal-{g}-young-averagemuscle-{q}')
        v=v+tg('mouth/mouth-angles-up',.95 if name=='arif' else .55 if name!='sari' else .60)+tg('head/head-oval',{'abaya':.8,'salwar':.1,'sari':0}.get(name,.4) if fem else .25)
        if name=='sari':v=akh_shape(v,tg)
        if name=='arif':v=arif_shape(v,tg)
        if not fem and name!='arif':v=v+tg('head/head-square',{'tee':0,'panjabi':.6,'lungi':.1}.get(name,.3))+tg('nose/nose-scale-horiz-incr' if name in('lungi','panjabi') else 'nose/nose-scale-horiz-decr',.25)
    if name=='sari':   # loose, modest drape: every layer hangs over a smoothed chest instead of following it
        from scipy.ndimage import gaussian_filter
        sk0=H.skel(v);nk,wa,sx_,nz0=sk0['neck01'][0][1],(sk0['spine04'][0][1]+sk0['spine05'][0][1])/2,abs(sk0['upperarm01.L'][0][0]),sk0['neck01'][0][2];v=v.copy()
        for part in('body','helper-tights'):
            ix=np.unique(F[part]);q=v[ix];ix=ix[(q[:,2]>nz0-.25)&(np.abs(q[:,0])<sx_+.1)&(q[:,1]<nk+.3)&(q[:,1]>wa-1.6)];q=v[ix];gx,gy=np.meshgrid(np.linspace(-sx_-.1,sx_+.1,60),np.linspace(wa-1.6,nk+.3,90))
            t3=cKDTree(q[:,:2]);d_,j_=t3.query(np.stack([gx.ravel(),gy.ravel()],1),k=4);w_=1/(d_+.03);Z=((q[j_,2]*w_).sum(1)/w_.sum(1)).reshape(gx.shape);Z=gaussian_filter(Z,(13,10),mode='nearest')
            cx=np.clip(np.round((q[:,0]+sx_+.1)/(2*sx_+.2)*59).astype(int),0,59);cy=np.clip(np.round((q[:,1]-wa+1.6)/(nk+.3-wa+1.6)*89).astype(int),0,89);zs=Z[cy,cx]
            m=np.clip((nk-.55-q[:,1])/.7,0,1)*np.clip((q[:,1]-wa+1.5)/.8,0,1)*np.clip((sx_-np.abs(q[:,0]))/.35,0,1)*np.clip((q[:,2]-nz0+.1)/.4,0,1);v[ix,2]=q[:,2]+(zs-q[:,2])*m*.88
    b=Body(v,h);v=b.v;sk=b.sk;y=lambda n:sk[n][0][1];hip,knee,ank,neck,chin=y('upperleg01.L'),y('lowerleg01.L'),y('foot.L'),y('neck01'),y('head');waist=(y('spine04')+y('spine05'))/2
    elb,wri,sho=abs(sk['lowerarm01.L'][0][0]),abs(sk['wrist.L'][0][0]),abs(sk['upperarm01.L'][0][0]);bo,ti,sf=F['body'],F['helper-tights'],F['helper-skirt'];u_=(neck-hip)/5.8   # u_: how big the trunk is against a grown woman's
    n_b,n_t,n_s=(H.vn(v,q) for q in(bo,ti,sf));t_=lambda n:v[F[n]].reshape(-1,3);top=t_('body')[:,1].max();hz=sk['head'][0][2];e=t_('helper-l-eye');ec=(e.min(0)+e.max(0))/2;low=b.low;cenz=hz-.05;hk=(top-ec[1])/1.0827;nk0=sk['neck01'][0][2]
    my=t_('helper-upper-teeth')[:,1].min()-.008;P=[]
    zb=lambda y0:[t_('body')[(np.abs(t_('body')[:,1]-q)<.12)&(np.abs(t_('body')[:,0])<.6)][:,2].min() for q in y0]
    nz=lambda p,s,k:np.sin(p[:,0]*s+k)*np.sin(p[:,1]*s*1.3+k*2)*np.sin(p[:,2]*s*1.1+k*3)
    def add(f,off,nrm,slot,rgb,mat=20,fold=0,sub=0,wr=0,ao=1.,fn=None,cut=None,imp=1.):
        sub=sub if hero else 0
        if cut is not None:q=cut(v[f].reshape(-1,3)).reshape(-1,3);f=f[(q>0).any(1)]
        if not len(f):return
        u=np.unique(f);m=np.full(len(v),-1);m[u]=np.arange(len(u));vv=v[u].copy();n0=nrm[u];ff=m[f];W=WG[u]
        if callable(rgb):sub=max(sub,1)
        for _ in range(sub):a,c_,W0=vv,n0,W;vv,f2,W=subdiv(a,ff,W0);n0,_,_=subdiv(c_,ff,W0);ff=f2
        n0=n0/np.maximum(np.linalg.norm(n0,axis=1,keepdims=True),1e-9)
        if cut is not None:
            A,ff,W=slice_(np.concatenate([vv,n0],1),ff,W,cut(vv));vv,n0=A[:,:3],A[:,3:]
            if not len(ff):return
        P0=vv.copy();o_=off(P0)[:,None] if callable(off) else off;vv=vv+n0*o_
        if fold:a=np.arctan2(P0[:,0],P0[:,2]);vv+=n0*(fold*np.sin(a*13+P0[:,1]*.5)*np.clip((hip+.6-P0[:,1])/3,0,1))[:,None]
        if wr:vv=vv+n0*(wr*(nz(vv,3.1,1.)+.6*nz(vv,6.3,2.)))[:,None]
        if fn:vv=fn(vv,n0,P0)
        P.append((vv,ff,W,slot,rgb(P0) if callable(rgb) else rgb,mat,ao(P0) if callable(ao) else ao,imp))
    mn=lambda *a:np.minimum.reduce(a);ax=lambda p:np.abs(p[:,0]);clip=np.clip
    SL=dict(roll=elb+.55,tee=elb-.35,short=elb-.75)|{'3q':elb+.35,'full':wri-.12,'half':elb-.02};sl=SL[slv];legbare=bot in('shorts',) or top_=='frock'
    add(bo,0,n_b,3,(1,1,1),25,cut=lambda p:mn(p[:,1]-(neck-(1.0 if name in('woman','salwar','saree','girl','abaya') else 1.8 if name=='sari' else np.where(p[:,2]>nk0,.95,.30)-.55*clip(ax(p)-.55,0,1))*u_),sho-.25-ax(p),np.where((p[:,1]>chin-.2)&(hr in('hijab','bob')),.78*hk-ax(p),9)),imp=3.2)
    add(bo,0,n_b,3,(1,1,1),28,cut=lambda p:mn(ax(p)-(sl-.3),p[:,1]-(hip-3.2)),imp=1.5)
    for i in('helper-l-eye','helper-r-eye'):add(F[i],0,H.vn(v,F[i]),0,(1,1,1),26,imp=2.)
    def feet(col,sole,topk,skinny=0):
        for sg,g_ in((1,9),(-1,12)):
            q=t_('body');q=q[(np.sign(q[:,0])==sg)&(q[:,1]<low+.45)];z0,z1=q[:,2].min()-.10,q[:,2].max()+.13;S_=[];nr=22 if hero else 10;ns=18 if hero else 8
            for i in range(ns+1):
                t=i/ns;z=z0+(z1-z0)*(.5-.5*np.cos(np.pi*t));tt=(z-z0)/(z1-z0);w_=q[np.abs(q[:,2]-clip(z,z0+.25,z1-.35))<.18];xc=(w_[:,0].min()+w_[:,0].max())/2;hw=(w_[:,0].max()-w_[:,0].min())/2+.09;e_=np.sqrt(max(0,1-((abs(tt-.5)*2)**3.2)));hw*=max(e_,.02);ht=np.interp(tt,[0,.12,.32,.45,.62,.85,1],N3([.95,1.05,1.10,.92,.66,.48,.36])*topk);ht=.12+(ht-.12)*max(e_,.05)
                for k in range(nr):a=2*np.pi*k/nr;c_,s_=np.cos(a),np.sin(a);S_.append((xc+hw*np.sign(c_)*abs(c_)**(.62 if s_>.0 else .8),low-.03+ht*max(0,s_)**.72 if s_>0 else low-.05,z))
            S_=N3(S_);f=[]
            for i in range(ns):
                for k in range(nr):a=i*nr+k;c_=i*nr+(k+1)%nr;f+=[[a,c_,a+nr],[c_,c_+nr,a+nr]]
            f=N3(f);n_=H.vn(S_,f);f=f[:,::-1] if (n_*(S_-S_.mean(0))).sum()<0 else f;W=np.zeros((len(S_),NG),'f4');W[:,g_]=1
            if col:P.append((S_,f,W,0,col,23,1.,9.))
            S2=S_.copy();c2=S2.mean(0);S2[:,[0,2]]=c2[[0,2]]+(S2[:,[0,2]]-c2[[0,2]])*(1.07,1.03);S2[:,1]=np.minimum(S2[:,1],low+.13);P.append((S2,f,W,0,sole,23,1.,9.))
    barefoot=lambda hi:add(bo,0,n_b,3,(1,1,1),28,cut=lambda p:mn(hi-p[:,1],2.7-ax(p),p[:,1]-low-.05),imp=1.2)
    # trousers hug the thigh where a shirt or kameez hangs over them, so nothing pokes through when the legs bend
    hem=dict(suit=knee-.75,shirt=hip-.75*u_*1.,tee=hip-.35*u_,kameez=knee-.35,panjabi=knee+.10,frock=knee+.15*u_).get(top_,hip)
    leg=lambda full:(lambda q:full*(.12+.88*clip((hem+.25-q[:,1])/.8,0,1)))
    legcut=lambda lo:(lambda p:mn(hip+1.0*u_-p[:,1],p[:,1]-lo,2.7-ax(p)))
    # cloth lies close on the shoulders and hangs free lower down; sleeves open towards the hem
    def lie_(b,sh,sv):
        def f(q):
            up=clip((q[:,1]-(neck-2.3*u_))/(1.7*u_),0,1);up=up*up*(3-2*up);t=clip((ax(q)-sho+.1)/(sl-sho+.12),0,1);arm=clip((ax(q)-sho+.25)/.3,0,1);w=.030*np.sin(q[:,1]*4.2+ax(q)*6+q[:,2]*2)*np.exp(-((ax(q)-sho-.55)/.5)**2);return (b*(1-up)+sh*up)*(1-arm)+(sh+(sv-sh)*t+w)*arm
        return f
    if bot=='jeans':add(ti,leg(.17),n_t,2,(1,1,1),29,sub=1,wr=.03,cut=legcut(ank-.22))
    if bot in('salwar','pajama'):add(ti,leg(.20),n_t,2,(1,1,1),33,sub=1,wr=.045,cut=legcut(ank-.12))
    if bot=='suit':add(ti,lambda q:leg(1.)(q)*(.13+.12*np.sin(np.pi*clip((q[:,1]-ank)/(hem-ank),0,1))**.8),n_t,0,(1,1,1),37,sub=1,cut=legcut(ank-.12),fn=lambda p,n,q:p+n*(clip((hem-q[:,1])/.8,0,1)*(.030*np.sin(np.arctan2(q[:,2]-.1,ax(q)-.75)*9+q[:,1]*1.3)+.020*np.exp(-((q[:,1]-ank-.35)/.35)**2)*np.sin(q[:,1]*26)))[:,None])
    if bot=='shorts':add(ti,leg(.20*max(u_,.75)),n_t,2,(1,1,1),33,cut=legcut(knee+.10));add(bo,0,n_b,3,(1,1,1),28,cut=lambda p:mn(knee+.6*u_-p[:,1],2.7-ax(p),p[:,1]-low-.05),imp=1.2)
    if top_ in('shirt','tee','panjabi'):
        op=1.58 if name=='arif' else 1.35 if top_=='shirt' else .45 if top_=='tee' else .75;m_=42 if name=='arif' else 30;s1=0 if name=='arif' else 1
        vneck=lambda p:neck+.16*u_-p[:,1]-clip(.62-1.25*ax(p)/u_,0,1)*(p[:,2]>nk0)*op*u_
        add(ti,lie_(.215*max(u_,.7),.085 if name=='arif' else .125,.20 if slv!='full' else .07 if name=='arif' else .15),n_t,s1,(1,1,1),m_,sub=1,wr=.05,cut=lambda p:mn(p[:,1]-(waist-.3),sl-ax(p),vneck(p)),imp=1.3)
        lo=dict(shirt=hip-.75*u_,tee=hip-.35*u_,panjabi=knee+.10)[top_]
        if bot=='lungi':lo=hip+.35
        add(sf,.235*max(u_,.7),n_s,s1,(1,1,1),m_,sub=1,wr=.05,fold=.05 if top_=='panjabi' else 0,cut=lambda p:p[:,1]-lo)
        if slv=='roll':add(ti,.245,n_t,1,(.92,.92,.92),m_,sub=1,cut=lambda p:mn(ax(p)-(sl-.42),sl+.04-ax(p),p[:,1]-hip))
        if top_!='tee' and name!='arif':add(bo,.10,n_b,s1 and 1 or 5,(1,1,1),m_,sub=1,cut=lambda p:mn(p[:,1]-(neck-.12-.35*clip(1-ax(p)/.7,0,1)*(p[:,2]>nk0)),neck+.36-.10*(p[:,2]>nk0)-p[:,1],sho-ax(p),ax(p)-np.where(p[:,2]>nk0+.2,.16+.45*clip(neck+.36-p[:,1],0,1),-9)),fn=lambda p,n,q:p+n*(.16*clip((neck+.36-q[:,1])/.4,0,1))[:,None],imp=1.5)
        else:add(bo,.19*u_,n_b,1,(.90,.90,.90),m_,cut=lambda p:mn(sho-.1-ax(p),.16*u_-np.abs(vneck(p)-.02),p[:,1]-(neck-1.2*u_)),imp=1.2)
        if name=='arif':
            add(bo,.045,n_b,0,(.56,.070,.095),33,sub=2,cut=lambda p:mn(neck+.02*u_-p[:,1]-.30*u_*np.exp(-(p[:,0]/.50)**2)*(p[:,2]>nk0),p[:,1]-(neck-2.6*u_),.95-ax(p),p[:,2]-nk0+.25),imp=1.)
            BV=t_('body');zc=nk0-.02;ang=np.arctan2(BV[:,0],zc-BV[:,2]);rad=np.hypot(BV[:,0],BV[:,2]-zc);na=57;AA=np.linspace(-1,1,na)*np.radians(157)   # a collar cut on its own: a stand round the neck and a leaf folded down over it
            def rb(a,y0):
                d=np.abs((ang-a+np.pi)%(2*np.pi)-np.pi);m=(np.abs(BV[:,1]-y0)<.13)&(rad<1.25);w=np.exp(-(d[m]/.13)**2-((BV[m,1]-y0)/.07)**2);return (rad[m]*w).sum()/max(w.sum(),1e-9)
            deg=np.degrees(np.abs(AA));yt=neck+np.interp(deg,[0,70,120,157],[.34,.36,.32,.10])*u_;Ln=np.interp(deg,[0,60,100,128,143,157],[.50,.50,.56,.80,.90,.70])*u_;R=[];Yc=[]
            for dy,of in((-.24,.06),(0,.09)):R.append(N3([rb(a,y_+dy*.6)+of for a,y_ in zip(AA,yt)]));Yc.append(yt+dy)
            for t in(.06,.22,.42,.62,.82,1.):
                y_=yt-Ln*t+.02*(t<.1);r_=N3([rb(a,q)+(.15 if t<.1 else .17+.17*t) for a,q in zip(AA,y_)]);R.append(np.maximum(np.minimum(r_,R[-1]+.24),R[1]+.09+.16*t));Yc.append(y_)
            ker=N3([1,3,4,3,1])/12.;R=[np.convolve(np.pad(q,2,mode='edge'),ker,'valid') for q in R];V=N3([(q*math.sin(a),y_,zc-q*math.cos(a)) for q_,Y_ in zip(R,Yc) for q,a,y_ in zip(q_,AA,Y_)]);f=[]
            for i_ in range(len(R)-1):
                for k_ in range(na-1):a_=i_*na+k_;f+=[[a_,a_+1,a_+na],[a_+1,a_+na+1,a_+na]]
            col=N3([(k_/(na-1),clip(i_-1,0,6)/6,0) for i_ in range(len(R)) for k_ in range(na)]);w6=WG[cKDTree(v).query(N3([(q[0]*.7,q[1]-.1,zc+(q[2]-zc)*.7) for q in V]))[1]];P.append((V,N3(f),w6,6,col,42,1.,9.))
            add(ti,.135,n_t,5,(1,1,1),42,sub=1,cut=lambda p:mn(ax(p)-(sl-.34),sl+.03-ax(p),p[:,1]-hip))
            sc_=b.sc;print('ARIF neck %.3f waist %.3f hip %.3f sho %.3f elb %.3f wri %.3f u %.3f low %.3f'%tuple(q*sc_ for q in(neck,waist,hip,sho,elb,wri,u_,low)))
    if bot=='lungi':add(sf,.16,n_s,2,(1,1,1),34,fold=.07,sub=1,cut=lambda p:hip+.55-p[:,1]);barefoot(ank+1.5)
    if top_=='kameez':
        add(ti,lie_(.17,.105,.17),n_t,1,(1,1,1),31,sub=1,wr=.03,cut=lambda p:mn(p[:,1]-(waist-.6),sl-ax(p),neck+.02-p[:,1]-clip(.62-1.0*ax(p),0,1)*(p[:,2]>nk0)*.9),imp=1.3);add(sf,lambda q:.20+.12*clip((hip-q[:,1])/2.5,0,1),n_s,1,(1,1,1),31,fold=.08,sub=1,wr=.03,cut=lambda p:p[:,1]-(knee-.35),imp=1.2)
        orn=lambda p:mn(neck+.20-p[:,1],p[:,1]-(neck-2.4)-np.where(p[:,2]>nk0,-2.6-.25*np.sin(p[:,0]*3),0),.40-np.abs(ax(p)-(.92-.10*clip((neck-p[:,1])/2,0,1.4))),sho+.45-ax(p))
        add(ti,.30,n_t,4,(1,1,1),32,sub=2,cut=orn,fn=lambda p,n,q:p+n*(.06*np.sin(q[:,0]*26+q[:,1]*1.2)+.20*clip((waist+1.-q[:,1])/1.2,0,1))[:,None],imp=1.4)
    if top_=='saree':
        add(ti,.07,n_t,4,(1,1,1),33,cut=lambda p:mn(p[:,1]-(waist+.95),neck-.05-p[:,1]-clip(.7-ax(p),0,1)*.8,sl-ax(p)));add(bo,0,n_b,3,(1,1,1),28,cut=lambda p:mn(p[:,1]-(waist-.3),waist+1.3-p[:,1],sho-ax(p)))
        add(sf,lambda q:.14+.12*np.exp(-((np.arctan2(q[:,0],q[:,2])-.15)/.30)**2),n_s,2,(1,1,1),35,fold=.10,fn=lambda p,n,q:p+n*(.10*np.sin(q[:,0]*22)*np.exp(-((np.arctan2(q[:,0],q[:,2])-.15)/.34)**2))[:,None],imp=1.6)
        band=lambda p:mn(neck+.16-p[:,1],p[:,1]-(waist-1.3),p[:,0]-(-1.55+(p[:,1]-waist)*.44),sho+.42-ax(p));add(ti,.22,n_t,2,(1.06,1.06,1.06),35,cut=band,fn=lambda p,n,q:p+n*(.05*np.sin((q[:,0]-q[:,1]*.44)*11))[:,None],imp=1.5)
        add(sf,.30,n_s,2,(1.06,1.06,1.06),35,cut=lambda p:mn(p[:,0]-.25,-.05-p[:,2],p[:,1]-(knee+.6)))
    if top_=='suit':   # an Indian salwar kameez: rani pink with gold sprigs, zari at neck, cuffs, slits and hem, ivory dupatta laid across the chest, both ends down the back
        cut_=lambda p:clip(.95-1.05*ax(p),0,1)*(p[:,2]>nk0)*.80;nl=lambda p:neck+.02-p[:,1]-cut_(p);zz=lambda t,s_:np.stack([.30+.70*clip(t,0,1),clip(s_,0,1.39),0*t],1)
        up_=lie_(.17,.105,.16);wav=lambda p,n,q:p
        add(ti,up_,n_t,0,(1,1,1),37,sub=1,wr=.03,cut=lambda p:mn(p[:,1]-(waist-.6),sl-ax(p),nl(p)),imp=1.3)
        zc_=sk['upperleg01.L'][0][2];slit=lambda p:np.where(p[:,1]<hip-.9,np.abs(p[:,2]-zc_)-.03-.085*(hip-.9-p[:,1]),9)
        kw=dict(n_=0);skf=lambda q:.20+.17*clip((hip-q[:,1])/2.5,0,1);fl_=lambda p,n,q:p+n*(.075*clip((waist-q[:,1])/4,0,1)*np.sin(np.arctan2(q[:,0],q[:,2])*11+.5*np.sin(q[:,1])))[:,None]
        add(sf,skf,n_s,0,(1,1,1),37,sub=1,wr=.02,cut=lambda p:mn(p[:,1]-hem,slit(p)),fn=fl_,imp=1.2)
        lace=lambda t,s_:np.stack([.30+.70*clip(t,0,1),clip(s_,0,1.39),0*t+.5],1)
        add(ti,lambda q:up_(q)+.050,n_t,0,lambda q:lace(nl(q)/(.17+.13*(ax(q)<.95)),(q[:,0]+1.3)/3.6),40,sub=2,wr=.03,cut=lambda p:mn(nl(p),.17+.13*(ax(p)<.95)-nl(p),sho-.25-ax(p)))
        add(ti,lambda q:leg(1.)(q)*.15+.01,n_t,0,lambda q:lace((q[:,1]-ank+.10)/.24,(np.arctan2(q[:,2]-.1,ax(q)-.75)+np.pi)/2/np.pi*.34),40,sub=2,cut=lambda p:mn(ank+.14-p[:,1],p[:,1]-ank+.10,2.7-ax(p)))
        for S in 'LR':   # sleeves end in white lace and a small pleated frill
            a_=sk['lowerarm01.'+S][0];d_=nm(sk['wrist.'+S][0]-a_);e1=nm(np.cross(d_,(0,0,1)));e2=np.cross(d_,e1);sg_=1 if S=='L' else -1;an_=lambda q,a_=a_,e1=e1,e2=e2:np.arctan2((q-a_)@e1,(q-a_)@e2)
            add(ti,.185,n_t,0,lambda q,an_=an_:lace((ax(q)-sl+.17)/.19,(an_(q)+np.pi)/2/np.pi*.51),40,sub=2,cut=lambda p,sg_=sg_:mn(p[:,0]*sg_-(sl-.17),sl+.02-ax(p)))
            add(ti,lambda q:.16+.22*clip((ax(q)-sl)/.22,0,1),n_t,0,(1,1,1),37,sub=2,cut=lambda p,sg_=sg_:mn(p[:,0]*sg_-(sl-.02),sl+.22-ax(p)),fn=lambda p,n,q,an_=an_:p+n*(.060*clip((ax(q)-sl)/.14,0,1)*np.sign(np.sin(an_(q)*13))*np.abs(np.sin(an_(q)*13))**.6)[:,None])
        # dupatta: a deep U in soft pleats over the chest
        i0=len(P);T_=lambda p:neck+.42-1.95*(1-clip(ax(p)/(sho+.05),0,1)**1.7);B_=lambda p:waist+.35+(neck-.55-waist-.35)*clip(ax(p)/(sho+.35),0,1)**2.4
        w_=lambda p:(p[:,1]-B_(p))/np.maximum(T_(p)-B_(p),1.1);fr_=lambda p:mn(T_(p)-p[:,1],p[:,1]-B_(p),sho+.33-ax(p),p[:,2]-(nk0-.02))
        pl_=lambda p,n,q:p+n*(.032*np.sin(w_(q)*30+.8*np.sin(q[:,0]*2.2))+.016*np.sin(w_(q)*57+q[:,0]*2))[:,None];do=lambda q:.255+.05*np.sin(np.pi*clip(w_(q),0,1))+.05*np.exp(-(q[:,0]/.8)**2)
        add(ti,do,n_t,0,(1,1,1),39,sub=2,cut=fr_,fn=pl_)
        add(ti,lambda q:do(q)+.014,n_t,0,lambda q:zz((q[:,1]-B_(q))/.95,(q[:,0]+2.4)/3.6),40,sub=2,cut=lambda p:mn(fr_(p),B_(p)+.95-p[:,1]),fn=pl_)
        bk_=lambda p:mn(neck+.22-p[:,1],nk0+.02-p[:,2],ax(p)-.42-.10*clip((neck-p[:,1])/3,0,1)-.85*clip((p[:,1]-neck+1.0)/1.0,0,1),1.62+.12*np.sin(p[:,1]*1.7)-ax(p),sho+.33-ax(p),p[:,1]-(hip+.2));pb_=lambda p,n,q:p+n*(.040*np.sin(q[:,0]*19+.5*np.sin(q[:,1]*1.5)))[:,None]
        add(ti,lambda q:.27+.10*clip((neck-1-q[:,1])/3,0,1),n_t,0,(1,1,1),39,sub=2,cut=bk_,fn=pb_)
        lowb=hip-1.6;bs=lambda p:mn(hip+.9-p[:,1],-.05-p[:,2],ax(p)-.50,1.55-ax(p),p[:,1]-lowb);so=lambda q:.40+.05*clip((hip-q[:,1])/2,0,1)
        add(sf,so,n_s,0,(1,1,1),39,sub=2,cut=bs,fn=pb_);add(sf,lambda q:so(q)+.014,n_s,0,lambda q:zz((q[:,1]-lowb)/.95,(ax(q))/3.6),40,sub=2,cut=lambda p:mn(bs(p),lowb+.95-p[:,1]),fn=pb_)
        i1=len(P)
        far=[g for g in range(NG) if g>12 or GR[g][:2]=='la']   # no cloth of the drape may ride on a forearm, none of it on the right arm
        for i_,p_ in enumerate(P):
            if i0<=i_<i1:bad=(p_[2][:,far].sum(1)>.12)|(p_[2][:,GR.index('uaR')]>.55)&(p_[0][:,1]<neck-1.);k_=~bad[p_[1]].any(1);P[i_]=(p_[0],p_[1][k_])+tuple(p_[2:]);print('cut',p_[5],(~k_).sum())
        GOLD=(.98,.74,.26);BV=t_('body')
        def ring(pts,rad,wg=None,closed=True,nr=6,col=GOLD,mat=16):   # fine metal wire through a run of points
            pts=N3(pts);n=len(pts);V=[];f=[];W=[];tr=cKDTree(v)
            for i in range(n):
                t=pts[(i+1)%n]-pts[i-1] if closed else pts[min(i+1,n-1)]-pts[max(i-1,0)];t=nm(t);a_=nm(np.cross(t,(0,1,.01) if abs(t[1])<.9 else(1,0,0)));b_=np.cross(t,a_)
                for k in range(nr):c=2*np.pi*k/nr;V.append(pts[i]+rad*(np.cos(c)*a_+np.sin(c)*b_))
                w=wg if wg is not None else WG[tr.query(pts[i])[1]];W+=[w]*nr
            for i in range(n if closed else n-1):
                for k in range(nr):a_=i*nr+k;b_=i*nr+(k+1)%nr;c=((i+1)%n)*nr+k;d=((i+1)%n)*nr+(k+1)%nr;f+=[[a_,b_,c],[b_,d,c]]
            f=N3(f);V=N3(V);P.append((V,f,N3(W,'f4'),0,col,mat,1.,9.))
        one=lambda g:np.eye(NG,dtype='f4')[g]
        FB=BV[(BV[:,2]>nk0-.35)&(np.abs(BV[:,0])<sho)&(BV[:,1]>waist)&(BV[:,1]<chin-.1)];tf=cKDTree(FB[:,:2])
        def surf(x,y):return FB[tf.query((x,y),k=6)[1],2].max()
        L=[]
        for i in range(41):   # chain: from behind the neck down to the pendant
            t=i/20-1;x=.66*math.sin(t*math.pi/2);y=neck-.34+.44*abs(t)**1.35;L.append((x,y,surf(x,y)+.022))
        Lz=N3([q[2] for q in L]);Lz=np.convolve(np.pad(Lz,3,mode='edge'),np.ones(7)/7,'valid')+.012;L=[(q[0],q[1],z) for q,z in zip(L,Lz)]
        ring(L,.0085,closed=False);px,py,pz=L[20]
        for_beads=[ring([(L[i][0]+.020*math.sin(t),L[i][1]-.020+.020*math.cos(t),L[i][2]+.012) for t in np.linspace(0,2*math.pi,9)[:-1]],.013) for i in(16,17,18,19,20,21,22,23,24)]
        a_=b.J['laL'];w=b.J['hnL'];d=nm(w-a_);RG=(.86,.60,.46);c=a_+(w-a_)*.90;q=BV[np.abs((BV-c)@d)<.10];q=q[np.linalg.norm(q-c,axis=1)<.7];cc=q.mean(0);nb__=b.hand['L']['n'];u_1=nm(-nb__-d*(-nb__@d));u_2=np.cross(d,u_1)   # a small rose gold watch on the back of the wrist
        def out_(t):m=u_1*math.cos(t)+u_2*math.sin(t);z_=(q-cc)@m;return z_.max()+.030
        for o_ in(-.05,0,.05):ring([cc+(out_(t)*(math.cos(t)*u_1+math.sin(t)*u_2))+d*o_ for t in np.linspace(0,2*math.pi,33)[:-1]],.030,one(4),col=RG)
        cf=cc+u_1*(out_(0)+.03)
        for r_,h_,col in((.17,.0,RG),(.135,.035,(.93,.80,.72))):
            V=[cf+u_1*h_+(math.cos(t)*u_2+math.sin(t)*d)*r_ for t in np.linspace(0,2*math.pi,25)[:-1]]+[cf-u_1*.06+(math.cos(t)*u_2+math.sin(t)*d)*r_*1.02 for t in np.linspace(0,2*math.pi,25)[:-1]]+[cf+u_1*h_];f=[]
            for k in range(24):f+=[[48,k,(k+1)%24],[k,k+24,(k+1)%24],[(k+1)%24,k+24,(k+1)%24+24]]
            P.append((N3(V),N3(f),np.tile(one(4),(49,1)),0,col,16,1.,9.))
    if top_=='abaya':
        add(ti,.24,n_t,1,(1,1,1),33,wr=.05,cut=lambda p:mn(p[:,1]-(waist-.6),sl+.0-ax(p),neck+.3-p[:,1]));add(sf,.26,n_s,1,(.97,.97,.97),33,fold=.10,wr=.04)
        fo=lambda p:((p[:,0]/.62)**2+((p[:,1]-(ec[1]-.18))/.88)**2-1)   # the scarf leaves the face open
        add(bo,.17,n_b,4,(1,1,1),36,cut=lambda p:mn(np.where(p[:,2]>hz+.15,fo(p),1),p[:,1]-(neck-.7),sho+.3-ax(p)),fn=lambda p,n,q:(lambda z:np.stack([np.where(q[:,1]>chin-.3,np.clip(z[:,0],-.93*hk,.93*hk),z[:,0]),z[:,1],z[:,2]],1))(p+n*(.05*np.sin(q[:,1]*9+ax(q)*5)+.24*clip((chin-.2-q[:,1])/.8,0,1))[:,None]),imp=2.)
    if top_=='frock':
        add(ti,.13,n_t,1,(1,1,1),33,cut=lambda p:mn(p[:,1]-(waist-.2),sl-ax(p),neck-.02-p[:,1]-clip(.5-ax(p),0,1)*(p[:,2]>nk0)*.5));add(sf,lambda q:.14+.55*clip((waist-q[:,1])/2.6,0,1),n_s,1,(1,1,1),31,fold=.16,cut=lambda p:p[:,1]-(knee+.05),imp=1.4);barefoot(knee+1.2)
    sho_=dict(man=((.93,.93,.92),(.70,.72,.75),1.),tee=((.90,.90,.90),(.25,.27,.30),1.),shirt=((.24,.15,.10),(.10,.08,.07),.9),shorts=(None,(.12,.22,.42),.6),lungi=(None,(.16,.12,.10),.6),panjabi=((.22,.14,.10),(.10,.08,.07),.62),arif=((.30,.20,.13),(.85,.82,.76),.95),boy=((.85,.25,.20),(.9,.9,.9),.9),girl=((.80,.30,.45),(.9,.85,.85),.6),woman=((.72,.40,.20),(.30,.17,.11),.62),sari=((.80,.74,.62),(.45,.34,.24),.60)).get(name,((.45,.24,.16),(.22,.14,.10),.6))
    feet(*sho_)
    if name not in('man','tee','shirt','boy','arif') and top_!='frock' and bot not in('lungi','shorts'):barefoot(ank+.6)
    # --- hair
    def hairline(p,H_):th=np.degrees(np.arctan2(ax(p),p[:,2]-cenz));return p[:,1]-ec[1]-np.interp(th,*zip(*H_))*hk
    HC=(.13,.095,.075) if name!='sari' and not face.get('old') else (.100,.084,.080) if name=='sari' else (.36,.33,.31)
    if name=='arif':HC=(.092,.078,.074)
    if name=='arif':
        UV=lambda p:arif_uv(p,ec,e);rg=np.random.default_rng(12)
        def hl(p):   # how far inside the hair: open forehead with deep corners (deeper on his left), over the ears, low at the nape
            x,y_,s_=UV(p);Yx=np.interp(x,[-1.0,-.9,-.8,-.4,0,.2,.5,.72,.85,.95],[9,1.45,1.25,1.33,1.36,1.46,1.58,1.62,1.75,9]);Sy=np.interp(y_,[-.5,-.2,.2,.5,.7,1.0,1.3,1.6,2.0],[.90,.92,.95,.88,.74,.64,.72,.78,.84]);B_=np.interp(s_,[1.05,1.18,1.28,1.38,1.55,1.86,1.97,2.06,2.16,2.5,3.4],[-.75,-.55,.12,.32,.43,.43,.22,-.45,-1.12,-1.28,-1.36])
            return np.minimum(np.maximum(s_-Sy,y_-Yx),y_-B_)
        I=2*ec[0]
        def lump(q):return .5*np.sin(q[:,0]*7+q[:,2]*3.1+1.)*np.sin(q[:,2]*6-q[:,1]*4)+.5*np.sin(q[:,0]*13-q[:,2]*9+q[:,1]*5)
        def thick(q):
            x,y_,s_=UV(q);d=np.sqrt(clip(hl(q)/.30,0,1));t=clip((y_-.9)/.8,0,1);sd=clip((y_-.1)/.6,0,1);fr=clip((1.2-s_)/.9,0,1);nb=clip((-.3-y_)/.6,0,1)*clip((s_-2.1)/.4,0,1);return (.015+d*(.09+.165*t+.10*sd+.09*t*fr+.07*nb+.04*(x>0)*sd)*(1+.16*lump(q)))*I
        def hair(p,n,q):return p+n*thick(q)[:,None]
        add(bo,0,n_b,0,HC,27,sub=1,ao=lambda p:clip(hl(p)/(.10+.09*(p[:,2]>e[:,2].mean()-.7*I)),0,1),fn=hair,cut=lambda p:mn(hl(p)+.02,sho-.2-ax(p)),imp=2.)
        SV,SF_=P[-1][0],P[-1][1];SN=H.vn(SV,SF_);SN=SN*np.sign((SN*(SV-SV.mean(0))).sum());SN/=np.maximum(np.linalg.norm(SN,axis=1,keepdims=True),1e-9);kd=cKDTree(SV);WH=np.zeros(NG,'f4');WH[2]=1
        # locks: tapering ribbons that lie on the hair, swept back and to the sides, falling at the back
        x_,y_,s_=UV(SV);hq=mn(hl(SV),hl(SV-SN*(.2*I)));ok=np.where((hq>.07)&(y_>-1.0)&~((s_>.85)&(s_<2.25)&(y_<.70)))[0];rt=[];c_=rg.permutation(ok)
        for j in c_:
            if all(np.sum((SV[j]-SV[k])**2)>(.19*I)**2 for k in rt):rt.append(j)
        ed=[j for j in rg.permutation(np.where((hl(SV)>.02)&(hl(SV)<.22)&(y_>.95)&(s_<1.1))[0])[:70]];nw_=len(rt);rt+=ed
        for c0_,j in enumerate(rt):
            wisp=c0_>=nw_
            x,y1,s1=x_[j],y_[j],s_[j];n=SN[j];q=SV[j].copy();a=rg.normal(0,.30);top_l=clip((n[1]-.35)/.4,0,1);front=clip((.75-s1)/.6,0,1)*top_l;sg=1. if x>-.25 else -1.
            D=top_l*N3([sg*(.35+1.1*front),.0,-1.+.35*front])+(1-top_l)*(N3([0,-.75,-.85]) if s1<2. else N3([.25*np.sign(x),-1.,-.1]));ln=I*rg.uniform(.85,1.35)*(1. if y1>-.3 else .5);hw=I*rg.uniform(.085,.135);m_=9
            if wisp:hw*=.34;ln*=.62;D=N3([sg*1.2,.12 if abs(x)<.7 else -.2,-.35])+rg.normal(0,.12,3)
            vv=[];fl=rg.random()<.16;lift=I*rg.uniform(.012,.035);col=N3(HC)*rg.uniform(.75,1.25)
            for i_ in range(m_):
                t=i_/(m_-1);dd,jj=kd.query(q,k=4);w=1/(dd+.02);w/=w.sum();nn=(SN[jj]*w[:,None]).sum(0);nn/=np.linalg.norm(nn);bs=(SV[jj]*w[:,None]).sum(0);q=q-nn*((q-bs)@nn);T_=D-nn*(D@nn);T_/=max(np.linalg.norm(T_),1e-6);S_=np.cross(nn,T_);T_=T_*math.cos(a)+S_*math.sin(a);S_=np.cross(nn,T_);a+=rg.normal(0,.07)
                o=lift*math.sin(math.pi*min(t*1.15,1))-.02*I*(t<.05)+(I*.10*max(0,t-.6)**1.3*2.2 if fl else -.012*I*t);wd=hw*(math.sin(math.pi*(.18+.82*t))**.7 if t<1 else .04)
                vv+=[q+nn*(o-.022*I)-S_*wd,q+nn*(o+.020*I),q+nn*(o-.022*I)+S_*wd];q2=q+T_*ln/(m_-1);xx_,yy_,ss_=UV(q2[None]);q=q2 if hl(q2[None]-nn*.1*I)[0]>.03 and not(.90<ss_[0]<2.12 and yy_[0]<.54) else q+T_*.004
            f=[]
            for i_ in range(m_-1):
                for k_ in(0,1):a_=i_*3+k_;f+=[[a_,a_+1,a_+3],[a_+1,a_+4,a_+3]]
            vv=N3(vv);f=N3(f);f=f[:,::-1] if (H.vn(vv,f)[4]@n)<0 else f;tt=np.repeat(np.arange(m_)/(m_-1),3);P.append((vv,f,np.tile(WH,(len(vv),1)),0,col,27,clip(1.35-tt*.85,0,1)*np.tile([.80,1.,.80],m_),9.))
        # beard and moustache: a thin layer of hair over the painted one, with single hairs standing out at the edge
        def beard(p):
            x,y_,s_=UV(p);x=np.abs(x);t=np.minimum(np.interp(x,[0,.18,.32,.45,.58,.70,.80,.86],[-1.42,-1.42,-1.40,-1.34,-1.24,-1.12,-.9,9]),np.where(x>.55,np.interp(s_,[0,.25,.45,.72,.90,.96,1.0],[-1.28,-1.18,-1.08,-.92,-.55,-.1,.25]),9));b0=np.interp(s_,[0,.3,.8,1.25,1.45],[-1.73,-1.76,-1.86,-1.90,-1.5]);return mn(t-y_,y_-b0,np.interp(y_,[-2.,-1.5,-1.0,-.6,-.2,.2],[1.30,1.46,1.34,1.22,1.18,1.16])-s_)
        def mous(p):
            x,y_,s_=UV(p);x=np.abs(x);return mn(np.interp(x,[0,.05,.2,.35,.45,.55,.62],[-.735,-.70,-.685,-.71,-.76,-.86,-1.0])-y_,y_-np.interp(x,[0,.2,.36,.44,.50,.58],[-.925,-.915,-.91,-.97,-1.13,-1.22]),.63-x,1.1-s_)
        def soul(p):
            x,y_,s_=UV(p);return mn(np.interp(y_,[-1.36,-1.24,-1.19],[.02,.10,.17])-np.abs(x),-1.18-y_,y_+1.36,.9-s_)
        fv=t_('body');fn_b=H.vn(v,bo)[bo].reshape(-1,3)
        for fn_,th,w0,nh in((beard,.040,.26,900),(mous,.070,.07,260),(soul,.040,.05,50)):
            add(bo,0,n_b,6,(.060,.048,.044),27,sub=1 if fn_ is beard else 2,ao=lambda p,f=fn_,w0=w0:clip(f(p)/w0,0,.80),fn=lambda p,n,q,f=fn_,th=th,w0=w0:p+n*((.008+th*np.sqrt(clip(f(q)/w0,0,1))*(1+.3*nz(q,9.,1.)))*I)[:,None],cut=lambda p,f=fn_:f(p),imp=2.)
            V_,F_=P[-1][0],P[-1][1];N_=H.vn(V_,F_);W_=P[-1][2];ar=np.linalg.norm(np.cross(V_[F_[:,1]]-V_[F_[:,0]],V_[F_[:,2]]-V_[F_[:,0]]),axis=1);pk=rg.choice(len(F_),nh,p=ar/ar.sum());vv=[];f=[];ww=[]
            for j in pk:
                b_=rg.dirichlet([1,1,1]);q=b_@V_[F_[j]];n=b_@N_[F_[j]];n/=max(np.linalg.norm(n),1e-6);D=N3([rg.normal(0,.35)+.5*np.sign(q[0])*(fn_ is mous),-1.,rg.normal(0,.3)]);T_=D-n*(D@n);T_=T_/max(np.linalg.norm(T_),1e-6)+n*rg.uniform(.15,.75);S_=np.cross(n,T_);S_/=max(np.linalg.norm(S_),1e-6);l=I*rg.uniform(.05,.11);hw=I*.0075;o=len(vv);vv+=[q-S_*hw,q+S_*hw,q+T_*l];f+=[[o,o+1,o+2],[o,o+2,o+1]];ww+=[W_[F_[j][0]]]*3
            P.append((N3(vv),N3(f),N3(ww),6,(.060,.048,.044),27,1.,9.))
    elif hr in('short','tupi'):
        L_=[(0,.66),(28,.64),(48,.56),(56,.42),(61,.10),(65,-.12),(70,-.12),(74,.14),(84,.27),(98,.30),(112,.20),(122,-.10),(130,-.55),(180,-.85)]
        vol=dict(arif=1.55,tee=1.25,boy=.9,lungi=.7,panjabi=.4).get(name,1.)
        def hair(p,n,q):
            d=clip(hairline(q,L_)/.22,0,1);t=clip((q[:,1]-(ec[1]+.55*hk))/.7,0,1);fr=clip((q[:,2]-cenz)/1.,0,1);k=(.02+.07*np.sqrt(d)+vol*(.12*t*d+.13*t*fr*d))*(1+(.22*nz(q,8.,.4)+.12*np.sin(q[:,0]*21+q[:,2]*5))*(.35 if name=='arif' else 1));return p+n*k[:,None]+vol*np.stack([.05*t*fr*d,.10*t*fr*d,-.02*t*fr],1)+(n*(.075*d*d*np.sin(q[:,1]*6+q[:,0]*4+2*np.sin(q[:,2]*3))*np.sin(q[:,2]*5-q[:,0]*3)+.10*d*clip((q[:,2]*-1+cenz)/.8,0,1))[:,None] if name=='arif' else 0)
        add(bo,0,n_b,0,HC,27,sub=2,ao=(lambda p:clip(hairline(p,L_)/.13,0,1)) if hero else 1.,fn=hair,cut=lambda p:mn(hairline(p,L_)+(.03 if hero else 0),p[:,1]-chin+.4,sho-.2-ax(p)),imp=2.)
        if hr=='tupi':add(bo,.16,n_b,0,(1.25,1.25,1.22),33,cut=lambda p:mn(p[:,1]-(ec[1]+.60*hk),sho-ax(p)),fn=lambda p,n,q:np.stack([p[:,0],np.minimum(p[:,1],top+.10)+.03,p[:,2]],1),imp=2.)
    if hr in('long','bun','bob','pony','open','tied'):
        L_=[(0,.62),(12,.60),(30,.55),(50,.44),(62,.28),(72,.06),(82,-.02),(90,.10),(100,.22),(114,.16),(124,-.10),(132,-.55),(180,-1.0)]
        if hr=='pony':L_=[(0,.50),(6,.525),(16,.50),(25,.41),(32,.29),(38,.15),(44,.0),(50,-.15),(56,-.25),(62,-.30),(68,-.27),(76,-.14),(83,-.02),(90,.03),(100,.10),(114,.10),(124,-.10),(132,-.55),(180,-1.0)]
        if hr=='tied':L_=[(0,.650),(12,.645),(20,.605),(26,.495),(32,.34),(40,.12),(48,-.03),(55,-.17),(61,-.18),(66,-.12),(72,.0),(78,.06),(88,.07),(97,.04),(104,-.14),(112,-.36),(122,-.58),(135,-.68),(150,-.76),(180,-.86)]
        if hr=='open':L_=[(0,.665),(6,.655),(14,.58),(23,.44),(32,.29),(40,.14),(48,.0),(56,-.12),(62,-.20),(68,-.22),(76,-.10),(83,.0),(90,.05),(100,.10),(114,.10),(124,-.10),(132,-.55),(180,-1.0)]
        if hr=='bob':L_=[(0,.34),(25,.36),(45,.30),(58,.05),(66,-.30),(80,-.75),(120,-.95),(180,-1.05)]
        def hair(p,n,q):
            d=clip(hairline(q,L_)/.25,0,1);part=np.exp(-(q[:,0]/.045)**2)*(q[:,2]>cenz-.5)*(hr not in('bob','pony','tied'));z=p+n*((.015+((.055 if hr=='tied' else .13 if hr!='pony' else .13+.13*clip((q[:,1]-ec[1]-.30)/.6,0,1)) if hr!='bob' else .19)*np.sqrt(d))*(1-.7*part)*(1+.045*np.sin(np.degrees(np.arctan2(q[:,0],q[:,1]-ec[1]-.2))*.55)))[:,None];return z if hr!='bob' else np.stack([np.clip(z[:,0],-1.0*hk,1.0*hk),z[:,1],z[:,2]],1)
        if hr=='pony':
            def hair(p,n,q):   # rolled back from a middle point to both sides, full at the temples
                d=clip(hairline(q,L_)/.34,0,1);x=q[:,0];ph=np.arctan2(q[:,1]-ec[1]-.1,q[:,2]-hz);sd=clip(ax(q)/.5,0,1);fr=clip((q[:,2]-cenz+.4)/1.,0,1);w=np.sin(ph*11+ax(q)*1.6+.7*np.sin(x*3+1))+.55*np.sin(ph*23+x*2.2)+.3*np.sin(ph*47-x*3)
                k=.012+np.sqrt(d*(2-d))*(.16+.15*sd*fr+.07*clip((q[:,1]-ec[1]-.4)/.6,0,1))*(1-.26*np.exp(-(x/.06)**2)*fr)+.017*d*w;return p+n*k[:,None]
        add(bo,0,n_b,0,HC,41 if hr in('pony','tied') else 27,sub=1 if hr in('open','tied') else 2,ao=(lambda p:clip(hairline(p,L_)/(.17 if name!='sari' else .09 if hr=='tied' else .055),0,1)) if hero else 1.,fn=hair,cut=lambda p:mn(hairline(p,L_)+(.03 if hero else 0),p[:,1]-chin+.3,sho-.2-ax(p)),imp=2.)
        def shell(vv,W,nt,na):
            f_=[]
            for i in range(nt-1):
                for k in range(na):a=i*na+k;c_=i*na+(k+1)%na;f_+=[[a,a+na,c_],[c_,a+na,c_+na]]
            for i in(0,nt-1):vv.append(np.mean(vv[i*na:i*na+na],0));W.append(W[i*na]);c_=len(vv)-1;f_+=[[c_,i*na+k,i*na+(k+1)%na][::1 if i==0 else -1] for k in range(na)]
            vv=N3(vv);f_=N3(f_);n_=H.vn(vv,f_);f_=f_[:,::-1] if (n_[:nt*na]*(vv[:nt*na]-vv[:nt*na].mean(0))).sum()<0 else f_;P.append((vv,f_,N3(W,'f4'),0,HC,27,1.,4.))
        if hr=='tied':
            # swept back from the forehead over the tops of the ears into a low plait, as in her photographs
            I=2*ec[0];BV=t_('body');HB=BV[(BV[:,1]>ec[1]-1.7*I)&(np.abs(BV[:,0])<1.42*I)];one_=lambda y_:(lambda h_:np.eye(NG)[2]*h_+np.eye(NG)[1]*(1-h_))(float(clip((y_-(neck-.2))/1.1,0,1)))
            hc=N3([0,ec[1]+.15*I,cenz-.10]);dv=HB-hc;ln_=np.linalg.norm(dv,axis=1);kd_=cKDTree(dv/ln_[:,None])
            def rad(d):
                d=d/np.linalg.norm(d);dd,j=kd_.query(d,k=8);w=1/(dd+.03)**2;return (ln_[j]*w).sum()/w.sum()
            rg=np.random.default_rng(21);TBK=BV[(np.abs(BV[:,0])<.35)&(BV[:,1]<neck+1.6)]
            backz=lambda y_:(lambda m:TBK[m,2].min() if m.any() else cenz-.8)(np.abs(TBK[:,1]-y_)<.18)
            yn=ec[1]-1.02*I;NP=N3([0,yn,backz(yn)-.10*I]);d1=nm(NP-hc)
            def hd0(th,up=0.):th_=np.radians(th);return nm(N3([.0+math.sin(th_)*1.25*I,np.interp(abs(th),*zip(*L_))*hk+up*I-.15*I,math.cos(th_)*1.25*I+.05]))
            def path(th,up,lay,puff,m=20):
                a=hd0(th,up);sg=1. if th>0 else -1.;Q=[];T=abs(th);Wp=1.35*N3([sg*np.interp(T,[0,30,60,82],[.08,.74,1.05,1.05]),np.interp(T,[0,30,60,82],[1.15,.80,.36,.0])+up*.3,np.interp(T,[0,30,60,82],[-.15,-.2,-.3,-.4])])
                for i in range(m):
                    u=i/(m-1);d=nm((1-u)**2*a+2*u*(1-u)*Wp+u*u*d1);r_=rad(d)+(.05+puff*math.sin(math.pi*min(1,.5*min(1,u*3.2)+.5*max(0,u-.55)/.45*1.0)) +.035*lay)*I
                    Q.append(hc+d*r_)
                Q=N3(Q);Q[-1]=NP+(Q[-1]-NP)*.35
                for _ in range(2):Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
                return Q
            def lock(Q,wd,tk,shade,nc=5):
                m=len(Q);V=[];f=[];W=[];T_=np.gradient(Q,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9
                for i in range(m):
                    n=Q[i]-hc;n=n-T_[i]*(n@T_[i]);n=nm(n);S_=np.cross(T_[i],n);t=i/(m-1);w=wd*np.interp(t,[0,.10,.45,.8,1],[.55,.90,1.15,.85,.35])
                    for k in range(nc):a=(k/(nc-1)-.5)*2;V.append(Q[i]+S_*w*a+n*tk*(1-abs(a)**2.2)-n*tk*.35);W.append(one_(Q[i][1]))
                for i in range(m-1):
                    for k in range(nc-1):a=i*nc+k;f+=[[a,a+1,a+nc],[a+1,a+nc+1,a+nc]]
                P.append((N3(V),N3(f),N3(W,'f4'),0,tuple(N3(HC)*shade),41,1.,6.))
            for sd in(1,-1):
                for lay,ths,up in((0,np.linspace(1,60,19),.0),(1,np.linspace(2,64,16),.12),(2,np.linspace(5,70,11),.38)):
                    for th in ths:lock(path(sd*(th+rg.normal(0,1.)),up+rg.uniform(-.02,.03),lay,np.interp(th,[0,30,60,82],[.25,.25,.21,.12])),I*rg.uniform(.13,.18),I*rg.uniform(.035,.06),rg.uniform(.75,1.55))
                for q in range(12):lock(path(sd*rg.uniform(3,62),rg.uniform(.02,.4),2.2,.26),I*rg.uniform(.018,.032),I*.015,rg.uniform(1.3,2.4),nc=3)
            # the plait: lumps laid left and right in turn, thinner downwards, tied at the end
            nb_=15;y0,y1=yn-.02*I,neck-3.1
            ZY=np.linspace(neck-3.2,yn+.3*I,30);ZZ=N3([backz(q)-.30*float(clip((neck+.35-q)/.8,0,1))-.04 for q in ZY]);ZZ=np.convolve(np.pad(ZZ,3,mode='edge'),np.ones(7)/7,'valid')
            for i in range(nb_):
                t=i/(nb_-1);yc=y0+(y1-y0)*t;sg=1 if i%2 else -1;w=I*np.interp(t,[0,.15,.7,1],[.36,.40,.30,.15]);zc=float(np.interp(yc,ZY,ZZ))-w*.5;c=N3([sg*w*.42,yc,zc]);na,nt=10,6;V=[];W=[]
                ax1=nm(N3([sg*-.62,-1.,0]));ax2=nm(N3([1.,sg*-.62,0]));L1=abs(y1-y0)/nb_*1.25
                for a in range(nt+1):
                    p_=np.pi*a/nt
                    for k in range(na):q=2*np.pi*k/na;V.append(c+ax1*L1*math.cos(p_)+math.sin(p_)*(ax2*w*.62*math.cos(q)+N3([0,0,1.])*w*.55*math.sin(q))*(1+.06*math.cos(q*5+a)));W.append(one_(yc))
                f=[]
                for a in range(nt):
                    for k in range(na):A_=a*na+k;B_=a*na+(k+1)%na;f+=[[A_,B_,A_+na],[B_,B_+na,A_+na]]
                V=N3(V);f=N3(f);n_=H.vn(V,f);f=f[:,::-1] if (n_*(V-c)).sum()<0 else f;P.append((V,f,N3(W,'f4'),0,tuple(N3(HC)*rg.uniform(.9,1.15)),27,1.,6.))
            def ball(c,r_,col,W_,sc_=(1,1,1),mat=16,na=10,nt=6):
                V=N3([c+N3([math.sin(np.pi*a/nt)*math.cos(2*np.pi*k/na)*sc_[0],math.cos(np.pi*a/nt)*sc_[1],math.sin(np.pi*a/nt)*math.sin(2*np.pi*k/na)*sc_[2]])*r_ for a in range(nt+1) for k in range(na)]);f=[]
                for a in range(nt):
                    for k in range(na):A_=a*na+k;B_=a*na+(k+1)%na;f+=[[A_,B_,A_+na],[B_,B_+na,A_+na]]
                f=N3(f);n_=H.vn(V,f);f=f[:,::-1] if (n_*(V-c)).sum()<0 else f;P.append((V,f,np.tile(N3(W_,'f4'),(len(V),1)),0,col,mat,1.,9.))
            ball(N3([0,y1-.02,backz(neck-3.)-.42]),.13*I,(.62,.64,.52),one_(y1),(1,.55,1),33)
            for sx in(-1,1):   # pearl studs
                e_=BV[(np.sign(BV[:,0])==sx)&(BV[:,1]>ec[1]-1.1*I)&(BV[:,1]<ec[1]-.05)&(np.abs(BV[:,0])>1.27*I)];lob=e_[e_[:,1]<e_[:,1].min()+.10*I];q=lob[np.argmax(np.abs(lob[:,0]))];ball(q+N3([sx*.035*I,.05*I,.02*I]),.088*I,(.96,.94,.90),np.eye(NG)[2])
        if hr=='open':
            # open, waved hair: a full underlayer down the back, locks swept from the parting over the temples, sunglasses pushed up on the head
            I=2*ec[0];BV=t_('body');HB=BV[(BV[:,1]>ec[1]-1.7*I)&(np.abs(BV[:,0])<1.35*I)];TB=BV[(BV[:,1]<neck+1.2)&(np.abs(BV[:,0])<sho+.2)];one_=lambda y_:(lambda h_:np.eye(NG)[2]*h_+np.eye(NG)[1]*(1-h_))(float(clip((y_-(neck-.3))/1.1,0,1)))
            hc=N3([0,ec[1]+.25*I,cenz-.05]);dv=HB-hc;ln_=np.linalg.norm(dv,axis=1);kd_=cKDTree(dv/ln_[:,None])
            def rad(d):   # how far the head reaches in a direction
                d=d/np.linalg.norm(d);dd,j=kd_.query(d,k=8);w=1/(dd+.03)**2;return (ln_[j]*w).sum()/w.sum()
            rg=np.random.default_rng(21);px_=-.05*I;yb=ec[1]-.75*I;ylo=neck-2.35
            backz=lambda x_,y_:(lambda m:(TB[m,2].min() if m.any() else cenz-.8))((np.abs(TB[:,1]-y_)<.22)&(np.abs(TB[:,0]-x_)<.28))
            def path(az,lay,wv,ph,ln=1.,m=24):   # az: degrees from the front where the lock passes ear height; sign gives the side
                sg=1. if az>0 else -1.;a_=abs(az);Q=[];z0=np.interp(a_,[42,75,110,150,180],[.92,.66,.25,-.25,-.55]);A0=np.array([px_*(1 if a_<170 else 0),0,0])
                top_d=N3([px_/I*.6,1.,z0]);
                for i in range(m):
                    t=i/(m-1)*ln
                    if t<.42:
                        u=t/.42;e_=u**.85;th=np.radians(a_);el=np.interp(e_,[0,1],[1.,0.]);sd=N3([sg*math.sin(th),-.62,math.cos(th)]);td=nm(top_d);d=nm(td*(1-e_)+nm(sd)*e_+N3([sg*.42,.18,.16*(a_<95)])*math.sin(math.pi*e_));r_=rad(d)+(.12+.34*math.sin(min(1,u*1.35)*math.pi/2)*(1 if a_<120 else .75)+.07*lay)*I;p=hc+d*r_;last=p
                    else:
                        u=(t-.42)/.58;y_=last[1]+(ylo-last[1])*u;a2=np.radians(a_+(np.clip(168-a_,0,75))*min(1,u*1.5)**.8*.62);wx=np.interp(u,[0,.25,.6,1],[1.0,.99,1.12,1.02]);R0=math.hypot(last[0],last[2]-cenz)
                        x_=sg*math.sin(a2)*R0*wx;bz=backz(x_,min(y_,neck+.05));zf=cenz+math.cos(a2)*R0;gap=.30+.10*lay;z_=zf if y_>neck+.9 else min(zf,bz-gap)
                        k_=clip((neck+1.5-y_)/1.2,0,1);z_=zf*(1-k_)+min(zf,bz-gap)*k_;w_=wv*u**.7
                        p=N3([x_+w_*math.sin(u*9+ph),y_,z_-abs(w_)*.6*(1+math.cos(u*9+ph*1.3))])
                    Q.append(p)
                Q=N3(Q)
                for _ in range(3):Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
                return Q
            def lock(Q,wd,tk,shade,tip=1.,nc=5):
                m=len(Q);V=[];f=[];W=[]
                T_=np.gradient(Q,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9
                for i in range(m):
                    c0=N3([0,min(Q[i][1],hc[1]),cenz-.25]);n=Q[i]-c0;n=n-T_[i]*(n@T_[i]);n=nm(n);S_=np.cross(T_[i],n);t=i/(m-1);w=wd*np.interp(t,[0,.12,.45,.8,1],[.35,.85,1.,.80,.10*tip])
                    for k in range(nc):a=(k/(nc-1)-.5)*2;V.append(Q[i]+S_*w*a+n*tk*(1-abs(a)**2.2)*(1+.25*math.sin(a*7+i*.2))-n*tk*.25);W.append(one_(Q[i][1]))
                for i in range(m-1):
                    for k in range(nc-1):a=i*nc+k;f+=[[a,a+1,a+nc],[a+1,a+nc+1,a+nc]]
                V=N3(V);f=N3(f);P.append((V,f,N3(W,'f4'),0,tuple(N3(HC)*shade),27,1.,6.))
            # underlayer
            nt,na=34,30;V=[];W=[]
            for i in range(nt):
                t=i/(nt-1);y_=ec[1]+.75*I+(ylo+.25-ec[1]-.75*I)*t;wd=np.interp(t,[0,.12,.3,.5,.8,1],[.55,1.02,1.16,1.18,1.12,.62])*I;y1_=min(y_,neck+.05);bz=min(backz(0,y1_),backz(.6*I,y1_),backz(-.6*I,y1_))
                hz_=cenz-np.interp(t,[0,.12,.3],[1.05,1.38,1.42])*I;bk=hz_ if y_>neck+1. else hz_*clip((y_-neck+.2)/1.2,0,1)+(bz-.42)*(1-clip((y_-neck+.2)/1.2,0,1));fr=bk+np.interp(t,[0,.2,.4,.6,1],[.5,.75,.62,.32,.22])*I
                for k in range(na):a=2*np.pi*k/na;V.append((wd*math.cos(a)*(1+.03*math.sin(k*2.3+i*.5)),y_,(bk+fr)/2+(fr-bk)/2*math.sin(a)*(1+.05*math.sin(k*3+i*.4))));W.append(one_(y_))
            shell(V,W,nt,na)
            for sd in(1,-1):
                for a_,l_ in [(q,0) for q in np.linspace(56,176,17)]+[(q,1) for q in np.linspace(48,172,16)]+[(q,2) for q in np.linspace(43,166,11)]+[(q,1.4) for q in((33,38) if sd>0 else(34,39))]:
                    lock(path(sd*(a_+rg.normal(0,1.5)),l_*.8,rg.uniform(.07,.15)*I,rg.uniform(0,6.3),rg.uniform(.90,1.)),I*rg.uniform(.15,.22),I*rg.uniform(.05,.085),rg.uniform(.85,1.25))
            for q in range(26):lock(path(rg.choice([-1,1])*rg.uniform(44,172),2.0+rg.uniform(0,.5),rg.uniform(.05,.14)*I,rg.uniform(0,6.3),rg.uniform(.85,1.05)),I*rg.uniform(.03,.055),I*.02,rg.uniform(1.,1.7),nc=3)
            # sunglasses: a black square frame, dark lenses, arms along the hair
            GZ=hc+nm(N3([0,.80,.92]))*(rad(N3([0,.80,.92]))+.40*I);up=nm(N3([0,.80,-.62]));nn=nm(np.cross((1,0,0),up));nn=nn if nn[2]>0 else -nn;W2=np.eye(NG,dtype='f4')[2]
            def bar(pts,r1,r2,nrm_,closed=False,col=(.035,.035,.04)):
                pts=N3(pts);m=len(pts);V=[];f=[]
                for i in range(m):
                    t=pts[(i+1)%m]-pts[i-1] if closed else pts[min(i+1,m-1)]-pts[max(i-1,0)];t=nm(t);nq=nm(nrm_-t*(nrm_@t));b_=np.cross(t,nq)
                    for k in range(8):a=2*np.pi*k/8+.39;V.append(pts[i]+b_*r1*math.cos(a)+nq*r2*math.sin(a))
                for i in range(m if closed else m-1):
                    for k in range(8):a=i*8+k;b2=i*8+(k+1)%8;c2=((i+1)%m)*8+k;d2=((i+1)%m)*8+(k+1)%8;f+=[[a,b2,c2],[b2,d2,c2]]
                P.append((N3(V),N3(f),np.tile(W2,(len(V),1)),0,col,16,1.,9.))
            cur=lambda x_:-.13*I*(abs(x_)/I)**2
            for sx in(-1,1):
                out=[]
                for t in np.linspace(0,2*np.pi,41)[:-1]:
                    c_,s_=math.cos(t),math.sin(t);x_=.46*I*np.sign(c_)*abs(c_)**.42;y_=.30*I*np.sign(s_)*abs(s_)**.45;x_*=1+.10*y_/(.30*I);X_=sx*(.56*I)+sx*x_;out.append(GZ+N3([X_,0,0])+up*(y_+.03*x_)+nn*cur(X_))
                bar(out,.045*I,.045*I,nn,True);ctr=np.mean(out,0)+nn*.02*I;V=N3(out+[ctr]);P.append((V,N3([[k,(k+1)%40,40] for k in range(40)]),np.tile(W2,(41,1)),0,(.17,.22,.28),16,1.,9.))
                X_=sx*1.06*I;st=GZ+N3([X_,0,0])+up*.20*I+nn*cur(X_);en=N3([sx*1.42*I,hc[1]-.02*I,cenz-.55*I]);md=(st+en)/2+N3([sx*.16*I,.10*I,0]);bar([(1-t)**2*st+2*t*(1-t)*md+t*t*en for t in np.linspace(0,1,14)],.050*I,.022*I,N3([sx,0,0.]))
            bar([GZ+N3([x_*I,0,0])+up*(.11-.35*x_*x_)*I+nn*.02*I for x_ in np.linspace(-.13,.13,7)],.05*I,.045*I,nn)
        if hr in('long','pony'):
            nt,na=(30,28) if hero else (14,12);Y_=np.linspace(ec[1]+(.62 if hr=='long' else .22),neck-2.1,nt);Z_=np.minimum.accumulate(N3(zb(Y_)));Z_=np.convolve(np.pad(Z_,3,mode='edge'),np.ones(7)/7,'valid');vv=[];W=[]
            for i,(y_,z_) in enumerate(zip(Y_,Z_)):
                t=i/(nt-1);w_=np.interp(t,[0,.10,.25,.6,.9,1],[.30,.62,.84,.80,.62,.36] if hr=='long' else [.10,.36,.50,.44,.36,.10]);bo_=np.interp(t,[0,.15,.5,.62,1],[.02,.12,.20,.42,.44] if hr=='long' else [.06,.34,.42,.52,.50]);front=np.interp(t,[0,.22,.45,1],[z_+.25,cenz-.25,z_+.34,z_+.10])
                for k in range(na):
                    a=np.pi*2*k/na;c_=np.sin(a);bk=z_-bo_-.05*np.sin(a*9+i*.12);vv.append((w_*np.cos(a)*(1+.02*np.sin(k*2.1+i*.35)),y_-.10*np.cos(a*3)*(t>.95),front-(front-bk)*c_ if c_>0 else front-.06*c_));q=np.zeros(NG);h_=float(clip((y_-(neck-.5))/1.0,0,1));q[2]=h_;q[1]=1-h_;W.append(q)
            shell(vv,W,nt,na)
        if hr=='bun':
            vv=[];W=[];c0=N3([0,ec[1]-.30,zb([ec[1]-.30])[0]-.22])
            for i in range(9):
                t=np.pi*i/8
                for k in range(12):a=np.pi*2*k/12;vv.append(c0+N3([.40*np.sin(t)*np.cos(a),.36*np.cos(t),.32*np.sin(t)*np.sin(a)])*(1+.05*np.sin(a*3+i)));q=np.zeros(NG);q[2]=1;W.append(q)
            shell(vv,W,9,12)
        if name=='sari' and hr=='open':   # a small gold drop: a bead, a fine chain, a longer bead
            for sx in(-1,1):
                e_=t_('body');e_=e_[(np.sign(e_[:,0])==sx)&(e_[:,1]>ec[1]-.86)&(e_[:,1]<ec[1]-.06)];q=e_[np.argmax(np.abs(e_[:,0])-.35*e_[:,1])];c=q+(-sx*.05,-.10,.42);W1=np.eye(NG,dtype='f4')[2]
                def lat(pr,o,n=10):
                    V=[(o[0]+R_*math.cos(2*math.pi*k/n),o[1]+y_,o[2]+R_*math.sin(2*math.pi*k/n)) for R_,y_ in pr for k in range(n)];f=[]
                    for i in range(len(pr)-1):
                        for k in range(n):a=i*n+k;d=i*n+(k+1)%n;f+=[[a,a+n,d],[d,a+n,d+n]]
                    P.append((N3(V),N3(f),np.tile(W1,(len(V),1)),0,(.95,.74,.36),16,1.,9.))
                lat([(.004,.05),(.036,.030),(.045,0),(.036,-.030),(.004,-.05)],c);lat([(.007,-.04),(.007,-.14)],c);lat([(.004,-.13),(.030,-.155),(.030,-.185),(.004,-.21)],c);lat([(.006,-.20),(.006,-.27)],c);lat([(.004,-.26),(.024,-.30),(.028,-.345),(.004,-.38)],c)
        elif name not in('girl','sari'):
            for sx in(-1,1):
                a=np.linspace(0,2*np.pi,9)[:-1];e=t_('body');e=e[(np.sign(e[:,0])==sx)&(e[:,1]>ec[1]-.86)&(e[:,1]<ec[1]-.06)];q=e[np.argmax(np.abs(e[:,0])-.35*e[:,1])];c=q+(0,-.10,.02);vv=np.concatenate([c+np.stack([.03*np.cos(a),-.02+0*a,.03*np.sin(a)],1),c+np.stack([.07*np.cos(a),-.14+0*a,.07*np.sin(a)],1),[c+(0,.03,0),c+(0,-.15,0)]]);f=[]
                for i in range(8):j=(i+1)%8;f+=[[i,j,8+j],[i,8+j,8+i],[16,j,i],[17,8+i,8+j]]
                W=np.zeros((18,NG),'f4');W[:,2]=1;P.append((vv,N3(f),W,0,(.98,.74,.22),16,1.,9.))
    # --- pack, with lighter copies for the crowd
    sc=b.sc;L=[];first=None
    for tgt in((None,) if hero else (5200,1500,340)):
        tot=sum(len(p[1])**.5*p[7]*30 for p in P);VV=[];FF=[];WW=[];A=[];NN=[];o=0
        for p,f,W,slot,rgb,mat,ao,imp in P:
            if tgt and tgt<400 and mat in(26,16):continue
            if tgt:
                want=max(8,int(tgt*len(f)**.5*imp*30/tot));red=1-want/len(f)
                if red>.03 and len(f)>24:nv,nf=fs.simplify(p.astype('f4'),f.astype('i4'),min(red,.99));_,ix=cKDTree(p).query(nv);p,f,W=nv.astype('f8'),nf,W[ix]
                if not len(f):continue
            p=p*sc;VV.append(p);NN.append(H.vn(p,f));FF.append(f+o);WW.append(W);A.append(np.concatenate([np.broadcast_to(np.asarray(rgb,float),(len(p),3)),np.tile([slot,mat],(len(p),1)),np.broadcast_to(np.asarray(ao,float).reshape(-1,1),(len(p),1))],1));o+=len(p)
        VV,FF,WW,A,NN=map(np.concatenate,(VV,FF,WW,A,NN));s=float(np.abs(VV).max())*1.0001;print(name,len(VV),[(p[5],len(p[0])) for p in P]) if hero else 0;assert len(VV)<65536;L.append((packp(VV,s,NN,WW,A[:,:3],A[:,3],A[:,4],A[:,5]),FF,s))
        if first is None:first=(VV,WW,FF,NN,A)
    lw=low*sc;ft=first[0][:,1]<lw+.35;gP,gW=first[0][ft],first[1][ft];clp={}
    seat=.90 if name=='man' else .86 if fem else .885
    CL=[('idle',12),('walk',32),('run',28),('wave',12),('jump',8),('cyc',24),('cyl',24),('cyr',24),('cst',2),('phone',4),('drv',9),('bar',9)] if hero else [('walk',16),('idle',8),('talk',8),('phone',4),('cheer',8),('sit',4),('lie',1),('drive',1)]+([('bar',1)] if name=='lungi' else [])+([('cyc',12)] if name in('tee','shirt','shorts','salwar') else [])
    for cn,n in CL:
        clp[cn]=[len(PAL),n]
        for k in range(n):
            u=k/n
            if cn[:2]=='cy':PAL.append(ride(b,u,dict(cyc=0,cyl=.30,cyr=-.30)[cn],seat));continue
            if cn in('drv','bar'):PAL.append(drivecar(b,k/4-1 if n>1 else 0.,cn=='bar'));continue
            if cn=='cst':PAL.append(ride(b,.12,.12,seat,1));continue
            if cn in('walk','run'):PAL.append(gait(b,u,cn=='run',fem));continue
            p=dict(idle=lambda:idle(u,fem),wave=lambda:wave(u),jump=lambda:jump(u),phone=lambda:phone(u,fem),talk=lambda:talk(u,fem),cheer=lambda:cheer(u),sit=lambda:sit(u,fem),lie=lambda:lie(u),drive=lambda:drive(u))[cn]();o=b.pose(p)
            if cn in('idle','wave','phone','talk','cheer'):o[:,1,3]-=skin(o,gP,gW)[:,1].min()
            else:o[:,1,3]-=lw-.015
            PAL.append(o)
    push(name,L,clip=clp,eye=[round(float(ec[0]*sc),4),round(float(ec[1]*sc),4)],face=[round(float(-.9*sc),4),round(float((top-2.45+(.42 if name=='sari' else 0))*sc),4),round(float(1.8*sc),4)],h=h,low=round(float(lw),4),seat=seat,ws=round(stride(b),3),rs=round(stride(b,1),3),skin=SKIN.get(name,BASE),hem=round(float(hem*sc-lw),3))
    im=paint(name,top,ec,my,fem,kid,face,768 if hero else 400) if name not in('sari','arif') else akh_photo(top,ec,my,1024,sc,v,n_b) if name=='sari' else arif_paint(top,ec,my,1024)
    if name=='sari':
        T=Image.new('RGB',(2048,1024));T.paste(im,(0,0));p=prints();T.paste(p[0].resize((1024,512),3),(1024,0));T.paste(p[1].resize((1024,512),3),(1024,512));im=T
    if hero:im.save(f'/home/claude/kuakata-game/kuakata/{name}.jpg',quality=92)
    else:TILE[name]=im
    return first,b
def prints():   # four pictures: sage linen, the worked front of the kameez, the white dupatta with sprigs, its floral border and a strip of lace
    PI2=2*math.pi;WH=(.965,.955,.925);SG=(.545,.575,.455);LG=(.53,.58,.36);DG=(.40,.46,.27);GO=(.80,.66,.36);n=512;R=np.random.default_rng(3)
    lin=np.ones((n,n,3))*SG;fx=cv2.GaussianBlur(np.tile(R.normal(size=(n,n)),(3,3)),(0,0),sigmaX=9,sigmaY=.7)[n:2*n,n:2*n];fy=cv2.GaussianBlur(np.tile(R.normal(size=(n,n)),(3,3)),(0,0),sigmaX=.7,sigmaY=9)[n:2*n,n:2*n];lin=lin*(1+.075*(fx/fx.std()+fy/fy.std())[...,None]*.6);lin=np.clip(lin,0,1)
    def surf(bg,draw,ss_=3):
        s=C.ImageSurface(C.FORMAT_ARGB32,n*ss_,n*ss_);c=C.Context(s);c.scale(ss_,ss_);c.set_line_join(C.LINE_JOIN_ROUND);c.set_line_cap(C.LINE_CAP_ROUND);draw(c);a=np.frombuffer(s.get_data(),'u1').reshape(n*ss_,n*ss_,4).astype('f4')/255;a=cv2.resize(a,(n,n),interpolation=cv2.INTER_AREA);return bg*(1-a[...,3:])+a[...,2::-1]
    def flower(c,x,y,r,asp=1.):   # a white scalloped flower with a sequin
        c.save();c.translate(x,y);c.scale(asp,1)
        for k in range(9):c.arc(r*.66*math.cos(k*PI2/9),r*.66*math.sin(k*PI2/9),r*.36,0,7);c.set_source_rgb(*WH);c.fill()
        c.arc(0,0,r*.72,0,7);c.fill()
        c.set_source_rgba(.62,.62,.55,.75);c.set_line_width(r*.05)
        for k in range(18):a=k*PI2/18;c.move_to(r*.46*math.cos(a),r*.46*math.sin(a));c.line_to(r*.84*math.cos(a),r*.84*math.sin(a));c.stroke()
        c.arc(0,0,r*.40,0,7);c.set_source_rgb(.60,.60,.42);c.fill();c.arc(0,0,r*.25,0,7);c.set_source_rgb(.36,.44,.30);c.fill_preserve();c.set_source_rgb(.84,.74,.45);c.set_line_width(r*.09);c.stroke();c.arc(-r*.07,-r*.07,r*.08,0,7);c.set_source_rgb(.85,.95,.9);c.fill();c.restore()
    def loops(c,x,y,a,q,asp=1.):   # small open leaves in cord
        c.save();c.translate(x,y);c.scale(asp,1);c.rotate(a);c.set_source_rgb(*WH);c.set_line_width(q*.16)
        for t in(-.95,0,.95):c.save();c.rotate(t);c.move_to(0,0);c.curve_to(q*.4,-q*.42,q,-q*.34,q*1.05,0);c.curve_to(q,q*.34,q*.4,q*.42,0,0);c.stroke();c.restore()
        c.restore()
    A=.5   # the panel is twice as tall as wide on the cloth: x is squeezed back by this much
    def panel(c):
        px=lambda x,y:((x/.17*.5+.5)*n,(1.36-y)/.68*n);u=n/.68   # metres on the body to the picture; round things are widened by 2
        def vine(pts,w=1.5):
            c.set_source_rgb(*WH);c.set_line_width(w);P_=[px(*p) for p in pts];c.move_to(*P_[0])
            for i in range(1,len(P_)):
                a,b=P_[i-1],P_[i];c.curve_to(a[0],(a[1]+b[1])/2,b[0],(a[1]+b[1])/2,*b)
            c.stroke()
        for sx in(-1,1):
            V=[(.055*sx,1.285),(.085*sx,1.20),(.118*sx,1.11),(.128*sx,1.02),(.105*sx,.94)]+([(.080*sx,.86),(.092*sx,.78),(.070*sx,.715)] if sx>0 else [(.112*sx,.88)]);vine(V);vine([(.02*sx,1.235),(.045*sx,1.15),(.06*sx,1.06),(.045*sx,.99)])
            for (x,y),r in zip([(.062,1.262),(.090,1.205),(.112,1.135),(.130,1.065),(.122,.995),(.104,.945)]+([(.078,.872),(.100,.800),(.066,.755)] if sx>0 else [(.113,.895)]),[.013,.017,.018,.019,.018,.015,.018,.019,.015]):X,Y=px(x*sx,y);flower(c,X,Y,r*u,2.)
            for (x,y),r in(((.032,1.195),.014),((.054,1.115),.016),((.060,1.045),.015),((.040,.985),.012)):X,Y=px(x*sx,y);flower(c,X,Y,r*u,2.)
            for x,y,a in((.075,1.235,2.6),(.112,1.17,-.4),(.098,1.09,2.8),(.150,1.03,.3),(.105,1.03,2.6),(.140,.96,.6),(.085,.95,2.7),(.030,1.15,2.4),(.075,1.075,.2),(.040,1.02,2.2),(.030,.965,1.5))+(((.100,.90,.2),(.062,.835,2.6),(.112,.835,-.2),(.085,.735,.6),(.066,.705,1.57)) if sx>0 else ((.105,.86,1.57),)):X,Y=px(x*sx,y);loops(c,X,Y,a if sx>0 else math.pi-a,.013*u,2.)
    def leaf(c,x,y,a,q,col):c.save();c.translate(x,y);c.rotate(a);c.move_to(0,0);c.curve_to(q*.3,-q*.42,q*.8,-q*.30,q,0);c.curve_to(q*.8,q*.30,q*.3,q*.42,0,0);c.set_source_rgb(*col);c.fill_preserve();c.set_source_rgb(*DG);c.set_line_width(1.1);c.stroke();c.move_to(q*.08,0);c.line_to(q*.9,0);c.stroke();c.restore()
    def wrap2(c,f,x,y):
        for dx in(-n,0,n):
            for dy in(-n,0,n):c.save();c.translate(x+dx,y+dy);f();c.restore()
    def body(c):
        for x,y,a in((90,110,.5),(340,60,2.2),(230,300,1.1),(450,330,.1),(80,420,2.7),(330,470,-.6)):
            def f():
                c.rotate(a);c.set_source_rgb(*DG);c.set_line_width(1.8);c.move_to(-34,8);c.curve_to(-10,-10,16,-8,40,4);c.stroke()
                for q,s_ in((-26,1),(-10,-1),(8,1),(24,-1)):leaf(c,q,-2,s_*.95,20,LG)
                leaf(c,40,4,.2,20,LG)
            wrap2(c,f,x,y)
    def strip(c):
        # upper half: the floral border of the dupatta (its outer edge is the lower side); lower half: lace
        c.save();c.rectangle(0,0,n,n/2);c.clip()
        c.set_source_rgb(*GO);c.set_line_width(2.4)
        for y in(14,24):c.move_to(0,y);c.line_to(n,y);c.stroke()
        c.rectangle(0,240,n,6);c.fill()
        c.set_source_rgb(*DG);c.set_line_width(2.6);c.move_to(-10,140)
        for i in range(5):c.curve_to(i*128+22,140-(70 if i%2 else -70),i*128+86,140-(70 if i%2 else -70),i*128+118,140)
        c.stroke();R1=np.random.default_rng(11)
        for i in range(-1,3):
            for x,y,q in((60,175,34),(190,100,31),(120,120,20),(250,190,24)):
                X=x+i*256
                for k in range(6):
                    a=k*PI2/6+x;c.save();c.translate(X,y);c.rotate(a);c.arc(q*.52,0,q*.40,0,7);c.set_source_rgb(*[v*(1.0 if k%2 else .90) for v in LG]);c.fill_preserve();c.set_source_rgb(*DG);c.set_line_width(1.3);c.stroke();c.restore()
                c.arc(X,y,q*.24,0,7);c.set_source_rgb(.86,.82,.58);c.fill()
                for k in range(7):a=k*PI2/7+.4+x*.1;leaf(c,X+q*1.0*math.cos(a),y+q*1.0*math.sin(a),a+.4,q*.85,LG if k%2 else (.62,.66,.46))
        for k in range(150):x=R1.uniform(0,n);y=R1.uniform(40,232);c.arc(x,y,R1.uniform(1,2.6),0,7);c.set_source_rgba(*DG,.6);c.fill()
        c.restore();c.save();c.translate(0,n/2);c.rectangle(0,0,n,n/2);c.clip();c.set_source_rgb(.90,.885,.84);c.paint();c.set_source_rgb(*WH)
        for i in range(-1,9):
            for q in(0,1):c.arc(i*64+32,70+q*116,30,0,7);c.set_line_width(12);c.stroke();c.arc(i*64+32,70+q*116,9,0,7);c.fill()
            c.arc(i*64,128,13,0,7);c.fill()
        c.rectangle(0,0,n,22);c.fill();c.rectangle(0,234,n,22);c.fill();c.set_source_rgba(*SG,.8)
        for i in range(32):c.arc(i*16+8,11,3.2,0,7);c.fill();c.arc(i*16+8,245,3.2,0,7);c.fill()
        c.restore()
    wh=np.ones((n,n,3))*WH;w=cv2.GaussianBlur(R.normal(size=(n,n)),(0,0),.8);wh=np.clip(wh*(1+.018*w[...,None]),0,1)
    B=surf(lin,panel);Cc=surf(wh,body);Dd=surf(wh,strip);im=lambda a:Image.fromarray((np.clip(a,0,1)*255).astype('u1'));return [im(np.concatenate(q,1)) for q in((lin,B),(Cc,Dd))]
def paint(name,top,ec,my0,fem,kid,o,N):
    bw=o.get('brow',1.)
    s=C.ImageSurface(C.FORMAT_ARGB32,N,N);c=C.Context(s);c.scale(N/1.8,-N/1.8);c.translate(.9,-(top-2.45)-1.8);sk=N3(SKIN.get(name,BASE));rgb=lambda q,a=1.:c.set_source_rgba(*np.clip(q,0,1),a);rgb(sk);c.paint()
    ey=float(ec[1]);D=.614 if fem else .721;kx,ky=float(ec[0])/.29,(ey-my0)/D;c.translate(0,ey);c.scale(kx,ky);c.translate(0,-ey);ex=.29;my=ey-D;brow=ey+.13;R=np.random.default_rng(len(name)*7+ord(name[0]))
    def soft(x,y,rx,ry,col,a):
        c.save();c.translate(x,y);c.scale(rx,ry);g=C.RadialGradient(0,0,0,0,0,1);g.add_color_stop_rgba(0,*col,a);g.add_color_stop_rgba(.5,*col,a*.55);g.add_color_stop_rgba(1,*col,0);c.set_source(g);c.arc(0,0,1,0,7);c.fill();c.restore()
    red=np.clip(sk*(1.10,.82,.76),0,1)
    for q in(-1,1):soft(q*.40,ey-.42,.26,.22,red,.34*(1+.35*o.get('rosy',0)) if fem or kid else .20);soft(q*ex,ey+.02,.24,.15,sk*(.74,.67,.66),.50 if fem else .40);soft(q*ex,ey-.13,.18,.07,sk*(.84,.78,.78),.35)
    soft(0,ey-.42,.10,.12,red,.22);soft(0,ey-.05,.05,.32,np.minimum(sk*1.18,1),.38);soft(0,brow+.28,.42,.24,np.minimum(sk*1.08,1),.38);soft(0,my-.24,.22,.07,sk*.8,.30);soft(-.115,ey-.475,.055,.03,sk*.45,.55);soft(.115,ey-.475,.055,.03,sk*.45,.55)
    if o.get('old'):
        for q in(-1,1):
            rgb(sk*.6,.45);c.set_line_width(.011);c.move_to(q*.16,ey-.42);c.curve_to(q*.26,ey-.52,q*.31,ey-.62,q*.30,ey-.76);c.stroke()
        for k in range(3):rgb(sk*.68,.30);c.set_line_width(.009);c.move_to(-.32,brow+.20+k*.09);c.curve_to(-.1,brow+.23+k*.09,.1,brow+.23+k*.09,.32,brow+.20+k*.09);c.stroke()
    bd=o.get('beard',0);hc=(.10,.075,.065) if not o.get('old') else (.30,.28,.27)
    if bd:
        soft(0,my-.12,.50,.40,(.22,.17,.15),min(.34,.26*bd));c.set_line_width(.0055)
        for _ in range(int(3600*bd)):
            a=R.uniform(0,np.pi);q=R.uniform(.52,1.10);x=.50*q*np.cos(a);y=my+.18-.72*q*np.sin(a)
            if abs(x)<.27 and y>my-.13 or y>my+.14+.3*max(0,abs(x)-.40):continue
            rgb(hc,.26 if bd<1.5 else .5);c.move_to(x,y);c.line_to(x+R.normal()*.012,y-.035-.02*(bd>1.5));c.stroke()
    for _ in range(int(1500*o.get('mous',0))):
        x=R.uniform(-.27,.27);y=my+.095+.055*(1-(x/.27)**2)+R.normal()*.018;rgb(hc,.60);c.set_line_width(.0055);c.move_to(x,y);c.line_to(x+.05*np.sign(x)*abs(x)/.27+R.normal()*.01,y-.05);c.stroke()
    up,lo,w=((my+.066,my-.112,.215) if fem else (my+.060,my-.100,.222));col=N3(o.get('lip',sk*(.90,.66,.62)))
    c.move_to(-w,my);c.curve_to(-w*.6,up*.6+my*.4,-w*.3,up+.012,-.035,up);c.line_to(0,up-.014);c.line_to(.035,up);c.curve_to(w*.3,up+.012,w*.6,up*.6+my*.4,w,my);c.curve_to(w*.55,lo+.01,w*.3,lo,0,lo);c.curve_to(-w*.3,lo,-w*.55,lo+.01,-w,my);rgb(col,.85 if fem else .72);c.fill()
    soft(0,my-.062,.10,.028,np.minimum(col*1.45+.08,1),.5);rgb(col*.35,.8);c.set_line_width(.012);c.move_to(-w*.98,my+.002);c.curve_to(-w*.4,my-.010,w*.4,my-.010,w*.98,my+.002);c.stroke()
    for q in(-1,1):
        by=ey+(.125 if fem else .137);x0,x1=.11,.49
        for _ in range(int((420 if fem else 760)*(.7 if kid else 1)*bw)):
            t=R.random();x=x0+(x1-x0)*t;arc=(.045 if fem else .035)*math.sin(min(1,t*1.45)*math.pi*.62)-(.06 if fem else .05)*max(0,t-.68)/.32;th=(.022 if fem else .040)*(1-.65*t)*(1+.45*(bw-1));y=by+.009*(1-t)**2+arc+R.normal()*th*.45;rgb(hc if o.get('old') else (.085,.06,.055),.52);c.set_line_width(.0075);c.move_to(q*x,y-.01);c.line_to(q*(x+.035),y+.012-.02*t);c.stroke()
        rgb((.05,.035,.035),.92);c.set_line_width(.022 if fem else .013);W_=.128;c.move_to(q*(ex-W_),ey-.012);c.curve_to(q*(ex-W_*.45),ey+.062,q*(ex+W_*.35),ey+.066,q*(ex+W_+(.03 if fem else 0)),ey+(.014 if fem else -.002));c.stroke();c.set_line_width(.010 if fem else .006);rgb((.06,.04,.04),.6);c.move_to(q*(ex-W_*.8),ey-.03);c.curve_to(q*(ex-W_*.3),ey-.056,q*(ex+W_*.4),ey-.055,q*(ex+W_),ey-.002);c.stroke()
        rgb(sk*.62,.5);c.set_line_width(.010);c.move_to(q*(ex-W_),ey+.02);c.curve_to(q*(ex-W_*.4),ey+.105,q*(ex+W_*.5),ey+.105,q*(ex+W_+.02),ey+.03);c.stroke()
    if o.get('kohl'):
        for q in(-1,1):rgb((.07,.045,.045),.80);c.set_line_width(.013);c.move_to(q*(ex-.115),ey-.026);c.curve_to(q*(ex-.04),ey-.060,q*(ex+.05),ey-.058,q*(ex+.142),ey+.004);c.stroke();soft(q*ex,ey+.075,.17,.05,N3((.62,.33,.33)),.45)
    if o.get('dot'):rgb((.05,.03,.03));c.arc(0,brow+.012,.0135,0,7);c.fill()
    if o.get('teep'):rgb((.70,.05,.10));c.arc(0,brow+.05,.024,0,7);c.fill()
    a=np.frombuffer(s.get_data(),'u1').reshape(N,N,4)[...,2::-1].astype('f4')/255;n=cv2.GaussianBlur(np.random.default_rng(5).normal(size=(N,N)),(0,0),1.1);a=a*(1+.05*n[...,None]);yy,xx=np.mgrid[:N,:N]/(N-1.);d=np.minimum(np.minimum(xx,1-xx),np.minimum(yy,1-yy));k=np.clip(d/.10,0,1)[...,None];a=a*k+sk*(1-k);return Image.fromarray((np.clip(a,0,1)*255).astype('u1'))
def akh_paint(top,ec,my0,N):   # her face, painted by hand from the front; units: eye centres at x = +-.29
    sk=N3(SKIN['sari']);S_=N/1.8;ey=float(ec[1]);k=float(ec[0])/.29;my=-(ey-my0)/k;yy,xx=np.mgrid[:N,:N];X=((xx+.5)/S_-.9)/k;Y=((top-2.45)+1.8-(yy+.5)/S_-ey)/k;A=np.ones((N,N,3))*sk;R=np.random.default_rng(4)
    ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1));ga=lambda x,y,rx,ry:np.exp(-((X-x)/rx)**2-((Y-y)/ry)**2)
    def mix(m,col,a=1.):A[:]=A*(1-m[...,None]*a)+N3(col)*m[...,None]*a
    def sym(f):return f(1)+f(-1)
    mix(sym(lambda q:ga(q*.66,-.30,.17,.75)),sk*(.80,.72,.69),.25);mix(ga(0,.42,.42,.24),np.minimum(sk*(1.12,1.13,1.13),1),.6)            # shade at the sides, light forehead
    mix(sym(lambda q:ga(q*.46,-.27,.20,.15)),(.82,.48,.41),.42);mix(sym(lambda q:ga(q*.42,-.13,.15,.07)),(.93,.74,.64),.40)                 # blush, cheekbone
    mix(ga(0,-.14,.036,.22),(.93,.75,.65),.55);mix(sym(lambda q:ga(q*.090,-.12,.035,.17)),sk*(.74,.62,.58),.45);mix(ga(0,-.29,.085,.065),(.86,.50,.40),.45);mix(ga(0,-.275,.03,.028),(1,.84,.76),.45)   # nose
    mix(sym(lambda q:ga(q*.150,-.335,.030,.055)),sk*(.62,.48,.44),.50);mix(sym(lambda q:ga(q*.068,-.385,.034,.013)),(.22,.11,.09),.85);mix(ga(0,-.41,.12,.022),sk*(.66,.54,.50),.45)
    mix(sym(lambda q:np.exp(-((np.abs(X-q*(.185+.10*np.clip((-.34-Y)/.25,0,1)))/.022)**2))*ss(-.62,-.48,Y)*ss(-.33,-.40,Y)),sk*(.74,.62,.58),.22)          # fold from nose to mouth
    mix(sym(lambda q:ga(q*.29,.055,.17,.060)),(.66,.42,.38),.55);mix(sym(lambda q:ga(q*.42,.05,.08,.06)),(.42,.26,.25),.40);mix(sym(lambda q:ga(q*.28,-.095,.14,.045)),sk*(.76,.64,.60),.40);mix(sym(lambda q:ga(q*.32,.125,.12,.025)),(.92,.74,.64),.35)   # lids
    # mouth: wide, closed, flat bow, mauve
    w=.240;u=np.clip(np.abs(X)/w,0,1);ln=my+.004-.012*np.cos(u*math.pi)*.5+.012*u**3;up=ln+.092*(1-u**2.2)**.8*(1-.16*np.exp(-(X/.035)**2))+.0;lo=ln-.078*(1-u**2.4)**.75;e=.008;ins=ss(1.0,.965,np.abs(X)/w)
    mu=ss(up+e,up-e,Y)*ss(ln-e,ln+e,Y)*ins;ml=ss(lo-e,lo+e,Y)*ss(ln+e,ln-e,Y)*ins;mix(ga(0,my-.125,.15,.030),sk*(.66,.52,.49),.55);mix(ga(0,my-.24,.13,.06),np.minimum(sk*1.08,1),.35)
    mix(mu,(.56,.32,.33),.94);mix(ml,(.69,.41,.41),.95);mix(ml*ga(0,my-.050,.10,.016),(.78,.52,.51),.45);mix(np.exp(-((Y-ln)/.009)**2)*ss(1.06,.95,np.abs(X)/w),(.27,.12,.13),.90);mix(sym(lambda q:ga(q*.252,my+.006,.022,.020)),sk*(.60,.46,.43),.55)
    A[:]=np.clip(A,0,1);s=C.ImageSurface(C.FORMAT_ARGB32,N,N);c=C.Context(s);B_=np.zeros((N,N,4),'u1');B_[...,:3]=(A[...,::-1]*255);B_[...,3]=255;T0=C.ImageSurface.create_for_data(bytearray(B_.tobytes()),C.FORMAT_ARGB32,N,N);c.set_source_surface(T0);c.paint();c.scale(S_,-S_);c.translate(.9,-(top-2.45)-1.8);c.translate(0,ey);c.scale(k,k);c.set_line_cap(C.LINE_CAP_ROUND);rgb=lambda q,a=1.:c.set_source_rgba(*q,a)
    for q in(-1,1):
        # brow: full, soft, greyish brown; thick inside, a low arch, a thin tail
        cy=lambda t:.118+np.interp(t,[0,.25,.62,.80,1],[.020,.038,.060,.050,.012]);th=lambda t:np.interp(t,[0,.08,.5,.8,1],[.022,.034,.032,.020,.005]);xb=lambda t:.090+.415*t
        for a_,g in((.30,1.25),(.34,.95)):
            t=np.linspace(0,1,40);c.move_to(q*xb(0),cy(0)-th(0)*g)
            for u_ in t:c.line_to(q*xb(u_),cy(u_)+th(u_)*g)
            for u_ in t[::-1]:c.line_to(q*xb(u_),cy(u_)-th(u_)*g)
            c.close_path();rgb((.235,.175,.155),a_);c.fill()
        for _ in range(620):
            t=R.random();o=R.uniform(-1,1);x=xb(t);y=cy(t)+o*th(t);sl=np.interp(t,[0,.2,.6,1],[1.2,.55,.10,-.35])-.25*o;l=.030*(1-.35*t);rgb((.17,.125,.115),.34);c.set_line_width(.0052);c.move_to(q*x,y);c.line_to(q*(x+l*math.cos(sl)),y+l*math.sin(sl));c.stroke()
        # upper lash line with a short wing, thin line under the eye, crease of the lid
        W_=.128;ex=.29
        for lw,a_ in((.026,.55),(.015,.95)):rgb((.06,.04,.045),a_);c.set_line_width(lw);c.move_to(q*(ex-W_-.004),-.018);c.curve_to(q*(ex-W_*.5),.040,q*(ex+W_*.35),.050,q*(ex+W_+.028),.012);c.stroke()
        rgb((.10,.065,.065),.60);c.set_line_width(.009);c.move_to(q*(ex-W_*.75),-.038);c.curve_to(q*(ex-W_*.25),-.060,q*(ex+W_*.45),-.054,q*(ex+W_+.012),-.002);c.stroke()
        rgb((.40,.24,.22),.55);c.set_line_width(.009);c.move_to(q*(ex-W_),.022);c.curve_to(q*(ex-W_*.4),.090,q*(ex+W_*.5),.094,q*(ex+W_+.02),.034);c.stroke()
    rgb((.05,.03,.03));c.arc(0,.150,.0125,0,7);c.fill()
    rgb((.30,.17,.14),.8);c.arc(.40,-.47,.006,0,7);c.fill()
    a=np.frombuffer(s.get_data(),'u1').reshape(N,N,4)[...,2::-1].astype('f4')/255;n=cv2.GaussianBlur(np.random.default_rng(5).normal(size=(N,N)),(0,0),1.1);a=a*(1+.035*n[...,None]);yy,xx=yy/(N-1.),xx/(N-1.);d=np.minimum(np.minimum(xx,1-xx),np.minimum(yy,1-yy));m=np.clip(d/.10,0,1)[...,None];a=a*m+sk*(1-m);return Image.fromarray((np.clip(a,0,1)*255).astype('u1'))
def akh_photo(top,ec,my0,N,sc,v,vn):   # the photograph laid on the front of the head by matching points, its light evened out
    import akhface;return akhface.make(top,ec,my0,N,sc,SKIN['sari'],v,F['body'],vn)
def arif_paint(top,ec,my0,N):   # his face, painted by hand after the photograph; unit: the distance between the eyes, so the eyes stand at x = +-.5
    N=1536;sk=N3(SKIN['arif']);S_=N/1.8;ey=float(ec[1]);k=float(ec[0])*2;yy,xx=np.mgrid[:N,:N];X=((xx+.5)/S_-.9)/k;Y=((top-2.45)+1.8-(yy+.5)/S_-ey)/k;A=np.ones((N,N,3))*sk;R=np.random.default_rng(9);aX=np.abs(X)
    ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1));ga=lambda x,y,rx,ry:np.exp(-((X-x)/rx)**2-((Y-y)/ry)**2);g2=lambda x,y,rx,ry:np.exp(-((aX-x)/rx)**2-((Y-y)/ry)**2)
    def mix(m,col,a=1.):A[:]=A*(1-m[...,None]*a)+N3(col)*m[...,None]*a
    hi=np.minimum(sk*(1.22,1.24,1.27),1);dk=sk*(.60,.52,.48);dd=sk*(.36,.27,.24)
    mix(ga(0,.62,.75,.36),hi,.40);mix(g2(.55,-.36,.26,.16),hi,.50);mix(ss(.72,1.02,aX)*ss(.80,.10,Y),sk*(.80,.72,.68),.50);mix(g2(.62,-.66,.20,.18),sk*(1.02,.86,.78),.5)
    mix(ga(0,-.14,.055,.32),hi,.65);mix(ga(0,-.47,.10,.075),hi*1.06,.80);mix(g2(.20,-.10,.055,.24),dk,.45);mix(g2(.315,-.50,.035,.10),dk,.70);mix(g2(.34,-.62,.05,.05),dk,.45);mix(g2(.155,-.635,.075,.026),(.10,.05,.04),.95);mix(ga(0,-.68,.20,.030),dk,.60)
    # hollow of the eye, dark circles, creases of the lids
    mix(g2(.44,.14,.30,.085),dk,.62);mix(g2(.27,.02,.085,.12),dd,.55);mix(g2(.46,-.135,.25,.070),dk,.95);mix(g2(.36,-.19,.16,.050),dk,.45);mix(g2(.50,-.25,.20,.020),dk,.18);mix(g2(.80,.0,.07,.09),dk,.25)
    mix(ga(-.02,.26,.07,.08),dk,.30);mix(np.exp(-((aX-.075)/.014)**2)*np.exp(-((Y-.30)/.09)**2),dk,.36)
    for h_ in(.52,.62,.73):mix(np.exp(-((Y-h_-.03*np.cos(X*3))/.012)**2)*ss(.75,.4,aX),dk,.10)
    hc=N3([.050,.040,.038])
    T=np.interp(aX,[0,.18,.32,.45,.58,.70,.82,.95,1.2],[-1.42,-1.42,-1.40,-1.34,-1.24,-1.14,-1.06,-1.03,-1.0]);bd=ss(-.05,.10,T-Y)*ss(-1.95,-1.78,Y);mix(bd,hc*2.6,.50)
    mt=np.interp(aX,[0,.05,.2,.35,.45,.55,.62],[-.735,-.70,-.685,-.71,-.76,-.86,-1.0]);mb=np.interp(aX,[0,.2,.36,.44,.50,.58],[-.925,-.915,-.91,-.97,-1.13,-1.22]);ms_=ss(-.02,.03,mt-Y)*ss(-.02,.03,Y-mb)*ss(.66,.58,aX);mix(ms_,hc*1.6,.72)
    sp_=ss(-.03,.03,np.interp(Y,[-1.36,-1.24,-1.19],[.02,.10,.17])-aX)*ss(-1.38,-1.32,Y)*ss(-1.17,-1.20,Y);mix(sp_,hc*1.6,.70)
    w=.385;u=np.clip(aX/w,0,1);ln=-.998+.045*u**2+.012*np.exp(-(X/.05)**2)*-1;up=ln+.112*(1-u**2.0)**.85*(1-.12*np.exp(-(X/.05)**2));lo=ln-.175*(1-u**2.2)**.80;e=.014;ins=ss(1.,.94,aX/w);mu=ss(up+e,up-e,Y)*ss(ln-e,ln+e,Y)*ins;ml=ss(lo-e,lo+e,Y)*ss(ln+e,ln-e,Y)*ins
    mix(ga(0,-1.215,.24,.035),dk,.55);mix(mu,(.40,.235,.205),.92);mix(ml,(.60,.375,.345),.95);mix(ml*ga(0,-1.075,.20,.040),(.80,.60,.57),.60);mix(np.exp(-((Y-ln)/.013)**2)*ss(1.10,.95,aX/w),(.15,.07,.06),.92);mix(g2(.405,-.985,.035,.035),dk,.7)
    A[:]=np.clip(A,0,1);B_=np.zeros((N,N,4),'u1');B_[...,:3]=(A[...,::-1]*255);B_[...,3]=255;s=C.ImageSurface(C.FORMAT_ARGB32,N,N);c=C.Context(s);T0=C.ImageSurface.create_for_data(bytearray(B_.tobytes()),C.FORMAT_ARGB32,N,N);c.set_source_surface(T0);c.paint();c.scale(S_,-S_);c.translate(.9,-(top-2.45)-1.8);c.translate(0,ey);c.scale(k,k);c.set_line_cap(C.LINE_CAP_ROUND);rgb=lambda q,a=1.:c.set_source_rgba(*q,a)
    def hair(x,y,an,l,w_,a,q=1.):
        b=R.uniform(-.5,.5);x2,y2=x+l*math.cos(an),y+l*math.sin(an);rgb(hc*R.uniform(.6,1.9)*q,a);c.set_line_width(w_);c.move_to(x,y);c.curve_to(x+l*.4*math.cos(an+b),y+l*.4*math.sin(an+b),x+l*.75*math.cos(an+b*.4),y+l*.75*math.sin(an+b*.4),x2,y2);c.stroke()
    at=lambda M,x,y:M[min(N-1,max(0,int(((top-2.45)+1.8-ey-y*k)*S_))),min(N-1,max(0,int((x*k+.9)*S_)))]
    for M,n,bx,l_,an_ in((bd,15000,(-1.25,1.25,-2.1,-.35),.085,lambda x,y:-math.pi/2+x*.55),(ms_,4200,(-.66,.66,-1.24,-.66),.095,lambda x,y:-math.pi/2+np.sign(x)*(.35+1.0*min(abs(x)/.35,1)*(1 if y>-.92 else .3))),(sp_,420,(-.2,.2,-1.38,-1.16),.08,lambda x,y:-math.pi/2+x*1.2)):
        for _ in range(n):
            x,y=R.uniform(bx[0],bx[1]),R.uniform(bx[2],bx[3])
            if at(M,x,y)<R.uniform(.12,.75):continue
            hair(x,y,an_(x,y)+R.normal(0,.28),l_*R.uniform(.6,1.25),.0075,.62)
    for _ in range(420):   # thin hair where the moustache meets the beard, and stray ones on the cheek
        q=1 if R.random()<.5 else -1;x=q*R.uniform(.50,.80);y=np.interp(abs(x),[.5,.8],[-1.24,-1.0])+R.normal(0,.07);hair(x,y,-math.pi/2+q*.3+R.normal(0,.3),R.uniform(.04,.08),.006,.42)
    # brows: thick and straight, lifted a little to the outside, his left one a little higher
    for q in(-1,1):
        up_=.035 if q>0 else 0.;xb=lambda t:.135+.72*t;lo_=lambda t:np.interp(t,[0,.12,.5,.8,1],[.215,.185,.215,.240,.215])+up_*t;hi_=lambda t:np.interp(t,[0,.1,.4,.66,.85,1],[.225,.265,.340,.375,.315,.225])+up_*t;t=np.linspace(0,1,50)
        for a_,g in((.20,.018),(.42,.0)):
            c.move_to(q*xb(0),lo_(0)-g)
            for u_ in t:c.line_to(q*xb(u_),hi_(u_)+g)
            for u_ in t[::-1]:c.line_to(q*xb(u_),lo_(u_)-g)
            c.close_path();rgb(hc*2.2,a_*.62);c.fill()
        for _ in range(1150):
            t=R.random()**.9;o=R.random();x=xb(t);y=lo_(t)+(hi_(t)-lo_(t))*o;an=np.interp(t,[0,.15,.5,1],[1.35,.75,.25,-.28])-.55*(o-.4);hair(q*x,y,an if q>0 else math.pi-an,R.uniform(.055,.095)*(1-.35*t),.0068,.55)
        W_=.225;ex=.49;rgb((.05,.032,.03),.92);c.set_line_width(.024);c.move_to(q*(ex-W_),-.035);c.curve_to(q*(ex-W_*.5),.095,q*(ex+W_*.35),.110,q*(ex+W_+.015),-.005);c.stroke()
        rgb((.10,.06,.055),.55);c.set_line_width(.013);c.move_to(q*(ex-W_*.8),-.065);c.curve_to(q*(ex-W_*.25),-.108,q*(ex+W_*.45),-.098,q*(ex+W_),-.012);c.stroke()
        rgb((.24,.14,.11),.40);c.set_line_width(.022);c.move_to(q*(ex-W_-.01),.03);c.curve_to(q*(ex-W_*.4),.165,q*(ex+W_*.5),.170,q*(ex+W_+.05),.045);c.stroke()
        rgb((.25,.14,.11),.35);c.set_line_width(.012);c.move_to(q*(ex-W_),-.10);c.curve_to(q*(ex-W_*.3),-.200,q*(ex+W_*.5),-.185,q*(ex+W_),-.10);c.stroke()
    a=np.frombuffer(s.get_data(),'u1').reshape(N,N,4)[...,2::-1].astype('f4')/255;n=cv2.GaussianBlur(np.random.default_rng(5).normal(size=(N,N)),(0,0),1.6);a=a*(1+.11*n[...,None]);yy,xx=yy/(N-1.),xx/(N-1.);d=np.minimum(np.minimum(xx,1-xx),np.minimum(yy,1-yy));m=np.clip(d/.10,0,1)[...,None];a=a*m+sk*(1-m);return Image.fromarray((np.clip(a,0,1)*255).astype('u1'))
KN=['saree','salwar','abaya','shirt','tee','panjabi','lungi','shorts','girl','boy']
if __name__=='__main__':
    RR={}
    for n in ['man','woman','sari','arif']+KN:RR[n]=person(n);print(n,[l[3]//3 for l in META[n]['l']],flush=True)
    A=Image.new('RGB',(2000,800))
    for i,n in enumerate(KN):A.paste(TILE[n],(i%5*400,i//5*400));META[n]['tile']=i
    A.save('/home/claude/kuakata-game/kuakata/faces.jpg',quality=90)
    b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();VV=np.concatenate(OUTV);II=np.concatenate(OUTI);d=np.diff(II.astype('i4'),prepend=0).astype('i2').view('u1').reshape(-1,2);PP=N3(PAL)
    json.dump(dict(m=META,v=b64(VV.T),i=b64(d.T),rows=len(PP),nb=NG,p=b64(np.ascontiguousarray(PP,'<f4').view('u1').reshape(-1,4).T)),open('/home/claude/kuakata-game/kuakata/people.json','w'),separators=(',',':'));print(len(VV),len(II)//3,PP.shape)
    import pickle;pickle.dump({n:(RR[n][0],META[n]) for n in RR}|{'PAL':PP},open('/tmp/rr.pkl','wb'))

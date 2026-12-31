# crowd + the two playable people: skinned meshes (13 rigid groups) and pose palettes
import sys,json,base64,math,numpy as np;sys.path[:0]=['/home/claude/k/src','/home/claude/kk']
import humans as H,fast_simplification as fs
from scipy.spatial import cKDTree
from PIL import Image,ImageFilter
import cairocffi as C
r=np.radians;B=H.B
# rigid groups: which bones move together
GR=['root','upper','head','uaL','laL','uaR','laR','ulL','llL','ftL','ulR','llR','ftR'];gid={}
for b in H.order:
    par=B[b]['parent'];g=gid[par] if par else 0;n,s=b[:-2],b[-1]
    if b=='spine03':g=1
    if b=='head':g=2
    if s in 'LR' and n in('upperarm01','lowerarm01','upperleg01','lowerleg01','foot'):g=GR.index({'upperarm01':'ua','lowerarm01':'la','upperleg01':'ul','lowerleg01':'ll','foot':'ft'}[n]+s)
    gid[b]=g
rep={}
for b in H.order:rep.setdefault(gid[b],b)
WG=np.zeros((len(H.V0),13),'f4')
for b in H.order:WG[:,gid[b]]+=H.WM[:,H.bi[b]]
def palette(v,p,sc,fix=None):
    G,Hh,sk=H.pose_mats(v,p);o=np.zeros((13,3,4))
    for g in range(13):b=rep[g];o[g,:,:3]=G[b];o[g,:,3]=(Hh[b]-G[b]@sk[b][0])*sc
    return o
def skin(o,P,W):
    q=np.zeros_like(P)
    for g in range(13):q+=W[:,g,None]*(P@o[g,:,:3].T+o[g,:,3])
    return q
def ground(o,P,W):o[:,1,3]-=skin(o,P,W)[:,1].min();return o
def packp(P,s,nrm,W,rgb,slot,mat,ao=1.):
    n=len(P);v=np.zeros((n,24),'u1');v[:,0:6]=np.ascontiguousarray(np.round(P/s*32767),'<i2').view('u1').reshape(n,6);v[:,6]=mat;v[:,7]=np.round(255*np.asarray(ao))
    v[:,8:11]=np.round(np.clip(nrm,-1,1)*127).astype('i1').view('u1');v[:,11]=slot;v[:,12:15]=np.clip(rgb/1.4,0,1)*255
    ix=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,ix,1);w/=w.sum(1,keepdims=True);q=np.round(w*255).astype(int);q[:,0]+=255-q.sum(1);v[:,16:20]=ix;v[:,20:24]=q;return v
OUTV=[];OUTI=[];META={};PAL=[];vo=io=0
def push(name,L,**k):
    global vo,io;l=[]
    for v,f,s in L:l.append([vo,len(v),io,f.size,round(s,5)]);OUTV.append(v);OUTI.append(f.reshape(-1).astype('u2'));vo+=len(v);io+=f.size
    META[name]=dict(l=l,**k)
CP=['w0','w1','w2','w3','w4','w5','w6','w7','stand','phone','point','cheer','sit','lie','drive','c0','c1','c2','c3']
def crowd():
    for name,gen,h,kw in H.SPEC:
        v=H.shape(gen,**kw);parts=H.outfit('tee' if name=='boy' else name,v);sc=H.height(v,h);L=[];first=None
        for lod,tg in((0,1900),(1,380)):
            tot=sum(len(p[1]) for p in parts);VV=[];FF=[];S=[];A=[];o=0
            for pv,pf,src,slot,rgb in parts:
                if lod and len(pf)<60 and slot==0:continue
                red=max(0,1-tg/tot);nv,nf=fs.simplify(pv.astype('f4'),pf.astype('i4'),min(red,.985)) if len(pf)>24 else (pv,pf)
                if not len(nf):continue
                _,ix=cKDTree(pv).query(nv);VV.append(nv);FF.append(nf+o);S.append(src[ix]);A.append(np.tile([*rgb,slot],(len(nv),1)));o+=len(nv)
            VV,FF,S,A=map(np.concatenate,(VV,FF,S,A));P=VV*sc;W=WG[S];n=H.vn(P,FF);s=float(np.abs(P).max())*1.0001;L.append((packp(P,s,n,W,A[:,:3],A[:,3],20),FF,s))
            if first is None:first=(P,W)
        row=len(PAL);fl=v[H.F['body']].reshape(-1,3)[:,1].min()*sc
        for pn in CP:
            o=palette(v,H.POSES[pn],sc)
            if pn[0]=='w' or pn in('stand','phone','point','cheer'):ground(o,*first)
            else:o[:,1,3]-=fl
            PAL.append(o)
        push(name,L,row=row)
# ------------------------------------------------ the two people one can be
def gait(k,run=0,fem=0):
    a=2*np.pi*k;am=1.55 if run else 1.;p={'dy':(-.12+.10*np.cos(2*a)) if not run else -.35+.28*np.cos(2*a+.6),'sy':(.10+.05*run)*np.sin(a),'sx':.05+.16*run,'hx':-.03-.10*run,'hy':-.08*np.sin(a)}
    for s,ph in(('L',0),('R',np.pi)):
        q=np.sin(a+ph);sw=max(0,np.cos(a+ph));th=r(25)*q*am+r(7)*run
        p['ul'+s]=(th,.03-.035*fem);p['ll'+s]=(th-r(7)-r(50+48*run)*sw**(1 if not run else .8),.015-.02*fem);p['ft'+s]=-(r(12)*q*am)+r(20+14*run)*sw
        ar=-r(22 if not run else 38)*q;p['ua'+s]=(ar-r(3)+r(6)*run,.13+.04*fem);p['la'+s]=(ar+r(20 if not run else 88)+r(8)*max(0,-q),.06+(.02 if not run else -.16))
    return p
def idle(k,fem=0):
    a=2*np.pi*k;return {'dy':-.02+.012*np.sin(a),'sx':.012*np.sin(a),'sy':.03*np.sin(a),'hy':.16*np.sin(a),'hx':.02*np.cos(a),'uaL':(r(-2)+.01*np.sin(a),.14+.02*fem),'laL':(r(12)+.02*np.sin(a),.05),'uaR':(r(-4),.14+.02*fem),'laR':(r(9)+.02*np.cos(a),.05),'ulL':(r(3),.06-.03*fem),'llL':(r(-2),.04-.02*fem),'ulR':(r(-3),.07-.03*fem),'llR':(r(-6),.05-.02*fem)}
def wave(k):
    a=2*np.pi*k;p=idle(0);p.update(uaR=(r(70),.75),laR=(r(168),.18+.38*np.sin(a*2)),hy=-.1,sx=-.03);return p
def jump(k):
    u=math.sin(k*math.pi);p={'dy':0,'sx':.10*u,'uaL':(r(20)*u,.2+.7*u),'laL':(r(40)*u,.2+.6*u),'uaR':(r(20)*u,.2+.7*u),'laR':(r(40)*u,.2+.6*u),'ulL':(r(38)*u,.06),'llL':(r(-34)*u,.04),'ulR':(r(12)*u,.06),'llR':(r(-58)*u,.04),'ftL':.4*u,'ftR':.5*u};return p
def cyc(k):
    a=2*np.pi*k;q={'dy':-1.0,'sx':.30,'hx':-.22,'uaL':(r(56),.12),'laL':(r(66),.02),'uaR':(r(56),.12),'laR':(r(66),.02)}
    for s,ph in(('L',0),('R',np.pi)):th=r(52)+r(24)*np.cos(a+ph);q['ul'+s]=(th,.06);q['ll'+s]=(th-r(62)-r(20)*np.sin(a+ph),.03)
    return q
CL=[('idle',12),('walk',24),('run',24),('wave',12),('jump',8),('cyc',16),('sit',1),('phone',1)]
SKIN={'man':(.66,.445,.315),'woman':(.76,.545,.41)}
def subdiv(v,f,W):   # one round, so faces and hands stay round close up
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);u,ix=np.unique(e,axis=0,return_inverse=True);ix=ix.reshape(3,-1);n=len(v);a,b,c=ix+n
    return np.concatenate([v,(v[u[:,0]]+v[u[:,1]])/2]),np.concatenate([np.stack([f[:,0],a,c],1),np.stack([a,f[:,1],b],1),np.stack([c,b,f[:,2]],1),np.stack([a,b,c],1)]),np.concatenate([W,(W[u[:,0]]+W[u[:,1]])/2])
def slice_(K,f,W,d):
    d=np.where(np.abs(d)<1e-6,1e-6,d);a=d[f]>0;k=a.sum(1);out=[f[k==3]];V=[K];WW=[W];n=len(K);cache={}
    def mid(i,j):
        nonlocal n
        q=(min(i,j),max(i,j))
        if q not in cache:t=d[q[0]]/(d[q[0]]-d[q[1]]);V.append((K[q[0]]*(1-t)+K[q[1]]*t)[None]);WW.append((W[q[0]]*(1-t)+W[q[1]]*t)[None]);cache[q]=n;n+=1
        return cache[q]
    o=[]
    for t,s in zip(f[(k>0)&(k<3)],a[(k>0)&(k<3)]):
        r_=int(np.argmax(s)) if s.sum()==1 else int(np.argmin(s));x,y_,z=t[r_],t[(r_+1)%3],t[(r_+2)%3]
        if s.sum()==1:o.append([x,mid(x,y_),mid(x,z)])
        else:p,q=mid(x,y_),mid(x,z);o+=[[p,y_,z],[p,z,q]]
    if o:out.append(np.array(o))
    f=np.concatenate(out);V=np.concatenate(V);WW=np.concatenate(WW);u,ix=np.unique(f,return_inverse=True);return V[u],ix.reshape(-1,3),WW[u]
def player(name):
    fem=name=='woman';g='female' if fem else 'male';v=H.shape(g,muscle='averagemuscle' if fem else 'averagemuscle')
    def tg(n,k):
        d=np.zeros_like(v)
        for l in open(H.D+'targets/'+n+'.target'):
            p=l.split()
            if len(p)==4 and p[0]!='#':d[int(p[0])]=[float(x) for x in p[1:]]
        return d*k
    lite=np.zeros_like(v)
    for q,k in(('minweight',.45),('averageweight',-.45)):lite+=k*H.target(f'universal-{g}-young-averagemuscle-{q}')
    v=v+lite+tg('mouth/mouth-angles-up',.55)+tg('head/head-oval',.4 if fem else .25)+tg('head/head-square',0 if fem else .3)
    sk=H.skel(v);y=lambda n:sk[n][0][1];hip,knee,ank,neck,chin=y('upperleg01.L'),y('lowerleg01.L'),y('foot.L'),y('neck01'),y('head');waist=(y('spine04')+y('spine05'))/2
    elb,wri,sho=abs(sk['lowerarm01.L'][0][0]),abs(sk['wrist.L'][0][0]),abs(sk['upperarm01.L'][0][0]);F=H.F;bo,ti,sf,ha=F['body'],F['helper-tights'],F['helper-skirt'],F['helper-hair']
    n_b,n_t,n_s,n_h=(H.vn(v,q) for q in(bo,ti,sf,ha));top=v[bo].reshape(-1,3)[:,1].max();hz=sk['head'][0][2];eye=[v[F[f'helper-{s}-eye']].reshape(-1,3) for s in 'lr'];ec=(eye[0].min(0)+eye[0].max(0))/2;brow=ec[1]+.14
    P=[];cenz=hz-.05;zb=lambda y0:[v[bo].reshape(-1,3)[(np.abs(v[bo].reshape(-1,3)[:,1]-q)<.12)&(np.abs(v[bo].reshape(-1,3)[:,0])<.6)][:,2].min() for q in y0]
    nz=lambda p,s,k:np.sin(p[:,0]*s+k)*np.sin(p[:,1]*s*1.3+k*2)*np.sin(p[:,2]*s*1.1+k*3)
    def add(f,off,nrm,slot,rgb,mat=20,fold=0,sub=0,red=0,wr=0,ao=1.,fn=None,cut=None,smooth=0):
        """cut(p)>0 keeps; the mesh is sliced exactly where cut is 0, so hems are clean lines"""
        c0=v[f]
        if cut is not None:q=cut(c0.reshape(-1,3)).reshape(-1,3);f=f[(q>0).any(1)]
        u=np.unique(f);m=np.full(len(v),-1);m[u]=np.arange(len(u));vv=v[u].copy();n0=nrm[u];ff=m[f];W=WG[u]
        for _ in range(sub):
            a,b,c=vv,n0,W;vv,f2,W=subdiv(a,ff,c);n0,_,_=subdiv(b,ff,c);ff=f2
        n0=n0/np.maximum(np.linalg.norm(n0,axis=1,keepdims=True),1e-9)
        if cut is not None:
            d=cut(vv);K=np.concatenate([vv,n0],1);K,ff,W=slice_(K,ff,W,d);vv,n0=K[:,:3],K[:,3:]
        P0=vv.copy()
        if smooth:
            import scipy.sparse as sp
            e=np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);A_=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(vv),)*2).tocsr();A_.data[:]=1;A_=sp.diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_
            for _ in range(smooth):vv=.4*vv+.6*(A_@vv)
            n0=H.vn(vv,ff)
        vv=vv+n0*off
        if fold:a=np.arctan2(P0[:,0],P0[:,2]);vv+=n0*(fold*np.sin(a*13+P0[:,1]*.5)*np.clip((hip+.6-P0[:,1])/3,0,1))[:,None]
        if wr:vv=vv+n0*(wr*(nz(vv,3.1,1.)+.6*nz(vv,6.3,2.)))[:,None]
        if fn:vv=fn(vv,n0,P0)
        if red:
            nv,nf=fs.simplify(vv.astype('f4'),ff.astype('i4'),red);_,ix=cKDTree(vv).query(nv);vv,ff,W=nv.astype('f8'),nf,W[ix]
        P.append((vv,ff,W,slot,rgb,mat,ao))
    mn=lambda *a:np.minimum.reduce(a);ax=lambda p:np.abs(p[:,0]);tor=lambda p:sho+.35-ax(p)
    sl=elb+.55 if not fem else elb+.35;nk0=sk['neck01'][0][2]
    add(bo,0,n_b,0,(1,1,1),25,cut=lambda p:mn(p[:,1]-(neck-1.0),sho-.25-ax(p)))          # head and neck
    add(bo,0,n_b,0,(1,1,1),28,red=.3,cut=lambda p:mn(ax(p)-(sl-.3),p[:,1]-(hip-2.5)))        # forearms and hands
    for i,e in enumerate(('helper-l-eye','helper-r-eye')):add(F[e],0,H.vn(v,F[e]),0,(1,1,1),26)
    low=v[bo].reshape(-1,3)[:,1].min()
    def feet(col,sole,hi,topk):   # shoes built round each foot
        for sg,g_ in((1,9),(-1,12)):
            q=v[bo].reshape(-1,3);q=q[(np.sign(q[:,0])==sg)&(q[:,1]<low+.45)];z0,z1=q[:,2].min()-.10,q[:,2].max()+.13;S_=[];nr=22;ns=18
            for i in range(ns+1):
                t=i/ns;z=z0+(z1-z0)*(.5-.5*np.cos(np.pi*t));tt=(z-z0)/(z1-z0);w_=q[np.abs(q[:,2]-np.clip(z,z0+.25,z1-.35))<.18];xc=(w_[:,0].min()+w_[:,0].max())/2;hw=(w_[:,0].max()-w_[:,0].min())/2+.09
                e_=np.sqrt(max(0,1-((abs(tt-.5)*2)**3.2)));hw*=max(e_,.02);ht=np.interp(tt,[0,.12,.32,.45,.62,.85,1],np.array([.95,1.05,1.10,.92,.66,.48,.36])*topk);ht=.12+(ht-.12)*max(e_,.05)
                for k in range(nr):
                    a=2*np.pi*k/nr;c_,s_=np.cos(a),np.sin(a);yy=low-.03+(ht*max(0,s_)**.72 if s_>0 else 0)+.0;S_.append((xc+hw*np.sign(c_)*abs(c_)**(.62 if s_>.0 else .8),yy if s_>0 else low-.05,z))
            S_=np.array(S_);f=[]
            for i in range(ns):
                for k in range(nr):a=i*nr+k;b=i*nr+(k+1)%nr;f+=[[a,b,a+nr],[b,b+nr,a+nr]]
            f=np.array(f);n_=H.vn(S_,f)
            if (n_*(S_-S_.mean(0))).sum()<0:f=f[:,::-1];n_=-n_
            W=np.zeros((len(S_),13),'f4');W[:,g_]=1;P.append((S_,f,W,0,col,23,1.))
            S2=S_.copy();c2=S2.mean(0);S2[:,[0,2]]=c2[[0,2]]+(S2[:,[0,2]]-c2[[0,2]])*(1.07,1.03);S2[:,1]=np.minimum(S2[:,1],low+.13);P.append((S2,f,W,0,sole,23,1.))
    def hairline(p,H_):   # >0 where hair grows; H_ = (degrees from the front, height above the eyes)
        th=np.degrees(np.arctan2(ax(p),p[:,2]-cenz));return p[:,1]-ec[1]-np.interp(th,*zip(*H_))
    if not fem:
        add(ti,.17,n_t,2,(1,1,1),29,sub=1,wr=.035,cut=lambda p:mn(hip+1.0-p[:,1],p[:,1]-(ank-.22),2.7-ax(p)))      # jeans
        vneck=lambda p:neck+.16-p[:,1]-np.clip(.62-1.25*ax(p),0,1)*(p[:,2]>nk0)*1.35
        add(ti,.24,n_t,1,(1,1,1),30,sub=1,wr=.05,cut=lambda p:mn(p[:,1]-(waist-.3),sl-ax(p),vneck(p)))                # shirt
        add(sf,.27,n_s,1,(1,1,1),30,sub=1,wr=.05,cut=lambda p:p[:,1]-(hip-.75))                                    # loose tail
        add(ti,.33,n_t,1,(.92,.92,.92),30,sub=1,cut=lambda p:mn(ax(p)-(sl-.42),sl+.04-ax(p),p[:,1]-hip))             # rolled cuff
        add(bo,.10,n_b,1,(1.08,1.08,1.08),30,sub=1,cut=lambda p:mn(p[:,1]-(neck-.12-.35*np.clip(1-ax(p)/.7,0,1)*(p[:,2]>nk0)),neck+.36-.10*(p[:,2]>nk0)-p[:,1],sho-ax(p),ax(p)-np.where(p[:,2]>nk0+.2,.16+.45*np.clip(neck+.36-p[:,1],0,1),-9)),fn=lambda p,n,q:p+n*(.16*np.clip((neck+.36-q[:,1])/.4,0,1))[:,None])   # collar
        feet((.93,.93,.92),(.70,.72,.75),0,1.)
        L_=[(0,.66),(28,.64),(48,.56),(56,.42),(61,.10),(65,-.12),(70,-.12),(74,.14),(84,.27),(98,.30),(112,.20),(122,-.10),(130,-.55),(180,-.85)]
        def hair(p,n,q):
            d=np.clip(hairline(q,L_)/.22,0,1);t=np.clip((q[:,1]-(ec[1]+.55))/.7,0,1);fr=np.clip((q[:,2]-cenz)/1.,0,1);k=(.02+.07*np.sqrt(d)+.12*t*d+.13*t*fr*d)*(1+.22*nz(q,8.,.4)+.12*np.sin(q[:,0]*21+q[:,2]*5));return p+n*k[:,None]+np.stack([.05*t*fr*d,.10*t*fr*d,-.02*t*fr],1)
        add(bo,0,n_b,0,(.055,.042,.036),27,sub=2,fn=hair,cut=lambda p:mn(hairline(p,L_),p[:,1]-chin+.4,sho-.2-ax(p)))
    else:
        add(ti,.18,n_t,2,(1,1,1),30,sub=1,wr=.05,cut=lambda p:mn(hip+.9-p[:,1],p[:,1]-(ank-.12),2.7-ax(p)))      # salwar
        add(ti,.16,n_t,1,(1,1,1),31,sub=1,wr=.03,cut=lambda p:mn(p[:,1]-(waist-.6),sl-ax(p),neck+.02-p[:,1]-np.clip(.62-1.0*ax(p),0,1)*(p[:,2]>nk0)*.9))   # kameez
        add(sf,.22,n_s,1,(1,1,1),31,fold=.08,sub=1,wr=.03,cut=lambda p:p[:,1]-(knee-.35))
        # orna: over both shoulders, its two ends falling in front
        orn=lambda p:mn(neck+.20-p[:,1],p[:,1]-(neck-2.4)-np.where(p[:,2]>nk0,-2.6-.25*np.sin(p[:,0]*3),0),.40-np.abs(ax(p)-(.92-.10*np.clip((neck-p[:,1])/2,0,1.4))),sho+.45-ax(p))
        add(ti,.30,n_t,4,(1,1,1),32,sub=2,cut=orn,fn=lambda p,n,q:p+n*(.06*np.sin(q[:,0]*26+q[:,1]*1.2)+.20*np.clip((waist+1.-q[:,1])/1.2,0,1))[:,None])
        feet((.72,.40,.20),(.30,.17,.11),0,.62);add(bo,0,n_b,0,(1,1,1),28,cut=lambda p:mn(ank+.6-p[:,1],2.7-ax(p),p[:,1]-low-.12))
        L_=[(0,.62),(12,.60),(30,.55),(50,.44),(62,.28),(72,.06),(82,-.02),(90,.10),(100,.22),(114,.16),(124,-.10),(132,-.55),(180,-1.0)]
        def hair(p,n,q):
            d=np.clip(hairline(q,L_)/.25,0,1);part=np.exp(-(q[:,0]/.045)**2)*(q[:,2]>cenz-.5);return p+n*((.015+.13*np.sqrt(d))*(1-.7*part)*(1+.045*np.sin(np.degrees(np.arctan2(q[:,0],q[:,1]-ec[1]-.2))*.55)))[:,None]
        add(bo,0,n_b,0,(.05,.034,.03),27,sub=2,fn=hair,cut=lambda p:mn(hairline(p,L_),p[:,1]-chin+.3,sho-.2-ax(p)))
        nt,na=30,28;Y_=np.linspace(ec[1]+.62,neck-2.1,nt);Z_=np.minimum.accumulate(np.array(zb(Y_)));Z_=np.convolve(np.pad(Z_,3,mode='edge'),np.ones(7)/7,'valid');vv=[];W=[]   # the long hair down her back
        for i,(y_,z_) in enumerate(zip(Y_,Z_)):
            t=i/(nt-1);w_=np.interp(t,[0,.10,.25,.6,.9,1],[.30,.62,.84,.80,.62,.36]);bo_=np.interp(t,[0,.15,.5,.62,1],[.02,.12,.20,.40,.40]);front=np.interp(t,[0,.22,.45,1],[z_+.25,cenz-.25,z_+.34,z_+.10])
            for k in range(na):
                a=np.pi*2*k/na;x=w_*np.cos(a);b=np.sin(a);bk=z_-bo_-.05*np.sin(a*9+i*.12);z=front+(front-bk)*-b if b>0 else front+.06*b*-1;vv.append((x*(1+.02*np.sin(k*2.1+i*.35)),y_-.10*np.cos(a*3)*(t>.95),z));q=np.zeros(13);h_=float(np.clip((y_-(neck-.5))/1.0,0,1));q[2]=h_;q[1]=1-h_;W.append(q)
        f_=[]
        for i in range(nt-1):
            for k in range(na):a=i*na+k;b=i*na+(k+1)%na;f_+=[[a,a+na,b],[b,a+na,b+na]]
        for i in(0,nt-1):vv.append(np.mean(vv[i*na:i*na+na],0));W.append(W[i*na]);c=len(vv)-1;f_+=[[c,i*na+k,i*na+(k+1)%na][::1 if i==0 else -1] for k in range(na)]
        vv=np.array(vv);f_=np.array(f_);n_=H.vn(vv,f_);f_=f_[:,::-1] if (n_[:nt*na]*(vv[:nt*na]-vv[:nt*na].mean(0))).sum()<0 else f_;P.append((vv,f_,np.array(W,'f4'),0,(.05,.034,.03),27,1.))
        for sx in(-1,1):   # earrings
            a=np.linspace(0,2*np.pi,9)[:-1];ear=v[bo].reshape(-1,3);e=ear[(np.sign(ear[:,0])==sx)&(ear[:,1]>brow-1.)&(ear[:,1]<brow-.2)];q=e[np.argmax(np.abs(e[:,0])-.35*(e[:,1]-brow))];c=q+(0,-.10,.02);vv=np.concatenate([c+np.stack([.03*np.cos(a),-.02+0*a,.03*np.sin(a)],1),c+np.stack([.07*np.cos(a),-.14+0*a,.07*np.sin(a)],1),[c+(0,.03,0),c+(0,-.15,0)]]);f=[]
            for i in range(8):j=(i+1)%8;f+=[[i,j,8+j],[i,8+j,8+i],[16,j,i],[17,8+i,8+j]]
            W=np.zeros((18,13),'f4');W[:,2]=1;P.append((vv,np.array(f),W,0,(.98,.74,.22),16,1.))
    sc=H.height(v,1.74 if not fem else 1.63);VV=[];FF=[];WW=[];A=[];NN=[];o=0
    for p,f,W,slot,rgb,mat,ao in P:
        p=p*sc;VV.append(p);NN.append(H.vn(p,f));FF.append(f+o);WW.append(W);A.append(np.tile([*rgb,slot,mat,ao],(len(p),1)));o+=len(p)
    VV,FF,WW,A,NN=map(np.concatenate,(VV,FF,WW,A,NN))
    # weld normals between neighbouring pieces of the same cloth is not needed; keep hard edges at hems
    s=float(np.abs(VV).max())*1.0001;assert len(VV)<65536,len(VV);print(name,len(VV),len(FF))
    row=len(PAL);clip={};fl=v[bo].reshape(-1,3)[:,1].min()*sc-.015
    foot=VV[:,1]<fl+.35;gP,gW=VV[foot],WW[foot]
    for cn,n in CL:
        clip[cn]=[len(PAL),n]
        for k in range(n):
            p={'idle':lambda:idle(k/n,fem),'walk':lambda:gait(k/n,0,fem),'run':lambda:gait(k/n,1,fem),'wave':lambda:wave(k/n),'jump':lambda:jump(k/n),'cyc':lambda:cyc(k/n),'sit':lambda:H.POSES['sit'],'phone':lambda:H.POSES['phone']}[cn]()
            o=palette(v,p,sc)
            if cn in('idle','walk','wave','phone'):ground(o,gP,gW)
            elif cn=='run':low=skin(o,gP,gW)[:,1].min();o[:,1,3]-=low-.07*max(0,math.cos(4*math.pi*k/n+.6))
            else:o[:,1,3]-=fl
            PAL.append(o)
    push(name,[(packp(VV,s,NN,WW,A[:,:3],A[:,3],A[:,4],A[:,5]),FF,s)],clip=clip,eye=[round(float(ec[0]*sc),4),round(float(ec[1]*sc),4)],face=[round(float(-.9*sc),4),round(float((top-2.45)*sc),4),round(float(1.8*sc),4)],h=1.74 if not fem else 1.63,skin=SKIN[name])
    paint(name,v,top,ec,brow,fem);return VV,FF,NN,A
def paint(name,v,top,ec,brow,fem):   # the face, painted in front view; its edges fade into the plain skin colour
    N=768;s=C.ImageSurface(C.FORMAT_ARGB32,N,N);c=C.Context(s);c.scale(N/1.8,-N/1.8);c.translate(.9,-(top-2.45)-1.8)
    sk=np.array(SKIN[name]);rgb=lambda q,a=1.:c.set_source_rgba(*np.clip(q,0,1),a)
    rgb(sk);c.paint();ex,ey=float(ec[0]),float(ec[1]);my=top-(1.659 if fem else 1.804)
    def soft(x,y,rx,ry,col,a):
        c.save();c.translate(x,y);c.scale(rx,ry);g=C.RadialGradient(0,0,0,0,0,1);g.add_color_stop_rgba(0,*col,a);g.add_color_stop_rgba(.5,*col,a*.55);g.add_color_stop_rgba(1,*col,0);c.set_source(g);c.arc(0,0,1,0,7);c.fill();c.restore()
    red=np.clip(sk*(1.12,.80,.74),0,1)
    for q in(-1,1):soft(q*.40,ey-.42,.26,.22,red,.42 if fem else .20);soft(q*ex,ey+.02,.24,.15,sk*(.72,.66,.66),.55 if fem else .42);soft(q*ex,ey-.13,.18,.07,sk*(.84,.78,.78),.4)
    soft(0,ey-.42,.10,.12,red,.25);soft(0,ey-.05,.05,.32,np.minimum(sk*1.18,1),.35);soft(0,brow+.28,.42,.24,np.minimum(sk*1.08,1),.35);soft(0,my-.24,.22,.07,sk*.8,.35)
    if not fem:   # beard shadow and a trimmed moustache
        r_=np.random.default_rng(1);soft(0,my-.12,.50,.40,(.20,.15,.13),.30)
        c.set_line_width(.0045)
        for _ in range(4200):
            a=r_.uniform(0,np.pi);q=r_.uniform(.55,1.06);x=.50*q*np.cos(a);y=my+.18-.72*q*np.sin(a)
            if abs(x)<.27 and y>my-.13:continue
            if y>my+.12 or abs(x)>.44:continue
            rgb((.07,.05,.045),.26);c.move_to(x,y);c.line_to(x+r_.normal()*.012,y-.03);c.stroke()
        for _ in range(1500):
            x=r_.uniform(-.27,.27);y=my+.095+.055*(1-(x/.27)**2)+r_.normal()*.018;rgb((.06,.045,.04),.62);c.move_to(x,y);c.line_to(x+.05*np.sign(x)*abs(x)/.27+r_.normal()*.01,y-.05);c.stroke()
    # lips
    up,lo,w=((my+.066,my-.112,.215) if fem else (my+.062,my-.105,.225));col=np.array((.66,.17,.20) if fem else sk*(.88,.66,.62))
    c.move_to(-w,my);c.curve_to(-w*.6,up*.6+my*.4,-w*.3,up+.012,-.035,up);c.line_to(0,up-.014);c.line_to(.035,up);c.curve_to(w*.3,up+.012,w*.6,up*.6+my*.4,w,my);c.curve_to(w*.55,lo+.01,w*.3,lo,0,lo);c.curve_to(-w*.3,lo,-w*.55,lo+.01,-w,my);rgb(col,.92 if fem else .75);c.fill()
    soft(0,my-.062,.10,.028,np.minimum(col*1.45+.08,1),.55);rgb(col*.35,.8);c.set_line_width(.012);c.move_to(-w*.98,my+.002);c.curve_to(-w*.4,my-.010,w*.4,my-.010,w*.98,my+.002);c.stroke()
    # brows, lash lines
    r_=np.random.default_rng(2)
    for q in(-1,1):
        by=top-(.915 if fem else .945);x0,x1=.11,.49 if fem else .50
        for _ in range(520 if fem else 760):
            t=r_.random();x=x0+(x1-x0)*t;arc=(.050 if fem else .035)*math.sin(min(1,t*1.45)*math.pi*.62)-(.07 if fem else .05)*max(0,t-.68)/.32;th=(.024 if fem else .040)*(1-.65*t);y=by+(.010 if fem else .008)*(1-t)**2+arc+r_.normal()*th*.45;rgb((.075,.055,.05),.55);c.set_line_width(.0075);c.move_to(q*x,y-.01);c.line_to(q*(x+.035),y+.012-.02*t);c.stroke()
        rgb((.05,.035,.035),.95);c.set_line_width(.024 if fem else .013);W_=.128;c.move_to(q*(ex-W_),ey-.012);c.curve_to(q*(ex-W_*.45),ey+.062,q*(ex+W_*.35),ey+.066,q*(ex+W_+(.035 if fem else 0)),ey+(.016 if fem else -.002));c.stroke();c.set_line_width(.011 if fem else .006);rgb((.06,.04,.04),.7);c.move_to(q*(ex-W_*.8),ey-.03);c.curve_to(q*(ex-W_*.3),ey-.056,q*(ex+W_*.4),ey-.055,q*(ex+W_),ey-.002);c.stroke()
        rgb(sk*.62,.55);c.set_line_width(.010);c.move_to(q*(ex-W_),ey+.02);c.curve_to(q*(ex-W_*.4),ey+.105,q*(ex+W_*.5),ey+.105,q*(ex+W_+.02),ey+.03);c.stroke()
    if fem:rgb((.70,.05,.10));c.arc(0,brow+.06,.024,0,7);c.fill()
    a=np.frombuffer(s.get_data(),'u1').reshape(N,N,4)[...,2::-1].astype('f4')/255
    n=np.random.default_rng(5).normal(size=(N,N));import cv2;n=cv2.GaussianBlur(n,(0,0),1.1);a*=(1+.055*n[...,None]);a=cv2.GaussianBlur(a.astype('f4'),(0,0),.7)
    yy,xx=np.mgrid[:N,:N]/(N-1.);d=np.minimum(np.minimum(xx,1-xx),np.minimum(yy,1-yy));k=np.clip(d/.10,0,1)[...,None];a=a*k+sk*(1-k);Image.fromarray((np.clip(a,0,1)*255).astype('u1')).save(f'/home/claude/kuakata-game/kuakata/{name}.jpg',quality=92)
if __name__=='__main__':
    R=[player('man'),player('woman')]
    if 'pv' in sys.argv:
        import pv
        im=Image.new('RGB',(2100,1400))
        for i,(V,Fc,N,A) in enumerate(R):
            n=('man','woman')[i];col=A[:,:3].copy();sl=A[:,3];m=A[:,4];T=np.asarray(Image.open(f'/home/claude/kuakata-game/kuakata/{n}.jpg'))/255.;f=META[n]['face'];w=m==25;u=np.clip((V[:,0]-f[0])/f[2],0,1);y=np.clip((V[:,1]-f[1])/f[2],0,1);w2=w&(N[:,2]>.15);col[w|(m==28)]=SKIN[n];col[w2]=T[((1-y[w2])*767).astype(int),(u[w2]*767).astype(int)]
            C1=((.36,.60,.80),(.12,.45,.44))[i];C2=((.16,.22,.36),(.96,.90,.80))[i];col[sl==1]*=C1;col[sl==2]*=C2;col[sl==4]*=(.95,.62,.25);ix=Fc.reshape(-1);h=V[:,1].max()
            im.paste(pv.shot(V[ix],N[ix],col[ix],(0,0,0),.98,W=560,H=700),(i*1050,0));im.paste(pv.shot(V[ix],N[ix],col[ix],(0,0,0),.98,yaw=2.6,W=490,H=700),(i*1050+560,0));im.paste(pv.shot(V[ix],N[ix],col[ix],(0,h-.17,0),.2,yaw=.0,W=525,H=700),(i*1050,700));im.paste(pv.shot(V[ix],N[ix],col[ix],(0,h-.17,0),.2,yaw=.9,W=525,H=700),(i*1050+525,700))
        im.save('/tmp/pl.png')
    if 'pv' not in sys.argv:
        crowd();b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();VV=np.concatenate(OUTV);II=np.concatenate(OUTI);d=np.diff(II.astype('i4'),prepend=0).astype('i2').view('u1').reshape(-1,2);P=np.array(PAL)
        json.dump(dict(m=META,v=b64(VV.T),i=b64(d.T),rows=len(P),p=b64(np.ascontiguousarray(P,'<f4').view('u1').reshape(-1,4).T)),open('/home/claude/kuakata-game/kuakata/people.json','w'),separators=(',',':'));print(len(VV),len(II)//3,P.shape)

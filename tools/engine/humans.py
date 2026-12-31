# Realistic crowd people from the CC0 MakeHuman base mesh: outfits, hair, poses, LODs -> humans.npz
import json,numpy as np,collections,fast_simplification as fs
from scipy.spatial import cKDTree
D='/home/claude/k/dl/makehuman/makehuman/data/'
rig=json.load(open(D+'rigs/default.mhskel'));J=rig['joints'];B=rig['bones']
W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
V0=[];F=collections.defaultdict(list);g=None
for l in open(D+'3dobjs/base.obj'):
    if l[:2]=='v ':V0.append([float(x) for x in l.split()[1:4]])
    elif l[:2]=='g ':g=l.split()[1]
    elif l[:2]=='f ':
        q=[int(t.split('/')[0])-1 for t in l.split()[1:]]
        F[g].append(q[:3]);
        if len(q)==4:F[g].append([q[0],q[2],q[3]])
V0=np.array(V0);F={k:np.array(v) for k,v in F.items()}
def target(n):
    d=np.zeros_like(V0)
    for l in open(D+'targets/macrodetails/'+n+'.target'):
        p=l.split()
        if len(p)==4 and p[0]!='#':d[int(p[0])]=[float(x) for x in p[1:]]
    return d
def shape(gender,age='young',muscle='averagemuscle',weight='averageweight'):
    v=V0.copy()
    for r,k in (('caucasian',.5),('asian',.25),('african',.25)):v+=k*target(f'{r}-{gender}-{age}')
    v+=target(f'universal-{gender}-{age}-{muscle}-{weight}')
    return v
order=[];ch=collections.defaultdict(list)
for b in B:ch[B[b]['parent']].append(b)
def walk(b):
    order.append(b)
    for c in ch[b]:walk(c)
for b in B:
    if not B[b]['parent']:walk(b)
bi={b:i for i,b in enumerate(order)}
WM=np.zeros((len(V0),len(order)),'f4')
for b in W:
    if b in bi:
        for i,w in W[b]:WM[i,bi[b]]=w
WM/=np.maximum(WM.sum(1,keepdims=True),1e-6)
def jp(v,n):return v[J[n]].mean(0)
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);d=a@b
    K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]);return np.eye(3)+K+K@K/(1+d+1e-9)
def euler(x=0,y=0,z=0):
    cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def skel(v):return {b:(jp(v,B[b]['head']),jp(v,B[b]['tail'])) for b in order}
LIMB={'upperarm01':'ua','lowerarm01':'la','upperleg01':'ul','lowerleg01':'ll'}
def dirv(fwd,side,sgn):return np.array([sgn*np.sin(side),-np.cos(side)*np.cos(fwd),np.cos(side)*np.sin(fwd)])
def pose_mats(v,p):
    sk=skel(v);G={};H={}
    for b in order:
        par=B[b]['parent']
        if not par:G[b]=euler(p.get('rx',0));H[b]=sk[b][0]+np.array([0,p.get('dy',0),p.get('dz',0)]);continue
        G[b]=G[par];H[b]=H[par]+G[par]@(sk[b][0]-sk[par][0])
        if b=='spine03':G[b]=G[par]@euler(p.get('sx',0),p.get('sy',0),0)
        if b=='head':G[b]=G[par]@euler(p.get('hx',0),p.get('hy',0),0)
        n=b[:-2];s=b[-1]
        if n in LIMB and s in 'LR':
            key=LIMB[n]+s
            if key in p:
                e={'upperarm01':'lowerarm01','lowerarm01':'wrist','upperleg01':'lowerleg01','lowerleg01':'foot'}[n]+'.'+s
                rest=sk[e][0]-sk[b][0];sg=1 if s=='L' else -1
                G[b]=rot(rest,dirv(p[key][0],p[key][1],sg))
        if n=='foot' and s in 'LR':G[b]=euler(p.get('ft'+s,0))
    return G,H,sk
def posed(verts,wm,v,p):
    G,H,sk=pose_mats(v,p);out=np.zeros_like(verts)
    for b in order:
        w=wm[:,bi[b]]
        ix=np.nonzero(w>1e-4)[0]
        if len(ix):out[ix]+=w[ix,None]*((verts[ix]-sk[b][0])@G[b].T+H[b])
    return out
r=np.radians
def walkp(k,amp=1.0,arm=1.0):
    a=2*np.pi*k;p={'dy':-.12+.1*np.cos(2*a),'sy':.08*np.sin(a)}
    for s,ph in (('L',0),('R',np.pi)):
        q=np.sin(a+ph);sw=max(0,np.cos(a+ph))
        th=r(26)*q*amp;p['ul'+s]=(th,.03)
        p['ll'+s]=(th-r(8)-r(48)*sw*amp,.02);p['ft'+s]=-(r(10)*q*amp)+r(18)*sw
        p['ua'+s]=(-r(24)*q*arm-r(3),.14);p['la'+s]=(-r(24)*q*arm+r(18),.08)
    return p
ARM={'uaL':(r(-3),.15),'laL':(r(10),.08),'uaR':(r(-3),.15),'laR':(r(10),.08)}
LEG={'ulL':(0,.05),'llL':(0,.03),'ulR':(0,.05),'llR':(0,.03)}
POSES={f'w{k}':walkp(k/8) for k in range(8)}
POSES['stand']={**ARM,**LEG}
POSES['phone']={**LEG,'uaL':(r(18),.12),'laL':(r(105),-.35),'uaR':(r(12),.15),'laR':(r(70),-.4),'hx':.38}
POSES['point']={**ARM,**LEG,'uaR':(r(78),.25),'laR':(r(84),.2),'sy':-.1}
POSES['cheer']={**LEG,'uaL':(r(150),.45),'laL':(r(165),.15),'uaR':(r(150),.45),'laR':(r(165),.15)}
POSES['sit']={'dy':-3.9,'uaL':(r(22),.15),'laL':(r(72),-.05),'uaR':(r(22),.15),'laR':(r(72),-.05),'ulL':(r(86),.1),'llL':(r(4),.04),'ulR':(r(86),.1),'llR':(r(4),.04)}
POSES['lie']={'dy':-5.6,'rx':r(-58),'uaL':(r(40),.3),'laL':(r(70),.1),'uaR':(r(40),.3),'laR':(r(70),.1),'ulL':(r(82),.08),'llL':(r(78),.05),'ulR':(r(90),.08),'llR':(r(56),.05),'ftL':r(-60),'ftR':r(-50)}
POSES['drive']={'dy':-3.9,'uaL':(r(48),.12),'laL':(r(82),-.12),'uaR':(r(48),.12),'laR':(r(82),-.12),'ulL':(r(82),.15),'llL':(r(18),.05),'ulR':(r(82),.15),'llR':(r(18),.05)}
for k in range(4):
    a=2*np.pi*k/4;q={'dy':-1.0,'sx':.32,'hx':-.2,'uaL':(r(56),.12),'laL':(r(64),.02),'uaR':(r(56),.12),'laR':(r(64),.02)}
    for s,ph in (('L',0),('R',np.pi)):
        th=r(52)+r(24)*np.cos(a+ph);q['ul'+s]=(th,.06);q['ll'+s]=(th-r(62)-r(20)*np.sin(a+ph),.03)
    POSES[f'c{k}']=q
def vn(v,f):
    n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3):np.add.at(n,f[:,i],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def sel(f,v,fn):
    c=v[f].mean(1);return f[fn(c)]
SK,TOP,BOT,ACC=3,1,2,4   # slots: 1 top colour, 2 bottom colour, 3 skin, 4 accent; 0 = own colour
def outfit(kind,v):
    """-> parts: (verts, faces, src index per vertex, slot, rgb)"""
    P=[];sk=skel(v);y=lambda n:sk[n][0][1]
    hip=y('upperleg01.L');knee=y('lowerleg01.L');ank=y('foot.L');neck=y('neck01');waist=(y('spine04')+y('spine05'))/2;chin=y('head')
    elb=abs(sk['lowerarm01.L'][0][0]);wri=abs(sk['wrist.L'][0][0]);sho=abs(sk['upperarm01.L'][0][0])
    n_t=vn(v,F['helper-tights']);n_s=vn(v,F['helper-skirt']);n_b=vn(v,F['body']);n_h=vn(v,F['helper-hair'])
    foot=y('foot.L')
    ti=F['helper-tights'];sf=F['helper-skirt'];bo=F['body'];ha=F['helper-hair']
    def add(f,off,nrm,slot,rgb,fold=0):
        u=np.unique(f);m=np.full(len(v),-1);m[u]=np.arange(len(u));vv=v[u]+nrm[u]*off
        if fold:
            a=np.arctan2(v[u,0],v[u,2]);vv+=nrm[u]*(fold*np.sin(a*11+v[u,1]*.6)*np.clip((hip-v[u,1])/3,.0,1))[:,None]
        P.append((vv,m[f],u,slot,rgb))
    arm=lambda c:np.abs(c[:,0])>sho+.15
    torso=lambda c:(c[:,1]>hip-.6)&(c[:,1]<neck+.25)
    skirtlen=lambda y0:(lambda c:c[:,1]>y0)
    sleeve={'shirt':elb-.25,'tee':elb-.45,'long':wri-.2,'panjabi':wri-.25,'saree':elb-.6,'salwar':elb+.3,'abaya':wri,'girl':elb-.5,'lungi':elb-.35,'shorts':elb-.45,'sherwani':wri}[kind]
    # skin: hide what clothes cover
    legbare={'shorts':knee-.2,'girl':knee-.1}.get(kind,foot+.9)
    vis=lambda c:((c[:,1]>neck-.35)&~arm(c))|(np.abs(c[:,0])>sleeve-.25)&(c[:,1]>hip-2.5)|((c[:,1]<legbare+.5)&(np.abs(c[:,0])<2.2))
    if kind=='saree':vis0=vis;vis=lambda c:vis0(c)|((c[:,1]>waist-.2)&(c[:,1]<waist+1.2)&~arm(c))
    add(sel(bo,v,vis),0,n_b,SK,(1,1,1))
    shoe=lambda c:c[:,1]<foot-.12
    add(sel(bo,v,shoe),.07,n_b,0,(.16,.11,.09) if kind not in('tee','shorts') else (.85,.85,.83))
    top=lambda c:torso(c)&((~arm(c))|(np.abs(c[:,0])<sleeve))
    if kind=='saree':
        add(sel(ti,v,lambda c:(c[:,1]>waist+.9)&(c[:,1]<neck+.1)&(np.abs(c[:,0])<sleeve)),.05,n_t,ACC,(1,1,1))
        add(sel(sf,v,lambda c:c[:,1]>-99),.10,n_s,BOT,(1,1,1),.09)
        # pallu: diagonal band over left shoulder + hanging end at the back
        band=lambda c:(~arm(c))&(c[:,1]<neck+.12)&(c[:,1]>waist-1.4)&(c[:,0]>(-1.5+ (c[:,1]-waist)*.42))
        add(sel(ti,v,band),.2,n_t,BOT,(1.08,1.08,1.08),.0)
    elif kind in('shirt','tee','long','shorts','lungi'):
        add(sel(ti,v,top),.25,n_t,TOP,(1,1,1))
    elif kind in('panjabi','salwar','girl','sherwani'):
        add(sel(ti,v,lambda c:top(c)&(c[:,1]>waist-.6)),.22,n_t,TOP,(1,1,1))
        add(sel(sf,v,skirtlen(knee-.6 if kind!='girl' else knee-.1)),.30,n_s,TOP,(.97,.97,.97),.07)
    elif kind=='abaya':
        add(sel(ti,v,lambda c:top(c)&(c[:,1]>waist-.6)),.2,n_t,TOP,(1,1,1));add(sf,.15,n_s,TOP,(.95,.95,.95),.08)
    if kind=='lungi':add(sf,.10,n_s,BOT,(1,1,1),.06)
    if kind in('shirt','tee','long','panjabi','salwar','sherwani'):
        add(sel(ti,v,lambda c:(c[:,1]<hip+.9)&(c[:,1]>ank-.1)&(np.abs(c[:,0])<2.5)),.13 if kind!='panjabi' else .2,n_t,BOT,(1,1,1))
    if kind=='shorts':add(sel(ti,v,lambda c:(c[:,1]<hip+.9)&(c[:,1]>knee-.1)&(np.abs(c[:,0])<2.5)),.2,n_t,BOT,(1,1,1))
    if kind=='salwar':   # orna across the chest
        add(sel(ti,v,lambda c:(~arm(c))&(c[:,1]<neck+.15)&(c[:,1]>neck-1.7)&(c[:,2]>-.2)&(np.abs(np.abs(c[:,0])-.75)<.55)),.3,n_t,ACC,(1,1,1))
    # hair
    hd=v[bo].mean(1);top_=v[F['body']].reshape(-1,3)[:,1].max();ez=sk['head'][0][2]
    brow=v[F['helper-l-eye']].reshape(-1,3)[:,1].max()+.18;ear=brow-.75
    if kind in('saree','salwar','girl'):
        low=chin-1.2 if kind!='girl' else chin-.4
        add(sel(ha,v,lambda c:(c[:,1]>low)),.02,n_h,0,(.045,.03,.028))
    elif kind=='abaya':
        add(sel(ha,v,lambda c:c[:,1]>neck-.5),.10,n_h,ACC,(1,1,1))
    hz=sk['head'][0][2]
    cap=lambda c:(~arm(c))&(((c[:,1]>brow+.28))|((c[:,1]>ear)&(c[:,2]<hz+.28))|((c[:,1]>ear-.5)&(c[:,2]<hz-.25)))&(c[:,1]>chin)
    add(sel(bo,v,cap),.13,n_b,0,(.04,.03,.028))
    if kind=='panjabi':add(sel(bo,v,lambda c:c[:,1]>brow+.42),.2,n_b,0,(.95,.95,.93))
    for e in('helper-l-eye','helper-r-eye'):add(F[e],0,vn(v,F[e]),0,(.13,.09,.08))
    eb=lambda c:(np.abs(c[:,1]-(brow-.02))<.05)&(c[:,2]>hz+.6)&(np.abs(np.abs(c[:,0])-.34)<.2)
    add(sel(bo,v,eb),.015,n_b,0,(.07,.05,.04))
    return P
CH={}
def height(v,h):
    y=v[F['body']].reshape(-1,3)[:,1];return h/(y.max()-y.min())
SPEC=[('saree','female',1.56,{}),('salwar','female',1.58,{}),('abaya','female',1.57,{}),('shirt','male',1.70,{}),('tee','male',1.73,{}),
 ('panjabi','male',1.71,{}),('lungi','male',1.66,{'muscle':'averagemuscle'}),('shorts','male',1.72,{'muscle':'maxmuscle'}),('girl','female',1.12,{'age':'child'}),('boy','male',1.18,{'age':'child'})]
if __name__=='__main__':
    out={}
    for name,gen,h,kw in SPEC:
        v=shape(gen,**kw);kind='tee' if name=='boy' else name
        parts=outfit(kind,v);sc=height(v,h)
        for lod,tg in ((0,9000),(1,2600),(2,420)):
            tot=sum(len(p[1]) for p in parts);VV=[];FF=[];SRC=[];AT=[];o=0
            for pv,pf,src,slot,rgb in parts:
                if lod==2 and len(pf)<60 and slot==0:continue
                red=max(0,1-tg/tot)
                if len(pf)>24 and red>0:
                    nv,nf=fs.simplify(pv.astype('f4'),pf.astype('i4'),min(red,.985))
                else:nv,nf=pv,pf
                if len(nf)==0:continue
                _,ix=cKDTree(pv).query(nv)
                VV.append(nv);FF.append(nf+o);SRC.append(src[ix]);AT.append(np.tile([*rgb,slot],(len(nv),1)));o+=len(nv)
            VV=np.concatenate(VV).astype('f8');FF=np.concatenate(FF);SRC=np.concatenate(SRC);AT=np.concatenate(AT)
            wm=WM[SRC];fl=None
            for pn,p in POSES.items():
                q=posed(VV,wm,v,p)
                if pn[0]=='w' or pn in('stand','phone','point','cheer'):q[:,1]-=q[:,1].min()
                else:
                    if fl is None:fl=v[F['body']].reshape(-1,3)[:,1].min()
                    q[:,1]-=fl
                q=q*sc;n=vn(q,FF)
                a=np.zeros((len(q),14),'f4');a[:,:3]=q;a[:,3:6]=n;a[:,8:11]=AT[:,:3];a[:,11]=20;a[:,12]=AT[:,3];a[:,13]=.97 if name in('saree','lungi') else 1
                a[:,6]=VV[:,0]*sc;a[:,7]=VV[:,1]*sc
                out[f'{name}|{pn}|{lod}']=a[FF.reshape(-1)]
            print(name,lod,len(FF),flush=True)
    np.savez('/home/claude/k/humans.npz',**out)

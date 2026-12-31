# one upazila -> one file for the game. python3 make.py "Kala Para" kalapara kp
import sys,json,math,base64,duckdb,numpy as np,cv2,os
from shapely import wkb,STRtree
from shapely.geometry import shape,box,LineString,Point,Polygon
from shapely.ops import unary_union
from shapely.prepared import prep
I_,KEY=sys.argv[1:3];PX=KEY;HERE='/home/claude/bd/';c=duckdb.connect()
UP=shape(json.load(open(HERE+f'adm3s/{I_}.json'))['geometry']).buffer(0)
b=UP.bounds;LA=(b[1]+b[3])/2;LO=(b[0]+b[2])/2;KX=111320*math.cos(math.radians(LA));KZ=110650
def loc(g):   # metres; x east, z south
    from shapely import transform
    return transform(g,lambda p:np.c_[(p[:,0]-LO)*KX,-(p[:,1]-LA)*KZ])
U=loc(UP).buffer(0);REG=U.buffer(900).simplify(20);PR=prep(REG)
x0,z0,x1,z1=[int(math.floor(v/640)*640) for v in(U.bounds[0]-1000,U.bounds[1]-1000)]+[int(math.ceil(v/640)*640) for v in(U.bounds[2]+1000,U.bounds[3]+1000)]
print('box',x0,z0,x1,z1)
rd=lambda f,q:c.execute(f"select {q},g from '{HERE}{PX}_{f}.parquet'").fetchall()
G=lambda g:loc(wkb.loads(bytes(g)))
rng=np.random.default_rng(7)
# ---------------- roads: cut at the crossings, joined where nothing else meets, smoothed
CL=dict(motorway=0,trunk=0,primary=0,secondary=1,tertiary=2,unclassified=3,residential=4,living_street=4,service=4,track=5,path=5,footway=5)
HW=[3.7,3.55,3.3,2.5,1.75,1.05]
E=[];use={}
for cl,nm,fl,g in rd('road',"class,nm,road_flags"):
    if cl not in CL:continue
    g=G(g)
    if not PR.intersects(g):continue
    p=np.array(g.coords);s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];L=s[-1];br=np.zeros(len(p),bool);cuts=[]
    for f in fl or []:
        if 'is_bridge' in f['values']:
            a,e=f['between'] or (0,1);br|=(s>=a*L-.5)&(s<=e*L+.5)
    E.append([CL[cl],nm or '',p,br])
key=lambda q:(round(q[0]*5),round(q[1]*5))
for e in E:
    for q in e[2]:use[key(q)]=use.get(key(q),0)+1
    use[key(e[2][0])]+=10;use[key(e[2][-1])]+=10
P=[]
for cl,nm,p,br in E:
    a=0
    for i in range(1,len(p)):
        if i==len(p)-1 or use[key(p[i])]>1:P.append([cl,nm,p[a:i+1],br[a:i+1]]);a=i
# join pieces that simply go on
from collections import defaultdict
def ends():
    D=defaultdict(list)
    for i,e in enumerate(P):
        if e is None:continue
        D[key(e[2][0])].append((i,0));D[key(e[2][-1])].append((i,1))
    return D
D=ends();ch=1
while ch:
    ch=0
    for k in list(D):
        v=D[k]
        if len(v)!=2 or v[0][0]==v[1][0]:continue
        (i,s),(j,t)=v;A,Bq=P[i],P[j]
        if A is None or Bq is None or A[0]!=Bq[0]:continue
        a,ab=(A[2],A[3]) if s==1 else (A[2][::-1],A[3][::-1]);bb,bbb=(Bq[2],Bq[3]) if t==0 else (Bq[2][::-1],Bq[3][::-1])
        if len(a)+len(bb)>900:continue
        P[i]=[A[0],A[1] or Bq[1],np.r_[a,bb[1:]],np.r_[ab,bbb[1:]]];P[j]=None;ch+=1
        for q,o in((key(P[i][2][0]),0),(key(P[i][2][-1]),1)):D[q]=[w for w in D[q] if w[0] not in(i,j)]+[(i,o)]
        D[k]=[]
P=[e for e in P if e is not None and np.hypot(*np.diff(e[2],axis=0).T).sum()>4]
print('ways',len(P),'km',sum(np.hypot(*np.diff(e[2],axis=0).T).sum() for e in P)/1e3)
# ---------------- water
RIV=[];POND=[];SEA=[]
WL=dict(river=7,canal=3.6,stream=2.6,ditch=1.3,drain=1.3)
for st,cl,g in rd('water','subtype,class'):
    g=G(g)
    if not g.intersects(box(x0,z0,x1,z1)):continue
    if 'Line' in g.geom_type:
        if cl in WL:RIV.append(g.buffer(WL[cl]))
    elif 'Poly' in g.geom_type:
        a=g.area
        if st=='ocean':SEA.append(g.intersection(box(x0-3000,z0-3000,x1+3000,z1+3000)))
        elif st=='pond' or cl in('basin','swimming_pool') or a<2600 and st!='canal' and st!='river':POND.append(g)
        else:RIV.append(g)
sea=unary_union([g.intersection(box(x0-3000,z0-3000,x1+3000,z1+3000)) for g in SEA]) if SEA else Polygon()
print('water',len(RIV),'ponds',len(POND),'sea km2',sea.area/1e6)
# only the open sea has a beach; its arms between the islands are rivers
if not sea.is_empty:
    op=sea.buffer(-650).buffer(700).intersection(sea);RIV.append(sea.difference(op.buffer(1)));sea=op;print('open sea km2',sea.area/1e6)
ST=2.5;W,H=int((x1-x0)/ST),int((z1-z0)/ST);mask=np.zeros((H,W),np.uint8)
def fill(img,g,st,ox=x0,oz=z0,v=1):
    for q in(g.geoms if hasattr(g,'geoms') else [g]):
        if q.geom_type!='Polygon' or q.is_empty:continue
        f=lambda r:np.round((np.array(r.coords)-[ox,oz])/st*16-8).astype(np.int32)
        t=[f(q.exterior)]+[f(r) for r in q.interiors];cv2.fillPoly(img,t,v,lineType=cv2.LINE_8,shift=4)
for g in RIV+[sea]:fill(mask,g,ST)
# signed distance on a net of 5 m, only the blocks near a shore are kept
def sdf(mask):
    a=cv2.distanceTransform(mask,cv2.DIST_L2,5);a-=cv2.distanceTransform(1-mask,cv2.DIST_L2,5);a=cv2.blur(a*ST,(3,3));return np.clip(np.round(-a[::2,::2]*4)+128,0,255).astype(np.uint8)   # >128 land
def sparse(A,n=32):
    h,w=A.shape;h2,w2=-(-h//n),-(-w//n);A=np.pad(A,((0,h2*n-h),(0,w2*n-w)),mode='edge');B=A.reshape(h2,n,w2,n).transpose(0,2,1,3).reshape(-1,n*n);lo,hi=B.min(1),B.max(1);ix=np.where(lo==hi,lo.astype(np.int32),0);keep=np.nonzero(lo!=hi)[0];ix[keep]=256+np.arange(len(keep));return w2,h2,ix.astype(np.uint16) if len(keep)<65000 else ix.astype(np.uint32),B[keep]
wat=sdf(mask);wS=sparse(wat);print('water blocks',wS[3].shape,wS[2].dtype,wS[3].nbytes/1e6)
near=lambda x,z:wat[min(max(int((z-z0)/5),0),wat.shape[0]-1),min(max(int((x-x0)/5),0),wat.shape[1]-1)]
# ---------------- the roads' height: over water it is a bridge
OUT=[];BRG=[]
for cl,nm,p,br in P:
    ln=LineString(p).simplify(.35);q=np.array(ln.coords)
    # corners rounded, points not further apart than 14 m
    if len(q)>2:
        o=[q[0]]
        for i in range(1,len(q)-1):
            a,m,e=q[i-1],q[i],q[i+1];la,le=np.hypot(*(m-a)),np.hypot(*(e-m));r=min(la*.42,le*.42,9.);A=m+(a-m)/la*r;C=m+(e-m)/le*r;o+=[A,.25*A+.5*m+.25*C,C] if r>1. else [m]
        q=np.array(o+[q[-1]])
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];keep=np.r_[True,np.diff(s)>.05];q,s=q[keep],s[keep];L=s[-1]
    if L<3:continue
    n=max(2,int(math.ceil(L/3))+1);t=np.linspace(0,L,n);xy=np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])];w=np.array([near(*v)<128 for v in xy])
    s0=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];
    if br.any():w|=np.interp(t,s0*(L/s0[-1]),br.astype(float))>.5
    # spans
    sp=[];i=0
    while i<n:
        if w[i]:
            j=i
            while j+1<n and w[j+1:j+5].any():j+=1
            sp.append([max(0,t[i]-3),min(L,t[j]+3)]);i=j+1
        else:i+=1
    y=lambda u:4+sum(0 for _ in())
    prof=[]
    for a,e in sp:
        l=e-a
        if l>34 and cl<5:
            rise=min(7.2,1.2+l*.045);sl=.055 if cl<3 else .075;room=min(a,L-e);rise=min(rise,max(0,room)*sl+l*.02)
            prof.append((a,e,rise,rise/sl))
        BRG.append((round(l),cl))
    def Y(u):
        v=0.
        for a,e,r,k in prof:
            if a<=u<=e:m=1.;v=max(v,r*(1+.10*math.sin(math.pi*(u-a)/(e-a))))
            else:
                d=(a-u if u<a else u-e)/max(k,1);
                if d<1:f=1-d;v=max(v,r*f*f*(3-2*f))
        return 4+v
    T=set(s.tolist())|set(np.arange(0,L,16.).tolist())
    for a,e,r,k in prof:T|=set(np.arange(max(0,a-k),min(L,e+k),5.).tolist())
    for a,e in sp:T|={a,e}
    T=np.array(sorted(T));T=T[np.r_[True,np.diff(T)>.6]];T[-1]=L
    X=np.interp(T,s,q[:,0]);Z=np.interp(T,s,q[:,1]);B=[any(a-.1<=u<=e+.1 for a,e in sp) for u in T];OUT.append([cl,nm,X,Z,[Y(u) for u in T],B])
print('points',sum(len(o[2]) for o in OUT),'bridges',len(BRG),sorted(BRG)[-8:])
# a way that joins a raised one climbs up to it
for it in range(4):
    top={};ch=0
    for o in OUT:
        for e in(0,-1):k=key((o[2][e],o[3][e]));top[k]=max(top.get(k,4),o[4][e])
    for o in OUT:
        s_=np.r_[0,np.cumsum(np.hypot(np.diff(o[2]),np.diff(o[3])))];L=s_[-1];y=np.array(o[4])
        for e,d in((0,s_),(-1,L-s_)):
            t=top[key((o[2][e],o[3][e]))]
            if t>o[4][e]+.08:
                k=max((t-4)/.075,8.);f=np.clip(1-d/k,0,1);y=np.maximum(y,4+(t-4)*f*f*(3-2*f));ch+=1
        o[4]=y.tolist()
    if not ch:break
print('joined heights',it,ch)
# ---------------- buildings
pl=[(nm,cat,Point(G(g))) for nm,cat,g in rd('place','nm,cat')]
rows=[]
for a_,ds,cl,g in rd('bld','id,ds,class'):
    g=G(g)
    if PR.contains(g.centroid) and g.area>9:rows.append((g,cl))
cen=np.array([g.centroid.coords[0] for g,_ in rows]);print('buildings',len(rows))
lines=[LineString(np.c_[o[2],o[3]]) for o in OUT];tr=STRtree(lines)
from scipy.spatial import cKDTree
kd=cKDTree(cen);den=np.array([len(v) for v in kd.query_ball_point(cen,110)])
tw=[]
for nm,cl,g in rd('div','nm,class'):
    if cl in('town','city'):tw.append((nm,G(g).coords[0]))
CF0=__import__('places_'+KEY)
if not tw:tw=[(KEY,CF0.GARAGE)]
print('towns',tw)
NM=['thome0','thome1','thome2','thome3','khut0','khut1']+[f'tshop{i}' for i in range(12)]+[f'nh{i}' for i in range(6)]+['hs0','hs1','hs2','hs3','old0','old1','rest0','rest1','rest2','schl','mosq','bterm','gudam','hot1','hot3'];DM=dict(thome=(9.4,9.2),khut=(9,8.4),tshop=(6.9,7.8),nh=(13,14.6),hs=(13.4,13),old=(13.4,13),rest=(11.2,11),schl=(29,21),mosq=(17,15),bterm=(50,15),gudam=(17.5,11),hot=(32,25))
sch=[p for nm,cat,p in pl if cat in('place_of_learning','high_school','college_university','education','elementary_school')];hos=[p for nm,cat,p in pl if cat in('hotel','resort')]
BL=[];taken=[];MV={}
HU={k:np.array(v) for k,v in json.load(open(HERE+'hulls.json')).items() if v}
def rim_(n,x,z,h,s):
    p=HU[n];p=np.r_[p,(p+np.roll(p,1,0))/2]*s;c,q=math.cos(h),math.sin(h);return np.c_[x+c*p[:,0]+q*p[:,1],z-q*p[:,0]+c*p[:,1]]
def tight(n,x,z,h,s,room):
    # how far it reaches onto a road, and which way is out
    P_=rim_(n,x,z,h,s);bb=Polygon(P_[:len(P_)//2]);worst=0;out=None
    for k in tr.query(bb.buffer(4.9),predicate='intersects'):
        w=HW[OUT[k][0]]+room[OUT[k][0]];d=bb.distance(lines[k])
        if d<w:
            a=lines[k].interpolate(lines[k].project(Point(x,z)));v=np.array([x-a.x,z-a.y]);l=np.hypot(*v)
            # reaching over the middle counts by how deep it goes
            t=w-d if d>0 else w+max(((P_-[a.x,a.y])@(-v/max(l,.01))).max(),.5)
            if t>worst:worst=t;out=v/max(l,.01)
    return worst,out
def off_road(n,x,z,h,s):
    R_=[1.6,1.6,1.5,1.2,.9,.7]
    for sc in(s,s*.86,s*.74):
        if sc<.5:break
        X,Z=x,z
        for it in range(7):
            t,o=tight(n,X,Z,h,sc,R_)
            if t<=0:
                if min(near(*p) for p in rim_(n,X,Z,h,sc))<128:break
                MV['moved']=MV.get('moved',0)+(math.hypot(X-x,Z-z)>.1);return X,Z,sc
            if math.hypot(X-x,Z-z)>9:break
            X+=o[0]*(t+.1);Z+=o[1]*(t+.1)
    return None
order=np.argsort([-g.area for g,_ in rows]);cell={}
sd=0
for i in order:
    g,cl=rows[i];r=g.minimum_rotated_rectangle;q=np.array(r.exterior.coords)[:4];e0,e1=q[1]-q[0],q[2]-q[1];w,d=np.hypot(*e0),np.hypot(*e1);cx,cz=cen[i];A=w*d
    if near(cx,cz)<128+12 or sea.distance(Point(cx,cz))<58:continue
    j=tr.query(Point(cx,cz),predicate='dwithin',distance=60);nd=1e9;nq=None;nc=9;nmn=1e9
    for k in j:
        dd=lines[k].distance(Point(cx,cz))-HW[OUT[k][0]]
        if OUT[k][0]<=3:nmn=min(nmn,dd)
        if dd<nd:nd=dd;nc=OUT[k][0];z_=lines[k].interpolate(lines[k].project(Point(cx,cz)));nq=np.array(z_.coords[0])
    cand=[e0/max(w,.1),-e0/max(w,.1),e1/max(d,.1),-e1/max(d,.1)]
    if nq is not None:f=max(cand,key=lambda v:v@(nq-cen[i]))
    else:f=cand[rng.integers(4)]
    dt=min((math.hypot(cx-t[1][0],cz-t[1][1]) for t in tw),default=9e9);town=dt<1500;u=rng.random();pt=Point(cx,cz)
    if A>190 and any(p.distance(pt)<70 for p in sch):n='schl'
    elif A>150 and town and any(p.distance(pt)<60 for p in hos):n=['hot1','hot3','hs1','hs3'][rng.integers(4)]
    elif A>520:n='gudam' if u<.6 else 'schl'
    elif 85<A<330 and u<.022:n='mosq'
    elif nmn<13 and den[i]>(42 if not town else 30) and A<150 and u<.8:n=f'tshop{rng.integers(12)}'
    elif town and A>62 and u<.62:n=f'nh{rng.integers(6)}'
    elif A>200:n=['schl','hs0','old0','hs2','gudam'][rng.integers(5)]
    elif A>120 and u<.45:n=['hs0','hs1','hs2','hs3','old0','old1'][rng.integers(6)]
    else:n=f'thome{rng.integers(4)}' if u<.78 else f'khut{rng.integers(2)}'
    mw,md=DM[n.rstrip('0123456789')];sc=min(1.25,max(.52,math.sqrt(A/(mw*md))));
    if n[:2] in('nh','ts'):sc=max(.72,min(sc,1.05))
    if n=='mosq':sc=max(.7,sc)
    rad=math.hypot(mw,md)*.5*sc;hf=md*.5*sc
    # nothing of it, not its steps nor its flagpole, on any road: step back, turn smaller, or stay away
    yaw=math.atan2(f[0],f[1]);q_=off_road(n,cx,cz,yaw,sc)
    if q_ is None:
        MV['away']=MV.get('away',0)+1
        for n in(f'thome{rng.integers(4)}',f'khut{rng.integers(2)}'):
            q_=off_road(n,cx,cz,yaw,.8)
            if q_:break
        if q_ is None:continue
        mw,md=DM[n.rstrip('0123456789')]
    cx,cz,sc=q_;rad=math.hypot(mw,md)*.5*sc
    # not into another
    ck=(int(cx//24),int(cz//24));bad=False
    for a in(-1,0,1):
        for e in(-1,0,1):
            for X,Z,R_ in cell.get((ck[0]+a,ck[1]+e),()):
                if math.hypot(X-cx,Z-cz)<(R_+rad)*.74:bad=True
    if bad:sd+=1;continue
    cell.setdefault(ck,[]).append((cx,cz,rad));BL.append((cx,cz,math.atan2(f[0],f[1]),sc,NM.index(n)))
print('kept off the roads',MV);print('placed',len(BL),'too close',sd);from collections import Counter;print(Counter(NM[b[4]].rstrip('0123456789') for b in BL))
# ---------------- the game's own places: hospital, yard, pumps, garage, each on free ground beside a real road
import importlib;CF=importlib.import_module('places_'+KEY);CLR=[];BA=np.array([(b[0],b[1]) for b in BL]);SITE=[];FP=[]
def spot_(tx,tz,off,R,mx,ok=lambda dx,dz:True,cmax=2):
    best=None
    for o in OUT:
        if o[0]>cmax:continue
        X,Z,Y_=o[2],o[3],o[4]
        if min(np.hypot(X-tx,Z-tz))>mx:continue
        for i in range(1,len(X)-1):
            d=math.hypot(X[i]-tx,Z[i]-tz)
            if d>mx or max(Y_[max(0,i-3):i+4])>4.05:continue
            u,v=X[i+1]-X[i-1],Z[i+1]-Z[i-1];l=math.hypot(u,v);u/=l;v/=l
            if not ok(u,v):continue
            for s in(-1,1):
                cx,cz=X[i]-v*s*off,Z[i]+u*s*off
                if any(near(cx+a*R,cz+b*R)<128+20 for a,b in((0,0),(1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7))):continue
                if any(math.hypot(cx-c[0],cz-c[1])<R+c[2]+6 for c in CLR):continue
                bad=0
                for k in tr.query(Point(cx,cz).buffer(R-3)):
                    if lines[k].distance(Point(cx,cz))<min(R-3,off-1.5):bad=1;break
                if any(max(OUT[k][4])>4.4 and min([math.hypot(a-cx,b-cz) for a,b,c_ in zip(OUT[k][2],OUT[k][3],OUT[k][4]) if c_>4.3] or [99])<48 for k in tr.query(Point(cx,cz).buffer(50))):continue
                if bad:continue
                n=(np.hypot(BA[:,0]-cx,BA[:,1]-cz)<R+4).sum();sc=d+n*45
                if best is None or sc<best[0]:best=(sc,cx,cz,math.atan2(X[i]-cx,Z[i]-cz),n)
    return best
for n,en,x,z in CF.HOSP:
    q=spot_(x,z,26.6,29,1500) or spot_(x,z,26.6,29,6000,cmax=3) or spot_(x,z,26.6,29,15000,cmax=4);CLR.append([q[1],q[2],31]);SITE.append(['h',round(q[1],2),round(q[2],2),round(q[3],4),n,en]);print('hospital',q)
for x,z in CF.YARD:
    q=spot_(x,z,26.6,29,2500) or spot_(x,z,26.6,29,8000,cmax=3) or spot_(x,z,26.6,29,15000,cmax=4);CLR.append([q[1],q[2],31]);SITE.append(['y',round(q[1],2),round(q[2],2),round(q[3],4),'রেকার ইয়ার্ড','Recovery Yard']);print('yard',q)
# the garage opens to the west, so the road must lie west of it
def gar(cm=3,far=6000,tl=.2):
    best=None
    for o in OUT:
        if o[0]>cm:continue
        X,Z,Y_=o[2],o[3],o[4]
        for i in range(1,len(X)-1):
            d=math.hypot(X[i]-CF.GARAGE[0],Z[i]-CF.GARAGE[1])
            if d>far or max(Y_[max(0,i-3):i+4])>4.05:continue
            u,v=X[i+1]-X[i-1],Z[i+1]-Z[i-1];l=math.hypot(u,v)
            if abs(u/l)>tl:continue
            gx,gz=X[i]+50,Z[i];cx,cz=gx,gz-6
            if any(near(cx+a*40,cz+b*40)<128+20 for a in(-1,0,1) for b in(-1,0,1)):continue
            if any(math.hypot(cx-c[0],cz-c[1])<48+c[2] for c in CLR):continue
            if any(lines[k].distance(Point(cx,cz))<40 for k in tr.query(Point(cx,cz).buffer(40))):continue
            n=(np.hypot(BA[:,0]-cx,BA[:,1]-cz)<44).sum();sc=d*.5+n*60
            if best is None or sc<best[0]:best=(sc,gx,gz,n,d)
    return best
q=gar() or gar(4,9000,.25) or gar(4,20000,.35);print('garage',q);GARP=[round(q[1],2),round(q[2],2)];CLR+= [[q[1],q[2]-6,42],[q[1]-34,q[2],9]]
for x,z in CF.PUMP:
    q=spot_(x,z,13.2,13,2600,cmax=3)
    if q:CLR.append([q[1],q[2],14.5]);FP.append([round(q[1],2),round(q[2],2),round(q[3],4)])
print('pumps',FP)
BL=[b for b in BL if not any(math.hypot(b[0]-c[0],b[1]-c[1])<c[2]+4 for c in CLR)];print('left',len(BL))
# ---------------- look once more: does anything stand on a road?
bad=[]
for b in BL+[(q[0],q[1],q[2],1.,'fpump') for q in FP]+[(q[1],q[2],q[3],1.,'hosp' if q[0]=='h' else 'dyard') for q in SITE]:
    n=b[4] if isinstance(b[4],str) else NM[b[4]];t,_=tight(n,b[0],b[1],b[2],b[3],[.3]*6)
    if t>0:bad.append((n,round(b[0]),round(b[1]),round(t,1)))
print('ON A ROAD',len(bad),bad[:12])
# ---------------- raised, trodden ground round the houses; 10 m
pw,ph=int((x1-x0)/10),int((z1-z0)/10);pad=np.zeros((ph,pw),np.uint8)
for cx,cz,_,s,k in BL:cv2.circle(pad,(int(((cx-x0)/10)*16-8),int(((cz-z0)/10)*16-8)),int(16*(.9+DM[NM[k].rstrip('0123456789')][0]*s*.075)),255,-1,shift=4)
pad=cv2.GaussianBlur(pad,(3,3),0);pS=sparse(pad);print('pads',pS[3].shape)
# ---------------- what grows: 20 m. 0 crops 1 grass 2 wood 3 mangrove 4 sand 5 fish ponds 6 town ; and how near the sea
tw_,th_=int((x1-x0)/20),int((z1-z0)/20);typ=np.zeros((th_,tw_),np.uint8)
for st,v in(('grass',1),('shrub',1),('wetland',1),('barren',1),('forest',2),('mangrove',3)):
    for s_,g in rd('cover','subtype'):
        if s_==st:fill(typ,G(g),20,v=v)
for st,cl,g in rd('use','subtype,class'):
    g=G(g)
    if 'Poly' not in g.geom_type:continue
    if st=='aquaculture':fill(typ,g,20,v=5)
for st,cl,g in rd('land','subtype,class'):
    g=G(g)
    if 'Poly' in g.geom_type and cl in('beach','sand'):fill(typ,g,20,v=4)
    if 'Poly' in g.geom_type and cl in('wood','forest'):fill(typ,g,20,v=2)
print('kinds',np.bincount(typ.ravel(),minlength=7))
sm=np.zeros((th_,tw_),np.uint8);fill(sm,sea,20);sd_=cv2.distanceTransform(1-sm,cv2.DIST_L2,5)*20;sea8=np.where(sm>0,0,np.clip(sd_/2,1,255)).astype(np.uint8);aS=sparse(sea8);tS=sparse(typ)
# ---------------- unions, places
un=[]
import pickle
if not os.path.exists(HERE+'adm4.pkl'):
    F_=[(f['properties']['shapeName'],shape(f['geometry'])) for f in json.load(open(HERE+'adm4.geojson'))['features']];pickle.dump(F_,open(HERE+'adm4.pkl','wb'))
for sn_,g in pickle.load(open(HERE+'adm4.pkl','rb')):
    f=dict(properties=dict(shapeName=sn_))
    if not g.intersects(UP):continue
    k=loc(g).buffer(0).intersection(U)
    if k.area>.3e6:
        for q in(k.geoms if hasattr(k,'geoms') else [k]):
            if q.area>.3e6:un.append([f['properties']['shapeName'],[int(v) for v in np.array(q.simplify(35).exterior.coords).ravel()]])
print('unions',[(u[0],len(u[1])//2) for u in un])
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def sj(S):return dict(w=S[0],h=S[1],t=S[2].dtype.itemsize,i=b64(S[2]),b=b64(S[3]))
names=sorted(set(o[1] for o in OUT));head=[];pts=[]
for cl,nm,X,Z,Y_,B in OUT:
    a=np.round(np.array(X)*100).astype(int);e=np.round(np.array(Z)*100).astype(int);head+=[cl,names.index(nm),len(X),a[0],e[0]];dx=np.r_[0,np.diff(a)];dz=np.r_[0,np.diff(e)];assert abs(dx).max()<32000 and abs(dz).max()<32000;pts.append(np.c_[dx,dz,np.round((np.array(Y_)-4)*100)*2+np.array(B)])
pts=np.concatenate(pts)
PLC=[dict(k=k,n=n,en=e,x=x,z=z,s=t,i='',c=c) for k,n,e,x,z,t,c in CF.P]
BL.sort(key=lambda b:(int((b[1]-z0)//128),int((b[0]-x0)//128)));BS=min(1.6,round(65000/max(x1-x0,z1-z0),3));Bx=np.array([[round((b[0]-x0)*BS),round((b[1]-z0)*BS)] for b in BL],np.uint16);By=np.array([[round((b[2]%(2*math.pi))/(2*math.pi)*256)%256,round(b[3]*100),b[4]] for b in BL],np.uint8)
PO=[]
for g in POND:
    if not PR.contains(g.centroid):continue
    q=np.array(g.minimum_rotated_rectangle.exterior.coords)[:4];e0,e1=q[1]-q[0],q[2]-q[1];w,d=np.hypot(*e0),np.hypot(*e1);cx,cz=g.centroid.coords[0]
    if g.area<60 or min(w,d)<7 or near(cx,cz)<128+60:continue
    PO.append([cx,cz,w/2,d/2,math.atan2(-e0[1],e0[0])])
print('ponds',len(PO))
J=dict(key=KEY,la=LA,lo=LO,kx=KX,kz=KZ,box=[x0,z0,x1,z1],names=names,head=b64(np.array(head,np.int32)),pts=b64(pts.astype(np.int16)),np=len(pts),hb={n:[round(float(v),2) for v in(HU[n][:,0].min(),HU[n][:,0].max(),HU[n][:,1].min(),HU[n][:,1].max())] for n in NM},places=PLC,sites=SITE,pumps=FP,gar=GARP,clr=[[round(float(v),1) for v in c] for c in CLR],nb=len(BL),bs=BS,bx=b64(Bx),by=b64(By),bn=NM,ponds=[round(float(v),2) for p in PO for v in p],water=sj(wS),pad=sj(pS),typ=sj(tS),sea=sj(aS),unions=un,edge=[int(v) for q in(U.geoms if hasattr(U,'geoms') else [U]) if q.area>2e6 for v in [0x7fffffff]+np.array(q.simplify(12).exterior.coords).ravel().tolist()],pl=[[nm,cat,round(p.x),round(p.y)] for nm,cat,p in pl if PR.contains(p)],towns=[[n,round(p[0]),round(p[1])] for n,p in tw])
os.makedirs(HERE+'out',exist_ok=True);json.dump(J,open(HERE+f'out/{KEY}.json','w'),ensure_ascii=False,separators=(',',':'));print('file MB',os.path.getsize(HERE+f'out/{KEY}.json')/1e6,{k:round(len(json.dumps(v))/1e6,2) for k,v in J.items() if len(json.dumps(v))>1e5})
pickle.dump(dict(OUT=OUT,RIV=RIV,POND=POND,sea=sea,U=U,BL=BL,NM=NM,box=(x0,z0,x1,z1),tw=tw),open(HERE+f'out/{KEY}.pkl','wb'))

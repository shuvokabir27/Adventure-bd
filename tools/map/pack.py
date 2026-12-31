# out/KEY.json -> the file the game loads (gz in a json), and the index of all that is ready
import json,os,sys,gzip,base64,math,numpy as np,pickle,hashlib
from shapely.geometry import shape,Point,LineString,Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
from unames import UN
HERE='/home/claude/bd/';OUT='/home/claude/kuakata-game/kuakata/bd/';M=json.load(open('meta.json'));UJ=json.load(open('unions.json'));N,G,A=pickle.load(open('adj.pkl','rb'))
for i in range(545):
    pass
ready=[k for k in M if os.path.exists(f'out/{k}.json')];I2K={M[k]['i']:k for k in ready};print('ready',ready)
IX=json.load(open(OUT+'index.json')) if os.path.exists(OUT+'index.json') and '-f' not in sys.argv else dict(u={})
full={k:shape(json.load(open(f"adm3s/{M[k]['i']}.json"))['geometry']).buffer(0) for k in ready}
def roads(J):
    H=np.frombuffer(base64.b64decode(J['head']),np.int32).reshape(-1,5);Q=np.frombuffer(base64.b64decode(J['pts']),np.int16).reshape(-1,3).astype(float);o=0
    for c,nm,n,x,z in H:
        yield c,np.cumsum(Q[o:o+n,:2],0)/100+[x/100,z/100],Q[o:o+n,2].astype(int)&1;o+=n
def box_(J):   # a head in json, then the big nets as plain bytes
    B=[];o=[0]
    def put(b):
        b=base64.b64decode(b);r=['@',o[0],len(b)];b+=b'\0'*(-len(b)%4);B.append(b);o[0]+=len(b);return r
    J=dict(J)
    for k in('head','pts','bx','by'):J[k]=put(J[k])
    for k in('water','pad','typ','sea'):J[k]=dict(J[k],i=put(J[k]['i']),b=put(J[k]['b']))
    h=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();h+=b' '*(-len(h)%4);return len(h).to_bytes(4,'little')+h+b''.join(B)
NET={}
def net(k):
    if k in NET:return NET[k]
    f=f'out/{k}.net.pkl'
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(f'out/{k}.json'):NET[k]=pickle.load(open(f,'rb'));return NET[k]
    J=json.load(open(f'out/{k}.json'));S=[];id_={};E=[]
    for c,q,b in roads(J):
        if c>4:continue
        I=[id_.setdefault((round(a*20),round(e*20)),len(id_)) for a,e in q]
        for i in range(len(q)-1):
            E.append((I[i],I[i+1]));d=q[i+1]-q[i];l=math.hypot(*d) or 1
            for t in np.arange(0,l,8):S.append((*(q[i]+d*t/l),*(d/l),c,b[i] and b[i+1],I[i]))
    E=np.array(E);n=len(id_);_,lb=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)),False);main=np.bincount(lb).argmax();S=np.array([s for s in S if lb[int(s[6])]==main])
    NET[k]=(S,round((lb==main).mean(),2),(J['la'],J['lo'],J['kx'],J['kz']));pickle.dump(NET[k],open(f,'wb'));return NET[k]
u={}
for k in ready:
    J=json.load(open(f'out/{k}.json'));LA,LO,KX,KZ=J['la'],J['lo'],J['kx'],J['kz'];ll=lambda x,z:(x/KX+LO,-z/KZ+LA);xz=lambda lo,la:((lo-LO)*KX,-(la-LA)*KZ)
    S,mn,_=net(k);T=cKDTree(S[:,:2])
    # ways out: where a road crosses to a neighbour that is ready
    X={};U=full[k]
    from shapely import contains_xy
    P_=np.c_[S[:,0]/KX+LO,-S[:,1]/KZ+LA];inn=contains_xy(U,P_[:,0],P_[:,1])
    for j in A[M[k]['i']]:
        m=I2K.get(j)
        if not m:continue
        im=contains_xy(full[m],P_[:,0],P_[:,1])&~inn;w=np.nonzero(im)[0]
        if not len(w):continue
        # deep enough into it (three hundred metres), on the largest road
        from shapely import distance,points
        # the road has to be of the great net of the next sheet as well
        S2,_,(a2,o2_,kx2,kz2)=net(m);d2=cKDTree(S2[:,:2]).query(np.c_[(P_[w,0]-o2_)*kx2,-(P_[w,1]-a2)*kz2])[0];w=w[d2<14]
        if not len(w):continue
        dd=distance(U,points(P_[w]))*107000;ok=w[(dd>260)&(dd<420)&(S[w,5]==0)]
        if not len(ok) or S[ok,4].min()>S[w,4].min():
            o2=w[(dd>200)&(dd<800)]
            if len(o2) and (not len(ok) or S[o2,4].min()<S[ok,4].min()):ok=o2
        if not len(ok):continue
        cm=S[ok,4].min();ok=ok[S[ok,4]==cm]
        if cm>3:continue
        # among those of the same size, the one nearest the line between the two towns
        ca=xz(*full[m].centroid.coords[0]);cb=xz(*U.centroid.coords[0]);sc=np.hypot(S[ok,0]-ca[0],S[ok,1]-ca[1])+np.hypot(S[ok,0]-cb[0],S[ok,1]-cb[1]);i=ok[sc.argmin()];X[m]=[round(float(S[i,0]),1),round(float(S[i,1]),1),int(cm)]
    if k!='kalapara':
        PL=json.load(open(f'P_{k}.json'));out=[];used=[]
        def add(key,n,e,x,z,s,c,far):
            d,i=T.query((x,z),k=min(400,len(S)));best=None
            for a,q in zip(d,i):
                r=S[q]
                if a>far or r[5]:continue
                v=a+[0,0,0,40,220][int(r[4])]
                if best is None or v<best[0]:best=(v,q)
            if best is None:return
            q=S[best[1]];w=[3.65,3.2,2.75,2.2,1.6][int(q[4])]+1.2;sd=np.sign((x-q[0])*-q[3]+(z-q[1])*q[2]) or 1;Y=(q[0]-q[3]*w*sd,q[1]+q[2]*w*sd)
            if any(n==t[2] or math.hypot(Y[0]-t[0],Y[1]-t[1])<160 for t in used):return
            used.append((*Y,n));out.append(dict(k=key,n=n,en=e,x=round(float(Y[0]),1),z=round(float(Y[1]),1),s=s,i='',c=c))
        for p in PL[:1]:add(p[0],p[1].replace(' সদর শহর',' শহর'),*p[2:],1500)
        for i,(e,lo,la) in enumerate(UJ[k]):
            if e in UN[k]:add('u%d'%i,UN[k][e],e,*xz(lo,la),'ইউনিয়ন','#4c8c1e',2500)
        for p in PL[1:]:
            bnm=p[1]
            add(p[0],bnm,p[2] if p[2]!=p[1] else '',p[3],p[4],p[5],p[6],900)
        J['places']=out;J['pl']=[]
        raw=box_(J);gz=gzip.compress(raw,9,mtime=0);v=hashlib.md5(gz).hexdigest()[:8]
        json.dump(dict(gz=base64.b64encode(gz).decode()),open(OUT+k+'.json','w'));print(k,'raw',round(len(raw)/1e6,1),'gz',round(len(gz)/1e6,2),'places',len(out),'exits',X,'mainnet',mn)
    else:v='0';print(k,'exits',X)
    u[k]=dict(n=M[k]['n'],en=M[k]['en'],d=M[k]['d'],o=[LO,LA,KX,KZ],v=v,x=X,g=M[k]['i'],b=[[round(v*20000) for c_ in q.exterior.coords[:-1] for v in c_] for q in(lambda s_:s_.geoms if hasattr(s_,'geoms') else [s_])(U.simplify(.0005)) if q.area>1e-5])
AL=[]
for g in G:
    s=g.simplify(.004);R=[]
    for q in(s.geoms if hasattr(s,'geoms') else [s]):
        if q.area>2e-5 or not hasattr(s,'geoms'):R.append([round(v*1000) for c in q.exterior.coords[:-1] for v in c])
    AL.append(R)
json.dump(dict(u=u,a=AL),open(OUT+'index.json','w'),ensure_ascii=False,separators=(',',':'));print('index KB',os.path.getsize(OUT+'index.json')//1024)

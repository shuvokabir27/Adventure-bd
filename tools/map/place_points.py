# all places one can drive to -> out/KEY_p.json (small, loaded beside the map)
import sys,json,base64,unicodedata,numpy as np,math,importlib
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
K=sys.argv[1];sys.path.insert(0,'/home/claude/bd');V=importlib.import_module('villages_'+K);P=importlib.import_module('places_'+K).P
J=json.load(open(f'/home/claude/bd/out/{K}.json'));G=json.load(open(f'/home/claude/bd/gn_{K}.json'))
H=np.frombuffer(base64.b64decode(J['head']),np.int32).reshape(-1,5);Q=np.frombuffer(base64.b64decode(J['pts']),np.int16).reshape(-1,3).astype(float)
o=0;S=[];id_={};A=[];Bk=[];W=[1.0]*0
for c,nm,n,x,z in H:
    q=np.cumsum(Q[o:o+n,:2],0)/100+[x/100,z/100];b=Q[o:o+n,2].astype(int)&1;o+=n;L=np.hypot(*np.diff(q,axis=0).T).sum()
    if c>4:continue
    I=[id_.setdefault((round(a*20),round(e*20)),len(id_)) for a,e in q]
    for i in range(n-1):
        A.append((I[i],I[i+1]));d=q[i+1]-q[i];l=math.hypot(*d) or 1
        for t in np.arange(0,l,8):S.append((*(q[i]+d*t/l),*(d/l),c,b[i] and b[i+1],I[i]))
A=np.array(A);n=len(id_);_,lb=connected_components(coo_matrix((np.ones(len(A)),(A[:,0],A[:,1])),(n,n)),False);main=np.bincount(lb).argmax()
S=np.array([s for s in S if lb[int(s[6])]==main]);T=cKDTree(S[:,:2]);print('samples',len(S))
def snap(x,z,far,br=False):
    d,i=T.query((x,z),k=400);best=None
    for a,k in zip(d,i):
        s=S[k]
        if a>far or s[5] and not br:continue
        v=a+[0,0,0,40,220][int(s[4])]
        if best is None or v<best[0]:best=(v,k,a)
    return best
out=[];used=[]
def add(k,n,e,x,z,s,c,far,vil=0,br=False):
    b=snap(x,z,far,br)
    if b is None:print('no road',e,x,z);return
    q=S[b[1]];w=[3.65,3.2,2.75,2.2,1.6][int(q[4])]+1.2;sd=np.sign((x-q[0])*-q[3]+(z-q[1])*q[2]) or 1
    if vil and any(math.hypot(q[0]-u[0],q[1]-u[1])<330 or n==u[2] and math.hypot(q[0]-u[0],q[1]-u[1])<1500 for u in used):return
    X,Z=(q[0],q[1]) if br else (q[0]-q[3]*w*sd,q[1]+q[2]*w*sd)
    used.append((q[0],q[1],n));out.append(dict(k=k,n=n,en=e,x=round(X,1),z=round(Z,1),s=s,i='',c=c,**({'v':1} if vil else {})))
for k,n,e,x,z,s,c in P:
    if k in V.MOVE:n,e,x,z=V.MOVE[k];add(k,n,e,x,z,s,c,900)
    else:used.append((x,z,n));out.append(dict(k=k,n=n,en=e,x=x,z=z,s=s,i='',c=c))
for t in V.X:add(*t[:7],1500,br=t[0] in('kbr','hbr','mbr'))
plain=lambda s:''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c))
i=0;miss=set()
for u,nm,_,x,z,al,_d in sorted(G,key=lambda r:(r[0],r[1],r[3])):
    e=plain(nm)
    if u in('?','Sarikkhali') or e in V.SKIP:continue
    if e not in V.BN:miss.add(e);continue
    i+=1;add('v%d'%i,V.BN[e],V.FIXEN.get(e,e),x,z,V.UN[u] if u=='Paurashava' else V.UN[u]+'ের গ্রাম' if V.UN[u].endswith('ন') else V.UN[u]+'র গ্রাম','#4c8c1e',900,1)
print('missing',miss);print(len(out),'places,',sum('v' in p for p in out),'villages');json.dump(out,open(f'/home/claude/bd/out/{K}_p.json','w'),ensure_ascii=False,separators=(',',':'))

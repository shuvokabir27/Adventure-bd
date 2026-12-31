import json,sys,math,numpy as np
exec(open('pack.py').read().split("u={}\nfor k in ready")[0])
k,m=sys.argv[1:3];J=json.load(open(f'out/{k}.json'));LA,LO,KX,KZ=J['la'],J['lo'],J['kx'],J['kz']
from shapely import contains_xy
id_={};E=[];cl={};R=list(roads(J))
for c,q,b in R:
    if c>4:continue
    I=[id_.setdefault((round(a*20),round(e*20)),len(id_)) for a,e in q]
    E+=list(zip(I[:-1],I[1:]))
    for i in I:cl[i]=min(cl.get(i,9),c)
E=np.array(E);n=len(id_);_,lb=connected_components(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)),False);P=np.array(list(id_))/20
B=np.bincount(lb);o=np.argsort(-B)[:8];print('parts',[(int(i),int(B[i]),P[lb==i].min(0).round().tolist(),P[lb==i].max(0).round().tolist()) for i in o])
pl=np.c_[P[:,0]/KX+LO,-P[:,1]/KZ+LA];im=contains_xy(full[m],pl[:,0],pl[:,1]);ca=np.array([cl[i] for i in range(n)])
for q in range(4):
    w=np.nonzero(im&(ca==q))[0];print('class',q,len(w),[(int(lb[i]),P[i].round().tolist()) for i in w[::max(1,len(w)//5)]])
T=cKDTree(P[lb==o[0]]);d,i=T.query(P[lb==o[1]]);w=np.argsort(d)[:6];print([(round(float(d[j]),2),P[lb==o[1]][j].round(1).tolist(),int(ca[lb==o[1]][j]),P[lb==o[0]][i[j]].round(1).tolist()) for j in w])
import duckdb;c=duckdb.connect();c.execute('load spatial');x,z=P[lb==o[1]][w[0]];lo,la=x/KX+LO,-z/KZ+LA
print(c.execute(f"select class,subtype,nm,ST_AsText(ST_StartPoint(ST_GeomFromWKB(g))),ST_AsText(ST_EndPoint(ST_GeomFromWKB(g))),ST_Length(ST_GeomFromWKB(g))*107000 from '{k}_road.parquet' where ST_Distance(ST_GeomFromWKB(g),ST_Point({lo},{la}))<0.0006").fetchall())
print('trunk near',[(int(lb[i]),P[i].round(1).tolist()) for i in np.nonzero(ca==0)[0] if abs(P[i,0]-x)<500 and abs(P[i,1]-z)<700][::3])
for nm_,q,b in [(J['names'][h],0,0) for h in []]:pass
for w_,(c_,q,b) in enumerate(R):
    if c_==0:
        for e in(0,-1):print('trunk way',w_,len(q),q[e].round(2).tolist(),int(lb[id_[(round(q[e][0]*20),round(q[e][1]*20))]]))

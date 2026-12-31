import json,pickle
from shapely.geometry import shape
from shapely import STRtree
F=json.load(open('adm3.geojson'))['features'];N=[f['properties']['shapeName'] for f in F];G=[shape(f['geometry']).simplify(.0008).buffer(0) for f in F]
T=STRtree(G);A={i:[int(j) for j in T.query(G[i].buffer(.003),predicate='intersects') if j!=i] for i in range(len(G))}
pickle.dump((N,G,A),open('adj.pkl','wb'));k=N.index('Kala Para');lv={k:0};q=[k]
while q:
    n=q.pop(0)
    if lv[n]>=6:continue
    for m in A[n]:
        if m not in lv:lv[m]=lv[n]+1;q.append(m)
for l in range(7):print(l,[(n,N[n],round(G[n].area*111*103),[round(v,2) for v in G[n].centroid.coords[0]]) for n in lv if lv[n]==l])

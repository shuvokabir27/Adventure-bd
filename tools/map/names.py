import json,pickle,sys
from shapely.geometry import shape
M=json.load(open('meta.json'));A=pickle.load(open('adm4.pkl','rb'));o={}
for k,v in M.items():
    if k=='kalapara':continue
    U=shape(json.load(open(f"adm3s/{v['i']}.json"))['geometry']).buffer(0);L=[]
    for n,g in A:
        if g.intersects(U):
            a=g.buffer(0).intersection(U)
            if a.area>.5*g.area:c=a.representative_point();L.append((n,round(c.x,5),round(c.y,5)))
    o[k]=L;print(k,', '.join(n for n,_,_ in L))
json.dump(o,open('unions.json','w'))

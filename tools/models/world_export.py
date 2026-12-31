import sys,os,json,math,numpy as np;sys.path[:0]=['/home/claude/kk','/home/claude/kk/orig'];os.chdir('/home/claude/kk')
import world,garage as gr
src=open('coach_export.py').read();exec("import base64\n"+src[src.index("OUT="):src.index('E={};D={}')])
OUT='/home/claude/kuakata-game/kuakata/world2.json';E={};D={}
for k,f in world.CARS.items():a=f().arr();E[k]=[a,gr.low(a,.74)];D[k]=[45]
for k,f in world.BIKES.items():
    a,b=f();a,b=a.arr(),b.arr();E[k]=[a,gr.low(a,.62)];D[k]=[34];E[k+'f']=[b,gr.low(b,.55)];D[k+'f']=[34]
for k,a in world.wheels().items():E[k]=[a,gr.low(a,.70)];D[k]=[36]
M_={};V=[];I=[];vo=io=0
for n,L in E.items():
    r=[]
    for a in L:p=pack(a);r.append([vo,p['n'],io,len(p['i']),round(p['s'],6)]);V.append(p['v']);I.append(p['i']);vo+=p['n'];io+=len(p['i'])
    a=L[0];M_[n]=dict(l=r,d=D[n],r=round(float(np.linalg.norm(a[:,:3],axis=1).max()),3),h=round(float(a[:,1].max()),2));print(n,len(a)//3,a[:,:3].min(0).round(2),a[:,:3].max(0).round(2))
sys.path.insert(0,'/tmp/dr');import dec;MM=dec.load()
for k in world.CARS:
    d=dec.mesh(MM,'cab_'+('offr' if k in('king','hatch') else 'sport'));P,bad=world.cab(k,d['P']);F=d['F'];F=F[~bad[F].any(1)];a=P[F];F=F[np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>2e-6];us,iv=np.unique(F,return_inverse=True);q=d['raw'][us].copy();P=P[us];S=float(abs(P).max())*1.0001;q[:,:6]=np.round(P/S*32767).astype('<i2').view('u1').reshape(-1,6);i=iv.reshape(-1).astype('u2')
    M_['cab_w'+k]=dict(l=[[vo,len(q),io,len(i),round(S,6)]],d=[],r=2,h=2);V.append(q);I.append(i);vo+=len(q);io+=len(i);print('cab',k,len(d['F']),len(i)//3)
VV=np.concatenate(V);II=np.concatenate(I);d=np.diff(II.astype('i4'),prepend=0).astype('i2').view('u1').reshape(-1,2);pl=lambda a:np.ascontiguousarray(a.T)
json.dump(dict(mesh=M_,v=b64(pl(VV)),i=b64(pl(d))),open(OUT,'w'),separators=(',',':'));print('verts',vo,'MB',os.path.getsize(OUT)/1e6)

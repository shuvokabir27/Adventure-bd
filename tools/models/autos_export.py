# writes kuakata/auto.json: the vehicles of autos.py, apart from the great geometry files, so that nothing of those has to be fetched anew
import sys,os,json,base64,math,numpy as np;sys.path[:0]=['/home/claude/kk','/home/claude/kk/orig'];os.chdir('/home/claude/kk')
import autos,garage as gr,cabin
OUT='/home/claude/kuakata-game/kuakata/auto.json';b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();half=lambda x:np.asarray(x,'f2').view('u2')
def pack(a):
    a=np.asarray(a,'f4');s=float(np.abs(a[:,:3]).max())*1.0001;q=np.zeros((len(a),10),'i2');q[:,:3]=np.round(a[:,:3]/s*32767);v=q.view('u1').reshape(len(a),20);v[:,6]=a[:,11];v[:,7]=np.clip(a[:,13],0,1)*255;v[:,8:11]=np.round(np.clip(a[:,3:6],-1,1)*127).astype('i1').view('u1');v[:,11]=a[:,12];uv=a[:,6:8].copy();w=~np.isin(a[:,11],(47,5,33));uv[w]=0;q.view('u2')[:,6:8]=half(uv);v[:,16:19]=np.clip(a[:,8:11]/1.4,0,1)*255
    u,ix=np.unique(v,axis=0,return_inverse=True);ix=ix.reshape(-1);assert len(u)<65536,len(u);_,f=np.unique(ix,return_index=True);o=np.argsort(f);r=np.empty_like(o);r[o]=np.arange(len(o));return dict(s=s,n=len(u),v=u[o],i=r[ix].astype('u2'))
B={k:f() for k,f in autos.BODY.items()};W=autos.wheels();W['wht']=gr.wheel(.5,.30,'truck');X=dict(xbull=autos.xbull(),xbar=autos.xbar(),xrack=autos.xrack(),xsnork=autos.xsnork(),xflag=autos.flag())
E={k:[a,gr.low(a,.78)] for k,a in B.items()};D={k:[45] for k in B}
for k,a in W.items():
    if k!='wht':E[k]=[a,gr.low(a,.75)];D[k]=[45]
for k,a in X.items():E[k]=[a];D[k]=[]
# one piece for the road, with wheels
T=dict(pickT=('pickup',[(1.40,.92),(-1.40,.92)],'rm4',.5,1),olorT=('olorry',[(2.92,.98),(-2.35,.98)],'wht',.5,1),tipT=('tipper',[(3.12,1.02),(-1.75,1.02),(-2.95,1.02)],'wht',.5,1),nosiT=('nosimon',[(1.62,0),(-1.30,.74)],'wng',.4,1),cngT=('cng',[(1.12,0),(-.88,.54)],'wcn',.28,1),wjT=('wjeep',[(1.10,.68),(-1.10,.68)],'wjp',.4,1),tracT=('tractor',[(1.30,.66),(-.75,.74)],('waf','wag'),(.42,.76),1),trlT=('trail',[(-2.95,.80)],'wng',.40,1.1))
for n,(b,ax,wk,r,sc) in T.items():
    L=[gr.low(B[b],.58)]
    for i,(z,x) in enumerate(ax):
        w=gr.low(W[wk if isinstance(wk,str) else wk[i]],.72);R=r if isinstance(r,float) else r[i]
        for s in((1,-1) if x else (1,)):q=w.copy();q[:,:3]*=sc;q[:,[0,2]]*=s;q[:,[3,5]]*=s;q[:,:3]+=(s*x,R*sc,z);L.append(q)
    a=np.concatenate(L);E[n]=[a,gr.low(a,.70)];D[n]=[38]
M={};V=[];I=[];vo=io=0
for n,L in E.items():
    r=[]
    for a in L:p=pack(a);r.append([vo,p['n'],io,len(p['i']),round(p['s'],6)]);V.append(p['v']);I.append(p['i']);vo+=p['n'];io+=len(p['i'])
    a=L[0];M[n]=dict(l=r,d=D[n],r=round(float(np.linalg.norm(a[:,:3],axis=1).max()),3),h=round(float(a[:,1].max()),2))
VV=np.concatenate(V);II=np.concatenate(I);d=np.diff(II.astype('i4'),prepend=0).astype('i2').view('u1').reshape(-1,2);pl=lambda a:np.ascontiguousarray(a.T)
json.dump(dict(mesh=M,v=b64(pl(VV)),i=b64(pl(d))),open(OUT,'w'),separators=(',',':'));import gzip;print('verts',vo,'tris',io//3,'MB',os.path.getsize(OUT)/1e6,'gz',len(gzip.compress(open(OUT,'rb').read(),6))/1e6);print({k:(len(v[0])//3) for k,v in E.items()})

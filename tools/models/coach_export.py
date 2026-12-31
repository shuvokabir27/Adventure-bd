# writes kuakata/coach.json: the long-distance coaches of coach.py, for the player and (lighter, one piece) for the road
import sys,os,json,base64,math,numpy as np;sys.path[:0]=['/home/claude/kk','/home/claude/kk/orig'];os.chdir('/home/claude/kk')
import coach,garage as gr
OUT='/home/claude/kuakata-game/kuakata/coach.json';b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();half=lambda x:np.asarray(x,'f2').view('u2')
def pack(a):
    a=np.asarray(a,'f4');s=float(np.abs(a[:,:3]).max())*1.0001;q=np.zeros((len(a),10),'i2');q[:,:3]=np.round(a[:,:3]/s*32767);v=q.view('u1').reshape(len(a),20);v[:,6]=a[:,11];v[:,7]=np.clip(a[:,13],0,1)*255;v[:,8:11]=np.round(np.clip(a[:,3:6],-1,1)*127).astype('i1').view('u1');v[:,11]=a[:,12];uv=a[:,6:8].copy();w=~np.isin(a[:,11],(47,5,33));uv[w]=0;q.view('u2')[:,6:8]=half(uv);v[:,16:19]=np.clip(a[:,8:11]/1.4,0,1)*255
    u,ix=np.unique(v,axis=0,return_inverse=True);ix=ix.reshape(-1);assert len(u)<65536,len(u);_,f=np.unique(ix,return_index=True);o=np.argsort(f);r=np.empty_like(o);r[o]=np.arange(len(o));return dict(s=s,n=len(u),v=u[o],i=r[ix].astype('u2'))
E={};D={}
for k,f in coach.COACH.items():a=f();E[k]=[a,coach.lite(a,.80)];D[k]=[45]
coach.LITE=1;w=gr.low(gr.wheel(.5,.30,'truck'),.72)
for k,f in coach.COACH.items():
    L=[f()]
    for z in coach_ax[k] if 0 else ((3.3,-3.2) if k in('jonaki','probal') else (3.3,-3.2,-4.3)):
        for s in(1,-1):q=w.copy();q[:,[0,2]]*=s;q[:,[3,5]]*=s;q[:,:3]+=(s*1.06,.5,z);L.append(q)
    a=np.concatenate(L);a=coach.lite(a,.62);E[k+'T']=[a,gr.low(a,.70)];D[k+'T']=[36]
M={};V=[];I=[];vo=io=0
for n,L in E.items():
    r=[]
    for a in L:p=pack(a);r.append([vo,p['n'],io,len(p['i']),round(p['s'],6)]);V.append(p['v']);I.append(p['i']);vo+=p['n'];io+=len(p['i'])
    a=L[0];M[n]=dict(l=r,d=D[n],r=round(float(np.linalg.norm(a[:,:3],axis=1).max()),3),h=round(float(a[:,1].max()),2))
VV=np.concatenate(V);II=np.concatenate(I);d=np.diff(II.astype('i4'),prepend=0).astype('i2').view('u1').reshape(-1,2);pl=lambda a:np.ascontiguousarray(a.T)
json.dump(dict(mesh=M,v=b64(pl(VV)),i=b64(pl(d))),open(OUT,'w'),separators=(',',':'));import gzip;print('verts',vo,'tris',io//3,'MB',os.path.getsize(OUT)/1e6,'gz',len(gzip.compress(open(OUT,'rb').read(),6))/1e6);print({k:(len(v[0])//3) for k,v in E.items()})

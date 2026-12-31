import re
import sys,json,base64,math,numpy as np,cv2;sys.path.insert(0,'/home/claude/kk')
from cap import E,st,W,extra
import kit as K,signs2,terra,around
W.hgt=terra.hgt
import green,veh;green.meshes(E);veh.meshes(E);green.leaves();green.ground()
from kit import M
from PIL import Image,ImageDraw
OUT='/home/claude/kuakata-game/kuakata/';import os;os.makedirs(OUT,exist_ok=True)
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
B={n:a for n,a in st}
R=np.random.default_rng(3)
def add(n,x,y,z,yaw=0,s=1,ca=(1,1,1),cb=(1,1,1),**k):
    r=W.I(x,y,z,yaw,s,ca,cb,**k)[None];B[n]=np.concatenate([B[n],r]) if n in B else r
# --- things this version adds: the well, the old boat in its shed, crab burrows' area, map boards
m=M();m.lathe([(2.4,0),(2.4,.18),(1.55,.18)],(.86,.80,.72),7,0,28);m.lathe([(1.35,.18),(1.35,1.0),(1.42,1.05),(1.42,1.15),(1.05,1.15),(1.05,.25)],(.62,.32,.22),7,0,24);m.lathe([(1.05,.45),(0,.45)],(.05,.16,.20),12,0,20)
for sx in(-1,1):m.box((sx*1.55,1.5,0),(.18,3.,.18),(.50,.33,.21),5)
m.tube((-1.6,2.55,0),(1.6,2.55,0),.08,(.55,.38,.24),5,0,8);m.tube((.0,2.5,0),(0,1.35,0),.018,(.75,.65,.45),5,0,4);m.lathe([(.16,1.05),(.2,1.36)],(.45,.47,.5),3,0,10);K.gable(m,3.6,2.4,2.95,1.0,.4,(.80,.22,.14),13);E.mesh('well',m.arr())
m=M()
for x in(-3.4,0,3.4):
    for z in(-7.5,-2.5,2.5,7.5):
        if x or abs(z)>7:m.tube((x,0,z),(x,4.4,z),.13,(.60,.42,.27),5,0,8)
g=M();K.gable(g,16.,7.4,4.4,1.9,.6,(1,.94,.82),6);m.add(g,yaw=math.pi/2);m.box((0,.08,0),(8.4,.16,17.4),(.86,.80,.72),7)
for sx in(-1,1):
    for z in np.arange(-8,8.1,2):m.tube((sx*3.9,0,z),(sx*3.9,.95,z),.05,(.93,.93,.9),3,0,6)
    m.tube((sx*3.9,.95,-8),(sx*3.9,.95,8),.05,(.80,.56,.35),5,0,6)
E.mesh('shed',m.arr())
m=M();m.lathe([(0,.045),(.045,.05),(.07,.075),(.06,.10),(0,.115)],(.90,.16,.07),23,0,10,(0,0,0),1.25,.9)   # a red crab
for sx in(-1,1):
    for k in range(4):zz=-.045+k*.03;m.tube((sx*.06,.075,zz),(sx*.13,.10,zz*1.7),.010,(.86,.22,.09),23,0,4,.007);m.tube((sx*.13,.10,zz*1.7),(sx*.17,.0,zz*2.2),.007,(.80,.18,.08),23,0,4,.003)
    m.tube((sx*.05,.08,.05),(sx*.10,.09,.11),.013,(.92,.25,.10),23,0,5);m.ball((sx*.095,.095,.135),.026,(.96,.42,.22),23,0,7);m.tube((sx*.02,.10,.05),(sx*.022,.135,.055),.004,(.9,.3,.2),23,0,4);m.ball((sx*.022,.14,.055),.009,(.05,.04,.04),23,0,5)
E.mesh('crab',m.arr());m=M();m.lathe([(0,.03),(.55,.03)],(.10,.85,.95),8,0,24);m.raw([(-.32,.05,-.18),(0,.05,.36),(.32,.05,-.18),(0,.05,-.05)][:3],(0,1,0),0,(1,1,1),8);E.mesh('dot',m.arr())
add('shed',-292,4,-566);add('fishboat',-292,5.45,-566,0,(1.45,1.45,1.45),(.42,.27,.17),(.34,.21,.13));add('well',-262,4,-562)
for z in(-1.3,1.3):pass
# --- drop what a walker never sees, thin the far country
for n in list(B):
    a=B[n];x,z=a[:,3],a[:,11];veg=n.startswith(('rain','mango','krish','jhau','palm','sh_','banana','hs'))
    w=(np.abs(x)<2050)&(z>-1900)|(np.abs(x)<900)&(z>-2960)|(np.abs(x)<4200)&(z>-800)
    if veg:w&=~(((z<-1350)|(np.abs(x)>2050))&(R.random(len(a))<.55))
    if n in('lounger','umbrella','seawall') :pass
    B[n]=a[w]
for n in B:   # nothing may stand in the lanes one walks along
    if n[:2]=='hs':a=B[n];x,z=np.abs(a[:,3]),a[:,11];B[n]=a[~((z<-205)&(z>-1000)&((np.abs(x-150)<11.5)|(np.abs(x-560)<11.5)))]
# clearings for new things
def clear(cx,cz,r):
    for n in B:
        if n.startswith(('rain','mango','krish','jhau','palm','sh_','banana','tuft','bench','planter','hs','thome','tshop','tal','epole')):a=B[n];B[n]=a[np.hypot(a[:,3]-cx,a[:,11]-cz)>r]
clear(-292,-566,11);clear(-262,-558,6);clear(-232,-562,9)
around.meshes(E);around.sboat(E);around.place(B,add)
atl=signs2.build(E,add,W.hgt);E.m['tal0']=[green.tal(1,l) for l in(0,1,2)];E.m['tal1']=[green.tal(2,l,8.6) for l in(0,1,2)];atl3=signs2.bigboards(E,add,W.hgt)
import bike,jeep
import cabin;jeep.wheel=lambda:cabin.offroad(.42,.30);E.mesh('jeep',jeep.body(0).arr());E.mesh('jsw',cabin.swheel());E.mesh('jwheel',jeep.wheel())
import hotelin,pump,hillmesh,gram,garage,hills2;hillmesh.meshes(E);hills2.meshes(E);gram.meshes(E);garage.meshes(E);veh.after(E);hotelin.meshes(E);HIN={*'hr0 hr1 hfr hbal hbk hcor hdec hlift hend hdoor helmet hlb hlf hld hlw hls hdesk hlsf hpl htab hlift2 carw suvw erickw busw jeepw shard hrec hleaf mpin'.split(),*[f'dg{i}' for i in range(10)]}
for n,f in bike.PARTS.items():E.mesh(n,f().arr())
for x,z,l in signs2.POSTS:clear(x,z,2.6)
for k,(x,z,_) in signs2.BOARD.items():clear(x,z+1.5,3.)
for q in signs2.GB:clear(q[0],q[1],3.)
for q in signs2.NOTE:clear(q[0],q[1]+1,2.4)
# lighter rails for the heaviest towers
def relod():
    k=1;E.m['high1'][0]=K.hotel(seed=10,name=['h1','h2','h3','h4'][2],bays=7,nf=15,d=17,rail='solid');E.m['hot2'][0]=K.hotel(seed=2,name='h3',bays=8,nf=5,d=17,rail='solid',step=3)
relod()
m=M();m.add(E.m['jetty'][0]);[m.box((0,y,z),(3.4,.12,.6),(.86,.62,.42),5) for y,z in((1.02,-.32),(.70,-.86))];E.m['jetty'][0]=m.arr()
def low(a,mn):   # second level of detail: only the triangles big enough to be seen from afar
    t=a[:,:3].reshape(-1,3,3);ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2;mn=min(mn,np.quantile(ar,.68));w=ar>=mn;return a.reshape(-1,3,14)[w].reshape(-1,14)
half=lambda x:np.asarray(x,'f2').view('u2')
def pack(a):
    a=np.asarray(a,'f4');s=float(np.abs(a[:,:3]).max())*1.0001;q=np.zeros((len(a),10),'i2')
    q[:,:3]=np.round(a[:,:3]/s*32767);v=q.view('u1').reshape(len(a),20)
    v[:,6]=a[:,11];v[:,7]=np.clip(a[:,13],0,1)*255;v[:,8:11]=np.round(np.clip(a[:,3:6],-1,1)*127).astype('i1').view('u1');v[:,11]=a[:,12]
    uv=a[:,6:8].copy()
    if a[0,11] not in(4,9,24,17,38):
        t=uv.reshape(-1,3,2);t-=np.floor(t.min(1,keepdims=True)) if a[0,11] in(5,6,7,10) and 0 else 0
    q.view('u2')[:,6:8]=half(uv);v[:,16:19]=np.clip(a[:,8:11]/1.4,0,1)*255
    u,ix=np.unique(v,axis=0,return_inverse=True);ix=ix.reshape(-1);assert len(u)<65536,len(u)
    # order vertices by first use so the numbers compress well
    _,f=np.unique(ix,return_index=True);o=np.argsort(f);r=np.empty_like(o);r[o]=np.arange(len(o));return dict(s=s,n=len(u),v=u[o],i=r[ix].astype('u2'))
import nowtown;B2=nowtown.build(B,E)
def bloom(B,f,seed):   # among the plain trees stand flowering ones and some with coloured leaves
    r=np.random.default_rng(seed)
    for n in[n for n in B if n[:4]=='rain' and n!='rainu' or n[:5]=='mango']:
        a=B[n];w=r.random(len(a))<f;b=a[w];B[n]=a[~w];K=r.choice(['krish0','krish1','sona0','sona1','jaru0','jaru1','badam0','badam1','lalp0','lalp1','jack0','shim0'],len(b),p=[.13,.10,.10,.08,.08,.07,.09,.08,.08,.07,.08,.04])
        for k in set(K):
            q=b[K==k].copy();q[:,12:15]=q[:,12:15]*.25+.75*q[:,12:15].mean(1,keepdims=True);B[k]=np.concatenate([B[k],q]) if k in B and len(B[k]) else q
bloom(B,.20,71);bloom(B2,.24,72);garage.place(B,add);garage.place(B2,add)
0 and __import__('pickle').dump((B,B2,{k:float(max(np.hypot(v[0][:,0],v[0][:,2]))) for k,v in E.m.items() if v and hasattr(v[0],'shape')}),open('/tmp/bb.pkl','wb'))
import cv2 as _c
def _hl(a):
    a=np.asarray(a);v=a[(a[:,1]<4.6)&(a[:,1]>-.4)][:,[0,2]].astype('f4');return _c.convexHull(np.round(v,2))[:,0].tolist() if len(v)>2 else []
json.dump({k:_hl(v[0]) for k,v in E.m.items() if v and hasattr(v[0],'shape') and re.match('thome|khut|tshop|nh|hs|old|rest|schl|mosq|bterm|gudam|hot|fpump|hosp|dyard|harc|garaj|gyard|lamp1|hay',k)},open('/tmp/hulls.json','w'))
import roads;LN_=roads.build(E,B,B2,terra.hgt)
for n_ in('nwire','nwirx','ewire'):
    for a_ in E.m.get(n_,()):a_[:,12]=7
def part(a):   # two faces in the same plane, back to back, flicker: draw each a finger's breadth to its own side
    t=a.reshape(-1,3,14);n=t[:,0,3:6];ok=~np.isin(t[:,0,11],(4,43));g=np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]);l=np.linalg.norm(g,axis=1);ok&=l>1e-5;g=g/np.maximum(l,1e-9)[:,None];s=np.sign((g*t[:,:,3:6].mean(1)).sum(1));s[s==0]=1;g=g*s[:,None]
    f=np.where((np.abs(g[:,1])>.02)*(g[:,1]<0)|(np.abs(g[:,1])<=.02)*((np.abs(g[:,0])>.02)*(g[:,0]<0)|(np.abs(g[:,0])<=.02)*(g[:,2]<0)),-1,1);h=g*f[:,None];d=(h*t[:,0,:3]).sum(1);K_={}
    for i in np.nonzero(ok)[0]:K_.setdefault((*np.round(h[i]*50).astype(int),int(round(d[i]*250))),[]).append(i)
    out=[];lo=t[:,:,:3].min(1);hi=t[:,:,:3].max(1)
    for k,I in K_.items():
        I=np.array(I);p,q=I[f[I]>0],I[f[I]<0]
        if len(p) and len(q) and len(p)*len(q)<4e6:
            o=(np.minimum(hi[p][:,None],hi[q][None])-np.maximum(lo[p][:,None],lo[q][None])>-.002).all(2)&((np.minimum(hi[p][:,None],hi[q][None])-np.maximum(lo[p][:,None],lo[q][None])>.03).sum(2)>=2);out+=[*p[o.any(1)],*q[o.any(0)]]
    if out:
        t=t.copy();out=np.array(out);t[out,:,:3]+=g[out][:,None]*.022
    return t.reshape(-1,14),len(out)
_n=0
for n_ in list(E.m):
    if '|' in n_ or n_[:4]=='cab_' or n_[:2]=='wh' and len(n_)==3 or n_ in('jsw','jwheel','dash','ndl','fire','tow','towbed','rope','branch','fhat','police','cone','barr','pcap','oil','gun','ambu','strch','blud','ambg','cotl','cotw','shet','dcap'):continue
    L_=[]
    for a_ in E.m[n_]:b_,c_=part(np.asarray(a_));L_.append(b_);_n+=c_
    E.m[n_]=L_
print('back to back',_n)
hb=lambda n:n[:2] in('hs','nh') or n[:3] in('old','hot','hig')
_tr={}
for _k in E.m:
    if _k.startswith(('rain','mango','krish','jhau','gorj','bamb','sona','jaru','badam','lalp','shim','jack','supa')) and not _k.startswith(('rainu','rain0x')) and '|' not in _k:
        _a=E.m[_k][0][:,:3];_w=_a[(_a[:,1]<3.3)&(_a[:,1]>.7)]
        if len(_w):_tr[_k]=round(float(np.percentile(np.hypot(_w[:,0],_w[:,2]),92)),2)
json.dump(_tr,open('/tmp/trees.json','w'));print('trees',_tr)
meshes={};V=[];I_=[];vo=io=0;tot=0
DIST={'hs':(60,),'hot':(150,),'high':(140,)}
names=[n for n in E.m if '|' not in n and (len(B.get(n,())) or len(B2.get(n,())) or n in hillmesh.NAMES or n in gram.NAMES or n in garage.NAMES or n in('rick','van','moto') or n[:3]=='bk_' or n in HIN or n in('lawnb','gras','gras2','fern0','fern1','jeep','jsw','erickp','ebar','jwheel','sboat','wake','gulls','gullb','gullw','crab','dot','bike','ball','ecoboat','fishboat','erick','bus','car','suv','swing')) and n!='gnd0']
def lods(n):
    L=E.m[n];D=list(E.d.get(n,())) if len(L)>1 else []
    if n[:3]=='hot':L=[L[0],low(L[0],.55),L[1]];D=[70,230]
    elif n[:4]=='high':L=[L[0],low(L[0],.55),L[1]];D=[70,230]
    elif n[:2] in('hs','nh') or n[:3]=='old':L=[L[0],low(L[0],.5),L[1]];D=[38,130]
    elif len(L)==3:D=[30,90] if n[:4]!='palm' else [30,95]
    elif len(L)==2:D=[22] if n not in gram.NAMES and n not in garage.NAMES else list(E.d[n])
    elif n[:3]=='bk_' or n in HIN or n in('wfal','cbr','gwal'):pass
    elif n=='cjeep':L=[low(L[0],.004),low(L[0],.03)];D=[26]
    elif n=='fpump':D=[]
    elif n in('hosp','dyard','harc0','harc1','hump') or n[:2]=='ln' or n[:4]=='rsgn':pass
    elif n in('gyard','garaj'):L=[L[0],low(L[0],.10)];D=[70]
    elif len(L[0])//3>300:L=[L[0],low(L[0],.045 if n not in('temple','parking','viewdeck','watchtower','gate') else .12)];D=[40 if n not in('temple','parking') else 90]
    return L,D
for n in names:
    L,D=lods(n);r=[]
    for a in L:p=pack(a);r.append([vo,p['n'],io,len(p['i']),round(p['s'],6)]);V.append(p['v']);I_.append(p['i']);vo+=p['n'];io+=len(p['i'])
    a=E.m[n][0];meshes[n]=dict(l=r,d=D,r=round(float(np.linalg.norm(a[:,:3],axis=1).max()),3),h=round(float(a[:,1].max()),2))
import nowtown as _q
print(sorted([(sum(x[1] for x in v['l']),k) for k,v in meshes.items()])[::-1][:40]);print('verts',vo,'idx',io,'bytes',vo*20+io*2)
# --- instances
def packi(B):
    inst=[];key=[]
    for n in names:
        if n not in B or not len(B[n]):continue
        a=B[n];a=a[np.lexsort((np.floor(a[:,11]/150),np.floor(a[:,3]/300)))];B[n]=a;key.append([n,len(a)]);m3=a[:,[0,1,2,4,5,6,8,9,10]].astype('f4')
        q=np.zeros((len(a),20),'u2').view('u1').reshape(len(a),40);q[:,0:12]=np.ascontiguousarray(a[:,[3,7,11]],'<f4').view('u1').reshape(-1,12)
        # rotation*scale as 9 half floats
        q[:,12:30]=np.ascontiguousarray(half(m3),'<u2').view('u1').reshape(-1,18);q[:,30:33]=np.clip(a[:,12:15]/1.5,0,1)*255;q[:,33:36]=np.clip(a[:,16:19]/1.5,0,1)*255;inst.append(q[:,:36])
    return inst,key
inst,key=packi(B);inst2,key2=packi(B2);print('now',sum(k[1] for k in key2))
print('inst',sum(k[1] for k in key))
# --- collision: a small grid per mesh. 255 = wall, else the height of the floor there (x 0.025 m)
CAP=dict(hosp=.2,dyard=.2,fpump=.2,garaj=.2,gyard=.2,ahat=.2,quay=.2,temple=2.05,viewdeck=1.9,jetty=1.6,bjet=.15,tshop=.3,rest=.3,bterm=.3,bcount=.25,thome=.3,thstl=.3,ramp=.0,parking=.5,stop=.35,kh=.35,kw=.35,kb=.35,playground=.3,pagoda=.0,display=.0,well=.3,shed=.3,watchtower=.3,seawall=0,gate=0,stpu=.3,rainu=.3,fountain=.0,zero=0)
def grid(n):
    a=np.concatenate([E.m[n][0]]).astype('f8');t=a[:,:3].reshape(-1,3,3);cap=CAP.get(n.rstrip('0123456789') if n[:2] in('th','ts') or n[:4]=='rest' else n,.36 if n[:3] in('hot','hig') or n[:2] in('st','sv','nh') else .12);t=t[t[:,:,1].min(1)<cap+1.75];mt=a[::3,11]
    if not len(t):return None
    lo=t[:,:,[0,2]].min((0,1))-.35;hi=t[:,:,[0,2]].max((0,1))+.35;res=.25 if max(hi-lo)>3 else .125;w,h=(np.ceil((hi-lo)/res)).astype(int)+1
    nr=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);ar=np.linalg.norm(nr,axis=1);up=np.abs(nr[:,1])>ar*.8;P=[];U=[]
    L=np.maximum(np.linalg.norm(t[:,1]-t[:,0],axis=1),np.maximum(np.linalg.norm(t[:,2]-t[:,0],axis=1),np.linalg.norm(t[:,2]-t[:,1],axis=1)))
    k=np.clip(np.ceil(L/(res*.45)),1,260).astype(int)
    for kk in np.unique(k):
        q=t[k==kk];i,j=np.mgrid[:kk+1,:kk+1];g=i+j<=kk;u=(i[g]/kk)[None,:,None];v=(j[g]/kk)[None,:,None]
        for s in range(0,len(q),400):p=q[s:s+400,None,0]+(q[s:s+400,None,1]-q[s:s+400,None,0])*u+(q[s:s+400,None,2]-q[s:s+400,None,0])*v;P.append(p.reshape(-1,3));U.append(np.repeat(up[k==kk][s:s+400],g.sum()))
    P=np.concatenate(P);U=np.concatenate(U);ix=((P[:,0]-lo[0])/res).astype(int);iz=((P[:,2]-lo[1])/res).astype(int);fl=np.zeros((h,w));f=U&(P[:,1]<=cap);np.maximum.at(fl,(iz[f],ix[f]),P[f,1])
    fd=cv2.dilate(fl.astype('f4'),np.ones((3,3),'u1'));d=P[:,1]-np.where((P[:,1]<fd[iz,ix]+.05),fd[iz,ix],fl[iz,ix]);bl=np.zeros((h,w),'u1');b=(d>.36)&(d<1.7);bl[iz[b],ix[b]]=1
    if hb(n):   # closed volumes: fill the inside
        from scipy.ndimage import binary_fill_holes;bl=binary_fill_holes(cv2.morphologyEx(bl,cv2.MORPH_CLOSE,np.ones((5,5),'u1'))).astype('u1')
    r=int(round(.24/res));bl=cv2.dilate(bl,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
    if not bl.any() and fl.max()<.06:return None
    q=np.clip(np.round(fl/.025),0,250).astype('u1');q[bl>0]=255;return dict(x=round(lo[0],3),z=round(lo[1],3),r=res,w=int(w),h=int(h),q=q)
NOCOL=('helmet','wat','hbridge','kbridge','fbridge','drift','pneu','net','roots','gull','camp','fern','gras','sh_','tuft','path','tar','hedge','kerb','seawall','flag','rain0','swing','ball','lounger','ewire','bamboo','ramp','trawl','cargo','dinghy','trash','nwire','geobag','ccb','slab','stub','dump','dogs','mpost','zeb','zline','ln','hump','rsgn','slamp')
col={};cb=[];co=0
for n,c in list({k[0]:k for k in key+key2+[[q,0] for q in hillmesh.NAMES+gram.SOLID+garage.SOLID+['sona0','sona1','jaru0','jaru1','badam0','badam1','lalp0','lalp1','shim0','jack0','supa0','supa1','gudam']+['hs2','nh2','nh0','nh1','nh3','high0','high1','high2','high3'] if q not in('cjeep','wfal','samp','cbr')]}.values()):
    if n.startswith(('rain','mango','krish','jhau','palm','banana','tal','gorj','bamb','sona','jaru','badam','lalp','shim','jack','supa')) and n!='rainu':col[n]=dict(c=.42 if n[:4] in('rain','mang','kris') else .30);continue
    if n.startswith(NOCOL) or n in('bench','planter') and 0:continue
    g=grid(n)
    if g:q=g.pop('q').reshape(-1);g['o']=co;cb.append(q);co+=len(q);col[n]=g
print('col bytes',co)
hedge=1
np.savez('/home/claude/kk/inst.npz',**{k:B[k] for k,_ in key});np.savez('/home/claude/kk/inst2.npz',**{k:B2[k] for k,_ in key2})
pj=lambda L:[dict(k=p[0],n=p[1],x=p[2],z=p[3],s=p[4],i=p[5],c='#%02x%02x%02x'%p[6]) for p in L]
json.dump(dict(lanes=roads.LANES,humps=[list(map(float,q)) for q in roads.HUMPS],nbx=[float(v) for v in K.SG['@nb13']],mesh=meshes,inst=key,col=col,places=pj(signs2.PL),now=dict(inst=key2,places=pj(signs2.NPL))),open(OUT+'world.json','w'),ensure_ascii=False,separators=(',',':'))
# byte planes apart: they compress far better on the way
pl=lambda a:np.ascontiguousarray(a.T)
VV=np.concatenate(V);II=np.concatenate(I_);IN=np.concatenate(inst);IN2=np.concatenate(inst2);d=np.diff(II.astype('i4'),prepend=0).astype('i2').view('u1').reshape(-1,2)
v_=b64(pl(VV));c_=len(v_)*5//9//4*4;json.dump(dict(v=v_[:c_]),open(OUT+'geo.json','w'),separators=(',',':'));json.dump(dict(w=v_[c_:]),open(OUT+'geo3.json','w'),separators=(',',':'));json.dump(dict(i=b64(pl(d)),n=b64(pl(IN)),m=b64(pl(IN2)),c=b64(np.concatenate(cb))),open(OUT+'geo2.json','w'),separators=(',',':'))
# --- pictures
im=Image.fromarray(W.ATLAS).convert('RGB');im.save(OUT+'sign1.jpg',quality=86);atl.save(OUT+'sign2.jpg',quality=86);atl3.save(OUT+'sign3.jpg',quality=86);atl3.resize((900,1800)).save('/tmp/a3.jpg');atl.resize((1000,2000)).save('/tmp/a2.jpg')
os.system('ls -la '+OUT)
# --- the crowd: who stands, sits or walks where
KN=[s for s in 'saree salwar abaya shirt tee panjabi lungi shorts girl boy'.split()];PN='w0 w1 w2 w3 w4 w5 w6 w7 stand phone point cheer sit lie drive c0 c1 c2 c3'.split()
rgb=lambda c:[int(np.clip(v/1.5,0,1)*255) for v in c]
S_=[];W_=[];Q=[extra.crowd_modern(),extra.crowd_town(),extra.seated(E)]
blocked=[(-292,-566,9),(-262,-562,3)]
for P in Q:
    for k,v in P.st.items():
        a,b=k.split('|')
        for r in np.concatenate(v):
            if any(math.hypot(r[3]-x,r[11]-z)<q for x,z,q in blocked):continue
            S_.append([KN.index(a),PN.index(b),round(float(r[3]),2),round(float(r[7]),2),round(float(r[11]),2),round(math.atan2(-r[8],r[0]),2),round(float(math.hypot(r[0],r[8])),3),*rgb(r[12:15]),int(r[15]*255),*rgb(r[16:19])])
    for q,x0,z0,x1,z1,hf,v,ph,a,b,c,sc in P.w:
        n=len(x0);a,b=(np.broadcast_to(np.asarray(t,float),(n,3)) for t in(a,b));c=np.broadcast_to(np.asarray(c,float),(n,))
        for i in range(n):W_.append([KN.index(q),*[round(float(t[i]),1) for t in(x0,z0,x1,z1)],round(float(v[i]),2),round(float(ph[i]),3),round(float(sc[i]),3),*rgb(a[i]),int(c[i]*255),*rgb(b[i])])
rr=np.random.default_rng(9);s0,w0=list(S_),list(W_);bk=lambda k:[q for q in s0 if q[0]==KN.index(k)] or [[0,8,0,0,0,0,1,*q[8:15]] for q in w0 if q[0]==KN.index(k)];PNX=dict(stand=8,phone=9,point=10,talk=10,cheer=11)
for ks,ps,(x0,x1),(z0,z1),n in around.FOLK:
    for _ in range(n):
        k,p=rr.choice(ks.split()),rr.choice(ps.split());x,z=rr.uniform(x0,x1),rr.uniform(z0,z1);L=bk(k);q=L[rr.integers(len(L))];S_.append([KN.index(k),PNX[p],round(x,2),round(float(terra.hgt(x,z))+(.13 if k in('lungi','tee','shirt') and z<-1700 and (-1723<z<-1709 or -1911<z<-1897) else 0),2),round(z,2),round(rr.uniform(-3.1,3.1),2),q[6],*q[7:14]])
for k,ps,x,z,f,a,b in pump.FOLK:
    u,v=pump.L(x,z);q=(bk(k) or [None])[0];S_.append([KN.index(k),PNX[ps],round(u,2),4,round(v,2),round(pump.YAW+f,2),q[6],*a,q[10],*b])
for i,(x,z,a) in enumerate(pump.MOTO):
    u,v=pump.L(x,z);k='shirt' if i%2 else 'tee';q=bk(k)[0];S_.append([KN.index(k),14,round(u-math.sin(pump.YAW+a)*.22,2),4.30,round(v-math.cos(pump.YAW+a)*.22,2),round(pump.YAW+a,2),.97,*[(196,170,180),(224,222,214),(120,150,176),(170,140,120),(60,70,110)][i],q[10],40,44,56])
import ghat
for x,y,z in ghat.CREW:
    k,p_=rr.choice('lungi tee lungi shirt'.split()),rr.choice('stand talk point'.split());L=bk(k);q=L[rr.integers(len(L))];S_.append([KN.index(k),PNX[p_],round(x,2),y,round(z,2),round(rr.uniform(-3.1,3.1),2),q[6],*q[7:14]])
for x0,x1,z in around.WALK:
    q=w0[rr.integers(len(w0))];W_.append([q[0],round(x0,1),round(z,1),round(x1,1),round(z+rr.uniform(-.6,.6),1),round(rr.uniform(.8,1.35),2),round(rr.random(),3),*q[7:]])
print('people',len(S_),len(W_));
bx=lambda x,z:abs(x)<906 and -1254<z<40 and not(-312<x<-172 and z<-498)
mv=lambda x,z:(round(x+345,2),round(z+120,2)) if -312<x<-172 and -650<z<-498 else (x,z)
bad=lambda x,z:bx(x,z) or abs(z+118)<14 and abs(x)>690 or -1772<x<-45 and -110<z<-64
S2=[]
for r in S_:
    if not bad(r[2],r[4]):q=mv(r[2],r[4]);S2.append([*r[:2],q[0],r[3],q[1],*r[5:]])
W2=[]
for r in W_:
    if not bad(r[1],r[2]) and not bad(r[3],r[4]):W2.append([r[0],*mv(r[1],r[2]),*mv(r[3],r[4]),*r[5:]])
terra.NOW=True
O_=np.array([(a[3],a[11],{'nh':8,'re':6,'ho':17,'hs':8,'ol':8,'ts':4.2,'th':5.6,'er':1.5,'ri':1.3,'va':1.5,'bu':3}[n[:2]]) for n,A_ in B2.items() if n[:2] in('nh','re','ho','hs','ol','ts','th','er','ri','va','bu') and n[:3] not in('busw','bus_') for a in A_])
free=lambda x,z:not(np.hypot(O_[:,0]-x,O_[:,1]-z)<O_[:,2]*.8).any()
for ks,ps,(x0,x1),(z0,z1),n in nowtown.FOLK:
    for _ in range(n):
        for t in range(12):
            x,z=rr.uniform(x0,x1),rr.uniform(z0,z1)
            if free(x,z):break
        else:continue
        k,p=rr.choice(ks.split()),rr.choice(ps.split());L=bk(k);q=L[rr.integers(len(L))];S2.append([KN.index(k),PNX[p],round(x,2),round(max(float(terra.hgt(x,z)),-.6),2),round(z,2),round(rr.uniform(-3.1,3.1),2),q[6],*q[7:14]])
for x0,z0,x1,z1 in nowtown.walks(rr):q=w0[rr.integers(len(w0))];W2.append([q[0],round(x0,1),round(z0,1),round(x1,1),round(z1,1),round(rr.uniform(.8,1.35),2),round(rr.random(),3),*q[7:]])
terra.NOW=False;print('people now',len(S2),len(W2))
cs=lambda L:[rgb(c) for c in L]
json.dump(dict(st=S_,wk=W_,st2=S2,wk2=W2,car=cs(W.CARC),bus=[cs(c) for c in W.BUSC],rick=[cs(c) for c in W.RICK]),open(OUT+'crowd.json','w'),separators=(',',':'))

# everything for one upazila by itself: python3 mk.py IDX KEY  (IDX: its place in adm3.geojson)
import sys,os,json,re,math,subprocess,pickle,time
sys.path.insert(0,'/home/claude/bd');os.chdir('/home/claude/bd')
import numpy as np
from ov import c,get
from shapely import wkb
from shapely.geometry import shape,Point
from shapely.prepared import prep
I,KEY=int(sys.argv[1]),sys.argv[2];t0=time.time()
if not os.path.exists('adm3s'):os.makedirs('adm3s')
fn=f'adm3s/{I}.json'
if not os.path.exists(fn):
    for i,f in enumerate(json.load(open('adm3.geojson'))['features']):json.dump(f,open(f'adm3s/{i}.json','w'))
UP=shape(json.load(open(fn))['geometry']);b=UP.bounds;m=.022;BX=(b[0]-m,b[1]-m,b[2]+m,b[3]+m);LA=(b[1]+b[3])/2;LO=(b[0]+b[2])/2;KX=111320*math.cos(math.radians(LA));KZ=110650
p=KEY
for th,ty,cols,o in[('transportation','segment','id,subtype,class,names.primary nm,road_surface,road_flags','road'),('buildings','building','id,height,num_floors,class,subtype,names.primary nm,sources[1].dataset ds','bld'),('base','water','id,subtype,class,names.primary nm','water'),('base','land_use','id,subtype,class,names.primary nm','use'),('base','land','id,subtype,class,names.primary nm','land'),('base','land_cover','id,subtype','cover'),('places','place','id,names.primary nm,names.common cm,basic_category cat,confidence','place'),('divisions','division','id,subtype,class,names.primary nm,names.common cm','div')]:
    if os.path.exists(f'{p}_{o}.parquet'):continue
    for k in range(4):
        try:get(th,ty,cols,BX,f'{p}_{o}.tmp.parquet');os.rename(f'{p}_{o}.tmp.parquet',f'{p}_{o}.parquet');break
        except Exception as e:print('again',o,str(e)[:200],flush=True);time.sleep(5)
    else:sys.exit('no '+o)
PR=prep(UP);BN=re.compile('[\u0980-\u09ff]')
def bn(nm,cm):
    d=dict(cm) if cm else {}
    v=d.get('bn') or (nm if nm and BN.search(nm) else None)
    if not v:return None
    v=re.sub(r'\s+',' ',re.split(r'[,(।|/]',v)[0]).strip(' .-');return v if 2<len(v)<=34 and BN.search(v) else None
def en(nm,cm):
    d=dict(cm) if cm else {};v=d.get('en') or (nm if nm and not BN.search(nm) else '');return re.split(r'[,(]',v)[0].strip()[:34]
xz=lambda g:((lambda q:((q.x-LO)*KX,-(q.y-LA)*KZ,q))(wkb.loads(bytes(g)).centroid))
div=[(cl,st,bn(nm,cm),en(nm,cm),*xz(g)) for cl,st,nm,cm,g in c.execute(f"select class,subtype,nm,cm,g from '{p}_div.parquet'").fetchall()]
plc=[(cat,bn(nm,cm),en(nm,cm),cf or 0,*xz(g)) for cat,nm,cm,cf,g in c.execute(f"select cat,nm,cm,confidence,g from '{p}_place.parquet'").fetchall()]
bl=np.array([(x,y) for x,y in c.execute(f"select x0,y0 from '{p}_bld.parquet'").fetchall()]);bl=np.c_[(bl[:,0]-LO)*KX,-(bl[:,1]-LA)*KZ]
# the heart of it: a town by name, else where the houses stand thickest
tw=[d for d in div if d[0] in('town','city') and PR.contains(d[6])]
H,ex,ez=np.histogram2d(bl[:,0],bl[:,1],bins=[np.arange(bl[:,0].min(),bl[:,0].max(),400),np.arange(bl[:,1].min(),bl[:,1].max(),400)])
def dens():
    for k in np.argsort(-H.ravel())[:400]:
        i,j=np.unravel_index(k,H.shape);x,z=ex[i]+200,ez[j]+200
        if PR.contains(Point(x/KX+LO,-z/KZ+LA)):return x,z
    return 0,0
cen=(tw[0][4],tw[0][5]) if tw else dens();print(KEY,'towns',[(t[2],t[3]) for t in tw],'centre',cen,'div',len(div),sum(1 for d in div if d[2]),'plc',len(plc),sum(1 for d in plc if d[1]),flush=True)
P=[];seen=set()
def add(k,n,e,x,z,s,co,R=0):
    if n in seen or R and any(math.hypot(x-q[3],z-q[4])<R for q in P):return
    seen.add(n);P.append((k,n,e,round(x),round(z),s,co))
META=json.load(open('meta.json'))[KEY]
add('zsad',META['n']+' শহর',META['en']+' Town',*cen,'উপজেলা সদর','#96281e')
n=0
for cl,st,b_,e_,x,z,q in sorted(div,key=lambda d:{'town':0,'city':0,'village':1,'hamlet':2}.get(d[0],3)):
    if b_ and PR.contains(q) and st=='locality':n+=1;add('d%d'%n,b_,e_ or b_,x,z,'গ্রাম' if cl!='town' else 'শহর','#4c8c1e',500)
KD=[(re.compile('বাজার|হাট|মার্কেট'),'বাজার','#1e468c'),(re.compile('কলেজ|বিদ্যালয়|মাদ্রাসা|মাদরাসা|স্কুল'),'শিক্ষা প্রতিষ্ঠান','#8c3c6e'),(re.compile('ঘাট|লঞ্চ|ফেরি'),'ঘাট','#0a5a96'),(re.compile('বাস স্ট্যান্ড|বাসস্ট্যান্ড|টার্মিনাল'),'বাস স্ট্যান্ড','#b4501e'),(re.compile('হাসপাতাল|থানা|সেতু|ব্রিজ|পার্ক|মন্দির|জাদুঘর|বিশ্ববিদ্যালয়|সেনানিবাস|বন্দর'),'পরিচিত জায়গা','#0a7a46')]
for rx,s,co in KD:
    k=0
    for cat,b_,e_,cf,x,z,q in sorted(plc,key=lambda d:-d[3]):
        if k>=14 or not b_ or not rx.search(b_) or not PR.contains(q):continue
        m0=len(P);n+=1;add('p%d'%n,b_,e_ or b_,x,z,s,co,300);k+=len(P)-m0
json.dump(P,open(f'P_{KEY}.json','w'),ensure_ascii=False)
def ring(r,k,a0=.6):return[(cen[0]+math.cos(a0+i*2*math.pi/k)*r,cen[1]+math.sin(a0+i*2*math.pi/k)*r) for i in range(k)]
inn=lambda L:[q for q in L if PR.contains(Point(q[0]/KX+LO,-q[1]/KZ+LA))]
open(f'places_{KEY}.py','w').write('P='+repr(P)+'\nHOSP='+repr([(META['n']+' উপজেলা স্বাস্থ্য কমপ্লেক্স',META['en']+' Health Complex',*cen)])+'\nYARD='+repr(inn(ring(1800,5))[:1] or [cen])+'\nPUMP='+repr([(cen[0]+300,cen[1]+300)]+inn(ring(3500,3))+inn(ring(8000,4,.2))+inn(ring(13000,5,.9)))+f'\nGARAGE={cen!r}\n')
print('data',round(time.time()-t0),'s, places',len(P),flush=True)
r=subprocess.run(['python3','make2.py',str(I),KEY],capture_output=True,text=True);open(f'out/{KEY}.log','w').write(r.stdout+r.stderr)
print(KEY,'made' if r.returncode==0 else 'FAILED '+r.stderr[-700:],round(time.time()-t0),'s',flush=True);sys.exit(r.returncode)

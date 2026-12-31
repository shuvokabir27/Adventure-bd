# Showrooms where cars stand for sale: a wide open hall, its name over the front, and a board with the price before every car. frame as the other sites: front = +z
import sys,os,json;sys.path[:0]=['/home/claude/kk','/home/claude/kk/orig'];os.chdir('/home/claude/kk')
import math,numpy as np,coach
from kit import M
from coach import text,lay,SC
T=json.load(open('/home/claude/kk/shop_table.json'))
CR=(.90,.88,.82);DK=(.07,.09,.09);ST=(.74,.76,.78);W1=(1,1,1);INK=(.05,.08,.07)
def write(m,t,h,cx,cy,z,col,mt=1,maxw=99,ax=None):
    k=text(t,h);w=k.shape[1]/SC;f=min(1,maxw/w);H=k.shape[0]/SC*f;W=w*f
    lay(m,k,lambda x,y:(cx-W/2+x/SC*f,cy+H/2-y/SC*f,z),(0,0,1),col,mt,0,1.2,30)
def hall(name,sub,ac,n,wd=None):
    m=M();b=lambda c,s,col,mt=1:m.box(c,s,col,mt);sl=30./n;e=[-15+30*sum(wd[:i])/sum(wd) for i in range(n+1)] if wd else [-15+i*sl for i in range(n+1)]
    b((0,-.60,-.4),(33,1.20,15.6),(.60,.61,.61),1);b((0,.004,-.4),(32.6,.02,15.2),(.80,.81,.80),1)          # floor
    for i in range(n+1):b((e[i],.018,-.2),(.08,.012,13.4),ac,1)
    b((0,.02,7.05),(32.6,.02,.30),ac,1);b((0,-.62,9.2),(12,1.2,4.6),(.34,.34,.34),7)
    b((0,2.6,-7.9),(32.4,5.2,.25),CR,1);b((0,.55,-7.74),(32.4,1.1,.06),ac,1);b((0,1.13,-7.73),(32.4,.06,.07),W1,1)   # back wall
    for s in(-1,1):
        b((s*16.1,2.6,-5.2),(.25,5.2,5.6),CR,1);b((s*15.95,.55,-5.2),(.05,1.1,5.6),ac,1);b((s*16.1,.45,1.8),(.22,.9,8.4),CR,1)
        b((s*16.1,2.6,6.6),(.42,5.2,.42),ST,3)
    q=[-1,1] if n%2 else [0];X=e[1:-1];mid=[X[len(X)//2-1],X[(len(X)+1)//2]] if len(X)%2==0 else [X[len(X)//2]]
    if n==10:mid=[X[1],X[5]]
    if n==7:mid=[X[1],X[4]]
    if n==6:mid=[X[1],X[3]]
    if n==5:mid=[X[0],X[3]]
    for x in mid:b((x,2.6,7.0),(.30,5.2,.30),ST,3);b((x,2.6,-7.6),(.30,5.2,.30),ST,3)
    b((0,5.32,-.35),(33.4,.26,16.0),(.93,.93,.91),1)                                     # roof, beams, light
    for i in range(n):
        x=(e[i]+e[i+1])/2;b((x,5.16,-.4),(.34,.05,11.),(1.,.99,.93),15);b((x,5.17,-.4),(.50,.05,11.2),(.5,.5,.5),1)
    for z in(-5.,0.,5.):b((0,5.10,z),(32.4,.20,.16),(.55,.57,.58),1)
    b((0,5.62,7.70),(33.6,.86,.22),ac,3);b((0,6.08,7.70),(33.7,.08,.30),W1,3);b((0,5.16,7.70),(33.7,.08,.30),W1,3)
    b((0,6.75,7.55),(20.,2.15,.24),DK,3);b((0,7.86,7.55),(20.2,.09,.34),ac,3);b((0,5.70,7.83),(.01,.01,.01),ac,1)
    for s in(-1,1):b((s*8.6,6.2,7.1),(.14,2.2,.5),(.5,.5,.5),1)
    write(m,name,1.02,0,6.95,7.69,(1.,.86,.42),15,18.4);write(m,sub,.44,0,5.62,7.83,W1,1,30)
    write(m,'দেখুন, পছন্দ করুন, কিনে চালিয়ে যান',.62,0,3.6,-7.76,INK,1,26)
    return m.arr()
def tag(n,p,ac):   # origin: on the floor, the board looks to +z
    m=M();b=lambda c,s,col,mt=1:m.box(c,s,col,mt)
    b((0,.02,0),(.62,.04,.42),DK,1);b((0,.42,-.03),(.07,.80,.05),ST,3);b((0,1.12,0),(2.02,.80,.06),DK,3);b((0,1.12,.033),(1.94,.72,.01),(.97,.95,.88),1);b((0,1.385,.041),(1.94,.19,.01),ac,1)
    write(m,n,.150,0,1.385,.050,W1,1,1.34);write(m,p,.36,0,1.04,.050,INK,1,1.82);return m.arr()
bn=lambda v:f'{v:,}'.translate(str.maketrans('0123456789','০১২৩৪৫৬৭৮৯'))
def indian(v):
    s=str(v);h=s[-3:];r=s[:-3];g=[]
    while r:g.insert(0,r[-2:]);r=r[:-2]
    return ','.join(g+[h]).translate(str.maketrans('0123456789','০১২৩৪৫৬৭৮৯'))
def words(v):
    o=[]
    for q,w in((10**7,'কোটি'),(10**5,'লাখ'),(1000,'হাজার')):
        if v//q:o.append(bn(v//q)+' '+w);v%=q
    return ' '.join(o)
AC=[(.10,.45,.30),(.75,.30,.05),(.10,.28,.55),(.55,.08,.12),(.20,.20,.24)]
if __name__=='__main__':
    src=open('coach_export.py').read();exec(src[src.index('b64='):src.index('E={};D={}')].replace('\n','\n') if 0 else 'import base64\n'+src[src.index("OUT="):src.index('E={};D={}')])
    E={}
    for i,s in enumerate(T['shops']):E['shop%d'%i]=hall(s['n'],s['sub'],AC[i],len(s['k']),s.get('w'))
    for i,s in enumerate(T['shops']):
        for k in s['k']:E['tag_'+k]=tag(T['names'][k],'৳'+words(T['price'][k]),AC[i])
    M_={};V=[];I=[];vo=io=0
    for n,a in E.items():p=pack(a);M_[n]=dict(l=[[vo,p['n'],io,len(p['i']),round(p['s'],6)]],d=[],r=round(float(np.linalg.norm(a[:,:3],axis=1).max()),3),h=round(float(a[:,1].max()),2));V.append(p['v']);I.append(p['i']);vo+=p['n'];io+=len(p['i'])
    VV=np.concatenate(V);II=np.concatenate(I);d=np.diff(II.astype('i4'),prepend=0).astype('i2').view('u1').reshape(-1,2);pl=lambda a:np.ascontiguousarray(a.T)
    OUT='/home/claude/kuakata-game/kuakata/shop.json';json.dump(dict(mesh=M_,v=b64(pl(VV)),i=b64(pl(d))),open(OUT,'w'),separators=(',',':'));print('verts',vo,'tris',io//3,os.path.getsize(OUT)/1e6,'MB')

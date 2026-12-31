import json
import numpy as np,math
from PIL import Image,ImageDraw
O='/home/claude/kuakata-game/kuakata/'
# --- the map: the town seen from straight above
import sys;sys.path.insert(0,'/home/claude/k/src');NOW=len(sys.argv)>1;import terra;terra.NOW=NOW;ter=terra.ter;Z=np.load('/home/claude/kk/inst2.npz' if NOW else '/home/claude/kk/inst.npz');X0,X1,Z0,Z1=-3600,4300,-2720,1850;S=.4;W,H=int((X1-X0)*S),int((Z1-Z0)*S);k=2;im=Image.new('RGB',(W*k,H*k),(150,196,112));d=ImageDraw.Draw(im);p=lambda x,z:((x-X0)*S*k,(z-Z0)*S*k)
box=lambda x0,z0,x1,z1,c:d.rectangle([*p(x0,z0),*p(x1,z1)],fill=c)
gx,gz=np.meshgrid(np.linspace(X0,X1,W*k//2),np.linspace(Z0,Z1,H*k//2));t=ter(gx,gz);a=np.zeros(t.shape+(3,));L=lambda c:np.array(c,float)
a[:]=L((150,196,112));a[t<3.72]=L((186,170,120));w=(gz>-95);a[w]=L((242,222,168));isl=(gz>70);a[isl&(t>1.9)&(gx>2000)]=L((150,196,112));f=((gx>1660)&(gx<2580)|(gx<-1540)&(gx>-2600))&(gz<-126)&(gz>-440)|(gx<-2950)&(gz<-78);a[f]=L((112,164,90))
sw=(gx>3210)&(gx<3850)&(gz<-140)&(gz>-545)&(t>3.7);a[sw]=(L((150,206,92))+np.clip(t[sw]-4,0,12)[:,None]*L((5,3,2)))*np.clip(1+(ter(gx[sw]+6,gz[sw]+4)-t[sw])*.07,.8,1.15)[:,None]
wt=(t<.05)|(np.hypot((gx-3520)/75,(gz+330)/42)<.98);t=np.where((gz>-60)&(gz<500),ter(np.where(np.abs(gx)<700,700.,gx),gz),t);deep=np.clip(-t/4,0,1)[...,None];a=np.where(wt[...,None],L((130,198,212))*(1-deep)+L((60,150,190))*deep,a);im=Image.fromarray(np.clip(a,0,255).astype('u1')).resize((W*k,H*k),Image.BILINEAR);d=ImageDraw.Draw(im)
box(705,-124,3905,-109,(236,226,206));box(-2640,-124,-705,-109,(236,226,206));box(700,-123,3905,-113,(92,96,104));box(-2640,-123,-700,-113,(92,96,104))
for u in(705,3905,-705,-2640):d.ellipse([*p(u-13,-131),*p(u+13,-105)],fill=(92,96,104))
for x_,z_ in((705,-215),(-705,-215),(1650,-480)):box(x_-4,z_,x_+4,-123,(150,150,150))
for c_ in(1900,-1950):d.line([p(c_+6*math.sin(v/22),v) for v in range(-126,-240,-4)],fill=(214,190,150),width=4)
box(3518,-280,3522,-123,(230,214,180));box(26,-1753,196,-1690,(206,206,200));box(26,-1936,196,-1867,(206,206,200));box(-80,-2376,-5,-2288,(196,150,120));box(2897,-62,2903,118,(150,100,60));box(6,-1466,122,-1334,(206,150,120));box(-48,-1324,-6,-1276,(196,196,188));box(-46,-1322,-32,-1278,(250,246,232));box(6,-1324,48,-1276,(150,134,116));A,DU=(124,126,130),(214,192,156)
if NOW:
    import nowtown as nt
    CZ,RZ=nt.CZ,nt.RZ;L_=(150,196,112);box(-345,-760,345,-250,(206,194,158));box(-60,-250,345,-126,(210,192,160));box(-9,-1250,9,-126,DU);box(-1770,-107,-50,-66,(168,170,172));d.polygon([p(-45,CZ+4)]+[p(*q) for q in nt.RW[3:]]+[p(-215,-66),p(-45,-66)],fill=(168,170,172))
    for u,v in((700,-123),(-710,-123)):d.rectangle([*p(u-6,-220),*p(u+16,-100)],fill=L_)
    d.rectangle([*p(700,-126),*p(1500,-109)],fill=L_);box(-2640,-122,-214,-112,A);box(1500,-122,3905,-112,A);d.ellipse([*p(-2653,-131),*p(-2627,-105)],fill=A)
    for a,b,z in nt.HL:box(a,z-2.6,b,z+2.6,(196,130,104))
    for x,z in nt.VL:box(x-2.6,-760,x+2.6,z,(196,130,104))
    box(905,-350,1025,-240,(170,206,130))
    def ln(P_,w=8,c=A):d.line([p(*q) for q in P_],fill=DU,width=w+6,joint='curve');d.line([p(*q) for q in P_],fill=c,width=w,joint='curve')
    V_=(176,168,152);ln([(0,CZ),(1150,CZ)]);ln(nt.RW);ln(nt.RE);ln([(0,RZ),(nt.JX,RZ)],8,V_);ln(list(nt.RN)+[(1656,-480)],8,V_);ln([(nt.JX,RZ),(nt.JX,CZ)],8,V_)
    box(-5,-1250,5,-126,A);d.ellipse([*p(-13,CZ-13),*p(13,CZ+13)],fill=A);d.ellipse([*p(-10,-146),*p(10,-126)],fill=A)
else:
    pass
if not NOW:
    box(-640,-100,640,-78,(214,178,136))
    for z in(-215,-318,-585,-700):box(-900,z-3.5,900,z+3.5,(186,186,184))
    for x in(150,330,560):
        for s in(-1,1):box(s*x-3.5,-1000,s*x+3.5,-205,(186,186,184))
    box(-2700,-487,X1,-473,(120,124,130));box(-21,-1246,21,-480,(120,124,130));box(-3,-1240,3,-480,(96,160,80));
box(-300,-1750,20,-1690,(196,176,146));box(-300,-1930,20,-1870,(196,176,146));box(-9,Z0,9,-1246,(214,192,156));box(-5,Z0,5,-1246,(120,124,130));box(-6,-1930,6,-1690,(224,70,60));box(-4.5,-1930,4.5,-1690,(150,152,156));NOW or box(-15,-430,15,-100,(226,212,192));
if not NOW:d.ellipse([*p(-46,-526),*p(46,-434)],fill=(226,212,192));d.ellipse([*p(-28,-508),*p(28,-452)],fill=(120,124,130));d.ellipse([*p(-15,-495),*p(15,-465)],fill=(96,170,200))
for f_,P_,_ in json.load(open('/tmp/lanes.json')):
    if f_&(2 if NOW else 1):d.line([p(*q) for q in P_],fill=(204,142,112),width=3,joint='curve')
FT=dict(garaj=(30,13),nh=(11,13),old=(12,11),bterm=(46,12),mosq=(16,11),schl=(27,10),thome=(9,8),thstl=(9,8),tshop=(7,6),trawl=(4,13),cargo=(4,15),hot=(28,18),high=(26,18),hs=(12,11),cot=(8,9),st=(6,5),sv=(6,5),kh=(7,6),kw=(9,6),kb=(9,6),temple=(24,20),pagoda=(12,12),parking=(58,34),playground=(22,13),viewdeck=(22,22),ahat=(46,15),pump=(15,26),sboat=(4,8),shed=(9,18),jetty=(4,48),watchtower=(9,9),stop=(10,4),stpu=(30,17),rainu=(17,9))
for n in Z.files:
    a=Z[n];x,z=a[:,3],a[:,11]
    if n[:4] in('mang','palm','jhau','bana') or n[:4]=='rain' and n!='rainu' or n[:4]=='kris':
        c=dict(kris=(214,92,60),palm=(110,168,70)).get(n[:4],(78,140,62));q=3.4*S*k
        for u,v in zip(x,z):
            if X0<u<X1 and v>Z0:a_,b=p(u,v);d.ellipse([a_-q,b-q,a_+q,b+q],fill=c)
for n in Z.files:
    a=Z[n];b=[v for t_,v in FT.items() if n.startswith(t_)]
    if not b or n.startswith('stop') and 0:continue
    w,h=b[0]
    for r in a:
        x,z=r[3],r[11];ax,az=np.array([r[0],r[8]]),np.array([r[2],r[10]]);c0=np.array([x,z])+(az*24 if n=='jetty' else 0);q=[c0+ax*w/2*i+az*h/2*j for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];col=tuple(int(min(1,v)*235) for v in r[12:15]) if n[:3] in('hot','hig') or n[:2] in('hs','nh') or n[:3]=='old' else (tuple(int(min(1,v)*225) for v in r[16:19]) if n[:2] in('th','ts') else (120,80,56) if n[:5]=='trawl' else None) or dict(temple=(200,50,34),ahat=(60,130,200),pump=(200,50,56),pagoda=(240,190,60),parking=(190,200,206),cot=(226,186,110),jetty=(170,116,70),shed=(196,150,90)).get(n.rstrip('0123456789'),(214,120,60));d.polygon([p(*v) for v in q],fill=col,outline=(90,80,70))
for r in Z['umbrella']:
    a_,b=p(r[3],r[11]);d.ellipse([a_-1.6,b-1.6,a_+1.6,b+1.6],fill=(226,60,48))
im=im.resize((W,H),Image.LANCZOS);im.save(O+('map_now.jpg' if NOW else 'map.jpg'),quality=86);print(W,H)

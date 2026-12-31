import sys,glob,json,math,numpy as np,cairocffi as C
G=glob.glob('/root/.claude/skills/synced/*/motion-video-3d/library/geo')[0];sys.path.insert(0,G)
from bdproj import tm_km
from PIL import Image,ImageDraw
from signs import font
U=json.load(open(G+'/bd_upazilas.json'))['upazilas'];RD=json.load(open(G+'/bd_roads.json'))['roads'];DV=json.load(open(G+'/bd_divisions.json'))
def polys(o):
    out=[]
    def rec(q):
        if isinstance(q,list) and q and isinstance(q[0],list) and q[0] and isinstance(q[0][0],(int,float)):out.append(np.array(q))
        elif isinstance(q,list):[rec(z) for z in q]
        elif isinstance(q,dict):[rec(z) for z in q.values()]
    rec(o);return [p for p in out if len(p)>3]
UP=[p for u in U for p in polys(u)];BB=np.array([[*p.min(0),*p.max(0)] for p in UP])
P=lambda lon,lat:np.array(tm_km(lon,lat),float)
KUA=P(90.1215,21.8160)
PL=[('ঢাকা',P(90.41,23.75),0),('বরিশাল',P(90.36,22.70),0),('পটুয়াখালী',P(90.335,22.355),0),('কলাপাড়া',P(90.243,21.985),1),('গঙ্গামতি',P(90.190,21.822),2),('লেম্বুর চর',P(90.097,21.841),2)]
def ease(x):x=min(max(x,0),1);return x*x*x*(x*(6*x-15)+10)
NB=np.array([P(*q) for q in((82,28),(99,28),(99,19.5),(93.2,19.8),(92.4,20.7),(92.2,21.5),(91.85,22.3),(91.4,22.75),(91.05,22.9),(90.6,23.2),(90.5,22.9),(90.3,22.3),(89.6,22.),(89.05,21.75),(88.7,21.62),(88.,21.65),(82,21.4))])
LB={}
def label(t,s,col):
    if (t,s) not in LB:
        f=font(s);im=Image.new('RGBA',(int(f.getlength(t))+40,int(s*1.9)));d=ImageDraw.Draw(im);d.text((im.width/2,im.height/2),t,font=f,fill=col,anchor='mm',stroke_width=max(3,s//11),stroke_fill=(255,255,255,255));LB[t,s]=im
    return LB[t,s]
def frame(t,N=1920):
    """t in 0..1 : whole country -> Kuakata coast"""
    k=ease(t*1.06);span=math.exp(math.log(330)*(1-k)+math.log(17)*k);z=N/span;ck=min(1,(1-(math.log(span/17)/math.log(330/17)))*1.35);c=np.array([-14,95.])*(1-ease(ck))+(KUA-(0,.8))*ease(ck)
    s=C.ImageSurface(C.FORMAT_ARGB32,N,N);x=C.Context(s);x.set_source_rgb(.63,.82,.93);x.paint();T=lambda p:(p-c)*z+N/2
    h=span*.75;vis=(BB[:,0]<c[0]+h)&(BB[:,2]>c[0]-h)&(BB[:,1]<c[1]+h)&(BB[:,3]>c[1]-h);x.set_line_join(C.LINE_JOIN_ROUND)
    def path(p):
        q=T(p);x.move_to(*q[0]);[x.line_to(*a) for a in q[1:]];x.close_path()
    path(NB);x.set_source_rgb(.88,.885,.86);x.fill()
    for i in np.flatnonzero(vis):path(UP[i])
    x.set_source_rgb(.45,.70,.84);x.set_line_width(9);x.stroke_preserve();x.set_source_rgb(.925,.945,.895);x.fill()
    for i in np.flatnonzero(vis):path(UP[i])
    x.set_source_rgba(.62,.70,.60,.75);x.set_line_width(1.6);x.stroke()
    # beach strip near Kuakata
    a=max(0,min(1,(60-span)/30))
    for w,cc,pas in((9,(.86,.60,.22),0),(6,(1,.86,.45),1)):
        for r in RD:
            big=r['hw'] in('motorway','trunk');
            if span>200 and not big:continue
            for l in r['lines']:
                q=np.array(l);
                if q[:,0].min()>c[0]+h or q[:,0].max()<c[0]-h or q[:,1].min()>c[1]+h or q[:,1].max()<c[1]-h:continue
                q=T(q);x.move_to(*q[0]);[x.line_to(*b) for b in q[1:]];x.set_source_rgb(*cc);x.set_line_width(w*(1 if big else .7)*(1.7 if span<60 else 1));x.set_line_cap(C.LINE_CAP_ROUND);x.stroke()
    a=np.ndarray((N,N,4),'u1',s.get_data()).copy()[...,2::-1];im=Image.fromarray(np.ascontiguousarray(a));d=ImageDraw.Draw(im)
    def pin(p,r,col):
        X,Y=T(p);d.ellipse([X-r*.5,Y-r*.18,X+r*.5,Y+r*.18],fill=(90,110,110));d.polygon([(X,Y),(X-r*.82,Y-r*1.55),(X+r*.82,Y-r*1.55)],fill=col);d.ellipse([X-r,Y-r*3,X+r,Y-r],fill=col);d.ellipse([X-r*.42,Y-r*2.42,X+r*.42,Y-r*1.58],fill=(255,255,255))
    def put(t_,p,s_,col,dy):
        l=label(t_,s_,col);X,Y=T(p);im.paste(l,(int(X-l.width/2),int(Y+dy-l.height/2)),l)
    for n,p,lv in PL:
        if (lv==0 and 25<span<600 and (n!='পটুয়াখালী' or span<200)) or (lv==1 and span<120) or (lv==2 and span<26):
            X,Y=T(p);d.ellipse([X-9,Y-9,X+9,Y+9],fill=(60,80,90),outline=(255,255,255),width=3);put(n,p,46 if lv else 50,(40,60,70,255),44)
    if span<60:put('বঙ্গোপসাগর',c*0+KUA+(0,span*.17),60,(30,96,140,255),0)
    r=34+10*math.sin(t*20)*(1-k)+14*k;pin(KUA,r,(222,40,36));put('কুয়াকাটা',KUA,int(64+16*k),(190,24,24,255),58)
    l=label('© OpenStreetMap contributors, geoBoundaries',26,(70,80,90,255));im.paste(l,(960-l.width//2,1420),l)
    return np.asarray(im)
if __name__=='__main__':
    import time,cv2
    for i,t in enumerate((0,.35,.7,1.)):
        q=time.time();f=frame(t);print(time.time()-q);cv2.imwrite(f'/home/claude/k/m{i}.jpg',f[...,::-1])

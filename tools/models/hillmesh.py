# what stands along the way east: boards, guard walls, stones, stilt houses, the long bridge, moon boats, the open jeep of the hills, a waterfall, viewing pavilions
import math,numpy as np,sys
import kit as K
from kit import M,smooth
CON=(.74,.72,.67);W=(.93,.92,.88);RD=(.78,.16,.12);BAM=(.74,.62,.36);TH=(.62,.52,.34)
PL=dict(nijam=('নিজামপুর গ্রাম','ধানখেত আর মাটির ঘর'),hajip=('হাজীপুর বাজার','সোনাতলা নদীর সেতু সামনে'),sonat=('সোনাতলা নদী','হাজীপুর সেতু'),pakhi=('পাখিমারা বাজার','নীলগঞ্জ, কলাপাড়া'),kumir=('কুমিরমারা গ্রাম','সবজি আর ফুলের খেত'),andha=('আন্ধারমানিক নদী','কলাপাড়া সেতু'),nbond=('কলাপাড়া নদীবন্দর','লঞ্চঘাট'),kalap=('কলাপাড়া','পটুয়াখালী জেলা'),nodi=('নদীর সেতু','কক্সবাজার যাওয়ার পথ'),coxs=('কক্সবাজার','লম্বা বালুর সৈকত'),himc=('হিমছড়ি','পাহাড় আর সাগরের রাস্তা'),band=('বান্দরবান','পাহাড়ি রাস্তা শুরু, আস্তে চালান'),nila=('নীলাচল','মেঘের কাছাকাছি'),shoi=('শৈলপ্রপাত','পাহাড়ি ঝর্ণা'),chim=('চিম্বুক পাহাড়','মেঘের উপরের রাস্তা'),ngir=('নীলগিরি','রাস্তার শেষ চূড়া'))
def boards(E,pic):
    for k,(a,b) in PL.items():
        sea=k in('nodi','coxs');pic('h_'+k,500,230,(12,90,130) if sea else (24,104,60),(8,62,100) if sea else (14,72,44),[(82,a,92,(255,255,255)),(176,b,46,(255,226,120))],(255,255,255));m=M()
        for sx in(-1,1):m.box((sx*1.75,1.25,0),(.26,2.5,.26),CON,7);m.box((sx*1.75,.15,0),(.5,.3,.5),(.62,.40,.30),7)
        m.box((0,2.55,0),(4.3,2.0,.14),(.42,.30,.20),5);m.box((0,3.62,0),(4.6,.14,.34),(.50,.34,.22),5)
        for s,y in((1,0),(-1,math.pi)):K.sign(m,'@h_'+k,(0,2.55,s*.085),4.06,1.80,y,mat=38)
        E.mesh('zh_'+k,m.arr())
    from PIL import Image
    if 'car' in E.m:   # number plates
        pic('plc',300,104,(246,246,240),(232,232,224),[(32,'ঢাকা মেট্রো-গ',38,(16,18,20)),(73,'২৩-৪৫৮১',44,(16,18,20))],(24,26,28));pic('plb',300,104,(12,96,58),(10,82,50),[(32,'ঢাকা মেট্রো-ব',38,(255,255,255)),(73,'১৫-০৭৯২',44,(255,255,255))],(240,240,236))
        for n,y0,z0,y1,z1,w in(('car',.372,2.352,.62,-2.372,.46),('suv',.372,2.335,.60,-2.30,.46),('bus',.53,5.87,.74,-5.862,.56)):
            for l in range(2):
                q=M();q.a.append(E.m[n][l])
                for y,z,t in((y0,z0,0),(y1,z1,math.pi)):q.box((0,y,z-(.012 if t==0 else -.012)),(w+.03,w*.36+.02,.014),(.06,.06,.065),1);K.sign(q,'@plb' if n=='bus' else '@plc',(0,y,z),w,w*.35,t,mat=38)
                if n=='bus':K.sign(q,'bus',(0,3.02,5.735),1.75,.27,0)
                E.m[n][l]=q.arr()
    pic('zz',220,220,(255,206,20),(248,190,10),[(150,'আঁকাবাঁকা',40,(20,16,8)),(190,'আস্তে চালান',34,(20,16,8)),(66,'S',110,(20,16,8))],(20,16,8));m=M();m.tube((0,0,0),(0,2.7,0),.045,(.80,.82,.84),3,0,8);m.box((0,2.35,.0),(1.02,1.02,.03),(.5,.5,.5),3)
    K.sign(m,'@zz',(0,2.35,.025),1.0,1.0,0,mat=38);K.sign(m,'@zz',(0,2.35,-.025),1.0,1.0,math.pi,mat=38);E.mesh('zwar',m.arr())
def low(m,f):return m
def cbr():   # twenty metres of the river bridge, along z, deck top at y = 0
    m=M();m.box((0,-.30,0),(11.4,.60,20.1),(.70,.69,.66),3,0);[m.box((sx*3.2,-1.15,0),(.9,1.2,20.1),(.66,.65,.62),3) for sx in(-1,0,1)];m.box((0,-2.1,0),(9.4,.9,1.6),(.68,.67,.64),3)
    for sx in(-1,1):
        m.tube((sx*2.7,-2.4,0),(sx*2.7,-20,0),.75,(.62,.61,.58),3,0,14);m.box((sx*5.45,.18,0),(.42,.40,20.1),(.80,.79,.75),3)
        for k in range(8):z=-8.75+k*2.5;m.box((sx*5.45,.80,z),(.20,.86,.20),W if k%2 else RD,1)
        for y in(.72,1.12):m.tube((sx*5.45,y,-10.05),(sx*5.45,y,10.05),.045,(.86,.87,.88),3,0,6)
    return m
def gwal():   # a guard wall four metres long, along x... banded red and white
    m=M();n=8
    for k in range(n):m.box((-1.80+k*.514,.42,0),(.514,.84,.30),W if k%2 else RD,1)
    m.box((0,.88,0),(4.12,.09,.40),CON,7);m.box((0,-.55,0),(4.1,1.2,.42),(.56,.52,.46),7);return m
def kms():
    m=M();m.box((0,.35,0),(.46,.70,.20),W,1);m.lathe([(.001,0),(.23,0)],(.95,.74,.10),1,0,18,(0,.70,0)) if 0 else None
    for k in range(9):a=k*math.pi/9;b=a+math.pi/9;m.raw([(0,.70,.10),(.23*math.cos(a),.70+.23*math.sin(a),.10),(.23*math.cos(b),.70+.23*math.sin(b),.10)],(0,0,1),0,(.96,.76,.10),1);m.raw([(0,.70,-.10),(.23*math.cos(b),.70+.23*math.sin(b),-.10),(.23*math.cos(a),.70+.23*math.sin(a),-.10)],(0,0,-1),0,(.96,.76,.10),1);m.quad((.23*math.cos(a),.70+.23*math.sin(a),-.10),(.23*math.cos(b),.70+.23*math.sin(b),-.10),(.23*math.cos(b),.70+.23*math.sin(b),.10),(.23*math.cos(a),.70+.23*math.sin(a),.10),(.96,.76,.10),1)
    return m
def mhut():   # a stilt house of the hills: bamboo walls, a wide thatch, a platform with a ladder
    m=M();y=1.7
    for x in(-2.7,-.9,.9,2.7):
        for z in(-2.,0,2.,3.7):m.tube((x,-2.6,z),(x,y,z),.085,(.52,.40,.26),5,0,6)
    m.box((0,y+.06,.8),(6.2,.12,6.2),BAM,5)
    for k in range(14):m.box((-2.86+k*.44,y+.14,.8),(.40,.03,6.2),tuple(np.array(BAM)*(.86+.18*(k%3)/2)),5)
    for z in(-2.,1.9):
        for k in range(18):
            x=-2.55+k*.30
            if z>0 and 6<k<10:continue
            m.box((x,y+1.25,z),(.28,2.3,.06),tuple(np.array(BAM)*(.80+.25*((k*7)%5)/4)),5)
    for sx in(-1,1):
        for k in range(13):m.box((sx*2.7,y+1.25,-1.85+k*.30),(.06,2.3,.28),tuple(np.array(BAM)*(.80+.25*((k*5)%4)/3)),5)
        m.box((sx*2.74,y+1.45,-.05),(.05,.8,.9),(.16,.12,.08),1);m.tube((sx*2.9,y+.95,2.),(sx*2.9,y+.95,3.85),.04,BAM,5,0,5)
    for x in(-2.9,-1.45,1.45,2.9):m.tube((x,y,3.85),(x,y+.95,3.85),.04,BAM,5,0,5)
    m.tube((-2.9,y+.95,3.85),(-.7,y+.95,3.85),.04,BAM,5,0,5);m.tube((.7,y+.95,3.85),(2.9,y+.95,3.85),.04,BAM,5,0,5)
    g=M();q=[(-3.5,y+2.1),(0,y+4.3),(3.5,y+2.1)]
    for sx in(-1,1):
        for k in range(5):   # layers of thatch
            a,b=k/5,(k+1.25)/5;xa,xb=sx*3.6*a,sx*3.6*b;ya,yb=y+4.35-2.35*a,y+4.35-2.35*b;m.quad((xa,ya+.10,-2.7),(xa,ya+.10,4.2),(xb,yb+.02,4.2),(xb,yb+.02,-2.7),tuple(np.array(TH)*(.88+.10*(k%3))),6) if sx<0 else m.quad((xa,ya+.10,4.2),(xa,ya+.10,-2.7),(xb,yb+.02,-2.7),(xb,yb+.02,4.2),tuple(np.array(TH)*(.88+.10*(k%3))),6)
    for z in(-2.,1.9):m.raw([(-2.7,y+2.4,z),(2.7,y+2.4,z),(0,y+4.2,z)],(0,0,1 if z>0 else -1),0,tuple(np.array(BAM)*.85),5)
    for sx in(-.42,.42):m.tube((sx,-.5,5.3),(sx,y+.1,3.9),.045,(.50,.38,.24),5,0,6)
    for k in range(7):u=(k+1)/8;m.tube((-.42,-.5+u*2.3,5.3-u*1.4),(.42,-.5+u*2.3,5.3-u*1.4),.032,(.56,.44,.28),5,0,5)
    return m
def hview():   # a round viewing pavilion with benches
    m=M();m.lathe([(0,.35),(3.7,.35),(3.8,.30),(3.8,-1.6)],(.72,.62,.52),7,0,24)
    for k in range(8):a=k*math.pi/4;x,z=3.2*math.cos(a),3.2*math.sin(a);m.tube((x,.3,z),(x,3.1,z),.10,W,1,0,8)
    for k in range(7):a=k*math.pi/4+math.pi/2+math.pi/4*0+.0;b=a+math.pi/4;p=lambda t,y:(3.2*math.cos(t),y,3.2*math.sin(t));[m.tube(p(a+math.pi/4*0+.0,y),p(b,y),.045,(.86,.50,.20),1,0,5) for y in(.85,1.25)]
    q=M();q.lathe([(4.5,3.0),(3.0,3.75),(1.2,4.75),(.05,5.3)],(.66,.24,.18),6,0,24);m.a.append(smooth(q.arr(),50));m.lathe([(4.5,3.0),(4.5,2.92),(0,3.05)],(.55,.40,.28),5,0,24);m.ball((0,5.4,0),.16,(.9,.75,.3),16,0,8);return m
def samp():   # the moon boat of Cox's Bazar: both ends sweep up
    m=M();n=21;Z=np.linspace(-1,1,n);S=[]
    for t in Z:
        w=1.05*max(0,1-abs(t)**2.6)**.7+.04;y=2.1*abs(t)**2.7;z=4.3*t;S.append([(-w,y+.95,z),(-w*.86,y+.42,z),(-w*.45,y+.10,z),(0,y,z),(w*.45,y+.10,z),(w*.86,y+.42,z),(w,y+.95,z)])
    q=M();q.loft(S,(1,1,1),3,1,False);m.a.append(smooth(q.arr(),60));q=M();q.loft([[(x*.94,y+.05*(1 if abs(x)<1e-6 else 1),z) for x,y,z in s] for s in S],(.46,.32,.20),5,0,False);m.a.append(smooth(q.arr(),60))
    for sx in(0,6):
        for a,b in zip(S[:-1],S[1:]):m.tube(a[sx],b[sx],.055,(.95,.80,.30),1,0,5)
    for t in(-.42,-.1,.22,.5):w=1.0*max(0,1-abs(t)**2.6)**.7;m.box((0,2.1*abs(t)**2.7+.72,4.3*t),(w*2,.07,.26),(.62,.46,.30),5)
    m.tube((.35,.75,-1.6),(.55,.95,2.4),.03,(.70,.54,.34),5,0,5);return m
def wfal():   # rock steps with falling water, facing +z; its foot at y = 0
    m=M();r=np.random.default_rng(6)
    for k in range(64):
        x=r.normal()*4.2;u=r.random();y=u*8.6;z=-u*5.2+r.normal()*.5;s=r.uniform(.8,2.1)
        if abs(x)<1.4:z-=1.1
        a=M();a.ball((0,0,0),1,tuple(np.array((.34,.32,.29))*r.uniform(.75,1.25)),7,0,6);q=a.arr().copy();q[:,:3]=q[:,:3]*np.array([s,s*.72,s])+(x,y-.3,z-.8);m.a.append(q)
    N=14
    for k in range(N):
        a,b=k/N,(k+1)/N;f=lambda t:(8.9*(1-t),-4.7*(1-t)+.55*math.sin(t*9)+.55);(y0,z0),(y1,z1)=f(a),f(b);w0,w1=1.0+.5*a,1.0+.5*b;m.quad((-w0,y0,z0),(-w1,y1,z1),(w1,y1,z1),(w0,y0,z0),(1,1,1),44,0,[(0,a*6),(0,b*6),(1,b*6),(1,a*6)])
    m.lathe([(0,.10),(3.4,.06)],(.20,.40,.40),12,0,20,(0,0,3.0));return m
def cjeep():   # চান্দের গাড়ি: the open jeep of the hills, with its wheels on, for the traffic
    import jeep;m=M();a=jeep.body().arr();m.a.append(a);w=jeep.wheel()
    for x in(.76,-.76):
        for z in(1.22,-1.22):q=w.copy();q[:,:3]+=np.array([x,.40,z]);m.a.append(q)
    return m
def boulder(seed,sz,n):   # a block split along flat faces
    r=np.random.default_rng(seed);N=r.normal(size=(17,3));N/=np.linalg.norm(N,axis=1)[:,None];off=r.uniform(.62,1.,17);N=np.concatenate([N,[[0,1,.12],[0,-1,0]]]);off=np.concatenate([off,[.66,.8]])
    q=M();q.ball((0,0,0),1,(1,1,1),45,0,n);v=q.arr().copy();d=v[:,:3]/np.linalg.norm(v[:,:3],axis=1)[:,None];k=d@N.T;R=np.min(np.where(k>.05,off/np.maximum(k,.05),9.),axis=1);P=d*np.minimum(R,1.35)[:,None]*np.array(sz)
    T=P.reshape(-1,3,3);nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None];c=T.mean(1);nn*=np.sign((nn*c).sum(1))[:,None];return P,np.repeat(nn,3,0)
def rock(i,l):
    r=np.random.default_rng(300+i);m=M();L=[[((0,.7,0),(3.1,2.1,1.9)),((2.3,.2,.7),(1.9,1.3,1.4)),((-2.5,.1,.5),(1.7,1.5,1.5)),((.6,2.1,-.8),(1.7,1.2,1.3))],[((0,1.3,0),(1.9,2.7,1.6)),((1.6,.3,.5),(1.4,1.3,1.2)),((-1.5,.5,.2),(1.3,1.6,1.3))],[((0,.2,0),(1.2,.8,1.)),((1.3,.0,.4),(.7,.5,.6)),((-.9,.0,.7),(.6,.45,.5))]][i]
    for j,(o,sz) in enumerate(L):P,N=boulder(i*31+j*7+5,sz,[13,8,5][l]);t=r.uniform(.84,1.14);m.raw(P+np.array(o),N,(0,0),(t,t*.99,t*.96),45)
    return m.arr()
def bfen():   # a bamboo fence four metres long, along x: rails and slanting canes, tied to posts
    m=M();c=lambda k:tuple(np.array((.80,.62,.32))*(.86+.07*(k%4)))
    for x in(-2.,0.):m.tube((x,-.7,0),(x,1.12,0),.055,(.46,.33,.20),5,0,6)
    for j,y in enumerate((.34,.98)):m.tube((-2.1,y,.06),(2.1,y+.03,.06),.036,c(j),5,0,6)
    for k in range(5):x=-1.95+k*.8;m.tube((x,.32,.10),(x+.68,1.0,.10),.028,c(k+1),5,0,5)
    return m
def mpost():   # a post at the edge of the drop, white head and an orange band
    m=M();m.tube((0,-.6,0),(0,.92,0),.062,(.30,.24,.18),5,0,8);m.tube((0,.62,0),(0,.80,0),.070,(.95,.42,.08),1,0,8);m.tube((0,.80,0),(0,.96,0),.070,(.92,.90,.84),1,0,8);return m
def sigp():   # a signal post: its arm reaches over the lane, a second head lower on the post; faces +z
    m=M();g=(.20,.23,.22);k=(.055,.06,.06);m.tube((0,-.5,0),(0,5.5,0),.085,g,1,0,10);m.box((0,.18,0),(.42,.36,.42),(.62,.60,.56),7);m.tube((0,5.25,0),(3.3,5.45,0),.06,g,1,0,8)
    for j in range(6):m.lathe([(.087,.55+j*.36),(.087,.73+j*.36)],(.95,.70,.10) if j%2 else (.12,.13,.13),1,0,10)
    for x,y0,z in((3.0,4.55,0),(0,2.75,.12)):
        m.box((x,y0+.52,z),(.42,1.22,.20),k,1);m.box((x,y0+.52,z-.12),(.62,1.42,.03),(.07,.08,.08),1)
        for j,c in enumerate(((.03,.11,.06),(.15,.10,.02),(.15,.03,.02))):
            y=y0+.14+j*.38;m.ball((x,y,z+.09),.125,c,1,0,12)
            for a in range(7):   # the hood over each lamp
                t,u=[math.pi*(q/7) for q in(a,a+1)];A=(x+.16*math.cos(t),y+.16*math.sin(t));B=(x+.16*math.cos(u),y+.16*math.sin(u));m.quad((A[0],A[1],z+.10),(B[0],B[1],z+.10),(B[0],B[1],z+.30),(A[0],A[1],z+.30),k,1);m.quad((B[0],B[1]-.006,z+.10),(A[0],A[1]-.006,z+.10),(A[0],A[1]-.006,z+.30),(B[0],B[1]-.006,z+.30),k,1)
    return m
def zeb():   # zebra crossing over a road along z, with the stop lines before it
    m=M();c=(.80,.79,.74)
    for k in range(7):m.box((-2.85+k*.95,0,0),(.50,.012,2.8),tuple(np.array(c)*(.92+.08*(k%2))),7,faces='Y')
    return m
def zline():m=M();m.box((0,0,0),(3.0,.012,.36),(.82,.81,.76),7,faces='Y');return m
def slamp():m=M();m.ball((0,0,0),.165,(1,1,1),46,1,12);return m
def meshes(E):
    for n,f in dict(sigp=sigp,zeb=zeb,zline=zline,slamp=slamp).items():E.mesh(n,f().arr())
    for i in range(3):E.m[f'rock{i}']=[rock(i,l) for l in range(3)]
    E.mesh('bfen',bfen().arr());E.mesh('mpost',mpost().arr())
    for n,f in dict(cbr=cbr,gwal=gwal,kms=kms,mhut=mhut,hview=hview,samp=samp,wfal=wfal,cjeep=cjeep).items():E.mesh(n,f().arr())
NAMES=['sigp','zeb','zline','slamp','rock0','rock1','rock2','bfen','mpost','cbr','gwal','kms','mhut','hview','samp','wfal','cjeep','zwar']+['zh_'+k for k in PL]+['gorj0','gorj1','bamb0','bamb1']

# two more ways to move for the men of the fire service: running, and holding a jet of water. Added behind the people already packed
import json,base64,sys,numpy as np,people2 as P
F='/home/claude/kuakata-game/kuakata/people.json';j=json.load(open(F));C=j['m']['shirt']['clip']
if 'halt' in C:sys.exit('there already')
n=j['rows'];pal=np.frombuffer(base64.b64decode(j['p']),'u1').reshape(4,-1).T.copy().view('<f4').reshape(n,-1,3,4);G={}
o=P.push
def push(name,L,**k):G.update(sys._getframe(1).f_locals);o(name,L,**k)
P.push=push;P.person('shirt');b=G['b'];lw=G['lw'];r=np.radians
i0=C['idle'][0];a=np.array(b.pose(P.idle(0,0)));sh=pal[i0][:,1,3]-a[:,1,3];print('shift',sh.min(),sh.max(),'match',np.abs(pal[i0][:,:,:3]-a[:,:,:3]).max())
R=[]
if 'run' not in C:
  C['run']=[n,16]
  for k in range(16):R.append(np.array(P.gait(b,k/16,True,0)))
  C['hose']=[n+16,8]
  for k in range(8):
    t=2*np.pi*k/8;q=P.idle(k/8);q.update(sx=.10+.01*np.sin(t*2),hx=-.04,hy=.0,sy=-.10,uaL=(r(40)+.012*np.sin(t*2),-.16),laL=(r(74),-.42),uaR=(r(-6)+.012*np.sin(t*2),.10),laR=(r(74),-.30),grL=.9,grR=.9,ulL=(r(16),-.04),llL=(r(-6),-.04),ulR=(r(-8),.12),llR=(r(-16),.10));m=np.array(b.pose(q));m[:,1,3]+=sh.mean()-.03;R.append(m)
# the policeman's signs: one hand up against those who come, the other sends them round
C['halt']=[n+len(R),12]
for k in range(12):
    t=2*np.pi*k/12;q=P.idle(k/12);q.update(hx=.02,hy=.10*np.sin(t),sx=.0,uaR=(r(84),.10),laR=(r(96),.02),uaL=(r(38)+.20*np.sin(t),.62),laL=(r(86)+.45*np.sin(t),.30+.35*np.cos(t)),grR=-.12,grL=-.05);m=np.array(b.pose(q));m[:,1,3]+=sh.mean();R.append(m)
C['awe']=[n+len(R),8]   # both hands to the head
for k in range(8):
    t=2*np.pi*k/8;q=P.idle(k/8);q.update(hx=-.06,sx=-.03,uaR=(r(76),.70),laR=(r(196)+.03*np.sin(t),-.62),uaL=(r(76),.70),laL=(r(196)-.03*np.sin(t),-.62),grR=.1,grL=.1);m=np.array(b.pose(q));m[:,1,3]+=sh.mean();R.append(m)
P2=np.concatenate([pal,np.array(R,'f4')]).astype('<f4');j['rows']=len(P2);j['p']=base64.b64encode(np.ascontiguousarray(P2.view('u1').reshape(-1,4).T).tobytes()).decode();json.dump(j,open(F,'w'),separators=(',',':'));print(P2.shape,C)
# all the others put their hands to the head as well
j=json.load(open(F));n=j['rows'];pal=np.frombuffer(base64.b64decode(j['p']),'u1').reshape(4,-1).T.copy().view('<f4').reshape(n,-1,3,4);R=[]
for nm in P.KN:
    C=j['m'][nm]['clip']
    if 'awe' in C:continue
    P.person(nm);b=G['b'];fem=min((0,1),key=lambda f:np.abs(pal[C['idle'][0]][:,:,:3]-np.array(b.pose(P.idle(0,f)))[:,:,:3]).max());sh=(pal[C['idle'][0]][:,1,3]-np.array(b.pose(P.idle(0,fem)))[:,1,3]).mean();C['awe']=[n+len(R),4]
    for k in range(4):
        t=2*np.pi*k/4;q=P.idle(k/4,fem);q.update(hx=-.06,sx=-.03,uaR=(r(76),.70),laR=(r(196)+.03*np.sin(t),-.62),uaL=(r(76),.70),laL=(r(196)-.03*np.sin(t),-.62),grR=.1,grL=.1);m=np.array(b.pose(q));m[:,1,3]+=sh;R.append(m)
if R:
    P2=np.concatenate([pal,np.array(R,'f4')]).astype('<f4');j['rows']=len(P2);j['p']=base64.b64encode(np.ascontiguousarray(P2.view('u1').reshape(-1,4).T).tobytes()).decode();json.dump(j,open(F,'w'),separators=(',',':'));print('all',P2.shape)

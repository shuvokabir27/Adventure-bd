# three more ways to move for the ambulance men: pushing a cot, bending down to lift, stooping along inside the van. And where the head is in every frame, for what is worn on it
import json,base64,sys,numpy as np,people2 as P
F='/home/claude/kuakata-game/kuakata/people.json';j=json.load(open(F));C=j['m']['shirt']['clip'];n=j['rows'] if 'push' not in C else C['push'][0]
pal=np.frombuffer(base64.b64decode(j['p']),'u1').reshape(4,-1).T.copy().view('<f4').reshape(-1,len(P.GR),3,4)[:n];G={};o=P.push
def push(name,L,**k):G.update(sys._getframe(1).f_locals);o(name,L,**k)
P.push=push;P.person('shirt');b=G['b'];r=np.radians
a=np.array(b.pose(P.idle(0,0)));sh=(pal[C['idle'][0]][:,1,3]-a[:,1,3]).mean();fy=min(b.X['ftL'][1],b.X['ftR'][1])*b.sc;fz=(b.X['ftL'][2]+b.X['ftR'][2])/2*b.sc
R=[];ARM=dict(uaL=(r(6),.13),laL=(r(33),.03),uaR=(r(6),.13),laR=(r(33),.03),grL=1.05,grR=1.05)
C['push']=[n,16];last={};pose=b.pose
def rec(q):last.clear();last.update(q);return pose(q)
b.pose=rec
for k in range(16):
    m0=np.array(P.gait(b,k/16,0,0));q=dict(last);q.update(ARM);q['sx']=.08;q['sy']=q.get('sy',0)*.35;m=np.array(pose(q));R.append(m)
b.pose=pose
def stand(q):   # the feet stay where they are
    m=np.array(pose(q));m[:,1,3]+=sh+fy-min(b.X['ftL'][1],b.X['ftR'][1])*b.sc;m[:,2,3]+=fz-(b.X['ftL'][2]+b.X['ftR'][2])/2*b.sc;return m
C['lift']=[n+len(R),10]
for k in range(10):
    u=k/9;u=u*u*(3-2*u);v=max(0,1-u);R.append(stand(dict(sx=.80*u,hx=-.42*u,ulL=(r(82)*u,.10+.06*u),llL=(r(-38)*u,.05),ulR=(r(82)*u,.10+.06*u),llR=(r(-38)*u,.05),ftL=0.,ftR=0.,uaL=(r(6)+r(22)*u,.13),laL=(r(33)*v+r(26)*u,.03),uaR=(r(6)+r(22)*u,.13),laR=(r(33)*v+r(26)*u,.03),grL=.8,grR=.8)))
C['stoop']=[n+len(R),12]
for k in range(12):
    t=2*np.pi*k/12;s=np.sin(t);R.append(stand(dict(sx=1.02,hx=-.62,ulL=(r(46)+.26*s,.08),llL=(r(-26)-.14*max(0,-np.cos(t))+.16*s,.04),ulR=(r(46)-.26*s,.08),llR=(r(-26)-.14*max(0,np.cos(t))-.16*s,.04),uaL=(r(34)-.1*s,.12),laL=(r(46),.02),uaR=(r(34)+.1*s,.12),laR=(r(46),.02),grL=.7,grR=.7)))
P2=np.concatenate([pal,np.array(R,'f4')]).astype('<f4');h=P.GR.index('head');I=np.vstack([P2[C['idle'][0]][h],[0,0,0,1]]);q=np.linalg.inv(I)@np.array([0,1.55,.035,1]);HD={}
for c in('idle','walk','run','talk','push','lift','stoop','sit','drive'):
    HD[c]=[]
    for k in range(C[c][1]):
        M=P2[C[c][0]+k][h];p=M@q;D_=M[:,:3]@np.linalg.inv(I[:3,:3]);HD[c].append([round(float(p[2]),3),round(float(p[1]),3),round(float(np.arctan2(D_[2,1],D_[1,1])),3)])
j['m']['shirt']['hd']=HD;j['rows']=len(P2);j['p']=base64.b64encode(np.ascontiguousarray(P2.view('u1').reshape(-1,4).T).tobytes()).decode();json.dump(j,open(F,'w'),separators=(',',':'));print(P2.shape,{k:v[-1] for k,v in HD.items()})

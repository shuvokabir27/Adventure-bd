/* ---------- in and out by the door: the walker goes round to the driver's side, opens, gets in, pulls it shut; and the same backwards ---------- */
const RIG=__RIG__;
const QT={f(p,o){/* of a 3x4 matrix */const a=p[o],b=p[o+1],c=p[o+2],d=p[o+4],e=p[o+5],f=p[o+6],g=p[o+8],h=p[o+9],i=p[o+10],t=a+e+i;let q;if(t>0){const s=.5/sqrt(t+1);q=[(h-f)*s,(c-g)*s,(d-b)*s,.25/s]}else if(a>e&&a>i){const s=2*sqrt(1+a-e-i);q=[.25*s,(b+d)/s,(c+g)/s,(h-f)/s]}else if(e>i){const s=2*sqrt(1+e-a-i);q=[(b+d)/s,.25*s,(f+h)/s,(c-g)/s]}else{const s=2*sqrt(1+i-a-e);q=[(c+g)/s,(f+h)/s,.25*s,(d-b)/s]}return QT.n(q)},
 n(q){const l=hypot(...q)||1;return q.map(v=>v/l)},m(a,b){return[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]]},
 l(a,b,t){if(t<=0)return a;if(t>=1)return b;const s=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3]<0?-t:t;return QT.n(a.map((v,i)=>v*(1-t)+b[i]*s))},
 a(x,y,z,t){const s=sin(t/2);return[x*s,y*s,z*s,cos(t/2)]},v(q,p){const[x,y,z,w]=q,a=2*(y*p[2]-z*p[1]),b=2*(z*p[0]-x*p[2]),c=2*(x*p[1]-y*p[0]);return[p[0]+w*a+y*c-z*b,p[1]+w*b+z*a-x*c,p[2]+w*c+x*b-y*a]},
 to(a,b){const A=hypot(...a)||1,B=hypot(...b)||1,d=(a[0]*b[0]+a[1]*b[1]+a[2]*b[2])/A/B;return QT.n([(a[1]*b[2]-a[2]*b[1])/A/B,(a[2]*b[0]-a[0]*b[2])/A/B,(a[0]*b[1]-a[1]*b[0])/A/B,1+max(d,-.999)])}};
const v3={a:(a,b)=>[a[0]+b[0],a[1]+b[1],a[2]+b[2]],s:(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],k:(a,k)=>[a[0]*k,a[1]*k,a[2]*k],m:(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t],d:(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]};
/* where one gets in when there is no door: x of the side, from z to z */
const OPN={erick:[.70,-.05,.80],tractor:[.52,-.12,.72],trolley:[.52,-.12,.72],nosimon:[.50,-.42,.80]};
const DOR={CB:{k:0},
 /* doors.json: which triangles of the body belong to the door, and the pieces that take their place */
 load(j,sI,mk){const I=undelta(rows(j.i,2)),vb=mk(gl.ARRAY_BUFFER,rows(j.v,20)),ib=mk(gl.ELEMENT_ARRAY_BUFFER,I),V=l=>l?vao(l,vb,ib):null,cutv=(n,rm)=>{const[b_,i_]=sI(n),l=D.m[n].l[0],X=new Set(rm),o=new Uint16Array(l[3]-3*X.size);let w=0;for(let t=0;t<l[3]/3;t++)if(!X.has(t))for(let q=0;q<3;q++)o[w++]=i_[l[2]+t*3+q];return vao([l[0],l[1],0,w,l[4]],b_,mk(gl.ELEMENT_ARRAY_BUFFER,o))};
  D.dr={};for(const k in j.k){const e=j.k[k];D.dr[k]={h:e.h,hd:e.hd,p:e.p,add:e.add,d:V(e.d),x:V(e.x),o:V(e.o),bv:e.rm?cutv(e.b,e.rm):null,cb:e.cb&&e.cb.d?{bv:cutv(e.cb.n,e.cb.rm),x:V(e.cb.x),d:V(e.cb.d)}:null}}},
 /* the turn of the leaf about its hinge */
 mat(E,a){const c=cos(a),s=sin(a),[x,z]=E.h;return[[c,0,s,0,1,0,-s,0,c],[x-x*c-z*s,0,z-z*c+x*s]]},
 pt(E,a,p){const c=cos(a),s=sin(a),x=p[0]-E.h[0],z=p[2]-E.h[1];return[E.h[0]+x*c+z*s,p[1],E.h[1]+z*c-x*s]},
 W(c,x,z){const s=sin(c.h),k=cos(c.h);return[c.x+s*z-k*x,c.z-k*z-s*x]},
 L(c,X,Z){const s=sin(c.h),k=cos(c.h),u=X-c.x,v=Z-c.z;return[-(u*k+v*s),u*s-v*k]},
 fr(who,n,i){const m=D.pm[who].clip[n],K=who+n+i,H=this.H||(this.H={});if(H[K])return H[K];const r=(m[0]+min(m[1]-1,i))*516,q=[];for(let b=0;b<43;b++)q.push(QT.f(D.pal,r+b*12));const J=RIG.J[who][0],p=QT.v(q[0],J);return H[K]={q,p:[p[0]+D.pal[r+3],p[1]+D.pal[r+7],p[2]+D.pal[r+11]]}},
 fk(q,p,J){const X=[p];for(let b=1;b<43;b++){const a=RIG.pa[b];X[b]=v3.a(X[a],QT.v(q[a],v3.s(J[b],J[a])))}return X},
 sub(b){const H=this.S_||(this.S_={});if(H[b])return H[b];const o=[b];for(let i=b+1;i<43;i++)if(o.includes(RIG.pa[i]))o.push(i);return H[b]=o},
 /* everything that depends on the vehicle and on who gets in */
 cfg(c){const k=c.k||'jeep',S=vsp(c),E=D.dr&&D.dr[k],O=OPN[k];if(!E&&!O)return null;const who=P.who,J=RIG.J[who];if(!J)return null;const Z=this.fr(who,k==='erick'||S.bar?'bar':'drv',4),I=this.fr(who,'idle',0),f=S.f||1,t=S.t||[0,0,0],ZX=this.fk(Z.q,Z.p,J).map(p=>[p[0]*f+t[0],p[1]*f+t[1],p[2]*f+t[2]]),hip=ZX[0];
  let zr,zf,xo,yt=99;if(E){const z=E.p.map(p=>p[0]);zr=min(...z);zf=max(...z);xo=-E.h[0]+.02;const m=max(...E.p.map(p=>p[1]));if(!/^(jeep|wjeep|buggy|army6|cng)$/.test(k))yt=k==='inbus'?2.68:m}else{xo=O[0];zr=O[1];zf=O[2]}
  const gy=(x,z)=>{const w=this.W(c,x,z);return hgt(w[0],w[1],c.y+.6)-c.y-lfh_(c)},Bz=max(zr+.20,min(hip[2]+.24,zf-.42)),g=gy(-xo-.4,Bz),F=min(ZX[9][1],ZX[12][1])-.10,rel=F-g,n=rel>1.08?2:rel>.70?1:0;
  const A=E?[-xo-.47,zr-.26]:[-xo-.50,Bz],B=[-xo-.31,Bz],w=E?zf-zr:0,am=E?cl(1.22-(w-.8)*.25,1.0,1.25):0;
  const q={c,k,S,E,who,J,Z,I,f,t,ZX,hip,xo,zr,zf,yt,A,B,g,F,n,am,gy,hy:I.p[1],w};
  /* the hours */let T_=0;const N=(n_,d)=>q[n_]=T_+=d;N('t1',E?.36:.01);N('t2',E?.62:.01);N('t3',E?.52:.30);N('tc',.60*n);N('t4',.40);N('t5',.52);N('t6',.34);N('t7',E?.62:.02);N('te',.26);return q},
 ok(q){const c=q.c,fr=p=>{const w=this.W(c,...p),f=spot(w[0],w[1],c.y+.3);return f!==null&&f>-.3&&abs(f-c.y)<1.3&&!CARS.some(o=>o!==c&&inCar(o,w[0],w[1],.1))};return fr(q.A)&&fr(q.B)},
 begin(c,cb){if(P.dr||IN||P.sail||tower||pick||!c||c.dead||c.tb||c.fire||!CARS.includes(c)||hypot(c.x-P.x,c.z-P.z)>15||abs(c.y-P.y)>3)return false;const q=this.cfg(c);if(!q||!this.ok(q))return false;if(AU.on)auto(false,false,true);P.cyc=false;jo.run=false;P.wv=0;P.air=0;c.v=0;btns();
  /* round the car, by the shorter way that is free */const p=this.L(c,P.x,P.z),S=q.S,X=S.hw+.62,Zf=S.hl+.62,Zb=-S.hl-.62-(S.bk||0);let R=[];if(p[0]>-S.hw-.15&&!(p[0]<0&&(p[1]>Zf-.4||p[1]<Zb+.4))||0){const side=e=>{const z=e>0?Zf:Zb,o=[];if(p[0]>-S.hw-.15&&(e>0?p[1]<z-.3:p[1]>z+.3))o.push([max(p[0],X),z]);o.push([-X,z]);return o},len=o=>{let a=p,s=0;for(const b of[...o,q.A]){s+=hypot(b[0]-a[0],b[1]-a[1]);a=b}return s},free=o=>o.every(b=>{const w=this.W(c,...b);return spot(w[0],w[1],c.y+.3)!==null&&!CARS.some(k=>k!==c&&inCar(k,w[0],w[1],.1))}),L=[side(1),side(-1)].sort((a,b)=>len(a)-len(b));R=free(L[0])||!free(L[1])?L[0]:L[1]}
  else if(p[0]<0&&p[0]>-X)R=[[-X-.15,cl(p[1],Zb,Zf)]];
  R.push(q.A);P.dr={...q,dir:1,t:0,ph:0,R,cb,px:P.x,pz:P.z,T0:T,no:0};this.eye(P.dr);return true},
 out(){const c=P.car;if(!c||c.dead||c.tb||IN||pick||P.dr)return false;const q=this.cfg(c);if(!q||!this.ok(q))return false;leave(true);const w=this.W(c,...q.A);Object.assign(P,{x:w[0],z:w[1]});P.y=P.fl=hgt(w[0],w[1],c.y+.5);P.h=c.h-PI/2;P.dr={...q,dir:-1,t:q.te,ph:1,px:P.x,pz:P.z,T0:T};this.eye(P.dr);this.CB.on=1;return true},
 /* put the walker beside a car that was just brought */
 put(c){const q=this.cfg(c);if(!q)return;const w=this.W(c,q.A[0]-1.1,q.A[1]-.35);if(spot(w[0],w[1],c.y+.3)===null)return;Object.assign(P,{x:w[0],z:w[1]});P.y=P.fl=hgt(w[0],w[1],c.y+.5);P.h=c.h-PI/2},
 stop(){const d=P.dr;if(!d)return;P.dr=null;d.c.do=0;this.CB.on=0;P.v=0},
 /* where the scene is seen from: beside the car, a little behind, wherever nothing stands between */
 eye(d){const c=d.c,k=(d.S.hl>3||d.F>1?1.32:1)*(W<H?1.22:1),y=c.y+lfh_(c),at=(x,h,z)=>{const w=this.W(c,x,z);return[w[0],y+h,w[1]]},zm=(d.zr+d.zf)/2,G=at(-d.xo-.12,1.02+max(0,d.F-.35)*.55,zm-.12);let b=null,bm_=-1;for(const[u,h,v]of[[-3.3,1.05,-2.5],[-3.0,1.25,-3.0],[-3.9,1.3,-1.2],[-2.4,1.5,-3.6],[-3.6,1.3,2.4],[-2.2,2.6,-2.6]]){const e=at(-d.xo+u*k,1.0+h*k,zm+v*k);e[1]=max(e[1],hgt(e[0],e[2],y+2)+.5);let m=see(...G,...e);if(CARS.some(o=>o!==c&&inCar(o,e[0],e[2],.3)))m*=.5;if(m>bm_+.04){bm_=m;b=e}if(m>.98)break}if(bm_<.97)b=b.map((v,i)=>G[i]+(v-G[i])*max(.45,bm_*.92));d.E_=b;d.G_=G},
 cam(dt){const B=this.CB,d=P.dr;if(B.c!==!!d){B.c=!!d;root.classList.toggle('dw',B.c);if(d)$('#kcard').hidden=true}if(d){B.e=d.E_;B.t=d.G_}const on_=d&&(d.dir<0||d.ph||d.near);B.k=cl((B.k||0)+(on_?dt/.7:-dt/.75),0,1);if(!B.k||!B.e||GAR.on||IN||pick||C.fix){if(!d)B.k=0;return}const u=sst(B.k);eye=eye.map((v,i)=>v+(B.e[i]-v)*u);C.t=C.t.map((v,i)=>v+(B.t[i]-v)*u);C.x=eye[0];C.z=eye[2]},
 step(dt){const d=P.dr,c=d.c;if(IN||c.tb||c.dead||!CARS.includes(c)||hypot(P.x-d.px,P.z-d.pz)>.4||P.sail||tower){this.stop();return}c.v=0;
  if(!d.ph){/* on foot to the handle */const g=this.W(c,...d.R[0]),last=d.R.length<2,u=g[0]-P.x,v=g[1]-P.z,l=hypot(u,v);let rest=l;for(let i=1;i<d.R.length;i++)rest+=hypot(d.R[i][0]-d.R[i-1][0],d.R[i][1]-d.R[i-1][1]);d.near=rest<2.6;const top=rest>6?3.2:1.75,tv=last?min(top,.35+l*2.4):top;P.v+=cl(tv-P.v,-7*dt,5*dt);const m=min(l,P.v*dt);if(l>.001){P.x+=u/l*m;P.z+=v/l*m}
   if(l<(last?.03:.35)&&!last)d.R.shift();else if(last&&l<.03){P.v=0;d.ar=(d.ar||0)+dt}const th=last&&l<.42?c.h-PI/2:atan2(u,-v),e=wrap(th-P.h);P.h+=cl(e,-9*dt,9*dt)*min(1,abs(e)*3+.25);if(abs(wrap(th-P.h))<.02)P.h=th;
   const M_=D.pm[P.who];P.ph+=m/mix(M_.ws*cl(.62+P.v*.22,.70,1),M_.rs,cl((P.v-1.95)/1.5,0,1));P.wh=(P.wh||0);const f=spot(P.x,P.z,P.y);P.fl=f!==null?f:hgt(P.x,P.z,P.y);P.y+=(P.fl-P.y)*(1-Math.exp(-dt*14));d.px=P.x;d.pz=P.z;
   if(last&&l<.03&&(abs(wrap(c.h-PI/2-P.h))<.03||d.ar>.6)||T-d.T0>14){const w=this.W(c,...d.A);P.x=d.px=w[0];P.z=d.pz=w[1];P.v=0;d.ph=1;d.t=0}return}
  P.v=0;const o=d.t;d.t+=dt*d.dir*(d.dir>0?1.06:1.12);const hit=t=>d.dir>0?o<t&&d.t>=t:o>t&&d.t<=t;if(d.E){const a=d.am*(sst(cl((d.t-d.t1)/(d.t2-d.t1),0,1))-sst(cl((d.t-d.t6-.12)/(d.t7-d.t6-.12),0,1)));c.do=max(0,a);if(hit(d.dir>0?d.t1:d.t7-.06))sfx('door',.55,{i:1,r:1.12});if(hit(d.dir>0?d.t7-.03:d.t1+.05)){sfx('door',.7,{i:1,r:.92});sfx('bump',.12,{i:1})}}
  else if(hit((d.t3+d.t4)/2))sfx('step',.35,{i:1});
  if(d.dir>0&&d.t>=d.te){c.do=0;P.dr=null;seat_(c);if(d.cb)d.cb()}else if(d.dir<0&&d.t<=0){c.do=0;P.dr=null;this.CB.on=0;P.h=c.h-PI/2;P.ph=0}},
 /* the body at the hour d.t */
 pose(){const d=P.dr,{J,Z,A,B,f,hip,ZX,n,xo,gy}=d,t=d.t,e=(a,b)=>sst(cl((t-a)/max(b-a,.001),0,1)),I=this.fr(d.who,'idle',floor((((T/4.2)%1)+1)%1*12));
  const ws=e(d.tc+.16,d.t5),s=1+(f-1)*ws,th=PI/2+(.62-PI/2)*e(d.t2-.08,d.t3)-.62*e(d.tc+.05,d.t5-.05),Y=QT.a(0,1,0,th),yq=(x,z,y)=>{const v=QT.v(Y,[x,0,z]);return[v[0],y,v[2]]};
  /* where the hips go: over to the opening, up the steps, in and down on the seat */
  const ux=e(d.t2-.05,d.t3),bx=A[0]+(B[0]-A[0])*ux,bz=A[1]+(B[1]-A[1])*ux,gA=gy(...A),gB=d.g,sh=i=>gB+(d.F-gB)*i/(n+1);let Y0=(gA+(gB-gA)*ux)+d.hy-.030*sin(PI*e(d.t2-.05,d.t3))**2,X0=bx;for(let i=1;i<=n;i++){const a=d.t3+(d.tc-d.t3)*(i-1)/n,b=d.t3+(d.tc-d.t3)*i/n;Y0+=(sh(i)-sh(i-1))*e(a+(b-a)*.35,b+.05)}X0+=n?.17*e(d.t3,d.tc):0;
  const ui=e(d.tc+.14,d.t5),uy=e(d.tc+.22,d.t5+.04),H=[X0+(hip[0]-X0)*ui,Y0+(hip[1]-Y0)*uy+(n?0:.02)*sin(PI*uy),bz+(hip[2]-bz)*ui];
  const wl=e(d.tc,d.t4),q=[];for(let b=0;b<43;b++){const w=b===0?ws:b<3?ws:ws;q[b]=QT.l(QT.m(Y,I.q[b]),Z.q[b],w)}
  /* bent forward: under the roof, to the handle, and out after the leaf to pull it shut */
  const cz_=d.E?e(d.t5-.05,d.t6+.10)*(1-e(d.t7-.22,d.te-.02)):0,rx=QT.v(Y,[1,0,0]);let le=.10*(d.E?e(0,d.t1)*(1-e(d.t1+.2,d.t2)):0)+.30*cz_;const fwd=a=>QT.a(rx[0],rx[1],rx[2],a);
  if(d.yt<9){const up=QT.v(q[0],v3.s(J[1],J[0])),hv=v3.a(v3.s(J[2],J[1]),[0,.27,.02]),base=H[1]/s+up[1],hw_=QT.v(q[1],hv),lim=(d.yt-.05)/s-base,hx=(H[0]/s+up[0]+hw_[0])*s,k=cl((hx+xo+.62)/.30,0,1);if(k>0&&hw_[1]>lim){let a=0;while(a<1.25&&QT.v(fwd(a),hw_)[1]>lim)a+=.04;le=max(le,a*k*(t>=d.te-.25?1-e(d.te-.25,d.te):1))}}
  if(n)le=max(le,.22*e(d.t3,d.t3+.3)*(1-e(d.t4,d.t5)));const ql=QT.m(QT.a(0,0,1,.30*cz_),fwd(le));if(le>.001||cz_>.001){for(const b of this.sub(1))q[b]=QT.m(ql,q[b]);const hb=QT.m(QT.a(0,0,1,-.20*cz_),fwd(-le*.55));q[2]=QT.m(hb,q[2])}
  /* he looks at what he does */{const k=.45*(e(0,d.t1)*(1-e(d.t2,d.t3)))+(d.E?.55*cz_:0),a=d.E&&t<d.t3?-.5:.0;if(k>.01)q[2]=QT.m(QT.a(0,1,0,(t<d.t3?a:-.75)*k),q[2])}
  let p=v3.k(H,1/s),X=this.fk(q,p,J);const U=v=>v3.k(v,1/s),tw=(b,dq)=>{for(const i of this.sub(b))q[i]=QT.m(dq,q[i])};
  const reach=(a,b,c_,to,hint)=>{/* two bones, the joint between bends to the hint */const o=X[a],l1=hypot(...v3.s(J[b],J[a])),l2=hypot(...v3.s(J[c_],J[b]));let v=v3.s(to,o),L=hypot(...v)||1e-6;const m=min(L,(l1+l2)*.997);v=v3.k(v,1/L);let g=v3.s(hint,v3.k(v,v3.d(hint,v)));const gl_=hypot(...g)||1;g=v3.k(g,1/gl_);const x=(l1*l1-l2*l2+m*m)/(2*m),h=sqrt(max(0,l1*l1-x*x)),kn=v3.a(o,v3.a(v3.k(v,x),v3.k(g,h))),en=v3.a(o,v3.k(v,m));tw(a,QT.to(v3.s(X[b],o),v3.s(kn,o)));X=this.fk(q,p,J);tw(b,QT.to(v3.s(X[c_],X[b]),v3.s(en,X[b])));X=this.fk(q,p,J)};
  /* the feet: each stands until it is lifted */const ah=.095,foot=(S_,a,b,c_)=>{const sg=S_==='L'?1:-1,st=(x,z,y,o)=>{const v=QT.v(QT.a(0,1,0,o),[sg*.115,0,sg*.02]);return[x+v[0],y+ah,z+v[2]]},F_=[];/* [from, to, when] */let cur=st(A[0],A[1],gA,PI/2);const go=(to,a_,b_,up)=>{const u=e(a_,b_);if(u>0){const pk=max(cur[1],to[1])+up,y=cur[1]+(to[1]-cur[1])*u+(u<1?4*u*(1-u)*max(0,pk-(cur[1]+to[1])/2):0),r=v3.m(cur,to,u);cur=[r[0],y,r[2]]}};
   const m=(d.t2+d.t3)/2;go(st(B[0],B[1],gB,.62),S_==='R'?d.t2-.10:m-.04,S_==='R'?m+.02:d.t3+.04,.05);for(let i=1;i<=n;i++){const a_=d.t3+(d.tc-d.t3)*(i-1)/n,b_=d.t3+(d.tc-d.t3)*i/n,h=(b_-a_)*.5;go(st(-xo-.05,B[1],sh(i),.45),S_==='L'?a_:a_+h,S_==='L'?a_+h:b_+.02,.05)}
   const z=ZX[c_],sill=d.F+.10,a0=S_==='L'?d.tc-.02:d.t5-.20,b0=S_==='L'?d.t4+.06:d.t6;go(z,a0,b0,max(.05,sill-max(cur[1],z[1])+.06));const u=e(a0,b0),kn=v3.s(X[b],v3.k(v3.a(X[a],X[c_]),.5)),fw=QT.v(Y,[sg*.12,.25,1]),hint=v3.a(v3.k(kn,1/(hypot(...kn)||1)*(.15+.85*e(d.t5,d.te))),v3.k(fw,1-e(d.t5,d.te)));const Q_=QT.l(QT.m(Y,I.q[c_]),Z.q[c_],u);reach(a,b,c_,U(cur),hint);q[c_]=Q_};
  foot('L',7,8,9);foot('R',10,11,12);X=this.fk(q,p,J);
  /* the right hand: the handle outside, the frame while getting in, the grip inside */
  if(d.E){const E=d.E,a=d.c.do||0,[hx,hy,hz]=E.hd,Hh=min(hy,1.62),o1=this.pt(E,a,[hx-.085,Hh-.02,hz-.07]),w1=e(.03,d.t1)*(1-e(d.t1+(d.t2-d.t1)*.72,d.t2+.10)),gyh=min(hy,hip[1]+.42),o2=this.pt(E,a,[-xo+.20,gyh,E.h[1]-d.w*.42]),w2=cz_,w=max(w1,w2),el=QT.v(Y,[-.6,-1,-.35]);
   if(w>.002){const to=U(w1>=w2?o1:o2),h=X[28];reach(5,6,28,v3.m(h,to,w),el)}
   /* a hand on the frame when it is a climb */if(n){const g=e(d.t3-.14,d.t3+.30)*(1-e(d.t4,d.t5+.1));if(g>.002)reach(5,6,28,v3.m(X[28],U([-xo-.02,max(d.F+.75,gB+1.25),d.zf-.10]),g),el)}}
  const o=new Float32Array(516);for(let b=0;b<43;b++){const[x,y,z,w]=q[b],k=b*12,R=[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],j=J[b];for(let i=0;i<3;i++){o[k+i*4]=R[i*3];o[k+i*4+1]=R[i*3+1];o[k+i*4+2]=R[i*3+2];o[k+i*4+3]=X[b][i]-R[i*3]*j[0]-R[i*3+1]*j[1]-R[i*3+2]*j[2]}}
  d.s=s;d.X=X;use(TX.pal,gl.getParameter?palT():0);gl.texSubImage2D(gl.TEXTURE_2D,0,0,D.rows,129,1,gl.RGBA,F,o)},
 /* the body is drawn in the space of the car */
 row(w){const d=P.dr,M=d.c.M;if(!M)return;for(let r=0;r<3;r++){for(let i=0;i<3;i++)sf[w+r*4+i]=M[r*4+i]*(d.s||1);sf[w+r*4+3]=M[r*4+3]}}};

/* ================= a friend gets in or out: he walks to his own door, opens it, sits down and pulls it shut. Every phone reckons the same scene from the seat, the side and the hour ================= */
Object.assign(DOR,{
 /* left and right changed over: for the doors on the other side */MB:(()=>{const m=[...Array(43).keys()],sw=(a,b,n)=>{for(let i=0;i<n;i++){m[a+i]=b+i;m[b+i]=a+i}};sw(3,5,2);sw(7,10,3);sw(13,28,15);return m})(),
 mir(q,X){return[q.map((_,b)=>{const[x,y,z,w]=q[this.MB[b]];return[x,-y,-z,w]}),X&&X.map((_,b)=>{const p=X[this.MB[b]];return[-p[0],p[1],p[2]]})]},
 /* where to climb up when there is no door: outer side, from z to z, how high the foot goes over the edge */
 ROP:{jeep:[.86,-1.28,-.62,1.0],wjeep:[.80,-1.25,-.60,.98],pickup:[.94,-1.85,-1.08,1.42],army6:[1.10,-1.05,-.15,1.55],erick:[.70,-1.40,-.62,0],nosimon:[.80,-1.50,-.72,0],jhor:[.12,-.76,-.36,0],ghurni:[.12,-.76,-.36,0],raja:[.12,-.78,-.38,0]},
 BUS:/^(bdbus|inbus|baluka|jonaki|megh|probal)$/,
 rcfg(c,s,who,mir){const k=c.k||'jeep',S=vsp(c),J=RIG.J[who],E0=D.dr&&D.dr[k];if(!J||!S.mb&&!E0&&!this.ROP[k])return null;const sq=NET.seat(c,s),bus=this.BUS.test(k);let Z=S.mb?BKR.mk(who,S,9,1):NET.sit(-1,who),t=sq.t,f=sq.f;const I=this.fr(who,'idle',0);
  if(bus){/* up the steps; the seats are farther in */const z=E0.p.map(p=>p[0]);Z={q:I.q,p:I.p};f=1;t=[.46,.98,(min(...z)+max(...z))/2-.12]}
  let q=Z.q,p=Z.p,T_=t;const hx=p[0]*f+t[0],hz=p[2]*f+t[2],t0=(S.t||[0,0,0])[2],back=t[2]-t0<-.4;const L=E0&&E0.D||[];let dd=null;if(bus||!back)mir=1;else if(mir===undefined||!S.mb)mir=hx>.02?1:0;if(!S.mb)dd=L.find(q=>q.n===(bus||!back?'f':mir?'l':'r'))||null;
  const O=dd?null:this.ROP[k];if(!dd&&!O)return null;if(mir){[q]=this.mir(q);p=[-p[0],p[1],p[2]];T_=[-t[0],t[1],t[2]]}
  return this.cfg(c,{Z:{q,p},f,t:T_,E:dd,O,who,mir:mir?1:0,s,rd:1,bus,sill:O&&O[3]})},
 ang(d,t){return d.E?max(0,d.am*(sst(cl((t-d.t1)/(d.t2-d.t1),0,1))-sst(cl((t-d.t6-.12)/(d.t7-d.t6-.12),0,1)))):0},
 /* he is close to the car: which way round to his door */
 ride(r,s){const c=r.c;if(!c||P.dr||IN||P.sail||tower||pick||P.car||c.tb||c.dead||abs(r.v)>1||hypot(c.x-P.x,c.z-P.z)>15||abs(c.y-P.y)>3)return false;const p=this.L(c,P.x,P.z),q=this.rcfg(c,s,P.who,p[0]>0?1:0);if(!q||!this.ok(q))return false;q.r=r;return this.begin(c,()=>NET.board(r,s,1),q)},
 rout(){const g=P.ride,r=g&&NET.R.get(g.id),c=P.car;if(!r||!c||c.tb||c.dead||IN||pick||P.dr)return false;let q=this.rcfg(c,g.s,P.who,1);if(q&&!this.ok(q)&&vsp(c).mb)q=this.rcfg(c,g.s,P.who,0);if(!q||!this.ok(q))return false;q.r=r;leave(true);return this.out_(q)},
 /* the friends who are getting in or out just now */
 far(r,dt){const e=r.e;if(r.m!==2||!e||e.length<4){r.sd=null;return}const c=NET.carOf(e[0]);if(!c){r.sd=null;return}let d=r.sd;if(!d||d.c!==c||d.sq!==(e[1]|0)||d.dir!==e[3]||d.mir!==(e[4]|0)||d.who!==r.who){d=this.rcfg(c,e[1]|0,r.who,e[4]|0);if(!d){r.sd=null;return}d.dir=e[3]>0?1:-1;d.t=+e[2]||0;d.r0=e;r.sd=d}else{d.t=cl(d.t+dt*d.dir*(d.dir>0?1.06:1.12),0,d.te);if(d.r0!==e){d.r0=e;const u=(+e[2]||0)-d.t;d.t+=abs(u)>.6?u:u*.15}}},
 leaf(d){if(!d||!d.E||!d.rd)return;const c=d.c,a=this.ang(d,d.t),l=c.dl||(c.dl={});d.a=a;l[d.E.n]=max(l[d.E.n]||0,a)},
 /* once a frame, before anything is drawn */
 all(dt){for(const c of this.LV||[])c.dl=null;this.LV=[];const see=d=>{if(d&&d.E&&d.rd){if(!this.LV.includes(d.c))this.LV.push(d.c);this.leaf(d)}};if(P.dr&&P.dr.rd&&P.dr.ph)see(P.dr);if(NET.on)for(const r of NET.R.values()){const o=r.sd;this.far(r,dt);const d=r.sd;if(d){see(d);/* doors are heard */const k=d.E&&(d.a>.03?1:0);if(d.E&&o===d&&d.k_!==undefined&&d.k_!==k){const c=d.c;sfx('door',.5,{x:c.x,z:c.z,n:14,r:k?1.12:.92})}d.k_=k}}},
 /* the driver waits till everybody sits */
 hold(){if(!NET.on||!P.car||P.ride)return false;for(const r of NET.R.values())if(r.sd&&!r.gone&&r.sd.c===P.car&&r.e[0]===NET.me){const q=performance.now();r.h0??=q;if(q-r.h0<9000)return true}else r.h0=undefined;return false}
});
/* one after the other through the same door */
DOR.same=d=>{if(!d.rd||!d.E)return false;for(const r of NET.R.values())if(r.sd&&!r.gone&&r.sd.c===d.c&&r.sd.E&&r.sd.E.n===d.E.n&&r.sd.t<r.sd.te-.05&&r.sd.t>.05)return true;return false};

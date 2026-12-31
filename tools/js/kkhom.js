/* ================= his own car, sent home: it drives off by itself and stands in the garage. Asked for by the button, by a tap on the car or on its label, up to three hundred metres off ================= */
const HOM={A:null,V:null,R:300,bT:0,bk:'',
 /* the car this is about: the one on its way, or the one that waits for him */
 car(){if(this.A)return this.A.c;const c=PRK.mine();return c&&!c.rs&&!c.dead&&!c.tb&&!c.rsq&&!c.fire&&!c.stl&&!c.bor?c:null},
 foot(){return ready&&!pick&&!P.car&&!P.dr&&!P.sail&&!IN&&!tower&&!GAR.on&&!P.ride&&!P.bed&&zone(P.x,P.z)==='main'},
 far(c){return hypot(c.x-P.x,c.z-P.z)},
 can(){const c=this.foot()?this.car():null;return c&&this.far(c)<=this.R?c:null},
 name(c){return VS[c.k||'jeep'].n},
 cut(Q,m){let d=0;for(let i=1;i<Q.length;i++){const a=Q[i-1],b=Q[i],l=hypot(b[0]-a[0],b[1]-a[1]);if(d+l>=m){const t=(m-d)/(l||1);return[[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t],...Q.slice(i)]}d+=l}return Q.slice(-1)},
 send(){const c=this.can();if(!c||this.A)return;if(WRK.no())return;if(M&&M.on)return say('মিশনের মাঝে গাড়ি পাঠানো যাবে না');if(NET.race&&NET.race.me>=0)return say('রেসের মাঝে গাড়ি পাঠানো যাবে না');if(c.fg||c.pk||FUEL.tk)return say('আগে তেল নেওয়া শেষ হোক');
  const o=onNet(c.x,c.z),g=onNet(GAR.AT.x,GAR.AT.z),n=hypot(c.x-GAR.X,c.z-GAR.Z)<34;let Q=null;if(!n){if(!o||!g||o.d>110)return say('গাড়ির কাছে কোনো রাস্তা নেই');const w=ways(o).to(g);if(w.d>1e8)return say('এখান থেকে গ্যারেজে যাওয়ার রাস্তা নেই');Q=w.line()}
  ac();Object.assign(c,{rs:1,gh:1,v:0,st:0,fl:max(c.fl??1,.05),wt:0,ig:0,mn:null,kt:null,o:0,o0:0,ot:0,ov:0,s:0,R:null,Rk:{},rk:false,wk:0,w_:0,do:0,bl:T+1});this.A={c,g:n?null:this.plan(c,Q,o),n,s:0,t:0,b:0,k:c.lk,s0:0};c.lk=0;this.V=null;if(nav&&nav.k==='dlc')nav=null;NET.vsT=0;sfx(hornOf(c.k),.45,{x:c.x,z:c.z,n:16,r:hornR(c.k)});vib(15);say(this.name(c)+' একা গ্যারেজে যাচ্ছে');msgT=T+4;this.bT=0},
 /* how it gets from where it stands on to the road */
 *plan(c,Q,o){const S=vsp(c),f=[sin(c.h),-cos(c.h)],X=GAR.X,Z=GAR.Z,/* a small one drives into its bay, a big one to its place in the yard */G=[[GAR.AT.x,GAR.AT.z],...(S.hl<3?[[X-1,Z-2],[X,Z-9],[X,Z-18.4]]:[[X+6,Z],[X+15,Z-2]])];let R,s0=0,turn=0;const a=this.cut(Q,6)[0],dx=a[0]-Q[0][0],dz=a[1]-Q[0][1],l=hypot(dx,dz)||1,al=(f[0]*dx+f[1]*dz)/l;
  if(o.d>7.5){const it=RSC.seek(c.k||'jeep',c.x,c.z,c.h,o.x,o.z,3);let r;for(;;){r=it.next();if(r.done)break;yield}const W=r.value.P.length>1?r.value.P:[[c.x,c.z]],Z=[...W,...this.cut(Q,W.length>1?9:5),...G];for(let i=1;i<W.length;i++)s0+=hypot(W[i][0]-W[i-1][0],W[i][1]-W[i-1][1]);R=lineOf(Z)}
  else if(al>.35){R=lineOf([[c.x,c.z],[c.x+f[0]*4,c.z+f[1]*4],...this.cut(Q,16),...G]);s0=5}
  else{R=lineOf([...Q,...G]);turn=1}
  return{R,s0,turn}},
 lane(c){const r=REAL()?HLS.road(c.x,c.z,c.y):null,w=r&&r.w>=0&&HLS.WAYS[r.w];return w?cl(w.w-vsp(c).hw-(w.w>4.5?.35:.1),.2,w.w>4.5?3.4:1.75):1.75},
 go(d,v){const c=d.c;c.R=v.R;d.L=v.R[v.R.length-1].s;d.s0=v.s0;d.s=1;d.t=0;if(v.turn){const s=RSC.pr(c.R,c.x,c.z),q=RSC.at(c.R,s),l=hypot(q.dx,q.dz)||1;c.s=s;c.o=c.o0=c.ot=((c.x-q.x)*q.dz-(c.z-q.z)*q.dx)/l}},
 step(dt){const d=this.A;if(this.V){if(PRK.mine())this.V=null;else if((this.V.t-=dt)<=0){say(this.V.n+' গ্যারেজে পৌঁছে গেছে');msgT=T+4;this.V=null}}
  if(!d)return;const c=d.c;if(!CARS.includes(c)||!c.own){this.A=null;c.gh=0;return}if(c.dead||c.tb||P.car===c)return this.free(c);d.t+=dt;
  if(d.s===0){if(d.n)return d.t>.8?this.in_(c):0;for(const t=performance.now();performance.now()-t<4;){c.hk=1;const r=d.g.next();c.hk=0;if(r.done)return this.go(d,r.value)}return}
  if(d.s===2){c.v=0;if(d.t>7||d.t>1.2&&!inP(PLN,c.x,c.y+1,c.z,3))this.drop(c);return}
  const L=d.e??d.L;c.o0=c.s<d.s0||c.s>d.L-46?0:this.lane(c);RSC.go(c,dt,L,d.t<4?7:d.L-c.s<30?4.5:17,0);c.do=0;const f=this.far(c);
  if(d.e!==undefined){if(c.v<.25)this.free(c);return}
  if(c.v<.3&&!c.mn&&!c.kt)d.b+=dt;else if(c.v>2)d.b=0;if(d.b>3&&c.s>2)c.ig=1;if(c.ig&&c.v>4&&(d.g_=(d.g_||0)+dt)>4){c.ig=0;d.g_=0}
  if(d.L-c.s<.6)return this.in_(c);
  const see=inP(PLN,c.x,c.y+1.5,c.z,5),fr=NET.on&&[...NET.R.values()].some(r=>r.on&&!r.gone&&r.tw===TOWN&&hypot(r.x-c.x,r.z-c.z)<260);if((f>330||f>130&&!see||d.b>20&&!see)&&(!fr||f>900||d.b>20))this.out(c,d.L-c.s)},
 drop(c){const i=CARS.indexOf(c);if(i>=0)CARS.splice(i,1);c.gh=0;c.own=0;this.A=null;D.dirty=true;NET.vsT=0;try{localStorage.setItem('kkFl','1')}catch(e){}},
 /* before one's eyes into the shed; or out of sight, and there a while later */
 in_(c){sfx('door',.6,{x:c.x,z:c.z});const d=this.A;if(d.s===1){d.s=2;d.t=0;c.v=0}else this.drop(c);say(this.name(c)+' গ্যারেজে ঢুকেছে');msgT=T+4},
 out(c,m){this.V={n:this.name(c),t:cl(m/14,3,150)};this.drop(c)},
 /* he wants it to wait after all */
 halt(){const d=this.A;if(!d||d.s===2)return;if(d.s===0)return this.free(d.c);const c=d.c;if(c.mn||c.kt)return this.free(c);d.e=min(d.L,c.s+c.v*c.v/5.6+.6);say('গাড়ি থামছে');msgT=T+3;this.bT=0},
 free(c){const k=this.A&&this.A.k;Object.assign(c,{rs:0,gh:0,hk:0,lk:k?1:0,v:0,mn:null,kt:null,R:null,ig:0,wt:0});this.A=null;NET.vsT=0;this.bT=0},
 /* ---- the button, and what a tap on the car asks ---- */
 ask_(){const c=this.car();if(!c||!this.foot())return false;const f=this.far(c),A=this.A;if(A&&A.c===c){if(f>this.R||A.s===2)return false;ask(this.name(c),'গাড়িটা একা গ্যারেজে যাচ্ছে।',[{t:'গাড়ি থামান',c:'y',f:()=>this.halt()},{t:'যেতে দিন',c:'x'}]);return true}
  const ok=f<=this.R;ask(this.name(c),'গাড়ি আছে '+PRK.far(f)+' দূরে।'+(ok?'':' ৩০০ মিটারের মধ্যে এলে গ্যারেজে পাঠানো যাবে।'),[{t:'গ্যারেজে পাঠান',s:'গাড়ি একা চালিয়ে চলে যাবে',c:'y',d:!ok,f:()=>this.send()},{t:'গাড়ির কাছে পথ দেখান',f:()=>{say(PRK.show());msgT=T+5}},{t:'থাক',c:'x'}]);return true},
 /* is the finger on the car? a ray against its box, wider the farther it stands */
 hit(p){const c=this.car();if(!c||!this.foot()||!VP)return false;const f=this.far(c);if(f>this.R)return false;const I_=inv(VP),u=p[0]/W*2-1,v=1-p[1]/H*2,k=[0,1,2,3].map(i=>I_[i]*u+I_[4+i]*v+I_[8+i]+I_[12+i]),d=[0,1,2].map(i=>k[i]/k[3]-eye[i]),S=vsp(c),s=sin(c.h),q=cos(c.h),g=.15+f*.035,x=eye[0]-c.x,z=eye[2]-c.z,O=[x*q+z*s,eye[1]-c.y-S.hh,x*s-z*q],E=[d[0]*q+d[2]*s,d[1],d[0]*s-d[2]*q],B=[S.hw+g,S.hh+g,S.hl+g];let a=0,b=1e9;for(let i=0;i<3;i++){if(abs(E[i])<1e-9){if(abs(O[i])>B[i])return false;continue}let m=(-B[i]-O[i])/E[i],n=(B[i]-O[i])/E[i];if(m>n)[m,n]=[n,m];a=max(a,m);b=min(b,n)}return a<=b},
 tap(p){return this.hit(p)&&this.ask_()},
 ui(){if(T<this.bT)return;this.bT=T+.2;let e=$('#khm');if(!e){const s=document.createElement('style');s.textContent=`#khm{position:absolute;z-index:2;right:calc(12px + var(--r));bottom:calc(132px + var(--b));height:40px;padding:0 14px 0 10px;display:flex;align-items:center;gap:7px;border:0;border-radius:20px;background:#0b1a16d0;color:#fbf3e0;box-shadow:inset 0 0 0 1.5px #ffb638;font:inherit;font-size:15px;font-weight:700;white-space:nowrap}#khm svg{width:22px;height:22px;color:#ffb638}#khm.on{background:#ffb638;color:#14211c}#khm.on svg{color:#14211c}#khm[hidden],#kk:is(.pk,.hd,.ga,.cln,.fo,.in,.dr,.dw,.rd) #khm{display:none!important}#kcl{pointer-events:auto!important;cursor:pointer}`;document.head.append(s);e=document.createElement('button');e.id='khm';e.hidden=true;e.innerHTML=I('<path d="M3 11l9-6 9 6v9H3zM7 20v-6h10v6M7 17h10"/>')+'<span></span>';$('#kact').after(e);e.onclick=()=>{if(this.A)this.halt();else this.send()};$('#kcl').onclick=()=>this.ask_()}
  const c=busy()?null:this.can(),k=c?this.A?this.A.e!==undefined||this.A.s===2?'':'s':'g':'';if(k===this.bk)return;this.bk=k;e.hidden=!k;if(k){e.classList.toggle('on',k==='s');e.lastElementChild.textContent=k==='s'?'গাড়ি থামান':'গ্যারেজে পাঠান'}}};

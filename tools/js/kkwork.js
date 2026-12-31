/* ================= work: small, middling and big jobs, taken from the telephone. The vehicle for the job is lent; whoever has a fitting one of his own earns a fifth more ================= */
const WRK={j:null,O:null,c:null,x:null,th:null,NP:[],M:null,n:0,ct:{},dy:null,sv:0,
 T:{car:{n:'গাড়ি পৌঁছে দেওয়া',g:0,V:['hatch','sport','muscle','ecar','lux','king','offr','pickup'],lo:1500,hi:5000,r:16,f:20,s:11},
  par:{n:'বাইকে পার্সেল',g:0,V:['jhor','raja','ghurni'],lo:300,hi:1300,r:14,f:52,s:9.5},
  fare:{n:'যাত্রীর ভাড়া',g:0,V:['erick','cng'],lo:900,hi:3200,r:13,f:18,s:7.5},
  fish:{n:'মাছের ট্রাক',g:0,V:['truck','olorry','truckc'],lo:2000,hi:9000,r:20,f:35,s:9.5},
  bus:{n:'বাসের ট্রিপ',g:1,V:['bdbus','inbus','jonaki','baluka','probal','megh'],lo:700,hi:2600,r:16,f:60,s:9},
  tow:{n:'নষ্ট গাড়ি টানা',g:1,V:['tow'],lo:600,hi:3000,r:20,f:55,s:9},
  trac:{n:'ধানের ট্রলি',g:1,V:['trolley'],lo:700,hi:3200,r:28,f:40,s:6.5},
  amb:{n:'অ্যাম্বুলেন্স',g:2,V:['ambu'],lo:700,hi:3000,r:30,f:110,s:12},
  fire:{n:'আগুন নেভানো',g:2,V:['fire'],lo:900,hi:3500,r:30,f:150,s:11},
  chase:{n:'চোরাই গাড়ি উদ্ধার',g:2,V:['police'],lo:5000,hi:12000,r:0,f:280,s:0}},
 NEED_:[0,2,5],GN:['ছোট কাজ','মাঝারি কাজ','বড় কাজ'],
 load(){try{const q=JSON.parse(localStorage.getItem('kkWork')||'{}');this.n=q.n|0;this.ct=q.ct||{};this.dy=q.dy||null}catch(e){}},
 keep(){try{localStorage.setItem('kkWork',JSON.stringify({n:this.n,ct:this.ct,dy:this.dy}))}catch(e){}},
 open_(t){return this.n>=this.NEED_[this.T[t].g]},
 /* three of today, the same for everybody */
 day(){const D_=new Date(),d=D_.getFullYear()*1e4+(D_.getMonth()+1)*100+D_.getDate();if(!this.dy||this.dy.d!==d){let q=d%2147483647;const r=()=>(q=q*16807%2147483647)/2147483647;r();r();const A=['car','par','fare','fish'],B=['bus','tow','trac'],a=A.splice(r()*4|0,1)[0],b=A.splice(r()*3|0,1)[0];this.dy={d,L:[a,b,B[r()*3|0]],ok:[]}}return this.dy},
 mul(){const j=OFF.d&&OFF.d.j;return j&&j.x>0&&(!j.u||j.u>OFF.now())?j.x:1},
 /* ---- where work can be: places with a road beside them ---- */
 PL(){if(this.pk===TOWN&&this.pl)return this.pl;this.pk=TOWN;return this.pl=D.pl.filter(p=>!/^(bijoy|fatra|shop|g_|x_)/.test(p.k)&&zone(p.x,p.z)==='main').map(p=>{const o=onNet(p.x,p.z);return o&&o.d<110?{n:p.n,x:o.x,z:o.z,o}:null}).filter(Boolean)},
 /* metres by road */
 far(a,b){if(REAL()){if(!a.w||a.wk!==TOWN){a.w=ways(onNet(a.x,a.z));a.wk=TOWN}const L=a.w.to(b.o||onNet(b.x,b.z)).line();let l=0;for(let i=1;i<L.length;i++)l+=hypot(L[i][0]-L[i-1][0],L[i][1]-L[i-1][1]);return l||hypot(a.x-b.x,a.z-b.z)}/* the old map: near enough, and at once */return hypot(a.x-b.x,a.z-b.z)*1.28+60},
 pick(a,lo,hi,re,no,wd){const L=this.PL().map(p=>[hypot(p.x-a.x,p.z-a.z),p]).filter(([d,p])=>d>lo*.55&&d<hi&&(!re||re.test(p.n))&&!(no||[]).some(q=>hypot(q.x-p.x,q.z-p.z)<250));for(let i=0;i<6&&L.length;i++){const p=L.splice(random()*L.length|0,1)[0][1],l=this.far(a,p);if(l>lo*.7&&l<hi*1.5)return{...p,l}}/* out in the country the next place is farther */return re||wd?null:this.pick(a,lo,hi*2.2,re,no,1)},
 near(a,re,hi){const L=this.PL().filter(p=>re.test(p.n)).map(p=>[hypot(p.x-a.x,p.z-a.z),p]).filter(q=>q[0]>60&&q[0]<hi).sort((a,b)=>a[0]-b[0]);return L.length?{...L[0][1],l:this.far(a,L[0][1])}:null},
 mk(t){const Q=this.T[t],me={x:P.x,z:P.z},S=[],o={t,k:Q.V[random()*Q.V.length|0],S};let a,b;const V={x:P.x,z:P.z};
  if(t==='car'){if(!(b=this.pick(me,Q.lo,Q.hi)))return null;S.push({...b,h:1,w:'গাড়ি বুঝিয়ে দিন'});o.s=b.n+' পর্যন্ত, দাগ লাগলে টাকা কাটা'}
  else if(t==='par'){o.k=random()<.6?'jhor':'raja';let c=me;for(let i=0;i<4;i++){const p=this.pick(c,Q.lo,Q.hi,null,[me,...S]);if(!p)break;S.push({...p,h:.7,w:'পার্সেল দেওয়া হচ্ছে',u:1});c=p}if(S.length<2)return null;o.s=bn(S.length)+'টা বাড়িতে, সময়ের মধ্যে';o.tm=1}
  else if(t==='fare'){let c=me;for(let i=0;i<2;i++){a=this.pick(c,150,1100,null,[c]);b=a&&this.pick(a,Q.lo,Q.hi);if(!b)break;S.push({...a,h:1.4,w:'যাত্রী উঠছেন',u:1+(random()*2|0),on:'up',a:'যাত্রী'},{...b,h:1.2,w:'যাত্রী নামছেন',on:'dn'});c=b}if(!S.length)return null;o.s=S[0].n+' থেকে '+S[1].n+(S.length>2?', তারপর আরও একজন':'')}
  else if(t==='fish'){a=this.near(me,/মৎস্য|লঞ্চঘাট|ফেরিঘাট|ট্রলার ঘাট|জেটি|^মহিপুর$/,9000)||this.pick(me,300,3000);b=a&&(this.pick(a,Q.lo,Q.hi,/বাজার|মার্কেট|শহর|বাস স্ট্যান্ড|^কলাপাড়া$/)||this.pick(a,Q.lo,Q.hi));if(!b)return null;S.push({...a,h:4,w:'মাছ তোলা হচ্ছে',on:'go'},{...b,h:4,w:'মাছ নামানো হচ্ছে'});o.tm=2;o.s=a.n+' থেকে '+b.n+', দেরি হলে দাম কমবে'}
  else if(t==='bus'){let c=me,h=null;for(let i=0;i<5;i++){let p=null;for(let n=0;n<4&&!p;n++){const q=this.pick(c,Q.lo,Q.hi,null,[me,...S]);if(!q)break;const e=atan2(q.x-c.x,q.z-c.z);if(h===null||abs(wrap(e-h))<1.5||n===3){p=q;h=e}}if(!p)break;S.push({...p,h:3,w:i===4?'সব যাত্রী নামছেন':'যাত্রী উঠছেন, নামছেন',u:i<4?2:0,on:'bus'});c=p}if(S.length<3)return null;S[S.length-1].u=0;o.s=bn(S.length)+'টা স্টপেজে থামবেন, শেষ '+S[S.length-1].n}
  else if(t==='tow'){a=this.pick(me,Q.lo,Q.hi);b=a&&(this.near(a,/ইয়ার্ড|গ্যারেজ/,9000)||this.pick(a,500,4000));if(!b)return null;S.push({...a,h:3,w:'গাড়ি বাঁধা হচ্ছে',on:'hook',pr:'wr'},{...b,h:2,w:'গাড়ি নামানো হচ্ছে',on:'drop'});o.s=a.n+' থেকে '+b.n}
  else if(t==='trac'){a=this.pick(me,250,1600,/পাড়া|পুর|গ্রাম|বাড়িয়া|খালী|বালিয়া|তলা/)||this.pick(me,250,1600);b=a&&(this.near(a,/বাজার|মার্কেট|শহর/,3500)||this.pick(a,Q.lo,Q.hi));if(!b||b.l>6500)return null;S.push({...a,h:4,w:'ধান তোলা হচ্ছে'},{...b,h:4,w:'ধান নামানো হচ্ছে'});o.s=a.n+' থেকে '+b.n}
  else if(t==='amb'){a=this.pick(me,Q.lo,Q.hi);b=a&&this.near(a,/হাসপাতাল|স্বাস্থ্য/,12000);if(!b)return null;S.push({...a,h:3,w:'রোগী তোলা হচ্ছে',u:1,on:'up',a:'রোগী'},{...b,h:1.5,w:'রোগী নামানো হচ্ছে'});o.tm=1;o.s=a.n+' থেকে রোগী নিয়ে '+b.n}
  else if(t==='fire'){a=this.pick(me,Q.lo,Q.hi);if(!a)return null;S.push({...a,h:9,w:'পানি দেওয়া হচ্ছে',pr:'fi',on:'out'});o.tm=1;o.s='গাড়িতে আগুন লেগেছে, '+a.n}
  else if(t==='chase'){b=this.pick(me,Q.lo,Q.hi)||this.pick(me,2500,8000);if(!b)return null;o.b=b;o.s='চোর গাড়ি নিয়ে পালাচ্ছে, পিছু নিয়ে ধরুন'}
  o.l=0;let c=V;for(const q of S){o.l+=q.l||hypot(q.x-c.x,q.z-c.z);c=q}o.p=round(o.l/1000*Q.r+Q.f)*1000;if(t==='car')o.p=round(o.p*({sport:1.35,lux:1.3,king:1.3,muscle:1.2}[o.k]||1)/1000)*1000;o.p=min(o.p,Q.g===2?500000:Q.g?260000:Q===this.T.fish?220000:130000);o.p=max(o.p,20000);return o},
 /* one kind after another, so that the picture does not stand still */
 async offers(){const O=this.O;if(O&&O.w===TOWN&&T-O.t<600&&hypot(O.x-P.x,O.z-P.z)<500)return O.L;const L={},w=TOWN,n=()=>new Promise(r=>setTimeout(r,20));this.PL();await n();for(const t in this.T)if(this.open_(t)){try{L[t]=this.mk(t)}catch(e){console.log('work '+t+' '+e)}await n();if(TOWN!==w)return{}}this.O={w:TOWN,t:T,x:P.x,z:P.z,L};return L},
 /* ---- the list ---- */
 async list(){if(this.lk)return;if(P.ride)return say('আগে বন্ধুর গাড়ি থেকে নামুন');if(IN)return say('আগে বাইরে যান, তারপর কাজ নিন');if(P.sail)return say('আগে বোট থেকে নামুন');if(NET.race)return say('রেস শেষ হলে কাজ নিন');if(M)return say('আগে মিশনটা শেষ করুন বা ছেড়ে দিন');if(P.car&&abs(P.car.v)>2)return say('আগে গাড়ি থামান');
  if(this.j){const o=this.j;return ask(this.T[o.t].n,(o.s||'')+`<br>এখন: ${this.now_()}<br>পাবেন ${TK(this.sum())}`,[{t:'চালিয়ে যান',c:'y',f:()=>{navOff=false;this.way()}},{t:'কাজ ছেড়ে দিন',c:'x',f:()=>{this.stop();this.swap(1);say('কাজ ছেড়ে দিলেন')}}])}
  const D_=this.day(),x=this.mul(),B=[];let L;ac();this.lk=1;ask('কাজ','আশেপাশের কাজ খোঁজা হচ্ছে…',[]);try{await new Promise(r=>setTimeout(r,30));L=await this.offers()}finally{this.lk=0}if($('#kdl').hidden||this.j)return;const T_=Object.keys(this.T).filter(t=>this.open_(t)&&L[t]).sort((a,b)=>(D_.L.includes(b)&&!D_.ok.includes(b))-(D_.L.includes(a)&&!D_.ok.includes(a)));
  for(const t of T_){const o=L[t],d=D_.L.includes(t)&&!D_.ok.includes(t);B.push({t:(d?'★ ':'')+this.T[t].n+' <em>'+TW(o.p*x)+'</em>',s:o.s+(o.l?', '+bn((o.l/1000).toFixed(1))+' কিমি':''),f:()=>this.go(o)})}
  const nx=[1,2].find(g=>this.n<this.NEED_[g]);
  ask('কাজ',`${x>1?`<strong>আজ সব কাজে ${bn(x)} গুণ টাকা!</strong><br>`:''}শেষ করেছেন ${bn(this.n)}টা। ${D_.ok.length>2?'আজকের তিনটা বিশেষ কাজ শেষ!':`আজকের ★ কাজ ${bn(D_.ok.length)}/৩, তিনটা করলে ৳১ লাখ বোনাস।`}${nx?`<br>আর ${bn(this.NEED_[nx]-this.n)}টা করলে ${this.GN[nx]} খুলবে: ${Object.values(this.T).filter(q=>q.g===nx).map(q=>q.n).join(', ')}`:''}`,[...B,{t:'থাক',c:'x',f:()=>{if(this.c)this.swap(1)}}]);$('#kdl').classList.add('wk')},
 /* a free place in his lane near here */
 spot(k,x,z,h){const c={...GAR.spec(k,0,0),x,z,y:hgt(x,z),h:h||0,v:0},o=onNet(x,z);return FIX.place(c,o,h||0)||carSpot(x,z,hgt(x,z),2.7,16,c)},
 rm(c){if(!c)return;const i=CARS.indexOf(c);if(i>=0)CARS.splice(i,1);NET.my=NET.my.filter(e=>{if(e.c!==c)return true;if(e.s)NET.tx(['v',e.n,null]);return false});if(NET.mc===c)NET.mc=null;D.dirty=true},
 car(k,q,m){const S=VS[k],c=newCar({...GAR.spec(k,random()*S.C.length|0,random()*8|0),x:q.x,y:q.y,z:q.z,h:q.h,...m});if(c.k==='jeep')delete c.k;c.fl=1;c.own=0;return c},
 go(o){const Q=this.T[o.t],k0=P.car&&(P.car.k||'jeep'),mine=P.car&&P.car!==this.c&&!P.car.bor&&PF.own(k0)&&Q.V.includes(k0)&&(o.t!=='car');if(!P.car&&zone(P.x,P.z)!=='main')return say('এখানে গাড়ির রাস্তা নেই');if(DRV.on)endAuto();
  const beg=()=>{this.j=o;o.i=0;o.hit=0;o.t0=T;o.hd=0;this.O=null;if(o.t==='chase')this.flee(o);else{let l=0;if(o.tm===1)l=o.l;if(l)o.tl=o.tt=l/this.T[o.t].s+25+o.S.length*8;this.arm()}this.way();vib(40);sfx('ding',.5,{i:1,r:1.2});say(this.now_());msgT=T+5};
  if(mine){this.rm(this.c);this.c=P.car;o.my=1;return beg()}
  fade(()=>{const ow=P.car;if(ow){leave(true);if(ow===this.c)this.rm(ow)}else if(this.c)this.rm(this.c);this.c=null;const q=this.spot(o.k,P.x,P.z,P.h);if(!q)return say('এখানে গাড়ি রাখার জায়গা নেই, রাস্তার কাছে গিয়ে আবার নিন');const c=this.car(o.k,q,{wk:1,bor:'কাজের'});this.c=c;if(P.cyc)P.cyc=false;seat_(c);beg()})},
 now_(){const o=this.j;if(!o)return'';if(o.t==='chase')return this.th&&this.th.got?'':'চোরের গাড়ির কাছে থাকুন';const s=o.S[o.i];return{car:'গাড়িটা দিয়ে আসুন',par:'পার্সেল দিন',fare:s.on==='up'?'যাত্রী তুলুন':'যাত্রী নামান',fish:o.i?'মাছ পৌঁছে দিন':'মাছ তুলুন',bus:'স্টপেজে থামুন',tow:o.i?'গাড়িটা টেনে নিন':'নষ্ট গাড়ির কাছে যান',trac:o.i?'ধান পৌঁছে দিন':'ধান তুলুন',amb:o.i?'হাসপাতালে নিন':'রোগীর কাছে যান',fire:'আগুনের কাছে যান'}[o.t]+(o.S.length>2?' '+bn(o.i+1)+'/'+bn(o.S.length):'')+': '+s.n},
 way(){const o=this.j;if(!o)return;if(o.t==='chase'){const h=this.th;if(h)goal(['চোরের গাড়ি',h.c.x,h.c.z],'চোরের গাড়ি')}else{const s=o.S[o.i];goal([s.n,s.x,s.z],s.n)}if(nav)nav.wk=1;this.wt=T},
 /* what stands at the next stop: people, a broken car, a burning one */
 arm(){const o=this.j,s=o.S[o.i];o.hd=0;o.sd=0;const q=onNet(s.x,s.z),{N}=roadNet(),a=N[q.i],b=N[q.j],L=hypot(b[0]-a[0],b[1]-a[1])||1,nx=(b[1]-a[1])/L,nz=-(b[0]-a[0])/L,side=(d,r=9)=>{for(const g of[-1,1]){const p=near_(s.x+nx*d*g,s.z+nz*d*g,r);if(onNet(p[0],p[1]).d>d*.55)return p}return near_(s.x+nx*d,s.z+nz*d,r)};
  if(s.u){const p=side(5.6),K=[3,0,4,1,5,8,9];for(let i=0;i<s.u;i++){let r;try{r=npc(K[random()*K.length|0],p[0]+i*.8,p[1]+(i%2)*.5,atan2(s.x-p[0],s.z-p[1]),i?8:11)}catch(e){continue}r.wk=o.i;this.NP.push(r);NPC.push(r)}}
  if(s.pr){const p=side(s.pr==='fi'?11:4.6),k=['hatch','pickup','offr','ecar'][random()*4|0],h=atan2(b[0]-a[0],-(b[1]-a[1])),c=this.car(k,{x:p[0],z:p[1],y:hgt(p[0],p[1]),h},{rs:1,wx:1,dmg:s.pr==='fi'?1:.75});if(s.pr==='fi')c.ch=.75;this.x=c;o.fi=s.pr==='fi'?1:0}},
 ppl(f){for(const r of this.NP)if(!f||f(r)){const i=NPC.indexOf(r);if(i>=0)NPC.splice(i,1)}this.NP=f?this.NP.filter(r=>!f(r)):[]},
 done_(){const o=this.j,s=o.S[o.i],c=this.c;
  if(s.on==='up'){const W=this.NP.slice();this.ppl();this.M=c.k==='erick'?{on:1,car:c,who:W}:null}
  else if(s.on==='dn'||s.on==='bus'){this.ppl();this.M=null;if(s.on==='dn')o.hs=0;/* they walk off beside the road */const p=near_(c.x-cos(c.h)*3,c.z-sin(c.h)*3,6),n=s.on==='bus'?3:1;for(let i=0;i<n;i++)try{const r=npc([3,0,4,1][random()*4|0],p[0]+i*.8,p[1]+(i%2)*.6,random()*6,8);this.NP.push(r);NPC.push(r);setTimeout(()=>this.ppl(q=>q===r),14000)}catch(e){}}
  else if(s.on==='hook'&&this.x)this.x.hk=1;
  else if(s.on==='go'){o.tl=o.tt=o.S[1].l/this.T.fish.s+30}
  else if(o.t==='par')this.ppl();else if(s.on==='drop'&&this.x)this.x.hk=0;
  sfx('ding',.5,{i:1});vib(30);o.i++;if(o.i>=o.S.length)return this.won();this.arm();this.way();say(this.now_());msgT=T+4},
 late(){const o=this.j;return o.tl===undefined||o.tl>=0?1:max(.4,1+o.tl/o.tt)},
 sum(){const o=this.j;return round(o.p*this.mul()*(o.my?1.2:1)*max(.4,1-.12*o.hit)*this.late()/500)*500},
 hit(k){const o=this.j;if(o&&P.car===this.c)o.hit+=k>1?2:1},
 won(){const o=this.j,p=this.sum(),D_=this.day(),st=D_.L.includes(o.t)&&!D_.ok.includes(o.t),lk=[1,2].find(g=>this.n+1===this.NEED_[g]);let b=0;if(st){D_.ok.push(o.t);if(D_.ok.length===3)b=100000}G.tk+=p+b;this.n++;this.ct[o.t]=(this.ct[o.t]||0)+1;this.keep();save();PF.watch();PF.keep();setTimeout(()=>PF.sync(),300);if(this.c)this.c.v=0;const n=[o.hit?bn(o.hit)+'টা ধাক্কার জন্য কাটা গেছে':'',this.late()<1?'দেরির জন্য কাটা গেছে':'',o.my?'নিজের গাড়ির জন্য ২০% বেশি':'',!o.hit&&this.late()===1?'একটাও ভুল হয়নি':''].filter(Boolean).join(', ');this.j=null;if(nav&&nav.wk)nav=null;this.M=null;sfx('ding',.8,{i:1,r:1.35});vib([50,60,90]);if(host.ding)host.ding();
  const own=this.c&&!this.c.wk;ask('কাজ শেষ!',`আয় হলো <strong>${TK(p)}</strong><br>${n}${b?`<br><strong>আজকের তিনটা কাজ শেষ, বোনাস ${TK(b)}</strong>`:st?`<br>আজকের ★ কাজ ${bn(D_.ok.length)}/৩`:''}${lk?`<br><strong>${this.GN[lk]} খুলে গেছে!</strong>`:''}`,[{t:'আরেকটা কাজ নিন',c:'y',f:()=>{this.tidy();if(own)this.c=null;this.list()}},{t:own?'ঠিক আছে':'আমার গাড়ি নিন',c:own?'x':'',f:()=>{this.tidy();if(own)this.c=null;else this.swap(1)}},...(own?[]:[{t:'হেঁটে ঘুরি',c:'x',f:()=>{this.tidy();this.swap(0)}}])])},
 lost(t){this.stop();ask('কাজ হলো না',t,[{t:'অন্য কাজ নিন',c:'y',f:()=>this.list()},{t:'থাক',c:'x',f:()=>this.swap(1)}])},
 tidy(){this.ppl();if(this.x){this.rm(this.x);this.x=null}if(this.th){this.rm(this.th.c);this.th=null}},
 stop(){this.tidy();this.M=null;this.j=null;if(nav&&nav.wk)nav=null;if(this.c&&!this.c.wk)this.c=null},
 /* the lent vehicle goes back; his own stands there in its place */
 swap(m){const c=this.c;if(!c)return;if(!c.wk){this.c=null;return}if(P.car!==c&&P.car){this.rm(c);this.c=null;return}fade(()=>{const in_=P.car===c;if(P.dr)DOR.stop();if(in_)leave(true);this.rm(c);this.c=null;if(!m||!in_)return;const k=PF.sel,q=this.spot(k,c.x,c.z,c.h);if(!q)return;for(let i=CARS.length;i--;)if(CARS[i].own&&!CARS[i].dead&&!CARS[i].tb)CARS.splice(i,1);const n=newCar({...PF.of(k),x:q.x,y:q.y,z:q.z,h:q.h});n.own=1;n.fl=1;seat_(n)})},
 /* anything that would break the job off is asked to wait */
 no(){if(!this.j)return false;say('আগে কাজটা শেষ করুন, বা ফোনের "কাজ" থেকে ছেড়ে দিন');msgT=T+4;return true},
 /* ---- the thief ---- */
 flee(o){const q=this.spot('hatch',P.x,P.z,this.c.h),o0=P.x,z0=P.z,r=(()=>{const A=route(o.b.x,o.b.z),R=[];let c=0;for(let i=1;i<A.length;i++){const[a,b]=A[i-1],[x,z]=A[i],l=hypot(x-a,z-b);while(c<l){R.push([a+(x-a)*c/l,b+(z-b)*c/l]);c+=3}c-=l}return R})();
  const k=['hatch','muscle','pickup','ecar'][random()*4|0],i=min(20,r.length-2),c=this.car(k,{x:r[i][0],z:r[i][1],y:hgt(r[i][0],r[i][1]),h:this.c.h},{rs:1,wx:1});this.th={c,R:r,i,f:0,v:9,o:1.75,g:0,t:0};o.tl=o.tt=240;this.run(.001)},
 run(dt){const h=this.th,c=h.c,R=h.R,d=hypot(c.x-P.x,c.z-P.z);h.t+=dt;if(h.got){h.v=max(0,h.v-dt*9)}else{const a=R[min(h.i+3,R.length-1)],b=R[min(h.i+9,R.length-1)],e=R[min(h.i+15,R.length-1)],w=abs(wrap(atan2(e[0]-b[0],e[1]-b[1])-atan2(b[0]-a[0],b[1]-a[1])));let v=d>170?7:d>90?11.5:d>35?15.5:18;if(h.t<5)v=min(v,10);v=min(v,18-min(11,w*10));if(h.i>R.length-14)v=0;h.v+=cl(v-h.v,-9*dt,4.5*dt)}
  h.f+=h.v*dt/3;while(h.f>=1&&h.i<R.length-2){h.f--;h.i++}if(h.i>=R.length-2)h.f=min(h.f,1);const p=R[h.i],q=R[min(h.i+1,R.length-1)],r=R[min(h.i+3,R.length-1)],H_=atan2(r[0]-p[0],-(r[1]-p[1]));let x=p[0]+(q[0]-p[0])*h.f,z=p[1]+(q[1]-p[1])*h.f;
  /* somebody slow ahead of him: round him on the other side */const s=sin(H_),k=cos(H_),bl=carAt.some(e=>{const u=e.x-x,w=e.z-z,f=u*s-w*k,l=u*k+w*s;return f>-4&&f<20&&abs(l+1.75)<1.7});h.o+=cl((bl?-1.5:1.75)-h.o,-dt*3.2,dt*2);x-=k*h.o;z-=s*h.o;c.st=cl(wrap(H_-c.h)*2.4,-.5,.5);if(h.t<.1)c.h=H_;c.h=wrap(c.h+wrap(H_-c.h)*min(1,dt*6));const y=hgt(x,z,c.y+1.2),yf=hgt(x+s*2,z-k*2,y+1.2);c.p+=(-atan2(yf-y,2)*.9-c.p)*min(1,dt*6);if(!isFinite(c.p))c.p=0;c.x=x;c.z=z;c.y=y;c.v=h.v;c.wh=(c.wh||0)+h.v*dt/(vsp(c).r||.35)},
 /* ---- once a frame ---- */
 step(dt){const e=$('#kwk'),o=this.j,c=this.c;if(this.x&&this.x.hk)this.pull();if(this.th)this.run(dt);
  if(!o){if(e&&!e.hidden)e.hidden=true;this.snd(0);if(c&&c.wk&&P.car!==c&&!busy()&&!P.dr&&hypot(c.x-P.x,c.z-P.z)>150){this.rm(c);this.c=null}return}
  if(!c||!CARS.includes(c)){this.lost('কাজের গাড়িটা আর নেই।');return}if(c.dead||c.tb&&c.tb.rest){if(!o.bk){o.bk=T+2.5}else if(T>o.bk)return this.lost('গাড়িটা নষ্ট হয়ে গেছে। পরের বার সাবধানে চালান।')}
  const in_=P.car===c,bz=busy();if(o.t==='fire'&&o.fi>0&&this.x)this.burn(dt,o);
  if(o.tl!==undefined&&!bz)o.tl-=dt;
  if(o.t==='chase'){const h=this.th,d=hypot(h.c.x-P.x,h.c.z-P.z);if(!h.got&&!bz){if(in_&&d<14+vsp(h.c).hl*.5)h.g+=dt;else h.g=max(0,h.g-dt*.35);if(h.g>4.5||h.v<.3&&h.t>8&&d<14){h.got=T;sfx('skid',.5,{x:h.c.x,z:h.c.z});say('চোর ধরা পড়েছে!')}else if(o.tl<0)return this.lost('চোর পালিয়ে গেছে।')}else if(h.got&&T-h.got>2.6)return this.won();if(T-(this.wt||0)>(d>60?4:9)&&!navOff&&!h.got)this.way()}
  else{const s=o.S[o.i],d=hypot(P.x-s.x,P.z-s.z),R=vsp(c).hl>3?20:15;if(in_&&d<R&&!bz){if(abs(c.v)<1.3){o.hd+=dt;if(o.t==='fire')this.hose(dt,o);if(o.hd>=s.h){this.done_();return}}else if(!o.sd){o.sd=1;say('এসে গেছেন, এবার থামুন')}}else if(d>R+8){o.hd=0;o.sd=0}
   if(!nav&&!navOff&&d>45&&T-(this.wt||0)>3)this.way()}
  this.snd(in_&&/^(amb|fire|chase)$/.test(o.t)&&!(o.t==='fire'&&o.hd>0)?o.t:0);
  if(T<(this.hT||0))return;this.hT=T+.15;let t='',u='';if(o.tl!==undefined){const v=max(0,ceil(o.tl));u=o.tl>0?bn(floor(v/60))+':'+bn(String(v%60).padStart(2,'0')):'দেরি হচ্ছে'}
  if(!in_)t=P.car?'কাজের গাড়িতে ফিরুন':'গাড়িতে উঠুন';else if(o.t==='chase'){const h=this.th,d=hypot(h.c.x-P.x,h.c.z-P.z);t=h.got?'চোর ধরা পড়েছে':h.g>.2?'কাছে থাকুন '+bn(min(99,round(h.g/4.5*100)))+'%':'চোর '+bn(round(d))+' মি দূরে'}else{const s=o.S[o.i];t=o.hd>0?s.w+' '+bn(min(100,round(o.hd/s.h*100)))+'%':this.now_()}
  const k=t+'|'+u+'|'+this.sum();if(k!==this.hk){this.hk=k;e.children[0].textContent=t;e.children[1].textContent=u;e.children[1].className=o.tl<o.tt*.2?'r':'';e.children[2].textContent=TK(this.sum())}if(e.hidden)e.hidden=false},
 snd(t){if(!t){if(this.so){this.so=0;loop('wks','sira',0,1,0);loop('wkf','siren',0,1,0)}return}if(this.so&&this.so!==t)this.snd(0);this.so=t;if(t==='fire')loop('wkf','siren',.16,1,0);else loop('wks','sira',.15,1,0)},
 /* the broken car behind the recovery lorry: its nose lifted, it follows as a trailer does */
 pull(){const q=this.x,c=this.c;if(!c)return;const S=vsp(c),h=vsp(q),s=sin(c.h),k=cos(c.h),X=c.x-s*(S.hl-.25),Z=c.z+k*(S.hl-.25),L=h.hl*.9;let dx=X-q.x,dz=Z-q.z,d=hypot(dx,dz);if(d>L+7||d<.4){dx=s;dz=-k;d=1}let a=atan2(dx/d,-dz/d);const e=wrap(a-c.h);if(abs(e)>1.1)a=c.h+sign(e)*1.1;q.h=a;q.x=X-sin(a)*L;q.z=Z+cos(a)*L;const y=hgt(q.x,q.z,c.y+1);q.y=y+.24;q.p=.17+(c.p||0);q.v=c.v;q.wh=(q.wh||0)+c.v*.016/(h.r||.35)},
 burn(dt,o){const q=this.x,d=hypot(q.x-eye[0],q.z-eye[2]);if(d>170)return;const f=cl(1-(o.hd||0)/9.2,0,1);o.ac=(o.ac||0)+dt*(8+22*f);while(o.ac>1){o.ac--;if(random()<f)flame(q.x+(random()-.5)*1.7,q.y+.6+random()*.7,q.z+(random()-.5)*2.2,(random()-.5)*.8,1.6+random()*2.4,(random()-.5)*.8,1.1*(.4+.6*f));if(random()<.35)puff(q.x+(random()-.5),q.y+1.8,q.z+(random()-.5),1.2)}if(T>(o.fs||0)&&d<60){o.fs=T+1.1;sfx('roll',.22*f,{x:q.x,z:q.z,r:.6,n:20})}},
 /* the crew's water from the roof of the engine */
 hose(dt,o){const q=this.x,c=this.c;if(!q)return;o.wa=(o.wa||0)+dt*70;const X=c.x+sin(c.h)*1.2,Y=c.y+3.1,Z=c.z-cos(c.h)*1.2;while(o.wa>1){o.wa--;const tx=q.x+(random()-.5)*1.8,ty=q.y+.5+random()*.8,tz=q.z+(random()-.5)*1.8,d=hypot(tx-X,tz-Z),n=max(.25,d/15);jet(X,Y,Z,(tx-X)/n,(ty-Y)/n+4.9*n,(tz-Z)/n,n,0)}if(o.hd>8.6)o.fi=.01},
 pin(){const o=this.j,L=[];if(!o)return L;if(P.car!==this.c&&this.c){const c=this.c;L.push([c.x,c.y+vsp(c).hh*2+.75,c.z]);return L}if(o.t==='chase'){const c=this.th.c;L.push([c.x,c.y+vsp(c).hh*2+.9,c.z])}else{const s=o.S[o.i];if(this.x&&!this.x.hk&&!o.fi)L.push([this.x.x,this.x.y+2.6,this.x.z]);else L.push([s.x,hgt(s.x,s.z)+3.4,s.z])}return L},
 css:`#kwk{position:absolute;z-index:2;left:calc(80px + var(--l));top:calc(50px + var(--t));display:block;width:min(205px,44cqw);pointer-events:none;background:none;font-size:13.5px;line-height:1.25;font-weight:700;color:#fbf3e0;text-shadow:0 0 2px #000d,0 1px 3px #000c;font-variant-numeric:tabular-nums}#kwk b{display:block;font-weight:700}#kwk i{font-style:normal;font-weight:800;margin-right:9px}#kwk i:empty{display:none}#kwk i.r{color:#ff9d86}#kwk u{text-decoration:none;color:#ffd27a;font-weight:800}#kk:not(.dr) #kwk{top:calc(70px + var(--t))}#kwk[hidden],#kk:is(.pk,.hd,.ga,.no,.cln,.nv) #kwk{display:none!important}#kdl.wk button em{font-style:normal;color:#ffd27a;margin-left:6px}#kdl.wk button.y em{color:inherit}`,
 build(){this.load();const e=document.createElement('div');e.id='kwk';e.hidden=true;e.innerHTML='<b></b><i></i><u></u>';$('#knq').parentNode.appendChild(e);const s=document.createElement('style');s.textContent=this.css;document.head.append(s)}};

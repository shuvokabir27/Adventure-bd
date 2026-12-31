/* ---------- engines: every kind has its own three recordings (idling, half, flat out), its own gearbox and its own horn ----------
   b: turns a minute of the recordings, i idle, r flat out, up: changes up when gentle / when pressed, dn: changes down, G where each gear ends (part of the top speed V, m/s), lag how fast it picks up, cut the pause of a gear change, lp how dull when let go / when pressed, g level, h horn */
const EGT={
 car:{b:[800,2300,4600],i:800,r:6000,up:[2500,5300],dn:1350,G:[.17,.31,.49,.72,1.06],V:30,lag:.09,cut:.20,lp:[900,6500],g:.86,h:'h_car',st:'start'},
 suv:{b:[700,1900,3900],i:700,r:5000,up:[2100,4500],dn:1150,G:[.17,.31,.49,.73,1.08],V:32,lag:.11,cut:.24,lp:[800,6000],g:1,h:'h_suv',st:'start'},
 micro:{b:[780,1900,3400],i:780,r:4000,up:[2100,3500],dn:1250,G:[.16,.30,.49,.73,1.08],V:29,lag:.12,cut:.30,lp:[1100,6500],g:.95,h:'h_micro',st:'startd'},
 jeep:{b:[680,1600,2900],i:680,r:3500,up:[1900,3100],dn:1100,G:[.20,.38,.65,1.06],V:30,lag:.13,cut:.34,lp:[1200,7000],g:1.02,h:'h_jeep',st:'startd'},
 sport:{b:[1050,3400,7000],i:1050,r:8400,up:[3600,8000],dn:2300,G:[.18,.32,.48,.68,1.05],V:58,lag:.05,cut:.09,lp:[1200,11000],g:1.12,h:'h_sport',st:'start'},
 mili:{b:[620,1400,2600],i:620,r:3100,up:[1600,2800],dn:950,G:[.18,.34,.58,1.06],V:29,lag:.16,cut:.36,lp:[900,5200],g:1.1,h:'h_mili',st:'startd'},
 truck:{b:[540,1150,2100],i:540,r:2400,up:[1450,2200],dn:920,G:[.11,.21,.36,.60,1.06],V:25,lag:.20,cut:.48,lp:[1000,5200],g:1.12,h:'h_truck',st:'startd',air:1},
 coach:{b:[580,1200,2200],i:580,r:2500,up:[1450,2250],dn:900,G:[.11,.21,.36,.60,1.06],V:30,lag:.20,cut:.44,lp:[800,4600],g:1.05,h:'h_coach',st:'startd',air:1},
 tata:{b:[520,1150,2150],i:520,r:2500,up:[1500,2300],dn:930,G:[.11,.22,.38,.62,1.06],V:28,lag:.22,cut:.55,lp:[1100,6000],g:1.12,h:'h_tata',st:'startd',air:1},
 moto:{b:[1300,3400,6800],i:1300,r:8500,up:[4200,7200],dn:2600,G:[.24,.40,.58,.78,1.05],V:28,lag:.05,cut:.14,lp:[1500,8000],g:.80,h:'h_moto',st:'start'},
 ev:{b:[300,760],i:0,r:1500,el:1,V:20,lag:.10,lp:[2200,8000],g:.85,h:'h_ev'}},
 /* who has which, and at what pitch */EGK={jeep:['jeep',1],cjeep:['jeep',1.03],sport:['sport',1],offr:['suv',1],police:['suv',1.05],suv:['suv',1.02],car:['car',1],ambu:['micro',1],mili:['mili',1],truck:['truck',1],truckc:['truck',.93],trkA:['truck',1.03],trkB:['truck',.95],oil:['truck',.90],tow:['truck',1.07],fire:['coach',.88],bdbus:['coach',1],bus:['coach',1.03],inbus:['tata',1],busA:['tata',1.04],moto:['moto',1],erick:['ev',1]},
 hornOf=k=>k==='fire'?'h_fire':EGK[k]?EGT[EGK[k][0]].h:'bell',hornR=(k,id=0)=>(k==='fire'||!EGK[k]?1:.5+.5*EGK[k][1])*(1+((id*37)%9-4)*.009);
/* the engine's own state: which gear, how fast it turns, how hard it pulls */
function engStep(e,k,v,gas,dt,V0){const[K,px]=EGK[k]||EGK.car,S=EGT[K],V=V0||S.V;v=abs(v);e.K=K;e.px=px;if(S.el){e.n=(e.n||0)+(v/V*S.r-(e.n||0))*(1-Math.exp(-dt/S.lag));e.ld=(e.ld||0)+(gas-(e.ld||0))*(1-Math.exp(-dt*6));return}
 if(e.n===undefined||e.g>=S.G.length){e.n=S.i;e.g=0;e.sh=-9;e.ld=0}const L=S.G.length-1,at=g=>S.r*v/(S.G[g]*V);
 if(T>e.sh){if(e.g<L&&at(e.g)>mix(S.up[0],S.up[1],e.ld)){e.g++;e.sh=T+S.cut}else if(e.g&&at(e.g)<S.dn*(1+.35*max(0,e.ld-.6))&&at(e.g-1)<S.up[1]){e.g--;e.sh=T+S.cut*.8}}
 const ch=T<e.sh,ld=ch?0:gas;e.ld+=(ld-e.ld)*(1-Math.exp(-dt*(ch?16:8)));let n=max(at(e.g),S.i);/* pulling away on the clutch */if(!e.g&&gas>.1){const c=mix(S.i,S.up[0],.62*gas);n=max(n,c*(1-cl(v/(S.G[0]*V),0,1)*.5))}
 e.n+=(min(n,S.r)-e.n)*(1-Math.exp(-dt/S.lag))}
/* its sound: the recordings on either side of that speed, each played at the right pace; duller when let go */
const EGN={};function engPlay(id,e,g,p=0,mu=1,dop=1){const S=EGT[e.K],key=id+e.K;let N=EGN[key];const t=AC.currentTime;if(!N){const f=AC.createBiquadFilter(),v=AC.createGain();f.type='lowpass';f.Q.value=.3;f.frequency.value=2000;v.gain.value=0;f.connect(v);let pn=null,o=v;if(AC.createStereoPanner){pn=AC.createStereoPanner();v.connect(pn);o=pn}o.connect(MIX.out);N=EGN[key]={f,v,pn,b:[]}}N.t=T;
 const q=S.el?cl(e.n/S.r,0,1):cl((e.n-S.i)/(S.r-S.i),0,1),ld=e.ld||0,wob=S.el?1:1+(1-q)*(.010*sin(T*5.3+e.px*40)+.006*sin(T*13.7)),n=max(e.n,60)*wob,lv=S.el?min(1,q*7)*(.45+.35*q+.30*ld):(.46+.30*q+.38*ld);
 N.v.gain.setTargetAtTime(g*S.g*lv*SET.ve/100,t,.05);N.f.frequency.setTargetAtTime(min(15000,mix(S.lp[0],S.lp[1],cl(.18+.62*ld+.30*q,0,1))*mu),t,.06);if(N.pn)N.pn.pan.setTargetAtTime(p,t,.08);
 const B=S.b,m=B.length;let i=0;while(i<m-2&&n>B[i+1])i++;const a=cl(Math.log(n/B[i])/Math.log(B[i+1]/B[i]),0,1);
 for(let j=0;j<m;j++){const w=j===i?cos(a*PI/2):j===i+1?sin(a*PI/2):0;let s=N.b[j];if(w<.02){if(s){s.v.gain.setTargetAtTime(0,t,.05);if(T-s.t>1.5){try{s.s.stop()}catch(x){}N.b[j]=null}}continue}if(!s){const u=SB[e.K+j];if(!u)continue;s=N.b[j]={s:AC.createBufferSource(),v:AC.createGain()};s.s.buffer=u.b;s.s.loop=true;s.s.loopStart=.13;s.s.loopEnd=min(u.b.duration-.01,.13+u.l);s.s.playbackRate.value=cl(n/B[j]*e.px,.35,3);s.v.gain.value=0;s.s.connect(s.v);s.v.connect(N.f);s.s.start(0,.13+random()*u.l*.9)}s.t=T;s.v.gain.setTargetAtTime(w,t,.05);s.s.playbackRate.setTargetAtTime(cl(n/B[j]*e.px*dop,.35,3),t,.035)}}
const engHush=()=>{const t=AC.currentTime;for(const k in EGN){const N=EGN[k];if(T-N.t<.25&&T>=N.t)continue;N.v.gain.setTargetAtTime(0,t,.10);if(T-N.t>1.2||T<N.t){for(const s of N.b)if(s)try{s.s.stop()}catch(x){}N.v.disconnect();delete EGN[k]}}};
/* the one that is driven, looked after in every frame */const ME_={};function engMe(dt){const c=P.car;if(!c||c.dead||c.tb||IN){ME_.c=null;return}if(ME_.c!==c){Object.assign(ME_,{c,t0:T,e:{},v:c.v,a:0,ba:0});const S=EGT[(EGK[c.k]||EGK.car)[0]];if(S.st&&c.fl!==0){sfx(S.st,.62*SET.ve/100,{r:.96+random()*.08});ME_.t0=T+(S.st==='startd'?.85:.6)}}
 const E_=ME_.e,S=EGT[(EGK[c.k]||EGK.car)[0]],a=dt>.001?cl((c.v-ME_.v)/dt,-20,20):0,vz=abs(c.v);ME_.v=c.v;ME_.a+=(a*sign(c.v||1)-ME_.a)*min(1,dt*5);if(c.fl===0||c.fg||T<ME_.t0)return;if(E_.n===undefined&&!S.el){engStep(E_,c.k,0,0,dt);E_.n=S.i*1.75}
 const auto=DRV.on||DR.cr,gas=DR.bst&&c.b>.02?1:DR.gas&&!DR.brk?.88:auto?cl(.26+vz*.010+ME_.a*.24,0,1):0;engStep(E_,c.k,c.v,gas,dt,vsp(c).bt);
 const dm=c.dmg||0,mis=dm>.5&&sin(T*19)+sin(T*31.7)>.9?.55:1,inn=C.sk==='drv'||C.sk==='hand';engPlay('me',E_,2.15*mis,0,(inn&&c.k!=='jeep'&&c.k!=='erick'?.42:1),1-dm*.06);
 /* the big ones let their air go when they have stopped */if(S.air){if(vz>5)ME_.ba=1;else if(vz<.3&&ME_.ba&&DR.brk){ME_.ba=0;sfx('air',.55*SET.ve/100,{r:.94+random()*.12})}}}

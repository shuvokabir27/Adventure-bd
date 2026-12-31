/* The way east: over the river to Cox's Bazar, along the shore, and up into the hills of Bandarban.
   Everything here is worked out from one line of points (x east, z south, y up), so the land always fits the road. */
const KKHILLS=(()=>{
const {sin,cos,abs,min,max,hypot,floor,sqrt,PI,atan2,exp}=Math,cl=(v,a,b)=>v<a?a:v>b?b:v,sst=t=>{t=cl(t,0,1);return t*t*(3-2*t)},mix=(a,b,t)=>a+(b-a)*t;
const X0=4170,BR=[4440,4960],SP=4;
const CP=[[3905,-118,4],[4100,-118,4],[4330,-118,4],[4440,-118,4],[4560,-118,8.6],[4700,-118,12],[4840,-118,8.6],[4960,-118,4],[5100,-118,4],[5400,-118,4],[5700,-118,4],[6000,-116,4],[6200,-112,4],[6400,-120,5],[6560,-130,8],[6700,-122,7],[6900,-111,5],[7100,-118,7],[7250,-129,9],[7400,-118,5],[7600,-118,4],[7760,-138,4],[7875,-220,4.500],[7925,-340,5],[7915,-480,6],[7960,-620,8],
[8055,-745,10],[8190,-815,19],[8300,-925,30],[8290,-1070,41],[8165,-1130,51],[8030,-1155,61],[7965,-1265,71],[8035,-1380,82],[8180,-1395,93],[8320,-1440,104],[8370,-1570,114],[8290,-1690,121],
[8330,-1820,113],[8460,-1885,101],[8600,-1860,89],[8720,-1925,77],[8745,-2060,67],[8840,-2165,61],[8975,-2150,68],[9085,-2235,81],[9050,-2370,94],[8925,-2430,106],[8895,-2560,119],[8995,-2660,132],[9135,-2635,145],[9255,-2715,158],[9235,-2855,170],[9115,-2920,181],[9100,-3060,190],
[9210,-3160,187],[9345,-3140,182],[9450,-3240,185],[9435,-3385,194],[9540,-3485,204],[9685,-3470,212],[9775,-3580,221],[9730,-3720,231],[9840,-3815,240],[9980,-3790,246],[10080,-3890,253],[10075,-4030,259]];
/* level places beside the road: x, z, radius, height */
const PAD=[[7992,-742,50,9],[8232,-1722,44,122],[8885,-2222,34,60],[9062,-3118,42,191],[10078,-4078,50,260]];
/* ---- noise ---- */
const N_=256,tb=new Float32Array(N_*N_);{let q=1234567;for(let i=0;i<tb.length;i++){q=(q*16807)%2147483647;tb[i]=q/2147483647}}
const vn=(x,z)=>{const a=floor(x),b=floor(z);let u=x-a,v=z-b;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);const i=a&255,j=(b&255)*N_,k=(a+1)&255,l=((b+1)&255)*N_;return(tb[i+j]*(1-u)+tb[k+j]*u)*(1-v)+(tb[i+l]*(1-u)+tb[k+l]*u)*v};
const rid=(x,z)=>{const n=1-abs(vn(x,z)*2-1);return n*n};
/* ---- the road: one point every four metres ---- */
let R=[];{const D=[];const cr=(p0,p1,p2,p3,t)=>[0,1].map(k=>.5*(2*p1[k]+(p2[k]-p0[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*t*t*t));
 for(let i=0;i<CP.length-1;i++){const a=CP[max(0,i-1)],b=CP[i],c=CP[i+1],d=CP[min(CP.length-1,i+2)];for(let k=0;k<60;k++){const t=k/60,p=cr(a,b,c,d,t);/* on the hills it never runs straight: a snaking to the side, a rise and fall on the way */const g=(i+t)*165,w=sst((-p[1]-830)/220)*sst((CP.length-2.2-i-t)/1.2),lx=c[0]-b[0],lz=c[1]-b[1],l=hypot(lx,lz),o=w*(9.500*sin(g*.052)+5*sin(g*.021+1));D.push([p[0]-lz/l*o,p[1]+lx/l*o,mix(b[2],c[2],t)+w*3*sin(g*.031+.6)])}}D.push(CP[CP.length-1].slice());
 let s=0,nx=0;for(let i=1;i<D.length;i++){const a=D[i-1],b=D[i],l=hypot(b[0]-a[0],b[1]-a[1]);while(nx<=s+l){const t=(nx-s)/l;R.push([mix(a[0],b[0],t),mix(a[1],b[1],t),mix(a[2],b[2],t)]);nx+=SP}s+=l}
 for(let it=0;it<3;it++){const y=R.map(p=>p[2]);for(let i=0;i<R.length;i++){let q=0,w=0;for(let k=-9;k<=9;k++){const j=cl(i+k,0,R.length-1),g=10-abs(k);q+=y[j]*g;w+=g}R[i][2]=q/w}}
 for(let i=0;i<R.length;i++){const a=R[max(0,i-1)],b=R[min(R.length-1,i+1)],l=hypot(b[0]-a[0],b[1]-a[1]);R[i][3]=(b[0]-a[0])/l;R[i][4]=(b[1]-a[1])/l}
 for(let i=0;i<R.length;i++){const a=R[max(0,i-4)],b=R[min(R.length-1,i+4)];R[i][5]=(a[3]*b[4]-a[4]*b[3])/(SP*8)}}
const LEN=(R.length-1)*SP,isB=i=>R[i][0]>BR[0]&&R[i][0]<BR[1];
/* near look-up: which points lie within ninety metres */
const CS=32,near=new Map(),key=(x,z)=>floor(x/CS)*4096+floor(z/CS)+2048;
for(let i=0;i<R.length;i++){const a=floor(R[i][0]/CS),b=floor(R[i][1]/CS);for(let u=-3;u<=3;u++)for(let v=-3;v<=3;v++){const k=(a+u)*4096+b+v+2048;let c=near.get(k);if(!c)near.set(k,c=[]);c.push(i)}}
const o_={d:1e3,y:0,s:0,u:0,i:0,yn:0};
/* distance to the road, its height there, the way gone, the side (+ right of the way east) */
function road(x,z,full){const c=near.get(key(x,z));o_.d=1e3;if(!c)return o_;let b=1e9,bi=-1,w=0,wy=0;for(const i of c){const p=R[i],a=x-p[0],e=z-p[1],q=a*a+e*e;if(q<b){b=q;bi=i}if(full&&!isB(i)){const g=1/(q+30);const h=g*g*g;w+=h;wy+=h*p[2]}}
 const j=bi===R.length-1||bi>0&&(x-R[bi][0])*R[bi][3]+(z-R[bi][1])*R[bi][4]<0?bi-1:bi,p=R[j],q=R[j+1],ux=q[0]-p[0],uz=q[1]-p[1],l2=ux*ux+uz*uz,t=cl(((x-p[0])*ux+(z-p[1])*uz)/l2,0,1),X=p[0]+ux*t,Z=p[1]+uz*t;o_.d=hypot(x-X,z-Z);o_.y=mix(p[2],q[2],t);o_.s=(j+t)*SP;o_.i=j;o_.u=(ux*(z-Z)-uz*(x-X))/sqrt(l2);o_.yn=w?wy/w:o_.y;return o_}
/* the wide shape: how high the road runs hereabouts and how far off it is, on a coarse net */
const GX=7480,GZ=-6700,GS=44,GW=112,GH=146,gA=new Float32Array(GW*GH),gD=new Float32Array(GW*GH);
{const L=[];for(let i=0;i<R.length;i+=5)if(R[i][0]>7500)L.push(R[i]);for(let j=0;j<GH;j++)for(let i=0;i<GW;i++){const x=GX+i*GS,z=GZ+j*GS;let w=0,y=0,d=1e12;for(const p of L){const q=(x-p[0])**2+(z-p[1])**2,g=1/(q+12000)**1.5;w+=g;y+=g*p[2];if(q<d)d=q}gA[j*GW+i]=y/w;gD[j*GW+i]=sqrt(d)}}
const bil=(g,x,z)=>{const u=cl((x-GX)/GS,0,GW-1.001),v=cl((z-GZ)/GS,0,GH-1.001),i=floor(u),j=floor(v),a=u-i,b=v-j,k=j*GW+i;return(g[k]*(1-a)+g[k+1]*a)*(1-b)+(g[k+GW]*(1-a)+g[k+GW+1]*a)*b};
const base=z=>z<-95?4:z<-66?4-(z+95)*2.4/29:z<0?-z*1.6/66:z<60?-z/30:max(-6,-2-(z-60)/60);
const rivX=z=>4700+34*sin(z/190)*sst((-z-170)/200);
/* the land without the road */
function wild(x,z){let h=base(z);const n=sst((x-6230)/230)*sst((-z-150)/130),W=sst((x-7560)/420)*sst((-z-560)/280);
 if(n>0&&W<1){const a=rid(x/260+3.1,z/210)*34+vn(x/95,z/95)*18+vn(x/34,z/34)*5;h+=n*(1-W)*(a+6*sst((-z-300)/500))}
 if(W>0){const A=bil(gA,x,z),d=bil(gD,x,z),f=sst((d-16)/430),k=cl(A/190,.12,1.15);
  let q=A-150*k*f+(rid(x/620+.37,z/560+.71)-.34)*(40+105*k*sst(d/330))+(rid(x/235+7.3,z/260+2.1)-.36)*(34+30*k*sst(d/150))+(vn(x/82,z/82)-.5)*(12+16*k)+(vn(x/31+9,z/31)-.5)*6.500;
  q+=190*sst((d-900)/900)*rid(x/1500+.2,z/1300+.6);h=mix(h,max(3.2,q),W)}
 return h}
function H(x,z){const r=road(x,z,1),d=r.d,yn=r.yn,br=r.d<90&&isB(r.i);let h=wild(x,z);
 if(d<76&&!br&&z<-60)h=mix(yn,h,sst((d-8.300)/46));
 for(const p of PAD){const q=hypot(x-p[0],z-p[1]);if(q<p[2]*2.1)h=mix(p[3],h,sst((q/p[2]-.92)/1.1)*(d<76?sst((d-2)/12):1))}
 if(d<8.500&&!br&&z<-60)h=r.y;
 if(x<5150){const e=abs(x-rivX(z))-215;if(e<16){const b=min(h,-1.6);h=b+(h-b)*sst(e/16)}}
 return h}
const deck=(x,z)=>x>BR[0]-2&&x<BR[1]+2&&abs(z+118)<=5.6?road(x,z).y:-99;
const pad=(x,z,k=1)=>PAD.some(p=>hypot(x-p[0],z-p[1])<p[2]*k);
/* where a car may not go: past the guard posts on the hill road */
const wall=(x,z)=>z<-820&&road(x,z).d>7.300&&!pad(x,z,.93);
/* ---- the skin of the land, in squares that are made when one comes near ---- */
const CH=256,LV=[48,16,8];const chunks=new Map();
function make(gl,i,j,l){const n=LV[l],s=CH/n,m=n+3,x0=i*CH,z0=j*CH,h=new Float32Array(m*m),e=new Uint8Array(m*m),dip=[[.34,5.6,8.4],[1.1,9,17],[2.6,18,42]][l];
 for(let b=0;b<m;b++)for(let a=0;a<m;a++){const x=x0+(a-1)*s,z=z0+(b-1)*s;let y=H(x,z);const r=road(x,z);if(r.d<dip[2]&&!isB(r.i)&&z<-60){const k=1-sst((r.d-dip[1])/(dip[2]-dip[1]));y=l?min(y,mix(y,r.y-dip[0],k)):y-dip[0]*k}h[b*m+a]=y;e[b*m+a]=r.d<90?255*(1-(1-sst((r.d-7)/19))*.95):pad(x,z,1.15)?90:255}
 const N=n+1,sk=[];for(let a=0;a<N;a++)sk.push([a,0],[a,n],[0,a],[n,a]);const V=N*N+sk.length*1,buf=new ArrayBuffer(V*28),f=new Float32Array(buf),u=new Uint8Array(buf);
 const put=(k,a,b,dy)=>{const q=(b+1)*m+a+1,nx=h[q-1]-h[q+1],nz=h[q-m]-h[q+m],L=hypot(nx,2*s,nz);f.set([x0+a*s,h[q]-dy,z0+b*s,nx/L,2*s/L,nz/L],k*7);u[k*28+24]=0;u[k*28+25]=e[q]};
 for(let b=0;b<N;b++)for(let a=0;a<N;a++)put(b*N+a,a,b,0);sk.forEach(([a,b],k)=>put(N*N+k,a,b,[1.5,7,22][l]));
 const I=[];for(let b=0;b<n;b++)for(let a=0;a<n;a++){const q=b*N+a;if((a+b)&1)I.push(q,q+N,q+1,q+1,q+N,q+N+1);else I.push(q,q+N,q+N+1,q,q+N+1,q+1)}
 for(let a=0;a<n;a++)for(let k=0;k<4;k++){const p=N*N+a*4+k,r=p+4,[a0,b0]=sk[a*4+k],[a1,b1]=sk[a*4+4+k],A=b0*N+a0,B=b1*N+a1;I.push(A,p,B,B,p,r)}
 const v=gl.createVertexArray();gl.bindVertexArray(v);const vb=gl.createBuffer(),ib=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bufferData(gl.ARRAY_BUFFER,buf,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,28,0);gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,3,gl.FLOAT,false,28,12);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,2,gl.UNSIGNED_BYTE,false,28,24);
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(I),gl.STATIC_DRAW);gl.bindVertexArray(null);let lo=1e9,hi=-1e9;for(const y of h){lo=min(lo,y);hi=max(hi,y)}return{v,vb,ib,n:I.length,lo:lo-8,hi,t:0}}
let tick=0;
function land(gl,eye,see,far,budget){tick++;const ci=floor(eye[0]/CH),cj=floor(eye[2]/CH),n=Math.ceil(far/CH),L=[];
 for(let i=ci-n;i<=ci+n;i++)for(let j=cj-n;j<=cj+n;j++){if(i*CH+CH<=X0||j>4||i>52||j<-28)continue;const u=max(i*CH-eye[0],0,eye[0]-i*CH-CH),v=max(j*CH-eye[2],0,eye[2]-j*CH-CH),d=hypot(u,v);if(d>far)continue;const cx=i*CH+CH/2,cz=j*CH+CH/2;if(d>10&&!see(cx,eye[1]*.5+60,cz,CH*.71+190))continue;L.push([d,i,j,d<150?0:d<700?1:2])}
 L.sort((a,b)=>a[0]-b[0]);const o=[];for(const[d,i,j,l]of L){const g=k=>chunks.get(i*4000+(j+100)*4+k);let c=g(l);if(!c&&budget>0){budget-=[1,.28,.1][l];c=make(gl,i,j,l);chunks.set(i*4000+(j+100)*4+l,c)}if(!c)c=g(l+1)||g(l+2)||g(l-1)||g(l-2);if(!c)continue;c.t=tick;o.push(c)}
 if(chunks.size>420)for(const[k,c]of chunks)if(tick-c.t>900){gl.deleteVertexArray(c.v);gl.deleteBuffer(c.vb);gl.deleteBuffer(c.ib);chunks.delete(k)}return o}
/* the road itself: a strip with a crown and falling edges; u across, v along */
let strip=null;const CU=[[-5.700,-1.05],[-4.900,-.03],[-3.400,.03],[-1.700,.065],[0,.085],[1.700,.065],[3.400,.03],[4.900,-.03],[5.700,-1.05]];
function ribbon(gl){if(strip)return strip;const K=CU.length,f=new Float32Array(R.length*K*8),I=[];R.forEach((p,i)=>{const a=R[max(0,i-1)],b=R[min(R.length-1,i+1)],g=(b[2]-a[2])/(hypot(b[0]-a[0],b[1]-a[1])||1);CU.forEach(([u,y],k)=>{const L=hypot(1,g);f.set([p[0]-p[4]*u,p[2]+y+.012,p[1]+p[3]*u,-g*p[3]/L,1/L,-g*p[4]/L,u,i*SP],(i*K+k)*8)});if(i<R.length-1)for(let k=0;k<K-1;k++){const q=i*K+k;I.push(q,q+K,q+1,q+1,q+K,q+K+1)}});
 const v=gl.createVertexArray();gl.bindVertexArray(v);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,f,gl.STATIC_DRAW);for(const[l,n,o]of[[0,3,0],[2,3,12],[4,2,24]]){gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,gl.FLOAT,false,32,o)}gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(I),gl.STATIC_DRAW);gl.bindVertexArray(null);return strip={v,k:(K-1)*6}}
/* pieces of the strip that lie within reach */
function pieces(x,z,far){const o=[],st=20;let a=-1;for(let i=0;i<R.length-1;i+=st){const p=R[min(i+10,R.length-1)],n=hypot(p[0]-x,p[1]-z)<far;if(n&&a<0)a=i;if(!n&&a>=0){o.push([a,i-a]);a=-1}}if(a>=0)o.push([a,R.length-1-a]);return o}
/* ---- what stands there: name -> rows of 14 numbers' worth (place, turn, size, tint) ---- */
function plant(HAVE){let q=4711;const r=()=>(q=(q*16807)%2147483647)/2147483647,O={},add=(n,x,y,z,h=0,s=1,ca=[170,170,170],cb=[170,170,170],p=0)=>{if(HAVE(n))(O[n]=O[n]||[]).push([x,y,z,h,s,ca,cb,p])};
 const tone=()=>{const a=.80+r()*.34,b=r();return[170*a*(1+.10*b),170*a,170*a*(.84+.14*r())].map(v=>min(255,v|0))};
 const pick=L=>L[floor(r()*L.length)],on=(n,x,z,h,s,c,b)=>add(n,x,H(x,z)-.06,z,h,s,c||tone(),b);
 /* forest over the hills: thick by the road, thinner where nobody looks closely */
 const T0=['gorj0','gorj1','rain0','rain1','rain2','mango0','mango1','mango2','gorj0','bamb0','bamb1'],slope=(x,z)=>hypot(H(x+3,z)-H(x-3,z),H(x,z+3)-H(x,z-3))/6;
 for(let j=-6000;j<-600;j+=11)for(let i=7560;i<11000;i+=11){const x=i+r()*11,z=j+r()*11,k=r(),d=bil(gD,x,z);if(d>240)continue;const e=road(x,z).d;if(e<10.500||k>(d<46?.92:d<110?.42:.22)||pad(x,z,1.12))continue;if(slope(x,z)>1.15)continue;if(z>-690&&x<7900)continue;const jum=vn(x/120+5,z/120)>.70&&d>30;if(jum&&r()<.8){if(r()<.5)on('banana',x,z,r()*6,1+r()*.4);continue}on(pick(T0),x,z,r()*6.283,.78+r()*.55)}
 for(let i=0;i<R.length;i+=1){const p=R[i];if(p[1]>-640)continue;for(const s of[-1,1])for(let k=0;k<4;k++){const u=s*(8.300+r()*(k<2?3:11)),x=p[0]-p[4]*u+(r()-.5)*4,z=p[1]+p[3]*u+(r()-.5)*4;if(road(x,z).d<(k<2?7.600:8.800)||pad(x,z))continue;const n=r();on(n<.30?'fern0':n<.52?'fern1':n<.72?'gras2':n<.86?'sh_green':n<.95?'banana':'sh_gold',x,z,r()*6,n<.52?1.1+r()*1.1:.8+r()*.6)}}
 /* Himchari: the wooded slopes above the shore road */
 for(let j=-520;j<-132;j+=13)for(let i=6330;i<7900;i+=13){const x=i+r()*13,z=j+r()*13;if(r()>(z>-300?.62:.30)||road(x,z).d<13||slope(x,z)>1.2)continue;on(pick(['rain0','rain1','mango0','mango2','gorj0','bamb0','jhau1','palm0']),x,z,r()*6.283,.8+r()*.45)}
 for(let i=0;i<460;i++){const x=6300+r()*1500,z=-132-r()*26;if(road(x,z).d<9)continue;on(pick(['fern0','gras2','sh_green','banana','sh_pink']),x,z,r()*6,.9+r()*.6)}
 /* the shore: casuarinas and palms on the seaward side, parasols on the sand */
 for(let x=4080;x<7700;x+=7.500){if(x>4430&&x<4975)continue;for(let k=0;k<2;k++)if(r()<.62)on(pick(['jhau0','jhau1','jhau2','jhau0','palm1']),x+r()*6,-102+k*10+r()*7,r()*6,.8+r()*.4)}
 for(let x=5330;x<6130;x+=9.500)for(let k=0;k<2;k++)if(r()<.7){const z=-34-k*9;on('umbrella',x+r()*2,z,r()*6,1,pick([[200,52,40],[230,180,40],[40,110,180],[60,150,90]]));on('lounger',x+1.3,z+.6,PI/2+(r()-.5)*.2,1);on('lounger',x-1.1,z+.6,PI/2+(r()-.5)*.2,1)}
 /* Cox's Bazar: hotels in two rows behind the road, stalls before them */
 const HO=['hot0','high1','hot2','high3','hot1','high0','hot3','high2'],CO=[[200,186,160],[186,196,204],[206,176,140],[178,200,186],[210,204,196]];let k=0;for(let x=5230;x<6200;x+=46){if(abs(x-5700)<30)continue;add(HO[k%8],x,4,-172-6*r(),0,1,pick(CO),pick(CO));if(k%2)add(HO[(k*3+2)%8],x+18,4,-246-8*r(),0,1,pick(CO),pick(CO));k++}
 for(let x=5215;x<6210;x+=8.500)if(abs(x-5700)>16&&r()<.74)add('tshop'+floor(r()*12),x,4,-136,0,1,pick(CO),pick(CO));
 for(let x=4990;x<6230;x+=38){add('lamp_solar',x,4,-128.500,0,1);if(x%3)on('palm'+floor(r()*3),x+19,-128,r()*6,.9)}
 for(let i=0;i<120;i++){const x=4990+r()*1240,z=-300-r()*420;add(pick(['nh0','nh1','nh3','hs2','nh2']),x,4,z,(floor(r()*4))*PI/2,1,pick(CO),pick(CO));on(pick(['mango0','rain1','palm1','banana']),x+13+r()*4,z+r()*8,r()*6)}
 for(let i=0;i<9;i++)add('samp',5300+i*86+r()*30,base(-20)-.02,-19-r()*8,.3+r()*.7,1,pick([[190,60,44],[40,90,150],[210,160,40],[50,130,90]]),[190,170,130]);
 add('wat',4700,.10,-1600,0,1,undefined,undefined,'river');
 for(let x=BR[0];x<BR[1]-1;x+=20){const a=road(x,-118).y,b=road(x+20,-118).y;add('cbr',x+10,(a+b)/2-.09,-118,PI/2,1,undefined,undefined,-Math.asin((b-a)/20))}
 /* guard posts on the outer side of the hill road, stones every kilometre, signs before the bends */
 for(let i=0;i<R.length-1;i++){const p=R[i];if(p[1]>-800)continue;for(const s of[-1,1]){const at=u=>[p[0]-p[4]*u*s,p[1]+p[3]*u*s],[x,z]=at(6.300),[a,b]=at(24);if(road(x,z).d<6||pad(x,z,1.02))continue;if(H(a,b)<p[2]-2.6){const k=(i+(s>0?37:0))%86;if(abs(p[5])>.022)add('gwal',x,p[2]-.05,z,atan2(-p[4],p[3]),1,undefined,undefined,0);else if(k<30)add('bfen',x,H(x,z)-.02,z,atan2(-p[4],p[3]),1);else if(k%4===1)add('mpost',x,H(x,z)-.02,z,0,1)}}}
 /* bare rock where the road is cut into the slope */
 for(let i=3;i<R.length-3;i+=1){const p=R[i];if(p[1]>-860)continue;for(const s of[-1,1]){const at=u=>[p[0]-p[4]*u*s,p[1]+p[3]*u*s],[a,b]=at(23);if(H(a,b)<p[2]+2.6||vn(i/9+s*40,3.7)<.47||r()<.38)continue;const u=9.6+r()*3.2,[x,z]=at(u);if(road(x,z).d<9||pad(x,z,1.05))continue;const n=r(),sc=.75+r()*.65;add(n<.5?'rock0':n<.82?'rock1':'rock2',x,H(x,z)-.35*sc,z,atan2(-p[4],p[3])+(r()-.5)*.7+(r()<.5?PI:0),sc);if(r()<.7){const[e,f]=at(8.500+r());add('rock2',e,H(e,f)-.12,f,r()*6.283,.5+r()*.6)}}}
 for(let i=250;i<R.length;i+=250){const p=R[i],u=6.900;if(!isB(i))add('kms',p[0]+p[4]*u,p[2],p[1]-p[3]*u,atan2(-p[3],-p[4]),1)}
 for(let i=30,l=-99;i<R.length-30;i++){const p=R[i];if(p[1]>-700||i-l<70||abs(R[i+14][5])<.018)continue;l=i;add('zwar',p[0]+p[4]*6.700,p[2],p[1]-p[3]*6.700,atan2(-p[3],-p[4]),1)}
 /* the places */
 for(const p of PLACES)if(p.b){const[x,z,h]=p.b;add('zh_'+p.k,x,H(x,z),z,h,1)}
 const hut=(x,z,h,s=1)=>on('mhut',x,z,h,s,[190,170,140]);
 for(let i=0;i<9;i++){const a=i*.62+.4,p=PAD[0];hut(p[0]-34+(i%5)*17,p[1]-30-(i>4?18:0),0);}for(let i=0;i<6;i++)add('tshop'+(i*2%12),7950+i*8.500,9,-706,0,1,pick(CO),pick(CO));
 for(const p of PAD.slice(1)){add('hview',p[0]-p[2]*.45,p[3],p[1]-p[2]*.38,0,1);for(let a=0;a<6.283;a+=3/p[2]){const x=p[0]+cos(a)*p[2]*.95,z=p[1]+sin(a)*p[2]*.95;if(road(x,z).d>8&&H(p[0]+cos(a)*p[2]*1.7,p[1]+sin(a)*p[2]*1.7)<p[3]-2)add('gwal',x,p[3]-.05,z,atan2(-cos(a),-sin(a)),1)}for(let i=0;i<4;i++)add('bench',p[0]-6+i*4,p[3],p[1]-p[2]*.72,PI,1)}
 for(let i=0;i<4;i++){const p=PAD[4];hut(p[0]+20+(i%2)*13,p[1]+8+floor(i/2)*14,PI/2)}for(let i=0;i<3;i++){const p=PAD[3];hut(p[0]+22,p[1]-12+i*13,-PI/2)}
 for(let i=0;i<R.length;i+=90){const p=R[i];if(p[1]>-900||r()<.35)continue;const s=r()<.5?-1:1;for(let k=0;k<3;k++){const u=s*(17+r()*5+k*4),x=p[0]-p[4]*u+p[3]*(k*11-11),z=p[1]+p[3]*u+p[4]*(k*11-11);if(road(x,z).d>13&&slope(x,z)<.55)hut(x,z,atan2(p[4]*s,-p[3]*s),.95)}}
 add('wfal',8908,H(8908,-2262),-2262,0,1);
 return O}
const PLACES=[
 {k:'nodi',n:'নদীর সেতু',x:4425,z:-112,s:'কক্সবাজারের পথে',i:'এই লম্বা সেতু পার হলেই কক্সবাজার। মাঝখান থেকে সাগরের মোহনা দেখা যায়।',c:'#0a6e8c',b:[4418,-109,-PI/2]},
 {k:'coxs',n:'কক্সবাজার সৈকত',x:5700,z:-70,s:'লম্বা বালুর সৈকত',i:'এক পাশে হোটেলের সারি, অন্য পাশে সাগর। বালুতে সাম্পান নৌকা আর ছাতা।',c:'#d2641e',b:[5690,-108,-PI/2]},
 {k:'himc',n:'হিমছড়ি',x:6700,z:-108,s:'পাহাড় আর সাগরের মাঝের রাস্তা',i:'বাঁয়ে সবুজ পাহাড়, ডানে সাগর। মেরিন ড্রাইভ এখানে একটু উঁচু-নিচু।',c:'#28783c',b:[6650,-108,-PI/2]},
 {k:'band',n:'বান্দরবান বাজার',x:7992,z:-725,s:'পাহাড়ে ওঠার শুরু',i:'এখান থেকে আঁকাবাঁকা রাস্তা পাহাড়ে উঠেছে। আস্তে চালান।',c:'#965a1e',b:[7975,-716,PI]},
 {k:'nila',n:'নীলাচল',x:8232,z:-1715,s:'মেঘের কাছাকাছি চূড়া',i:'এই উচ্চতায় মেঘ রাস্তার গা ছুঁয়ে যায়।',c:'#0a5a96',b:[8262,-1705,-PI/2]},
 {k:'shoi',n:'শৈলপ্রপাত',x:8885,z:-2215,s:'পাহাড়ি ঝর্ণা',i:'রাস্তার পাশেই পাথরের গা বেয়ে ঝর্ণা নেমেছে।',c:'#0f7f8c',b:[8872,-2204,PI]},
 {k:'chim',n:'চিম্বুক পাহাড়',x:9062,z:-3110,s:'মেঘের উপরের রাস্তা',i:'এখান থেকে নিচে তাকালে মেঘের সাগর দেখা যায়।',c:'#5a3c8c',b:[9088,-3098,-PI/2]},
 {k:'ngir',n:'নীলগিরি',x:10078,z:-4070,s:'রাস্তার শেষ চূড়া',i:'সবচেয়ে উঁচু জায়গা। ভোরে আর বিকেলে মেঘ নিচে জমে থাকে।',c:'#1e468c',b:[10100,-4050,-PI/2]}];
/* ---- a picture of the land from above, made a few rows at a time ---- */
const MP={x:4100,z:-5400,w:7000,h:5800,s:.15};let mpC=null,mpR=0,mpI=null;const mw=350,mh=290;
function map(rows){if(!mpC){mpC=document.createElement('canvas');mpC.width=mw;mpC.height=mh;mpI=mpC.getContext('2d').createImageData(mw,mh)}if(mpR>=mh)return MP.img;
 for(let e=min(mh,mpR+rows);mpR<e;mpR++)for(let i=0;i<mw;i++){const x=MP.x+i*20,z=MP.z+mpR*20,h=x>X0?H(x,z):base(z),g=x>X0?h-H(min(x+20,1e5),z+14):0,o=(mpR*mw+i)*4;let c;if(h<0||z>0)c=[66,160,196];else if(z>-85)c=[242,222,168];else{const t=cl(h/240,0,1),s=cl(1-g*.022,.62,1.3);c=[mix(140,206,t)*s,mix(188,196,t)*s,mix(104,150,t)*s]}mpI.data.set([...c.map(v=>cl(v,0,255)),255],o)}
 if(mpR<mh)return null;mpC.getContext('2d').putImageData(mpI,0,0);const c=document.createElement('canvas');c.width=MP.w*MP.s;c.height=MP.h*MP.s;const x=c.getContext('2d');x.imageSmoothingEnabled=true;x.imageSmoothingQuality='high';x.drawImage(mpC,0,0,c.width,c.height);x.lineJoin=x.lineCap='round';for(const[w,k]of[[7,'#fff8e0'],[4,'#d2641e']]){x.lineWidth=w;x.strokeStyle=k;x.beginPath();R.forEach((p,i)=>{if(i%3===0||i===R.length-1)x.lineTo((p[0]-MP.x)*MP.s,(p[1]-MP.z)*MP.s)});x.stroke()}return MP.img=c}
/* ---- drifting clouds: banks in the valleys, wisps across the road, great heaps overhead ---- */
const PF=[];{let q=99;const r=()=>(q=(q*16807)%2147483647)/2147483647;
 for(let i=0;i<R.length;i+=9){const p=R[i];if(p[1]>-1200||p[2]<84)continue;for(let k=0;k<2;k++){const u=(r()<.5?-1:1)*(26+r()*210),x=p[0]-p[4]*u,z=p[1]+p[3]*u;PF.push([x,cl(p[2]+(r()-.62)*46,104,190),z,34+r()*60,r()*99,.55+r()*.45])}if(p[2]>104&&p[2]<172&&r()<.34)PF.push([p[0],p[2]+4+r()*6,p[1],20+r()*16,r()*99,.40])}
 /* billows standing up out of the sea of cloud, over the deep valleys */
 for(let i=0;i<30;i++)for(let j=0;j<34;j++){const x=7750+i*125+(r()-.5)*110,z=-1250-j*125+(r()-.5)*110,s=46+r()*62;if(H(x,z)<112&&r()<.8)PF.push([x,143+s*.16*r(),z,s,r()*99,.80])}
 for(let i=0;i<150;i++)PF.push([4600+r()*7000,340+r()*170,-5800+r()*6200,130+r()*170,r()*99,.72])}
function puffs(eye,t,far,N){const L=[];for(const p of PF){const x=p[0]+26*sin(t*.018+p[4]),z=p[2]+22*cos(t*.015+p[4]*1.7),y=p[1]+3*sin(t*.03+p[4]),d=hypot(x-eye[0],y-eye[1],z-eye[2]);if(d<(p[1]>300?5200:p[5]===.8?(eye[1]>125?far*1.5:0):far))L.push([d,x,y,z,p[3],p[4],p[5]])}L.sort((a,b)=>a[0]-b[0]);L.length=min(L.length,N);return L.reverse()}
return{H,road,deck,wall,pad,R,LEN,SP,X0,BR,PAD,land,ribbon,pieces,plant,PLACES,map,MP,puffs,isB,vn}})();

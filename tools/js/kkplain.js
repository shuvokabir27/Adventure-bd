/* an earthen way is never even: long swells, short bumps, now one side higher and now the other */
const bmp=(W,w,s,q)=>{if(W.k!==2||W.c>4)return 0;const f=min(1,s/10,(W.L-s)/10);if(f<=0)return 0;return f*(W.c===3?.115:.14)*(1+.55*sin(s*.37+w*1.7)+.45*sin(s*.93+w*.61)+.38*q*sin(s*.61+w*2.3))};
function plain(W,w,a,b,F,I){const hw=W.w+.55,K=CU.length,b0=F.length/8,lf=lift(W),ku=[3.72,3.05,1.95,3.72,3.3][W.k]/hw,ko=[0,40,120,-40,200][W.k];let n=0;
 const row=(x,z,y,dx,dz,g,pb,cv,s)=>{const Lg=hypot(1,g);CU.forEach(([c,yy],m)=>{const u=c*hw;F.push(x-dz*u,y+(pb?max(yy,-.02):yy)*(W.k===2?.5:1)+lf-cv+(pb?0:bmp(W,w,s,c)),z+dx*u,-g*dx/Lg,1/Lg,-g*dz/Lg,(pb?cl(u*ku,-3.38,3.38):u*ku)+ko,s)});n++};
 for(let i=a;i<=b;i++){const p=max(W.o,i-1),q=min(W.o+W.n-1,i+1),g=(PY[q]-PY[p])/(hypot(PX[q]-PX[p],PZ[q]-PZ[p])||1);let cv=0;if(W.c>0&&!PB[i]&&(i-W.o<6||W.o+W.n-1-i<6)){const r=road(PX[i],PZ[i],W.c-1,w);if(r.w>=0&&r.e<1.2)cv=.13}
  row(PX[i],PZ[i],PY[i],DX[i],DZ[i],g,PB[i],cv,PS[i]);if(i<b&&W.k===2&&W.c<5&&!(PB[i]&&PB[i+1])){const m=ceil((PS[i+1]-PS[i])/2.7);for(let k=1;k<m;k++){const t=k/m,x=mix(DX[i],DX[i+1],t),z=mix(DZ[i],DZ[i+1],t),l=hypot(x,z)||1;row(mix(PX[i],PX[i+1],t),mix(PZ[i],PZ[i+1],t),mix(PY[i],PY[i+1],t),x/l,z/l,g,0,0,mix(PS[i],PS[i+1],t))}}}
 for(let i=0;i<n-1;i++)for(let m=0;m<K-1;m++){const q=b0+i*K+m;I.push(q,q+K,q+1,q+1,q+K,q+K+1)}}

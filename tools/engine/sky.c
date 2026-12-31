// physically-inspired sky + raymarched cumulus -> equirect float RGB (upper hemisphere)
#include <math.h>
#include <stdint.h>
typedef float f;
static inline f h3(int x,int y,int z){uint32_t n=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffffff)/16777216.f;}
static f vn(f x,f y,f z){int i=floorf(x),j=floorf(y),k=floorf(z);x-=i;y-=j;z-=k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
 #define L(a,b,t) ((a)+((b)-(a))*(t))
 return L(L(L(h3(i,j,k),h3(i+1,j,k),x),L(h3(i,j+1,k),h3(i+1,j+1,k),x),y),L(L(h3(i,j,k+1),h3(i+1,j,k+1),x),L(h3(i,j+1,k+1),h3(i+1,j+1,k+1),x),y),z);}
static f fbm(f x,f y,f z,int o){f a=.5,s=0;while(o--){s+=a*vn(x,y,z);x=x*2.03f+3.1f;y=y*2.03f+1.7f;z=z*2.03f+5.3f;a*=.5f;}return s;}
static f clampf(f x,f a,f b){return x<a?a:x>b?b:x;}
static f sst(f a,f b,f x){x=clampf((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static f dens(f x,f y,f z,f cov,f seed,int o){ // y in 0..1 through the layer
  f big=fbm(x*.22f+seed,seed,z*.22f,3);
  f n=fbm(x*.9f+seed,y*1.6f,z*.9f,o);
  f shape=sst(0,.12f,y)*sst(1.0f,.35f,y);
  f d=(n+.55f*(big-.44f))-(1.f-cov)*.62f-.17f*y;
  return clampf(d*shape*7.f,0,1);
}
void sky(f*out,int W,int H,const f*sun,const f*sunc,const f*zen,const f*hor,const f*glow,const f*cl_lit,const f*cl_dark,f cov,f seed,f cirrus,int y0,int y1){
 for(int j=y0;j<y1;j++)for(int i=0;i<W;i++){
  f az=(i+.5f)/W*6.2831853f-3.14159265f, v=(j+.5f)/H, el=v*v*1.5707963f; // finer near the horizon
  f ce=cosf(el),d[3]={sinf(az)*ce,sinf(el),cosf(az)*ce};
  f mu=d[0]*sun[0]+d[1]*sun[1]+d[2]*sun[2];f mp=mu>0?mu:0;
  f k=powf(1.f-d[1],3.2f);f c[3];
  f az2=(d[0]*sun[0]+d[2]*sun[2])/(sqrtf(sun[0]*sun[0]+sun[2]*sun[2])*ce+1e-4f);
  f gl=powf(clampf(.5f+.5f*az2,0,1),3)*powf(1.f-d[1],7)+.55f*powf(mp,7)+.6f*powf(mp,40);
  for(int q=0;q<3;q++)c[q]=zen[q]*(1-k)+hor[q]*k+glow[q]*gl;
  // cirrus
  if(cirrus>0&&d[1]>.02f){f px=d[0]/(d[1]+.12f),pz=d[2]/(d[1]+.12f);f w=fbm(px*.8f+seed*2,pz*2.6f,seed+fbm(px,pz,1,3)*1.5f,5);
    f a=sst(.50f,.80f,w)*cirrus*sst(.02f,.2f,d[1]);for(int q=0;q<3;q++)c[q]=c[q]*(1-a)+(cl_lit[q]*.8f+glow[q]*gl*.7f)*a;}
  // cumulus slab 1.0..1.75 km (units km*1)
  if(d[1]>.012f){
   f t0=1.1f/(d[1]+.012f),t1=1.95f/(d[1]+.012f);int N=46;f dt=(t1-t0)/N,T=1,L=0;f acc[3]={0,0,0};
   f jit=h3(i,j,7);
   if(t0<34)for(int s=0;s<N&&T>.02f;s++){f t=t0+(s+jit)*dt;f x=d[0]*t,z=d[2]*t,y=(t*(d[1]+.012f)-1.1f)/.85f;
     f e=dens(x,y,z,cov,seed,5);if(e<=.003f)continue;
     f tau=0;for(int m=1;m<=5;m++){f r=.07f*m*m*.6f;tau+=dens(x+sun[0]*r,y+(sun[1]+.05f)*r/.85f,z+sun[2]*r,cov,seed,3)*r;}
     f li=expf(-tau*5.5f)*.85f+.15f*expf(-tau*1.0f);f pw=1-expf(-e*6.f);li*=.55f+.45f*pw;
     f ph=.75f+1.5f*powf(mp,12);f a=1-expf(-e*dt*9.f/(1+t0*.04f));
     f hz=expf(-t*.055f);
     for(int q=0;q<3;q++){f cc=cl_dark[q]*(.65f+.35f*y)+cl_lit[q]*li*ph;cc=cc*hz+c[q]*(1-hz);acc[q]+=T*a*cc;}
     T*=1-a;}
   for(int q=0;q<3;q++)c[q]=acc[q]+c[q]*T;
  }
  for(int q=0;q<3;q++)out[(j*W+i)*3+q]=c[q];
 }}

# Realistic coastal-town engine (moderngl + llvmpipe). metres, x=east, y=up, z=south (sea at +z).
import numpy as np,moderngl,math,cv2
B='/home/claude/k/bake/'
S=1920
VS="""#version 330
in vec3 pos;in vec3 nrm;in vec2 uv;in vec3 col;in vec3 msa;in vec3 pos2;in vec3 nrm2;
in vec4 i0;in vec4 i1;in vec4 i2;in vec4 ca;in vec4 cb;
uniform mat4 VP;uniform float time;uniform float mirror;uniform float wind;
out vec3 wp;out vec3 wn;out vec2 vuv;out vec3 vc;flat out ivec2 ms;out float ao;flat out vec4 vb;flat out vec3 va;out vec3 lp;
void main(){
 vec3 p=mix(pos,pos2,cb.a),n=mix(nrm,nrm2,cb.a);int m=int(msa.x+.5),sl=int(msa.y+.5);
 lp=p;if(m==4){float a=time*1.7+i0.w*.21+i2.w*.17;float k=wind*p.y*p.y*.0011*(1.+.6*sin(a*.37));p.x+=k*sin(a)+wind*.018*sin(a*3.1+p.z*2.);p.z+=k*.6*cos(a*.8);p.y+=wind*.02*sin(a*2.6+p.x*2.);}
 vec4 q=vec4(p,1);wp=vec3(dot(i0,q),dot(i1,q),dot(i2,q));
 wn=vec3(dot(i0.xyz,n),dot(i1.xyz,n),dot(i2.xyz,n));
 vuv=uv;ao=msa.z;ms=ivec2(m,sl);vb=cb;va=ca.rgb;
 vc=col;if(m==4)vc*=ca.rgb;else if(sl==1)vc*=ca.rgb;else if(sl==2)vc*=cb.rgb;else if(sl==3)vc*=vec3(.80,.585,.44)*(.70+.45*ca.a);else if(sl==4)vc*=mix(cb.rgb,vec3(.95,.85,.6),.45);
 vec3 w=wp;if(mirror>.5)w.y=-w.y;gl_Position=VP*vec4(w,1);
}"""
COMMON="""
uniform sampler2D nz;uniform sampler2DArray tx;uniform sampler2D skyT;uniform float time;uniform vec3 eye;uniform vec3 sunD;uniform vec3 sunC;uniform vec3 ambZ;uniform vec3 ambH;uniform vec3 ambG;
uniform vec3 fogC;uniform vec3 glowC;uniform float fogD;uniform float night;uniform float wet;
vec3 skyc(vec3 d,float l){float e=asin(clamp(d.y,0.,1.));return textureLod(skyT,vec2(atan(d.x,d.z)/6.2831853+.5,sqrt(e/1.5707963)),l).rgb;}
vec3 fog(vec3 c,vec3 w){vec3 d=w-eye;float L=length(d);d/=L;float s=max(dot(d,sunD),0.);return mix(c,fogC+glowC*pow(s,6.)*.6,1.-exp(-L*fogD));}
"""
SHAD="""
uniform sampler2DShadow shT;uniform mat4 LVP;
float shadow(vec3 p,vec3 n){vec3 c=(LVP*vec4(p+n*.06+sunD*.05,1)).xyz*.5+.5;if(c.x<.002||c.x>.998||c.y<.002||c.y>.998||c.z>1.)return 1.;
 const float o=.8/4096.;float b=.00035;return .25*(texture(shT,vec3(c.xy+vec2(-o,-o*.4),c.z-b))+texture(shT,vec3(c.xy+vec2(o*.4,-o),c.z-b))+texture(shT,vec3(c.xy+vec2(o,o*.4),c.z-b))+texture(shT,vec3(c.xy+vec2(-o*.4,o),c.z-b)));}
uniform int nL;uniform vec4 LP[14];uniform vec3 LC[14];
vec3 lamps(vec3 p,vec3 n){vec3 s=vec3(0);for(int i=0;i<nL;i++){vec3 d=LP[i].xyz-p;float r=dot(d,d);float k=max(dot(n,d)/sqrt(r),0.)*.8+.2;s+=LC[i]*k*LP[i].w/(4.+r);}return s;}
"""
GROUND=open('/home/claude/k/src/ground.glsl').read()
FS="""#version 330
in vec3 wp;in vec3 wn;in vec2 vuv;in vec3 vc;flat in ivec2 ms;in float ao;flat in vec4 vb;flat in vec3 va;in vec3 lp;
uniform float mirror;uniform sampler2DArray fol;uniform sampler2D sgn;uniform sampler2D scr;uniform float cutY;uniform int zone;uniform float gmod;
out vec4 o;
"""+COMMON+SHAD+GROUND+"""
vec3 bump(vec3 N,float h,float k){vec3 dx=dFdx(wp),dy=dFdy(wp);float hx=dFdx(h),hy=dFdy(h);vec3 r1=cross(dy,N),r2=cross(N,dx);float d=dot(dx,r1);vec3 g=sign(d)*(hx*r1+hy*r2);return normalize(abs(d)*N-g*k);}
vec3 lin(vec3 c){return c*c*(.18+.82*c)+.0;}
void main(){
 if(mirror>.5&&wp.y<.02)discard;
 int m=ms.x;vec3 N=normalize(wn);vec3 V=normalize(eye-wp);float dist=length(eye-wp);
 bool ff=gl_FrontFacing;if(mirror>.5)ff=!ff;
 vec3 al=vc;float sp=.0,gl=20.,rf=0.,A=ao,tr=0.,wrap=0.;vec3 em=vec3(0);
 if(m==0){float w2=0.;vec3 nn=N;float hh=0.;al=ground(wp,sp,gl,rf,hh);if(dist<70.)N=bump(N,hh,.05*(1.-dist/70.));}
 else if(m==4){vec4 t=texture(fol,vec3(vuv,float(ms.y)));if(t.a<.5)discard;al*=t.rgb;if(dot(N,V)<0.)N=mix(N,-N,.35);N=normalize(N+vec3(0,.25,0));tr=.55;wrap=.35;sp=.025;gl=14.;}
 else{
  if(dot(N,V)<0.&&m!=12)N=-N;
  if(m==1||m==22){vec4 t=texture(tx,vec3((abs(N.y)>.7?wp.xz:vec2(wp.x+wp.z,wp.y))*.22,3.));al*=t.rgb*1.22;sp=.05;
    if(m==22){float g=texture(nz,vec2(wp.x+wp.z,wp.y*.12)*.05).r;al*=.62+.55*g;}}
  else if(m==2){ // window glass
    vec3 R=reflect(-V,N);R.y=abs(R.y);vec3 sk=skyc(R,3.);float f=.10+.80*pow(1.-max(dot(N,V),0.),4.);
    float h=fract(sin(dot(floor(wp/vec3(3.4,3.2,3.4)+.01),vec3(12.98,78.23,37.7)))*43758.5);
    vec3 cur=mix(vec3(.20,.27,.31),mix(vec3(.62,.55,.44),vec3(.55,.60,.62),h),step(.55,fract(h*7.3))*.7);
    al=cur*vc*.8;sp=.0;rf=0.;em=sk*f*.85;gl=200.;sp=.9;
    if(night>0.){float on=step(.42,fract(h*13.7));em=mix(em,em*.4+on*mix(vec3(1.5,.92,.42),vec3(1.2,1.05,.8),fract(h*5.))*.95,night);}}
  else if(m==3){sp=.7;gl=60.;rf=.16;}
  else if(m==5){vec4 t=texture(tx,vec3(vuv*.6,4.));al*=mix(vec3(dot(t.rgb,vec3(.4,.45,.15))),t.rgb,.45)*1.42;N=dist<40.?bump(N,t.a,.02):N;sp=.08;}
  else if(m==6){vec4 t=texture(tx,vec3(vuv*.5,5.));al*=mix(vec3(dot(t.rgb,vec3(.4,.45,.15))),t.rgb,.55)*1.25;N=dist<40.?bump(N,t.a,.05):N;}
  else if(m==7){vec4 t=texture(tx,vec3((abs(N.y)>.7?wp.xz:vec2(wp.x+wp.z,wp.y))*.45,6.));al*=t.rgb*1.25;N=dist<30.?bump(N,t.a,.012):N;sp=.06;}
  else if(m==8){em=lin(vc)*2.2;al=vc*.2;}
  else if(m==9){vec4 t=texture(sgn,vuv);if(t.a<.4)discard;al=t.rgb*vc;em=lin(t.rgb)*(.10+.9*night);}
  else if(m==10){vec4 t=texture(tx,vec3(vuv*.35,7.));al*=t.rgb*1.6;N=dist<50.?bump(N,t.a,.06):N;}
  else if(m==12){vec2 wq=abs(N.y)>.4?wp.xz:vuv;float a=texture(nz,wq*.12+time*.02).r-texture(nz,wq*.12+.03-time*.016).r;N=normalize(vec3(a*.7,1.,a*.5));al=vec3(.10,.42,.50);rf=.5;sp=1.5;gl=200.;}
  else if(m==13){float r=sin(vuv.x*6.2832*3.);al*=.86+.14*r;N=dist<60.?normalize(N+dFdx(wp)*0.):N;sp=.12;}
  else if(m==14){vec2 g=abs(fract(vuv*vec2(6.,10.))-.5);float l=step(.46,max(g.x,g.y));al=mix(vec3(.05,.10,.30),vec3(.62,.66,.72),l*.7);sp=.8;gl=90.;rf=.22;}
  else if(m==15){em=lin(vc)*night*5.;al=vc*.9;}
  else if(m==16){sp=1.2;gl=36.;rf=.34;al*=vec3(1.05);}
  else if(m==17){vec4 t=texture(scr,vuv);em=lin(t.rgb)*1.35;al=vec3(.02);sp=.3;gl=80.;}
  else if(m==18){vec4 t=texture(tx,vec3(wp.xz*.2,1.));al*=t.rgb*1.45;}
  else if(m==19){ // distant building facade
    if(abs(N.y)<.5){vec2 f=vuv/vec2(3.4,3.2);vec2 q=fract(f);float w=step(.2,q.x)*step(q.x,.8)*step(.28,q.y)*step(q.y,.82);float h=fract(sin(dot(floor(f)+va.xy*9.,vec2(12.9,78.2)))*43758.5);
      float b=step(q.y,.12);al*=1.-.18*b;vec3 g=vec3(.20,.30,.38)+.18*h;al=mix(al,g,w);sp=w*.5;gl=90.;if(night>0.)em=night*w*step(.5,h)*vec3(1.4,.85,.4)*.8;}}
  else if(m==20){sp=.03;tr=.10;wrap=.15;float q=texture(nz,vuv*1.7).r;if(ms.y!=3&&ms.y!=0&&dist<25.)al*=.86+.28*q;
    if(ms.y==2&&ao<.985&&vb.r+vb.g+vb.b<2.6&&dist<30.){float s=step(.90,fract(vuv.y*5.5));al=mix(al,vec3(.92,.74,.28),s*.55*step(.5,fract(vb.r*17.)));}}
  else if(m==21){vec2 q=floor(vuv);float c=mod(q.x+q.y,2.);al=mix(vc,vec3(.95),c);}
  else if(m==23){sp=.35;gl=30.;}
 }
 if(m!=0)al=lin(al);
 float NL=dot(N,sunD);float d=clamp((NL+wrap)/(1.+wrap),0.,1.);
 float sh=(NL>-wrap||tr>0.)?shadow(wp,normalize(wn)*(ff?1.:-1.)):0.;
 vec3 am=N.y>0.?mix(ambH,ambZ,N.y):mix(ambH,ambG,-N.y);
 if(m!=0&&m!=4)am*=.62+.38*smoothstep(0.,1.6,lp.y+.3);
 vec3 c=al*(sunC*d*sh+am*A);
 if(tr>0.)c+=al*vec3(1.15,1.1,.5)*sunC*tr*sh*max(-NL,0.)*(m==4?1.:.4);
 if(nL>0)c+=al*lamps(wp,N);
 if(wet>0.&&N.y>.5&&m!=4){c*=1.-.35*wet;rf=max(rf,.30*wet);}
 if(sp>0.){vec3 H=normalize(sunD+V);c+=sunC*sh*sp*pow(max(dot(N,H),0.),gl)*step(0.,NL);}
 if(rf>0.){vec3 R=reflect(-V,N);R.y=abs(R.y);float f=rf+(1.-rf)*.75*pow(1.-max(dot(N,V),0.),5.);vec3 rc=skyc(R,m==0?4.:2.5);c=mix(c,rc*(m==16?al*2.4+.05:vec3(1.)),clamp(f,0.,1.));}
 c+=em;c=fog(c,wp);
 o=vec4(c,dist);
}"""
SHV="""#version 330
in vec3 pos;in vec2 uv;in vec3 msa;in vec3 pos2;in vec4 i0;in vec4 i1;in vec4 i2;in vec4 cb;uniform mat4 VP;out vec2 vuv;flat out ivec2 ms;
void main(){vec4 q=vec4(mix(pos,pos2,cb.a),1);vuv=uv;ms=ivec2(msa.xy+.5);gl_Position=VP*vec4(dot(i0,q),dot(i1,q),dot(i2,q),1);}"""
SHF="""#version 330
in vec2 vuv;flat in ivec2 ms;uniform sampler2DArray fol;void main(){if(ms.x==4&&textureLod(fol,vec3(vuv,float(ms.y)),1.5).a<.45)discard;}"""
SKV="#version 330\nin vec2 p;out vec2 q;void main(){q=p;gl_Position=vec4(p,.99999,1);}"
SKF="""#version 330
in vec2 q;uniform mat4 iVP;uniform float mirror;uniform float cshift;out vec4 o;"""+COMMON+"""
void main(){vec4 a=iVP*vec4(q,1,1);vec3 d=normalize(a.xyz/a.w-eye);if(mirror>.5)d.y=-d.y;float e=asin(clamp(d.y,0.,1.));
 vec3 c=textureLod(skyT,vec2(fract(atan(d.x,d.z)/6.2831853+.5+cshift),sqrt(e/1.5707963)),0.).rgb;
 float s=max(dot(d,sunD),0.);c+=sunC*(1.-night)*(smoothstep(.99982,.99990,s)*6.+pow(s,900.)*.9+pow(s,90.)*.10);
 c=mix(c,fogC+glowC*pow(s,6.)*.6,exp(-max(d.y,0.)*26.)*.75);o=vec4(c,6000.);}"""
WAV="""
float brk(vec2 p,float t,out float ph){float n=texture(nz,vec2(p.x*.0016,.37)).r*2.2+texture(nz,vec2(p.x*.006,.7)).g*.6;ph=p.y/21.+t*.13+n;
 float A=.85*smoothstep(3.,16.,p.y)*(1.-smoothstep(46.,95.,p.y));float seg=smoothstep(.36,.56,texture(nz,vec2(p.x*.004+floor(ph)*.31,floor(ph)*.17)).r);
 float c=max(cos(6.2832*ph),0.);c*=c;c*=c;return A*seg*c*c;}
float swl(vec2 p,float t){return .16*sin(p.y*.11+p.x*.021+t*.8)+.10*sin(p.y*.19-p.x*.06+t*1.1);}
"""
WV="#version 330\nin vec2 p;uniform mat4 VP;uniform vec2 off;uniform float calm;out vec3 wp;out vec3 wn;out float fo;"+COMMON+WAV+"""
void main(){vec2 q=p;q.x+=off.x;float ph;float a=1.-calm;float h=a*(brk(q,time,ph)+swl(q,time));float e;float hx=a*(brk(q+vec2(2,0),time,e)+swl(q+vec2(2,0),time)),hz=a*(brk(q+vec2(0,.8),time,e)+swl(q+vec2(0,.8),time));
 wn=vec3((h-hx)/2.,1.,(h-hz)/.8);wp=vec3(q.x,h,q.y);fo=0.;gl_Position=VP*vec4(wp,1);}"""
WF="#version 330\nin vec3 wp;in vec3 wn;in float fo;uniform float calm;uniform float usere;uniform sampler2D refl;out vec4 o;"+COMMON+SHAD+WAV+"""
uniform vec3 seaD;uniform vec3 seaS;
void main(){vec2 p=wp.xz;float t=time;vec3 V=normalize(eye-wp);float dist=length(eye-wp);
 vec2 g=(texture(nz,p*.021+vec2(t*.012,t*.018)).ba-.5)*1.1+(texture(nz,p*.083+vec2(-t*.021,t*.03)).ba-.5)*.9+(texture(nz,p*.0043+vec2(t*.002)).ba-.5)*.8;
 if(dist<60.)g+=(texture(nz,p*.31+vec2(t*.05,-t*.04)).ba-.5)*.5;
 float ds=1./(1.+dist*.0035);vec3 N=normalize(vec3(wn.x+g.x*.55*ds,1.,wn.z+g.y*.55*ds));
 float f=.02+.98*pow(1.-max(dot(N,V),0.),5.);vec3 R=reflect(-V,N);R.y=abs(R.y);
 vec3 rc=skyc(R,2.);if(usere>.5){vec4 r=texture(refl,gl_FragCoord.xy/RESN+N.xz*vec2(.05,.05));rc=r.rgb;}
 float dep=clamp(p.y/85.,0.,1.);if(calm>.5)dep=1.;vec3 body=mix(seaS,seaD,sqrt(dep));float cl=texture(nz,p*.0011+t*.0004).r;body*=.8+.42*cl;
 float ph;float b=calm>.5?0.:brk(p,t,ph);body+=seaS*b*.55*vec3(.7,1.1,1.);
 float sh=dist<260.?shadow(wp,vec3(0,1,0)):1.;
 vec3 li=ambZ*.9+sunC*.36*sh*max(sunD.y,.12);vec3 c=mix(body*li,rc,clamp(f*.92,0.,.85));
 vec3 H=normalize(sunD+V);c+=sunC*sh*pow(max(dot(N,H),0.),260.)*1.6*(1.-night*.8);
 if(calm<.5){float n=texture(nz,p*vec2(.06,.05)+vec2(0,t*.02)).g,n2=texture(nz,p*.23+t*.03).r;float fr=fract(ph);
  float front=smoothstep(.12,.5,b)*smoothstep(.36,.60,n+.25*n2+.12);
  float A=smoothstep(2.,14.,p.y)*(1.-smoothstep(34.,75.,p.y));
  float trail=A*smoothstep(.0,.06,fr)*(1.-smoothstep(.08,.55,fr))*smoothstep(.50,.68,n*.65+n2*.4);
  float ed=(1.-smoothstep(0.,9.,p.y+2.*n))*smoothstep(.40,.62,n2*.6+n*.45);
  float wc=smoothstep(.70,.78,texture(nz,p*vec2(.011,.02)+t*.006).g)*.35*step(90.,p.y);
  float fm=clamp(max(max(front,trail*.8),max(ed*.9,wc)),0.,1.);c=mix(c,vec3(.93,.95,.95)*(ambZ*1.1+ambH*.3+sunC*.30*sh),fm*.9);}
 if(nL>0)c+=vec3(.25)*lamps(wp,N);
 c=fog(c,wp);o=vec4(c,dist);}"""
FXV="#version 330\nin vec3 pos;in vec4 col;in vec2 uv;uniform mat4 VP;out vec4 c;out vec2 q;void main(){c=col;q=uv;gl_Position=VP*vec4(pos,1);}"
FXF="#version 330\nin vec4 c;in vec2 q;out vec4 o;void main(){float k=clamp(1.-dot(q,q),0.,1.);float a=c.a*k*k;o=vec4(c.rgb*a,a);}"
PV="#version 330\nin vec2 p;out vec2 q;void main(){q=p*.5+.5;gl_Position=vec4(p,0,1);}"
AOF="""#version 330
in vec2 q;uniform sampler2D c;uniform float foc;out float o;
void main(){float d=texture(c,q).a;if(d>450.){o=1.;return;}float R=clamp(.9*foc/d,.004,.06);float s=0.;float a0=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.2)))*43758.5)*6.283;
 for(int i=0;i<10;i++){float a=a0+float(i)*2.4;float r=R*sqrt((float(i)+.5)/10.);vec2 v=vec2(cos(a),sin(a))*r;float d1=texture(c,q+v).a,d2=texture(c,q-v).a;float w=.9+d*.006;
  float e=(d-d1)+(d-d2);float k=clamp(e/(.10*w+d*.0012),0.,1.)*(1.-smoothstep(1.5*w,4.*w,max(d-d1,d-d2)));s+=k;}
 o=1.-.62*s/10.;}"""
BLF="#version 330\nin vec2 q;uniform sampler2D c;uniform vec2 d;out float o;void main(){float s=0.;for(int i=-2;i<=2;i++)s+=texture(c,q+d*float(i)).r;o=s/5.;}"
BRF="#version 330\nin vec2 q;uniform sampler2D c;uniform float ex;out vec4 o;void main(){vec3 s=vec3(0);for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)s+=min(texture(c,q+vec2(i,j)*.0014).rgb,vec3(9.));s*=ex/9.;float l=max(s.r,max(s.g,s.b));o=vec4(s*smoothstep(1.05,2.3,l),1);}"
GBF="#version 330\nin vec2 q;uniform sampler2D c;uniform vec2 d;out vec4 o;void main(){vec3 s=vec3(0);float w=0.;for(int i=-9;i<=9;i++){float k=exp(-float(i*i)/32.);s+=k*texture(c,q+d*float(i)).rgb;w+=k;}o=vec4(s/w,1);}"
PF="""#version 330
in vec2 q;uniform sampler2D c;uniform sampler2D aoT;uniform sampler2D bl;uniform float ex;uniform float sat;uniform vec3 tint;out vec4 o;
void main(){vec4 a=texture(c,q);vec3 x=a.rgb*mix(1.,texture(aoT,q).r,.85)*ex*tint+texture(bl,q).rgb*.42;
 float l=dot(x,vec3(.25,.65,.10));x=max(mix(vec3(l),x,sat),0.);
 x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=clamp(x,0.,1.);x=pow(x,vec3(1./2.2));x=mix(x,x*x*(3.-2.*x),.12);o=vec4(x,1);}"""
def persp(fy,asp,n,f):
    t=1/math.tan(fy/2);return np.array([[t/asp,0,0,0],[0,t,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]])
def look(e,t,up=(0,1,0)):
    e=np.array(e,float);f=np.array(t,float)-e;f/=np.linalg.norm(f);s=np.cross(f,up);s/=np.linalg.norm(s);u=np.cross(s,f);M=np.eye(4);M[0,:3]=s;M[1,:3]=u;M[2,:3]=-f;M[:3,3]=-M[:3,:3]@e;return M
def ortho(r,n,f):
    M=np.eye(4);M[0,0]=M[1,1]=1/r;M[2,2]=-2/(f-n);M[2,3]=-(f+n)/(f-n);return M
def gl(M):return np.ascontiguousarray(np.asarray(M).T,'f4').tobytes()
def I(x=0,y=0,z=0,yaw=0,s=1,ca=(1,1,1),cb=(1,1,1),phase=0,skin=.5,pitch=0,roll=0):
    """one instance row (20 floats). s scalar or (sx,sy,sz)"""
    c,q=math.cos(yaw),math.sin(yaw);R=np.array([[c,0,q],[0,1,0],[-q,0,c]])
    if pitch:a,b=math.cos(pitch),math.sin(pitch);R=R@np.array([[1,0,0],[0,a,-b],[0,b,a]])
    if roll:a,b=math.cos(roll),math.sin(roll);R=R@np.array([[a,-b,0],[b,a,0],[0,0,1]])
    R=R*np.array(s if np.ndim(s) else (s,s,s),float)
    o=np.empty(20,'f4');o[0:3]=R[0];o[3]=x;o[4:7]=R[1];o[7]=y;o[8:11]=R[2];o[11]=z;o[12:15]=ca[:3];o[15]=skin;o[16:19]=cb[:3];o[19]=phase;return o
class Mesh:
    __slots__=('lods','r','cy','two')
class Engine:
    def __init__(s,samples=4,ss=S):
        s.S=ss;c=s.ctx=moderngl.create_standalone_context(backend='egl')
        P=lambda v,f:c.program(vertex_shader=v,fragment_shader=f)
        global WF
        WF=WF.replace('RESN',f'{float(ss)}');s.p=P(VS,FS);s.ps=P(SHV,SHF);s.psk=P(SKV,SKF);s.pw=P(WV,WF);s.pfx=P(FXV,FXF);s.pao=P(PV,AOF);s.pbl=P(PV,BLF);s.pbr=P(PV,BRF);s.pgb=P(PV,GBF);s.pp=P(PV,PF)
        n=ss;s.fbo=c.framebuffer([c.renderbuffer((n,n),4,samples=samples,dtype='f2')],c.depth_renderbuffer((n,n),samples=samples))
        def T(w,ch,dt='f2'):
            t=c.texture((w,w),ch,dtype=dt);t.repeat_x=t.repeat_y=False;return t
        s.rt=T(n,4);s.res=c.framebuffer([s.rt]);s.rl=T(n//2,4);s.rfb=c.framebuffer([s.rl],c.depth_renderbuffer((n//2,n//2)))
        s.a1=T(n//2,1,'f1');s.a2=T(n//2,1,'f1');s.fa1=c.framebuffer([s.a1]);s.fa2=c.framebuffer([s.a2]);s.b1=T(n//6,4);s.b2=T(n//6,4);s.fb1=c.framebuffer([s.b1]);s.fb2=c.framebuffer([s.b2])
        s.ot=T(n,4,'f1');s.out=c.framebuffer([s.ot])
        s.SM=4096
        def sh():
            t=c.depth_texture((s.SM,s.SM));t.compare_func='<=';t.filter=(moderngl.LINEAR,moderngl.LINEAR);return t,c.framebuffer(depth_attachment=t)
        s.st,s.sf=sh();s.st0,s.sf0=sh();s.skey=None
        quad=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],'f4'));va=lambda p:c.vertex_array(p,[(quad,'2f','p')])
        s.q={k:va(p) for k,p in dict(sk=s.psk,ao=s.pao,bl=s.pbl,br=s.pbr,gb=s.pgb,pp=s.pp).items()}
        t=np.load(B+'tex.npy');s.tx=c.texture_array((512,512,len(t)),4,t.tobytes());s.tx.build_mipmaps();s.tx.anisotropy=2;s.tx.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
        t=np.load(B+'noise.npy');s.nz=c.texture((512,512),4,t.tobytes());s.nz.build_mipmaps();s.nz.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
        f=np.load(B+'fol.npz');k=len(f.files);m=f['0'];s.fol=c.texture_array((512,512,len(m)),4);s.fol.build_mipmaps()
        import ctypes
        egl=ctypes.CDLL('libEGL.so.1');egl.eglGetProcAddress.restype=ctypes.c_void_p
        class G_:pass
        s._gl=G_()
        for fn,at in(('glBindFramebuffer',(ctypes.c_uint,)*2),('glBlitFramebuffer',(ctypes.c_int,)*8+(ctypes.c_uint,)*2),('glFinish',())):setattr(s._gl,fn,ctypes.CFUNCTYPE(None,*at)(egl.eglGetProcAddress(fn.encode())))
        s.fol.write(m.tobytes());s.fol.build_mipmaps();s.fol.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);s.fol.repeat_x=s.fol.repeat_y=False
        s.sg=c.texture((4,4),4,bytes([200])*64);s.scr=c.texture((4,4),4,bytes([200])*64)
        s.skies={};s.meshes={};s.stream=c.buffer(reserve=80*40000,dynamic=True);s.vaos={}
        # corner mask (1920 square -> only the 9:16 and 16:9 crops are shaded)
        s.pm=P("#version 330\nin vec2 p;void main(){gl_Position=vec4(p,-1,1);}","#version 330\nvoid main(){}")
        e=(1080/1920);v=[]
        for sx in(-1,1):
            for sy in(-1,1):
                a,b,cc,d=sx*e,sx,sy*e,sy;v+=[a,cc,b,cc,b,d,a,cc,b,d,a,d]
        s.vm=c.vertex_array(s.pm,[(c.buffer(np.array(v,'f4')),'2f','p')]);s.mask=True
        s.fxb=c.buffer(reserve=36*60000,dynamic=True);s.vfx=c.vertex_array(s.pfx,[(s.fxb,'3f 4f 2f','pos','col','uv')])
        xs=np.concatenate([np.linspace(-9000,-400,12),np.linspace(-380,380,191),np.linspace(400,9000,12)]);zs=np.concatenate([np.linspace(-3,100,130),np.linspace(104,300,30),np.geomspace(320,9000,24)])
        s.sea=s._grid(xs,zs);g=np.linspace(-9000,9000,60);s.lake=s._grid(g,g)
    def _grid(s,xs,zs):
        X,Z=np.meshgrid(xs,zs);v=np.stack([X,Z],-1).reshape(-1,2).astype('f4');w=len(xs);i=np.arange((len(zs)-1)*w).reshape(-1,w)[:,:-1].reshape(-1)
        ix=np.stack([i,i+1,i+w,i+1,i+w+1,i+w],1).astype('i4');return s.ctx.vertex_array(s.pw,[(s.ctx.buffer(v),'2f','p')],s.ctx.buffer(ix))
    def sky(s,n):
        if n not in s.skies:
            a=np.load(B+f'sky_{n}.npy');t=s.ctx.texture((a.shape[1],a.shape[0]),3,a.tobytes(),dtype='f2');t.repeat_y=False;t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);s.skies[n]=t
        return s.skies[n]
    def mesh(s,name,*lods,dist=(40,140),next_=None,two=False):
        """lods: arrays (N,14); dist = switch distances"""
        m=Mesh();m.lods=[];m.two=two
        for k,a in enumerate(lods):
            a=np.asarray(a,'f4').reshape(-1,14);b=s.ctx.buffer(a.tobytes());m.lods.append((b,len(a),dist[k] if k<len(lods)-1 else 1e9))
            if k==0:m.r=float(np.linalg.norm(a[:,:3],axis=1).max());m.cy=0
        s.meshes[name]=m
    def vao(s,name,l,shadow,nxt=None):
        k=(name,l,shadow)
        if k not in s.vaos:
            b=s.meshes[name].lods[l][0];b2=s.meshes[nxt].lods[l][0] if nxt else b
            if shadow:s.vaos[k]=s.ctx.vertex_array(s.ps,[(b,'3f 12x 2f 12x 3f','pos','uv','msa'),(b2,'3f 44x','pos2'),(s.stream,'4f 4f 4f 16x 4f/i','i0','i1','i2','cb')])
            else:s.vaos[k]=s.ctx.vertex_array(s.p,[(b,'3f 3f 2f 3f 3f','pos','nrm','uv','col','msa'),(b2,'3f 3f 32x','pos2','nrm2'),(s.stream,'4f 4f 4f 4f 4f/i','i0','i1','i2','ca','cb')])
        return s.vaos[k]
    def U(s,p,**k):
        for n,v in k.items():
            if n in p:
                if isinstance(v,np.ndarray) and v.shape==(4,4):p[n].write(gl(v))
                else:p[n].value=tuple(v) if isinstance(v,(np.ndarray,list)) else v
    def draw(s,objs,eye,VP,shadow=False,lodk=1.0,minpx=0.0,skip=()):
        off=0;pl=VP[3]+np.array([VP[0],-VP[0],VP[1],-VP[1]]);pl=pl/np.linalg.norm(pl[:,:3],axis=1,keepdims=True)
        jobs=[];data=[]
        for name,a in objs:
            if len(a)==0 or name in skip:continue
            m=s.meshes[name];p=a[:,[3,7,11]];sc=np.sqrt((a[:,[0,4,8]]**2).sum(1));sc=np.maximum(sc,np.sqrt((a[:,[1,5,9]]**2).sum(1)));sc=np.maximum(sc,np.sqrt((a[:,[2,6,10]]**2).sum(1)));R=m.r*sc
            ok=np.ones(len(a),bool)
            for q in pl:ok&=(p@q[:3]+q[3])>-R
            d=np.linalg.norm(p-eye,axis=1)*lodk
            if minpx:ok&=(R/np.maximum(d,1))>minpx
            lo=0.
            for l,(b,n,dm) in enumerate(m.lods):
                w=ok&(d>=lo)&(d<dm);lo=dm
                if w.any():
                    x=a[w];dw=d[w]
                    if len(x)>3 and not shadow:x=x[np.argsort(dw)]
                    jobs.append((name,l,n,off,len(x),s.rank(name),float(dw.min())));data.append(x);off+=len(x)
        if not jobs:return 0
        D=np.concatenate(data)
        if off*80>s.stream.size:s.stream.orphan(off*80*2);
        s.stream.write(np.ascontiguousarray(D,'f4').tobytes());tri=0
        if not shadow:jobs.sort(key=lambda j:(j[5],j[6]))
        cmd=np.zeros((len(jobs),5),'u4')
        for i,(name,l,n,o,c,_,_) in enumerate(jobs):cmd[i,:4]=(n,c,0,o)
        ib=s.ind[s.indk%6];s.indk+=1;ib.write(cmd.tobytes())
        for i,(name,l,n,o,c,_,_) in enumerate(jobs):
            nx=None
            if '|w' in name or '|c' in name and name[-1].isdigit():
                h,k=name[:-1],int(name[-1]);nx=h+str((k+1)%(8 if '|w' in name else 4))
            s.vao(name,l,shadow,nx).render_indirect(ib,moderngl.TRIANGLES,count=1,first=i);tri+=c*n//3
        return tri
    indk=0
    @property
    def ind(s):
        if not hasattr(s,'_ind'):s._ind=[s.ctx.buffer(reserve=20*4000,dynamic=True) for _ in range(6)]
        return s._ind
    def render(s,stat,dyn,eye,tgt,fov,t,L,zone=0,sc=None,sr=90.,fx=None,refl=False,sea='sea',lights=(),up=(0,1,0),near=.25,ex=None,wet=0.,gmod=1.,calm=0.,wind=1.,cshift=0.,skip=(),uni={}):
        c=s.ctx;eye=np.array(eye,float);tgt=np.array(tgt,float);n=s.S
        P=persp(math.radians(fov),1,near,12000.);VP=P@look(eye,tgt,up)
        sd=np.array(L['sunD'],float);sc=np.array(sc if sc is not None else (tgt[0],0,tgt[2]),float)
        LV=look(sc+sd*900,sc,(0,1,0) if abs(sd[1])<.98 else (0,0,1));LVP=ortho(sr,100,1700)@LV
        s.fol.use(5);s.tx.use(1);s.nz.use(2);s.sky(L['sky']).use(3);s.sg.use(6);s.scr.use(7)
        com=dict(nz=2,tx=1,skyT=3,shT=4,fol=5,sgn=6,scr=7,refl=8,time=t,eye=eye,sunD=sd,sunC=L['sunC'],ambZ=L['ambZ'],ambH=L['ambH'],ambG=L['ambG'],fogC=L['fogC'],glowC=L['glowC'],fogD=L['fogD'],night=L.get('night',0.),LVP=LVP,zone=zone,gmod=gmod,wet=wet,wind=wind,cutY=999.,nL=len(lights),**uni)
        c.enable(moderngl.DEPTH_TEST);c.disable(moderngl.CULL_FACE);c.disable(moderngl.BLEND);c.depth_func='<='
        shs=lambda o:[x for x in o if x[0] not in s.nosh]
        key=(id(stat),tuple(sc),sr,tuple(sd))
        s.U(s.ps,VP=LVP,fol=5)
        if key!=s.skey:
            s.skey=key;s.sf0.use();s.sf0.clear(depth=1.);s.draw(shs(stat),eye,LVP,True,lodk=1.)
        if dyn:
            s._blitdepth();s.sf.use();s.draw(shs(dyn),eye,LVP,True,lodk=1.6,minpx=.004);s.st.use(4)
        else:s.st0.use(4)
        def lgt(p):
            if lights and 'LP' in p:
                a=np.zeros((14,4),'f4');b=np.zeros((14,3),'f4')
                for i,(q,col,pw) in enumerate(lights[:14]):a[i]=(*q,pw);b[i]=col
                p['LP'].write(a.tobytes());p['LC'].write(b.tobytes())
        s.tick('shadow')
        for p in(s.p,s.pw,s.psk):s.U(p,**com)
        lgt(s.p);lgt(s.pw);iVP=np.linalg.inv(VP)
        if refl:
            s.rfb.use();s.rfb.clear(0,0,0,1,depth=1.);s.U(s.p,VP=VP,mirror=1.);s.draw([o for o in stat+dyn if o[0]!='ground'],eye,VP@np.diag([1,-1,1,1]),lodk=2.,minpx=.002)
            s.U(s.psk,iVP=iVP,mirror=1.,cshift=cshift);s.q['sk'].render(moderngl.TRIANGLE_STRIP);s.rl.use(8)
        s.fbo.use();s.fbo.clear(0,0,0,6000,depth=1.)
        if s.mask:
            s.fbo.color_mask=(False,)*4;s.vm.render();s.fbo.color_mask=(True,)*4
        s.U(s.p,VP=VP,mirror=0.);s.tri=s.draw(stat+dyn,eye,VP,lodk=1.2,minpx=.0016,skip=skip)
        s.tick('main')
        if sea:
            s.U(s.pw,VP=VP,off=(round(eye[0]/4)*4. if sea=='sea' else 0.,0.),calm=calm,usere=float(refl),seaD=L['seaD'],seaS=L['seaS'],**com)
            (s.sea if sea=='sea' else s.lake).render()
        s.U(s.psk,iVP=iVP,mirror=0.,cshift=cshift);s.q['sk'].render(moderngl.TRIANGLE_STRIP)
        s.tick('sea+sky')
        if fx is not None and len(fx):
            a=np.ascontiguousarray(fx,'f4');a=a[:60000];s.fxb.write(a.tobytes());c.enable(moderngl.BLEND);c.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA);s.fbo.color_mask=(True,True,True,False);s.fbo.depth_mask=False
            s.U(s.pfx,VP=VP);s.vfx.render(vertices=len(a));s.fbo.depth_mask=True;s.fbo.color_mask=(True,)*4;c.disable(moderngl.BLEND)
        c.copy_framebuffer(s.res,s.fbo);c.disable(moderngl.DEPTH_TEST);s.rt.use(0);ex=ex or L['ex']
        s.tick('resolve')
        def post(fb,q,p,**k):fb.use();s.U(p,**k);s.q[q].render(moderngl.TRIANGLE_STRIP)
        post(s.fa1,'ao',s.pao,c=0,foc=.5/math.tan(math.radians(fov)/2))
        s.a1.use(9);post(s.fa2,'bl',s.pbl,c=9,d=(2/n,0));s.a2.use(9);post(s.fa1,'bl',s.pbl,c=9,d=(0,2/n));s.a1.use(9)
        s.tick('ao')
        post(s.fb1,'br',s.pbr,c=0,ex=ex);s.b1.use(10);post(s.fb2,'gb',s.pgb,c=10,d=(6/n,0));s.b2.use(10);post(s.fb1,'gb',s.pgb,c=10,d=(0,6/n));s.b1.use(10)
        post(s.out,'pp',s.pp,c=0,aoT=9,bl=10,ex=ex,sat=L.get('sat',1.18),tint=L.get('tint',(1,1,1)))
        s.tick('post');s.VP=VP
        return np.frombuffer(s.out.read(components=3),'u1').reshape(n,n,3)[::-1]
    nosh={'ground'}
    _rk={}
    def rank(s,n):
        if n not in s._rk:s._rk[n]=2 if n.startswith('gnd') else 1 if n.startswith(('rain','mango','krish','jhau','palm','sh_','hedge','tuft','banana')) else 0
        return s._rk[n]
    prof=None
    def tick(s,n):
        if s.prof is not None:
            import time;s._gl.glFinish();t=time.time();s.prof.append((n,t))
    def _blitdepth(s):
        g=s._gl;g.glBindFramebuffer(0x8CA8,s.sf0.glo);g.glBindFramebuffer(0x8CA9,s.sf.glo);n=s.SM;g.glBlitFramebuffer(0,0,n,n,0,0,n,n,0x100,0x2600)

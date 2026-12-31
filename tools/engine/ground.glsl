vec3 T(vec2 p,float s,float l,inout float h){vec4 t=texture(tx,vec3(p*s,l));h=t.a;return t.rgb;}
vec3 L2(vec3 c){return c*c*(.18+.82*c);}
float bx(vec2 p,vec2 c,vec2 b){vec2 d=abs(p-c)-b;return max(d.x,d.y);}
vec3 paint(vec3 c,float d,vec3 k,float w){return mix(c,k,(1.-smoothstep(-w,w,d))*.92);}
vec3 beach(vec2 p,inout float sp,inout float gl,inout float rf,inout float h,float zdry){
  float n=texture(nz,p*.013).r,n2=texture(nz,p*.09).g;
  vec3 c=T(p,.16,0.,h);c=mix(c,T(p.yx,.037,0.,h),.4);c*=.90+.22*n;
  float tr=texture(nz,p*.05+.3).a;c*=.93+.14*tr;
  float rn=texture(nz,vec2(p.x*.0021,.13)).r;
  float ru=-5.2+5.*sin(time*.62+rn*16.)+7.*(texture(nz,vec2(p.x*.011,.52)).r-.5);
  float wl=-12.5+8.*(n-.5)+5.*(rn-.5);
  float w=smoothstep(wl-3.5,wl+1.5,p.y);
  c*=mix(vec3(1),vec3(.72,.63,.50),w);rf=.15*w;gl=60.;h*=1.-w;
  if(p.y>ru-.5){float d=p.y-ru;float s=smoothstep(0.,.25,d);float fm=smoothstep(.36,.60,texture(nz,p*vec2(.13,.16)+vec2(0,time*.03)).g*.55+n2*.35+.22*exp(-d*.8));
    float e=smoothstep(0.,.15,d)*exp(-max(d-.1,0.)*1.7);vec3 wt=mix(c*.86,vec3(.50,.60,.57),.30);c=mix(c,wt,s);rf=mix(rf,.22,s);c=mix(c,vec3(.97),max(e*.95,fm*s*.62*exp(-d*.10)));rf*=1.-max(e,fm*s*.6);}
  return c;}
float roadX;
vec3 asphalt(vec2 p,inout float sp,inout float h){float n=texture(nz,p*.03).r;vec3 c=T(p,.25,2.,h);c*=.86+.3*n;sp=.10;return c*vec3(.98,.99,1.03);}
vec3 lawn(vec2 p,inout float h){float n=texture(nz,p*.011).r;float hb;vec3 c=T(p,.21,1.,h);c=mix(c,T(p.yx,.05,1.,hb),.35);return c*mix(vec3(1.0,.88,.98),vec3(1.26,.98,1.06),n);}
// boulevard cross-section along the local coordinate x (m from the axis), s = along
vec3 blvd(vec2 q,vec2 p,inout float sp,inout float h,inout float rf){float a=abs(q.x);vec3 c;
  if(a<3.2)c=lawn(p,h);
  else if(a<11.){c=asphalt(p,sp,h);float d=abs(abs(a-7.1))-.075;float dash=step(.45,fract(q.y/9.));if(dash>.5)c=paint(c,d,vec3(.93),.03);c=paint(c,abs(a-3.65)-.07,vec3(.95,.78,.2),.03);c=paint(c,abs(a-10.6)-.07,vec3(.93),.03);}
  else if(a<12.6)c=lawn(p,h);
  else if(a<15.2){c=asphalt(p,sp,h)*vec3(1.9,.86,.66)*1.25;c=paint(c,abs(a-12.75)-.06,vec3(.95),.03);c=paint(c,abs(a-15.05)-.06,vec3(.95),.03);if(abs(a-13.9)<.05&&fract(q.y/4.)<.4)c=vec3(.95);}
  else if(a<19.6){c=T(p,.5,6.,h)*vec3(1.05,1.,.93);if(abs(a-17.4)<.22)c=vec3(.93,.76,.22)*(.8+.2*h);}
  else c=lawn(p,h);
  return c;}
vec3 zebra(vec3 c,vec2 q,float w,float l){if(abs(q.x)<w&&abs(q.y)<l&&fract(q.x/1.1)<.55)return vec3(.95);return c;}
vec3 ground(vec3 w,out float sp,out float gl,out float rf,out float h){
  vec2 p=w.xz;sp=0.;gl=20.;rf=0.;h=.5;vec3 c;float n=texture(nz,p*.004).r;
  if(zone==0){
    if(p.y>-66.)return L2(beach(p,sp,gl,rf,h,-60.));
    if(abs(p.x)>640.&&p.y>-140.){float k=smoothstep(-92.,-74.,p.y+16.*(texture(nz,p*.012).r-.5)*2.);float hh;vec3 a=lawn(p,h)*vec3(1.05,1.,.8),b=T(p,.16,0.,hh);return L2(mix(a,b,k));}
    if(p.y>-100.){ // promenade: stone bands + timber deck
      if(p.y>-84.5)c=T(p.yx,.5,4.,h)*1.18;
      else{c=T(p,.5,6.,h);float r=length(fract(p/vec2(16.,16.)+vec2(0.,.75))-.5);float b=step(.92,fract(p.x/8.));vec3 k=mix(vec3(1.08,1.02,.92),vec3(.86,.55,.42),b);if(p.y<-97.||p.y>-86.)k=vec3(.62,.72,.74)*1.2;c*=k;}
      return L2(c);}
    float R=length(p-vec2(0,-480.));
    // chourasta roundabout
    if(R<46.){ if(R<15.){c=lawn(p,h);if(R>12.8)c=T(p,.5,6.,h);return L2(c);}
      if(R<28.){c=asphalt(p,sp,h);c=paint(c,abs(R-15.5)-.07,vec3(.95,.78,.2),.03);if(fract(atan(p.y+480.,p.x)*12.)<.5)c=paint(c,abs(R-21.7)-.07,vec3(.93),.03);return L2(c);}}
    if(p.y<-480.&&abs(p.x)<21.){vec2 q=vec2(p.x,p.y);c=blvd(q,p,sp,h,rf);
      if(R<46.&&abs(p.x)>3.2&&abs(p.x)<11.)c=zebra(c,vec2(p.x,p.y+519.),11.,1.8);
      if(R<46.&&abs(p.x)<=3.2)c=T(p,.5,6.,h);return L2(c);}
    if(abs(p.y+480.)<13.&&abs(p.x)>10.){float a=abs(p.y+480.);if(a<7.){c=asphalt(p,sp,h);if(fract(p.x/8.)<.45)c=paint(c,a-.07,vec3(.93),.03);c=paint(c,abs(a-6.6)-.06,vec3(.93),.03);c=zebra(c,vec2(p.y+480.,abs(p.x)-39.),7.,1.8);}
      else if(a<8.6)c=lawn(p,h);else c=T(p,.5,6.,h)*vec3(1.05,1.,.93);return L2(c);}
    if(R<46.){c=T(p,.5,6.,h);return L2(c);}
    if(abs(p.x)<15.&&p.y>-480.){ // pedestrian plaza
      c=T(p,.5,6.,h);float g=length((fract(p/vec2(30.,24.)+.5)-.5)*vec2(30.,24.));vec3 k=vec3(1.06,.99,.90);if(abs(p.x)<4.){k=vec3(1.12,1.08,1.02);float z=abs(fract(p.y/12.+abs(p.x)/16.)-.5);if(z<.08)k=vec3(.80,.40,.32);}
      if(abs(abs(p.x)-4.2)<.25)k=vec3(.45,.52,.56);if(abs(g-5.5)<.35)k=vec3(.35,.55,.62)*1.2;c*=k;return L2(c);}
    // local lanes through the hotel zone
    float la=min(abs(p.y+215.),abs(p.y+318.));if(p.y<-440.)la=min(la,min(abs(p.y+585.),abs(p.y+700.)));float lx=min(min(abs(abs(p.x)-150.),abs(abs(p.x)-330.)),abs(abs(p.x)-560.));if(p.y>-205.)lx=99.;
    float l=min(la,lx);if(l<3.4&&p.y>-1000.&&abs(p.x)<900.){c=asphalt(p,sp,h);c=paint(c,abs(l-3.1)-.06,vec3(.93),.03);return L2(c);}
    if(l<5.2&&p.y>-1000.&&abs(p.x)<900.){c=T(p,.5,6.,h);return L2(c);}
    c=lawn(p,h);if(p.y<-1000.||abs(p.x)>1000.){ // farmland parcels beyond town
      vec2 g=p+30.*(vec2(texture(nz,p*.0007).r,texture(nz,p*.0007+.4).r)-.5);vec2 id=floor(g/vec2(46.,34.));vec2 f=abs(fract(g/vec2(46.,34.))-.5);float r=texture(nz,id*.137+.21).b;
      if(abs(p.x)>60.){c*=mix(vec3(1.05,1.12,.65),vec3(.82,.98,.8),smoothstep(.4,.6,r));c=mix(c,vec3(.80,.72,.34)*(.8+.3*h),smoothstep(.60,.66,r)*.75);if(max(f.x*46.,f.y*34.)*2.>0.&&(f.x>.485||f.y>.48))c=vec3(.45,.50,.24);}}
    // paved plots
    return L2(c);
  }
  if(zone==1){ // today's town: broken road, dust, erosion
float ed=-34.+5.*sin(p.x*.035)+2.5*sin(p.x*.09+1.)+1.2*sin(p.x*.23+2.);
    if(p.y>ed){c=beach(p,sp,gl,rf,h,-30.);if(w.y>1.3&&p.y<ed+7.)c=mix(c,T(p,.2,7.,h)*vec3(.95,.78,.58),.8);return L2(c);}
    float n2=texture(nz,p*.03).r,n3=texture(nz,p*.11).g;vec3 dirt=T(p,.18,0.,h)*vec3(.80,.72,.62)*(.8+.35*n2);
    float n4=texture(nz,p*.0023+.17).r,n5=texture(nz,p*.0091+.4).b;
    c=mix(dirt,lawn(p,h)*vec3(.95,.92,.8),smoothstep(.44,.60,.45*n4+.35*n5+.2*n3+.10*smoothstep(-500.,-620.,p.y))*.92);
    if(p.y<-520.||abs(p.x)>340.){vec2 g=p+34.*(vec2(n4,n5)-.5);vec2 id=floor(g/vec2(52.,38.)),f=abs(fract(g/vec2(52.,38.))-.5);float r=texture(nz,id*.137+.21).b;c*=mix(vec3(1.1,1.08,.72),vec3(.84,.96,.8),smoothstep(.4,.6,r));if(f.x>.487||f.y>.482)c=vec3(.50,.47,.27);}
    float a=min(abs(p.x+1.5*sin(p.y*.02)),abs(p.y+480.));float eg=4.6+1.6*(n3-.5)*2.;if(a<eg){float hh;vec3 r=T(p,.25,2.,hh)*(1.05+.4*n2);r=mix(r,dirt*.75,smoothstep(.55,.64,n3)*.9);float pud=smoothstep(.66,.69,texture(nz,p*.02+.31).r);r=mix(r,vec3(.38,.33,.27),pud);rf=.35*pud;c=mix(c,r,1.-smoothstep(eg-1.,eg,a)*.6);}
    float R=length(p-vec2(0,-480.));if(R<20.){float hh;c=mix(T(p,.25,2.,hh)*(1.+.4*n2),dirt,smoothstep(.5,.6,n3));}
    return L2(c);
  }
  if(zone==2){ // river banks
    c=lawn(p,h);float e=abs(p.x);if(w.y<1.2)c=mix(vec3(.55,.47,.35),c,smoothstep(.3,1.2,w.y))*(.8+.3*n);
    vec2 g=p;vec2 id=floor(g/vec2(60.,42.));float r=texture(nz,id*.137+.21).b;c*=mix(vec3(1.08,1.1,.65),vec3(.8,.98,.8),smoothstep(.4,.6,r));
    if(abs(p.y)<11.&&w.y>2.)c=asphalt(p,sp,h);return L2(c);
  }
  // zone 3: cut-away street
  if(abs(p.x)<400.){c=blvd(vec2(p.x,p.y),p,sp,h,rf);if(wet>0.&&abs(p.x)>3.2&&abs(p.x)<11.){rf=.42*wet;}}else c=lawn(p,h);
  return L2(c);
}

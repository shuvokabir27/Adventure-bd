import base64
from playwright.sync_api import sync_playwright
f=base64.b64encode(open('/home/claude/hcbd/node_modules/@fontsource/lilita-one/files/lilita-one-latin-400-normal.woff2','rb').read()).decode()
H='''<style>@font-face{font-family:L;src:url(data:font/woff2;base64,%s)}body{margin:0;background:transparent}</style><canvas id=c width=1100 height=720></canvas><script>
const g=c.getContext('2d');
function line(t,x,y,size,o){ // letters set on an arc, each tilted a little
 g.font=size+'px L';const sp=o.sp||8;const ws=[...t].map(k=>g.measureText(k).width);const W=ws.reduce((a,b)=>a+b,0)+sp*(t.length-1);let cx=x-W/2;const P=[...t].map((k,i)=>{const mx=cx+ws[i]/2;cx+=ws[i]+sp;const u=(mx-x)/(W/2);return{k,x:mx,y:y+(o.arc||0)*u*u+(o.tilt||0)*u,r:(o.arc||0)*2*u/(W/2)*.8+(o.tilt||0)/(W/2)+((i%%2)?.025:-.025)}});return P}
function at(p,f){g.save();g.translate(p.x,p.y);g.rotate(p.r);f();g.restore()}
function draw(L){g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';
 for(const l of L)for(const p of l.P){g.font=l.size+'px L';for(let d=l.depth;d>=0;d-=2)at(p,()=>{g.strokeStyle=l.out;g.lineWidth=l.ow;g.strokeText(p.k,d*.25,d)})}
 for(const l of L){for(const p of l.P){g.font=l.size+'px L';for(let d=l.depth*.62;d>0;d-=1.5)at(p,()=>{g.fillStyle=l.side;g.strokeStyle=l.side;g.lineWidth=p.k=='!'?4:l.fw;g.strokeText(p.k,d*.25,d);g.fillText(p.k,d*.25,d)})}
 for(const p of l.P){g.font=l.size+'px L';at(p,()=>{const s=l.size,q=g.createLinearGradient(0,-s*.45,0,s*.45);l.fill.forEach(([a,b])=>q.addColorStop(a,b));g.strokeStyle=q;g.fillStyle=q;const fw=p.k=='!'?4:l.fw;g.lineWidth=fw;g.strokeText(p.k,0,0);g.fillText(p.k,0,0);
  g.save();const T=document.createElement('canvas');T.width=T.height=s*1.5;const h=T.getContext('2d');h.font=g.font;h.textAlign='center';h.textBaseline='middle';h.lineJoin='round';h.translate(s*.75,s*.75);h.strokeStyle='#fff';h.lineWidth=fw*.72;h.strokeText(p.k,0,0);h.globalCompositeOperation='destination-out';h.lineWidth=Math.max(.5,fw*.72-7);h.strokeText(p.k,0,0);h.fillText(p.k,0,0);g.globalAlpha=.6;g.drawImage(T,-s*.75,-s*.75);
  h.globalCompositeOperation='source-over';h.clearRect(-s,-s,s*2,s*2);h.fillStyle='#fff';h.fillText(p.k,0,0);h.globalCompositeOperation='destination-in';h.beginPath();h.ellipse(-s*.1,-s*.42,s*.8,s*.4,-.12,0,7);h.fill();g.globalAlpha=.3;g.drawImage(T,-s*.75,-s*.75);g.restore()})}}}
function spark(x,y,r,col='#fff6c8'){g.save();g.translate(x,y);g.fillStyle=col;g.shadowColor='#ffd85a';g.shadowBlur=18;g.beginPath();for(let i=0;i<8;i++){const a=i*Math.PI/4,R=i%%2?r*.24:r;g.lineTo(Math.sin(a)*R,-Math.cos(a)*R)}g.closePath();g.fill();g.restore()}
function star(x,y,r,rot=0){g.save();g.translate(x,y);g.rotate(rot);g.lineJoin='round';g.beginPath();for(let i=0;i<10;i++){const a=i*Math.PI/5,R=i%%2?r*.5:r;g.lineTo(Math.sin(a)*R,-Math.cos(a)*R)}g.closePath();g.strokeStyle='#7a3e08';g.lineWidth=r*.34;g.stroke();const q=g.createLinearGradient(0,-r,0,r);q.addColorStop(0,'#fff08a');q.addColorStop(1,'#ffb40e');g.fillStyle=q;g.fill();g.restore()}
const K={mega(){draw([{P:line('RAMP!',560,470,270,{arc:26,sp:10}),size:270,out:'#152a5e',ow:62,fw:20,depth:44,side:'#b85408',fill:[[0,'#ffd23c'],[.5,'#ffab1c'],[.53,'#ff8c12'],[1,'#ff7a0c']]},{P:line('MEGA',540,200,280,{arc:22,sp:12}),size:280,out:'#152a5e',ow:62,fw:20,depth:44,side:'#0c7f92',fill:[[0,'#5ff5ea'],[.5,'#2be0de'],[.53,'#14c4cf'],[1,'#10b6c6']]}]);spark(205,95,52);spark(880,92,54);spark(120,390,46);spark(1000,400,46);star(70,250,26,-.3);star(1035,235,30,.3)},
smash(){const S=(R,r,c)=>{g.save();g.translate(550,350);g.beginPath();const n=15;for(let i=0;i<n*2;i++){const a=i/n*Math.PI+.1,q=(i%%2?r:R*(1-.16*((i*7)%%5)/5));g.lineTo(Math.sin(a)*q*1.42,-Math.cos(a)*q*.94)}g.closePath();g.fillStyle=c;g.fill();g.restore()};S(368,232,'#b8480c');S(352,222,'#ff9a14');S(318,206,'#ffc62a');S(262,180,'#fff0a0');draw([{P:line('BIG',560,215,290,{arc:0,sp:10,tilt:-10}),size:290,out:'#2c0f52',ow:52,fw:18,depth:38,side:'#5b129a',fill:[[0,'#e08bff'],[.5,'#c04cf8'],[.53,'#a42ae6'],[1,'#8f1bd4']]},{P:line('SMASH!',560,470,250,{arc:0,sp:6,tilt:-42}),size:250,out:'#0d3a12',ow:52,fw:18,depth:38,side:'#157a1c',fill:[[0,'#c8fb5a'],[.5,'#8ae637'],[.53,'#5fd022'],[1,'#3fbb1a']]}]);star(150,120,34,-.3);star(960,130,34,.3);star(840,630,30,.2);star(110,330,24,.4)},
fall(){g.strokeStyle='#4b2a80';draw([{P:line('FALL!',560,470,270,{arc:22,sp:10}),size:270,out:'#46277c',ow:72,fw:20,depth:44,side:'#1c86b6',fill:[[0,'#ffffff'],[.5,'#d9f6ff'],[.53,'#a9e6fb'],[1,'#86d6f4']]},{P:line('BRIDGE',550,205,232,{arc:26,sp:8}),size:232,out:'#46277c',ow:72,fw:20,depth:44,side:'#a31f38',fill:[[0,'#ff9d98'],[.5,'#ff7a78'],[.53,'#f45a5e'],[1,'#ea474e']]}]);star(120,470,40,-.25);star(1000,440,42,.25);spark(70,360,34);spark(1045,330,34);star(180,580,22,.3)}};
</script>'''%f
o=[]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1100,'height':720}); pg.set_content(H); pg.evaluate("document.fonts.load('200px L')"); pg.wait_for_timeout(300)
    for k in('mega','smash','fall'):
        pg.evaluate("k=>{g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,1100,720);K[k]()}",k); u=pg.evaluate("()=>{const T=document.createElement('canvas');T.width=1100;T.height=720;T.getContext('2d').drawImage(c,0,0);return T.toDataURL('image/png')}"); open(f'/home/claude/hcbd/s/title_{k}.png','wb').write(base64.b64decode(u.split(',')[1]))
        w=pg.evaluate("()=>{const T=document.createElement('canvas');T.width=825;T.height=540;const h=T.getContext('2d');h.imageSmoothingQuality='high';h.drawImage(c,0,0,825,540);return T.toDataURL('image/webp',.86)}"); o.append(f"{k}:'{w}'"); print(k,len(w))
    b.close()
open('/home/claude/hcbd/src/06-z-ytitle.js','w').write('const TITLES = {'+','.join(o)+'};\n')
from PIL import Image
im=Image.new('RGB',(1100,2160),'#3f86d6')
for i,k in enumerate(('mega','smash','fall')): t=Image.open(f'/home/claude/hcbd/s/title_{k}.png'); im.paste(t,(0,i*720),t)
im.resize((733,1440)).save('/home/claude/hcbd/s/tt.png')

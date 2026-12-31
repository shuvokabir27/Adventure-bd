import sys,time,json,random,subprocess,os,re
from playwright.sync_api import sync_playwright
name,mode=sys.argv[1],sys.argv[2]   # mode: draft (every 10th frame, small) | full
R='/home/claude/hcbd/'; V='/home/claude/vid/'; os.makedirs(V,exist_ok=True)
PLAN=json.load(open(R+'plan.json'))[name]; N=int(PLAN['dur']*30)
src=open(R+'t.py').read(); route_src=src[src.index('def route'):src.index('with sync')]; exec(route_src)
JS='''(P)=>{const h=__hc;window.__manual=true;let vt=0;performance.now=()=>vt*1000;const Q=[];let id=1;window.setTimeout=(f,ms=0)=>{Q.push({f,t:vt+ms/1000,id});return id++};window.clearTimeout=i=>{const k=Q.findIndex(x=>x.id===i);if(k>=0)Q.splice(k,1)};
 let a=P.seed;Math.random=()=>(a=(a*16807)%2147483647)/2147483647;
 const names=new Map();for(const k in h.BUF){const b=h.BUF[k];if(Array.isArray(b))b.forEach((x,i)=>x&&names.set(x,k+i));else if(b&&typeof b==='object')names.set(b,k)}
 const S=h.snd,L=window.__log={ev:[],c:[]};let cur;const now=()=>vt;S.on=true;S.ctx={currentTime:0,state:'running'};const par=(k)=>({setTargetAtTime(v){cur[k]=v}});
 S.sk={gain:par('skid')};S.skd={s:{playbackRate:par('skidr')},p:{}};S.fire={g:{gain:par('fire')},p:{}};S.wind={gain:par('wind')};S.weather=()=>{};S.setEng=(i,r,v,p=0)=>{cur['r'+i]=Math.min(4,Math.max(.3,r));cur['v'+i]=v;cur['p'+i]=p};
 S.play=(b,p,v,rate=1,at=0)=>{if(!b||v<.004||!window.__rec)return;L.ev.push([vt+at,names.get(b)||'?',v,rate*(h.game.slowT>0?.55:1),S.pan(p),h.camera.position.distanceTo(p)])};S.flat=(b,v,rate=1)=>{if(b&&window.__rec)L.ev.push([vt,names.get(b)||'?',v,rate,0,0])};S.init=()=>{};S.shout=k=>{if(window.__rec)L.ev.push([vt,'v'+k,.95,1,0,0])};S.rail=()=>{};S.rainG=null;S.sea=null;
 h.goHome(false);h.set.place=P.place;h.set.cvar=P.v||0;h.set.scene='day';h.set.jang=P.jang||6;h.set.labels=true;h.set.quality='high';h.setPlace();const D=document.body.dataset;D.place=P.place;D.kind='jump';D.chal=P.place.slice(2);D.labels='true';h.applyScene();h.startDrive();if(P.list)h.X.list=P.list.slice();h.X.fix=P.fix;h.X.colr=P.colr;document.getElementById('tt').className='';
 let sv=null,n=0;const fate=()=>{const X=h.X;if(P.fates&&X.v&&X.v!==sv){sv=X.v;const f=P.fates[n++%P.fates.length];X.good=!f;X.bad=f}if(P.vk)for(const v of h.vehicles)if(v.vk&&!v.vset){v.vset=1;v.vk=P.vk[v.ci%P.vk.length]}};
 const cams=P.cams||[];let ci=0;
 const base=new Map();window.__step=(draw)=>{vt+=1/30;S.ctx.currentTime=vt;for(let i=0;i<Q.length;i++)if(Q[i].t<=vt){Q.splice(i,1)[0].f();i--}cur={};
  if(window.__rec){const t=vt-window.__t0;while(ci<cams.length&&cams[ci][0]<=t){h.X.cam=cams[ci][1];h.X.camT=1e15;ci++}}
  const rr=h.renderer.render;if(!draw)h.renderer.render=()=>{};h.tick(1/30);h.renderer.render=rr;fate();if(window.__rec)L.c.push(cur);
  if(draw){for(const an of document.getAnimations()){if(!base.has(an)){base.set(an,vt-1/30);an.pause()}const d=an.effect.getComputedTiming().endTime;an.currentTime=Math.min((vt-base.get(an))*1000,d)}}};
 for(let i=0;i<P.pre*30;i++)window.__step(false);window.__rec=true;window.__t0=vt;document.getElementById('cut').className='';h.toonTitle()}'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    full=mode=='full'; pg=b.new_context(viewport={'width':540,'height':960},device_scale_factor=2 if full else .75).new_page(); pg.route('**/*',route); pg.on('pageerror',lambda e:print('PE',e,flush=True))
    pg.goto('https://game/'); pg.wait_for_function('window.__ready===true',timeout=120000); pg.evaluate(JS,PLAN); t0=time.time(); every=1 if full else 15; k=0
    if full: ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-color_range','tv',V+name+'_v.tmp.mp4'],stdin=subprocess.PIPE)
    for i in range(N):
        d=i%every==0; pg.evaluate('d=>window.__step(d)',d)
        if d:
            im=pg.screenshot(type='jpeg',quality=93,timeout=120000)
            if full: ff.stdin.write(im)
            else: open(V+f'd_{name}_{k:03d}.jpg','wb').write(im); k+=1
        if i%60==0: print(name,i,N,'%.0fs'%(time.time()-t0),flush=True)
    json.dump({**pg.evaluate("()=>({ev:__log.ev,c:__log.c,t0:window.__t0})"),'n':N},open(V+name+'.json','w'))
    if full:
        ff.stdin.close(); assert ff.wait()==0; os.rename(V+name+'_v.tmp.mp4',V+name+'_v.mp4')
    print('done',pg.evaluate("()=>__hc.X.res.map(x=>x?1:0).join('')"),k); b.close()

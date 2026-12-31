import sys,json,re,base64,subprocess,random,os
import numpy as np
SR=44100; V='/home/claude/vid/'; X='/home/claude/sfx/out/'
def dec(p=None,data=None):
    o=subprocess.run(['ffmpeg','-v','error','-i',p or '-','-f','f32le','-ac','1','-ar',str(SR),'-'],input=data,capture_output=True).stdout; return np.frombuffer(o,np.float32).astype(np.float64)
B={}
def buf(k):
    if k not in B:
        if k in('vyes','vno'):
            s=open('/home/claude/hcbd/src/05-yvoice.js').read(); m=re.search(k[1:]+r": \[(.*?)\]",s,re.S); B[k]=[dec(data=base64.b64decode(x)) for x in re.findall(r"'([^']+)'",m.group(1))]
        else: B[k]=dec(X+k+'.mp3') if os.path.exists(X+k+'.mp3') else None
    return B[k]
def loop(k):
    a=buf(k); cut=int(SR*.05); x=int(SR*.16); n=len(a)-2*cut-x; o=a[cut:cut+n].copy(); t=np.arange(x)/x; o[:x]=o[:x]*np.sqrt(t)+a[cut+n:cut+n+x]*np.sqrt(1-t); return o
for n in sys.argv[1:]:
    L=json.load(open(V+n+'.json')); N=int(L['n']/30*SR); out=np.zeros((N+SR*3,2)); rnd=random.Random(3); miss=set()
    for t,k,v,r,pan,d in L['ev']:
        a=buf(k)
        if a is None: miss.add(k); continue
        if isinstance(a,list): a=rnd.choice(a)
        idx=np.arange(0,len(a)-1,max(.2,r)); s=np.interp(idx,np.arange(len(a)),a)*v
        i=int((t-L['t0'])*SR); 
        if i<0 or i>=N: continue
        e=min(len(s),len(out)-i); th=(pan*.8+1)*np.pi/4; out[i:i+e,0]+=s[:e]*np.cos(th)*1.2; out[i:i+e,1]+=s[:e]*np.sin(th)*1.2
    ft=np.arange(len(L['c']))/30*SR; tt=np.arange(N)
    def cont(key,vol,rate,pan=None,base=None,g=1.):
        lp=loop(base); sm=lambda z:np.convolve(np.pad(z,2,'edge'),np.ones(5)/5,'valid'); v=np.interp(tt,ft,sm(np.array([c.get(vol,0) for c in L['c']])))*g
        if v.max()<.002: return
        r=np.interp(tt,ft,sm(np.array([c.get(rate,1) if rate else 1 for c in L['c']]))); ph=np.cumsum(r)%(len(lp)-1); s=np.interp(ph,np.arange(len(lp)),lp)*v; p=np.interp(tt,ft,sm(np.array([c.get(pan,0) if pan else 0 for c in L['c']]))); th=(p*.8+1)*np.pi/4; out[:N,0]+=s*np.cos(th)*1.2; out[:N,1]+=s*np.sin(th)*1.2
    cont('e0','v0','r0','p0','petrol'); cont('e1','v1','r1','p1','diesel'); cont('e2','v2','r2','p2','petrol'); cont('sk','skid','skidr',None,'skid'); cont('fi','fire',None,None,'fire'); cont('w','wind',None,None,'windL',.7)
    if n=='fall': lp=loop('seaL'); s=np.resize(lp,N)*.07; out[:N]+=s[:,None]
    out=out[:N]; out=np.tanh(out*1.15)/np.tanh(1.15); f=int(SR*.35); out[-f:]*=np.linspace(1,0,f)[:,None]; out*=.92/max(.3,np.abs(out).max()); print(n,'missing',miss,'peak',np.abs(out).max().round(2),'rms',np.sqrt((out**2).mean()).round(3),[np.sqrt((out[i:i+SR*3]**2).mean()).round(3) for i in range(0,N,SR*3)])
    w=V+n+'.wav'; subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','2','-ar',str(SR),'-i','-',w],input=out.astype(np.float32).tobytes(),check=True)
    if os.path.exists(V+n+'_v.mp4'):
        O=V+{'mega':'Mega_Ramp','smash':'Big_Smash','fall':'Bridge_Fall'}[n]+'.mp4'; subprocess.run(['ffmpeg','-y','-v','error','-i',V+n+'_v.mp4','-i',w,'-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-15:TP=-1.2:LRA=11','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',O],check=True); print(O,os.path.getsize(O)//1024//1024,'MB')

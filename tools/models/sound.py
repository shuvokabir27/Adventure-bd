# every sound of the walk, made from nothing: numpy for noises and engines, espeak-ng (bn) for the far-off talk. writes kuakata/sound.json (mp3 inside)
import numpy as np,ctypes,json,base64,subprocess,math,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
import espeakng_loader as EL
SR=24000;R=np.random.default_rng(7);OUT='/home/claude/kuakata-game/kuakata/sound.json';B={}
N=lambda s:int(s*SR);noise=lambda s:R.normal(size=N(s));T=lambda s:np.arange(N(s))/SR
def bp(x,lo,hi,o=2):
    if lo and hi:return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
    return sosfilt(butter(o,hi or lo,'low' if hi else 'high',fs=SR,output='sos'),x)
nrm=lambda x,p=.9:x/max(np.abs(x).max(),1e-9)*p
dec=lambda s,t:np.exp(-T(s)/t)
def put(n,x,loop=0,p=.9,br=56):
    x=nrm(x,p);
    if loop:k=N(.12);x=np.concatenate([x[-k:],x,x[:k]])
    else:f=min(len(x)//4,N(.012));x=x.copy();x[-f:]*=np.linspace(1,0,f)
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a',f'{br}k','-f','mp3','-'],input=x.astype('<f4').tobytes(),capture_output=True);assert r.returncode==0,r.stderr[-300:]
    B[n]=[round(loop,3),base64.b64encode(r.stdout).decode()];open(f'snd/{n}.f32','wb').write(x.astype('<f4').tobytes())
def circ(x,s,f=1.):   # make the tail run into the head
    n=N(s);k=N(f);y=x[:n].copy();w=np.linspace(0,1,k);y[:k]=y[:k]*np.sqrt(w)+x[n:n+k]*np.sqrt(1-w);return y
def room(x,t=.5,mix=.3,hi=3500):
    ir=bp(noise(t*1.6)*dec(t*1.6,t/3),200,hi);ir/=np.sqrt((ir**2).sum());y=fftconvolve(x,ir)*mix;y[:len(x)]+=x;return y
# --- speech
class Say:
    def __init__(s):
        s.l=ctypes.cdll.LoadLibrary(EL.get_library_path());s.r=s.l.espeak_Initialize(1,500,EL.get_data_path().encode(),0);assert s.r>0,s.r;s.buf=[]
        CB=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.POINTER(ctypes.c_short),ctypes.c_int,ctypes.c_void_p)
        def f(w,n,e):
            if n and w:s.buf.append(np.ctypeslib.as_array(w,(n,)).copy())
            return 0
        s.cb=CB(f);s.l.espeak_SetSynthCallback(s.cb)
    def __call__(s,t,v='bn',rate=165,pitch=50,rng=60):
        s.buf=[];assert s.l.espeak_SetVoiceByName(v.encode())==0,v;s.l.espeak_SetParameter(1,rate,0);s.l.espeak_SetParameter(3,pitch,0);s.l.espeak_SetParameter(4,rng,0);b=t.encode();s.l.espeak_Synth(b,len(b)+1,0,0,0,1,None,None);s.l.espeak_Synchronize()
        x=np.concatenate(s.buf).astype(float)/32768;return resample_poly(x,SR,s.r)
say=Say();V=['bn+m1','bn+m3','bn+m7','bn+f2','bn+f3','bn+f4','bn+m2','bn+m5','bn+f5','bn+f1']
LINES=['আসেন ভাই, চা খেয়ে যান','কত করে দিচ্ছেন','চলো সৈকতে যাই','ছবিটা একটু তুলে দাও তো','আজকে অনেক বাতাস','ডাব লাগবে নাকি ভাই, ঠান্ডা ডাব','আম্মু, আমি ওখানে যাব','রুম কি খালি আছে','সূর্যাস্ত দেখতে কখন যাবে','মাছটা একদম তাজা','এই রিকশা, যাবেন নাকি','কী সুন্দর লাগছে','আস্তে হাঁটো','ওই দিকে ঝিনুকের দোকান','দুপুরে কী খাবে বলো','কালকে সকালে ফিরব']
def person(t,i,far=0.):
    x=say(t,V[i%len(V)],int(R.uniform(150,185)),int(R.uniform(35,65)),75);n=len(x);wob=1+.12*bp(R.normal(size=n),None,6)/max(1e-9,.05);x=x*np.clip(wob,.5,1.5);return bp(x,180,3400-1500*far)
for i in range(10):put(f'say{i}',room(person(LINES[[0,5,2,3,11,9,10,6,4,8][i]],i*3+1),.35,.35),br=40,p=.8)
def babble(s,nv,far,seed):
    n=N(s+1);y=np.zeros(n+N(8))
    for v in range(nv):
        at=R.uniform(-2,1.5);g=R.uniform(.35,1.)*(1-.4*far)
        while at<s+1:
            x=person(' '.join(R.choice(LINES,2)),v+seed,far)*g;a=max(0,int(at*SR));y[a:a+len(x)]+=x[:len(y)-a];at+=len(x)/SR+R.uniform(.2,2.6)
    y=room(y,.7,.55,2400);return circ(y[:n],s)
put('town',babble(14,11,.45,0),14,.7,48);put('lobby',room(babble(11,4,.6,5),1.,.6,2000)[:N(11)],0,.6,40)
lob=babble(11,4,.7,5);put('lobby',lob,11,.6,40)
# --- the sea, wind in leaves, insects, a room
s=18;x=np.zeros(N(s+1))
for i in range(11):
    c=R.uniform(-1,s+1);w=R.uniform(1.4,2.6);e=np.exp(-((T(s+1)-c)/w)**2)*np.where(T(s+1)>c,.8+.2*0,1.);x+=bp(noise(s+1),180,R.uniform(900,2600))*e*R.uniform(.5,1.)
x+=bp(noise(s+1),60,420)*.55;put('sea',circ(x,s),s,.8,48)
s=12;x=bp(noise(s+1),300,2600)*.10*(1+.6*np.sin(2*math.pi*T(s+1)*.17))
for f,r_ in((4300,17),(5100,23),(3700,11)):x+=np.sin(2*math.pi*f*T(s+1))*np.clip(np.sin(2*math.pi*r_*T(s+1)),0,1)**2*(.5+.5*np.sin(2*math.pi*T(s+1)/R.uniform(3,6)))*.05
for i in range(16):
    a=R.uniform(0,s);d=R.uniform(.08,.2);f0=R.uniform(1800,3600);k=R.integers(2,5)
    for j in range(k):t=T(d);q=np.sin(2*math.pi*(f0*t+R.uniform(-1,1)*2500*t*t))*np.sin(math.pi*t/d)**2*.16;p=int((a+j*d*1.5)*SR);x[p:p+len(q)]+=q[:max(0,len(x)-p)]
put('wood',circ(x,s),s,.7,56)
# --- engines: a running loop whose speed is changed while it plays
def eng(f,s,har,rough,hiss):
    t=T(s);ph=2*math.pi*f*t;x=sum(a*np.sin(ph*k+k*k*.7) for k,a in har);q=np.repeat(R.normal(size=int(f*s)+1),int(SR/f)+1)[:len(t)];q=np.interp(np.arange(len(t)),np.linspace(0,len(t),int(f*s)),1+rough*R.normal(size=int(f*s)));return np.tanh(x*q*1.3)+hiss*bp(noise(s),150,1500)*.5
put('eng',circ(eng(50,2.2,[(1,1),(2,.8),(3,.5),(4,.45),(6,.3),(8,.22),(11,.12)],.10,.35),2,.1),2,.8);put('bus',circ(eng(30,2.2,[(1,1),(2,.7),(3,.8),(5,.4),(6,.4),(9,.25),(12,.15)],.18,.6),2,.1),2,.8)
t=T(2);put('moto',np.sin(2*math.pi*210*t+1.5*np.sin(2*math.pi*35*t))*.5+np.sin(2*math.pi*420*t)*.25+np.sin(2*math.pi*1260*t)*.06+bp(noise(2),300,2400)*.12,2,.7);x=np.zeros(N(1.5));k=np.concatenate([bp(noise(.05),60,500)*dec(.05,.012)])
for i in range(15):x[int(i*.1*SR):int(i*.1*SR)+len(k)]+=k*R.uniform(.8,1.1)
put('boat',x+bp(noise(1.5),50,240)*.12,1.5,.8)
# --- horns, bell
def horn(fs,d,q=0):
    t=T(d);x=sum(np.tanh(2.2*np.sin(2*math.pi*f*t)) for f in fs);e=np.clip(t/.02,0,1)*np.clip((d-t)/.04,0,1);return room(bp(x*e,250,3200),.3,.25)
put('horn',horn((392,494),.42));put('horn2',np.concatenate([horn((520,655),.16),np.zeros(N(.05)),horn((520,655),.24)]));put('horn3',horn((233,294,349),.8))
x=np.zeros(N(1.1))
for i in range(9):a=N(i*.062);q=sum(g*np.sin(2*math.pi*f*T(.4)) for f,g in((2350,1),(3720,.6),(5210,.3)))*dec(.4,.07);x[a:a+len(q)]+=q*(.6+.4*(i%2))
put('bell',x);t=T(4);put('gong',sum(g*np.sin(2*math.pi*f*t)*np.exp(-t/d) for f,g,d in((196,1,1.8),(294,.5,1.3),(523,.45,.9),(812,.3,.5),(1243,.2,.3))))
# --- feet: heel, then the sole. three of each so they never sound stamped
def step(kind):
    x=np.zeros(N(.32));a=lambda at,q:x.__setitem__(slice(N(at),N(at)+len(q)),x[N(at):N(at)+len(q)]+q)
    if kind=='sand':a(.0,bp(noise(.16),250,2600)*np.sin(np.linspace(0,math.pi,N(.16)))**1.5*.8);a(.09,bp(noise(.18),500,3800)*np.sin(np.linspace(0,math.pi,N(.18)))**2*.45);a(0,np.sin(2*math.pi*70*T(.08))*dec(.08,.02)*.5)
    if kind=='hard':a(0,bp(noise(.05),700,5200)*dec(.05,.006)*1.2);a(0,np.sin(2*math.pi*R.uniform(125,150)*T(.09))*dec(.09,.018)*.8);a(.07,bp(noise(.10),900,4200)*dec(.10,.024)*.32)
    if kind=='woodf':a(0,sum(g*np.sin(2*math.pi*f*R.uniform(.96,1.04)*T(.2))*dec(.2,d) for f,g,d in((108,1,.05),(210,.7,.035),(395,.35,.02))));a(0,bp(noise(.04),600,3000)*dec(.04,.006)*.6)
    if kind=='soft':a(0,bp(noise(.14),90,900)*np.sin(np.linspace(0,math.pi,N(.14)))**1.3*.8);a(0,np.sin(2*math.pi*80*T(.08))*dec(.08,.02)*.7)
    return x
for k in('sand','hard','woodf','soft'):
    for i in range(3):put(f'{k}{i}',step(k),p=.9,br=48)
# --- a crash: blow, tearing sheet metal, glass, bits rolling away
def metal(d,n,lo,hi,t0,t1):
    x=np.zeros(N(d))
    for _ in range(n):
        f=R.uniform(lo,hi);a=R.exponential(t0);q=R.uniform(.02,t1);m=T(min(q*6,d));y=np.sin(2*math.pi*f*m+R.uniform(0,6)+3*np.sin(2*math.pi*f*.37*m))*np.exp(-m/q)*R.uniform(.2,1);p=N(a)
        if p<len(x):y=y[:len(x)-p];x[p:p+len(y)]+=y
    return x
def glass(d,n):
    x=np.zeros(N(d))
    for _ in range(n):
        a=min(d-.05,R.exponential(d*.22));f=R.uniform(2600,9000);m=T(.09);y=np.sin(2*math.pi*f*m)*np.exp(-m/R.uniform(.006,.025))*R.uniform(.1,1);p=N(a);y=y[:len(x)-p];x[p:p+len(y)]+=y
    return x
def crash(d,big):
    x=np.zeros(N(d));b=np.sin(2*math.pi*(62*T(.5)-30*T(.5)**2))*dec(.5,.11)*2.2;x[:len(b)]+=b*big;c=bp(noise(.5),90,3800)*dec(.5,.09)*1.9;x[:len(c)]+=c;x+=metal(d,int(70*big),180,2600,.10*big,.16)*.32;x+=np.pad(bp(noise(d*.7)*np.repeat(R.uniform(0,1,60),N(d*.7)//60+1)[:N(d*.7)],500,3200),(0,len(x)-N(d*.7)))*dec(d,.35*big)*.5;g=glass(d,int(120*big));x+=g*.30;return room(np.tanh(x*1.2),.6,.3,5000)
put('crash',crash(2.6,1.25),p=.98,br=80);put('bump',crash(1.1,.55),p=.9,br=64);put('roll',room(np.tanh(metal(1.3,60,140,1900,.16,.12)*.5+np.pad(bp(noise(.4),70,1600)*dec(.4,.07)*1.6,(0,N(.9)))),.4,.3),p=.95,br=64);put('glass',room(glass(1.2,150),.3,.2),br=64)
d=1.1;t=T(d);x=sum(np.sin(2*math.pi*np.cumsum(f*(1+.02*bp(noise(d),None,18)/.03)-90*t)/SR) for f in(930,1240,1710))+bp(noise(d),700,2600)*.8;put('skid',x*np.clip(t/.05,0,1)*np.clip((d-t)/.3,0,1))
# --- doors, lift, gull
x=np.zeros(N(.7));q=bp(noise(.05),900,4500)*dec(.05,.006);x[:len(q)]+=q;x[N(.09):N(.09)+len(q)]+=q*.8;t=T(.45);x[N(.16):N(.16)+len(t)]+=bp(np.sign(np.sin(2*math.pi*(95*t+40*t*t)))*R.normal(size=len(t)),300,1500)*.10*np.sin(math.pi*t/.45);put('door',room(x,.4,.3));t=T(1.4);put('ding',(np.sin(2*math.pi*988*t)*np.exp(-t/.35)+np.concatenate([np.zeros(N(.35)),np.sin(2*math.pi*784*T(1.05))*np.exp(-T(1.05)/.4)]))*.7)
t=T(3);put('lift',(np.sin(2*math.pi*58*t)+.5*np.sin(2*math.pi*116*t)+bp(noise(3),60,400)*.5)*np.clip(t/.5,0,1)*np.clip((3-t)/.6,0,1),br=40)
for i in range(3):
    x=np.zeros(N(1.3));p=0
    for j in range(R.integers(2,4)):d=R.uniform(.22,.38);t=T(d);f=R.uniform(1050,1350)*(1+.55*np.sin(math.pi*t/d)**.7-.25*t/d);ph=2*math.pi*np.cumsum(f)/SR;y=sum(np.sin(ph*k)*g for k,g in((1,1),(2,.7),(3,.4),(4,.2)))*np.sin(math.pi*t/d)**.6;a=N(p);y=y[:max(0,len(x)-a)];x[a:a+len(y)]+=y;p+=d+R.uniform(.03,.1)
    put(f'gull{i}',room(x,.5,.25))
json.dump(B,open(OUT,'w'),separators=(',',':'));print(len(B),os.path.getsize(OUT),{k:len(v[1])*3//4 for k,v in B.items()})

# quiet feet on five kinds of ground, wind in the leaves, birds far off. puts them into kuakata/sound.json
import numpy as np,json,base64,subprocess,math
from scipy.signal import butter,sosfilt,fftconvolve
SR=32000;R=np.random.default_rng(41);F='/home/claude/kuakata-game/kuakata/sound.json';B=json.load(open('/tmp/sound_346.json'))
N=lambda s:int(s*SR);T=lambda s:np.arange(N(s))/SR;ns=lambda s:R.normal(size=N(s))
def bp(x,lo,hi,o=2):
    w=[lo,hi] if lo and hi else (hi or lo);return sosfilt(butter(o,w,'band' if lo and hi else 'low' if hi else 'high',fs=SR,output='sos'),x)
def env(s,a,d):t=T(s);return (1-np.exp(-t/a))*np.exp(-t/d)
def room(x,t,mix,hi):
    ir=bp(ns(t)*np.exp(-T(t)/(t/4)),150,hi);ir/=np.sqrt((ir**2).sum());y=fftconvolve(x,ir)*mix;y[:len(x)]+=x;return y
def put(n,x,loop=0,p=.8,br=64,E=0):
    x=x/max(np.abs(x).max(),1e-9)*p
    if E:x*=E/np.sqrt((bp(x,400,5000)**2).sum()/SR);m=np.abs(x).max();x*=min(1,.95/m)   # all alike to a small speaker
    if loop:k=N(.13);x=np.concatenate([x[-k:],x,x[:k]])
    else:f=N(.03);x[-f:]*=np.linspace(1,0,f)
    x.astype('<f4').tofile(f'/tmp/snd/{n}.f32')
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a',f'{br}k','-f','mp3','-'],input=x.astype('<f4').tobytes(),capture_output=True);assert not r.returncode,r.stderr
    B[n]=[round(loop,3),base64.b64encode(r.stdout).decode()]
def add(x,at,q):a=N(at);x[a:a+len(q)]+=q[:len(x)-a]
def grains(s,n,lo,hi,d,shape):   # many small bits giving way under the sole
    x=np.zeros(N(s)+N(.05))
    for i in range(n):
        u=R.beta(*shape)*s;l=R.uniform(.5,1.6)*d;q=bp(ns(.03),lo*R.uniform(.8,1.3),hi*R.uniform(.7,1.1))*np.exp(-T(.03)/l);add(x,u,q*R.uniform(.2,1.)**1.6)
    return x[:N(s)]
def step(k):
    x=np.zeros(N(.36));th=lambda f,g,d,at=0:add(x,at,np.sin(2*math.pi*f*T(.12)*(1-.12*T(.12)/.12))*env(.12,.003,d)*g)
    toe=R.uniform(.085,.115)
    if k=='tar':   # rubber on the road: a dull tap, a breath of grit
        th(R.uniform(88,108),.30,.020);add(x,0,bp(ns(.10),420,2300)*env(.10,.0022,.012)*1.0);add(x,.004,grains(.05,16,1400,4200,.0022,(1.5,3))*.20);add(x,toe,bp(ns(.09),350,1900)*env(.09,.006,.018)*.30);add(x,toe,grains(.09,22,1600,4600,.0022,(1.6,2.4))*.12);hi=4600
    if k=='dirt':  # trodden earth: soft weight, crumbs
        th(R.uniform(68,82),.34,.026);add(x,0,bp(ns(.14),260,1300)*env(.14,.006,.028)*.9);add(x,.005,grains(.13,46,700,3000,.0035,(1.5,2.6))*.55);add(x,toe,grains(.13,38,800,3300,.0032,(1.8,2.4))*.40);hi=3800
    if k=='grass': # blades bend, brush and spring back
        th(R.uniform(62,74),.30,.028)
        for at,g,s in((.0,.8,.15),(toe*.8,.62,.19)):
            w=np.sin(np.linspace(0,math.pi,N(s)))**1.4;f=np.interp(np.linspace(0,1,N(s)),np.linspace(0,1,14),R.uniform(.25,1.,14));add(x,at,bp(ns(s),1100,R.uniform(4200,5400))*w*f*g*.62)
        add(x,.01,grains(.22,26,1500,5000,.003,(1.6,1.8))*.26);hi=5600
    if k=='sand':
        th(R.uniform(58,70),.28,.03);add(x,0,bp(ns(.17),260,1900)*np.sin(np.linspace(0,math.pi,N(.17)))**1.5*.75);add(x,toe,bp(ns(.18),420,2600)*np.sin(np.linspace(0,math.pi,N(.18)))**2*.42);add(x,.01,grains(.22,60,900,3200,.002,(1.6,2))*.16);hi=3600
    if k=='hard':
        th(R.uniform(105,128),.7,.018);add(x,0,bp(ns(.08),350,2100)*env(.08,.0016,.009));add(x,toe,bp(ns(.08),500,2400)*env(.08,.004,.014)*.28);x=room(x,.25,.18,2400)[:N(.36)];hi=4200
    if k=='woodf':
        for f,g,d in((112,.45,.04),(236,.5,.03),(412,.40,.018)):th(f*R.uniform(.96,1.04),g,d)
        add(x,0,bp(ns(.06),300,1700)*env(.06,.002,.008)*.45);add(x,toe,bp(ns(.08),300,1500)*env(.08,.005,.016)*.22);hi=3200
    if k=='soft':
        th(R.uniform(70,82),.4,.024);add(x,0,bp(ns(.14),160,1000)*np.sin(np.linspace(0,math.pi,N(.14)))**1.3*.7);hi=1800
    return bp(x,45,hi)
for k in('tar','dirt','grass','sand','hard','woodf','soft'):
    for i in range(5):put(f'{k}{i}',step(k),E=.030)
# leaves in a light wind, nothing shrill in it
s=14;x=ns(s+1);m=np.interp(np.arange(len(x)),np.linspace(0,len(x),24),R.uniform(.45,1.,24));y=bp(x*m,220,1300)+.30*bp(ns(s+1)*np.roll(m,N(3)),1100,2400);n=N(s);k=N(1.);w=np.linspace(0,1,k);z=y[:n].copy();z[:k]=y[:k]*np.sqrt(w)+y[n:n+k]*np.sqrt(1-w);put('wood',z,s,.6,48)
# birds, each heard from some way off
def note(f,d,g=1.,vib=0,h=.10):   # f: heights through the note
    t=T(d);q=np.interp(t,np.linspace(0,d,len(f)),f)*(1+vib*np.sin(2*math.pi*24*t));p=2*math.pi*np.cumsum(q)/SR;e=np.sin(np.linspace(0,math.pi,len(t)))**.8;return(np.sin(p)+h*np.sin(2*p))*e*g
def song(L,hi=3400):
    x=np.zeros(N(max(a+len(q)/SR for a,q in L)+.05))
    for a,q in L:add(x,a,q)
    return bp(room(x,1.1,.75,2600),250,hi)
put('bird0',song([(0,note([1900,2250,2100],.16)),(.20,note([2400,2700,2300],.20,.9)),(.46,note([2100,1750],.22,.8)),(.74,note([2300,2550,2050],.26,.7))]),0,.6)   # doel
put('bird1',song([(0,note([780,900],.20,.8)),(.24,note([980,1300,1260],.42,1.)),(1.15,note([820,940],.20,.7)),(1.39,note([1040,1370,1320],.42,.9))],2600),0,.6)   # kokil
put('bird2',song([(0,note([500,560,520],.24,.8,.012)),(.32,note([540,600,560],.36,1.,.012)),(.80,note([500,540],.26,.7)),(1.7,note([500,560,520],.24,.6,.012)),(2.02,note([540,600,560],.36,.8,.012))],1600),0,.6)   # ghughu
put('bird3',song([(i*.17+R.uniform(0,.03),note([2500,2850,2350],.075,R.uniform(.5,1.))) for i in range(5)],3300),0,.6)
put('bird4',song([(0,note([1500,1900,1700],.14)),(.18,note([1750,2050,1600],.15)),(.40,note([1600,1980,1500],.24,.9))],3000),0,.6)   # bulbuli
json.dump(B,open(F,'w'),separators=(',',':'));print(len(json.dumps(B)))

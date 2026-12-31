# engines and horns, each kind its own: firing pulses of the right number of cylinders through its own pipe, knock, valves, air, turbo. adds to kuakata/sound.json (after sound.py)
import numpy as np,json,base64,subprocess,math,os,sys
SR=32000;R=np.random.default_rng(11);OUT='/home/claude/kuakata-game/kuakata/sound.json';B=json.load(open(OUT));os.makedirs('/home/claude/kk/snd',exist_ok=True);pi=math.pi
def ff(x,h):n=len(x);k=np.zeros(n);m=min(n,len(h));k[:m]=h[:m];return np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(k),n)   # everything runs round in a ring, so a loop has no seam
def band(x,lo,hi,s=2):
    f=np.fft.rfftfreq(len(x),1/SR);g=1/np.sqrt(1+(f/hi)**(2*s))
    if lo:g=g*(f/lo)**s/np.sqrt(1+(f/lo)**(2*s))
    return np.fft.irfft(np.fft.rfft(x)*g,len(x))
def loud(x):   # level as the ear (and a phone's small speaker) weighs it
    f=np.fft.rfftfreq(len(x),1/SR)+1e-3;f2=f*f;A=12194**2*f2*f2/((f2+20.6**2)*np.sqrt((f2+107.7**2)*(f2+737.9**2))*(f2+12194**2))*1.26;return np.sqrt((np.fft.irfft(np.fft.rfft(x)*A,len(x))**2).mean())
def put(n,x,loop=0,br=64,lv=None):
    x=x-x.mean()
    if lv:x=x*lv/loud(x)
    p=np.abs(x).max()
    if p>.93:x=np.tanh(x/p*1.6)/math.tanh(1.6)*.93 if lv else x/p*.93
    if loop:k=int(.12*SR);x=np.concatenate([x[-k:],x,x[:k]])
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a',f'{br}k','-f','mp3','-'],input=x.astype('<f4').tobytes(),capture_output=True);assert r.returncode==0,r.stderr[-300:]
    B[n]=[round(loop,5),base64.b64encode(r.stdout).decode()];x.astype('<f4').tofile(f'/home/claude/kk/snd/{n}.f32')
def fire(n,L,at,amp):
    x=np.zeros(n);p=(at/L*n)%n;i=np.floor(p).astype(int);f=p-i;np.add.at(x,i%n,amp*(1-f));np.add.at(x,(i+1)%n,amp*f);return x
def engine(K,rpm,secs=1.9):
    """K: ang firing angles in one cycle of 720 degrees, unev difference between cylinders, var from stroke to stroke, pipe [(Hz, ring s, level)], w width of the blow in degrees,
    kn knock level, kf its band, kt its length, va valves, air, sat, turbo (Hz at that speed, level), whine (teeth, level), rat body rattle, top"""
    cyc=120/rpm;m=max(2,round(secs/cyc));L=m*cyc;n=round(L*SR);A=np.array(K['ang'],float);c=len(A);rs=np.random.default_rng(K.get('seed',1));own=1+K['unev']*rs.normal(size=c)
    at=(np.arange(m)[:,None]+A[None]/720).ravel()*cyc;at=at+R.normal(size=len(at))*cyc/720*K.get('jit',1.2);amp=np.tile(own,m)*(1+K['var']*R.normal(size=m*c));x=fire(n,L,at,amp)
    w=K['w']/6/rpm;t=np.arange(int(min(L,.25)*SR))/SR;blow=(t/w)*np.exp(1-t/w)-.42*(t/(2.4*w))*np.exp(1-t/(2.4*w));y=ff(x,blow/np.abs(blow).sum()*60)
    e=ff(x,sum(a*np.sin(2*pi*f*t)*np.exp(-t/d) for f,d,a in K['pipe']))*w*220;y=y+e;nz=lambda:R.normal(size=n);u=lambda q:q/np.sqrt((q*q).mean()+1e-12)
    y=u(np.tanh(u(y)*K['sat']*.8));y=u(y+1.5*band(y,260,5000)*K.get('br',1))   # pipe first; knock, valves and air lie on top of it, each at its own level
    kn=ff(x,np.exp(-t/K['kt'])*np.clip(t/.0002,0,1));k_=band(nz()*np.maximum(kn,0),*K['kf'],2);y=y+K['kn']*u(k_)*(1.15-.35*rpm/K['ref'])
    if K['va']:v=fire(n,L,(np.arange(m*c*2)+.37)*cyc/c/2,1+.35*R.normal(size=m*c*2));y=y+K['va']*u(band(nz()*np.maximum(ff(v,np.exp(-t/.0009)),0),2200,7000))
    y=y+K['air']*.8*u(band(nz()*(.55+.45*np.clip(ff(x,np.exp(-t/(.18*cyc))),0,2)),250,2600))*(rpm/K['ref'])**.8
    y=u(y)*.45;T_=np.arange(n)/SR
    def tone(f,a,wob=.004):f=round(f*L)/L;return a*np.sin(2*pi*f*T_+wob*f*L/(2*pi)*np.sin(2*pi*T_/L))
    if K.get('turbo'):f,a=K['turbo'];s=rpm/K['ref'];y=y+tone(f*s**.8,a*s*s)+band(nz(),f*s**.8*.9,f*s**.8*1.1)*a*s*s*1.5
    if K.get('whine'):f,a=K['whine'];s=rpm/K['ref'];y=y+tone(f*s,a)+tone(2*f*s,a*.45)+tone(3*f*s,a*.2)
    if K.get('rat'):
        q=ff(x,np.sin(2*pi*11*t)*np.exp(-t/.05));g=np.clip(np.abs(q)/np.abs(q).max()-.35,0,1);y=y+K['rat']*.33*u(sum(ff(nz()*g,np.sin(2*pi*f*t)*np.exp(-t/.010))*.09 for f in(780,1320,2150)))
    return band(y,45,K['top'],2),L
ev=lambda c:[720/c*i for i in range(c)]
E=dict(
 # small petrol saloon: even, soft, a little valve tick, a hollow note from the tail pipe
 car=dict(r=(800,2300,4600),ang=ev(4),unev=.05,var=.05,w=34,pipe=[(92,.022,.8),(184,.016,.6),(335,.010,.42),(610,.006,.25),(1150,.003,.12)],kn=0.1,kf=(900,2600),kt=.0012,va=0.12,air=.30,sat=.8,top=4200,ref=4600),
 # big petrol six of a pajero: deeper, thicker
 suv=dict(r=(700,1900,3900),ang=ev(6),unev=.09,var=.06,w=40,pipe=[(68,.030,1.),(136,.022,.8),(240,.013,.5),(470,.008,.32),(880,.004,.16)],kn=0.14,kf=(700,2300),kt=.0014,va=0.09,air=.34,sat=1.05,top=3800,ref=3900),
 # microbus: 2.8 diesel under the seat, closed in; fast light clatter and a hiss of the turbo
 micro=dict(r=(780,1900,3400),ang=ev(4),unev=.10,var=.09,w=30,pipe=[(105,.018,.7),(215,.012,.5),(420,.008,.40),(760,.005,.28)],kn=0.42,kf=(1100,3600),kt=.0010,va=0.07,air=.30,sat=.9,top=4600,ref=3400,turbo=(5200,.018)),
 # the old open beach jeep: rough four-cylinder diesel, bare pipe, loose body
 jeep=dict(r=(680,1600,2900),ang=ev(4),unev=.24,var=.16,w=27,jit=2.6,pipe=[(84,.026,1.),(170,.018,.9),(300,.013,.75),(560,.009,.55),(980,.005,.35)],kn=0.6,kf=(800,3200),kt=.0016,va=0.08,air=.22,sat=1.5,top=4400,ref=2900,rat=.22,seed=4),
 # sports car: flat-plane eight, high and hard
 sport=dict(r=(1050,3400,7000),ang=ev(8),unev=.16,var=.05,w=46,pipe=[(120,.024,.9),(245,.018,1.),(490,.013,.95),(820,.009,.75),(1450,.006,.5),(2300,.003,.3)],kn=0.05,kf=(1500,4500),kt=.0008,va=0.05,air=.30,sat=1.9,top=7000,ref=7000,seed=3),
 # military: big lazy vee eight, firing unevenly to each side, a burble
 mili=dict(r=(620,1400,2600),ang=[0,95,180,262,360,448,540,640],unev=.22,var=.10,w=38,pipe=[(62,.036,1.1),(118,.026,1.),(228,.016,.7),(430,.010,.45),(760,.005,.25)],kn=0.34,kf=(700,2600),kt=.0018,va=0.05,air=.36,sat=1.35,top=3600,ref=2600,whine=(610,.030),seed=6),
 # truck: six-cylinder diesel without turbo, slow hard knock, straight-cut gears, boards that rattle
 truck=dict(r=(540,1150,2100),ang=ev(6),unev=.17,var=.13,w=30,jit=2.,pipe=[(58,.040,1.1),(112,.028,1.),(205,.018,.85),(390,.012,.6),(690,.007,.4)],kn=0.62,kf=(600,2500),kt=.0024,va=0.06,air=.34,sat=1.5,top=3500,ref=2100,whine=(430,.045),rat=.20,seed=8),
 # long-distance coach: turbo six at the back, rounder, a clear whistle that climbs
 coach=dict(r=(580,1200,2200),ang=ev(6),unev=.08,var=.07,w=36,pipe=[(54,.044,1.1),(106,.032,1.),(190,.020,.7),(350,.011,.42)],kn=0.32,kf=(700,2300),kt=.0020,va=0.04,air=.46,sat=1.15,top=3200,ref=2200,turbo=(2700,.085),seed=9),
 # the old bus with bars: worn six, hoarse, everything on it shakes
 tata=dict(r=(520,1150,2150),ang=ev(6),unev=.30,var=.18,w=26,jit=3.,pipe=[(66,.036,1.),(130,.026,1.),(260,.017,.95),(520,.011,.75),(900,.006,.5)],kn=0.66,kf=(800,2900),kt=.0022,va=0.07,air=.30,sat=1.9,top=3900,ref=2150,whine=(560,.055),rat=.34,seed=12),
 # motorcycle: one cylinder, every second turn a bang
 moto=dict(r=(1300,3400,6800),ang=[0],unev=0,var=.09,w=52,pipe=[(135,.018,1.),(290,.012,1.),(540,.008,.8),(980,.005,.55),(1700,.003,.3)],kn=0.22,kf=(1500,4200),kt=.0012,va=0.12,air=.18,sat=1.4,top=5200,ref=6800,seed=2))
W=dict(car=.075,suv=.085,micro=.085,jeep=.095,sport=.11,mili=.095,truck=.10,coach=.09,tata=.105,moto=.075)
INFO={}
for k,K in E.items():
    for i,q in enumerate(K['r']):x,L=engine(K,q);put(f'{k}{i}',x,L,64,W[k]*(.82,.95,1.)[i]);INFO[f'{k}{i}']=(q,q/120*len(K['ang']))
# easy bike: no engine at all, a motor whine out of the back axle, brushes, a chain, thin tin
for i,(f,rate) in enumerate(((310,9),(760,22))):
    L=2.;n=int(L*SR);t=np.arange(n)/SR;w=lambda f,a,p=0:a*np.sin(2*pi*round(f*L)/L*t+p+1.1*np.sin(2*pi*t/L));am=1+.16*np.sin(2*pi*rate*t)+.07*np.sin(2*pi*rate*2*t+1);x=(w(f,.5)+w(2*f,.30,1)+w(3*f,.12,2)+w(f*1.5,.16)+w(f*6.02,.05))*am+band(R.normal(size=n),500,3500)*.13*am
    c=fire(n,L,(np.arange(int(rate*L))+.2)/rate,1+.5*R.normal(size=int(rate*L)));tt=np.arange(int(.05*SR))/SR;x+=ff(c,(np.sin(2*pi*1650*tt)+.6*np.sin(2*pi*2700*tt))*np.exp(-tt/.006))*.22;put(f'ev{i}',x,L,56,.05+.015*i)
# ---------- horns
def disc(fs,d,hot=2700,q=1.5,rough=0.,at=.012,sag=.015):   # a steel disc hit by a magnet: hard edge, a bright hump
    n=int((d+.12)*SR);t=np.arange(n)/SR;e=np.clip(t/at,0,1)**.7*np.exp(-np.clip(t-d,0,1)/.018);y=0
    for f in fs:
        p=np.cumsum(f*(1-sag*np.exp(-t/.03)-.03*np.clip((t-d)/.05,0,1))*(1+rough*.012*np.interp(t,np.linspace(0,d+.2,60),R.normal(size=60))))/SR;h=0
        for k in range(1,int(9000/f)):h=h+np.sin(2*pi*p*k+k*k*.31)*(k**-.75*.55+1.5*math.exp(-(math.log(k*f/hot)*q)**2))
        y=y+h
    if rough:y=y*(1+.35*rough*np.sign(np.sin(2*pi*t*fs[0]/4)))
    return y*e
def trumpet(fs,d,at=.055,br=1.,rel=.06,fall=.05):   # air through a long trumpet: swells into its note, brassy, falls off as the air runs out
    n=int((d+.3)*SR);t=np.arange(n)/SR;e=np.clip(t/at,0,1)**1.3*np.exp(-np.clip(t-d,0,1)/rel);y=0
    for j,f in enumerate(fs):
        g=f*(1-.045*np.exp(-t/.035)-fall*np.clip((t-d)/.2,0,1))*(1+.0022*np.sin(2*pi*(5.1+j)*t+j));p=np.cumsum(g)/SR
        for k in range(1,int(7000/f)):y=y+np.sin(2*pi*p*k+k*.9*j)*k**-(1.05/br)*(1-np.exp(-(k*f/330)**2))*np.clip(e*1.6-k*.012,0,1)/len(fs)
    return y*e+band(R.normal(size=n),900,5000)*.10*e
def seq(L):
    n=max(int((a+.6)*SR)+len(x) for a,x in L);y=np.zeros(n)
    for a,x in L:i=int(a*SR);y[i:i+len(x)]+=x/np.sqrt((x*x).mean())
    m=np.nonzero(np.abs(y)>1e-3*np.abs(y).max())[0][-1];return y[:m+200]
def out(x,rt=.22,mix=.20):   # open air: a short answer from the houses
    n=len(x)+int(rt*1.4*SR);t=np.arange(int(rt*1.4*SR))/SR;ir=R.normal(size=len(t))*np.exp(-t/(rt/4));ir/=np.sqrt((ir*ir).sum());z=np.zeros(n);z[:len(x)]=x;N=2*n;y=np.fft.irfft(np.fft.rfft(z,N)*np.fft.rfft(ir,N),N)[:n];y=z+mix*y;y[-300:]*=np.linspace(1,0,300);return y
H=dict(
 h_car=out(disc((415,498),.42)),                                     # saloon: two clean notes, one press
 h_suv=out(disc((349,440),.55,2100,1.3)),                            # pajero: lower and fuller
 h_micro=out(seq([(0,disc((455,560),.17,3000)),(.25,disc((455,560),.34,3000))])),   # microbus: quick double
 h_jeep=out(disc((318,),.55,1700,1.1,1.,.02,.03)),                   # old jeep: one hoarse buzzer
 h_sport=out(seq([(0,disc((523,659),.13,3300,1.6)),(.18,disc((523,659),.24,3300,1.6))])),
 h_mili=out(trumpet((247,311),.75,.04,.9),.3),
 h_truck=out(trumpet((175,220,262),1.05,.07,1.1),.35,.28),           # truck: long low air horn
 h_coach=out(seq([(0,trumpet((370,466),.15,.02,1.05,.03,.02)),(.21,trumpet((370,466),.15,.02,1.05,.03,.02)),(.42,trumpet((294,370,440),.85,.035,1.05))]),.35,.28),   # coach: pa-pa-paaa
 h_tata=out(seq([(i*.125,trumpet((f,f*1.5),.10,.014,1.2,.022,.01)) for i,f in enumerate((587,698,587,784,587,698))]+[(.78,trumpet((587,784),.45,.02,1.2))]),.3,.25),       # old bus: the rattling many-note horn
 h_fire=out(trumpet((147,185,220),1.5,.12,1.1,.12),.45,.34),
 h_moto=out(disc((505,),.20,3400,1.9),.15,.12),
 h_ev=out(seq([(i*.17,disc((1120,1410),.085,3900,2.,0,.004,0)) for i in range(3)]),.12,.10))     # easy bike: thin electronic pip-pip-pip
for k,x in H.items():put(k,x,0,64,.17 if k in('h_moto','h_ev') else .22)
# ---------- air brakes of the big ones; the starter
n=int(.75*SR);t=np.arange(n)/SR;put('air',band(R.normal(size=n),1200,8000)*(np.clip(t/.006,0,1)*np.exp(-t/.13)+.5*np.clip((t-.30)/.01,0,1)*np.exp(-np.clip(t-.30,0,1)/.05)),0,56,.12)
for nm,f,hz,d in(('start',285,8.5,.75),('startd',190,5.6,1.05)):
    n=int((d+.1)*SR);t=np.arange(n)/SR;s=.5+.5*np.sin(2*pi*hz*t-1);w=f*(1-.20*s);p=np.cumsum(w)/SR;x=(sum(np.sin(2*pi*p*k)/k for k in range(1,9))+.8*band(R.normal(size=n),700,4500))*(.55+.45*s)*np.clip(t/.02,0,1)*np.clip((d+.08-t)/.08,0,1);put(nm,band(x,150,4500),0,56,.09)
for k in('bus','moto','horn2'):B.pop(k,None)
json.dump(B,open(OUT,'w'),separators=(',',':'));json.dump(INFO,open('/home/claude/kk/snd/info.json','w'));print(len(B),os.path.getsize(OUT))

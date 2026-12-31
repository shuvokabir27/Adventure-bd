# air brakes: the short bite when the pedal goes down, the long sigh when it is let go, the great blow when the bus has stopped and the hand brake is set; two horns for the coaches
src=open('/home/claude/kk/sound2.py').read();i=src.index('ev=lambda c');exec(src[:i])
j=src.index('# ---------- horns');k=src.index('H=dict(');exec(src[j:k])
R=np.random.default_rng(77);T_=lambda d:np.arange(int(d*SR))/SR;nz=lambda n:R.normal(size=n);u=lambda q:q/np.sqrt((q*q).mean()+1e-12)
def hiss(d,env,f0,f1,q=.55,pipe=()):   # air through a narrow valve: noise round a band that slides, with the ring of the pipe
    t=T_(d);n=len(t);y=np.zeros(n);H=1024;w=np.hanning(2*H);x=nz(n+2*H)
    for a in range(0,n-1,H):
        c=f0*(f1/f0)**(min(1,a/n));s=x[a:a+2*H]*w;m=min(2*H,n-a);S=np.fft.rfft(s);f=np.fft.rfftfreq(2*H,1/SR)+1;S*=np.exp(-(np.log(f/c)/q)**2)+.22*np.exp(-(np.log(f/(c*2.1))/.5)**2);y[a:a+m]+=np.fft.irfft(S,2*H)[:m]
    y=u(y)
    for f_,k_ in pipe:y+=k_*u(band(nz(n),f_*.94,f_*1.06,3))
    return y*env(t)
clk=lambda t0,f,a,d=.006:lambda t:a*np.sin(2*pi*f*np.clip(t-t0,0,9))*np.exp(-np.clip(t-t0,0,9)/d)*(t>=t0)
t=T_(.42);x=hiss(.42,lambda t:np.clip(t/.008,0,1)*(np.exp(-t/.07)+.18*np.exp(-t/.22)),2600,3900,.5,((820,.18),));x+=clk(.0,190,.9,.018)(t)+clk(.002,1450,.35)(t);put('airp',out(x,.16,.12),0,64,.10)
def rel(t):return np.clip(t/.012,0,1)*(1.0*np.exp(-t/.16)+.42*np.exp(-t/.42)*(1+.18*np.sin(2*pi*23*t)*np.exp(-t/.3)))*np.clip((1.25-t)/.25,0,1)
t=T_(1.25);x=hiss(1.25,rel,4600,2100,.62,((1150,.16),(640,.10)));x+=clk(.0,260,.8,.014)(t)+clk(.93,900,.22,.008)(t);put('airr',out(x,.24,.16),0,72,.15)
def big(t):return np.clip(t/.02,0,1)*(np.exp(-t/.33)+.25*np.clip((t-.05)/.1,0,1)*np.exp(-t/.7))*np.clip((1.75-t)/.2,0,1)+.9*np.clip((t-1.18)/.006,0,1)*np.exp(-np.clip(t-1.18,0,9)/.055)
t=T_(1.75);x=hiss(1.75,big,5200,1500,.70,((980,.20),(520,.16)));x+=clk(.0,120,1.1,.03)(t)+clk(1.17,210,1.0,.02)(t)+clk(1.17,1700,.3)(t);put('airs',out(x,.32,.20),0,72,.18)
put('h_lux',out(seq([(0,trumpet((233,294,349),.26,.03,1.1,.05,.02)),(.33,trumpet((262,330,392),.26,.03,1.1,.05,.02)),(.66,trumpet((311,392,466),1.05,.04,1.1,.09))]),.42,.32),0,64,.23)
put('h_semi',out(seq([(0,trumpet((277,349),.22,.02,1.15,.04,.02)),(.28,trumpet((277,349),.95,.03,1.15,.08))]),.36,.28),0,64,.22)
json.dump(B,open(OUT,'w'),separators=(',',':'));print(len(B),os.path.getsize(OUT))
for n in('air','airp','airr','airs','h_lux','h_semi'):
    x=np.fromfile(f'/home/claude/kk/snd/{n}.f32','<f4') if os.path.exists(f'/home/claude/kk/snd/{n}.f32') else None
    if x is None:continue
    S=np.abs(np.fft.rfft(x))**2;f=np.fft.rfftfreq(len(x),1/SR);e=np.sqrt(np.convolve(x*x,np.ones(640)/640,'same'));print(n,'%.2fs peak %.2f centroid %d Hz'%(len(x)/SR,abs(x).max(),(S*f).sum()/S.sum()),'envelope',(e[::int(.1*SR)]*100).round(1).tolist())

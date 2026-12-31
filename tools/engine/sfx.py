# soft swish on every cut, a few quiet spot effects; voice stays untouched and clear
import numpy as np,subprocess
from scipy.signal import butter,sosfilt
from shots import S,END
SR=48000;N=int((END+.15)*SR);o=np.zeros((N,2));r=np.random.default_rng(1)
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def put(t,x,g,pan=0):
    i=max(0,int(t*SR));x=x[:N-i];o[i:i+len(x),0]+=x*g*(1-pan*.5);o[i:i+len(x),1]+=x*g*(1+pan*.5)
def swish(d,lo,hi):
    n=int(d*SR);t=np.linspace(0,1,n);w=r.normal(size=n);a=bp(w,lo,lo*2.2);b=bp(w,hi*.5,hi);x=a*(1-t)+b*t*.7;return x/np.abs(x).max()*np.sin(np.pi*t)**2.2
big={3.35,23.40,27.15,41.00,55.15,62.40,101.35,150.45,195.05,215.55,226.35,236.05,279.20,287.90}
for k,s in enumerate(S[1:]):
    t=s['t'];B=t in big;d=.75 if B else .45;put(t-d*.5,swish(d,260 if B else 420,2600 if B else 3400),.20 if B else .10,(-1)**k*.5)
def bell(f,d):t=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*5.)*(1-np.exp(-t*400))
for i,f in enumerate((784,988,1175,1568)):put(57.7+i*.16,bell(f,1.2),.045)       # master plan reveal
for i,f in enumerate((1047,1319,1568)):put(113.9+i*.13,bell(f,1.1),.03)
put(25.9,bell(880,.6),.06);put(157.25,bell(196,.7),.12)
for t in(147.35,148.35):put(t,bell(1320,.3),.035)
n=int(4.6*SR);x=bp(r.normal(size=n),900,7000);e=np.minimum(1,np.minimum(np.arange(n)/SR/.6,(n-np.arange(n))/SR/.6));put(96.8,x/np.abs(x).max()*e,.05)   # light rain
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','/home/claude/k/sfx.wav'],input=o.astype('f4').tobytes(),check=True)

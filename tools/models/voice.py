# the recorded lines, cut out of the user's own track by its SRT -> kuakata/voice.json {n:[seconds,mp3,text]}; the far-off murmur of town and lobby is made of the same voices
import json,base64,subprocess,sys,re
import re,glob,subprocess,numpy as np
A=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',glob.glob('/mnt/user-data/uploads/1f81*.mp3')[0],'-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32)
S=open(glob.glob('/mnt/user-data/uploads/6b2a*.srt')[0],encoding='utf-8-sig').read()
t=lambda s:sum(float(x)*m for x,m in zip(s.replace(',','.').split(':'),(3600,60,1)))
C=[]
for b in re.split(r'\n\s*\n',S.strip()):
    L=b.strip().split('\n');a,z=[t(x.strip()) for x in L[1].split('-->')];m=re.match(r'\[(\d+)\]\s*(.*)',L[2])
    if m:C.append((int(m[1]),a,z,m[2]))
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
SR=44100;G='/home/claude/kuakata-game/kuakata/';R=np.random.default_rng(5)
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def mp3(x,sr,br):
    r=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar',str(sr),'-b:a',f'{br}k','-f','mp3','-'],input=x.astype('<f4').tobytes(),capture_output=True);assert r.returncode==0,r.stderr[-300:];return base64.b64encode(r.stdout).decode()
def tight(x,keep=.42):# long pauses inside a line are shortened, never the words
    e=np.sqrt(np.convolve(x**2,np.ones(882)/882,'same'))<.005;o=[];i=0;n=len(x)
    while i<n:
        j=i
        while j<n and e[j]==e[i]:j+=1
        if e[i] and j-i>keep*SR and i>0 and j<n:k=int(keep*SR/2);o+= [x[i:i+k],x[j-k:j]]
        else:o.append(x[i:j])
        i=j
    return np.concatenate(o)
def level(x):
    e=x[np.abs(x)>.01];x=x*(10**(-15.5/20)/np.sqrt(np.mean(x**2)));p=.93;return np.where(np.abs(x)>.6,np.sign(x)*(.6+(p-.6)*np.tanh((np.abs(x)-.6)/(p-.6))),x)
O={};W={}
for n,a,z,t in C:
    x=A[max(0,int((a-.02)*SR)):int((z+.06)*SR)].copy();x=tight(x);f=int(.008*SR);x[:f]*=np.linspace(0,1,f);x[-f*3:]*=np.linspace(1,0,f*3)
    W[n]=x
    if n in(62,64,65,66,67,68,69):x=np.tanh(bp(x,330,3300,3)*2.6)*.7
    x=level(x);O[n]=[round(len(x)/SR,2),mp3(x,24000,64),t]
json.dump(O,open(G+'voice.json','w'),separators=(',',':'),ensure_ascii=False)
def room(x,t,mix,hi):
    n=int(t*1.6*SR);ir=bp(R.normal(size=n)*np.exp(-np.arange(n)/SR/(t/3)),200,hi);ir/=np.sqrt((ir**2).sum());y=fftconvolve(x,ir)*mix;y[:len(x)]+=x;return y
def babble(s,nv,hi,L):
    N=int((s+1)*SR);y=np.zeros(N+8*SR)
    for v in range(nv):
        at=R.uniform(-2,1.5);g=R.uniform(.35,1)
        while at<s+1:
            x=resample_poly(W[int(R.choice(L))],100,int(R.uniform(93,108)));x=bp(x,180,hi)*g;a=max(0,int(at*SR));x=x[:len(y)-a];y[a:a+len(x)]+=x;at+=len(x)/SR+R.uniform(.2,2)
    y=room(y,.8,.6,2400);n=int(s*SR);k=SR;o=y[:n].copy();w=np.linspace(0,1,k);o[:k]=o[:k]*np.sqrt(w)+y[n:n+k]*np.sqrt(1-w);return o
S=json.load(open(G+'sound.json'))
for k in[k for k in S if k.startswith('say')]:del S[k]
for k,s,nv,hi,L,p in(('town',14,12,2300,list(range(1,21)),.7),('lobby',11,5,2000,[20,14,16,70,71,72,73,74],.6)):
    x=babble(s,nv,hi,L);x=x/np.abs(x).max()*p;k_=int(.12*SR);S[k]=[s,mp3(np.concatenate([x[-k_:],x,x[:k_]]),44100,48)]
json.dump(S,open(G+'sound.json','w'),separators=(',',':'))
import os;print(len(O),sum(v[0] for v in O.values()),os.path.getsize(G+'voice.json'),os.path.getsize(G+'sound.json'))

import numpy as np,subprocess,os,base64,glob
SR=44100; G='np_game-sound-effects/package/public/sounds/'; I=G+'impact-sounds/'; O=G+'opengameart/'; Z=G+'freesound/'; C=G+'sci-fi-sounds/'; M='np__fastmotion_sfx/package/sounds/'
if not os.path.isdir(M): M=glob.glob('np_*fastmotion*')[0]+'/package/sounds/'
def pick(n):
    for d in (O,Z,I,C):
        if os.path.exists(d+n+'.mp3'): return d+n+'.mp3'
    g=glob.glob(M+'*/'+n+'.flac')
    if g: return g[0]
    g=glob.glob('esc/'+n+'*.wav')
    if g: return g[0]
    raise SystemExit('missing '+n)
cache={}
def L(n,rate=1,a=0,b=None,fo=.03,g=1):
    if n not in cache: cache[n]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',pick(n),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype('f8')
    x=cache[n][int(a*SR):None if b is None else int(b*SR)].copy()
    i=np.where(np.abs(x)>.02*np.abs(x).max())[0]
    if a==0 and len(i): x=x[max(0,i[0]-60):]
    x/=np.abs(x).max()+1e-9
    if rate!=1: k=int(len(x)/rate); x=np.interp(np.arange(k)*rate,np.arange(len(x)),x)
    k=min(int(fo*SR),len(x)//2); x[-k:]*=np.linspace(1,0,k); return x*g
def mix(dur,parts,drive=1.3,fade=.25):
    N=int(dur*SR); m=np.zeros(N)
    for t,x in parts:
        o=int(t*SR); k=min(len(x),N-o)
        if k>0: m[o:o+k]+=x[:k]
    k=int(fade*SR); m[-k:]*=np.linspace(1,0,k)**1.5; m=np.tanh(m/np.abs(m).max()*drive); return m/np.abs(m).max()*.96
out={}
def save(k,x,br=80):
    p=f'out/{k}'; os.makedirs('out',exist_ok=True); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a',f'{br}k',p+'.mp3'],input=x.astype('f4').tobytes(),check=True); out[k]=open(p+'.mp3','rb').read()
r=np.random.default_rng(3); ch=lambda *a:a[r.integers(len(a))]
def deb(n,t0,t1,g):   # bits of metal coming down on asphalt
    return [(float(r.uniform(t0,t1)),L(ch('impactPlate_heavy_00%d'%r.integers(5),'impactPlate_medium_00%d'%r.integers(5),'impactMetal_medium_00%d'%r.integers(5),'impactTin_medium_00%d'%r.integers(5),'impactMetal_light_00%d'%r.integers(5)),float(r.uniform(.75,1.25)),g=float(r.uniform(.3,1))*g)) for _ in range(n)]
sh=['3-203374','3-203375','3-203377']
for i in range(3):
    c='car_crash-%d'%(1+i%2)
    save('crashL%d'%i,mix(1.75,[(0,L(c,[1.08,1.0,.93][i])),(0,L('impactMetal_heavy_00%d'%i,.8,g=.8)),(0,L('impact-deep-hard',1.15,g=.75)),(.03,L(sh[i],1.0,g=.42))]+deb(9,.25,1.2,.32),1.5))
    save('crashH%d'%i,mix(2.5,[(0,L(c,[.74,.68,.8][i])),(0,L('cinematic-metal-big',[1.0,.92,1.1][i],g=.55)),(0,L('impact-deep-hard',.8,g=1)),(.01,L('explosionCrunch_00%d'%i,.7,g=.5)),(.06,L('car_crash-%d'%(2-i%2),.9,g=.6)),(.05,L(sh[(i+1)%3],.9,g=.4))]+deb(16,.4,2.0,.34),1.6))
    save('glass%d'%i,mix(1.2,[(0,L(sh[i])),(.05,L('impactGlass_heavy_00%d'%i,g=.6))]+[(float(r.uniform(.2,.8)),L('impactGlass_light_00%d'%r.integers(5),float(r.uniform(.9,1.4)),g=.22)) for _ in range(6)],1.2),72)
for i in range(2):
    save('wood%d'%i,mix(1.3,[(0,L('wood_chop-%d'%(1+i),.75)),(0,L('impactWood_heavy_00%d'%i,.75,g=.9)),(.05,L('impactPlank_medium_00%d'%i,.8,g=.7)),(.14,L('impactWood_heavy_00%d'%(i+2),.9,g=.5)),(.3,L('impactPlank_medium_00%d'%(i+2),1,g=.35)),(.5,L('impactWood_medium_00%d'%i,1.1,g=.25))],1.4),72)
    save('soft%d'%i,mix(.9,[(0,L('impactSoft_heavy_00%d'%i,.8)),(.12,L('impactSoft_heavy_00%d'%(i+2),.9,g=.6)),(.28,L('impactSoft_medium_00%d'%i,g=.4))]),64)
    save('kick%d'%i,mix(1.3,[(0,L('impact-deep-hard',1.0)),(0,L('impactPlate_heavy_00%d'%i,.55,g=.9)),(.02,L('impactMetal_heavy_00%d'%(i+2),.6,g=.8)),(.10,L('impactPlate_heavy_00%d'%(i+2),.8,g=.4)),(.02,L('tire_skid-1',1.1,g=.25))]+deb(4,.15,.6,.2),1.7),72)
    save('land%d'%i,mix(1.7,[(0,L('impact-heavy-hard',.9)),(0,L('car_crash-%d'%(1+i),1.15,g=.55)),(.01,L('impactPlate_heavy_00%d'%(i+1),.5,g=.8)),(.16,L('impactPlate_heavy_00%d'%i,.6,g=.5)),(.10,L('tire_skid-%d'%(1+i),.95,g=.42))]+deb(5,.2,.9,.2),1.6),76)
    save('chain%d'%i,mix(1.5,[(0,L('chain-3',.8)),(0,L('impactMetal_heavy_00%d'%i,.9,g=.7)),(.12,L('chain-2',.75,g=.8)),(.3,L('chain-4',.8,g=.7)),(.45,L('chain-3',.95,g=.5)),(.7,L('chain-1',1,g=.35))],1.4),76)
    save('drum%d'%i,mix(1.2,[(0,L('impactTin_medium_00%d'%i,.55)),(.1,L('impactMetal_medium_00%d'%i,.6,g=.7)),(.3,L('impactTin_medium_00%d'%(i+2),.65,g=.6)),(.52,L('impactTin_medium_00%d'%(i+1),.7,g=.4)),(.75,L('impactPlate_medium_00%d'%i,.7,g=.25))]),64)
    save('horn%d'%i,mix([1.0,1.9][i],[(0,L(['5-179866','2-125520'][i],1,*( (0,None) if i==0 else (1.12,3.0))))],1.1,.08),72)
save('splash0',mix(1.6,[(0,L('splash-5',.62)),(.04,L('splash-1',.55,g=.8)),(.25,L('splash-5',.8,g=.5)),(.02,L('impact-deep-soft',1,g=.5)),(.35,L('5-208810',1.3,.8,2.2,.5,g=.25))],1.4),76)
save('splash1',mix(1.6,[(0,L('splash-1',.5)),(.03,L('splash-5',.7,g=.9)),(.3,L('splash-1',.7,g=.45)),(.02,L('impact-deep-soft',.9,g=.5)),(.3,L('5-208810',1.2,1.0,2.4,.5,g=.25))],1.4),76)
save('boom',mix(3.6,[(0,L('2-117616',.5,.62,1.7,.3)),(0,L('impact-deep-hard',.6,g=.9)),(0,L('explosionCrunch_000',.55,g=.8)),(.05,L('lowFrequency_explosion_000',.8,g=.8)),(.15,L('4-156993',.8,.75,4.2,.8,g=.6)),(.02,L('cinematic-metal-massive',.9,g=.35))]+deb(12,.6,2.8,.12),1.8,1.0),84)
save('press',mix(1.5,[(0,L('5-197118',1.5,.35,1.5,.1,g=.45)),(0,L('impact-deep-hard',.9)),(.02,L('cinematic-metal-massive',1.2,g=.6)),(.0,L('impactMetal_heavy_003',.5,g=.8)),(.12,L('5-197118',1.9,1.1,1.9,.3,g=.35))],1.5),80)
save('squeeze',mix(2.8,[(0,L('5-197118',.75,.4,2.0,.4,g=.8)),(.1,L('4-165845',.7,.3,2.2,.4,g=.7)),(.35,L('car_crash-2',.5,g=.6)),(.9,L('car_crash-1',.55,g=.55)),(1.5,L('impactPlate_heavy_002',.4,g=.6)),(1.7,L('car_crash-2',.6,g=.45)),(.7,L(sh[0],.8,g=.35))]+deb(12,.3,2.3,.3),1.5,.4),80)
save('thunder',mix(4.0,[(0,L('4-156993',1,.65,4.7,.8)),(.3,L('4-161519',1,.7,4.4,.8,g=.7))],1.3,1.0),64)
save('whoosh',mix(1.5,[(0,L('whoosh-1',1.1,.0,1.6,.4)),(0,L('whoosh-fast-hard',.7,g=.6))],1.1,.4),64)
# loops: raw stretches, joined up in the game itself
def loop(k,x,br=72): x=x/np.abs(x).max()*.9; save(k,x,br); print(k,round(len(x)/SR,2))
loop('petrol',L('4-186935',1,.2,3.4)); loop('diesel',L('5-243783',1,.4,3.8)); loop('fire',L('5-186924',1,.2,4.6),64); loop('rainL',L('4-161127',1,.3,4.6),72); loop('windL',L('5-117773',1,.2,4.7),64); loop('seaL',L('5-208810',1,.1,4.9),64)
s=[L('tire_skid-2',p,.12,.95,.01) for p in (1,.95,1.05)]; n=int(.12*SR); y=s[0]
for z in s[1:]+[L('tire_skid-1',1,.08,.55,.01),L('tire_skid-2',.98,.12,.95,.01)]: y=np.concatenate([y[:-n],y[-n:]*np.linspace(1,0,n)+z[:n]*np.linspace(0,1,n),z[n:]])
loop('skid',y,80)
js='/* recorded sounds, all CC0: Kenney, Wyzowl SFX Kit, OpenGameArt and Freesound authors (ESC-50 clips marked CC0) */\nconst SFX = {'+','.join(f"{k}:'{base64.b64encode(v).decode()}'" for k,v in out.items())+'};\n'
open('/home/claude/hcbd/src/05-ysfx.js','w').write(js); print(len(out),len(js)//1024,'KB')

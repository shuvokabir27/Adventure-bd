# Akhinur's new dress, put into people.json in the place of the old one; her poses stay as they are.
import json,base64,shutil,numpy as np,people2 as P
F='/home/claude/kuakata-game/kuakata/people.json';j=json.load(open('/tmp/old_akh/people.json'));ub=lambda s:np.frombuffer(base64.b64decode(s),'u1')
V=ub(j['v']).reshape(24,-1).T;I=np.cumsum(ub(j['i']).reshape(2,-1).T.copy().view('<i2').ravel().astype('i8')).astype('i8')&65535;pal=ub(j['p']).reshape(4,-1).T.copy().view('<f4').reshape(j['rows'],-1,3,4)
P.person('sari');M=P.META['sari'];O=j['m']['sari'];nv,ni=P.OUTV[0],P.OUTI[0]
d=max(np.abs(np.array(P.PAL[M['clip'][k][0]:sum(M['clip'][k])])-pal[O['clip'][k][0]:sum(O['clip'][k])]).max() for k in O['clip']);print('poses differ by',d)
a,n,b,m,_=O['l'][0];V2=np.concatenate([V[:a],nv,V[a+n:]]);I2=np.concatenate([I[:b],ni.astype('i8'),I[b+m:]])
for k,q in j['m'].items():
    for l in q['l']:
        if l[0]>a:l[0]+=len(nv)-n
        if l[2]>b:l[2]+=len(ni)-m
O['l']=[[a,len(nv),b,len(ni),M['l'][0][4]]];print({k:(O[k],M[k]) for k in O if k not in('clip','l') and O[k]!=M[k]});[O.__setitem__(k,json.loads(json.dumps(M[k],default=float))) for k in M if k not in('l','clip')];pal=pal.copy();[pal.__setitem__(slice(O['clip'][k][0],sum(O['clip'][k])),np.array(P.PAL[M['clip'][k][0]:sum(M['clip'][k])],'f4')) for k in O['clip']];b6=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();j['p']=b6(np.ascontiguousarray(pal.reshape(len(pal),-1),'<f4').view('u1').reshape(-1,4).T)
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode();dd=np.diff(I2,prepend=0).astype('<i2').view('u1').reshape(-1,2);j['v']=b64(V2.T);j['i']=b64(dd.T);json.dump(j,open(F,'w'),separators=(',',':'));print(n,m//3,'->',len(nv),len(ni)//3,O['l'])

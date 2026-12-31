# the game as the Cloudflare Worker serves it: no file above 24 MB
import os,shutil,json
O='/home/claude/pwa2/out/';P='/home/claude/adventure-bd-server/public/'
shutil.rmtree(P,ignore_errors=True);shutil.copytree(O,P);parts={}
open(P+'_headers','w').write('/kuakata/bd/*\n  Access-Control-Allow-Origin: *\n')
for d,_,L in os.walk(P):
    for f in L:
        p=os.path.join(d,f);n=os.path.getsize(p)
        if n>24_000_000:
            k=n//14_000_000+1;b=open(p,'rb').read();s=len(b)//k+1;parts[os.path.relpath(p,P+'kuakata')]=k
            for i in range(k):open(f'{p}.p{i+1}.txt','wb').write(b[i*s:(i+1)*s])
            os.remove(p)
h=open(P+'index.html').read();a='<script src="kkgl.js">';assert h.count(a)==1
open(P+'index.html','w').write(h.replace(a,'<script>window.KKPARTS='+json.dumps(parts)+'</script>\n'+a))
F=[os.path.relpath(os.path.join(d,f),P) for d,_,L in sorted(os.walk(P)) for f in sorted(L) if f not in('sw.js','_headers')];w=open('/home/claude/pwa2/sw.js').read();open(P+'sw.js','w').write(w.replace('@FILES@',' '.join(F)))
print(parts,len(F),max(os.path.getsize(P+f) for f in F))

# the sheets of the other upazilas: fetched when somebody drives there, not kept beforehand
import glob
for f in glob.glob('/home/claude/kuakata-game/kuakata/bd/*.json'):
    d=P+'kuakata/bd/'+os.path.basename(f)
    if not os.path.exists(d) and 'kalapara' not in f:shutil.copy(f,d)

set -e
cd /home/claude/pwa2; rm -rf out Adventure_BD_Install.zip; mkdir out; cp -r /home/claude/kuakata-game/* out/; find out/kuakata/bd -type f ! -name 'kalapara*' ! -name index.json -delete; cp manifest.webmanifest sw.js icon-*.png out/
python3 - <<'P'
import os
o='/home/claude/pwa2/out/';h=open('/home/claude/pwa2/head.txt').read();s=open(o+'index.html').read();a='<link rel="stylesheet" href="https://fonts';assert s.count(a)==1
open(o+'index.html','w').write(s.replace(a,h+a));F=[os.path.relpath(os.path.join(d,f),o) for d,_,L in sorted(os.walk(o)) for f in sorted(L) if f!='sw.js'];w=open(o+'sw.js').read();open(o+'sw.js','w').write(w.replace('@FILES@',' '.join(F)))
P
cd out && zip -qr ../Adventure_BD_Install.zip . && ls -la ..

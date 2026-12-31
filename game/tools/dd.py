import subprocess,re
p='/home/claude/hcbd/src/06-z-zzzzctoon.js'
for i in range(30):
    o=subprocess.run('cat /home/claude/hcbd/src/0*.js > /tmp/a.mjs; node --check /tmp/a.mjs',shell=True,capture_output=True,text=True).stderr
    m=re.search(r"Identifier '(\w+)' has already",o)
    if not m: print(o[:600]); break
    n=m.group(1); s=open(p).read(); s=re.sub(r'(?<![\w.])'+n+r'\b(?!\s*:)',n+'Tn',s); open(p,'w').write(s); print('renamed',n)

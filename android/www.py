import re,base64,shutil,os
S='/home/claude/kuakata-game/';O='/home/claude/apk/app/assets/www/'
shutil.rmtree(O,ignore_errors=True);os.makedirs(O+'kuakata')
for f in ['kkgl.js','kkhills.js','kkgram.js','kkreal.js','kuakata.js']:shutil.copy(S+f,O)
shutil.copytree(S+'kuakata',O+'kuakata',dirs_exist_ok=True,ignore=lambda d,L:[f for f in L if d.endswith('/bd') and f not in('kalapara.json','kalapara_p.json','index.json')])
c=open('/tmp/anek.css').read();m=re.search(r'base64,([A-Za-z0-9+/=]+)',c);open(O+'anek.woff2','wb').write(base64.b64decode(m[1]))
h=open(S+'index.html').read();a=re.search(r'<link rel="stylesheet" href="https://fonts[^>]*>',h);assert a
h=h.replace(a[0],"<style>@font-face{font-family:'Anek Bangla';font-weight:100 800;font-stretch:75% 125%;font-display:block;src:url(anek.woff2) format('woff2')}#krt{display:none!important}</style>")
h=h.replace('</body>',"""<script>
/* the phone's back key: close what is open, then the pause sheet, then the title page */
window.appBack=()=>{const q=s=>document.querySelector(s),o=s=>{const e=q(s);return e&&!e.hidden&&e.offsetParent!==null};if(o('#kofr')){q('#kofr .ox').click();return'ok'}if(o('#kctl')){q('#kctl .x').click();return'ok'}if(o('#kbd')){q('#kbd .x').click();return'ok'}if(o('#kmap'))q('#kmx').click();else if(o('#knt'))q('#knt .x').click();else if(o('#kpf'))q('#kpf .x').click();else if(o('#kset'))(q('#kset .cl')||q('#kset .ok')).click();else if(o('#kfon'))q('#kfon .hm').click();else if(o('#kgar'))q('#kgq').click();else if(o('#kpz')&&q('#kpz').classList.contains('mo'))q('#kpbk').click();else if(o('#kpz'))return'exit';else if(o('#kpick'))return'exit';else q('#kps').click();return'ok'};
window.appPause=()=>{const h=document.getElementById('home'),z=document.querySelector('#kpz'),k=document.querySelector('#kpick');if(h.hidden&&z&&z.hidden&&k&&k.hidden&&['#kmap','#kset','#kgar','#kfon','#kpf'].every(s=>document.querySelector(s).hidden))document.querySelector('#kps').click()}
</script></body>""");open(O+'index.html','w').write(h)

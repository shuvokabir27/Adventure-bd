# the game's files for the computer, and the list by which an installed game finds newer ones
import shutil,os,json,hashlib,re,sys
W='/home/claude/pc/app/www/';A='/home/claude/apk/app/assets/www/';S='/home/claude/kuakata-game/';P='/home/claude/adventure-bd-server/public/'
N=int(sys.argv[1]);shutil.rmtree(W,ignore_errors=True);shutil.copytree(A,W);shutil.copytree(S+'kuakata/bd',W+'kuakata/bd',dirs_exist_ok=True)
h=open(W+'index.html').read();i=h.index('/* the phone\'s back key');i=h.rindex('<script>',0,i);j=h.index('</script>',i)+9;h=h[:i]+h[j:];open(W+'index.html','w').write(h)
shutil.copy('/home/claude/pwa2/icon-512.png','/home/claude/pc/app/icon.png');parts=json.loads(re.search(r'KKPARTS=(\{.*?\})</script>',open(P+'index.html').read())[1]);F={}
os.makedirs(P+'pc',exist_ok=True)
for d,_,L in sorted(os.walk(W)):
    for f in sorted(L):
        p=os.path.relpath(os.path.join(d,f),W);b=open(W+p,'rb').read();q={'h':hashlib.sha256(b).hexdigest(),'s':len(b)};k=parts.get(p.replace('kuakata/','',1)) if p.startswith('kuakata/') else None
        if k:q['p']=k;assert b''.join(open(f'{P}{p}.p{i+1}.txt','rb').read() for i in range(k))==b,p
        elif not os.path.exists(P+p) or open(P+p,'rb').read()!=b:q['u']='pc/'+p.replace('/','_');open(P+q['u'],'wb').write(b);print('extra',p,len(b))
        F[p]=q
m=json.dumps({'n':N,'shell':1,'f':F},separators=(',',':'));open(W+'pc.json','w').write(m);open(P+'pc/pc.json','w').write(m);print(len(F),'files',sum(q['s'] for q in F.values())//1000000,'MB')

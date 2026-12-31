import sys,numpy as np;sys.path.insert(0,'/home/claude/k/src')
class T:
    def __getattr__(s,k):return lambda *a,**k:None
class C:
    def texture(s,*a,**k):return T()
class Eng:
    def __init__(s):s.ctx=C();s.m={};s.d={};s.nosh=set()
    def mesh(s,n,*l,dist=(40,140),**k):s.m[n]=[np.asarray(a,'f4').reshape(-1,14) for a in l];s.d[n]=dist
import extra,world as W
E=Eng();W.meshes(E);extra.more_meshes(E)
st=extra.merge(W.modern(E),extra.extras_modern(E))
if __name__=='__main__':
    use={n:len(a) for n,a in st};tot=0
    for n in sorted(E.m):
        if '|' in n:continue
        print(n,use.get(n,0),[len(a)//3 for a in E.m[n]],E.d[n] if len(E.m[n])>1 else '');tot+=sum(map(len,E.m[n]))
    print('verts',tot,'inst',sum(use.values()))
    print({k:[len(a)//3 for a in v] for k,v in E.m.items() if k.endswith('|stand')})

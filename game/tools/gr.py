from PIL import Image; import os,sys
a,b=int(sys.argv[1]),int(sys.argv[2]); S='/home/claude/hcbd/s/'; n=len([0 for i in range(a,b)]); o=Image.new('RGB',(4*412,-(-n//4)*732))
for i in range(a,b):
    if os.path.exists(S+f't{i}.png'): o.paste(Image.open(S+f't{i}.png').convert('RGB').resize((412,732)),(((i-a)%4)*412,((i-a)//4)*732))
o.save(S+'w.png')

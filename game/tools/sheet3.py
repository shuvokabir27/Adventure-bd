from PIL import Image; import glob,sys
for n in sys.argv[1:]:
    f=sorted(glob.glob(f'/home/claude/vid/d_{n}_*.jpg')); W,H=170,302; o=Image.new('RGB',(12*W,-(-len(f)//12)*H))
    for i,x in enumerate(f): o.paste(Image.open(x).resize((W,H)),((i%12)*W,(i//12)*H))
    o.save(f'/home/claude/vid/sheet_{n}.png'); print(n,len(f),o.size)

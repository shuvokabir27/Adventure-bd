import sys
from PIL import Image
a=[Image.open(f'/home/claude/hcbd/s/{n}.png') for n in sys.argv[2:]]
w,h=a[0].size;c=2;r=(len(a)+1)//2;o=Image.new('RGB',(w*c,h*r))
for i,x in enumerate(a):o.paste(x,(w*(i%2),h*(i//2)))
o.thumbnail((1900,1900));o.save('/home/claude/hcbd/s/'+sys.argv[1]+'.png')

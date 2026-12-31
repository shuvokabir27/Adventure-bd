import sys
from PIL import Image
S='/home/claude/hcbd/s/';L=sys.argv[2:];c=4
o=Image.new('RGB',(412*c,732*((len(L)+c-1)//c)))
for i,n in enumerate(L):o.paste(Image.open(S+n+'.png').resize((412,732)),(412*(i%c),732*(i//c)))
o.save(S+sys.argv[1]+'.png')

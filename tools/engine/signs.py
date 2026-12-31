import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import glob
FP=glob.glob('/root/.claude/skills/synced/*/motion-video-3d/fonts/TiroBangla-Regular.ttf')[0]
def font(s):return ImageFont.truetype(FP,s,layout_engine=ImageFont.Layout.RAQM)
def text(d,xy,t,s,col,maxw=None,bold=2):
    while maxw and d.textlength(t,font=font(s))>maxw:s-=2
    d.text(xy,t,font=font(s),fill=col,anchor='mm',stroke_width=bold,stroke_fill=col)
def panel(w,h,a,b,t,s,col=(255,255,255),sub=None,rim=None):
    im=Image.new('RGBA',(w,h));g=np.linspace(0,1,h)[:,None,None];ar=(np.array(a)*(1-g)+np.array(b)*g)*np.ones((h,w,1));im=Image.fromarray(np.dstack([ar,np.full((h,w),255)]).astype('u1'),'RGBA');d=ImageDraw.Draw(im)
    if rim:d.rectangle([4,4,w-5,h-5],outline=rim,width=max(4,h//26))
    text(d,(w/2,h*(.54 if not sub else .44)),t,s,col,w*.9,max(1,s//40))
    if sub:text(d,(w/2,h*.83),sub[0],sub[1],sub[2],w*.9,1)
    return im
Y=(255,214,92);W=(255,255,255)
def atlas(SG,N=2048):
    A=Image.new('RGBA',(N,N),(0,0,0,0));L=[]
    P=lambda n,im:L.append((n,im))
    P('gate',panel(1840,300,(6,96,118),(4,58,82),'স্বাগতম কুয়াকাটা',165,W,('সাগরকন্যার দেশে',62,Y),Y))
    P('zero',panel(1000,240,(255,255,255),(232,240,244),'কুয়াকাটা',190,(8,104,150)))
    P('bus',panel(700,110,(20,24,30),(20,24,30),'ঢাকা - কুয়াকাটা',84,(255,190,60)))
    for n,t,a,b in(('h1','নীল ঢেউ হোটেল',(14,82,140),(8,50,96)),('h2','সোনালি বালুচর',(178,86,30),(130,56,16)),('h3','দিগন্ত রিসোর্ট',(16,110,88),(8,70,60)),('h4','সাগর নিবাস',(150,36,56),(104,20,40)),('eco','ইকো কটেজ',(112,74,38),(84,52,26)),
        ('help','ট্যুরিস্ট হেল্পডেস্ক ২৪ ঘণ্টা',(8,110,170),(6,70,124)),('wash','আধুনিক ওয়াশরুম',(20,130,112),(10,92,82)),('bath','গোসল ও চেঞ্জিং জোন',(226,110,40),(190,80,22)),('life','লাইফগার্ড',(214,30,26),(176,16,16)),
        ('ghat','ইকো-বোট ঘাট',(10,112,78),(6,76,54)),('rick','ই-রিকশা স্টপেজ',(16,120,64),(8,84,44)),('mark','রাখাইন মার্কেট',(120,30,24),(84,18,16)),('sou','স্যুভেনির ভিলেজ',(116,64,26),(84,42,16)),
        ('ganga','গঙ্গামতি ভিউপয়েন্ট',(206,96,24),(160,64,14)),('lebu','লেম্বুর চর ভিউপয়েন্ট',(16,96,120),(8,62,86)),('rain','বৃষ্টির পানি সংরক্ষণ',(14,92,170),(8,58,124)),('stp','বর্জ্য পরিশোধন',(28,120,60),(14,84,40)),('park2','সাগর পার্ক',(26,130,70),(12,92,48))):
        P(n,panel(672,128,a,b,t,84,W,None,(255,236,180)))
    im=panel(420,350,(6,92,122),(4,60,90),'',10);d=ImageDraw.Draw(im);d.rounded_rectangle([120,30,300,210],24,fill=(255,255,255));d.text((210,120),'P',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',150) if glob.glob('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else font(150),fill=(6,92,122),anchor='mm');text(d,(210,275),'মাল্টি-লেভেল পার্কিং',60,W,390,1);P('park',im)
    im=Image.new('RGBA',(300,300),(16,96,180,255));d=ImageDraw.Draw(im)
    for r in(118,82,46):d.arc([150-r,195-r,150+r,195+r],222,318,fill=W,width=20)
    d.ellipse([134,180,166,212],fill=W);text(d,(150,262),'ফ্রি ওয়াই-ফাই',46,Y,280,1);P('wifi',im)
    im=Image.new('RGBA',(200,200),(16,82,150,255));d=ImageDraw.Draw(im);d.rounded_rectangle([36,66,130,118],10,fill=W);d.polygon([(130,84),(166,66),(166,118),(130,100)],fill=W);text(d,(100,160),'সিসিটিভি',42,W,180,1);P('cam',im)
    x=y=4;rh=0
    for n,im in sorted(L,key=lambda q:-q[1].size[1]):
        w,h=im.size
        if x+w+4>N:x=4;y+=rh+6;rh=0
        A.paste(im,(x,y));SG[n]=((x+2)/N,(y+2)/N,(x+w-2)/N,(y+h-2)/N);x+=w+6;rh=max(rh,h);assert y+h<N,n
    return np.asarray(A)
def screens():
    """digital display pages: map, weather, emergency"""
    out=[];W0,H0=1024,588
    def base(t,c):
        im=Image.new('RGB',(W0,H0),(9,24,44));d=ImageDraw.Draw(im);d.rectangle([0,0,W0,86],fill=c);text(d,(W0/2,42),t,56,W,980,1);return im,d
    im,d=base('কুয়াকাটা শহরের ম্যাপ',(8,112,150));d.rectangle([24,104,1000,566],fill=(196,224,170));d.rectangle([24,440,1000,566],fill=(70,160,205));d.rectangle([24,412,1000,440],fill=(238,214,160))
    for a in(((512,104),(512,412)),((24,250),(1000,250)),((200,150),(200,412)),((800,150),(800,412)),((24,340),(1000,340))):d.line(a,fill=W,width=16)
    d.ellipse([478,216,546,284],fill=(255,190,50),outline=W,width=8)
    for x,y,c,t in((512,392,(226,40,40),'জিরো পয়েন্ট'),(300,205,(130,70,170),'বৌদ্ধমন্দির'),(700,205,(20,120,190),'পার্কিং'),(130,392,(240,120,20),'লেম্বুর চর'),(890,392,(240,120,20),'গঙ্গামতি')):
        d.polygon([(x,y),(x-20,y-34),(x+20,y-34)],fill=c);d.ellipse([x-24,y-66,x+24,y-18],fill=c);d.ellipse([x-9,y-51,x+9,y-33],fill=W);text(d,(x,y+22),t,34,(20,40,60),240,1)
    out.append(im)
    im,d=base('আজকের আবহাওয়া',(220,120,20));d.ellipse([90,170,290,370],fill=(255,200,50))
    for k in range(12):
        a=k*np.pi/6;d.line([(190+125*np.cos(a),270+125*np.sin(a)),(190+155*np.cos(a),270+155*np.sin(a))],fill=(255,200,50),width=14)
    d.ellipse([190,290,330,420],fill=(236,244,250));d.ellipse([260,260,400,420],fill=(236,244,250));d.rounded_rectangle([170,350,430,424],36,fill=(236,244,250))
    text(d,(690,210),'২৮° সে.',130,W,560,2);text(d,(690,330),'রোদেলা আকাশ',62,Y,560,1);text(d,(690,410),'সমুদ্র শান্ত',52,(150,225,255),560,1)
    for k,t in enumerate(('জোয়ার','বাতাস','আর্দ্রতা')):d.rounded_rectangle([60+k*312,470,340+k*312,556],18,fill=(24,70,110));text(d,(200+k*312,512),t,46,W,260,1)
    out.append(im)
    im,d=base('জরুরি তথ্য',(200,30,34))
    for k,(t,c) in enumerate((('ট্যুরিস্ট পুলিশ',(20,90,170)),('হাসপাতাল ও অ্যাম্বুলেন্স',(200,40,50)),('ফায়ার সার্ভিস',(226,110,20)),('লাইফগার্ড',(16,130,90)))):
        y=112+k*116;d.rounded_rectangle([40,y,984,y+100],22,fill=(24,54,88));d.ellipse([58,y+10,138,y+90],fill=c);d.rectangle([90,y+26,106,y+74],fill=W);d.rectangle([74,y+42,122,y+58],fill=W);text(d,(560,y+48),t,60,W,780,1)
    out.append(im);return [np.asarray(i.convert('RGB')) for i in out]
if __name__=='__main__':
    SG={};a=atlas(SG);Image.fromarray(a).convert('RGB').resize((1000,1000)).save('/home/claude/k/atlas.jpg');s=screens();cv2.imwrite('/home/claude/k/scr.jpg',cv2.resize(np.hstack(s),(1500,287))[...,::-1])

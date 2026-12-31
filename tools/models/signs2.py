# places, signposts, notice boards for the walkable Kuakata: atlas 2 + meshes
import sys,math,numpy as np;sys.path.insert(0,'/home/claude/k/src')
import kit as K,signs
from kit import M
from PIL import Image,ImageDraw
W=(255,255,255);Y=(255,214,92)
D={c:'০১২৩৪৫৬৭৮৯'[i] for i,c in enumerate('0123456789')}
bn=lambda n:''.join(D.get(c,c) for c in str(n))
# key,name,x,z (where one arrives), line shown on the board, longer info, colour
PL=[
('zero','জিরো পয়েন্ট',0,-90,'কুয়াকাটার কেন্দ্র','এখান থেকেই সৈকতে নামার সিঁড়ি শুরু। সামনে বঙ্গোপসাগর।',(8,104,150)),
('beach','সমুদ্র সৈকত',0,-34,'সূর্যোদয় ও সূর্যাস্ত','একই সৈকত থেকে সূর্যোদয় আর সূর্যাস্ত দুটোই দেখা যায়।',(10,120,170)),
('plaza','পর্যটন চত্বর',0,-250,'তথ্য ও আড্ডার জায়গা','বড় পর্দায় শহরের ম্যাপ দেখুন। দুই পাশে হোটেল জোন।',(120,64,140)),
('hotel','হোটেল জোন',70,-222,'থাকার জায়গা','সৈকত থেকে হেঁটে কয়েক মিনিটের পথ।',(160,60,60)),
('chow','চৌরাস্তা ও ফোয়ারা',26,-452,'শহরের মাঝখান','সাগরকন্যার ভাস্কর্য আর ফোয়ারা। চার দিকে চার রাস্তা।',(16,110,88)),
('gate','স্বাগতম তোরণ',18,-1164,'কুয়াকাটায় স্বাগতম','ঢাকা থেকে আসা রাস্তা এই তোরণ দিয়ে শহরে ঢোকে।',(4,88,112)),
('market','রাখাইন মার্কেট',-222,-535,'তাঁতের কাপড় ও হস্তশিল্প','রাখাইনদের হাতে বোনা কাপড়, শামুক-ঝিনুকের গয়না, আচার।',(140,36,28)),
('temple','বৌদ্ধ মন্দির',-232,-558,'রাখাইনদের প্রার্থনার জায়গা','সোনালি চূড়ার মন্দির। জুতা খুলে চুপচাপ ঘুরে দেখুন।',(176,112,20)),
('well','কুয়াকাটার কুয়া',-262,-556,'যে কুয়া থেকে নাম','রাখাইনরা খাবার পানির জন্য কুয়া কেটেছিল। সেই কুয়া থেকেই নাম কুয়াকাটা।',(96,70,44)),
('boat','প্রাচীন নৌকা',-292,-552,'বালুর নিচে পাওয়া','সৈকতের বালুর নিচ থেকে তোলা পুরনো কাঠের পালতোলা নৌকা।',(110,66,30)),
('park','সাগর পার্ক',98,-109,'শিশুদের খেলার মাঠ','দোলনা, স্লিপার আর গাছের ছায়া।',(26,130,70)),
('sou','স্যুভেনির ভিলেজ',-104,-120,'উপহারের দোকান','ঝিনুকের মালা, শোপিস আর হাতের কাজ।',(116,64,26)),
('cot','ইকো কটেজ',52,-158,'কাঠ-বাঁশের ঘর','গাছের ছায়ায় কাঠ আর বাঁশের কটেজ।',(84,96,36)),
('help','ট্যুরিস্ট হেল্পডেস্ক',178,-98,'২৪ ঘণ্টা খোলা','তথ্য, ওয়াশরুম, গোসল ও কাপড় বদলানোর জায়গা পাশাপাশি।',(8,110,170)),
('rick','ই-রিকশা স্টপেজ',-52,-493,'শহরে ঘোরার গাড়ি','ব্যাটারির রিকশায় শহরের সব জায়গায় যাওয়া যায়।',(16,120,64)),
('parking','পার্কিং ও বাস টার্মিনাল',98,-494,'বাস ও গাড়ি রাখার জায়গা','দূরের বাস এখানে থামে, তাই সৈকতের রাস্তা ফাঁকা থাকে।',(6,92,122)),
('ghat','ইকো-বোট ঘাট',420,-16,'নৌভ্রমণ','কাঠের জেটি ধরে সাগরের ওপর হেঁটে যান।',(10,112,78)),
('jhau','ঝাউবন',820,-104,'সাগরপাড়ের সবুজ দেয়াল','ঝাউগাছ ঝড়-জলোচ্ছ্বাস থেকে উপকূলকে আগলে রাখে।',(40,104,52)),
('ganga','গঙ্গামতি ভিউপয়েন্ট',1250,-84,'সূর্যোদয় দেখার জায়গা','ভোরে এখান থেকে সাগরের বুক চিরে সূর্য উঠতে দেখা যায়।',(206,96,24)),
('tower','ওয়াচ টাওয়ার',1287,-90,'উঁচু থেকে পুরো সৈকত','ওপরে উঠলে বন, সৈকত আর সাগর একসঙ্গে দেখা যায়।',(150,84,40)),
('crab','লাল কাঁকড়ার চর',1420,-34,'কাঁকড়া দেখুন, ধরবেন না','কাছে গেলেই লাল কাঁকড়ার দল গর্তে লুকিয়ে পড়ে।',(200,40,30)),
('shut','শুঁটকি পল্লী',-860,-70,'মাছ শুকানোর গ্রাম','জেলেরা বাঁশের মাচায় মাছ শুকিয়ে শুঁটকি বানান।',(130,92,48)),
('marine','মেরিন ড্রাইভ',752,-110.6,'সাগরপাড়ের রাস্তা','এক পাশে সাগর, আরেক পাশে বন। পূর্বে কাউয়ার চর, পশ্চিমে তিন নদীর মোহনা।',(8,110,150)),
('gbon','গঙ্গামতির জঙ্গল',1900,-236,'মেরিন ড্রাইভের দুই পাশে বন','কেওড়া, গেওয়া আর ঝাউয়ের ঘন বন। সরু পথ ধরে ভেতরে হাঁটুন।',(24,96,44)),
('bosu','বসুধা আইল্যান্ড',2900,160,'কাঠের সেতু দিয়ে দ্বীপে','কাঠের সেতু পেরিয়ে নারকেলগাছে ঘেরা ছোট দ্বীপ।',(16,130,110)),
('swiss','মিনি সুইজারল্যান্ড',3520,-262,'সবুজ টিলা ও লেক','সবুজ ঘাসের টিলা, মাঝখানে লেক, পাশে তাঁবু।',(70,130,30)),
('kauar','কাউয়ার চর',3880,-56,'নিরিবিলি সৈকত','মেরিন ড্রাইভের পূর্ব মাথা। ভোরে সূর্যোদয় দেখার জায়গা।',(196,90,30)),
('lbon','লেম্বুর বন',-1950,-80,'সাগরের ধারে বন','বনের গাছ নেমে এসেছে সৈকতে। বালুতে ছড়ানো শ্বাসমূল আর মরা গাছ।',(40,110,40)),
('mohona','তিন নদীর মোহনা',-2640,-86,'নদী মিশেছে সাগরে','মেরিন ড্রাইভের পশ্চিম মাথা। ঘাট থেকে বোট ছাড়ে।',(12,96,140)),
('fatra','ফাতরার বন',-3080,-66,'নদীর ওপারে ম্যানগ্রোভ বন','শুধু বোটে যাওয়া যায়। কাদামাটিতে শ্বাসমূলের বন।',(20,86,50)),
('bijoy','চরবিজয়',900,1392,'সাগরের মাঝে জেগে ওঠা চর','লাল কাঁকড়া আর অতিথি পাখির চর। শুধু বোটে যাওয়া যায়।',(200,50,36)),
('mishri','মিশ্রিপাড়া বৌদ্ধ বিহার',1600,-499,'রাখাইন পাড়ার বিহার','সীমা বৌদ্ধ বিহার, মিশ্রিপাড়ার রাখাইনদের প্রার্থনার জায়গা।',(170,104,20)),
('alipur','আলীপুর মৎস্য বন্দর',99,-1722,'মাছের বড় আড়ত','ট্রলার থেকে মাছ নামে, শেডে নিলাম হয়। ইলিশ, রূপচাঁদা, কোরাল।',(10,90,150)),
('bus','তুলাতলী বাস স্ট্যান্ড',23,-1422,'কুয়াকাটা পৌর বাস টার্মিনাল','মহাসড়কের পাশে। ঢাকা, বরিশাল আর খুলনার বাস এখান থেকে ছাড়ে।',(12,100,70)),
('pump','রাজা ফিলিং স্টেশন',-15,-2336,'অকটেন, পেট্রোল, ডিজেল','মহিপুর পার হয়ে উত্তরে, রাস্তার পশ্চিম পাশে। ২৪ ঘণ্টা খোলা তেলের পাম্প।',(196,46,54)),
('mohipur','মহিপুর মৎস্য বন্দর',99,-1898,'নদীর উত্তর পাড়ের আড়ত','সেতুর ওপারে জেলেদের আরেক বড় ঘাট। সারি সারি ট্রলার।',(20,110,120)),
('lebu','লেম্বুর চর',-1250,-84,'সূর্যাস্ত দেখার জায়গা','বিকেলে এখানকার সৈকতে বসে সূর্যাস্ত দেখা যায়।',(16,96,120)),
]
P={p[0]:p for p in PL}
NO='plaza gate park sou cot help rick parking tower'.split()   # not there today
NEW={p[0]:p for p in[('panju','পাঞ্জুপাড়া মোড়',1171,-354.5,'তিন রাস্তার মোহনা','পশ্চিমে রাখাইন মার্কেট, দক্ষিণে বেড়িবাঁধের রাস্তা, উত্তরে পাঞ্জুপাড়া হয়ে মিশ্রিপাড়া।',(120,70,30)),('sikder','সিকদার রিসোর্ট',965,-262,'দুই রাস্তার মাঝের বড় রিসোর্ট','দক্ষিণের গেট বেড়িবাঁধের রাস্তায়, উত্তরের গেট পাঞ্জুপাড়ার রাস্তায়। ভিলা আর সুইমিং পুল আছে।',(14,86,80)),('zero','জিরো পয়েন্ট',0,-94,'রাস্তার শেষ, সৈকতের শুরু','প্রধান সড়ক এখানে এসে সৈকতে মিশেছে। দুই পাশে ছোট ছোট দোকান।',(8,104,150)),
('hotel','হোটেল পাড়া',250,-364.8,'থাকার জায়গা','রাখাইন মার্কেটের রাস্তার দুই পাশে গায়ে গায়ে হোটেল আর গেস্ট হাউস।',(160,60,60)),
('chow','চৌরাস্তা',9,-238,'শহরের ব্যস্ত মোড়','দক্ষিণে সৈকত, পূর্বে হোসেনপাড়া, পশ্চিমে সাগরপাড় হয়ে লেম্বুর বন। সারা দিন অটো-রিকশার ভিড়।',(16,110,88)),
('hosen','হোসেনপাড়া',540,-234.6,'বেড়িবাঁধের ধারের গ্রাম','চৌরাস্তা থেকে পূর্বের সোজা রাস্তা। এক পাশে জঙ্গল আর সাগর, ভেতরের পাশে পাতলা বসতি।',(60,110,40)),
('block','কংক্রিট ব্লক পাড়',-1010,-108,'সাগরের ভাঙন ঠেকানোর বাঁধ','পশ্চিমের রাস্তা এখানে সাগরের গা ঘেঁষে লেম্বুর বনের দিকে গেছে।',(70,90,110)),
('fry','ফিশ ফ্রাই ও ঝিনুক মার্কেট',36,-110.5,'সৈকতের দোকানপাট','টিনের ছাউনির নিচে মাছ ভাজা, আচার, ঝিনুকের গয়না।',(190,60,30)),
('ghat','ট্রলার ঘাট',420,-16,'নৌভ্রমণ','এখান থেকে ট্রলারে চরবিজয় আর ফাতরার বন যাওয়া যায়।',(10,112,78))]}
E4=('market','temple','well','boat')   # stand 345 m further east today
NPL=[p[:2]+(p[2]+345,p[3]+120)+p[4:] if p[0] in E4 else NEW.get(p[0],p) for p in PL if p[0] not in NO]+[NEW['fry'],NEW['hosen'],NEW['sikder'],NEW['panju'],NEW['block']];NP={p[0]:p for p in NPL}
NPOST=[(6.6,-128,'chow fry hotel'),(-6.8,-352,'market temple hotel'),(6.8,-216,'zero fry'),(-6.8,-247,'chow bus'),(178,-367.6,'market temple well'),(95,-428.5,'temple well boat'),(330,-99,'ghat zero jhau'),(408,-58,'ghat ganga zero'),(690,-96,'jhau ganga zero'),(-690,-124.6,'shut lebu zero'),(7,-1140,'chow zero bus'),(348,-366.6,'sikder panju mishri'),(346,-223.6,'hosen sikder'),(1188,-245,'swiss bosu panju')]
NBOARD={'zero':(10.5,-99.5,-.3),'chow':(16.5,-214.5,-2.2),'hotel':(258,-367.5,.3),'panju':(1168,-368.2,.3),'fry':(29,-99.5,2.9)}
NGB=[(10.6,-247,'S','^zero <hosen <swiss >block >lbon','^market ^bus'),(-10.6,-374,'S','<market <temple <sikder ^chow ^zero','^bus ^pump'),(18.5,-238.2,'E','^hosen ^sikder ^bosu ^swiss','^chow ^lbon'),(-10.8,-216,'N','<block <lbon <fatra ^market >hosen','^zero ^fry'),(22,-352.4,'E','^market ^hotel ^sikder ^panju','^chow ^bus'),(1148,-352.6,'E','^mishri >hosen >swiss','^sikder ^market')]
INT=lambda x,z:abs(x)<906 and -1254<z<30
def nowset(ks):return[k for k in ks if k in NP]
# x,z -> which places its arrows show
POSTS=[(7,-99,'chow temple ganga lebu help'),(-8,-83,'beach sou park'),(-14,-140,'sou cot zero'),(14,-228,'hotel plaza chow'),(-14,-318,'chow temple parking beach'),
(-34,-446,'temple market zero parking'),(34,-514,'gate parking rick temple'),(-34,-514,'rick market well gate'),(44,-466,'parking zero gate'),
(-140,-494,'market temple rick chow'),(-208,-520,'temple well boat chow'),(-250,-552,'temple well boat market'),(150,-468,'chow parking hotel'),
(22,-1140,'chow temple zero'),(20,-820,'gate chow zero'),(152,-99,'help park zero ghat'),(-152,-99,'sou zero shut'),(330,-99,'help ghat jhau zero'),(-330,-99,'shut lebu zero'),
(408,-58,'ghat ganga zero'),(560,-97,'jhau ganga ghat'),(-600,-97,'shut lebu zero'),(700,-78,'jhau ganga zero'),(-760,-76,'shut lebu zero'),(980,-78,'ganga tower crab'),(-1040,-76,'lebu shut'),(1222,-90,'ganga tower crab jhau'),(1340,-66,'crab tower'),(-1216,-90,'lebu shut zero'),
(728,-126.8,'gbon swiss jhau ganga zero'),(-728,-126.8,'lbon mohona shut zero'),(1640,-126.8,'gbon bosu mishri crab'),(2892,-104,'bosu swiss gbon'),(3510,-126.8,'swiss kauar bosu'),(3890,-98,'kauar swiss zero'),(-1938,-105,'lbon mohona zero'),(-2628,-98,'mohona fatra bijoy lbon'),(8.2,-1676,'alipur mohipur zero'),(8.4,-1946,'mohipur alipur pump'),(-7.4,-2276,'pump mohipur zero'),(-7.2,-1300,'bus alipur zero'),(412,-40,'bijoy ghat'),(1572,-488,'mishri gbon chow'),(912,1366,'bijoy ghat fatra')]
NOTE=[ # x,z,yaw,title,lines,colour
(14,-64,0,'গোসলের নিয়ম',['লাল পতাকা উড়লে পানিতে নামবেন না','লাইফগার্ডের সীমার ভেতরে থাকুন'],(200,30,34)),
(-14,-64,0,'জোয়ার-ভাটা',['ভাটার টানে সাগরে নামা বিপজ্জনক','শিশুদের হাত ধরে রাখুন'],(200,30,34)),
(120,-62,0,'সৈকত পরিষ্কার রাখুন',['প্লাস্টিক ও ময়লা ডাস্টবিনে ফেলুন'],(20,120,64)),
(-120,-62,0,'সৈকতে গাড়ি নয়',['মোটরসাইকেল চালানো নিষেধ'],(200,30,34)),
(300,-62,0,'গোসলের নিয়ম',['লাল পতাকা উড়লে পানিতে নামবেন না'],(200,30,34)),
(-244,-560,.0,'মন্দিরে ঢোকার আগে',['জুতা খুলে ঢুকুন','নীরবতা বজায় রাখুন'],(176,112,20)),
(790,-90,0,'বন বাঁচান',['গাছ কাটা ও আগুন জ্বালানো নিষেধ'],(26,110,56)),
(1392,-46,0,'লাল কাঁকড়া',['ধরবেন না, তাড়া করবেন না','দূর থেকে দেখুন'],(200,40,30)),
(40.5,-499,2.4,'রাস্তা পারাপার',['জেব্রা ক্রসিং দিয়ে পার হোন','দুই দিক দেখে নিন'],(16,96,180)),
(-40.5,-461,-.7,'গাড়ি আস্তে চালান',['সামনে পথচারী'],(16,96,180)),
(166,-99.5,0,'জরুরি সেবা',['পুলিশ, ফায়ার সার্ভিস, অ্যাম্বুলেন্স','কল করুন ৯৯৯'],(200,30,34)),
(404,-30,0,'নৌকায় ওঠার আগে',['লাইফ জ্যাকেট পরুন'],(16,96,180)),
(-6.5,-126,0,'স্বাগতম',['কুয়াকাটা ঘুরে দেখুন','তীর চিহ্ন দেখে পথ চলুন'],(8,104,150)),
]
BOARD={ # where the name board of a place stands: x,z,yaw (in view as one arrives)
'beach':(24,-62,0),'plaza':(-8.8,-236,0),'hotel':(66.5,-229.5,0),'chow':(19.5,-456.5,2.4),'market':(-231.5,-538.6,1.2),'temple':(-227.6,-564.2,0),'well':(-266.6,-562,0),'boat':(-298.2,-556,0.1),'sou':(-111,-123.6,1.2),'cot':(57.5,-164,-.3),
'rick':(-58.5,-494.6,1.2),'parking':(93,-500,0),'jhau':(826,-103.5,-.2),'tower':(1282.500,-97.5,0),'crab':(1427,-28.5,2.7),'shut':(-863.5,-62.5,2.9),'gate':(23.2,-1172,-.1),'park':(103.2,-112.4,0),'ganga':(1244.6,-80.2,2.9),'lebu':(-1255.4,-80.2,3.3),'ghat':(424,-8.5,2.8),'help':(174.2,-101.2,0),'zero':(-5,-98.4,.2),
'marine':(742,-126.6,0),'gbon':(1909,-130.5,0),'bosu':(2894.5,122,0),'swiss':(3513,-133.2,0),'kauar':(3868,-84,2.9),'lbon':(-1960,-90,0),'mohona':(-2649,-81,2.9),'fatra':(-3073,-58,3.1),'bijoy':(892.5,1364.5,2.9),'mishri':(1620,-497,-.2),'alipur':(30,-1696,-.7),'mohipur':(30,-1924,-2.4)}
# big direction boards. x,z, heading of the traveller who reads it (N E S W), rows "arrow place", rows for the one coming the other way
GB=[(10.6,-108,'N','^plaza ^chow >park <sou','^beach >lebu <ganga'),(33,-98.6,'E','^park ^help ^ghat ^ganga','^zero ^sou ^shut ^lebu'),(-33,-98.6,'W','^sou ^shut ^lebu','^zero ^park ^ganga'),(-14.4,-203,'N','>hotel ^chow ^temple','<cot ^zero ^beach'),
(15.5,-424,'N','^gate <market <temple >parking','^plaza ^zero ^beach'),(23.6,-548,'S','^beach >market >temple <parking','^gate'),(-23.6,-560,'S','^beach >temple >well <parking','^gate'),
(-72,-467.5,'E','^parking <gate >beach','^market ^temple ^boat'),(76,-467.5,'W','^market ^temple >gate <beach','^parking'),(-126,-497.5,'W','>market >temple >well >boat','^chow ^parking'),(-268,-541,'N','>temple <boat ^well','<market <chow'),
(23.6,-1120,'S','^chow ^temple ^zero ^beach','^gate'),(23.6,-800,'S','^chow ^market ^beach','^gate'),(-23.6,-940,'S','^chow ^temple ^beach','^gate'),
(200,-98.6,'E','^ghat ^jhau ^ganga','^park ^zero ^chow'),(394,-98.6,'E','>ghat ^jhau ^ganga ^crab','^help ^zero ^chow'),(610,-98.6,'E','^jhau ^ganga ^tower ^crab','^ghat ^zero'),(-200,-98.6,'W','^shut ^lebu','^sou ^zero ^chow'),(-450,-98.6,'W','^shut ^lebu','^sou ^zero ^ganga'),(-650,-80,'W','^shut ^lebu','^zero ^chow'),
(1010,-74,'E','^ganga ^tower ^crab','^jhau ^zero'),(1215,-62,'E','<ganga <tower ^crab','^jhau ^zero'),(1360,-62,'W','>tower >ganga ^zero','^crab'),(-1050,-74,'W','^lebu','^shut ^zero ^chow'),
(-143,-312,'S','^beach','^market ^temple'),(143,-222,'W','^plaza ^hotel','^ghat'),
(790,-126.9,'E','^gbon ^bosu ^swiss ^kauar','^zero ^chow'),(-790,-126.9,'W','^lbon ^mohona ^fatra','^zero ^chow'),(1610,-126.9,'E','<mishri ^gbon ^swiss','^jhau ^zero'),(2840,-126.9,'E','>bosu ^swiss ^kauar','^gbon ^zero'),(19.4,-1240,'N','>bus ^alipur ^pump','^gate ^chow ^zero'),(-8.6,-2094,'N','<pump','^mohipur ^alipur ^zero'),(8.2,-1956,'N','^pump','^mohipur ^alipur ^chow')]
def bigboards(E,add,hgt):
    N=3072;HH=5664;A=Image.new('RGB',(N,HH),(0,92,66));c=[4,4];W_,RH=500,74
    def panel(x,z,rows):
        rows=rows.split();im=Image.new('RGB',(W_,RH*len(rows)+12),(0,98,70));d=ImageDraw.Draw(im);d.rounded_rectangle([4,4,W_-5,im.size[1]-5],14,outline=W,width=5)
        for i,q in enumerate(rows):
            a,p=q[0],P.get(q[1:]) or NP[q[1:]];y=6+RH*i+RH/2;ax=44 if a in'<^' else W_-44
            if i:d.line([(22,y-RH/2),(W_-22,y-RH/2)],fill=(120,180,150),width=2)
            T={'^':[(0,-26),(23,0),(8,0),(8,26),(-8,26),(-8,0),(-23,0)],'>':[(26,0),(0,-23),(0,-8),(-26,-8),(-26,8),(0,8),(0,23)],'<':[(-26,0),(0,-23),(0,-8),(26,-8),(26,8),(0,8),(0,23)]}[a];d.polygon([(ax+u,y+v) for u,v in T],fill=W)
            L=math.hypot(p[2]-x,p[3]-z);t=f'{bn(max(10,int(round(L/10)*10)))} মি' if L<1000 else f'{bn(round(L/1000,1))} কিমি';f=signs.font(33);x1=W_-22 if a in'<^' else W_-84;d.text((x1,y+1),t,font=f,fill=Y,anchor='rm',stroke_width=1,stroke_fill=Y);x0=84 if a in'<^' else 22;room=x1-d.textlength(t,font=f)-14-x0;s=46
            while d.textlength(p[1],font=signs.font(s))>room:s-=1
            d.text((x0,y+1),p[1],font=signs.font(s),fill=W,anchor='lm',stroke_width=1,stroke_fill=W)
        return im
    def put(n,im):
        w,h=im.size
        if c[1]+h>HH-4:c[0]+=W_+8;c[1]=4
        assert c[0]+w<=N,n;A.paste(im,tuple(c));K.SG['@'+n]=((c[0]+2)/N,(c[1]+2)/HH,(c[0]+w-2)/N,(c[1]+h-2)/HH);c[1]+=h+6
    import nowtown
    L=[(k,*g,add) for k,g in enumerate(GB)]
    for k,(x,z,hd,f,bk) in enumerate(GB):
        if INT(x,z) and z>-1236:continue
        q=[' '.join(v for v in r.split() if v[1:] in NP) for r in(f,bk)];yw={'N':0,'S':math.pi,'E':-math.pi/2,'W':math.pi/2}[hd];xx=math.copysign(8.4,x) if abs(x)<30 else x
        if not all(q):continue
        if q==[f,bk]:nowtown.SIGN.append((f'zg{k}',xx,z,yw))
        else:L.append((f'{k}n',x,z,hd,*q,None));nowtown.SIGN.append((f'zg{k}n',xx,z,yw))
    for i,(x,z,hd,f,bk) in enumerate(NGB):L.append((f'x{i}',x,z,hd,f,bk,None));nowtown.SIGN.append((f'zgx{i}',x,z,{'N':0,'S':math.pi,'E':-math.pi/2,'W':math.pi/2}[hd]))
    for k,x,z,hd,f,bk,add in L:
        m=M();h=0
        for rows in(f,bk):h=max(h,.46*len(rows.split())+.07)
        y0=2.35
        for sx in(-1,1):m.tube((sx*1.28,0,0),(sx*1.28,y0+h+.08,0),.055,(.80,.82,.84),3,0,8);m.box((sx*1.28,.06,0),(.30,.12,.30),(.80,.78,.74),1)
        for s,rows in((1,f),(-1,bk)):
            hh=.46*len(rows.split())+.07;put(f'g{k}{s}',panel(x,z,rows));cy=y0+h-hh/2;m.box((0,cy,s*.045),(3.12,hh,.05),(.70,.72,.74),3);K.sign(m,f'@g{k}{s}',(0,cy,s*.075),3.1,hh-.02,0 if s>0 else math.pi,mat=38)
        E.mesh(f'zg{k}',m.arr());add and add(f'zg{k}',x,float(hgt(x,z)),z,{'N':0,'S':math.pi,'E':-math.pi/2,'W':math.pi/2}[hd])
    # --- notices of the game itself: the map is being worked on; what opens after the missions; the door to a hotel's reception
    def pic(n,w,h,c0,c1,rows,edge):
        im=Image.new('RGB',(w,h));d=ImageDraw.Draw(im)
        for y in range(h):d.line([(0,y),(w,y)],fill=tuple(int(a_+(b_-a_)*y/h) for a_,b_ in zip(c0,c1)))
        d.rectangle([6,6,w-7,h-7],outline=edge,width=6)
        for y,t,sz,f in rows:
            while d.textlength(t,font=signs.font(sz))>w-70:sz-=1
            signs.text(d,(w/2,y),t,sz,f,w-44,1)
        put(n,im)
    pic.put=put
    pic('upd',500,300,(255,196,30),(240,150,10),[(66,'ম্যাপের আপডেট চলছে',64,(40,24,0)),(150,'আরও বাস্তবসম্মত ম্যাপ',50,(90,20,10)),(222,'শীঘ্রই আসছে',58,(40,24,0))],(40,24,0))
    pic('fut',500,300,(24,40,110),(120,30,110),[(56,'মিশন শেষ করুন',56,(255,214,70)),(128,'ভবিষ্যৎ কুয়াকাটায়',58,(255,255,255)),(194,'আপনিই ঘুরতে পারবেন',44,(255,255,255)),(250,'৬টি মিশন',42,(140,240,255))],(255,214,70))
    pic('rec',500,120,(120,24,30),(80,10,20),[(58,'রিসেপশন',74,(255,226,150))],(230,190,90))
    pic('pull',240,90,(250,250,245),(235,235,230),[(43,'ভেতরে আসুন',40,(120,24,30))],(120,24,30))
    pic('jname',500,64,(16,70,52),(10,52,40),[(31,'কুয়াকাটা সৈকত ভ্রমণ',42,(255,240,205))],(16,70,52));pic('jplate',420,100,(10,96,62),(8,84,54),[(48,'পটুয়াখালী ১১-২৪৬৮',52,(250,250,245))],(250,250,245))
    import hillmesh,garage;hillmesh.boards(E,pic);garage.boards(E,pic);import hills2;hills2.boards(E,pic);print('atlas',c,N,HH)#PRC
    for n in('upd','fut'):
        m=M()
        for sx in(-1,1):m.tube((sx*1.6,0,0),(sx*1.6,2.0,0),.075,(.82,.84,.86),3,0,8);m.box((sx*1.6,.1,0),(.42,.2,.42),(.70,.68,.64),7)
        m.box((0,3.2,0),(4.1,2.5,.10),(.30,.32,.35),3)
        for sg,yw in((1,0),(-1,math.pi)):K.sign(m,'@'+n,(0,3.2,sg*.065),4.0,2.4,yw,mat=38)
        E.mesh('z'+n,m.arr())
    m=M()   # origin: middle of the doorway on the floor
    for sx in(-1,1):m.box((sx*1.42,1.35,0),(.34,2.7,.34),(.52,.34,.20),5);m.lathe([(.26,0),(.30,.40),(.24,.42)],(.75,.45,.30),7,0,10,(sx*2.0,0,.35));m.ball((sx*2.0,.78,.35),.42,(.16,.40,.14),1,0,8)
    m.box((0,3.02,0),(3.3,.72,.36),(.42,.10,.12),1);K.sign(m,'@rec',(0,3.02,.19),3.1,.66,0,mat=38);m.box((0,.02,.7),(2.3,.04,1.3),(.60,.10,.12),1);E.mesh('hrec',m.arr())
    m=M();m.box((0,1.30,0),(1.22,2.5,.05),(.34,.52,.58),2)
    for sx in(-1,1):m.box((sx*.59,1.30,0),(.07,2.6,.08),(.86,.70,.36),16)
    for y in(.06,2.56):m.box((0,y,0),(1.22,.10,.08),(.86,.70,.36),16)
    m.box((0,1.25,.07),(.05,.9,.05),(.9,.9,.9),3);K.sign(m,'@pull',(0,1.72,.05),.62,.23,0,mat=38);E.mesh('hleaf',m.arr())
    m=M();m.lathe([(0,0),(.34,.62),(.40,.80),(.34,1.0),(.20,1.13),(0,1.18)],(1.,.72,.05),8,0,14);E.mesh('mpin',m.arr())
    for n,x,z,yw in NINFO:nowtown.SIGN.append(('z'+n,x,z,yw))
    return A
q_=math.pi/2
NINFO=[('upd',-15,-150,.35),('fut',15.5,-152,-.35),('fut',-8.6,-262,0),('upd',9.4,-300,0),('fut',330,-223.4,q_),('upd',300,-367.4,q_),('upd',640,-223.2,q_),('fut',620,-367,q_),('upd',900,-353.4,q_),('fut',1100,-236.8,q_),('upd',1196,-352,q_),('fut',-420,-125.4,q_),('upd',-760,-125.4,q_),('fut',-1500,-125.4,q_),('upd',9.4,-900,0),('fut',-9.4,-760,0),('fut',9.4,-1210,0),('upd',-9.6,-1500,0),('upd',1700,-125.6,q_),('fut',2300,-125.6,q_)]
def build(E,add,hgt):
    N=2048;HH=8192;A=Image.new('RGB',(N,HH),(90,90,90));cur=[4,4,0]
    def put(n,im):
        w,h=im.size
        if cur[0]+w+4>N:cur[0]=4;cur[1]+=cur[2]+6;cur[2]=0
        assert cur[1]+h<HH,(n,cur);A.paste(im.convert('RGB'),(cur[0],cur[1]));K.SG['@'+n]=((cur[0]+2)/N,(cur[1]+2)/HH,(cur[0]+w-2)/N,(cur[1]+h-2)/HH);cur[0]+=w+6;cur[2]=max(cur[2],h)
    import hotelin,pump,ghat,nowtown;hotelin.digits(put,E);cur[0]=4;cur[1]+=cur[2]+6;cur[2]=0;pump.pics(put);cur[0]=4;cur[1]+=cur[2]+6;cur[2]=0;ghat.pics(put);nowtown.pics(put);ghat.shops(E);nowtown.meshes(E);pump.meshes(E);cur[0]=4;cur[1]+=cur[2]+6;cur[2]=0
    S=lambda m,n,c,w,h,yaw=0:K.sign(m,'@'+n,c,w,h,yaw,mat=24)
    shade=lambda c,k:tuple(int(v*k) for v in c)
    for k,(x,z,yaw,t,ls,c) in enumerate(NOTE):   # notice boards
        im=Image.new('RGB',(400,300),(252,250,242));d=ImageDraw.Draw(im);d.rectangle([0,0,400,92],fill=c);signs.text(d,(200,47),t,58,W,370,1)
        for i,l in enumerate(ls):
            q=l.split();f=signs.font(38)
            rows=[];r=''
            for w in q:
                if d.textlength((r+' '+w).strip(),font=f)>368:rows.append(r);r=w
                else:r=(r+' '+w).strip()
            rows.append(r);ls[i]=rows
        al=[r for l in ls for r in l];h=min(50,192/len(al));y0=196-h*(len(al)-1)/2
        for i,r in enumerate(al):signs.text(d,(200,y0+i*h),r,38,(28,34,44),372,1)
        d.rectangle([2,2,397,297],outline=c,width=6);put(f'n{k}',im);m=M()
        for sx in(-1,1):m.tube((sx*.86,0,0),(sx*.86,2.35,0),.05,(.45,.30,.19),5,0,6)
        m.box((0,1.62,0),(1.86,1.42,.07),(.95,.95,.93),1);S(m,f'n{k}',(0,1.62,.045),1.8,1.35);S(m,f'n{k}',(0,1.62,-.045),1.8,1.35,math.pi);E.mesh(f'zn{k}',m.arr());add(f'zn{k}',x,float(hgt(x,z)),z,yaw)
    def board(k_,p,x,z,yaw,add):
        c=p[6];im=Image.new('RGB',(500,196));d=ImageDraw.Draw(im)
        for y in range(196):d.line([(0,y),(500,y)],fill=shade(c,1.08-.4*y/196))
        d.rectangle([5,5,494,190],outline=(255,236,180),width=5);signs.text(d,(250,76),p[1],84,W,460,2);signs.text(d,(250,150),p[4],42,Y,460,1);put('b'+k_,im);m=M()
        for sx in(-1,1):m.box((sx*1.62,1.05,0),(.16,2.1,.16),(.90,.86,.78),7);m.ball((sx*1.62,3.32,0),.11,(.98,.78,.25),16,0,8);m.box((sx*1.62,2.6,0),(.10,1.3,.10),(.48,.32,.20),5)
        m.box((0,2.55,0),(3.3,1.34,.09),(.48,.32,.20),5);S(m,'b'+k_,(0,2.55,.052),3.16,1.24);S(m,'b'+k_,(0,2.55,-.052),3.16,1.24,math.pi);E.mesh('zb'+k_,m.arr());add and add('zb'+k_,x,float(hgt(x,z)),z,yaw)
    for k_,(x,z,yaw) in BOARD.items():
        board(k_,P[k_],x,z,yaw,add)
        if (not INT(x,z) or k_ in('temple','well','boat','market','ghat') ) and k_ in NP:nowtown.SIGN.append(('zb'+k_,x+(345 if k_ in E4 else 0),z+(120 if k_ in E4 else 0),yaw))
    for k_,(x,z,yaw) in NBOARD.items():board(k_+'n',NP[k_],x,z,yaw,None);nowtown.SIGN.append(('zb'+k_+'n',x,z,yaw))
    def post(k,x,z,ks,P,add):   # signpost with arrow boards that really point there
        m=M();ks=list(ks);H=2.25+.40*len(ks);m.tube((0,0,0),(0,H+.12,0),.065,(.93,.94,.95),3,0,8);m.ball((0,H+.2,0),.12,(.98,.78,.25),16,0,8);m.lathe([(.26,0),(.26,.14),(.10,.2)],(.88,.84,.78),7,0,10)
        ks.sort(key=lambda q:math.hypot(P[q][2]-x,P[q][3]-z))
        for i,q in enumerate(ks):
            p=P[q];dx,dz=p[2]-x,p[3]-z;L=math.hypot(dx,dz);t=f'{bn(max(10,int(round(L/10)*10)))} মি' if L<1000 else f'{bn(round(L/1000,1))} কিমি';c=p[6];y=H-.18-i*.40
            w,h=400,66;im=Image.new('RGB',(w,h),shade(c,.95));d=ImageDraw.Draw(im);d.rectangle([2,2,w-3,h-3],outline=(255,255,255),width=2);f=signs.font(34);tw=d.textlength(t,font=f);d.text((w-12,h/2),t,font=f,fill=Y,anchor='rm',stroke_width=1,stroke_fill=Y);s=48
            while d.textlength(p[1],font=signs.font(s))>w-tw-38:s-=1
            d.text((12,h/2),p[1],font=signs.font(s),fill=W,anchor='lm',stroke_width=1,stroke_fill=W);put(f'p{k}_{i}',im)
            # board along local +x turned so that +x points to the place
            yaw=math.atan2(-dz,dx);R=K.Rm(yaw);c0=R@np.array([1.08,0,0.])+np.array([0,y,0]);m.box(c0,(2.16,.35,.05),(.95,.95,.95),1,0,R)
            for s_,o in((0,.031),(1,-.031)):S(m,f'p{k}_{i}',c0+R@np.array([0,0,o]),2.12,.333,yaw+(math.pi if s_ else 0))
            a=c0+R@np.array([1.08,.175,0]);b=c0+R@np.array([1.08,-.175,0]);e=c0+R@np.array([1.36,0,0]);a=a+R@np.array([0,.09,0]);b=b-R@np.array([0,.09,0]);cc=(1.,.86,.36);m.raw([a,b,e],R@np.array([0,0,1.]),0,cc,1);m.raw([a,b,e],R@np.array([0,0,-1.]),0,cc,1)
        E.mesh(f'zp{k}',m.arr());add and add(f'zp{k}',x,float(hgt(x,z)),z,0)
    for k,(x,z,l) in enumerate(POSTS):
        ks=l.split();post(k,x,z,ks,P,add);q=nowset(ks)
        if INT(x,z) or not q:continue
        if q==ks:nowtown.SIGN.append((f'zp{k}',x,z,0.))
        else:post(f'{k}n',x,z,q,NP,None);nowtown.SIGN.append((f'zp{k}n',x,z,0.))
    for k,(x,z,l) in enumerate(NPOST):post(f'x{k}',x,z,l.split(),NP,None);nowtown.SIGN.append((f'zpx{k}',x,z,0.))
    return A

T="""amtali: Amtali আমতলী ইউনিয়ন|Arpangashia আরপাঙ্গাশিয়া|Atharagashia আঠারগাছিয়া|Barabagi বড়বগী|Chhota_Bagi ছোটবগী|Chowra চাওড়া|Gulisakhali গুলিশাখালী|Haldia হলদিয়া|Karaibaria কড়ইবাড়িয়া|Kukua কুকুয়া|Nishanbaria নিশানবাড়িয়া|Pancha_Koralia পঁচাকোড়ালিয়া|Sarikkhali শারিকখালী|Sonakata সোনাকাটা
patuakhali: Auliapur আউলিয়াপুর|Badarpur বদরপুর|Bara_Bighai বড় বিঘাই|Chhota_Bighai ছোট বিঘাই|Itabaria ইটবাড়িয়া|Jainkati জৈনকাঠী|Kalikapur কালিকাপুর|Kamalapur কমলাপুর|Laukati লাউকাঠী|Lohalia লোহালিয়া|Madarbunia মাদারবুনিয়া|Marichbunia মরিচবুনিয়া
dumki: Angaria আঙ্গারিয়া|Lebukhali লেবুখালী|Muradia মুরাদিয়া|Pangashia পাঙ্গাশিয়া
bakerganj: Bhar_Pasha ভরপাশা|Char_Amaddi চরামদ্দি|Charadi চরাদি|Darial দাড়িয়াল|Dudhal দুধল|Durga_Pasha দুর্গাপাশা|Faridpur ফরিদপুর|Garuria গারুড়িয়া|Kabai কবাই|Kalaskati কলসকাঠী|Nalua নলুয়া|Niamati নিয়ামতি|Padri_Shibpur পাদ্রীশিবপুর|Rangasree রঙ্গশ্রী
barishal: Chandpur চাঁদপুরা|Chandra_Mohan চন্দ্রমোহন|Char_Baria চরবাড়িয়া|Char_Kowa চরকাউয়া|Char_Monai চরমোনাই|Jagua জাগুয়া|Kashipur কাশীপুর|Roy_Pasha_Karapur রায়পাশা কড়াপুর|Shayestabad শায়েস্তাবাদ|Tungibaria টুঙ্গীবাড়িয়া
galachipa: Amkhola আমখোলা|Bakulbaria বকুলবাড়িয়া|Bara_Baisdia বড়বাইশদিয়া|Chalitabunia চালিতাবুনিয়া|Char_Biswas চরবিশ্বাস|Char_Kajal চরকাজল|Char_Montaz চরমোন্তাজ|Chhota_Baisdia ছোটবাইশদিয়া|Chiknikandi চিকনিকান্দি|Dakua ডাকুয়া|Galachipa গলাচিপা ইউনিয়ন|Gazalia গজালিয়া|Golkhali গোলখালী|Kalyankalas কল্যাণকলস|Panpatty পানপট্টি|Rangabali রাঙ্গাবালী|Ratandi_Taltali রতনদী তালতলী
barguna: Ayla_Patakata আয়লা পাতাকাটা|Badarkhali বদরখালী|Barguna বরগুনা ইউনিয়ন|Burir_Char বুড়িরচর|Dhalua ঢলুয়া|Gaurichanna গৌরীচন্না|Keorabunia কেওড়াবুনিয়া|M.Baliatali এম বালিয়াতলী|Naltona নলটোনা|Phuljhury ফুলঝুরি
mirzaganj: Amragachhia আমড়াগাছিয়া|Deuli_Subidkhali দেউলী সুবিদখালী|Karabunia কাকড়াবুনিয়া|Madhabkhali মাধবখালী|Majidbari মজিদবাড়িয়া|Mirzaganj মির্জাগঞ্জ ইউনিয়ন
nalchity: Bharabpasha ভৈরবপাশা|Dapdapia দপদপিয়া|Kulkati কুলকাঠী|Kusanghal কুশঙ্গল|Magar মগড়|Mollahat মোল্লারহাট|Nachan_Mohal নাচনমহল|Ranapasha রানাপাশা|Siddhakati সিদ্ধকাঠী|Subidpur সুবিদপুর
betagi: Betagi বেতাগী ইউনিয়ন|Bibichini বিবিচিনি|Bura_Mazumdar বুড়ামজুমদার|Hosnabad হোসনাবাদ|Kazirabad কাজিরাবাদ|Mokamia মোকামিয়া|Sarishamuri সরিষামুড়ি
bauphal: Adabaria আদাবাড়িয়া|Baga বগা|Bauphal বাউফল ইউনিয়ন|Daspara দাশপাড়া|Dhulia ধুলিয়া|Kalaiya কালাইয়া|Kalisuri কালিশুরী|Kanakdia কনকদিয়া|Kanchi_Para কাছিপাড়া|Keshabpur কেশবপুর|Madanpura মদনপুরা|Nazirpur নাজিরপুর|Noamala নওমালা|Surjyamani সূর্যমণি
dashmina: Alipur আলীপুরা|Bahrampur বহরমপুর|Banshbaria বাঁশবাড়িয়া|Betagi_Sankipura বেতাগী সানকিপুর|Dashmina দশমিনা ইউনিয়ন|Rangopaldi রণগোপালদী"""
UN={}
for l in T.split('\n'):
    k,v=l.split(': ',1);UN[k]={(p:=q.split(' ',1))[0].replace('_',' '):p[1] for q in v.split('|')}

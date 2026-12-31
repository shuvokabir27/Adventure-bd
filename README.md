# Highway Crash BD: সোর্স কোড (v2.7)

- `game/src/`: গেমের আসল কোড (three.js + Rapier)
- `game/dist/index.html`: তৈরি গেম, এক ফাইলে। ইন্টারনেট থাকলে ব্রাউজারে চলে
- `game/build.sh`: `src` থেকে `dist/index.html` বানায় (`bash build.sh`, Node.js লাগে)
- `game/brand/`: লোগো, আইকন, ফন্ট
- `game/tools/`: পরীক্ষা, থাম্বনেল ও ভিডিও রেকর্ডের স্ক্রিপ্ট
- `android/`: Android অ্যাপের প্রজেক্ট (`prep.py`, তারপর `make.sh`)
- `sounds/mp3/`: গেমের রেকর্ড করা শব্দ (CC0)

APK বানাতে আলাদা `HighwayCrashBD_signing_key.zip`-এর চাবি (`hcbd.jks`) `android/` ফোল্ডারে রাখতে হবে
আর পাসওয়ার্ড `HCBD_PASS` ভ্যারিয়েবলে দিতে হবে। Android SDK (build-tools 35, platform 35) `android/sdk/`-এ লাগে।

`android/` ও `tools/`-এর স্ক্রিপ্টে `/home/claude/hcbd` ও `/home/claude/apk` পাথ লেখা আছে।
অন্য কম্পিউটারে সেগুলো নিজের ফোল্ডারে বদলে নিন। লাইব্রেরি আনতে `game/` ফোল্ডারে `npm install`।

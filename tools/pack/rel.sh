# usage: rel.sh swnum "message" backupdir
set -e
bash /tmp/B 2>&1 | tail -2; cd /home/claude/pwa2; sed -i "s/kuakata-1[0-9][0-9]/kuakata-$1/" sw.js; bash build.sh >/dev/null 2>&1; python3 web.py | tail -1
cd /home/claude/adventure-bd-server; [ -d public/pc ] || cp -r /tmp/pc_keep public/pc; diff -r /tmp/pc_keep public/pc && echo pc same
for f in kkreal.js kuakata.js kkgl.js kuakata/shop.json kuakata/sign2.jpg; do cmp public/$f /home/claude/kuakata-game/$f; done
git add -A; git status --short | head; git commit -qm "$2

Co-Authored-By: Claude <noreply@anthropic.com>"; git push -q origin main
B=/home/claude/src/$3; mkdir -p $B/make; cp /home/claude/kuakata-game/*.js /home/claude/kuakata-game/kuakata/shop.json $B/; cp /home/claude/kk/zero.py /tmp/ed35*.py /tmp/kk*.js /tmp/zcol.json /tmp/B $B/make/
bash /home/claude/pushall.sh "$2"
for i in $(seq 1 20); do sleep 8; if curl -s https://adventure-bd-server.kiksquad2.workers.dev/sw.js | cmp -s - public/sw.js; then echo live; break; fi; done
cd /tmp/w; timeout 119 python3 -P lv2.py 2>&1 | grep -v "^ " | tail -2 | cut -c1-200

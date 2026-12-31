cd /home/claude/bd
python3 -c "
import json,sys
M=json.load(open('meta.json'))
for k in sys.argv[1:]:print(M[k]['i'],k)" "$@" | xargs -P 2 -L 1 sh -c 'python3 mk.py $0 $1 > /tmp/mk_$1.log 2>&1; tail -1 /tmp/mk_$1.log >> /tmp/batch.log'
echo ALLDONE >> /tmp/batch.log

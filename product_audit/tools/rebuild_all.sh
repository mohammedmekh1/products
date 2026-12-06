#!/bin/bash
# full regeneration: titles -> content -> merchant (+ gpc restore) -> checks.  run from repo root
set -e
python3 product_audit/tools/retitle.py >/dev/null; python3 product_audit/tools/fix_titles.py; python3 product_audit/tools/apply_titles.py|tail -1
python3 product_audit/tools/fix_content.py; python3 product_audit/tools/apply_verified.py; python3 product_audit/tools/apply_title_decisions.py >/dev/null; python3 product_audit/tools/apply_desc_fixes.py >/dev/null
for i in 01 02 03 04 05 06 07 08 09 10 11 12; do b=A0$i; python3 product_audit/tools/build_merchant.py $b "product_audit/batches_v2/${b}_*.out.json" >/dev/null 2>&1; done
python3 - <<'P'
import csv,glob,json
g=json.load(open('product_audit/data/gpc_map.json')); allr=[]
be={str(x['n']):x.get('brand_en') for f in glob.glob('product_audit/batches_v2/*.out.json') for x in json.load(open(f))}
for f in sorted(glob.glob('product_audit/merchant/MERCHANT_A0*.csv')):
    rows=list(csv.DictReader(open(f,encoding='utf-8-sig'))); fl=list(rows[0].keys())
    for r in rows:
        if be.get(r['n']): r['brand']=be[r['n']]
        for k,v in g.get(r['n'],{}).items():
            if not r.get(k): r[k]=v
    w=csv.DictWriter(open(f,'w',newline='',encoding='utf-8-sig'),fieldnames=fl); w.writeheader(); w.writerows(rows); allr+=rows
w=csv.DictWriter(open('product_audit/merchant/MERCHANT_FEED_ALL.csv','w',newline='',encoding='utf-8-sig'),fieldnames=fl); w.writeheader(); w.writerows(allr)
P
python3 product_audit/tools/exclude_supplements.py
python3 product_audit/tools/check_names.py|tail -1; python3 product_audit/tools/title_check.py; python3 product_audit/tools/validate_merchant.py 2>&1|tail -1

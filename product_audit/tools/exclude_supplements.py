"""Temporary: move real dietary supplements out of MERCHANT_A00x.csv + FEED_ALL into data/verify_final/MERCHANT_EXCLUDED_SUPPLEMENTS.csv (kept in sync pages/store)."""
import csv,glob
EX={854,953,954,955,956,1598,1600,1949,1950,1951,2161,2162}
out=[];fl=None;allr=[]
for f in sorted(glob.glob('product_audit/merchant/MERCHANT_A0*.csv')):
    rows=list(csv.DictReader(open(f,encoding='utf-8-sig'))); fl=list(rows[0].keys())
    keep=[r for r in rows if int(r['n']) not in EX]; out+=[dict(r,batch=f[-8:-4]) for r in rows if int(r['n']) in EX]
    w=csv.DictWriter(open(f,'w',newline='',encoding='utf-8-sig'),fieldnames=fl); w.writeheader(); w.writerows(keep); allr+=keep
w=csv.DictWriter(open('product_audit/merchant/MERCHANT_FEED_ALL.csv','w',newline='',encoding='utf-8-sig'),fieldnames=fl); w.writeheader(); w.writerows(allr)
if out:
    w=csv.DictWriter(open('product_audit/data/verify_final/MERCHANT_EXCLUDED_SUPPLEMENTS.csv','w',newline='',encoding='utf-8-sig'),fieldnames=['batch']+fl); w.writeheader(); w.writerows(sorted(out,key=lambda r:int(r['n'])))
print('excluded',len(out),'feed',len(allr))

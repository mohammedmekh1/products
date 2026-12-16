"""Step 1 of the brands job. Reads the Salla brands export, finds duplicates, and lists the brands still missing.
usage: python3 product_audit/tools/brands_prepare.py
in : product_audit/brands/export_2026-12-06.xlsx , product_audit/deliverables_final/brands_to_add.csv
out: product_audit/brands/existing_unique.csv   (one keeper row per brand + which export rows are its copies)
     product_audit/brands/duplicates_to_delete.csv (export row numbers of the extra copies, with name+logo, so they can be deleted in the Salla dashboard)
     product_audit/brands/todo.csv (brands that must be created; the input of brand_hunt.py)"""
import openpyxl,csv,re,collections
SRC='product_audit/brands/export_2026-12-06.xlsx'
def keys(s):
    return {re.sub(r'[^a-z0-9؀-ۿ]','',p.lower()) for p in re.split(r'[|;]',s or '')} - {''}
ws=openpyxl.load_workbook(SRC).active
hdr=[c.value for c in ws[1]]; rows=[(i,list(r)) for i,r in enumerate(ws.iter_rows(min_row=2,values_only=True),start=2)]
groups=[]   # each: {'keys':set,'rows':[(rownum,row)]}
for rn,r in rows:
    ks=keys(r[0])
    g=next((g for g in groups if g['keys']&ks),None)
    if g is None: g={'keys':set(),'rows':[]}; groups.append(g)
    g['keys']|=ks; g['rows'].append((rn,r))
def score(r): return sum(bool(x) for x in r)*1000+len(r[1] or '')+len(r[6] or '')
keep=[];dups=[]
for g in groups:
    best=max(g['rows'],key=lambda x:(score(x[1]),-x[0]))
    keep.append((best,g))
    for rn,r in g['rows']:
        if rn!=best[0]: dups.append((rn,r[0],r[2],best[0]))
with open('product_audit/brands/existing_unique.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['keeper_row','name','copies','missing_short_desc','missing_page_title','missing_page_desc','logo'])
    for (rn,r),g in keep: w.writerow([rn,r[0],len(g['rows']),int(not r[1]),int(not r[4]),int(not r[6]),r[2]])
with open('product_audit/brands/duplicates_to_delete.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['export_row','name','logo','keeper_row']);w.writerows(sorted(dups))
have=set().union(*[g['keys'] for g in groups])
need=list(csv.DictReader(open('product_audit/deliverables_final/brands_to_add.csv',encoding='utf-8-sig')))
todo=[]
for b in need:
    en=b['الماركة بالاسم الرسمي (كما في ملف سلة)'];ar=[a.strip() for a in b['الاسم العربي المستخدم في العناوين'].split(';') if a.strip()]
    if (keys(en)|set().union(*[keys(a) for a in ar]))&have: continue
    todo.append([en,ar[0] if ar else '',b['عدد المنتجات'],b['مثال منتج']])
with open('product_audit/brands/todo.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['english','arabic','products','example']);w.writerows(todo)
print('rows',len(rows),'unique brands',len(keep),'duplicate rows to delete',len(dups),'| brands still missing',len(todo))
print('keepers missing: short desc',sum(1 for (rn,r),g in keep if not r[1]),'page title',sum(1 for (rn,r),g in keep if not r[4]),'page desc',sum(1 for (rn,r),g in keep if not r[6]))

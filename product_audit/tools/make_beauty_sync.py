"""Build sync page for the owner's beauty file (beauty_file/excel/beauty_products.xlsx).
Uses the sheet's own name/description/price/brand/gtin/images and the 'ميرشنت وSEO' sheet. Price check vs source = source*1.45.
usage: python3 product_audit/tools/make_beauty_sync.py"""
import openpyxl,json,re,csv
X='beauty_file/excel/beauty_products.xlsx'
wb=openpyxl.load_workbook(X,read_only=True)
rows=list(wb['المنتجات'].iter_rows(values_only=True));ix={k:i for i,k in enumerate(rows[1])}
data=[r for r in rows[2:] if r and r[1]]
mer={r[0]:r for r in list(wb['ميرشنت وSEO'].iter_rows(values_only=True))[1:] if r and r[0]}
img={r[0]:r for r in list(wb['مصادر الصور'].iter_rows(values_only=True))[1:] if r and r[0]}
src={}
for i,r in enumerate(openpyxl.load_workbook('store_data/merchant_data/بيوتي ون1.xlsx',read_only=True)['قائمة المنتجات'].iter_rows(values_only=True)):
    if i and r[0]:
        try: src[str(r[0]).strip().lstrip('0')]=float(str(r[3]).replace(',',''))
        except: pass
FIX=[('يزيل','ينظف'),('إزالة','تنظيف'),('تفتيح','تحسين مظهر'),('ضمان','')]
items=[];rep=[];issues=[]
for k,r in enumerate(data):
    sku=str(r[ix['رمز المنتج sku']]).strip();bc=str(r[ix['الباركود']]).strip();p=float(r[ix['سعر المنتج']])
    d=str(r[ix['الوصف']] or '')
    d0=d
    for a,b in FIX: d=d.replace(a,b)
    if d!=d0: rep.append(sku)
    m=mer.get(sku);mt=str(m[3] or '') if m else '';md=str(m[4] or '') if m else ''
    for a,b in FIX: mt=mt.replace(a,b);md=md.replace(a,b)
    im=img.get(sku);images=[u for u in (im[2],im[5]) if u and str(u).startswith('https://')] if im else []
    s=src.get(bc.lstrip('0'))
    if s is not None and abs(p-s*1.45)>1.01: issues.append((sku,s,p,round(s*1.45,1)))
    qty=20 if p<=50 else 10
    items.append(dict(old=False,images=images,alt=str(r[ix['وصف صورة المنتج']] or r[1])[:200],qty=qty,n=3001+k,barcode=bc,gtin=str(r[ix['GTIN']] or bc),price=int(round(p)),name=str(r[1]),brand=str(r[ix['الماركة']] or ''),description=d,mt=mt,md=md,skus=[sku,'MNT-'+bc]))
data_js=json.dumps(items,ensure_ascii=False).replace('<','\\u003c')
html=open('product_audit/tools/sync_template.html',encoding='utf8').read().replace('__BATCH__','B001').replace('__DATA__',data_js)
open('product_audit/pages/sync_B001.html','w',encoding='utf8').write(html)
print(len(items),'items',len(html)//1024,'KB; banned-word fixes',len(rep),'; price mismatches',issues)

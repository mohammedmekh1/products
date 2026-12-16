#!/usr/bin/env python3
"""يجمع مخرجات الكتابة مع بيانات الحزمة في ملفات التسليم + تقرير.
الاستخدام: python3 -I assemble.py <مجلد_الحزمة> <مجلد_العمل> <من> <إلى> <مجلد_التسليم>
السعر = سعر الجرد الخام × 1.45 مقرّبًا لأقرب ريال (قاعدة المالك). الكمية 20 إن السعر ≤ 50 وإلا 10. الحالة hidden. لا يُرفع شيء إلى سلة من هنا."""
import sys,os,json,csv,glob,openpyxl,collections
pk,W,a,b,D=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
os.makedirs(D,exist_ok=True)
F1=[f for f in os.listdir(pk) if f.startswith('01-')][0]
ws=openpyxl.load_workbook(os.path.join(pk,F1),read_only=True)['المخزون النهائي'];it=ws.iter_rows(values_only=True);next(it);next(it);h=list(next(it))
inv={int(r['رقم المنتج']):r for r in (dict(zip(h,x)) for x in it) if r['رقم المنتج'] is not None and a<=int(r['رقم المنتج'])<=b}
def ok(g):
    g=str(g or '').strip()
    if not g.isdigit() or len(g) not in(8,12,13,14):return False
    d=[int(c) for c in g[::-1]];s=sum(x*(3 if i%2==0 else 1) for i,x in enumerate(d[1:]));return (10-s%10)%10==d[0]
iss=json.load(open(os.path.join(W,'issues.json'))) if os.path.exists(os.path.join(W,'issues.json')) else {}
rows=[];stat=collections.Counter()
for fo in sorted(glob.glob(os.path.join(W,'out','out_*.json'))):
    for x in json.load(open(fo)):
        n=x['n'];r=inv.get(n)
        if not r:continue
        raw=float(r['سعر الجرد الخام']);price=int(raw*1.45+0.5)
        gt=str(r['GTIN مطابق في دليل'] or '').strip();gtin=gt if ok(gt) else ''
        ready=bool(x['upload_ready']) and str(n) not in iss
        stat['ready' if ready else 'hold']+=1
        sub=str(r['تصنيف قالب سلة المقترح'] or '')
        rows.append({'n':n,'sku':r['SKU'],'name':x['name_ar'],'brand':x.get('brand') or r['العلامة'] or '','price_sar':price,'quantity':20 if price<=50 else 10,'status':'hidden',
         'category':sub,'google_category_id':r['رقم فئة Google'] or '','gtin':gtin,'weight_g':r['وزن تشغيلي تقديري (جم)'] or 500,
         'description_html':x['description_html'],'short_desc':x['short_desc'],'seo_title':x['seo_title'],'meta_description':x['meta_description'],
         'merchant_title':x['merchant_title'],'merchant_description':x['merchant_description'],'image_alt':x['image_alt'],
         'image_class':r['فئة الصورة'],'image_main':r['صورة رئيسية داخل الأرشيف'] or '','image_extra':r['صور إضافية داخل الأرشيف'] or '',
         'upload_ready':'yes' if ready else 'no','flags':' | '.join(x.get('flags',[])+iss.get(str(n),[]))})
cols=list(rows[0])
def w(name,rs,cs):
    with open(os.path.join(D,name),'w',newline='',encoding='utf-8-sig') as f:
        d=csv.DictWriter(f,fieldnames=cs,extrasaction='ignore');d.writeheader();d.writerows(rs)
w('salla_ready.csv',[r for r in rows if r['upload_ready']=='yes'],cols)
w('on_hold.csv',[r for r in rows if r['upload_ready']=='no'],['n','sku','name','flags'])
w('merchant_ready.csv',[dict(id=r['sku'],title=r['merchant_title'],description=r['merchant_description'],brand=r['brand'],gtin=r['gtin'],identifier_exists='yes' if r['gtin'] else 'no',availability='in_stock',condition='new',price=f"{r['price_sar']} SAR",product_type=r['category'],google_product_category=r['google_category_id']) for r in rows if r['upload_ready']=='yes'],['id','title','description','brand','gtin','identifier_exists','availability','condition','price','product_type','google_product_category'])
rep=f"# تقرير الدفعة {a}-{b}\n\n- المنتجات: {len(rows)}\n- جاهزة للرفع: {stat['ready']}\n- معلّقة: {stat['hold']}\n- مع GTIN صالح: {sum(1 for r in rows if r['gtin'])}\n- بصورة رئيسية: {sum(1 for r in rows if r['image_main'])}\n\n## أسباب التعليق الأكثر تكرارًا\n"
c=collections.Counter(f.split(':')[0].strip() for r in rows if r['upload_ready']=='no' for f in r['flags'].split(' | ') if f)
rep+='\n'.join(f'- {k}: {v}' for k,v in c.most_common(12))
open(os.path.join(D,'REPORT.md'),'w',encoding='utf-8').write(rep+'\n');print(rep)

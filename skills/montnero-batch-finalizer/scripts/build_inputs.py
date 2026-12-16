#!/usr/bin/env python3
"""يبني ملفات إدخال (20 منتجًا لكل ملف) من حزمة Montnero لنطاق أرقام منتجات.
الاستخدام: python3 -I build_inputs.py <مجلد_الحزمة_المفكوك> <من> <إلى> <مجلد_العمل>
ينتج <مجلد_العمل>/in/in_XX.json. لا يقرأ شيئًا من الإنترنت."""
import sys,json,collections,os,openpyxl
pk,a,b,work=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
F1=[f for f in os.listdir(pk) if f.startswith('01-')][0];F4=[f for f in os.listdir(pk) if f.startswith('04-')][0]
def sheet(f,name,hdr):
    ws=openpyxl.load_workbook(os.path.join(pk,f),read_only=True)[name];it=ws.iter_rows(values_only=True)
    for _ in range(hdr-1):next(it)
    h=list(next(it));return [dict(zip(h,r)) for r in it]
inr=lambda n:n is not None and a<=int(n)<=b
merged=collections.defaultdict(dict)
for r in sheet(F4,'الحقول المدمجة ومصادرها',3):
    if inr(r['رقم المنتج']):merged[int(r['رقم المنتج'])][r['الحقل']]=r['القيمة النهائية']
status={int(r['رقم المنتج']):r for r in sheet(F4,'حالة كل منتج',3) if inr(r['رقم المنتج'])}
cont={int(r['صف Excel'])-1:r for r in sheet(F1,'المحتوى وSEO',3)}
unres=collections.defaultdict(list);saf=collections.defaultdict(list);img={};wt={}
for r in sheet(F4,'عناصر المراجعة',3):
    if inr(r['رقم المنتج']):unres[int(r['رقم المنتج'])].append(f"{r['الحقل أو المطلوب']}: {r['سبب عدم الحسم']}")
for sh in('السلامة دون تعميم','القيود التنظيمية'):
    for r in sheet(F4,sh,3):
        if inr(r['رقم المنتج']):saf[int(r['رقم المنتج'])].append({k:str(v) for k,v in r.items() if v not in(None,'') and k not in('صف Excel','معرّف المخزون','رقم المنتج','باركود المصدر')})
for r in sheet(F4,'ربط الصور',3):
    if inr(r['رقم المنتج']):img[int(r['رقم المنتج'])]={'class':r['الفئة'],'main':r['الملف الرئيسي في الأرشيف'],'extra':r['ملفات إضافية']}
for r in sheet(F4,'الأوزان التشغيلية',3):
    if inr(r['رقم المنتج']):wt[int(r['رقم المنتج'])]=(r['وزن مقترح'],r['درجة التأكد'])
KEEP=('العنوان العربي للمراجعة','العلامة','التصنيف الرئيسي أو الداخلي','التصنيف الفرعي','المقاس أو الحجم','الدرجة أو التركيز','الشركة المصنعة','بلد المنشأ','GTIN: فحص رمز الجرد','المكونات','المواصفات','طريقة الاستخدام','التحذيرات','درجة التحقق من الهوية','سلة | النص الحالي للمراجعة','Merchant | النص الحالي للمراجعة','وصف مختصر (اقتراح من النص الحالي)')
out=[]
for n in range(a,b+1):
    if n not in status:continue
    c=cont[n];st=status[n]
    out.append({'n':n,'inventory_name':st['اسم الجرد'],'inventory_barcode':st['باركود المصدر'],
     'package_fields':{k:str(v) for k,v in c.items() if v not in(None,'','غير متوفر') and k in KEEP},
     'merged_final_fields':{k:str(v) for k,v in merged.get(n,{}).items()},
     'status':{k:str(st[k]) for k in('حالة الأساس','حالة الوصف','قيد فرز فني سابق','حجز قائم','تعارض قائم','GTIN متحقق مرجعياً') if st.get(k) not in(None,'')},
     'unresolved_items':unres.get(n,[])[:8],'safety_regulatory':saf.get(n,[])[:3],'image':img.get(n),'weight_g_estimate':wt.get(n)})
os.makedirs(os.path.join(work,'in'),exist_ok=True);os.makedirs(os.path.join(work,'out'),exist_ok=True)
for i in range(0,len(out),20):
    json.dump(out[i:i+20],open(os.path.join(work,'in',f'in_{i//20+1:02d}.json'),'w'),ensure_ascii=False)
print(len(out),'products in',(len(out)+19)//20,'chunks')

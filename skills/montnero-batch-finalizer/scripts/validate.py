#!/usr/bin/env python3
"""فحص آلي لمخرجات الكتابة. الاستخدام: python3 -I validate.py <مجلد_العمل>
يطبع المشكلات الحقيقية فقط ويكتب issues.json. بعد الفحص يصلح الكاتب ما ظهر ثم يعيد الفحص."""
import json,re,glob,os,sys,collections
W=sys.argv[1]
BAN=['أصلي','أصلية','الأصلي','الأصلية','مضمون','ضمان','حصري','حصرية','نيش','مستوحى','بديل','تقليد','طبق الأصل','الأفضل','الأقوى','سحري','معجزة','يعالج','علاج','شفاء','يمنع التساقط','يوقف التساقط','نهائيًا','نهائيا','تدوم','يثبت','ثبات','طوال اليوم','لساعات','نتائج مضمونة','آمن تمامًا','توصية','اشتري','اطلب','توصيل','خصم','المتساقط','تساقط','طبيب','طبي','مثبت سريريا','مثبت سريريًا']
FEM=r'(?<![ء-ي])(مرّري|مرري|ضعي|دلكي|اشطفي|استخدمي|طبّقي|اتركي)(?![ء-ي])'
L=lambda p:(re.escape(p),)
issues=collections.defaultdict(list);allp=[]
for fo in sorted(glob.glob(os.path.join(W,'out','out_*.json'))):
    fi=fo.replace('/out/out_','/in/in_');o=json.load(open(fo));inp={x['n']:x for x in json.load(open(fi))}
    if [x['n'] for x in o]!=[x['n'] for x in inp.values()]:issues[fo].append('ترتيب/عدد المنتجات لا يطابق المدخل')
    for x in o:
        n=x['n'];src=json.dumps(inp[n],ensure_ascii=False)
        for f in('name_ar','description_html','short_desc','seo_title','meta_description','merchant_title','merchant_description','image_alt'):
            plain=re.sub('<[^>]+>',' ',x.get(f) or '')
            for b in BAN:
                if re.search(r'(?<![ء-ي])'+re.escape(b)+r'(?![ء-ي])',plain):issues[n].append(f'محظور «{b}» في {f}')
            if f!='description_html' or True:
                for num in re.findall(r'\d+(?:[.,]\d+)?',plain):
                    if num not in src and num!='1':issues[n].append(f'رقم {num} غير موجود في المدخل ({f})')
        if len(x['seo_title'])>60 or not x['seo_title'].endswith('| Montnero'):issues[n].append('seo_title الطول/الخاتمة')
        if not 80<=len(x['meta_description'])<=155:issues[n].append(f"meta الطول {len(x['meta_description'])}")
        if len(x['short_desc'])>140:issues[n].append('short_desc طويل')
        if len(x['merchant_title'])>150:issues[n].append('merchant_title طويل')
        if not 100<=len(x['merchant_description'])<=900:issues[n].append(f"merchant_description الطول {len(x['merchant_description'])}")
        if re.search(r'<(?!/?(p|ul|li)\b)[^>]+>',x['description_html']):issues[n].append('وسم HTML غير مسموح')
        if re.search(FEM,re.sub('<[^>]+>',' ',x['description_html'])+x['merchant_description']):issues[n].append('صيغة مؤنثة')
        allp.append(x)
op=collections.Counter(re.sub('<[^>]+>','',x['description_html'])[:30] for x in allp)
dups=[k for k,v in op.items() if v>2]
json.dump({str(k):v for k,v in issues.items()},open(os.path.join(W,'issues.json'),'w'),ensure_ascii=False,indent=1)
print('منتجات:',len(allp),'| فيها مشكلات:',len(issues),'| افتتاحيات مكررة أكثر من مرتين:',len(dups))
for k,v in list(issues.items())[:40]:print(k,v[:4])

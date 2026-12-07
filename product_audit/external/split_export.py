#!/usr/bin/env python3
"""يقسّم تصدير سلة الكبير إلى ملفات xlsx صغيرة بالأعمدة اللازمة للمراجعة فقط.
الاستخدام: python3 split_export.py salla_export.xlsx out_dir [عدد_الصفوف=40]
كل ملف يحوي: row (رقم الصف الأصلي) + SKU + الباركود + الاسم + التصنيف + الماركة + الوزن + الوصف + عنوان/وصف SEO + العنوان الفرعي.
المصدر لا يُعدَّل. المطلوب: pip install openpyxl"""
import sys,os,csv
import openpyxl
KEYS=[('name',lambda c:('أسم' in c or 'اسم' in c) and 'منتج' in c or c in('اسم','الاسم','name')),
('desc',lambda c:c in('الوصف','وصف المنتج','الوصف الكامل')),
('seo_t',lambda c:'عنوان صفحة' in c),('seo_d',lambda c:'وصف صفحة' in c),
('sub',lambda c:'العنوان الفرعي' in c or 'ترويج' in c),
('sku',lambda c:c.upper().startswith('SKU')),('barcode',lambda c:'باركود' in c or c.lower()=='gtin'),
('cat',lambda c:'تصنيف' in c),('brand',lambda c:'علامة' in c or 'ماركة' in c),('weight',lambda c:c.strip()=='الوزن')]
LABEL={'name':'الاسم','desc':'الوصف','seo_t':'عنوان SEO','seo_d':'وصف SEO','sub':'العنوان الفرعي','sku':'SKU','barcode':'الباركود','cat':'التصنيف','brand':'الماركة','weight':'الوزن'}
def main():
    src,out=sys.argv[1],sys.argv[2];n=int(sys.argv[3]) if len(sys.argv)>3 else 40
    os.makedirs(out,exist_ok=True)
    ws=openpyxl.load_workbook(src,read_only=True).worksheets[0]
    rows=list(ws.iter_rows(values_only=True))
    h=0
    for i in range(min(4,len(rows))):
        if any(c and ('أسم' in str(c) or 'اسم' in str(c)) for c in rows[i]):h=i;break
    hdr=[str(c or '').strip() for c in rows[h]];idx={}
    for k,f in KEYS:
        for i,c in enumerate(hdr):
            if k not in idx and c and f(c):idx[k]=i
    print('الأعمدة المكتشفة:',{LABEL[k]:hdr[i] for k,i in idx.items()})
    if 'name' not in idx: sys.exit('لم أجد عمود اسم المنتج')
    order=[k for k in ('sku','barcode','name','cat','brand','weight','desc','seo_t','seo_d','sub') if k in idx]
    data=[(r+1,rows[r]) for r in range(h+1,len(rows)) if rows[r][idx['name']]]
    print('عدد المنتجات:',len(data))
    index=[];k=0
    for s in range(0,len(data),n):
        k+=1;wb=openpyxl.Workbook();w=wb.active
        w.append(['row']+[LABEL[o] for o in order])
        for rn,r in data[s:s+n]: w.append([rn]+[r[idx[o]] for o in order])
        fn=f'chunk_{k:03d}_rows_{data[s][0]}-{data[min(s+n,len(data))-1][0]}.xlsx';wb.save(os.path.join(out,fn));index.append(fn)
    open(os.path.join(out,'index.txt'),'w',encoding='utf-8').write('\n'.join(index))
    print(k,'ملفاً في',out)
if __name__=='__main__':main()

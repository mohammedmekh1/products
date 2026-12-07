#!/usr/bin/env python3
"""يدمج تعديلات النموذج في نسخة من ملف المصدر، ويعدّل أعمدة النص المسموحة فقط.
الاستخدام: python3 apply_changes.py salla_export.xlsx changes.csv [out.xlsx]
changes.csv (UTF-8) بالأعمدة: row,SKU,column,new_text  — column من: الاسم، الوصف، العنوان الفرعي، عنوان SEO، وصف SEO.
يتحقق من تطابق SKU مع الصف الأصلي، ويرفض أي عمود غير مسموح، ويطبع تقريراً. ملف المصدر لا يُعدَّل."""
import sys,csv,openpyxl
csv.field_size_limit(10**8)
MAP={'الاسم':lambda c:('أسم' in c or 'اسم' in c) and 'منتج' in c,'الوصف':lambda c:c in('الوصف','وصف المنتج','الوصف الكامل'),
'العنوان الفرعي':lambda c:'العنوان الفرعي' in c or 'ترويج' in c,'عنوان SEO':lambda c:'عنوان صفحة' in c,'وصف SEO':lambda c:'وصف صفحة' in c}
def main():
    src,chg=sys.argv[1],sys.argv[2];out=sys.argv[3] if len(sys.argv)>3 else src.replace('.xlsx','_updated.xlsx')
    wb=openpyxl.load_workbook(src);ws=wb.worksheets[0]
    h=1
    for r in range(1,5):
        if any(c.value and ('أسم' in str(c.value) or 'اسم' in str(c.value)) for c in ws[r]):h=r;break
    hdr=[str(c.value or '').strip() for c in ws[h]];col={}
    for name,f in MAP.items():
        for i,c in enumerate(hdr):
            if name not in col and c and f(c):col[name]=i+1
    skuc=next((i+1 for i,c in enumerate(hdr) if c.upper().startswith('SKU')),None)
    noc=next((i+1 for i,c in enumerate(hdr) if c in('No.','No','row')),None)
    nomap={str(ws.cell(r,noc).value).strip():r for r in range(h+1,ws.max_row+1) if noc and ws.cell(r,noc).value is not None}
    ok=bad=0;errs=[]
    with open(chg,encoding='utf-8-sig',newline='') as f:
        for rec in csv.DictReader(f):
            try: row=int(str(rec['row']).strip());cn=rec['column'].strip();txt=rec['new_text']
            except Exception: errs.append(('سطر غير مفهوم',rec));bad+=1;continue
            if str(rec['row']).strip() in nomap: row=nomap[str(rec['row']).strip()]
            if cn not in col: errs.append(('عمود غير مسموح: '+cn,row));bad+=1;continue
            if skuc and str(ws.cell(row,skuc).value or '').strip()!=str(rec.get('SKU','')).strip():
                errs.append(('SKU لا يطابق الصف',row));bad+=1;continue
            if not txt.strip(): errs.append(('نص جديد فارغ',row));bad+=1;continue
            ws.cell(row,col[cn]).value=txt;ok+=1
    wb.save(out)
    print(f'طُبّق {ok} تعديلاً، رُفض {bad}. الناتج: {out}')
    for e in errs[:30]:print('  رُفض:',e)
if __name__=='__main__':main()

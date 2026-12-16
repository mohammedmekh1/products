#!/usr/bin/env python3
"""تنظيف سياسات Google Merchant لتصدير سلة — محلي ومجاني (بلا نموذج لغوي ولا إنترنت).
الاستخدام:  python3 policy_clean.py salla_export.xlsx [out_dir]
يُنتج في out_dir:
  cleaned.xlsx          نفس أعمدة التصدير مع حذف/تعديل الجمل المخالفة (للاستيراد في سلة)
  policy_changes.csv    كل تعديل: الصف، الحقل، النص المحذوف، القاعدة
  policy_flags.csv      منتجات تحتاج قراراً (إخفاء/استبعاد/إعادة صياغة)
  summary.txt           الأعداد
لا يعدّل الأسعار أو الصور أو الحالة. يحافظ على وسوم HTML ويحذف الجملة المخالفة فقط."""
import sys,re,csv,os,html
from collections import Counter
import openpyxl
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import desc_claims as dc
STRONG={'يعالج','يشفي','شفاء','يضمن','مضمون','نهائياً','نهائيا','أفضل','سحري','تبييض','تفتيح البشرة','تنحيف','حرق الدهون','ينمّي الشعر','ينمي الشعر','يوقف تساقط','يزيل التجاعيد','سريرياً','سريريا','FDA','تعالج','تشفي','تقضي على','يقضي على','مجرب','مجربة','مثبت سريرياً','آمن للحمل'}
# تخلص من/دكتور/أفضل قد تكون حميدة (اسم ماركة مثل «دكتور ألثيا»): نتحقق بـ dc.hits فقط، ونستثني الأسماء في العناوين
EXTRA=[
 (r'عضوي\s*100\s*%|100\s*%\s*عضوي','ادعاء عضوي 100%'),
 (r'بحسب\s+أمازون|حسب\s+أمازون|وفق\s+أمازون','مصدر غير مناسب (أمازون)'),
 (r'أصلي\s*100\s*%|100\s*%\s*أصلي|أصلي\s+مضمون|ضمان\s+الأصالة','ادعاء أصالة'),
 (r'شحن\s+مجاني|توصيل\s+مجاني','ترويج شحن'),
 (r'خصم\s*\d+\s*%|تخفيضات?\b|عرض\s+(خاص|محدود)|أفضل\s+سعر|أرخص\s+(سعر|الأسعار)','ترويج سعر'),
 (r'اطلب(ه|ها|ي|وا)?\s+(الآن|اليوم)|اشتر(ه|ها|ي)\s+الآن|لا\s+تفوت','دعوة شراء'),
 (r'واتس\s*(اب)?|whatsapp|(?<!\d)(\+?966\s?5\d{8}|05\d{8})(?!\d)|https?://|www\.|[\w.]+@[\w.]+\.\w+','وسيلة اتصال/رابط داخل النص'),
 (r'الباركود\s*\d{8,14}|كما\s+ورد\s+من\s+المورد|اسم\s+المورد|قواعد\s+بيانات\s+الباركود|AdamOnline|يطابق\s+الباركود|باركود\s+مختلف','ملاحظة داخلية (باركود/مورد/مصدر) لا تظهر للعميل'),
 (r'(لعلاج|علاج|يعالج|تعالج|يشفي)\s+(ال)?(إكزيما|اكزيما|حب\s+الشباب|الصدفية|الفطريات|الصلع|التصبغات|البهاق|الالتهاب|الأمراض|الندبات|السرطان|السكري)','ادعاء علاج حالة طبية'),
 (r'الأكثر\s+مبيع[اًا]|الأفضل\s+مبيع[اًا]|رقم\s*1\s+في|الأول\s+عالمياً|الأقوى|الأفضل\s+على\s+الإطلاق|حصري(ة|اً)?\b','تفضيل/تفرد غير مثبت'),
 (r'موصى\s+به\s+من\s+(الأطباء|أطباء)|يوصي\s+به\s+الأطباء|معتمد\s+من\s+(الأطباء|منظمة)|تحت\s+إشراف\s+طبي','ادعاء طبي'),
 (r'يعالج|تعالج(?!ين)|يشفي|يضمن\s+(لك|نتائج)|نتائج\s+مضمونة|مضمون\s+النتائج','ادعاء علاجي/ضمان'),
]
EXTRA=[(re.compile(p,re.I),r) for p,r in EXTRA]
BENIGN_SENT=re.compile(r'الطبيب|طبيب|لا\s+(يعالج|تعالج|يغني|يُغني|يضمن)|ليس\s+علاج|لا\s+يُعد|لا\s+يعد|لا\s+تتوقع|استشر|راجع\s+(الطبيب|مختص)|تعالجين\s+مشكلة|بحسب\s+الماركة|حسب\s+تعليمات')
FLAG_NAME=[
 (r'مكمل|كبسول|أقراص|حبوب\s+(غذائ|فيتامين)|حقن|بوتوكس|فيلر|ببتيد\s+قابل|دواء|علاج\s+طبي|مضاد\s+حيوي|هرمون(?!ي?ة?\s*عطر)','مكمل/دواء/مادة صحية → استبعاد من ميرشنت'),
 (r'تفتيح|تبييض|مبيض|تنحيف|تخسيس|حرق\s+الدهون|ينمي\s+الشعر|منبت','منتج بادعاء تجميلي حساس → مراجعة'),
 (r'مستوحى|بديل\s+(عطر|ريحة|رائحة)|تقليد|مقلد|نسخة\s+من|يشبه\s+عطر|مطابق\s+لعطر|فرمون|فيرمون','عطر مستوحى/تقليد/فرمونات → إخفاء أو إعادة تسمية'),
]
FLAG_NAME=[(re.compile(p),r) for p,r in FLAG_NAME]
H=lambda h:re.sub(r'<[^>]+>','',h or '')
def risky(sent,field='desc'):
    if BENIGN_SENT.search(sent): return None
    for p,r in EXTRA:
        if field in('seo_d','seo_t','sub') and r in('دعوة شراء','ترويج سعر'): continue
        if p.search(sent): return r
    for w,_s in dc.hits(sent):
        if w in STRONG: return 'ادعاء: '+w
    return None
def clean_text(text,field='desc'):
    out=[];ch=[]
    for s in dc.sents(text):
        r=risky(s,field)
        if r: ch.append((s,r))
        else: out.append(s)
    return ' '.join(out),ch
BLK=re.compile(r'(<(p|li)>)(.*?)(</\2>)',re.S)
def clean_html(h):
    ch=[]
    def sub(m):
        inner=m.group(3);txt=html.unescape(H(inner)).strip()
        if not txt: return m.group(0)
        new,c=clean_text(txt)
        if not c: return m.group(0)
        ch.extend(c)
        return '' if not new else m.group(1)+html.escape(new,quote=False)+m.group(4)
    h2=BLK.sub(sub,h or '')
    h2=re.sub(r'<ul>\s*</ul>','',h2)
    h2=re.sub(r'<p>[^<]*:</p>(?=<p>[^<]*:</p>|\s*$)','',h2)  # عنوان قسم بلا محتوى
    return h2,ch
def find_cols(hdr):
    m={}
    for i,c in enumerate(hdr):
        c=str(c or '').strip()
        if 'عنوان صفحة' in c or 'SEO' in c and 'عنوان' in c: m['seo_t']=i
        elif 'وصف صفحة' in c or 'SEO' in c and 'وصف' in c: m['seo_d']=i
        elif c in('الوصف','وصف المنتج','الوصف الكامل'): m['desc']=i
        elif 'أسم' in c or 'اسم' in c and 'منتج' in c or c in('اسم','الاسم','name'): m.setdefault('name',i)
        elif 'ترويج' in c or 'العنوان الفرعي' in c: m['sub']=i
        elif 'باركود' in c.lower() or 'gtin' in c.lower(): m['bc']=i
        elif c.startswith('SKU') or c=='sku': m['sku']=i
    return m
def main():
    src=sys.argv[1];out=sys.argv[2] if len(sys.argv)>2 else 'policy_out';os.makedirs(out,exist_ok=True)
    wb=openpyxl.load_workbook(src);ws=wb.worksheets[0]
    # بعض تصديرات سلة لها صف عنوان أول قبل الترويسة
    hdr_row=1
    for r in range(1,4):
        if find_cols([c.value for c in ws[r]]).get('name') is not None: hdr_row=r;break
    cols=find_cols([c.value for c in ws[hdr_row]])
    print('الأعمدة المكتشفة:',{k:ws.cell(hdr_row,v+1).value for k,v in cols.items()})
    chg=[];flg=[];cnt=Counter()
    for r in range(hdr_row+1,ws.max_row+1):
        row={k:ws.cell(r,i+1) for k,i in cols.items()}
        name=str(row['name'].value or '') if 'name' in row else ''
        if not name.strip(): continue
        cnt['rows']+=1;changed=False
        # عنوان: لا نحذف جملاً؛ نزيل كلمات الترويج الصريحة فقط ونعلّم الباقي
        if 'name' in row:
            for p,rule in EXTRA[3:6]:
                m=p.search(name)
                if m and rule in('ترويج شحن','ترويج سعر','دعوة شراء'):
                    new=re.sub(r'\s{2,}',' ',p.sub('',name)).strip(' -–|،')
                    chg.append((r,'name',name,rule));row['name'].value=new;name=new;changed=True
        for k in ('desc','seo_d','seo_t','sub'):
            if k not in row or not row[k].value: continue
            v=str(row[k].value)
            if k=='desc' and '<' in v: new,c=clean_html(v)
            else: new,c=clean_text(v,k)
            if c and k in('seo_t',):
                for s_,rule in c: flg.append((r,name[:60],'عنوان SEO فيه ادعاء → أعد صياغته: '+rule,s_[:80]))
                continue
            if c:
                for s,rule in c: chg.append((r,k,s[:200],rule));cnt['sentences_removed']+=1
                row[k].value=new;changed=True
                if k!='desc' and len(new)<20: flg.append((r,name[:60],'SEO فارغ بعد التنظيف → أعد كتابته','—'))
        if k and 'desc' in row and row['desc'].value:
            L=len(str(row['desc'].value))
            if L<1800: flg.append((r,name[:60],f'وصف أقصر من 1800 بعد التنظيف ({L}) → أعد صياغته من مصدر','—'));cnt['short_after']+=1
        for p,rule in FLAG_NAME:
            t=name+' '+H(str(row['desc'].value or '')) if 'desc' in row else name
            if p.search(name) or (p is FLAG_NAME[0][0] and p.search(t)) and False:
                flg.append((r,name[:60],rule,p.search(name).group()))
        if 'bc' in row and str(row['bc'].value or '').strip().startswith('2781'): flg.append((r,name[:60],'باركود داخلي 2781 → GTIN غير صالح','2781'))
        if changed: cnt['rows_changed']+=1
    wb.save(os.path.join(out,'cleaned.xlsx'))
    w=csv.writer(open(os.path.join(out,'policy_changes.csv'),'w',newline='',encoding='utf-8-sig'));w.writerow(['row','field','removed','rule']);w.writerows(chg)
    w=csv.writer(open(os.path.join(out,'policy_flags.csv'),'w',newline='',encoding='utf-8-sig'));w.writerow(['row','name','needs_decision','match']);w.writerows(flg)
    rc=Counter(x[3] for x in chg)
    s=f"صفوف: {cnt['rows']} | صفوف عُدّلت: {cnt['rows_changed']} | جمل محذوفة: {cnt['sentences_removed']} | أوصاف قصيرة بعد التنظيف: {cnt['short_after']} | تحتاج قراراً: {len(flg)}\n"+'\n'.join(f'{k}: {v}' for k,v in rc.most_common())
    open(os.path.join(out,'summary.txt'),'w',encoding='utf-8').write(s);print(s)
if __name__=='__main__':main()

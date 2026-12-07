# -*- coding: utf-8 -*-
"""تنظيف أوصاف العطور وفق سياسة ميرشنت: يحذف الادعاءات غير المثبتة (أصالة/نيش/حصري/تقليد/أرقام ثبات/أفضلية)
ويحافظ على باقي النص وHTML. الاستخدام: import sanitize(html)->(new_html, removed_list)"""
import re
AR='ء-ي'
A='ء-ي'
DROP=re.compile(r'((?<![A])(?:و|ل|ب|ك)?(?:ال)?نيش(?![A])|(?<![A])(?:أصلي|اصلي|أصلية|اصلية)|مضمون|حصري|حصرية|(?<![A])تقليد|(?<![A])نسخة(?!\s+محدودة)|(?<![A])بديل|معتمد|(?<![A])(?:ال)?أفضل|(?<![A])افضل|رقم\s*1|\d+\s*(?:إلى|الى|-|–)\s*\d+\s*ساعة|\d+\s*ساعات|ساعات\s+طويلة|استثنائي|لا\s+يضاهى|لا\s+مثيل)'.replace('[A]','['+A+']'))
SUBS=[(r'عطور\s+النيش(?:\s+الفاخرة)?','العطور'),(r'عطور\s+نيش(?:\s+الفاخرة)?','عطور'),(r'للحصول على أفضل ثبات وفوحان','للحصول على انتشار متوازن'),(r'(?:وثباتا?|و?ثباتاً)\s+(?:يدوم|يدومان)\s+(?:ل)?ساعات(?:\s+طويلة)?','وثباتا'),(r'\s+(?:ل)?ساعات\s+طويلة',''),(r'\s*(?:بشكل\s+)?استثنائي(?:ا|ة|اً)?',''),(r'\s*رائدة\s*',' '),(r'العطور الفاخرة','العطور'),(r'مستوحى من','يعكس'),(r'مستوحاة من','تعكس')]
HEAD=re.compile(r'^<p(?:\s[^>]*)?>(?:<strong>)?[^<]{1,60}[:؟?]\s*(?:</strong>)?</p>$')
def txt(s):return re.sub(r'<[^>]+>','',s).strip()
def clean_sentences(inner,removed):
    parts=re.split(r'(?<=[.!؟])\s+',inner);keep=[]
    for s in parts:
        if DROP.search(txt(s)):removed.append(txt(s));continue
        keep.append(s)
    return ' '.join(keep)
def sanitize(html):
    skip=[False];removed=[];blocks=[m.group(0) for m in re.finditer(r'<(p|ul|ol|h\d|div|table|blockquote)(?:\s[^>]*)?>.*?</\1>|<[^>]+>|[^<]+',html or '',flags=re.S)];out=[]
    for b in blocks:
        for a,c in SUBS:b=re.sub(a,c,b)
        if re.match(r'<ul[\s>]',b):
            lis=re.findall(r'<li>.*?</li>',b,flags=re.S);k=[]
            for li in lis:
                if DROP.search(txt(li)):removed.append(txt(li))
                else:k.append(li)
            if k:out.append('<ul>'+''.join(k)+'</ul>')
        elif re.match(r'<p[\s>]',b):
            t=txt(b)
            if not t:continue
            if HEAD.match(b):
                if DROP.search(t):
                    removed.append('[سؤال] '+t)
                    if t.endswith(('؟','?')):skip[0]=True
                    continue
                out.append(b);continue
            if skip[0]:
                skip[0]=False;removed.append('[جواب] '+t);continue
            m=re.match(r'(<p(?:\s[^>]*)?>)(.*)</p>$',b,flags=re.S)
            n=clean_sentences(m.group(2),removed) if m else b
            if txt(n):out.append(m.group(1)+n+'</p>')
        elif re.match(r'<h\d',b):
            if DROP.search(txt(b)):removed.append('[عنوان] '+txt(b))
            else:out.append(b)
        else:out.append(b)
    # حذف أزواج سؤال/جواب: السؤال المتبقي بلا جواب، وعناوين بلا محتوى
    res=[]
    for i,b in enumerate(out):
        if HEAD.match(b):
            nxt=out[i+1] if i+1<len(out) else ''
            sec=not txt(b).endswith(('؟','?'))
            faq=bool(re.search(r'(?:ال)?[أا]سئلة',txt(b)))
            empty=(not nxt) or (HEAD.match(nxt) and (not sec or not txt(nxt).endswith(('؟','?')) or not faq))
            if empty:removed.append('[عنوان بلا محتوى] '+txt(b));continue
        res.append(b)
    h=re.sub(r'<p(?:\s[^>]*)?>\s*</p>','',''.join(res));h2=re.sub(r'^(<p(?:\s[^>]*)?>)\s*:\s*',r'\1',h)
    if h2!=h:removed.append('[بادئة ":" في أول الوصف]')
    h2=re.sub(r'<p(?:\s[^>]*)?>\s*</p>','',h2)
    return h2,removed

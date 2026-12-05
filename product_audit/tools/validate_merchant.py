"""Validate the cumulative Merchant feed against Google Merchant Center basics. usage: python3 product_audit/tools/validate_merchant.py [csv]
Writes product_audit/merchant/MERCHANT_VALIDATION.csv (one row per problem) and prints a summary. A clean result is NOT approval by Google."""
import csv,sys,re,collections
f=sys.argv[1] if len(sys.argv)>1 else 'product_audit/merchant/MERCHANT_FEED_ALL.csv'
rows=list(csv.DictReader(open(f,encoding='utf-8-sig')))
def gtin_ok(s):
    s=re.sub(r'\D','',s or '')
    if len(s) not in (8,12,13,14): return False
    d=[int(c) for c in s]; c=d.pop(); t=sum(x*(3 if i%2==0 else 1) for i,x in enumerate(reversed(d))); return (10-t%10)%10==c
BAD=re.compile(r'أفضل|أقوى|حصري|خصم|ضمان|شحن مجاني|يعالج|يشفي|توصيل|اطلب|اشتر')
probs=[];ids=collections.Counter(r['id'] for r in rows);titles=collections.Counter(r['title'] for r in rows)
for r in rows:
    def p(code,msg): probs.append((r['n'],r['id'],code,msg))
    if not r['title'] or len(r['title'])>150: p('title','العنوان فارغ أو أطول من 150')
    if titles[r['title']]>1: p('title-dup','عنوان مكرر')
    if not 500<=len(r['description'])<=1000: p('description',f"طول الوصف {len(r['description'])} خارج 500-1000")
    if re.search(r'<|https?://|@',r['description']) or BAD.search(r['description']): p('description-policy','وصف فيه HTML/رابط/عبارة ترويجية أو شحن')
    if not r['link'].startswith('https://'): p('link','رابط المنتج ناقص (شغّل صفحة المزامنة ثم املأ من نتائجها)')
    if not r['image_link'].startswith('https://'): p('image','لا صورة رئيسية')
    if not re.fullmatch(r'\d+(\.\d+)? SAR',r['price'] or ''): p('price','صيغة السعر')
    if r['availability'] not in ('in_stock','out_of_stock','preorder','backorder'): p('availability','قيمة التوفر')
    if r['condition']!='new': p('condition','الحالة')
    if not r['brand']: p('brand','الماركة فارغة (إلزامية)')
    if r['gtin'] and not gtin_ok(r['gtin']): p('gtin','GTIN غير صالح')
    if not r['gtin'] and r['identifier_exists']!='no': p('identifier_exists','بلا GTIN يلزم identifier_exists=no')
    if not r['google_product_category']: p('google_product_category','تصنيف جوجل فارغ')
    if ids[r['id']]>1: p('id-dup','معرّف مكرر')
with open('product_audit/merchant/MERCHANT_VALIDATION.csv','w',newline='',encoding='utf-8-sig') as o:
    w=csv.writer(o);w.writerow(['n','id','code','message']);w.writerows(probs)
c=collections.Counter(c for _,_,c,_ in probs)
print(len(rows),'rows;',len({n for n,_,_,_ in probs}),'rows with problems;',dict(c))

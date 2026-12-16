"""Build a Salla sync page from an Instinct package (products.json).
usage: python3 product_audit/tools/make_sync_page_pkg.py <products.json> <BATCH> [images_base_url]
Only upload_ready items. Price/qty/name/description/SEO/gtin from the package; barcode+skus from master_index.
Images: file names in the package are turned into <images_base_url><file> (https only), max 5; added even when the product
already has an image (package images are extra; the product's own image stays main)."""
import json,sys,csv,re
def faq_acc(h):
    m=re.search(r'(<p><strong>(?:ال)?أسئلة (?:ال)?شائعة</strong></p>)<ul>(.*?)</ul>',h,re.S)
    box='border:1px solid #e3e3e3;border-radius:14px;padding:12px 16px;margin:8px 0;background:#fff'
    if not m:
        m2=re.search(r'(<p><strong>أسئلة شائعة</strong></p>)((?:<p><strong>[^<]+</strong></p><p>[^<]*</p>)+)\s*$',h,re.S)
        if not m2:
            m3=re.search(r'(<p><strong>(?:ال)?أسئلة (?:ال)?شائعة</strong></p>)((?:<p><strong>س:\s*[^<]+</strong><br>[^<]*</p>)+)\s*$',h,re.S)
            if not m3: return h
            it=re.findall(r'<p><strong>س:\s*([^<]+)</strong><br>([^<]*)</p>',m3.group(2))
            out=''.join('<details style="%s"><summary style="cursor:pointer;font-weight:600">%s</summary><p style="margin:8px 0 0">%s</p></details>'%(box,q,a) for q,a in it)
            return h[:m3.start()]+m3.group(1)+out
        it=re.findall(r'<p><strong>([^<]+)</strong></p><p>([^<]*)</p>',m2.group(2))
        out=''.join('<details style="%s"><summary style="cursor:pointer;font-weight:600">%s</summary><p style="margin:8px 0 0">%s</p></details>'%(box,q,a) for q,a in it)
        return h[:m2.start()]+m2.group(1)+out
    items=re.findall(r'<li>\s*س:\s*(.*?)\s*ج:\s*(.*?)</li>',m.group(2),re.S)
    if not items: return h
    box='border:1px solid #e3e3e3;border-radius:14px;padding:12px 16px;margin:8px 0;background:#fff'
    out=''.join('<details style="%s"><summary style="cursor:pointer;font-weight:600">%s</summary><p style="margin:8px 0 0">%s</p></details>'%(box,q,a) for q,a in items)
    return h[:m.start()]+m.group(1)+out+h[m.end():]

pk,batch=sys.argv[1],sys.argv[2]; base=sys.argv[3] if len(sys.argv)>3 else ''
idx={int(r['n']):r for r in csv.DictReader(open('product_audit/data/master_index.csv',encoding='utf-8-sig'))}
items=[]
for x in json.load(open(pk,encoding='utf-8')):
    if not x.get('upload_ready'): continue
    r=idx.get(x['n']) or {'range':'new','barcode':str(x['barcode']).lstrip('0'),'sku':''}
    imgs=[base+f for f in x.get('images',[])][:5] if base.startswith('https://') else []
    items.append(dict(old=(r.get('range')=='old'),images=imgs,alt=x.get('image_alt',''),qty=int(x['quantity']),n=x['n'],
        barcode=r['barcode'],gtin=x.get('gtin') or '',price=int(float(x['price_sar'])),name=x['name_ar'],
        brand=(x.get('brand_en') or x.get('brand_ar','')),brandAr=x.get('brand_ar',''),description=faq_acc(x['description_html']),
        mt=x['seo_title'],md=x['meta_description'],skus=['MNT-'+r['barcode'],'MNT-R%d'%x['n'],r['sku']]))
import os
if os.environ.get('URLONLY'):
    keep={int(v) for v in os.environ['URLONLY'].split(',')}
    items=[i for i in items if i['n'] in keep]
    for i in items:
        sl=re.sub(r'[^\u0600-\u06FFA-Za-z0-9]+','-',i['name']).strip('-')[:70].strip('-')
        i['urlOnly']=True; i['images']=[]; i['slug']=sl+'-mnt-'+i['barcode'].lstrip('0')
items.sort(key=lambda i:i['n'])
data=json.dumps(items,ensure_ascii=False).replace('<','\\u003c')
html=open('product_audit/tools/sync_template.html',encoding='utf8').read().replace('__BATCH__',batch).replace('__DATA__',data)
html=html.replace('&&!res.hasImage){','){',1)
open('product_audit/pages/sync_%s.html'%batch,'w',encoding='utf8').write(html)
print(len(items),'items',len(html)//1024,'KB; old=',sum(i['old'] for i in items),'images on',sum(1 for i in items if i['images']))

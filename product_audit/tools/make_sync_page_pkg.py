"""Build a Salla sync page from an Instinct package (products.json).
usage: python3 product_audit/tools/make_sync_page_pkg.py <products.json> <BATCH> [images_base_url]
Only upload_ready items. Price/qty/name/description/SEO/gtin from the package; barcode+skus from master_index.
Images: file names in the package are turned into <images_base_url><file> (https only), max 5; added even when the product
already has an image (package images are extra; the product's own image stays main)."""
import json,sys,csv
pk,batch=sys.argv[1],sys.argv[2]; base=sys.argv[3] if len(sys.argv)>3 else ''
idx={int(r['n']):r for r in csv.DictReader(open('product_audit/data/master_index.csv',encoding='utf-8-sig'))}
items=[]
for x in json.load(open(pk,encoding='utf-8')):
    if not x.get('upload_ready'): continue
    r=idx[x['n']]
    imgs=[base+f for f in x.get('images',[])][:5] if base.startswith('https://') else []
    items.append(dict(old=(r.get('range')=='old'),images=imgs,alt=x.get('image_alt',''),qty=int(x['quantity']),n=x['n'],
        barcode=r['barcode'],gtin=x.get('gtin') or '',price=int(float(x['price_sar'])),name=x['name_ar'],
        brand=(x.get('brand_en') or x.get('brand_ar','')),brandAr=x.get('brand_ar',''),description=x['description_html'],
        mt=x['seo_title'],md=x['meta_description'],skus=['MNT-'+r['barcode'],'MNT-R%d'%x['n'],r['sku']]))
items.sort(key=lambda i:i['n'])
data=json.dumps(items,ensure_ascii=False).replace('<','\\u003c')
html=open('product_audit/tools/sync_template.html',encoding='utf8').read().replace('__BATCH__',batch).replace('__DATA__',data)
html=html.replace('&&!res.hasImage){','){',1)
open('product_audit/pages/sync_%s.html'%batch,'w',encoding='utf8').write(html)
print(len(items),'items',len(html)//1024,'KB; old=',sum(i['old'] for i in items),'images on',sum(1 for i in items if i['images']))

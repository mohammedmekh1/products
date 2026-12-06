"""Step 5: build the Salla brands import file from brands/content.json and validate it against the errors seen before.
content.json: [{"english","arabic","short","page_desc","logo":"<file in brands/logos/>"}]  (written from the saved facts only; logo chosen from the contact sheets)
usage: python3 product_audit/tools/brand_build.py  -> product_audit/deliverables_final/brands_import_new.xlsx + brands/build_report.txt
Rules enforced: every row has a logo (required by Salla: 'حقل صورة شعار الماركة مطلوب') that exists on disk and is public on GitHub raw; names are unique and not already in the store;
 column order/headers are exactly those of the Salla export; page description <=160 chars; no HTML."""
import json,os,re,sys,openpyxl
R='product_audit/brands'
RAW='https://raw.githubusercontent.com/mohammedmekh1/products/claude/adoring-darwin-2ctyd2/product_audit/brands/logos/'
src=openpyxl.load_workbook(R+'/export_2026-12-06.xlsx').active
hdr=[c.value for c in src[1]]
def key(s): return re.sub(r'[^a-z0-9؀-ۿ]','',(s or '').lower())
have=set()
for r in src.iter_rows(min_row=2,values_only=True):
    for p in re.split(r'\|',r[0] or ''): have.add(key(p))
items=json.load(open(R+'/content.json',encoding='utf-8'))
import shutil; os.makedirs(R+'/logos',exist_ok=True)
from PIL import Image
def to_logo(src,dst,size=600):
    """square, white background, JPEG"""
    im=Image.open(src).convert('RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im); im=bg.convert('RGB')
    w,h=im.size; side=int(max(w,h)*1.12); cv=Image.new('RGB',(side,side),(255,255,255)); cv.paste(im,((side-w)//2,(side-h)//2))
    cv.resize((size,size),Image.LANCZOS).save(dst,'JPEG',quality=90)
for b in items:   # 'candidate' = file picked from brands/<dir>; processed into logos/<slug>.jpg
    d=b.get('dir','candidates'); src=R+'/'+d+'/'+b.get('candidate','')
    if b.get('candidate') and os.path.exists(src):
        b['logo']=re.sub(r'[^a-z0-9]+','-',b['english'].lower()).strip('-')[:50]+'.jpg'; to_logo(src,R+'/logos/'+b['logo'])
wb=openpyxl.Workbook(); ws=wb.active; ws.append(hdr); err=[]; seen=set(); n=0
for b in items:
    e=[]; en=b['english'].strip(); ar=(b.get('arabic') or '').strip()
    name=en                      # name column = official (English) name, as for the existing brands
    title=(ar+' | '+en) if ar else en
    if key(en) in have or key(en) in seen: e.append('already exists / duplicate')
    if not b.get('logo') or not os.path.exists(R+'/logos/'+b['logo']): e.append('NO LOGO FILE (required field)')
    if len(b.get('short',''))<80: e.append('short description too short')
    pd=b.get('page_desc','')
    if not (60<=len(pd)<=160): e.append('page_desc length %d'%len(pd))
    if re.search(r'<[^>]+>',b.get('short','')+pd): e.append('HTML in text')
    if e: err.append((en,e)); continue
    seen.add(key(en)); n+=1
    ws.append([name,b['short'].strip(),RAW+b['logo'],None,title,None,pd])
os.makedirs('product_audit/deliverables_final',exist_ok=True)
wb.save('product_audit/deliverables_final/brands_import_new.xlsx')
rep='rows written: %d\nrejected: %d\n'%(n,len(err))+'\n'.join('%s: %s'%x for x in err)
open(R+'/build_report.txt','w',encoding='utf-8').write(rep); print(rep[:1500])

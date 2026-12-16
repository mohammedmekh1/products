"""Step 3: contact sheets of logo candidates (24 brands per sheet) so a human/Claude can pick the right logo by eye.
usage: python3 product_audit/tools/brand_sheets.py   -> product_audit/brands/sheets/sheet_NN.jpg (+ index in sheets/index.csv)"""
import os,glob,json,csv
from PIL import Image,ImageDraw
import sys
R='product_audit/brands'; HD=sys.argv[1] if len(sys.argv)>1 else R+'/hunt'; CD=sys.argv[2] if len(sys.argv)>2 else R+'/candidates'; SD=sys.argv[3] if len(sys.argv)>3 else R+'/sheets'; os.makedirs(SD,exist_ok=True)
items=[]
for f in sorted(glob.glob(HD+'/*.json')):
    d=json.load(open(f,encoding='utf-8'))
    if d.get('candidates'): items.append(d)
W=H=170; per=24
idx=csv.writer(open(SD+'/index.csv','w',newline='',encoding='utf-8-sig')); idx.writerow(['sheet','pos','english','candidate_files'])
for si in range(0,len(items),per):
    chunk=items[si:si+per]; cols=6; rows=(len(chunk)+cols-1)//cols
    sh=Image.new('RGB',(cols*(W*2+30),rows*(H+34)),(235,235,235)); dr=ImageDraw.Draw(sh)
    for k,d in enumerate(chunk):
        x=(k%cols)*(W*2+30); y=(k//cols)*(H+34)
        dr.text((x+4,y+2),'%d %s'%(k+1,d['english'][:26]),fill=(0,0,0))
        for j,c in enumerate(d['candidates'][:2]):
            try: im=Image.open(CD+'/'+c['file']).resize((W,H)); sh.paste(im,(x+j*(W+8),y+18))
            except Exception: pass
        idx.writerow([si//per+1,k+1,d['english'],';'.join(c['file'] for c in d['candidates'])])
    sh.save(SD+'/sheet_%02d.jpg'%(si//per+1),quality=82)
print(len(items),'brands with candidates ->',(len(items)+per-1)//per,'sheets')

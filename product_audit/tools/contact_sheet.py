"""Build one contact sheet (grid) from many image files so ~20 images can be checked visually with a single Read.
usage: python3 product_audit/tools/contact_sheet.py out.jpg img1.jpg img2.jpg ...   (labels = file stems)"""
import sys,os,re,json,glob
from PIL import Image,ImageDraw
out,files=sys.argv[1],sys.argv[2:]; cols=5; cell=300; rows=(len(files)+cols-1)//cols
from PIL import ImageFont
NAMES={}
if os.environ.get('SHEET_NAMES'):
    for f in glob.glob('product_audit/batches_v2/*.out.json'):
        for x in json.load(open(f)): NAMES[x['n']]=x['name']
try: FONT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13,layout_engine=ImageFont.Layout.RAQM)
except Exception: FONT=None
CAP=44 if NAMES else 22
sheet=Image.new('RGB',(cols*cell,rows*(cell+CAP)),(255,255,255)); d=ImageDraw.Draw(sheet)
for i,f in enumerate(files):
    try: im=Image.open(f).convert('RGB'); im.thumbnail((cell-8,cell-8))
    except Exception as e: im=Image.new('RGB',(cell-8,cell-8),(255,200,200))
    x,y=(i%cols)*cell,(i//cols)*(cell+CAP); sheet.paste(im,(x+4,y+4)); stem=f.split('/')[-1]
    d.text((x+6,y+cell),stem[:40],fill=(0,0,0))
    m=re.match(r'(\d+)_',stem)
    if NAMES and m and FONT and int(m.group(1)) in NAMES:
        t=NAMES[int(m.group(1))]; t=t if len(t)<=44 else t[:43]+'…'
        d.text((x+cell-6,y+cell+16),t,fill=(0,0,120),font=FONT,anchor='ra',direction='rtl',language='ar')
sheet.save(out,quality=80); print(out,len(files),'images')

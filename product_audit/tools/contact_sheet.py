"""Build one contact sheet (grid) from many image files so ~20 images can be checked visually with a single Read.
usage: python3 product_audit/tools/contact_sheet.py out.jpg img1.jpg img2.jpg ...   (labels = file stems)"""
import sys
from PIL import Image,ImageDraw
out,files=sys.argv[1],sys.argv[2:]; cols=5; cell=300; rows=(len(files)+cols-1)//cols
sheet=Image.new('RGB',(cols*cell,rows*(cell+22)),(255,255,255)); d=ImageDraw.Draw(sheet)
for i,f in enumerate(files):
    try: im=Image.open(f).convert('RGB'); im.thumbnail((cell-8,cell-8))
    except Exception as e: im=Image.new('RGB',(cell-8,cell-8),(255,200,200))
    x,y=(i%cols)*cell,(i//cols)*(cell+22); sheet.paste(im,(x+4,y+4)); d.text((x+6,y+cell),f.split('/')[-1][:40],fill=(0,0,0))
sheet.save(out,quality=80); print(out,len(files),'images')

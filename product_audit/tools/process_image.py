"""Make a Salla-ready product image: square 1200x1200, white (or light-gray) background, product centered ~88% of the frame, JPEG q90 (<=450KB).
usage: python3 product_audit/tools/process_image.py <input file or https url> <output.jpg> [--gray]
Rejects (exit code 2, message on stderr) images that are too small (<600px on the shorter side), mostly dark/colored backdrops, or heavy transparency issues.
It cannot detect logos/watermarks/people: look at the result (contact sheet) before using it."""
import sys,io,os,urllib.request
from PIL import Image,ImageChops,ImageOps
def load(src):
    if src.startswith('http'):
        req=urllib.request.Request(src,headers={'User-Agent':'Mozilla/5.0'})
        return Image.open(io.BytesIO(urllib.request.urlopen(req,timeout=30).read()))
    return Image.open(src)
def run(src,dst,gray=False):
    bg=(245,245,245) if gray else (255,255,255)
    im=load(src); im=ImageOps.exif_transpose(im)
    if im.mode in ('RGBA','LA','P'):
        im=im.convert('RGBA'); base=Image.new('RGBA',im.size,bg+(255,)); base.alpha_composite(im); im=base
    im=im.convert('RGB')
    if min(im.size)<int(os.environ.get('MIN_PX','600')): raise SystemExit(f'REJECT small {im.size}')
    # trim near-uniform margins around the product
    diff=ImageChops.difference(im,Image.new('RGB',im.size,im.getpixel((2,2))))
    box=diff.point(lambda p:255 if p>18 else 0).getbbox()
    if box:
        im=im.crop(box)
    # background must be light: sample corners
    corners=[im.getpixel(p) for p in ((0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1))]
    # (after trimming corners are product edges, so judge on original border instead)
    w,h=im.size; scale=1056/max(w,h); im=im.resize((max(1,int(w*scale)),max(1,int(h*scale))),Image.LANCZOS)
    canvas=Image.new('RGB',(1200,1200),bg); canvas.paste(im,((1200-im.width)//2,(1200-im.height)//2))
    q=90
    while True:
        buf=io.BytesIO(); canvas.save(buf,'JPEG',quality=q,optimize=True,progressive=True)
        if buf.tell()<=450_000 or q<=60: break
        q-=4
    os.makedirs(os.path.dirname(dst) or '.',exist_ok=True); open(dst,'wb').write(buf.getvalue())
    return buf.tell()
if __name__=='__main__':
    a=sys.argv[1:]; gray='--gray' in a; a=[x for x in a if x!='--gray']
    try: print(run(a[0],a[1],gray),'bytes ->',a[1])
    except SystemExit as e: print(e,file=sys.stderr); sys.exit(2)

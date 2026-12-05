"""Contact sheets: 30 products per sheet (candidate 1), second sheet with candidate 2. out: /tmp/.../sheets or arg dir."""
import glob,subprocess,sys,os,re
out=sys.argv[1] if len(sys.argv)>1 else 'product_audit/images/sheets'; os.makedirs(out,exist_ok=True)
ns=sorted({int(re.match(r'(\d+)_',os.path.basename(f)).group(1)) for f in glob.glob('product_audit/images/candidates/*_1.jpg')})
for i in range(0,len(ns),30):
    for k in (1,2):
        fs=[f'product_audit/images/candidates/{n}_{k}.jpg' for n in ns[i:i+30] if os.path.exists(f'product_audit/images/candidates/{n}_{k}.jpg')]
        if fs: subprocess.run(['python3','product_audit/tools/contact_sheet.py',f'{out}/sheet{i//30+1}_c{k}.jpg']+fs)
print(len(ns),'products')

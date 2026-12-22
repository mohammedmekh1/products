"""Salla import files for the hidden faulty-image products not yet recreated (good images only)."""
import json, gzip, re, csv, openpyxl
s = open('product_audit/pages/sync_REDO1.html').read()
Q = {x['id']: x for x in json.loads(re.search(r'<script id="q" type="application/json">(.*?)</script>', s, re.S).group(1))}
done = {int(l.split()[0]) for l in open('product_audit/data/redo_done.txt')}
B = [json.loads(l) for l in gzip.open('product_audit/data/redo_backup_2026-12-22.jsonl.gz', 'rt')]
cats = {c['id']: c for o in B for c in o['d']['categories']}
def path(c):
    p = cats.get(c.get('parent_id'))
    return (path(p) + ' > ' if p else '') + c['name'].strip()
f = lambda u: u.split('?')[0].split('/')[-1]
rows, skipped = [], []
for o in B:
    d = o['d']; i = d['id']
    if i in done or i not in Q: continue
    good = [m for m in d['images'] if f(m['url']) not in {f(u) for u in Q[i]['bad']} and m.get('type', 'image') == 'image']
    good.sort(key=lambda m: not m.get('main'))
    why = 'variants' if o.get('variants') or d.get('options') else 'no good image' if not good else 'discounted' if (d.get('sale_price') or {}).get('amount') else None
    if why: skipped.append((i, d['name'], why)); continue
    r = [None] * 40
    r[0] = 'منتج'; r[1] = d['name']; r[2] = ','.join(path(c) for c in d['categories'])
    r[3] = ','.join(m['url'] for m in good); r[4] = re.sub(r'[./+,،]', '-', d['name'].strip())[:60]
    r[5] = 'منتج جاهز'; r[6] = f"{d['pre_tax_price']['amount']:g}"; r[7] = d['description']
    r[8] = 'نعم' if d.get('require_shipping') else 'لا'; r[9] = d.get('sku') or None
    r[17] = f"{d['weight']:g}" if d.get('weight') else None; r[18] = d.get('weight_type') if d.get('weight') else None
    r[19] = (d.get('brand') or {}).get('name'); r[24] = d.get('mpn') or None; r[25] = d.get('gtin') or None; r[26] = 'نعم'
    rows.append((not Q[i]['u'], len(good), i, r, d.get('quantity')))
rows.sort(key=lambda x: (x[0], x[1], x[2]))
def save(name, part):
    wb = openpyxl.load_workbook('المنتجات/batch3-import-with-images-107.xlsx'); ws = wb.worksheets[0]
    ws.delete_rows(3, ws.max_row)
    for n, x in enumerate(part, 3):
        for c, v in enumerate(x[3], 1): ws.cell(n, c).value = v
    wb.save('product_audit/reports/' + name)
# test file: two single-image products and one with several images
test = rows[:2] + [next(x for x in rows[2:] if x[1] > 1)]
rest = [x for x in rows if x not in test]
save('redo_import_1_test.xlsx', test); save('redo_import_2_rest.xlsx', rest)
with open('product_audit/reports/redo_import_old_ids.csv', 'w', newline='') as h:
    w = csv.writer(h); w.writerow(['file', 'old_id', 'sku', 'name', 'quantity', 'admin_link'])
    for tag, part in (('test', test), ('rest', rest)):
        for x in part: w.writerow([tag, x[2], x[3][9], x[3][1], x[4], f'https://s.salla.sa/products/{x[2]}'])
print('rows', len(rows), 'test', len(test), 'rest', len(rest), 'skipped', skipped)
print('no sku', sum(1 for x in rows if not x[3][9]), 'multi-image', sum(1 for x in rows if x[1] > 1))
for x in test: print(x[2], x[3][1], x[3][9], x[3][2], x[1])

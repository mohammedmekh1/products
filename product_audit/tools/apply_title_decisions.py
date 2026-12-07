"""Owner decisions on TITLE_FLAGS (r12): Herb & Oil / Kenta White / Fresh / specific titles. Edits batches_v2 (name + all text fields + brand), adds old->new pairs to verified_fixes.json, logs APPLIED_HIGH.csv. Idempotent."""
import json,glob,csv
P='product_audit/'
N={953:'مشروب اليانسون من عشبة وزيت – 25 ظرف',954:'مشروب الكركديه من عشبة وزيت – 25 ظرف',955:'مشروب الشاي الأخضر من عشبة وزيت – 25 ظرف',956:'مشروب البابونج من عشبة وزيت – 25 ظرف',1391:'زيت السعد من عشبة وزيت – 250 مل',2227:'تبريمة من عشبة وزيت – 200 غ',
 1621:'مزيل مكياج 3 في 1 بطابع مغربي من كينتا وايت – 300 جم',1624:'كريم للعناية بمنطقة تحت العين بطابع مغربي من كينتا وايت – 30 مل',1626:'كريم للقدمين بطابع مغربي من كينتا وايت – 100 جم',1627:'زيت الورد بطابع مغربي من كينتا وايت – 30 مل',1628:'زيت الورد بطابع مغربي من كينتا وايت – 118 مل',1647:'الصابون المغربي من كينتا وايت – 125 جم',1648:'ليفة استحمام مغربية من كينتا وايت',
 1571:'شامبو صبغة لتسويد الشعر من ديسار – 10 أكياس × 25 مل',1592:'غسول فم محمول بنكهة الليمون من فريش – 10 مل × 20 كيس',1594:'غسول فم محمول بنكهة النعناع من فريش – 10 مل × 20 كيس',1595:'غسول فم محمول بنكهة الشاي الأخضر من فريش – 10 مل × 20 كيس',
 1995:'طقم ميراكل أكني إس أو إس 30 يوماً من سوم باي مي',2010:'مصل لفروة الرأس والحواجب من فايف لاب – 3 عبوات × 15 مل',388:'شامبو خالي من الكبريتات منظف كريمي من كانتو – 739 مل',1104:'معجون أسنان بروتكشن بالفلورايد من بارودونتاكس – 75 مل'}
EXTRA={388:[('709 غ (25 أونصة سائلة)','739 مل'),('709 غ','739 مل')]}
BRAND={n:('عشبة وزيت','Herb & Oil') for n in (953,954,955,956,1391,2227)}
BRAND.update({n:('فريش','Fresh') for n in (1592,1594,1595)})
HERB=['هيرب & زيت','هيرب &amp; زيت','هيرب و زيت','هيرب وزيت']
def rep(o,pairs):
    if isinstance(o,str):
        for a,b in pairs: o=o.replace(a,b)
        return o
    if isinstance(o,list): return [rep(v,pairs) for v in o]
    if isinstance(o,dict): return {k:rep(v,pairs) for k,v in o.items()}
    return o
fx=json.load(open(P+'data/verified_fixes.json')); log=[]
for f in glob.glob(P+'batches_v2/*.out.json'):
    d=json.load(open(f)); ch=False
    for i,x in enumerate(d):
        n=x['n']; y=x; pairs=[]
        if n in N:
            old=x['name']; new=N[n]
            if old!=new:
                pairs+=[(old,new),(old.split(' – ')[0],new.split(' – ')[0])]
                fx.append({'n':n,'old':old,'new':new}); log.append((n,'title',old,new))
            pairs+=EXTRA.get(n,[])
        if x.get('brand_en')=='Herb & Oil' or n in BRAND and BRAND[n][1]=='Herb & Oil': pairs+=[(h,'عشبة وزيت') for h in HERB]
        if 'كينتا أبيض' in json.dumps(x,ensure_ascii=False): pairs+=[('كينتا أبيض','كينتا وايت')]
        if n in BRAND and BRAND[n][1]=='Fresh': pairs+=[('Move On','Fresh')]
        if pairs: y=rep(x,pairs)
        if n in N and y['name']!=N[n]: y=dict(y); y['name']=N[n]
        if n in BRAND: y=dict(y); y['brand'],y['brand_en']=BRAND[n]
        if y!=x: d[i]=y; ch=True
    if ch: json.dump(d,open(f,'w'),ensure_ascii=False)
json.dump(fx,open(P+'data/verified_fixes.json','w'),ensure_ascii=False,indent=0)
with open(P+'data/verify_final/APPLIED_HIGH.csv','a',newline='',encoding='utf-8') as fh:
    w=csv.writer(fh)
    for n,fl,o,nw in log: w.writerow([n,fl,o,nw,'قرار المالك (TITLE_FLAGS r12)'])
print(len(log),'titles changed')
# ---- description clean-ups after renames (stale fragments / duplicated units); n-specific string pairs, idempotent
FIX={2227:[('– 200 غ، غ،','– 200 غ،')],1621:[('– 300 جم، جم،','– 300 جم،')],1627:[('30 مل مل،','30 مل،')],1628:[('118 مل مل،','118 مل،')],1647:[('125 جم، جم،','125 جم،')],1648:[('كينتا وايت، وايت،','كينتا وايت،')],
 1626:[('– 100 جم، القدمين من كينتا وايت كينتا وايت بوزن','– 100 جم، كريم للقدمين من كينتا وايت بوزن')],954:[('– 25 ظرف، ظرفاً،','– 25 ظرف، علبة من 25 ظرفاً،')],956:[('– 25 ظرف، ظرفاً من البابونج من عشبة وزيت،','– 25 ظرف، علبة من 25 ظرفاً من البابونج،')],
 1391:[('، (عشبة وزيت) بحجم','، بحجم')],1592:[('كيس، الليمون، علبة','كيس، علبة')],1594:[('كيس، كيساً محمولاً،','كيس، علبة تضم 20 كيساً محمولاً،')],1595:[('كيس، الأخضر، علبة','كيس، علبة')],
 1995:[('تحمل هذه المجموعة اسم ضمن خط إيه إتش إيه.بي إتش إيه. 30 من سوم باي مي','تحمل هذه المجموعة اسم ميراكل أكني إس أو إس 30 يوماً من سوم باي مي'),('تحمل هذه المجموعة اسم ضمن خط إيه إتش إيه.بي إتش إيه.','تحمل هذه المجموعة اسم ميراكل أكني إس أو إس 30 يوماً من سوم باي مي.'),('مجموعة سوم باي مي سوم باي مي إيه إتش إيه.بي إتش إيه.','مجموعة عناية من عدة قطع للبشرة المعرضة للبثور تُستخدم لمدة 30 يوماً.'),('مجموعة سوم باي مي إيه إتش إيه.بي إتش إيه. 30 مجموعة عناية من خط تجمع عدة قطع للبشرة المعرضة للبثور.','مجموعة عناية من عدة قطع للبشرة المعرضة للبثور تُستخدم لمدة 30 يوماً.')],
 388:[('بالحجم الكبير 709 غ (25) هو','بالحجم الكبير 739 مل (25 أونصة سائلة) هو'),('بالحجم الكبير 709 غ','بالحجم الكبير 739 مل'),('709 غ (25 fl oz)','739 مل'),('25 يعادل نحو 709 غ','25 أونصة سائلة تعادل نحو 739 مل')],
 1104:[(' بارودونتكس بالفلورايد بارودونتاكس،','،'),('معجون أسنان بارودونتكس بارودونتاكس بالفلورايد،','معجون أسنان بروتكشن بالفلورايد من بارودونتاكس،'),('معجون أسنان بارودونتكس بالفلورايد 75 مل','معجون أسنان بروتكشن بالفلورايد بارودونتاكس 75 مل')],2261:[('75 مل مل،','75 مل،')]}
tot=0
for f in glob.glob(P+'batches_v2/*.out.json'):
    d=json.load(open(f)); ch=False
    for i,x in enumerate(d):
        if x['n'] in FIX:
            y=rep(x,FIX[x['n']])
            if x['n']==388: y=json.loads(json.dumps(y,ensure_ascii=False).replace('["الوزن", "739 مل"]','["الحجم", "739 مل"]'))
            if y!=x: d[i]=y; ch=True; tot+=1
    if ch: json.dump(d,open(f,'w'),ensure_ascii=False)
print(tot,'descriptions cleaned')

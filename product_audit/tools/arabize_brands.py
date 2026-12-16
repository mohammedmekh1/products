import json,glob,re,sys
M={"Sofn'free":"سوفن فري","Green Wealth":"جرين ويلث","Carrot Sun":"كاروت صن","Energy Cosmetics":"إنرجي كوزمتكس","Clere":"كلير","Taous":"الطاووس","Oplus":"أوبلس","Global Star":"جلوبال ستار","VAI Naturals":"فاي ناتشرلز","VAI":"فاي","SK5":"إس كي 5","Princess Chamsy":"برنسس شمسي","Princess Shamsi":"برنسس شمسي","Lina Rose":"لينا روز","Baqies":"باقيز","Golden Touch":"جولدن تاتش","Lan Organics":"لان أورجانيكس","LOCA":"لوكا","EXA":"إكسا","TRESemmé":"تريسمي","SKIN1004":"سكين 1004","Sara Beauty":"سارة بيوتي","Medicube":"ميديكيوب","Skala":"سكالا","NIDA":"نيدا","Anua":"أنوا","Some By Mi":"سوم باي مي","Dr.Althea":"دكتور ألثيا","Dr. Althea":"دكتور ألثيا","Louis Widmer":"لويس ويدمر","Yoko":"يوكو","Dr. Rashel":"دكتور راشيل","Dr.Rashel":"دكتور راشيل","COSRX":"كوزركس","Beauty of Joseon":"بيوتي أوف جوسون","Vital Proteins":"فيتال بروتينز","Isntree":"إزنتري","Mary&May":"ماري آند ماي","Euthymol":"يوثيمول","Tocobo":"توكوبو","Abib":"أبيب","Numbuzin":"نامبوزين","I'm From":"آيم فروم","d'Alba":"دالبا","AXIS-Y":"أكسيس واي","Axis-Y":"أكسيس واي","Celimax":"سيليماكس","Torriden":"توريدن","Heimish":"هيميش","Goodal":"جودال","Medicube":"ميديكيوب","Vatika Naturals":"فاتيكا ناتشرلز","Krem Kap":"كريم كاب","Fashkool":"فشكول","Saada Beauty":"سعادة بيوتي","Happy Gummies":"هابي جاميز","Sunshine Naturals":"صن شاين ناتشرلز","Fair Lady":"فير ليدي","Fairlady":"فير ليدي","Silver Moon":"سيلفر مون","Kenta White":"كينتا وايت","Mix Up":"ميكس أب","Ella Care":"إيلا كير","Nano Rose":"نانو روز","Sorali":"سورالي","Arencia":"أرينسيا","Geliga":"جيليجا","Frida":"فريدا","Sara Beauty":"سارة بيوتي"}
keys=sorted(M,key=len,reverse=True)
pat=re.compile(r'^\s*('+'|'.join(re.escape(k) for k in keys)+r')(?=\s|$)')
ch=0
for f in glob.glob('product_audit/batches_v2/A0*_in_*.json') if False else glob.glob('batches_v2/A0*_in_*.json'):
    if f.split('/')[-1][:4]<'A006': continue
    d=json.load(open(f)); mod=False
    for p in d:
        if isinstance(p,dict) and isinstance(p.get('name'),str):
            m=pat.match(p['name'])
            if m and not re.match(r'\s*[؀-ۿ]',p['name']):
                p['name']=M[m.group(1)]+p['name'][m.end():]; mod=True; ch+=1
    if mod: json.dump(d,open(f,'w'),ensure_ascii=False,indent=0)
print('changed',ch)

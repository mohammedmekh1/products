"""Build the image-add page from data/image_accept.json ([{n,id,file,alt}]). The page checks the product has NO image (products_get) before product_image_add.
usage: python3 product_audit/tools/make_image_page.py NAME   -> product_audit/pages/img_NAME.html ; publish it, declare db+mcp (product_image_add,products_get,products_list...)."""
import json,sys,re
name=sys.argv[1]; import glob
acc=[]
for f in sorted(glob.glob('product_audit/data/image_accept*.json')): acc+=json.load(open(f))
RAW='https://raw.githubusercontent.com/mohammedmekh1/products/claude/adoring-darwin-2ctyd2/product_audit/images/files/'
def alt(a): return re.sub(r'\s+',' ',re.sub(r'[^\u0600-\u06FF ]+',' ',a)).strip()[:100]
items=[dict(n=a['n'],id=a['id'],urls=[RAW+f for f in (a.get('files') or [a['file']])],alt=alt(a['alt'])) for a in acc]
T=open('product_audit/tools/sync_template.html',encoding='utf-8').read()
head=T[:T.index('<main>')].replace('__BATCH__','صور '+name)
lines=T.split('\n'); helpers='\n'.join(l for l in lines if l.startswith('const sleep=') or l.startswith('async function wr') or l.startswith('function find') or l.startswith('async function call'))
html=head+'''<main><div class="card"><h1>إضافة صور '''+name+'''</h1><p>لكل منتج: يتحقق من خلوّه من الصورة ثم يضيف الصورة. لا يستبدل أي صورة.</p>
<div class="row"><button id="go" type="button">ابدأ</button></div><div class="stats" id="st">جاهز.</div></div><div class="card"><div id="log"></div></div></main>
<script type="application/json" id="q">'''+json.dumps(items,ensure_ascii=False).replace('<','\\u003c')+'''</script>
<script>
const Q=JSON.parse(document.getElementById('q').textContent),SV='sallaclaude',$=id=>document.getElementById(id);let mcp=null,db=null;
'''+helpers+'''
function log(t,c){const d=document.createElement('div');d.textContent=t;if(c)d.className=c;$('log').prepend(d)}
async function run(){let ok=0,skip=0,bad=0;$('st').textContent='جارٍ الاتصال...';try{db=await claude.use('db');mcp=await claude.use('mcp')}catch(e){$('st').textContent='تعذّر الاتصال: '+String((e&&e.message)||e).slice(0,120);$('go').disabled=false;return}$('st').textContent='متصل. جارٍ البدء...';
 for(const x of Q){const ref=db.doc('img'''+name+'''/n'+x.n);
  try{const s=await wr(()=>ref.get());if(s.exists&&s.data().done){skip++;$('st').textContent='أُضيفت '+ok+' | تخطّي '+skip+' | أخطاء '+bad+' من '+Q.length;continue}const g=await call('products_get',{product:x.id});const p=find(g,'data')||g;
   if(p.main_image||(p.images&&p.images.length)||p.thumbnail){await wr(()=>ref.set({done:true,result:'has_image'}));skip++;log(x.n+' له صورة؛ تخطّي','warn');continue}
   for(const u of x.urls){try{await call('product_image_add',x.alt?{product:x.id,image_url:u,alt:x.alt}:{product:x.id,image_url:u})}catch(e1){await call('product_image_add',{product:x.id,image_url:u})}}
   await wr(()=>ref.set({done:true,result:'added',count:x.urls.length}));ok++;log(x.n+' أُضيفت '+x.urls.length,'ok')}
  catch(e){bad++;try{await wr(()=>ref.set({done:false,error:String((e&&e.message)||e).slice(0,150)}))}catch(_){}log(x.n+' خطأ: '+String((e&&e.message)||e).slice(0,80),'bad')}
  $('st').textContent='أُضيفت '+ok+' | تخطّي '+skip+' | أخطاء '+bad+' من '+Q.length}}
$('go').onclick=()=>{$('go').disabled=true;run().catch(e=>{$('st').textContent='توقف: '+String((e&&e.message)||e).slice(0,120);$('go').disabled=false})};
</script>'''
open('product_audit/pages/img_%s.html'%name,'w',encoding='utf-8').write(html); print(len(items),'items')

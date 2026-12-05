# تشغيل Claude Code في الطرفية لإنهاء المشروع

1) المجلد (مرة واحدة فقط، سبق إنشاؤه):
```bash
git clone --branch claude/adoring-darwin-2ctyd2 https://github.com/mohammedmekh1/products.git ~/montnero-store
```
2) كل مرة قبل الفتح:
```bash
cd ~/montnero-store
git pull
```
3) تحقق من أن الوسيط والنموذج سليمان (انظر رسالة Headroom سابقاً):
```bash
env | grep -i -E "ANTHROPIC|HEADROOM"
claude mcp list
```
تأكد أن Firecrawl وأي MCP بحث ظاهران ومتصلان. إن لم يظهرا أضفهما قبل البدء حتى لا يستهلك Claude رصيده في البحث.
4) افتح Claude Code بنموذج Sonnet 5.5 (الأرخص من 4.6 والأحدث):
```bash
claude --model claude-sonnet-5-5
```
5) الرسالة الأولى (تجعله يجرد الأدوات ويؤكد استخدام Firecrawl وانتظار كلمة ابدأ):
```
اقرأ product_audit/FINAL_PUSH.md ونفّذه حرفياً. ابدأ بالمرحلة 0: اجرد الأدوات والمهارات والإضافات والموصلات، وأكّد لي كتابةً أنك ستستخدم Firecrawl وأدوات البحث الخارجية المتصلة وسكربتات بايثون لتوفير رصيد Claude، ثم انتظر كلمة ابدأ مني.
```
6) بعد أن يؤكد اكتب `ابدأ`. يعمل دون أسئلة ويحفظ ويدفع إلى GitHub بعد كل مرحلة.
7) بعد انقطاع أو في يوم جديد:
```bash
cd ~/montnero-store
git status --short | head
git pull
claude --continue
```
أو جلسة جديدة بالرسالة:
```
تابع. اقرأ product_audit/FINAL_PUSH.md ثم BATCH_PROGRESS.md، واحفظ ما لم يُحفظ في git، وتابع من حيث وقف العمل دون إعادة ما اكتمل. اذكر الأدوات المتاحة في سطرين فقط ثم نفّذ فوراً.
```
ملاحظات: لا يرفع Claude Code إلى سلة؛ تفتح أنت صفحات المزامنة (روابطها في التقرير النهائي) وتضغط «ابدأ المزامنة». وضع الصلاحيات التلقائي مناسب للتشغيل المستقل، ولا تستخدم `--dangerously-skip-permissions` مع root.

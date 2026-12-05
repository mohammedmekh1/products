# تشغيل Claude Code في الطرفية لإنهاء المشروع (دليل HTML في https://claude.ai/artifact/JFvzRNQphPgDYB1EYg1MrS)

```bash
cd ~/montnero-store
git pull
claude --model claude-sonnet-5-5
```
الرسالة الأولى (تعمل دون أسئلة ولا انتظار):
```
اقرأ product_audit/FINAL_PUSH.md ونفّذه حرفياً من المرحلة 0 حتى 6 دون أسئلة ودون انتظار أي رد مني. اجرد الأدوات المتاحة واذكر في سطرين فقط أنك ستستخدم Firecrawl وأدوات البحث الخارجية المتصلة وسكربتات بايثون لتوفير رصيد Claude، ثم ابدأ فوراً. التصنيفات والماركات مؤجلة فلا تلمسها. احفظ وادفع إلى GitHub بعد كل مرحلة. اكتب تقريراً في النهاية.
```
بعد انقطاع أو يوم جديد:
```bash
cd ~/montnero-store
git status --short | head
git pull
claude --continue
```
أو برسالة جديدة:
```
تابع من حيث وقف العمل: اقرأ product_audit/FINAL_PUSH.md وBATCH_PROGRESS.md، احفظ وادفع ما لم يُحفظ، ثم نفّذ المراحل المتبقية دون أسئلة ودون إعادة ما اكتمل. اذكر الأدوات في سطرين فقط.
```

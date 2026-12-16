# مهمة الماركات (6 ديسمبر 2026)
الملف المرفوع (تصدير سلة): 1036 صفاً = 292 ماركة فعلية، والباقي 744 نسخة مكررة (كل ماركة 2–10 مرات).
- brands/duplicates_to_delete.csv : أرقام صفوف النسخ المكررة لحذفها من لوحة سلة (يُبقى الصف keeper_row).
- brands/existing_unique.csv : الـ292 ماركة، مع أعمدة النقص (58 بلا وصف مختصر، 112 بلا عنوان صفحة، 70 بلا وصف صفحة).
- brands/todo.csv : 225 ماركة ناقصة يجب إنشاؤها (من أصل 244، والـ19 الباقية موجودة).
الخطوات: tools/brands_prepare.py -> brand_hunt.py (Firecrawl) -> brand_sheets.py -> كتابة brands/content.json -> brand_build.py -> رفع deliverables_final/brands_import_new.xlsx في سلة.
قواعد: الشعار حقل مطلوب؛ لا تغيّر ترتيب الأعمدة؛ الاسم الإنجليزي الرسمي في عمود الاسم؛ لا اختلاق معلومات في الوصف: فقط ما في brands/hunt/<slug>.json.

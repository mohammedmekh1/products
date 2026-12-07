# مراجعة كل المنتجات خارج A001–A012 على دفعات (B) — للطرفية
الفرع: claude/adoring-darwin-2ctyd2. اقرأ أولاً: HANDOFF.md، product_audit/PROJECT_RULES.md، product_audit/OTHER_PRODUCTS_PLAN.md، .claude/skills/merchant-policy-check/SKILL.md (+references/).
## قواعد صارمة
- لا ترفع شيئاً إلى سلة، لا تشغّل مزامنة، لا تغيّر حالة/سعر/تصنيف أي منتج، لا تنشر صفحات. (تعديل منتج حي بأدوات سلة _propose/_apply فقط بموافقتي على كل منتج، ولمنتجات قائمة المخاطر فقط.)
- لا تكتب/تطبع/تحفظ أي مفتاح. Firecrawl من متغيرات البيئة فقط (FIRECRAWL_API_KEY/FIRECRAWL_KEYS)؛ عند 402 توقف عن البحث وأبلغني.
- لا معلومة في وصف بلا source_url مسجّل؛ إن لم تجد مصدراً احذف الادعاء. لا تخمّن ماركة أو GTIN.
- اعمل commit بعد كل خطوة (git fetch ثم merge FETCH_HEAD ثم push)، وتوقف بعد كل دفعة وانتظر موافقتي.
## الخطوة 0: الجرد
ابحث عن ملف تصدير سلة في product_audit/data/store_export/ (xlsx/csv). إن لم يوجد: اسحب المنتجات بـproducts_list (per_page=50، كل الصفحات، خزّن الناتج في ملفات داخل scratchpad ثم اقرأه بـjq/python ولا تطبع JSON كاملاً). ابنِ product_audit/data/other_inventory.csv: id,sku,barcode/gtin,name,price,status,qty,brand,categories,weight,images_count,desc_len,url. استبعد ما هو في batches_v2 (طابق بالاسم/SKU/الباركود مع data/master_index.csv).
## الخطوة 1: قائمة المخاطر (قراءة فقط) → data/other_risk.csv
منشورة بها: تفتيح/تبييض/علاج/تنحيف/ينمي الشعر، مكملات ومواد صحية، «مستوحى/تقليد/بديل» لعطور، باركود داخلي 2781، «عضوي 100%»/«خالٍ من البارابين بحسب أمازون»/«أصلي 100%»، أسعار أو مخزون غير منطقي. استخدم الأدوات: tools/desc_claims.py وexclude_supplements.py وغيرها. اعرض لي الملخص قبل أي تعديل؛ المعتمد يُصلح بـproducts_update_propose→apply بموافقتي، وإلا يُخفى بقراري.
## الخطوة 2: ترتيب الأولوية → data/other_priority.csv
حسب المبيعات (reports_products_top/product_sales إن توفرت) ثم المنشور المتوفر، والمخفي/النافد آخراً. قسّم إلى دفعات B01…Bnn من 150 (نفس تنسيق batches_v2).
## الخطوة 3: لكل دفعة B (الدفعة الأولى فقط ثم توقف)
مثل A: عنوان عربي «نوع+ماركة – الحجم» ≤150 بلا ترويج، ماركة صحيحة (brand/brand_en) وإلا استبعاد، GTIN صالح (8/12/13/14 مع رقم تحقق) أو identifier_exists=no ولا 2781، وصف بالقالب التسعة 1800–3000 حرف (HTML) و1500+ نص بلا ادعاءات، وصف merchant 500–1000، mt<60 وmd 140–155، وزن مضبوط (weight+weight_type معاً)، تصنيف GPC، صور ≥500×500. بحث الحقائق بـFirecrawl (tools/verify_search.py أو /v2/search) مع source_url.
المخرجات: product_audit/batches_v2/B0x_*.out.json، data/policy_fix_B0x.csv (n,field,old,new,reason,source_url)، data/policy_exclude_B0x.csv، تقرير data/B0x_REVIEW.md. شغّل desc_audit/desc_claims/check_text/title_check/validate_merchant وأرفق النتائج.
## الخطوة 4: بعد موافقتي فقط
اطبّق، ثم make_sync_page.py لبناء product_audit/pages/sync_B0x.html (DBK='sync'+B+'r1' جديد) — لا تنشر؛ أنا أنشر من محادثتي الأخرى.

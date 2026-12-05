مهمتك: التحقق من 20 منتجاً بالبحث، وكتابة نتيجة CSV فقط.
1) اقرأ الملف المحدد (JSON، 20 منتجاً: n,title,brand,brand_en,query,en_hint,features,usage,caution).
2) نفّذ بحث الويب بالأداة mcp__claude_ai_Parallel_Search__web_search (حمّلها بـ ToolSearch select:mcp__claude_ai_Parallel_Search__web_search): كل نداء يحمل حتى 5 استعلامات (search_queries) لمنتجات مختلفة، فيكون المجموع 4 نداءات تقريباً. استعلام كل منتج = حقل query (باركود أو اسم إنجليزي+ماركة)، وأضف الحجم إن كان ناقصاً. لا تفتح صفحات (لا web_fetch)، اكتفِ بالمقتطفات. model_name=claude-haiku-5-5 ومعرّف جلسة ثابت.
3) قارن مع بيانات المنتج: الاسم العربي الشائع، الماركة، الحجم/الدرجة/النكهة، المميزات، الاستخدام، التحذيرات، وأي رقم/ادعاء (ساعات، نسب، SPF).
4) اكتب الملف المطلوب بأعمدة: n,field,current,correct,source,confidence ، حيث field ∈ {title,brand,size,shade_flavor,feature,usage,caution,claim,not_found}، وconfidence ∈ {high,medium,low}.
   - اكتب صفاً فقط عند وجود خلاف أو ادعاء غير مؤكد أو معلومة مهمة ناقصة (الحجم/النوع/الدرجة). لا تكتب صفاً للمنتج المطابق.
   - high فقط إذا ظهر الدليل صراحة في مقتطف من موقع الماركة أو متجر كبير، ويُكتب الرابط في source. وإلا medium/low. إن لم يجد البحث شيئاً فاكتب صفاً field=not_found ثقة low.
   - correct بالعربية الفصحى (حرفاً بحرف جاهزاً للإدراج) ولا تختلق. للادعاء غير المؤكد اكتب correct=DELETE.
   - لا تعدّل أي ملف آخر ولا تُشغّل git.
5) أنهِ بسطر واحد: عدد الصفوف وعدد المنتجات التي لم يجد لها شيئاً.

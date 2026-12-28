#!/usr/bin/env python3
"""يصنف روابط تقرير فهرسة Google Search Console لمتجر montnero.com ويقترح الإصلاح.

الاستخدام: python3 -I seo/index_audit.py export.zip [ملف.csv ...] -o النتيجة.csv
اسم السبب يؤخذ من --reason أو من اسم الملف.
"""
import argparse, collections, csv, io, os, re, sys, zipfile

HIDDEN = {"950944295", "176906528"}
URL_RE = re.compile(r"https?://(?:www\.)?montnero\.com[^\s,\"'<>]*")


def classify(url):
    path = re.sub(r"^https?://[^/]+", "", url)
    cat = re.search(r"/c(\d+)", path)
    if cat and cat.group(1) in HIDDEN:
        return "تصنيف مخفي", "احذفه من الفهرس: أداة الإزالة، وأبلغ دعم سلة أنه ما زال في خريطة الموقع"
    if path == "/en" or path.startswith("/en/"):
        return "نسخة إنجليزية", "إن لم تكن هناك ترجمة: عطّل اللغة الإنجليزية من إعدادات سلة"
    if re.search(r"/brand-\d+|/brands(?:/|$)", path):
        return "ماركة", "صفحة ماركة: أضف لها وصفاً، وإلا فلا إجراء"
    if "?" in path:
        return "رابط بمعاملات", "طبيعي إن كان canonical يشير للصفحة الأصلية، لا إجراء"
    if re.search(r"\s", url.strip()):
        return "رابط منتج فيه مسافات", "تحقق أن canonical يشير لرابط بشرطات؛ إن كان كذلك فأبلغ دعم سلة أن hreflang يشير للرابط ذي المسافات"
    if re.search(r"/p\d+(?:$|[/#])", path):
        return "منتج", "تحقق أنه منشور ومتوفر، وحسّن وصفه، ثم اطلب فهرسته"
    if cat:
        return "تصنيف", "أضف وصفاً ومنتجات، ثم اطلب فهرسته"
    if "/p/" in path or path.startswith("/ar/blog"):
        return "صفحة ثابتة", "افحصها في Search Console ثم اطلب فهرستها إن كانت مهمة"
    return "أخرى", "افحص الرابط يدوياً"


def texts(path):
    """يعيد (اسم، نص) لكل CSV داخل الملف."""
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if n.lower().endswith(".csv"):
                    yield f"{os.path.basename(path)}:{n}", z.read(n).decode("utf-8-sig", "replace")
    else:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            yield os.path.basename(path), f.read()


def issue(path):
    """اسم المشكلة من «البيانات الوصفية» داخل تصدير Search Console."""
    if path.lower().endswith(".zip"):
        for _, text in texts(path):
            for row in csv.reader(io.StringIO(text)):
                if len(row) > 1 and row[0] in ("المشكلة", "Issue"):
                    return row[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--reason", help="سبب عدم الفهرسة كما يظهر في Search Console")
    ap.add_argument("-o", "--out", default="index-audit.csv")
    a = ap.parse_args()
    rows = {}
    for p in a.files:
        for name, text in texts(p):
            reason = a.reason or issue(p) or os.path.splitext(os.path.basename(p))[0]
            for line in csv.reader(io.StringIO(text)):
                for cell in line:
                    cell = cell.strip()
                    # خلية الرابط تؤخذ كاملة: بعض الروابط فيها مسافات وأسطر
                    urls = [cell] if URL_RE.match(cell) else URL_RE.findall(cell)
                    for url in urls:
                        rows[(reason, url)] = classify(url)
    if not rows:
        sys.exit("لا توجد روابط montnero.com في الملفات. صدّر جدول سبب محدد من تقرير «الصفحات».")
    with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["السبب", "الرابط", "النوع", "الإصلاح"])
        w.writerows([r, u, k, fix] for (r, u), (k, fix) in sorted(rows.items()))
    for (r, k), n in collections.Counter((r, k) for (r, _), (k, _) in rows.items()).most_common():
        print(f"{n:6}  {r} | {k}")
    print(f"الإجمالي {len(rows)} -> {a.out}")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Rewrite cached TOC page numbers with actual body page numbers."""
import re, sys, zipfile, shutil
import fitz

path = sys.argv[1]
pdf = fitz.open("zcode_raw.pdf")
# 正文从 PDF 第4页（index 3）开始，对应阿拉伯页码 1
page_of = {}
for i in range(3, len(pdf)):
    txt = re.sub(r"\s+", "", pdf[i].get_text())
    if txt:
        page_of[i - 2] = txt

zin = zipfile.ZipFile(path)
doc = zin.read("word/document.xml").decode("utf-8")
names = zin.namelist()

# split into paragraphs that contain TOC entries (hyperlink + PAGEREF)
para_re = re.compile(r"<w:p\b.*?</w:p>", re.S)
toc_para_re = re.compile(r'PAGEREF')

def find_page(title):
    t = re.sub(r"\s+", "", title)
    if not t:
        return None
    for i, np in page_of.items():
        if t in np:
            return i
    return None

changed = 0
missing = []

def fix_para(m):
    global changed
    para = m.group(0)
    if "PAGEREF" not in para:
        return para
    # heading text: first hyperlink's concatenated w:t
    link = re.search(r"<w:hyperlink\b.*?</w:hyperlink>", para, re.S)
    if not link:
        return para
    title = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", link.group(0)))
    title = re.sub(r"\d+$", "", title).strip()  # 去掉连在标题后的旧缓存页码
    pg = find_page(title)
    if pg is None:
        missing.append(title)
        return para
    # replace cached number between separate and end of the PAGEREF field
    def rep(mm):
        return mm.group(1) + str(pg) + mm.group(3)
    new_para, n = re.subn(
        r'(<w:instrText[^>]*>\s*PAGEREF[^<]*</w:instrText>.*?fldCharType="separate"\s*/>.*?<w:t[^>]*>)(\d+)(</w:t>)',
        rep, para, flags=re.S)
    if n and new_para != para:
        changed += 1
    return new_para

doc_new = para_re.sub(fix_para, doc)
print("TOC entries updated:", changed, "| missing:", missing)

tmp = path + ".tmp"
zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
for n in names:
    data = zin.read(n)
    if n == "word/document.xml":
        data = doc_new.encode("utf-8")
    zout.writestr(n, data)
zout.close()
zin.close()
shutil.move(tmp, path)
print("done")

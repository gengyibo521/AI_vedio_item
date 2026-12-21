# -*- coding: utf-8 -*-
"""Post-process zcode.docx:
1. remove empty <w:pgNumType/> in document.xml (cover section artifact)
2. patch footer PAGE fields: TOC section -> ROMAN, body section -> arabic
   (identify by sectPr footerReference order in document.xml + rels mapping)
"""
import re, sys, zipfile, shutil
from xml.etree import ElementTree as ET

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"

path = sys.argv[1]
tmp = path + ".tmp"

zin = zipfile.ZipFile(path)
names = zin.namelist()
doc = zin.read("word/document.xml").decode("utf-8")
rels = zin.read("word/_rels/document.xml.rels").decode("utf-8")

# 1. strip empty pgNumType
doc = re.sub(r"<w:pgNumType\s*/>", "", doc)

# map rId -> target
rid2target = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels))

# find sections in order; collect their footer rIds
root = ET.fromstring(doc)
sect_footers = []  # list of footer target per sectPr (None if no footer ref)
for sectPr in root.iter("{%s}sectPr" % W):
    refs = sectPr.findall("{%s}footerReference" % W)
    if refs:
        rid = refs[0].get("{%s}id" % R)
        tgt = rid2target.get(rid, "")
        if not tgt.startswith("word/"):
            tgt = "word/" + tgt.lstrip("/")
        sect_footers.append(tgt)
    else:
        sect_footers.append(None)

print("sectPr footer refs (in order):", sect_footers)
# expect: [None(cover), footerX(toc/roman), footerY(body/arabic)]
roman_f = None
arabic_f = None
seen = [f for f in sect_footers if f]
if len(seen) >= 2:
    roman_f, arabic_f = seen[0], seen[1]
elif len(seen) == 1:
    arabic_f = seen[0]

def patch_footer(xml, fmt):
    # instrText containing bare PAGE
    def rep(m):
        inner = m.group(2).strip()
        if re.fullmatch(r"PAGE", inner):
            return m.group(1) + " PAGE \\* %s \\* MERGEFORMAT " % fmt + m.group(3)
        return m.group(0)
    return re.sub(r"(<w:instrText[^>]*>)([^<]*)(</w:instrText>)", rep, xml)

new_files = {}
for n in names:
    data = zin.read(n)
    if n == "word/document.xml":
        new_files[n] = doc.encode("utf-8")
    elif roman_f and n == roman_f:
        xml = data.decode("utf-8")
        out = patch_footer(xml, "ROMAN")
        print("patched ROMAN:", n, "changed" if out != xml else "NO-CHANGE")
        new_files[n] = out.encode("utf-8")
    elif arabic_f and n == arabic_f:
        xml = data.decode("utf-8")
        out = patch_footer(xml, "arabic")
        print("patched arabic:", n, "changed" if out != xml else "NO-CHANGE")
        new_files[n] = out.encode("utf-8")
    else:
        new_files[n] = data

zout = zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED)
for n in names:
    zout.writestr(n, new_files[n])
zout.close()
zin.close()
shutil.move(tmp, path)
print("postprocess done")

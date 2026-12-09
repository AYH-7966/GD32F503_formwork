from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from docx import Document

p = Path(__file__).parent.parent / '使用Keil搭建GD32模板工程完整流程.docx'
with ZipFile(p) as z:
    for name in z.namelist():
        if name.endswith('.xml'):
            etree.fromstring(z.read(name))
    root = etree.fromstring(z.read('word/document.xml'))
    ns = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    breaks = root.xpath('//w:br[@w:type="page"]', namespaces=ns)
    links = root.xpath('//w:hyperlink', namespaces=ns)
d = Document(p)
txt = '\n'.join(x.text for x in d.paragraphs)
missing = [i for i in range(1,21) if f'步骤 {i} ' not in txt]
assert not missing, missing
assert len(breaks) == 18
assert len(links) == 10
assert len(d.tables) == 8
assert all(len({len(row.cells) for row in t.rows}) == 1 for t in d.tables)
assert 'g_ms_ticks' in txt and 'GD32E50X,GD32E50X_HD' in txt
assert '\ufffd' not in txt
print('DOCX XML and structure: PASS')
print('Steps: 20; logical page sections: 19; tables: 8; source links: 10')
print(f'Body characters: {len(txt)}; bytes: {p.stat().st_size}')
print('Native Word pagination preview: unavailable; renderer missing soffice.exe')

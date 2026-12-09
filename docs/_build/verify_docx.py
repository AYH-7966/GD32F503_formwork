"""Check the guide's content, native structure, links and XML."""
from pathlib import Path
from zipfile import ZipFile
import re
from urllib.parse import unquote

from docx import Document
from docx.oxml.ns import qn
from lxml import etree

root = Path(__file__).resolve().parents[2]
source = (root / 'docs/_build/guide.md').read_text(encoding='utf-8')
output = root / 'docs/使用Keil搭建GD32模板工程完整流程.docx'
with ZipFile(output) as archive:
    for name in archive.namelist():
        if name.endswith('.xml'):
            etree.fromstring(archive.read(name))

document = Document(output)
steps = re.findall(r'^## 步骤 (\d+) (.+)$', source, re.M)
assert [int(n) for n, _ in steps] == list(range(1, 17))
actual = [p.text for p in document.paragraphs if p.style.name == 'Guide Step']
assert actual == [title for _, title in steps], 'Step text or ordering differs'
step_style = document.styles['Guide Step']
assert step_style.element.find('.//' + qn('w:numPr')) is not None
assert len(document.tables) == 5
assert all(len({len(row.cells) for row in table.rows}) == 1 for table in document.tables)

text = '\n'.join(p.text for p in document.paragraphs)
text += '\n' + '\n'.join(cell.text for table in document.tables for row in table.rows for cell in row.cells)
for phrase in ['GD32F503RCT6', 'GD32F50X,GD32F503', '0x40000', '0x10000',
               'gd32f50x_libopt.h', 'startup_gd32f50x.s', 'SysTick_Handler',
               'Rebuild', '未验证', '仍保留 GD32E503 框架']:
    assert phrase in text, phrase
assert '\ufffd' not in text
assert 'E:\\project' not in text, 'Guide must not depend on a local project path'
assert all(not cell.text.strip().startswith('---') for table in document.tables for row in table.rows for cell in row.cells)

expected_links = re.findall(r'^https://\S+', source, re.M)
actual_links = [r.target_ref for r in document.part.rels.values() if r.reltype.endswith('/hyperlink')]
assert sorted(expected_links) == sorted(actual_links)

readme = (root / 'README.md').read_text(encoding='utf-8')
for target in re.findall(r'\]\(([^)]+)\)', readme):
    if not target.startswith(('https://', 'http://', '#')):
        assert (root / unquote(target)).exists(), target

print(f'PASS: XML, {len(steps)} native-numbered steps, 5 tables, {len(actual_links)} links, README links')
print('This check does not establish page layout, firmware build or hardware readiness.')

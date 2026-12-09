from pathlib import Path
import argparse
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).parent
parser = argparse.ArgumentParser(description='Build the GD32 Keil setup guide.')
parser.add_argument('--output', type=Path)
args = parser.parse_args()
OUT = args.output or ROOT.parent / '使用Keil搭建GD32模板工程完整流程.docx'
doc = Document()
zoom=doc.settings.element.find(qn('w:zoom'))
if zoom is not None:zoom.set(qn('w:percent'),'100')
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
sec.left_margin, sec.right_margin = Cm(2.0), Cm(2.0)
sec.footer_distance = Cm(0.8)

def font(style, size, east='Microsoft YaHei', western='Calibri', bold=False):
    style.font.name = western
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0,0,0)
    style.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), east)

font(doc.styles['Normal'], 10.5)
n = doc.styles['Normal'].paragraph_format
n.line_spacing = 1.18
n.space_after = Pt(5)
font(doc.styles['Title'], 23, bold=True)
doc.styles['Title'].paragraph_format.space_after = Pt(16)
for name,size in [('Heading 1',17),('Heading 2',12.5)]:
    font(doc.styles[name], size, bold=True)
    pf=doc.styles[name].paragraph_format
    pf.space_before=Pt(10 if name=='Heading 2' else 0)
    pf.space_after=Pt(8)
    pf.keep_with_next=True
font(doc.styles['Subtitle'],12)
font(doc.styles['List Bullet'],10.5)
font(doc.styles['List Number'],10.5)
body = doc.styles['Body Text']
font(body,10.5)
body_indent=OxmlElement('w:ind')
body_indent.set(qn('w:firstLineChars'),'200')
body.element.get_or_add_pPr().append(body_indent)
step = doc.styles.add_style('Guide Step',1)
step.base_style=doc.styles['Heading 2']
step.paragraph_format.keep_with_next=True

# A single native counter labels all steps; section headings stay unnumbered.
numbering = doc.part.numbering_part.element
abstract_id = max(int(x.get(qn('w:abstractNumId'))) for x in numbering.findall(qn('w:abstractNum'))) + 1
num_id = max(int(x.get(qn('w:numId'))) for x in numbering.findall(qn('w:num'))) + 1
abstract=OxmlElement('w:abstractNum');abstract.set(qn('w:abstractNumId'),str(abstract_id))
lvl=OxmlElement('w:lvl');lvl.set(qn('w:ilvl'),'0')
for tag,val in [('start','1'),('numFmt','decimal'),('pStyle',step.style_id),('suff','space'),('lvlText','步骤 %1')]:
    item=OxmlElement('w:'+tag);item.set(qn('w:val'),val);lvl.append(item)
abstract.append(lvl)
numbering.insert(list(numbering).index(numbering.find(qn('w:num'))),abstract)
num=OxmlElement('w:num');num.set(qn('w:numId'),str(num_id))
aid=OxmlElement('w:abstractNumId');aid.set(qn('w:val'),str(abstract_id));num.append(aid);numbering.append(num)
np=OxmlElement('w:numPr')
for tag,val in [('ilvl','0'),('numId',str(num_id))]:
    item=OxmlElement('w:'+tag);item.set(qn('w:val'),val);np.append(item)
step.element.get_or_add_pPr().append(np)
code=doc.styles.add_style('Code Guide',1)
font(code,9,western='Consolas')
code.paragraph_format.line_spacing=1.0
code.paragraph_format.space_after=Pt(0)
code.paragraph_format.keep_with_next=True
code.paragraph_format.left_indent=Cm(0.25)
code.paragraph_format.right_indent=Cm(0.1)

footer=sec.footer.paragraphs[0]
footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=footer.add_run('第 ');r.font.size=Pt(9)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE')
footer._p.append(field)
footer.add_run(' 页').font.size=Pt(9)

def inline(p,text):
    for i,s in enumerate(re.split(r'\*\*(.*?)\*\*',text)):
        if s:
            r=p.add_run(s)
            if i%2:r.bold=True

def hyperlink(p,url):
    h=OxmlElement('w:hyperlink')
    h.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=OxmlElement('w:r');rp=OxmlElement('w:rPr')
    sz=OxmlElement('w:sz');sz.set(qn('w:val'),'18');rp.append(sz)
    color=OxmlElement('w:color');color.set(qn('w:val'),'1B4F72');rp.append(color)
    r.append(rp);t=OxmlElement('w:t');t.text=url;r.append(t);h.append(r);p._p.append(h)

def table(rows):
    t=doc.add_table(rows=1,cols=len(rows[0]))
    t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
    widths=[4.2,6.4,6.4] if len(rows[0])==3 else [17.0/len(rows[0])]*len(rows[0])
    for i,w in enumerate(widths):t.columns[i].width=Cm(w)
    for ridx,row in enumerate(rows):
        cells=t.rows[0].cells if ridx==0 else t.add_row().cells
        for i,txt in enumerate(row):
            c=cells[i];c.width=Cm(widths[i]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p=c.paragraphs[0];p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(3)
            p.paragraph_format.line_spacing=1.08
            r=p.add_run(txt);r.font.size=Pt(9.3);r.bold=ridx==0
            pr=c._tc.get_or_add_tcPr()
            margins=OxmlElement('w:tcMar')
            for side in ('top','left','bottom','right'):
                e=OxmlElement('w:'+side);e.set(qn('w:w'),'90');e.set(qn('w:type'),'dxa');margins.append(e)
            pr.insert_element_before(margins,'w:textDirection','w:tcFitText','w:vAlign','w:hideMark')
            b=OxmlElement('w:tcBorders')
            for side in ('top','left','bottom','right'):
                e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');b.append(e)
            pr.insert_element_before(b,'w:shd','w:tcMar','w:textDirection','w:tcFitText','w:vAlign','w:hideMark')
            if ridx==0:
                sh=OxmlElement('w:shd');sh.set(qn('w:val'),'clear');sh.set(qn('w:fill'),'DCE6F1')
                pr.insert_element_before(sh,'w:tcMar','w:textDirection','w:tcFitText','w:vAlign','w:hideMark')
        trpr=t.rows[ridx]._tr.get_or_add_trPr()
        cant=OxmlElement('w:cantSplit');trpr.append(cant)
        if ridx==0:
            repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)

lines=(ROOT/'guide.md').read_text(encoding='utf-8').splitlines()
i=0;first=True;page_break=False
while i<len(lines):
    line=lines[i];i+=1
    if not line.strip():continue
    if line=='---PAGE---':page_break=True;continue
    if line.startswith('```'):
        block=[]
        while i<len(lines) and not lines[i].startswith('```'):
            block.append(lines[i]);i+=1
        i+=1
        for j,l in enumerate(block):
            p=doc.add_paragraph(l,style='Code Guide')
            if j==len(block)-1:
                p.paragraph_format.keep_with_next=False
                p.paragraph_format.space_after=Pt(8)
        continue
    if line.startswith('|'):
        rows=[]
        while True:
            cells=[x.strip() for x in line.strip('|').split('|')]
            if not all(re.fullmatch(r':?-{3,}:?',x) for x in cells):
                rows.append(cells)
            if i>=len(lines) or not lines[i].startswith('|'):break
            line=lines[i];i+=1
        table(rows);continue
    if line.startswith('# '):
        p=doc.add_paragraph(line[2:],style='Title' if first else 'Heading 1')
        if page_break:p.paragraph_format.page_break_before=True
        page_break=False;first=False;continue
    if line.startswith('## '):
        match=re.match(r'^## 步骤 \d+ (.+)$',line)
        doc.add_paragraph(match.group(1) if match else line[3:],style='Guide Step' if match else 'Heading 2')
        continue
    if line.startswith('https://'):
        p=doc.add_paragraph();p.paragraph_format.space_after=Pt(5);hyperlink(p,line);continue
    if line.startswith('- '):
        p=doc.add_paragraph(style='List Bullet');inline(p,line[2:]);continue
    if re.match(r'^\d+\. ',line):
        p=doc.add_paragraph()
        p.paragraph_format.left_indent=Cm(.45)
        p.paragraph_format.first_line_indent=Cm(-.45)
        inline(p,line);continue
    p=doc.add_paragraph(style='Body Text');inline(p,line)

doc.core_properties.title='使用 Keil 搭建 GD32 模板工程完整流程'
doc.core_properties.subject='通用 Keil 搭建流程，以 GD32F503 说明文件、配置、编译和硬件验收'
doc.core_properties.author=''
doc.core_properties.keywords='Keil GD32 GD32F503 GD32F50x 模板工程 通用流程'
doc.save(OUT)
print(OUT)
print(f'Paragraphs: {len(doc.paragraphs)}; Tables: {len(doc.tables)}')

from pathlib import Path
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).parent
OUT = ROOT.parent / '使用Keil搭建GD32模板工程完整流程.docx'
doc = Document()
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
    widths=[5.0,5.8,6.2] if len(rows[0])==3 else [3.3,4.6,4.6,4.5]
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
            pr.append(margins)
            b=OxmlElement('w:tcBorders')
            for side in ('top','left','bottom','right'):
                e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');b.append(e)
            pr.append(b)
            if ridx==0:
                sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'DCE6F1');pr.append(sh)
        trpr=t.rows[ridx]._tr.get_or_add_trPr()
        cant=OxmlElement('w:cantSplit');trpr.append(cant)
        if ridx==0:
            repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
    doc.add_paragraph().paragraph_format.space_after=Pt(1)

lines=(ROOT/'guide.md').read_text(encoding='utf-8').splitlines()
i=0;first=True
while i<len(lines):
    line=lines[i];i+=1
    if not line.strip():continue
    if line=='---PAGE---':doc.add_page_break();continue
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
            rows.append([x.strip() for x in line.strip('|').split('|')])
            if i>=len(lines) or not lines[i].startswith('|'):break
            line=lines[i];i+=1
        table(rows);continue
    if line.startswith('# '):
        p=doc.add_paragraph(line[2:],style='Title' if first else 'Heading 1');first=False;continue
    if line.startswith('## '):doc.add_paragraph(line[3:],style='Heading 2');continue
    if line.startswith('https://'):
        p=doc.add_paragraph();p.paragraph_format.space_after=Pt(5);hyperlink(p,line);continue
    if line.startswith('- '):
        p=doc.add_paragraph(style='List Bullet');inline(p,line[2:]);continue
    if re.match(r'^\d+\. ',line):
        p=doc.add_paragraph()
        p.paragraph_format.left_indent=Cm(.45)
        p.paragraph_format.first_line_indent=Cm(-.45)
        inline(p,line);continue
    p=doc.add_paragraph();inline(p,line)

doc.core_properties.title='使用 Keil 搭建 GD32 模板工程完整流程'
doc.core_properties.subject='GD32E503RE 示例 安装 配置 编译 下载 验证与排错'
doc.core_properties.author=''
doc.core_properties.keywords='Keil GD32 GD32E503RE 模板工程 使用流程'
doc.save(OUT)
print(OUT)
print(f'Paragraphs: {len(doc.paragraphs)}; Tables: {len(doc.tables)}')

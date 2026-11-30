from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from docx import Document
import hashlib, json

root=Path(__file__).resolve().parents[1]
source=root/'Практическая работа №3 Баранов Денис Алексеевич.docx'
out=root/'.report12'
d=Document(source)
lines=[]
for i,p in enumerate(d.paragraphs):
    images=p._p.xpath('.//w:drawing')
    fields=p._p.xpath('.//w:instrText')
    lines.append(f'{i}: [{p.style.style_id}] {p.text}'+ (' [IMAGE]' if images else '') + (' [FIELD '+','.join(f.text for f in fields)+']' if fields else ''))
(out/'template-paragraphs.txt').write_text('\n'.join(lines),encoding='utf-8')
for i,s in enumerate(d.sections):
    print('SECTION',i, 'page',s.page_width.cm,s.page_height.cm,'margins',s.top_margin.cm,s.bottom_margin.cm,s.left_margin.cm,s.right_margin.cm,'header/footer',s.header_distance.cm,s.footer_distance.cm,'first',s.different_first_page_header_footer)
for name in ['Normal','Title','Heading 1','Heading 2','Caption']:
    try:
        s=d.styles[name]
        print('STYLE',name,s.element.xml)
    except KeyError: pass
with ZipFile(source) as z:
    inventory={n:{'size':len(z.read(n)),'sha256':hashlib.sha256(z.read(n)).hexdigest()} for n in z.namelist()}
    (out/'reference-parts.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
    print('extra parts', [n for n in z.namelist() if n.startswith(('word/header','word/footer','customXml'))])
print('SHA256',hashlib.sha256(source.read_bytes()).hexdigest())
print('\n'.join(lines))

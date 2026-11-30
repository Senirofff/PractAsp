from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree
import shutil,json,re
root=Path(__file__).resolve().parents[1]
p=root/'Практическая работа №12 Баранов Денис Алексеевич.docx'
shutil.copy2(p,root/'.report12/before-context-captions.docx')
with ZipFile(p) as z:parts={n:z.read(n) for n in z.namelist()}
xml=etree.fromstring(parts['word/document.xml'])
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
caps=[x for x in xml.xpath('//w:body/w:p',namespaces=ns)
      if re.match(r'^Рисунок\s+\d+\s*-', ''.join(x.xpath('.//w:t/text()',namespaces=ns)))]
assert len(caps)==18
titles=[re.sub(r'^Рисунок\s+\d+\s*-\s*','',''.join(x.xpath('.//w:t/text()',namespaces=ns))) for x in caps]
(root/'.report12/ui-caption-titles.json').write_text(json.dumps(titles,ensure_ascii=False),encoding='utf-8')
for x in caps:x.getparent().remove(x)
parts['word/document.xml']=etree.tostring(xml,encoding='UTF-8',xml_declaration=True,standalone=True)
with ZipFile(root/'.report12/ui-captions-work.docx','w',ZIP_DEFLATED) as z:
    for n,d in parts.items():z.writestr(n,d)
print('Prepared working copy with 18 figures and no captions')

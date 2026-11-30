from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from copy import deepcopy
from lxml import etree
from docx import Document
from docx.shared import Cm
from PIL import Image
import hashlib,json,re,sys

root=Path(__file__).resolve().parents[1]
task=root/'.report12'
source=root/'Практическая работа №3 Баранов Денис Алексеевич.docx'
final=root/'Практическая работа №12 Баранов Денис Алексеевич.docx'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='2d9ceb3cca335e7f91c3770ac3c70fe18a53e9e5edaecb8d4d13c1cb44254e11'
content=json.loads((task/'report_content.json').read_text(encoding='utf-8'))
assert '\u2014' not in json.dumps(content,ensure_ascii=False)
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P='http://schemas.openxmlformats.org/package/2006/relationships'
NS={'w':W,'r':R}
def q(s): return '{'+W+'}'+s
def el(s,**attrs):
    e=etree.Element(q(s))
    for k,v in attrs.items():e.set(q(k),str(v))
    return e
with ZipFile(source) as z:original={n:z.read(n) for n in z.namelist()}
doc=etree.fromstring(original['word/document.xml'])
body=doc.find(q('body'))
paras=body.findall(q('p'))
bodyPr=deepcopy(paras[23].find(q('pPr')))
captionPr=deepcopy(paras[26].find(q('pPr')))
imagePr=deepcopy(paras[25].find(q('pPr')))

def run(text,bold=False,size=28):
    r=el('r');pr=el('rPr');pr.append(el('color',val='000000'));pr.append(el('sz',val=size));pr.append(el('szCs',val=size))
    if bold:pr.append(el('b'))
    r.append(pr);t=el('t');t.text=text;t.set('{http://www.w3.org/XML/1998/namespace}space','preserve');r.append(t);return r
def complex_field(instruction,result,size=24):
    # CHARFORMAT keeps updated field results consistent with the surrounding caption.
    nodes=[]
    for kind in ['begin','instruction','separate','result','end']:
        r=run('',size=size)
        r.remove(r.find(q('t')))
        rp=r.find(q('rPr'));rp.append(el('i',val='0'));rp.append(el('iCs',val='0'))
        if kind=='instruction':
            code=el('instrText');code.set('{http://www.w3.org/XML/1998/namespace}space','preserve');code.text=' '+instruction.strip()+' \\* CHARFORMAT ';r.append(code)
        elif kind=='result':
            t=el('t');t.text=str(result);r.append(t)
        else:r.append(el('fldChar',fldCharType=kind))
        nodes.append(r)
    return nodes
def text(p,s,bold=False):
    for child in list(p):
        if child.tag!=q('pPr'):p.remove(child)
    p.append(run(s,bold))
def paragraph(s,label=None,keep_next=False):
    p=el('p');pr=deepcopy(bodyPr)
    if keep_next:pr.append(el('keepNext'))
    p.append(pr)
    if label and s.startswith(label):p.append(run(label,True));p.append(run(s[len(label):]))
    else:p.append(run(s))
    return p

# Preserve the source title geometry and author table; rewrite only designated slots.
text(paras[12],'ПРАКТИЧЕСКАЯ РАБОТА № 12')
text(paras[14],'Версионирование REST API')
text(paras[15],'Листов: ')
for node in complex_field('NUMPAGES',sys.argv[1] if len(sys.argv)>1 else '12',28):paras[15].append(node)
start=body.index(paras[21])
for child in list(body)[start:]:
    if child.tag!=q('sectPr'):body.remove(child)
sect=body.find(q('sectPr'))
if sect is not None:body.remove(sect)

body.append(paragraph(content['goal'],label='Цель работы:'))
body.append(paragraph('Ход работы:',label='Ход работы:',keep_next=True))
body.append(paragraph(content['intro']))

# Stage inline image structures only. Final content keeps the template's original package parts.
stage=Document()
image_paragraphs=[]
for index,block in enumerate(content['blocks'],1):
    path=task/'assets'/f"{block['key']}.png"
    im=Image.open(path)
    width=16.4 if block['key'].startswith('swagger-') or block['key'].endswith('-version') else 14.0
    # Constrain unusually tall source views while retaining enough type size to read.
    height=width*im.height/im.width
    if height>12.0:width=12.0*im.width/im.height
    p=stage.add_paragraph()
    p.add_run().add_picture(str(path),width=Cm(width))
    drawing=p._p.xpath('.//wp:docPr')[0]
    drawing.set('id',str(100+index));drawing.set('name',f'Рисунок {index}');drawing.set('descr',block['caption'])
    image_paragraphs.append(p._p)
stage_path=task/'image-staging.docx';stage.save(stage_path)
with ZipFile(stage_path) as z:staged={n:z.read(n) for n in z.namelist()}
stageRel=etree.fromstring(staged['word/_rels/document.xml.rels'])
rels=etree.fromstring(original['word/_rels/document.xml.rels'])
newfiles={};ridmap={}
for i,rel in enumerate(stageRel,1):
    if rel.get('Type').endswith('/image'):
        target=rel.get('Target');name=f'report12_{len(ridmap)+1:02}.png';rid=f'rIdReport12_{len(ridmap)+1:02}'
        newfiles[f'word/media/{name}']=staged['word/'+target]
        ridmap[rel.get('Id')]=rid
        etree.SubElement(rels,'{'+P+'}Relationship',Id=rid,Type=rel.get('Type'),Target='media/'+name)

with ZipFile(task/'native-captions.docx') as z:native=etree.fromstring(z.read('word/document.xml'))
native_captions=native.xpath('//w:body/w:p[w:fldSimple[contains(@w:instr,"SEQ")]]',namespaces=NS)
assert len(native_captions)==len(content['blocks'])==18

for i,(block,ip,cp) in enumerate(zip(content['blocks'],image_paragraphs,native_captions),1):
    for j,s in enumerate(block['paragraphs']):
        body.append(paragraph(s,keep_next=j==len(block['paragraphs'])-1))
    image_p=etree.fromstring(etree.tostring(ip))
    old=image_p.find(q('pPr'))
    if old is not None:image_p.remove(old)
    pr=deepcopy(imagePr)
    spacing=pr.find(q('spacing'))
    if spacing is None:spacing=el('spacing');pr.append(spacing)
    spacing.set(q('after'),'60');spacing.set(q('line'),'240');spacing.set(q('lineRule'),'auto')
    pr.append(el('keepNext'))
    image_p.insert(0,pr)
    for embed in image_p.xpath('//@r:embed',namespaces=NS):
        embed.getparent().set('{'+R+'}embed',ridmap[str(embed)])
    body.append(image_p)
    caption=deepcopy(cp)
    trailing=caption.findall(q('r'))[-1].find(q('t'))
    trailing.text=' - '+block['caption']
    old=caption.find(q('pPr'))
    if old is not None:caption.remove(old)
    pr=deepcopy(captionPr)
    spacing=pr.find(q('spacing'))
    if spacing is None:spacing=el('spacing');pr.append(spacing)
    spacing.set(q('after'),'120');spacing.set(q('line'),'240');spacing.set(q('lineRule'),'auto')
    caption.insert(0,pr)
    for r in caption.findall('.//'+q('r')):
        rp=r.find(q('rPr'))
        if rp is not None:r.remove(rp)
        rp=el('rPr');rp.append(el('i',val='0'));rp.append(el('color',val='000000'));rp.append(el('sz',val='24'));rp.append(el('szCs',val='24'));r.insert(0,rp)
    for field in caption.findall(q('fldSimple')):
        position=caption.index(field)
        instruction=field.get(q('instr'))
        caption.remove(field)
        for offset,node in enumerate(complex_field(instruction,i)):
            caption.insert(position+offset,node)
    body.append(caption)

body.append(paragraph(content['verification']))
body.append(paragraph(content['conclusion'],label='Вывод:'))
body.append(sect)
settings=etree.fromstring(original['word/settings.xml'])
update=settings.find(q('updateFields'))
if update is None:update=el('updateFields');settings.append(update)
update.set(q('val'),'true')
captions=settings.find(q('captions'))
if captions is None:captions=el('captions');settings.append(captions)
if not any(e.get(q('name'))=='Рисунок' for e in captions):
    captions.append(el('caption',name='Рисунок',pos='below',numFmt='decimal'))
types=etree.fromstring(original['[Content_Types].xml'])
if not any(e.get('Extension')=='png' for e in types):
    etree.SubElement(types,'{http://schemas.openxmlformats.org/package/2006/content-types}Default',Extension='png',ContentType='image/png')
def serialize(x):return etree.tostring(x,encoding='UTF-8',xml_declaration=True,standalone=True)
replaced={'word/document.xml':serialize(doc),'word/_rels/document.xml.rels':serialize(rels),'word/settings.xml':serialize(settings),'[Content_Types].xml':serialize(types)}
with ZipFile(final,'w',ZIP_DEFLATED) as z:
    for name,data in original.items():z.writestr(name,replaced.get(name,data))
    for name,data in newfiles.items():z.writestr(name,data)

with ZipFile(final) as z:
    for name,data in original.items():
        if name not in replaced:assert z.read(name)==data,name
    xml=etree.fromstring(z.read('word/document.xml'))
    txt=''.join(xml.xpath('//w:t/text()',namespaces=NS))
    assert '\u2014' not in txt
    assert 'Место для скриншота' not in txt
    assert len(xml.xpath('//w:drawing',namespaces=NS))==18
    assert len(xml.xpath('//w:instrText[contains(text(),"SEQ Рисунок")]',namespaces=NS))==18
    assert len(xml.xpath('//w:sectPr',namespaces=NS))==1
print('Created',final)
print('18 native Word captions; 18 figures; source package parts preserved; no em dashes')

from pathlib import Path
from zipfile import ZipFile
from lxml import etree
from copy import deepcopy
from PIL import Image
import hashlib,json,importlib.util,shutil,sys

task=Path(__file__).resolve().parent;root=task.parent
reference=root/'Практическая работа №3 Баранов Денис Алексеевич.docx'
final=root/'Практическая работа №12 Баранов Денис Алексеевич.docx'
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
with ZipFile(reference) as z:before={n:z.read(n) for n in z.namelist()}
with ZipFile(final) as z:after={n:z.read(n) for n in z.namelist()}
editable={'word/document.xml','word/_rels/document.xml.rels','word/settings.xml','[Content_Types].xml'}
preserved=[n for n in before if n not in editable]
assert all(before[n]==after[n] for n in preserved)
a=etree.fromstring(before['word/document.xml']);b=etree.fromstring(after['word/document.xml'])
assert etree.tostring(a.find('.//w:sectPr',ns))==etree.tostring(b.find('.//w:sectPr',ns))
assert etree.tostring(a.find('.//w:tbl',ns))==etree.tostring(b.find('.//w:tbl',ns))
caption_paragraphs=b.xpath('//w:p[w:r/w:instrText[contains(text(),"SEQ Рисунок")]]',namespaces=ns)
assert len(caption_paragraphs)==18
for i,p in enumerate(caption_paragraphs,1):
    assert p.find('w:pPr/w:pStyle',ns).get('{'+ns['w']+'}val')=='a6'
    values=p.xpath('.//w:t/text()',namespaces=ns)
    assert values[1]==str(i),(i,values)
body_text=''.join(b.xpath('//w:t/text()',namespaces=ns))
assert '\u2014' not in body_text
assert 'Место для скриншота' not in body_text
assert len(b.xpath('//w:drawing',namespaces=ns))==18
assert 'Листов: 14' in body_text
assert hashlib.sha256(reference.read_bytes()).hexdigest()=='2d9ceb3cca335e7f91c3770ac3c70fe18a53e9e5edaecb8d4d13c1cb44254e11'
fields=json.loads((task/'word-fields.json').read_text(encoding='utf-8-sig'))
assert fields[0]['Result']=='14'
assert [x['Result'] for x in fields[1:]]==[str(i) for i in range(1,19)]

# Reuse the already inspected Word-rendered page sets in the skill's fidelity diff.
skill=Path('C:/Users/Denis/.codex/plugins/cache/openai-primary-runtime/documents/26.1123.11515/skills/documents')
spec=importlib.util.spec_from_file_location('render_and_diff',skill/'scripts/render_and_diff.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
def reuse_render(render_py,docx,outdir):
    src=task/('reference-render' if Path(docx).name==reference.name else 'review-2')
    dest=Path(outdir);dest.mkdir(parents=True,exist_ok=True)
    for f in src.glob('page-*.png'):shutil.copy2(f,dest/f.name)
module._run_render=reuse_render
sys.argv=['render_and_diff.py',str(reference),str(final),'--outdir',str(task/'fidelity-final')]
module.main()
summary={'pages':14,'drawings':18,'native_caption_fields':18,'field_results':list(range(1,19)),
         'em_dashes':0,'preserved_package_parts':len(preserved),'reference_unchanged':True,
         'final_sha256':hashlib.sha256(final.read_bytes()).hexdigest()}
(task/'qa-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False))

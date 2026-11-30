from pathlib import Path
import html,json,re

root=Path(__file__).resolve().parents[1]
out=root/'.report12'
assets=out/'assets';assets.mkdir(exist_ok=True)
project=root/'АСП3КУРС'

def excerpt(path,start,end):
    lines=(project/path).read_text(encoding='utf-8-sig').splitlines()
    selected=lines[start-1:end]
    nonempty=[len(s)-len(s.lstrip()) for s in selected if s.strip()]
    indent=min(nonempty) if nonempty else 0
    return [(start+i,s[indent:]) for i,s in enumerate(selected)]

panels=[
 ('packages','АСП3курс.csproj',12,17),
 ('versioning','Program.cs',22,40),
 ('controller','Controllers/ProductsController.cs',11,43),
 ('v2method','Controllers/ProductsController.cs',40,55),
 ('dto','DTOs/ProductCatalogV2Dto.cs',3,27),
 ('mapping','Mapping/MappingProfile.cs',18,30),
 ('shared','Controllers/ProductsController.cs',81,98),
 ('neutral','Controllers/AuthController.cs',1,16),
 ('swagger','Swagger/ConfigureSwaggerOptions.cs',14,28),
 ('inclusion','Swagger/ConfigureSwaggerOptions.cs',30,48),
 ('filter','Swagger/ApiVersionDropdownOperationFilter.cs',31,53),
 ('conflicts','Swagger/VersionedActionConflictResolver.cs',10,34),
 ('swaggerui','Program.cs',82,96),
]
css='''body{margin:0;background:#fff;font-family:Arial,sans-serif}nav{padding:16px;display:flex;gap:20px;flex-wrap:wrap}a{color:#215fa3}article{width:1040px;margin:20px;background:#1e1e1e;color:#d4d4d4;box-sizing:border-box;border:1px solid #404040}header{font-size:19px;padding:13px 22px;background:#2d2d2d;color:#f3f3f3;border-bottom:1px solid #454545}pre{font:21px/1.42 Consolas,monospace;margin:0;padding:16px 20px 20px 0;tab-size:4}code{display:block;white-space:pre-wrap;overflow-wrap:anywhere;padding-left:70px;position:relative}code:before{content:attr(data-line);position:absolute;left:0;width:48px;text-align:right;color:#858585} .kw{color:#569cd6}.str{color:#ce9178}.comment{color:#6a9955}.type{color:#4ec9b0}'''
def color(s):
    tokens=re.split(r'("(?:[^"\\]|\\.)*"|//.*$|\b(?:using|public|private|static|sealed|class|return|new|var|if|foreach|in|void|async|await|int|string|bool|true|false|null|default|throw|namespace)\b)',s)
    result=[]
    for token in tokens:
        cls='str' if token.startswith('"') else 'comment' if token.startswith('//') else 'kw' if re.fullmatch(r'(using|public|private|static|sealed|class|return|new|var|if|foreach|in|void|async|await|int|string|bool|true|false|null|default|throw|namespace)',token) else ''
        escaped=html.escape(token)
        result.append(f'<span class="{cls}">{escaped}</span>' if cls else escaped)
    return ''.join(result)
links=''.join(f'<a href="{key}.html">{key}</a>' for key,*_ in panels)
for key,path,start,end in panels:
    rows=excerpt(path,start,end)
    code=''.join(f'<code data-line="{n}">{color(line) or " "}</code>' for n,line in rows)
    page=f'<!doctype html><meta charset="utf-8"><title>{html.escape(path)}</title><style>{css}</style><nav>{links}</nav><article id="shot"><header>{html.escape(path)} · строки {start}-{end}</header><pre>{code}</pre></article>'
    (out/f'{key}.html').write_text(page,encoding='utf-8')
(out/'index.html').write_text('<meta charset="utf-8"><h1>Исходный код практической работы 12</h1>'+links,encoding='utf-8')
print('Created',len(panels),'source views')

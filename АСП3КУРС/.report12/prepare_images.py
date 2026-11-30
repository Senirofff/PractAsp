from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json, math

p=Path(__file__).resolve().parent/'assets'
bounds=json.loads((p/'bounds.json').read_text())
for key,r in bounds.items():
    im=Image.open(p/f'{key}-full.jpg')
    box=(math.floor(r['x']),math.floor(r['y']),math.ceil(r['x']+r['width']),math.ceil(r['y']+r['height']))
    im.crop(box).save(p/f'{key}.png')

def crop(name,box,target=None):
    im=Image.open(p/f'{name}.jpg')
    box=(box[0],box[1],min(box[2],im.width),min(box[3],im.height))
    im.crop(box).save(p/f'{target or name}.png')
crop('swagger-parameters-full',(20,774,1245,1280),'swagger-parameters')
crop('swagger-v1-full',(35,1450,1230,2130),'swagger-v1')
crop('swagger-v2-full',(35,1450,1230,2165),'swagger-v2')
crop('v2-json-full',(0,0,850,650),'swagger-v2')
crop('swagger-v2-document-full',(0,0,1264,240),'swagger-v2-document')
crop('missing-version',(0,0,820,180))
crop('unsupported-version',(0,0,1200,180))

names=list(bounds)+['swagger-parameters','swagger-v1','swagger-v2','swagger-v2-document','missing-version','unsupported-version']
thumbs=[]
for name in names:
    im=Image.open(p/f'{name}.png'); im.thumbnail((380,410))
    card=Image.new('RGB',(410,450),'#eeeeee');card.paste(im,((410-im.width)//2,28))
    ImageDraw.Draw(card).text((10,6),name,fill='black'); thumbs.append(card)
sheet=Image.new('RGB',(410*4,450*math.ceil(len(thumbs)/4)),'white')
for i,im in enumerate(thumbs):sheet.paste(im,((i%4)*410,(i//4)*450))
sheet.save(p/'contact.png')
print('Prepared',len(names),'images')

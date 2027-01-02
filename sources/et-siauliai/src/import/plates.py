# The VAZ 2199 came with a Moscow number plate: paints a Lithuanian one over it (000 is never given out). Run once after imp.py.
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
d = os.path.dirname(os.path.abspath(__file__)) + '/../models/'
def plate():
    t = Image.new('RGB', (400, 84), (236, 236, 230)); p = ImageDraw.Draw(t); p.rectangle([0, 0, 399, 83], outline=(30, 30, 30), width=5); p.rectangle([5, 5, 44, 78], fill=(20, 50, 150)); p.text((14, 48), 'LT', font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf', 24), fill='white')
    p.text((70, 4), 'SIA  000', font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf', 74), fill=(20, 20, 20)); return t
T = plate(); rear = T.rotate(90, expand=True).transpose(Image.FLIP_LEFT_RIGHT); front = T.rotate(-90, expand=True).transpose(Image.FLIP_LEFT_RIGHT)   # the car's sheet is mirrored
f = d + 'x_vaz21990.jpg'; im = Image.open(f).convert('RGB'); k = im.width / 1024
for p, (a, b, c, e) in ((rear, (179, 580, 202, 683)), (front, (923, 583, 944, 685))): box = [round(v * k) for v in (a, b, c, e)]; im.paste(p.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), box[:2])
im.save(f, quality=92)
f = d + 'x_burnt_vaz21990.jpg'; im = Image.open(f).convert('RGB'); k = im.width / 1024
for a, b, c, e in ((176, 576, 204, 687), (921, 580, 946, 688)): box = [int(a * k), int(b * k), round(c * k) + 1, round(e * k) + 1]; im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(5)), box[:2])
im.save(f, quality=92)

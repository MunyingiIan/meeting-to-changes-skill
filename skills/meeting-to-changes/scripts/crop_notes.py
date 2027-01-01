"""Cut lines out of photos of handwritten notes.

Usage: python3 crop_notes.py crops.json <photo folder> <images folder>
crops.json: {"n_search": ["IMG_01.jpg", left, top, right, bottom], ...}
Coordinates are on the upright photo scaled to 1500 pixels wide.
Also writes crops-check.jpg beside crops.json: LOOK at it before using the crops.
HEIC photos: convert first (Mac: sips -s format jpeg in.heic --out out.jpg).
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageOps

spec, photos, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
pages, done = {}, []
for name, (photo, *box) in json.load(open(spec)).items():
    if photo not in pages:
        im = ImageOps.exif_transpose(Image.open(os.path.join(photos, photo))).convert("RGB")
        pages[photo] = im.resize((1500, round(im.height * 1500 / im.width)))
    im = pages[photo]
    l, t, r, b = box
    if not (0 <= l < r <= im.width and 0 <= t < b <= im.height):
        sys.exit(f"{name}: box {box} is outside {photo}, which is {im.size}")
    crop = im.crop(box)
    crop.save(os.path.join(out, name + ".jpg"), quality=88)
    done.append((name, crop))
sheet = Image.new("RGB", (1500, sum(c.height + 34 for _, c in done)), "white")
y = 0
for name, c in done:
    ImageDraw.Draw(sheet).text((8, y + 8), name, fill="red")
    sheet.paste(c, (0, y + 28)); y += c.height + 34
check = os.path.join(os.path.dirname(os.path.abspath(spec)), "crops-check.jpg")
sheet.save(check, quality=80)
print(f"{len(done)} crops. Look at {check}")

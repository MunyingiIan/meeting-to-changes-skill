"""Draw stand-in pictures so the example builds without real photos: python3 make_images.py <folder>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

out = Path(sys.argv[1]) / "images"
out.mkdir(parents=True, exist_ok=True)


def phone(name, lines, color):
    im = Image.new("RGB", (560, 1180), "#f6f6f9")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 560, 90), fill=color)
    for i, text in enumerate(lines):
        d.rounded_rectangle((30, 130 + i * 150, 530, 250 + i * 150), 18, fill="white", outline="#cccccc")
        d.text((54, 176 + i * 150), text, fill="black", font_size=28)
    im.save(out / f"{name}.jpg")


def note(name, text):
    im = Image.new("RGB", (1400, 130), "#e9edf5")
    d = ImageDraw.Draw(im)
    d.line((0, 110, 1400, 110), fill="#9fb0d0", width=3)
    d.text((40, 40), text, fill="#1d2b66", font_size=44)
    im.save(out / f"{name}.jpg")


phone("before_shop_1", ["Sunrise Bakery", "Cake photo", "Cake photo"], "#8a8fa8")
phone("before_shop_2", ["Cake photo", "Long text", "Long text"], "#8a8fa8")
phone("planned_shop", ["Sunrise Bakery, open", "Call    Chat", "Cakes"], "#3c448f")
phone("after_shop", ["Sunrise Bakery, open", "Call    Chat", "Cakes"], "#1f7a4d")
phone("before_search_1", ["lemon cake", "Nothing found"], "#8a8fa8")
phone("planned_search", ["lemon cake", "No lemon cake today", "Close: orange cake"], "#3c448f")
note("n_call", "- people should call from the shop page")
note("n_hours", "- show open hours!!")
note("n_blank", "- search must never be blank")

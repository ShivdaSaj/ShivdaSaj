#!/usr/bin/env python3
"""Turn an animated WebP or GIF logo into a grid of frames for a project card.

Usage: make_logo_sheet.py LOGO OUT.webp COLUMNS ROWS   (needs pillow)
"""
import sys

from PIL import Image

W = 216  # twice the size shown on the card

src, out, cols, rows = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
im = Image.open(src)
h = round(W * im.height / im.width)
sheet = Image.new("RGBA", (W * cols, h * rows))
total = cols * rows
for i in range(total):
    im.seek(i * im.n_frames // total)
    sheet.paste(im.convert("RGBA").resize((W, h), Image.LANCZOS), (i % cols * W, i // cols * h))
sheet.save(out, quality=72, method=6)
print(out, sheet.size, f"{total} frames")

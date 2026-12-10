"""Reusable test street for a two-axis camera sweep in GB Studio."""
from pathlib import Path
import json
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parents[1] / "native"
out.mkdir(exist_ok=True)
palette = ["#ffefce", "#e7ad63", "#638c8c", "#183142"]
cream, gold, teal, ink = palette
im = Image.new("RGB", (480, 304), teal)
d = ImageDraw.Draw(im)

# The street centre follows y = 272 - x/2, exactly the slope of the camera.
for x in range(im.width):
    y = 272 - x // 2
    for y0, y1, color in [(-52,-41,cream),(-40,-40,gold),(-39,-38,ink),(-37,20,ink),
                          (21,21,cream),(22,25,gold),(26,32,cream)]:
        d.line((x,y+y0,x,y+y1),fill=color)
    if x % 32 < 16:
        d.line((x,y-8,x,y-7),fill=gold)
    if x%32 in (0,1):
        d.line((x,y-51,x+4,y-41),fill=teal)
    if x%8==0:
        d.point((x,y+24), ink)
for x in range(-48,529,48):
    y = 272 - x//2
    # Banded drive cuts, survey pegs and v-grate provide high-contrast landmarks.
    d.polygon([(x,y-70),(x+11,y-75),(x+24,y-58),(x+12,y-53)],fill=cream)
    d.polygon([(x-10,y-78),(x+9,y-88),(x+20,y-80),(x+1,y-70)],fill=ink)
    d.polygon([(x-10,y-77),(x+1,y-69),(x+1,y-62),(x-10,y-70)],fill=gold)
    d.polygon([(x+2,y-69),(x+20,y-79),(x+20,y-71),(x+2,y-61)],fill=cream)
    d.line((x+8,y-69,x+8,y-65),fill=ink)
    for j in range(3):
        d.line((x+j*2,y-36-j,x+j*2+2,y-34-j),fill=teal)
    for j in range(2):
        ax=x+j*21; ay=272-ax//2
        d.line((ax,ay-46,ax,ay-51),fill=ink)
        d.line((ax-1,ay-51,ax+2,ay-53),fill=gold)
for x in range(0,480,12):
    for y in range((x%24)//4,304,12):
        if im.getpixel((x,y))==(99,140,140):
            d.point((x,y),ink)
im.save(out/"proof.png")
(out/"proof-pal.json").write_text(json.dumps([palette],indent=2)+"\n")

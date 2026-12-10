"""Draw Maple Morning's transparent OBJ art and emit paired native 2bpp cells.

Run with Python and Pillow. Each 8x16 cell has at most three visible colors.
The pixel positions are measured from the rider's rear tire contact, the
hazards' feet or the lowest edge of each item. Positive y points down.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import math

PROJECT = Path(__file__).resolve().parents[2]
HEADER = PROJECT / "plugins" / "maple_route" / "engine" / "include" / "maple_sprites.h"
REVIEW = PROJECT / "artwork" / "review" / "route-sprites.png"
TRANSPARENT = (0, 0, 0, 0)


def color(r, g, b):
    return tuple((v << 3) | (v >> 2) for v in (r, g, b)) + (255,)


ink = color(3, 4, 6)
ivory = color(31, 30, 24)
vermilion = color(29, 12, 6)
chrome = color(16, 22, 23)
honey = color(28, 18, 8)
teal = color(7, 18, 17)
green = color(17, 25, 11)
road = color(15, 18, 19)
PALETTES = [
    (TRANSPARENT, ink, vermilion, ivory),
    (TRANSPARENT, ink, chrome, ivory),
    (TRANSPARENT, ink, honey, ivory),
    (TRANSPARENT, ink, teal, ivory),
    (TRANSPARENT, ink, green, ivory),
]


class Cel:
    def __init__(self, x, y, width, height):
        self.origin = x, y
        self.image = Image.new("RGBA", (width, height), TRANSPARENT)
        self.draw = ImageDraw.Draw(self.image)

    def point(self, x, y):
        return x - self.origin[0], y - self.origin[1]

    def line(self, coords, fill, width=1):
        self.draw.line([self.point(*p) for p in coords], fill, width=width)

    def polygon(self, coords, fill, outline=None):
        self.draw.polygon([self.point(*p) for p in coords], fill, outline=outline)

    def dot(self, x, y, fill):
        self.draw.point(self.point(x, y), fill=fill)

    def ellipse(self, x1, y1, x2, y2, fill, outline=None):
        self.draw.ellipse([self.point(x1, y1), self.point(x2, y2)], fill, outline)


def rider(pedal, throwing=None):
    s = Cel(-11, -36, 24, 48)
    # The stepped tires lean forward with the street's vanishing direction.
    # Each wheel's center is transparent, so the lane markings show through.
    def wheel(x, y):
        def points(coords):
            return [(x + a, y + b) for a, b in coords]
        s.polygon(points([(-4, 1), (-4, -2), (-1, -6), (2, -7), (4, -5),
                          (4, -1), (2, 3), (-1, 5), (-3, 5)]), ink)
        s.polygon(points([(-3, 1), (-2, -2), (0, -5), (2, -6), (3, -4),
                          (3, -1), (1, 2), (-1, 4), (-2, 4)]), TRANSPARENT)
        s.line(points([(-3, 1), (-2, -2), (0, -5), (2, -6)]), chrome)
        s.line(points([(-2, 3), (0, 0), (2, -4)] if pedal == 0 else
                      [(-3, 0), (0, 0), (3, -1)]), chrome)
        s.dot(x, y, ivory)

    wheel(-7, -5)
    wheel(8, -12)
    s.line([(-7, -5), (-4, -15), (1, -8), (-7, -5)], ivory)
    s.line([(-4, -15), (5, -21), (1, -8)], ivory)
    s.line([(5, -21), (8, -12)], ink, 2)
    s.line([(-5, -16), (-6, -18), (-9, -17)], ink, 2)
    s.line([(6, -19), (5, -22), (8, -23)], ivory)
    if pedal:
        s.line([(-4, -18), (-1, -14), (0, -9), (2, -9)], ink, 3)
        s.line([(-1, -13), (0, -10)], chrome)
        s.line([(-6, -19), (1, -20), (3, -17), (1, -15)], ink, 3)
        s.line([(3, -18), (2, -16), (1, -16)], ivory)
        s.line([(1, -15), (4, -15)], ink)
    else:
        s.line([(-4, -18), (1, -17), (4, -13), (6, -14)], ink, 3)
        s.line([(2, -15), (4, -13)], ivory)
        s.line([(-6, -19), (-6, -15), (-7, -12), (-5, -9)], ink, 3)
        s.line([(-7, -13), (-6, -11), (-5, -9)], ivory)
        s.line([(-5, -8), (-2, -8)], ink, 2)
    # Upper body shares the approved tilted cap, burnt-orange jersey and
    # off-white cross-body pouch. Bob just one native pixel between strokes.
    bob = -pedal
    def raised(points): return [(x, y+bob) for x, y in points]
    s.polygon(raised([(-8,-18),(-7,-24),(-4,-27),(0,-28),(3,-25),
                      (1,-21),(-3,-19),(-3,-17)]), vermilion, ink)
    s.line(raised([(1,-24),(3,-22),(6,-23)]), ivory, 2)
    s.line(raised([(0,-26),(-5,-20),(-7,-19)]), ivory)
    s.polygon(raised([(-9,-22),(-6,-23),(-2,-21),(-3,-18),
                      (-8,-17),(-10,-18)]), ivory, ink)
    s.line(raised([(-8,-20),(-6,-21),(-4,-20)]), ivory)
    # The far hand holds the bars. The near sleeve and open throwing hand
    # read against the street in the same three OBJ columns as the pedal poses.
    if throwing == "release":
        s.line(raised([(-3,-25),(-6,-26),(-9,-29),(-10,-31)]),ink,4)
        s.line(raised([(-6,-26),(-8,-28),(-10,-30)]),ivory,2)
        s.dot(-10,-32+bob,ivory)
        s.line(raised([(-3,-25),(-5,-26)]),vermilion,3)
    elif throwing == "follow":
        s.line(raised([(-3,-25),(-6,-25),(-8,-24),(-10,-26)]),ink,4)
        s.line(raised([(-6,-25),(-8,-24),(-10,-26)]),ivory,2)
        s.line(raised([(-3,-25),(-5,-25)]),vermilion,3)
    s.polygon(raised([(-4,-30),(-2,-33),(2,-33),(4,-30),(5,-28),
                      (3,-26),(0,-25),(-3,-27)]), ink)
    s.polygon(raised([(0,-30),(3,-30),(4,-29),(5,-28),(4,-27),
                      (2,-27),(2,-26),(0,-27)]), ivory)
    s.polygon(raised([(-4,-30),(-4,-32),(-2,-34),(1,-34),(3,-32),
                      (6,-32),(6,-31),(2,-30)]), vermilion, ink)
    s.line(raised([(-3,-32),(-2,-33),(1,-33),(2,-32)]), vermilion, 2)
    s.dot(3, -29+bob, ink)
    return s


def dog(leap):
    s = Cel(-11,-16,24,16)
    # A hound dashing toward the curb. The silhouette has an upturned tail,
    # blocky muzzle, a long ear and two separate sets of feet.
    b = -leap
    def pts(points): return [(x, y+b) for x,y in points]
    def leg(points):
        s.line(points, ink, 2)
        s.dot(*points[-1], ivory)
    if leap:
        leg([(-3,-5),(-7,-5),(-10,-4)])
        leg([(-1,-5),(-4,-3),(-7,-2)])
        leg([(5,-5),(7,-3),(10,-3)])
        leg([(4,-5),(6,-2),(8,-1)])
    else:
        leg([(-4,-5),(-4,-2),(-6,0)])
        leg([(-1,-5),(-1,-3),(1,-1)])
        leg([(5,-5),(3,-3),(2,0)])
        leg([(6,-6),(8,-3),(8,-1)])
    s.line(pts([(5,-6),(8,-8),(10,-13),(11,-14)]), ink, 3)
    s.line(pts([(6,-7),(9,-9),(10,-12)]), honey)
    s.line(pts([(10,-13),(11,-14)]), ivory,2)
    s.polygon(pts([(-7,-8),(-4,-10),(1,-10),(5,-9),(7,-7),(6,-4),
                   (2,-4),(0,-5),(-3,-4),(-6,-6)]), honey, ink)
    s.line(pts([(-2,-9),(2,-9),(4,-8)]),ink,2)
    s.line(pts([(-2,-5),(1,-5)]),ivory)
    s.polygon(pts([(-10,-10),(-8,-11),(-7,-14),(-3,-14),(-1,-12),(-1,-9),
                   (-4,-7),(-9,-7),(-11,-8)]), honey, ink)
    s.line(pts([(-6,-13),(-4,-11),(-4,-8)]), ink, 2)
    s.line(pts([(-10,-8),(-7,-8)]), ivory)
    s.dot(-8,-11+b,ivory)
    return s


def driveway_dog(pose):
    """The same tan hound, viewed from the driveway, facing out into the road."""
    s = Cel(-12,-15,24,16)
    # The crouch keeps the rump high, drops the muzzle and stretches both
    # forepaws along the pavement. The running feet open on the next beat.
    shapes = {
        "alert":  (-9,-6, -13, [(-9,-12),(-10,-9),(-6,-7)],
                   [[(-5,-6),(-6,-3),(-7,-1)],[(-2,-5),(-2,-2),(-1,0)],
                    [(3,-6),(3,-3),(2,-1)],[(5,-6),(5,-2),(6,0)]]),
        "crouch": (-9,-4, -8,  [(-11,-7),(-9,-6),(-6,-7)],
                   [[(-5,-6),(-7,-3),(-5,-1)],[(-2,-5),(-4,-3),(-2,-1)],
                    [(3,-4),(5,-2),(8,-2)],[(5,-4),(7,0),(10,0)]]),
        "bound":  (-10,-8, -12,[(-11,-11),(-9,-9),(-6,-8)],
                   [[(-5,-7),(-8,-6),(-11,-5)],[(-2,-6),(-5,-4),(-8,-3)],
                    [(3,-7),(6,-4),(8,-3)],[(5,-7),(8,-3),(10,-2)]]),
        "stride": (-8,-6, -11, [(-10,-13),(-9,-10),(-6,-6)],
                   [[(-5,-5),(-5,-2),(-3,-1)],[(-2,-4),(0,-2),(1,-1)],
                    [(4,-6),(2,-3),(1,0)],[(5,-5),(5,-2),(7,0)]]),
    }
    rump, chest, head, tail, legs = shapes[pose]
    for leg in legs:
        s.line(leg,ink,2)
        s.dot(*leg[-1],ivory)
    s.line(tail,ink,3)
    s.line(tail,honey)
    s.dot(*tail[0],ivory)
    s.polygon([(-8,rump+2),(-5,rump),(-1,rump),(3,chest-2),(6,chest),
               (5,chest+3),(2,chest+3),(-1,rump+5),(-5,rump+5),(-7,rump+4)],honey,ink)
    s.line([(-4,rump+1),(-1,rump+1),(1,chest-1)],ink)
    s.line([(0,chest+2),(3,chest+2)],ivory)
    s.polygon([(2,head+2),(3,head),(6,head),(8,head+2),(8,head+3),
               (11,head+4),(10,head+6),(6,head+6),(4,head+5),(2,head+4)],honey,ink)
    s.line([(4,head+1),(3,head+3),(3,head+5)],ink,2)
    s.dot(7,head+2,ink)
    s.line([(7,head+5),(9,head+5)],ivory)
    s.dot(10,head+4,ink)
    return s


def walker(step):
    s = Cel(-8,-25,16,32)
    # A bespectacled neighbor with a teal cardigan and a square grocery bag.
    foot, other = ((-5, 4) if step == 0 else (-2, 1))
    s.line([(-3,-9),(-3,-5),(foot,-1)],ink,3)
    s.line([(0,-9),(2,-5),(other,-2)],ink,3)
    s.line([(foot-1,0),(foot+1,0)],ivory)
    s.line([(other-1,-1),(other+1,-1)],ivory)
    b = step
    def pts(points): return [(x,y+b) for x,y in points]
    s.polygon(pts([(-5,-17),(-2,-19),(1,-19),(3,-16),(3,-10),
                   (1,-8),(-4,-8),(-6,-10)]),teal,ink)
    s.line(pts([(-2,-17),(-1,-14),(0,-17)]),ivory)
    s.line(pts([(-1,-12),(-1,-10)]),ivory)
    s.polygon(pts([(-5,-21),(-3,-24),(0,-24),(2,-22),(2,-19),
                   (0,-17),(-3,-18),(-4,-19),(-6,-19)]),ivory,ink)
    s.line(pts([(-4,-22),(-2,-23),(0,-23),(1,-21)]),ink,2)
    s.line(pts([(-5,-21),(-2,-21)]),ink)
    s.line(pts([(1,-15),(3,-12),(4,-13)]),ivory,2)
    s.line(pts([(4,-12),(4,-14),(6,-14),(6,-12)]),ink)
    s.polygon(pts([(3,-12),(7,-12),(7,-6),(2,-6)]),ivory,ink)
    s.line(pts([(4,-9),(6,-9)]),teal)
    return s


def paper(turn):
    s = Cel(-4,-8,8,16)
    if turn == 2:
        # The rolled end catches light as the broadsheet tumbles end over end.
        s.polygon([(-2,-7),(1,-7),(2,-5),(1,-1),(-1,0),(-3,-2)],ivory,ink)
        s.line([(-1,-5),(1,-5)],chrome)
    elif turn == 3:
        s.polygon([(-3,-2),(-2,-4),(1,-6),(3,-5),(2,-3),(-1,-1)],ink)
        s.line([(-2,-3),(1,-5),(2,-5)],ivory)
    elif turn == 1:
        s.polygon([(-4,-2),(-3,-5),(2,-7),(3,-6),(3,-3),(-1,0),(-3,0)],ivory,ink)
        s.line([(-1,-5),(1,-3)],chrome)
        s.dot(2,-5,ivory)
    else:
        s.polygon([(-4,-5),(-3,-7),(3,-5),(3,-2),(2,-1),(-3,-3)],ivory,ink)
        s.line([(-2,-5),(1,-4)],ivory)
        s.line([(0,-5),(-1,-3)],chrome)
    return s


def landing(bounce):
    s = Cel(-4,-8,8,16)
    # A harmless landing gets a little paper and two flecks of dust.
    s.polygon([(-4,-2),(1,-4),(3,-3),(2,-1),(-3,0)],ivory,ink)
    s.line([(-2,-2),(0,-3)],ivory)
    if bounce:
        s.dot(-4,-5,ivory)
        s.line([(2,-5),(3,-6)],chrome)
    return s


def points_badge(text):
    # A dark keyline keeps the same 5-pixel figures legible over roofs,
    # porch lights and pavement. Two 8x16 cells cover the whole badge.
    glyphs = {
        "+": ("000","010","111","010","000"),
        "-": ("000","000","111","000","000"),
        "1": ("01","11","01","01","01"),
        "5": ("111","100","110","001","110"),
        "0": ("111","101","101","101","111"),
        "7": ("111","001","010","010","010"),
    }
    s = Cel(-8,-8,16,16)
    width = sum(len(glyphs[c][0])+1 for c in text)-1
    x = -(width//2)
    pixels = []
    for c in text:
        tint = {"+":green, "-":vermilion}.get(c,ivory)
        for row, bits in enumerate(glyphs[c]):
            for col, bit in enumerate(bits):
                if bit == "1":
                    pixels.append((x+col,row-6,tint))
        x += len(glyphs[c][0])+1
    for x,y,_ in pixels:
        s.draw.rectangle([s.point(x-1,y-1),s.point(x+1,y+1)],fill=ink)
    for x,y,tint in pixels:
        s.dot(x,y,tint)
    return s


def trash_can():
    s = Cel(-7,-16,16,16)
    s.ellipse(-6,-3,5,0,ink)
    s.polygon([(-6,-12),(5,-12),(4,-2),(2,-1),(-3,-1),(-5,-3)],teal,ink)
    s.line([(-4,-11),(-3,-3)],ivory)
    s.line([(-1,-10),(-1,-3)],ink)
    s.line([(2,-10),(1,-3)],ink)
    s.ellipse(-7,-14,6,-10,teal,ink)
    s.line([(-5,-13),(-2,-14),(2,-14)],ivory)
    s.line([(-2,-14),(-2,-15),(1,-15),(2,-14)],ink)
    return s


def refill():
    s = Cel(-7,-13,16,16)
    s.polygon([(-7,-6),(-1,-11),(5,-10),(7,-7),(7,-3),(0,0),(-6,-2)],ivory,ink)
    s.line([(-6,-6),(0,-3),(7,-6)],ink)
    s.line([(-4,-3),(0,-1),(6,-4)],ink)
    s.line([(2,-10),(4,-9),(-3,-4),(-3,-2)],vermilion,2)
    s.line([(-4,-8),(-1,-7)],ink)
    s.line([(2,-4),(5,-5)],ink)
    return s


def indicator(success):
    s = Cel(-6,-16,16,16)
    if success:
        p=[(-5,-10),(0,-15),(6,-12),(7,-6),(2,-2),(-3,-3),(-5,-6)]
        s.polygon(p,green,ink)
        s.line([(-3,-9),(-1,-7),(4,-12)],ink,3)
        s.line([(-3,-9),(-1,-7),(4,-12)],ivory)
    else:
        s.polygon([(-6,-6),(-3,-9),(-6,-12),(-2,-12),(-1,-16),(1,-12),
                   (6,-15),(4,-10),(8,-9),(4,-7),(6,-3),(1,-4),(-2,0),(-3,-5)],
                  honey,ink)
        s.line([(-1,-10),(1,-11),(2,-9),(0,-6),(-2,-7)],ivory,2)
    return s


def build():
    cels = [("RIDER_0", rider(0)), ("RIDER_1", rider(1)),
            ("PAPER_0", paper(0)), ("PAPER_1", paper(1)),
            ("DOG_0", dog(0)), ("DOG_1", dog(1)),
            ("WALKER_0", walker(0)), ("WALKER_1", walker(1)),
            ("BIN", trash_can()), ("REFILL", refill()),
            ("HIT", indicator(False)), ("SUCCESS", indicator(True)),
            ("RELEASE", rider(0,"release")), ("FOLLOW", rider(1,"follow")),
            ("PAPER_END", paper(2)), ("PAPER_EDGE", paper(3)),
            ("LAND_BOUNCE", landing(True)), ("LANDED", landing(False)),
            ("BOX_POINTS", points_badge("+150")), ("PORCH_POINTS", points_badge("+100")),
            ("DAMAGE_POINTS", points_badge("-75")),
            ("DOG_ALERT", driveway_dog("alert")), ("DOG_CROUCH", driveway_dog("crouch")),
            ("DOG_BOUND", driveway_dog("bound")), ("DOG_STRIDE", driveway_dog("stride"))]
    tiles = bytearray()
    offsets = {}
    poses = []
    previews = []
    for name, cel in cels:
        visible = Image.new("RGBA", cel.image.size)
        parts = []
        for y in range(0, cel.image.height, 16):
            for x in range(0, cel.image.width, 8):
                cell = cel.image.crop((x,y,x+8,y+16))
                counts = cell.getcolors()
                if len(counts)==1 and counts[0][1]==TRANSPARENT:
                    continue
                def match(palette):
                    def distance(c,p):
                        return sum(w*(a-b)**2 for w,a,b in zip((.25,.6,.15),c,p))
                    mapping = {c:min(range(1,4),key=lambda i:distance(c,palette[i]))
                               if c[3] else 0 for _,c in counts}
                    error = sum(n*distance(c,palette[mapping[c]]) for n,c in counts if c[3])
                    return error,mapping
                _, slot, mapping = min((match(p)[0],j,match(p)[1]) for j,p in enumerate(PALETTES))
                palette = PALETTES[slot]
                pattern = bytearray()
                pix = cell.load()
                for row in range(16):
                    line = [mapping[pix[col,row]] for col in range(8)]
                    for plane in range(2):
                        pattern.append(sum(((val>>plane)&1)<<(7-col) for col,val in enumerate(line)))
                    for col,val in enumerate(line):
                        visible.putpixel((x+col,y+row),palette[val])
                key = bytes(pattern)
                if key not in offsets:
                    offsets[key] = len(tiles)//16
                    tiles.extend(key)
                parts.append((x+cel.origin[0], y+cel.origin[1], offsets[key],slot))
        poses.append((name,parts))
        previews.append(visible)
    tile_count = len(tiles)//16
    # Bank 0 from $8800 upwards is shared with GB Studio's background tiles.
    assert tile_count <= 128
    assert all(t%2==0 and t+1<tile_count and pal<len(PALETTES)
               for _,parts in poses for _,_,t,pal in parts)
    for _, parts in poses:
        assert max(sum(dy<=line<dy+16 for _,dy,_,_ in parts) for line in range(-48,16)) <= 3
    h = ["/* Generated by artwork/source/route_sprites.py. Original Maple Morning OBJ art. */",
         "#ifndef MAPLE_SPRITES_H", "#define MAPLE_SPRITES_H", "#include <gb/cgb.h>",
         "#include <stdint.h>", "",
         "typedef struct maple_piece_t { int8_t dx, dy; uint8_t tile, attr; } maple_piece_t;",
         "typedef struct maple_image_t { uint8_t count; const maple_piece_t *pieces; } maple_image_t;",
         f"#define MAPLE_TILE_COUNT {tile_count}u",f"#define MAPLE_OBJ_PALETTES {len(PALETTES)}u",
         "enum maple_pose_id { "+", ".join("MAPLE_"+n for n,_ in poses)+" };",
         "static const uint16_t maple_obj_colors[] = {"]
    for palette in PALETTES:
        h.append("    "+", ".join("RGB(%d,%d,%d)"%tuple(v>>3 for v in c[:3]) for c in palette)+",")
    h+=["};", "static const uint8_t maple_tile_data[] = {"]
    for pos in range(0,len(tiles),16):
        h.append("    "+", ".join(f"0x{v:02x}" for v in tiles[pos:pos+16])+",")
    h+=["};",""]
    for name,parts in poses:
        h.append("static const maple_piece_t maple_%s[] = {"%name.lower())
        h.extend("    {%d, %d, %d, %d},"%p for p in parts)
        h.append("};")
    h.append("static const maple_image_t maple_images[] = {")
    for name,parts in poses:
        h.append(f"    {{{len(parts)}, maple_{name.lower()}}},")
    h+=["};","#endif",""]
    HEADER.parent.mkdir(parents=True,exist_ok=True)
    HEADER.write_text("\n".join(h))
    sheet = Image.new("RGBA",(6*40,((len(cels)+5)//6)*53),road)
    for i,v in enumerate(previews):
        x=40*(i%6)+20
        y=53*(i//6)+40
        c=cels[i][1]
        sheet.alpha_composite(v,(x+c.origin[0],y+c.origin[1]))
    REVIEW.parent.mkdir(parents=True,exist_ok=True)
    sheet.convert("RGB").save(REVIEW)
    print(f"{tile_count} 8x8 tiles; {len(offsets)} unique pairs; {len(poses)} poses")
    print({n:len(p) for n,p in poses})


if __name__ == "__main__":
    build()

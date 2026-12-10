"""Paint the two evening routes from the landmarks in the approved art studies.

Uses their original pixel drawing functions on a world-sized canvas. The road
projection, target file format and 252-tile export budget are shared with Maple.
Run from any directory with Python, Pillow and NumPy.
"""
import random

from PIL import Image, ImageDraw

import blue
import route_street as street
import sunset


FLAG = street.gbc(31, 9, 6)
SUNSET = "route_sunset"
BLUE = "route_blue"
NAMES = {SUNSET: "Sunset Palms", BLUE: "Blue Hour"}
CLOSED = {SUNSET: (2, 7), BLUE: (4, 6)}
CARS = {SUNSET: (290, 802), BLUE: (418, 930)}
LOT_X = tuple(range(18, street.W + 64, 128))


def layout(key):
    lots = [
        dict(lot=i, subscriber=i not in CLOSED[key],
             mailbox=dict(x=x, lane=-16), porch=dict(x=x-18, lane=-29))
        for i, x in enumerate(LOT_X) if 1 <= i <= 8
    ]
    cars = [dict(x=x, lane=47, halfWidth=13, halfLane=4) for x in CARS[key]]
    return dict(worldWidth=street.W, worldHeight=street.H, curbIntercept=626,
                lots=lots, parkedCars=cars)


def patch(draw, u, v, width, depth, color):
    draw.polygon([street.pt(u, v), street.pt(u+width, v),
                  street.pt(u+width, v+depth), street.pt(u, v+depth)], fill=color)


def street_surface(draw, key):
    if key == SUNSET:
        ink, road, edge, slab, seam, verge = (sunset.wine, sunset.road, sunset.salmon,
                                               sunset.sand, sunset.salmon, sunset.jade)
        center = sunset.sand
    else:
        ink, road, edge, slab, seam, verge = (blue.INK, blue.ROAD, blue.LILAC,
                                               blue.SLATE, blue.BLUE, blue.PINE)
        center = blue.SLATE
    for v, depth, color in [(-17, 17, verge), (-14, 13, slab), (-1, 2, edge),
                             (1, 54, road), (1, 2, ink), (54, 2, ink),
                             (56, 8, slab), (56, 1, edge), (64, 2, verge)]:
        patch(draw, -320, v, 1900, depth, color)
    for u in range(-64, street.W+64, 24):
        for v in (-13, 58):
            draw.line((street.pt(u,v), street.pt(u, v+8)), fill=seam)
    for u in range(-64, street.W + 64, 48):
        patch(draw, u, 32, 13, 1.3, center)
    for x in LOT_X:
        patch(draw, x + 71, 3, 10, 3, ink)
        for k in (1, 3, 5, 7):
            draw.line((street.pt(x+71+k,3),street.pt(x+71+k,5)),fill=road)


def mailbox(draw, x, subscribed, key):
    y = street.curb(x) - 4
    if key == SUNSET:
        ink, shade, medium, light = sunset.ink, sunset.pine, sunset.aqua, sunset.sand
    else:
        ink, shade, medium, light = blue.INK, blue.PINE, blue.LEAF, blue.MINT
    draw.line([(x-1,y),(x+8,y-3)],fill=shade,width=2)
    draw.rectangle((x-1,y-12,x+1,y), fill=ink)
    draw.line([(x-1,y-9), (x-1,y-1)], fill=medium)
    draw.polygon([(x-6,y-9),(x-6,y-14),(x-4,y-16),(x+3,y-18),
                  (x+6,y-16),(x+6,y-11),(x,y-8)],fill=ink)
    draw.polygon([(x-4,y-14),(x-3,y-15),(x+3,y-17),(x+5,y-16),
                  (x+5,y-12),(x-1,y-9),(x-4,y-10)],fill=medium)
    draw.line([(x-5,y-13),(x-3,y-15),(x+3,y-17)],fill=light)
    draw.line([(x-1,y-10),(x-1,y-14)],fill=ink)
    if subscribed:
        draw.rectangle((x+2,y-24,x+3,y-14),fill=ink)
        draw.rectangle((x+3,y-24,x+8,y-19),fill=ink)
        draw.rectangle((x+3,y-23,x+7,y-20),fill=FLAG)
        draw.line([(x+2,y-22),(x+2,y-15)],fill=FLAG)
    else:
        draw.polygon([(x-6,y-14),(x-1,y-15),(x-1,y-9),(x-6,y-8)],fill=ink)
        draw.line([(x-5,y-13),(x-2,y-10)],fill=light)
        draw.line([(x-2,y-13),(x-5,y-10)],fill=light)


def sunset_palms():
    s = sunset
    image = Image.new("RGB", (street.W, street.H), s.mint)
    draw = ImageDraw.Draw(image)
    s.d, s.shift = draw, 0
    street_surface(draw, SUNSET)
    # Repeated breezeblock wall, with a pale upper lip and staggered vents.
    for v, ht, color in [(-80, 8, s.jade), (-77, 6, s.salmon), (-77, 1, s.sand)]:
        patch(draw, -320, v, 1900, ht, color)
    for u in range(-128, street.W+128, 12):
        patch(draw, u, -75, 4, 2, s.brick)
    for i, x in enumerate(LOT_X):
        for width, v, depth, color in [(18,-62,62,s.sand),(8,-40,27,s.sand)]:
            patch(draw, x+53 if width==18 else x+4, v, width, depth, color)
        for v in range(-53, -2, 7):
            draw.line([street.pt(x+54,v), street.pt(x+70,v)],fill=s.salmon)
        for v in (-27,-20):
            draw.line([street.pt(x+4,v), street.pt(x+12,v)],fill=s.salmon)
        s.palm(x+40,street.curb(x+40)-81,39,-5)
        # Place the illustrated front doorstep at the route's porch target.
        s.bungalow(street.pt(x+1,-57),69,25, main=i not in CLOSED[SUNSET])
        s.plant(x-32,street.curb(x-32)-21)
        s.plant(x-26,street.curb(x-26)-21)
        s.palm(x+53,street.curb(x+53)-20,44,-5)
        if i%3==1:
            s.palm(x+68,street.curb(x+68)-23,32,4)
        for offset in (27, 38):
            bx=x+offset
            s.plant(bx,street.curb(bx)+72)
    for x in CARS[SUNSET]:
        s.coupe(street.pt(x-61,42))
    palettes = [
        [s.ink,s.wine,s.brick,s.salmon], [s.wine,s.brick,s.salmon,s.sand],
        [s.ink,s.pine,s.aqua,s.sand], [s.pine,s.jade,s.mint,s.sand],
        [s.ink,s.wine,s.road,s.sand], [s.ink,FLAG,s.mint,s.sand],
        [s.wine,s.road,s.salmon,s.sand],
    ]
    return image, palettes


def blue_hour():
    b = blue
    image = Image.new("RGB", (street.W, street.H), b.PINE)
    draw = ImageDraw.Draw(image)
    b.d = draw
    street_surface(draw, BLUE)
    for x in LOT_X:
        # A low granite garden wall stepping down toward the houses.
        patch(draw,x-8,-78,120,6,b.BLUE)
        patch(draw,x-8,-79,120,2,b.SLATE)
    for i,x in enumerate(LOT_X):
        # Use local coordinates from the approved study so its turret, window
        # lights and front stairs keep their authored relationships.
        def house_projection(t,v,z=0, origin=x):
            return street.pt(origin-24+t-62,-v,z)
        b.iso = house_projection
        b.rng = random.Random(716)
        patch(draw,x+51,-60,18,59,b.BLUE)
        for v in (-48,-30,-11):
            draw.line([street.pt(x+51,v),street.pt(x+68,v)], fill=b.SLATE)
        # Detached and attached pairs alternate. The column bays and roof
        # cornices repeat on tile boundaries, which preserves the small details.
        if i%2==0:
            b.house(109,35,40,44,True,False)
        b.house(62,32,44,46,i%2==1, True)
        b.hedge(62,17,5)
        b.streetlamp(122,6)
        if i%2:
            bx=x+46
            b.elm(bx,street.curb(bx)-25)
        for off in (49, 58, 70):
            bx=x+off
            draw.line([(bx,street.curb(bx)+73),(bx+2,street.curb(bx)+72)],fill=b.LEAF)
    b.iso = lambda t,v,z=0: street.pt(t,-v,z)
    for x in CARS[BLUE]:
        b.wagon(x-58,-50)
    palettes = [
        [b.INK,b.ROAD,b.BLUE,b.SLATE], [b.INK,b.BLUE,b.SLATE,b.LILAC],
        [b.INK,b.BLUE,b.OCHRE,b.GOLD], [b.INK,b.SLATE,b.GOLD,b.PALE],
        [b.INK,b.ROAD,b.PINE,b.LEAF], [b.INK,FLAG,b.PINE,b.SLATE],
        [b.INK,b.BLUE,b.LEAF,b.MINT],
    ]
    return image, palettes


def generate(key, painter):
    image, palettes = painter()
    placement = layout(key)
    for lot in placement["lots"]:
        mailbox(ImageDraw.Draw(image), lot["mailbox"]["x"], lot["subscriber"], key)
    street.encode_street(image, palettes, key, NAMES[key] + " Route",
                         "bg_" + key, NAMES[key], FLAG, protect_flags=True)
    street.write_json(street.OUT/f"{key}-layout.json", placement)


if __name__ == "__main__":
    generate(SUNSET, sunset_palms)
    generate(BLUE, blue_hour)

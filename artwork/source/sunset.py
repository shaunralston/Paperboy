"""Sunset Palms. Original native-size Color Game Boy art direction.

Run with Python 3 and Pillow. All landmarks, lettering and figure pixels below
are drawn at 160 x 144. The final pass selects a legal background palette for
each hardware tile. Outputs go in artwork/native.
"""
from pathlib import Path
import json
from collections import Counter
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "native"

def gbc(r, g, b):
    return tuple((c << 3) | (c >> 2) for c in (r, g, b))

ink = gbc(5, 4, 8)
wine = gbc(12, 8, 13)
brick = gbc(23, 10, 13)
salmon = gbc(30, 17, 13)
sand = gbc(31, 28, 21)
road = gbc(19, 16, 19)
pine = gbc(5, 11, 12)
jade = gbc(9, 18, 16)
mint = gbc(17, 24, 19)
aqua = gbc(11, 22, 21)
palettes = [
    [ink, wine, brick, salmon],
    [ink, brick, salmon, sand],
    [ink, pine, aqua, sand],
    [pine, jade, mint, sand],
    [wine, brick, salmon, sand],
    [ink, wine, road, sand],
    [ink, brick, road, sand],
    [wine, road, salmon, sand],
]
img = Image.new("RGB", (160, 144), mint)
d = ImageDraw.Draw(img)
shift = 15
def poly(points,c): d.polygon([(x,y+shift) for x,y in points], fill=c)
def line(points,c,width=1): d.line([(x,y+shift) for x,y in points],fill=c,width=width)
def dot(x,y,c): d.point((x,y+shift),fill=c)
def rect(x1,y1,x2,y2,c): d.rectangle((x1,y1+shift,x2,y2+shift),fill=c)
def oval(b,c): d.ellipse((b[0],b[1]+shift,b[2],b[3]+shift),fill=c)

# Along the street (+u) and towards the street (+v), in cabinet projection.
def at(origin,u,v,z=0):
    x,y = origin
    return (int(round(x+u+v)), int(round(y + (v-u)/2 - z)))
def flat(o,coords,c):
    poly([at(o,*p) for p in coords],c)
def wire(o,coords,c,width=1):
    line([at(o,*p) for p in coords],c,width)

# The two continuous curb diagonals frame an expanse of quiet mauve asphalt.
def band(y0,y1,c):
    poly([(-8,y0+4),(168,y0-84),(168,y1-84),(-8,y1+4)],c)

band(-90,78,mint)
band(78,82,jade)
band(82,94,sand)
band(94,96,salmon)
band(96,98,wine)
band(98,177,road)
band(177,178,ink)
band(178,179,brick)
band(179,186,salmon)
band(186,199,sand)
band(199,250,jade)

# Sunken sidewalk seams. The street-facing edge receives a continuous highlight.
for x in range(-40,194,17):
    y=83-x//2
    line([(x,y),(x+10,y+5)],salmon)
    line([(x+13,y+7),(x+16,y+8)],brick)
for x in range(0,193,24):
    y=183-x//2
    line([(x,y),(x+8,y+4)],brick)

# Dashes on the lane center, spaced generously to leave the bicycle silhouette clear.
for x in [-17,26,111,154]:
    y=151-x//2
    poly([(x,y),(x+10,y-5),(x+12,y-5),(x+2,y)],sand)
for tx,ty in [(8,95),(85,56),(133,31)]:
    poly([(tx,ty),(tx+7,ty-3),(tx+9,ty-2),(tx+2,ty+2)],wine)
    for j in (1,3,5):
        line([(tx+j,ty-j//2),(tx+j+1,ty-j//2+1)],road)
for x,y in [(3,113),(16,106),(45,113),(48,111),(11,131),(32,137),(97,57),(117,49),(126,64),(143,56),(133,108),(86,115)]:
    line([(x,y),(x+2,y-1)],wine)

def bungalow(o,w=66,depth=25,main=True):
    # A low desert-modern butterfly roof over a full-height glass wall.
    h=21 if main else 18
    low=(w*5)//8
    # Foundation and cast shade
    flat(o,[(0,0,0),(w,0,0),(w+7,depth+8,0),(-2,depth+8,0)],jade)
    flat(o,[(0,0,0),(0,depth,0),(0,depth,h),(0,0,h)],brick)
    flat(o,[(0,depth,0),(w,depth,0),(w,depth,h),(0,depth,h)],salmon)
    wire(o,[(0,0,0),(0,depth,0),(w,depth,0)],wine,2)
    flat(o,[(0,depth,1),(w,depth,1),(w,depth,3),(0,depth,3)],sand)
    # Actual patterned door on the recessed left end, with horizontal paneling.
    flat(o,[(3,depth,3),(23,depth,3),(23,depth,16),(3,depth,16)],wine)
    flat(o,[(5,depth,3),(22,depth,3),(22,depth,15),(5,depth,15)],aqua)
    for k in (6,9,12):
        wire(o,[(5,depth,k),(21,depth,k)],pine)
    wire(o,[(2,depth,2),(2,depth,17),(23,depth,17)],sand)
    # Main windows are set back beneath a slanted striped canvas awning.
    flat(o,[(28,depth,4),(w-6,depth,4),(w-6,depth,16),(28,depth,16)],ink)
    flat(o,[(30,depth,5),(w-8,depth,5),(w-8,depth,15),(30,depth,15)],pine)
    for u in range(31,w-9,10):
        flat(o,[(u,depth,7),(u+5,depth,10),(u+5,depth,14),(u,depth,13)],aqua)
        wire(o,[(u+7,depth,5),(u+7,depth,15)],sand)
    wire(o,[(27,depth,3),(w-5,depth,3)],sand,2)
    # Small side wall, patterned in horizontal courses.
    for v in (4,12,18):
        wire(o,[(0,v,4),(0,v+4,4)],wine)
        wire(o,[(0,v-2,13),(0,v+2,13)],salmon)
    # Butterfly roof changes pitch at the valley line running front to back.
    def level(u):
        return h+4 + (int((low-u)*.16) if u<low else int((u-low)*.30))
    for ua,ub,c in [(-4,low,salmon),(low,w+5,sand)]:
        la,lb=level(ua),level(ub)
        flat(o,[(ua,-3,la),(ub,-3,lb),(ub,depth+3,lb),(ua,depth+3,la)],c)
        flat(o,[(ua,depth+3,la),(ub,depth+3,lb),(ub,depth+3,lb-3),(ua,depth+3,la-3)],wine)
        wire(o,[(ua,depth+3,la),(ub,depth+3,lb)],sand)
    wire(o,[(-4,-3,level(-4)),(-4,depth+3,level(-4))],brick,2)
    if main:
        # Edge-lit walled terrace on the sheltered end of the front facade.
        flat(o,[(54,depth+1,0),(w+2,depth+1,0),(w+2,depth+9,0),(54,depth+9,0)],brick)
        for u in (55,62,69):
            wire(o,[(u,depth+8,0),(u,depth+8,4)],sand)
        wire(o,[(54,depth+8,4),(w+2,depth+8,4)],wine)
        wire(o,[(54,depth+8,5),(w+2,depth+8,5)],sand)
    # Seams in the metal roof, each on the perspective grid.
    for u in range(3,w-1,10):
        l=level(u)
        wire(o,[(u,-2,l),(u,depth+2,l)],brick if u<low else salmon)
    if main:
        u,v=43,9
        z=level(u)+2
        flat(o,[(u,v,z+2),(u+10,v,z+2),(u+10,v+5,z+2),(u,v+5,z+2)],wine)
        flat(o,[(u+1,v+1,z+2),(u+9,v+1,z+2),(u+9,v+4,z+2),(u+1,v+4,z+2)],aqua)
        wire(o,[(u,v+5,z+1),(u+10,v+5,z+1)],sand)
        # Rooftop antenna in two offset V-shaped planes.
        a,b=at(o,31,5,level(31)+2)
        line([(a,b),(a,b-12)],wine)
        line([(a-6,b-10),(a+6,b-16)],wine)
        line([(a-4,b-11),(a-6,b-13)],wine)
        line([(a+1,b-13),(a-1,b-15)],wine)
    for u,v in [(7,15),(9,16),(24,6),(29,18),(50,16),(62,5)]:
        z=level(u)
        wire(o,[(u,v,z),(u+2,v,z)],sand if u<low else salmon)
    # Smoke-colored chimney stack, slim antenna.
    u,v=12,7
    z=level(u)
    flat(o,[(u,v,z+1),(u+5,v,z+1),(u+5,v,z+7),(u,v,z+7)],wine)
    flat(o,[(u,v,z+1),(u,v+4,z+1),(u,v+4,z+7),(u,v,z+7)],brick)
    flat(o,[(u,v,z+7),(u+5,v,z+7),(u+5,v+4,z+7),(u,v+4,z+7)],sand)
    if main:
        for u in range(27,w-4,5):
            j=min(w-4,u+5)
            c=sand if (u-27)//5%2==0 else brick
            flat(o,[(u,depth,18),(j,depth,18),(j,depth+6,15),(u,depth+6,15)],c)
            wire(o,[(u,depth+6,14),(j-1,depth+6,14)],salmon if c==sand else wine)
    # Door lamp and doorstep.
    wire(o,[(25,depth,8),(25,depth,12)],wine)
    dot(*at(o,25,depth,12),sand)
    flat(o,[(3,depth+1,0),(22,depth+1,0),(22,depth+5,0),(3,depth+5,0)],salmon)

# A pale stucco wall encloses the back gardens. Its uneven hedge line is only
# visible through gaps between the two roofs.
band(1,4,pine)
band(4,9,salmon)
band(4,5,sand)
for x in range(-20,150,15):
    y=4-x//2
    poly([(x-7,y+1),(x-6,y-2),(x-3,y-3),(x-2,y-6),(x+2,y-7),(x+4,y-8),(x+8,y-7),(x+9,y-5)],jade)
    line([(x-2,y-6),(x+2,y-7)],mint)
    line([(x+1,y+2),(x+1,y+4)],brick)

# Drive beside the nearest house. Parallel pink-and-cream pavers make a driveway.
flat((-29,62),[(0,0),(20,0),(20,46),(0,46)],sand)
for v in range(13,48,7):
    wire((-29,62),[(0,v),(20,v)],salmon)
bungalow((55,15),68,22,main=False)
bungalow((-31,64),73,25,main=True)

# A border of little pink flower spikes flanks the front steps.
def plant(x,y,s=1):
    line([(x-6,y-2),(x-2,y-2),(x,y),(x+5,y-2)],jade)
    poly([(x,y),(x-5,y-9),(x-2,y-7),(x+1,y-2),(x,y-10),(x+2,y-7),(x+2,y-3),(x+6,y-7),(x+4,y-2)],pine)
    line([(x-2,y-3),(x-2,y-8)],jade)
    dot(x-2,y-9,salmon)
    dot(x+4,y-6,sand)
for x,y in [(12,79),(17,77),(45,62),(49,60),(56,56),(122,21),(128,19)]:
    plant(x,y)

def palm(x,y,h,lean):
    """Separated, bent fan fronds with serrations and a warm banded trunk."""
    line([(x-2,y+1),(x+12,y-5),(x+25,y-10)],jade,2)
    crown=(x+lean,y-h)
    cx,cy=crown
    mid=(x+lean//3,y-h//2)
    line([(x,y),mid,crown],wine,4)
    line([(x+1,y-1),(mid[0]+1,mid[1]),(cx+1,cy)],salmon,2)
    for t in range(3,h-2,5):
        tx=round(x+lean*(t/h)**1.5)
        line([(tx-1,y-t),(tx+1,y-t-1)],brick)
    leaves = [
      [(-1,0),(-7,-3),(-15,-3),(-17,0),(-12,-1),(-14,2),(-9,0),(-10,2),(-4,0)],
      [(0,-1),(-6,-8),(-12,-10),(-15,-9),(-11,-7),(-12,-7),(-7,-5),(-8,-4),(-4,-3)],
      [(0,-1),(0,-7),(3,-12),(6,-14),(5,-10),(4,-8),(4,-9),(2,-3)],
      [(1,-1),(6,-6),(14,-7),(18,-4),(15,-4),(17,-2),(12,-3),(12,-2),(7,-3)],
      [(1,0),(8,0),(14,3),(16,8),(13,6),(13,7),(10,4),(9,5),(6,2)],
      [(-1,0),(-5,2),(-8,9),(-9,14),(-6,11),(-6,12),(-4,7),(-3,8),(-3,4)],
      [(0,0),(3,3),(5,10),(4,16),(3,13),(2,14),(2,9),(1,10),(1,5)],
    ]
    # Rows of hanging pinnae break the fan into recognizable palm fronds.
    for side in (-1,1):
        for rx,ry in [(4,-4),(7,-5),(10,-4),(13,-3)]:
            line([(cx+side*rx,cy+ry),(cx+side*(rx+2),cy+ry+4)],pine)
    for i,pts in enumerate(leaves):
        poly([(cx+a,cy+b) for a,b in pts],pine if i in (0,4,5,6) else jade)
    for pts in [[(-14,-9),(-8,-7),(-2,-2)],[(1,-2),(6,-5),(13,-5)],[(1,1),(6,1),(11,3)],[(-2,1),(-5,5),(-7,10)],[(1,-3),(3,-9)]]:
        line([(cx+a,cy+b) for a,b in pts],mint if pts[0][1]<0 else jade)
    rect(cx-1,cy,cx+1,cy+2,wine)

# A pair of tall Canary Island palms beyond the street.
palm(91,37,31,-4)
palm(20,76,50,-6)
palm(-3,89,41,4)

# Art-deco address marker and rounded turquoise subscriber mailbox.
def mailbox(x,y):
    line([(x-1,y),(x+7,y-3)],salmon,2)
    rect(x-1,y-11,x+1,y,wine)
    line([(x+1,y-9),(x+1,y-1)],sand)
    poly([(x-5,y-12),(x-5,y-17),(x-3,y-19),(x+4,y-21),(x+7,y-20),(x+7,y-15),(x+1,y-11)],ink)
    poly([(x-3,y-17),(x-2,y-18),(x+4,y-20),(x+6,y-19),(x+6,y-16),(x+1,y-13)],sand)
    poly([(x-4,y-16),(x-2,y-17),(x,y-15),(x,y-12),(x-4,y-13)],pine)
    line([(x+3,y-17),(x+3,y-22),(x+6,y-22)],brick,2)
    dot(x-2,y-14,sand)
mailbox(51,68)
mailbox(137,20)

# The lawn continues behind the sidewalk in small clusters of sunlit turf.
for px,py in [(24,68),(27,67),(35,64),(63,43),(79,37),(75,39),(87,32),(91,31),(97,29),(102,26)]:
    line([(px,py),(px+2,py-1)],jade)
    dot(px+3,py-1,sand)

# Finned coupe parked along the near curb, in three-quarter view.
def coupe(o):
    w,dep=28,11
    flat(o,[(0,0),(w,0),(w+4,dep+3),(4,dep+3)],wine)
    for u in (4,22):
        wx,wy=at(o,u,dep)
        oval((wx-3,wy-4,wx+3,wy+3),ink)
        rect(wx-1,wy-1,wx,wy+1,sand)
    flat(o,[(-1,0,3),(w,0,4),(w+2,dep,3),(0,dep,2)],brick)
    flat(o,[(0,dep,2),(w+2,dep,3),(w+2,dep,7),(0,dep,6)],brick)
    flat(o,[(-1,0,7),(w,0,8),(w+2,dep,7),(0,dep,6)],salmon)
    flat(o,[(-1,0,4),(0,dep,2),(0,dep,6),(-1,0,7)],wine)
    # Raised passenger cabin with forward-sloping windshield and chrome.
    flat(o,[(6,1,8),(9,2,13),(17,2,13),(21,1,8)],wine)
    flat(o,[(6,1,8),(9,2,13),(9,8,13),(7,dep-1,7)],sand)
    flat(o,[(9,2,13),(17,2,13),(17,8,13),(9,8,13)],sand)
    flat(o,[(9,8,13),(17,8,13),(21,dep-1,8),(7,dep-1,7)],wine)
    flat(o,[(10,8,12),(15,8,12),(17,dep-1,9),(9,dep-1,8)],aqua)
    wire(o,[(14,8,12),(15,dep-1,9)],sand)
    wire(o,[(17,8,13),(21,dep-1,8)],salmon)
    wire(o,[(22,2,8),(w-1,2,8)],sand)
    wire(o,[(1,dep,4),(w+1,dep,5)],sand)
    wire(o,[(0,2,6),(0,8,4)],salmon)
    wire(o,[(-1,0,8),(4,0,7)],sand)
    wire(o,[(0,dep,7),(6,dep,6)],sand)
    for v in (1,8):
        a,b=at(o,0,v,5)
        rect(a-1,b-1,a+1,b,brick)
    wire(o,[(0,2,3),(0,dep-2,2)],sand)
    dot(*at(o,0,dep-1,4),brick)
coupe((116,103))

# A tiny rear-view mirror, glint and the dark line below the door handle.
wire((116,103),[(16,11,8),(18,11,8)],sand)

# Near-side flower bed and iron curbside grate.
for x,y in [(96,141),(108,139),(118,135),(132,130),(146,120),(158,115)]:
    plant(x,y)
for i in range(5):
    line([(51+i*2,74-i),(53+i*2,75-i)],wine)

# Folded daily paper flying towards the subscriber, at the top of its short arc.
def paper(x,y):
    line([(x+6,y+4),(x+9,y+6)],sand)
    poly([(x-4,y-1),(x+2,y-4),(x+5,y-2),(x+4,y),(x-2,y+3),(x-4,y+2)],ink)
    poly([(x-3,y),(x+2,y-3),(x+4,y-2),(x+3,y-1),(x-2,y+1)],sand)
    dot(x+1,y-1,wine)
paper(66,66)

# A courier seen from behind and to the side. Draw the wheels in staggered
# parallel planes, then the frame, pedals, rider, canvas bag, cap and face.
def bicycle(x,y):
    # Wheel hubs are at (-5,0) rear and (8,-7) front.
    oval((x-11,y+1,x+13,y+4),wine)
    line([(x-9,y+4),(x+14,y-5)],wine,3)
    for a,b in [(x+7,y-6),(x-6,y+1)]:
        oval((a-4,b-6,a+3,b+4),ink)
        oval((a-3,b-4,a+2,b+2),road)
        line([(a-2,b-2),(a+1,b)],sand)
        dot(a,b,wine)
        dot(a+2,b-4,sand)
        dot(a-3,b+1,ink)
    # Distinct diamond frame, fork, saddle and handlebar.
    line([(x-6,y+1),(x-4,y-6),(x+1,y-1),(x-6,y+1)],sand)
    line([(x-4,y-6),(x+5,y-10),(x+1,y-1)],ink)
    line([(x+5,y-11),(x+7,y-6)],sand)
    line([(x+2,y-11),(x+6,y-11),(x+7,y-13)],ink)
    line([(x-6,y-8),(x-2,y-8)],ink,2)
    # Navy hair under the raised brim; cap and T-shirt share a muted red.
    # Far shoe and leg.
    line([(x-3,y-11),(x+1,y-8),(x+3,y-4)],wine,2)
    line([(x+2,y-4),(x+5,y-5)],sand)
    # Shirt and trousers.
    poly([(x-6,y-17),(x-2,y-19),(x+2,y-17),(x+2,y-13),(x-2,y-9),(x-6,y-10),(x-8,y-11)],ink)
    poly([(x-5,y-16),(x-3,y-17),(x,y-17),(x,y-13),(x-4,y-11),(x-6,y-12)],brick)
    line([(x-6,y-10),(x-2,y-9),(x-3,y-6),(x-2,y-4)],ink,3)
    line([(x-3,y-4),(x-2,y-3),(x,y-3)],sand)
    # Forearm extends to the handlebars; other hand is recovering from throw.
    line([(x+1,y-16),(x+3,y-14),(x+6,y-14)],sand,2)
    dot(x+7,y-14,ink)
    line([(x-6,y-15),(x-9,y-17),(x-9,y-20)],ink,2)
    line([(x-9,y-19),(x-9,y-21)],sand)
    # The knee and cuff are lit against the dark frame.
    dot(x-2,y-7,sand)
    dot(x-1,y-6,brick)
    # Head and peaked red delivery cap. The forward-facing brim reads at 1x.
    rect(x-3,y-23,x+2,y-19,ink)
    rect(x,y-22,x+2,y-19,sand)
    dot(x+3,y-21,sand)
    rect(x-4,y-25,x,y-23,ink)
    rect(x-3,y-25,x,y-24,brick)
    line([(x-4,y-23),(x+4,y-23)],brick)
    dot(x-2,y-25,sand)
    dot(x+2,y-22,ink)
    dot(x-1,y-20,brick)
    # Messenger satchel and rolled papers on the rear rack.
    line([(x-5,y-17),(x-3,y-12)],sand)
    poly([(x-7,y-12),(x-3,y-14),(x-2,y-11),(x-5,y-9),(x-8,y-10)],sand)
    dot(x-5,y-11,ink)
    dot(x-6,y-11,brick)
    line([(x-9,y-11),(x-7,y-13)],sand)
    line([(x-8,y-6),(x-6,y-7)],sand)
bicycle(83,98)

# Compact dashboard. Every digit has a complete ink surround.
digits={
'0':('111','101','101','101','111'), '1':('010','110','010','010','111'),
'2':('111','001','111','100','111'), '3':('111','001','111','001','111'),
'4':('101','101','111','001','001'), '5':('111','100','111','001','111'),
'6':('111','100','111','101','111'), '7':('111','001','010','010','010'),
'8':('111','101','111','101','111'), '9':('111','101','111','001','111'),
}
def glyph(x,y,rows,color):
    for j,row in enumerate(rows):
        for i,bit in enumerate(row):
            if bit=='1': dot(x+i,y+j,color)
def number(x,y,value,color=sand):
    for i,ch in enumerate(value): glyph(x+i*5,y,digits[ch],color)
# Three small separated counters float on the HUD strip.
shift=0
rect(0,0,159,11,ink)
rect(0,10,159,10,wine)
rect(0,11,159,11,salmon)
glyph(5,2,('00100','01110','11111','01110','01010'),salmon)
number(15,2,'001250')
# Small paper, ink band across its folded edge.
glyph(94,2,('001111','011101','110011','101110','111100'),sand)
number(104,2,'14')
glyph(133,2,('0110110','1111111','0111110','0011100','0001000'),salmon)
number(146,2,'03')

def linear_component(i):
    u=i/255
    return u/12.92 if u<.04045 else ((u+.055)/1.055)**2.4
def perceptual(c):
    r,g,b=map(linear_component,c)
    l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3)
    m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3)
    s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    return (.2104542553*l+.793617785*m-.0040720468*s,
       1.9779984951*l-2.428592205*m+.4505937099*s,
       .0259040371*l+.7827717662*m-.808675766*s)
def dist(c1,c2):
    a,b=perceptual(c1),perceptual(c2)
    return 1.65*(a[0]-b[0])**2+1.15*(a[1]-b[1])**2+1.15*(a[2]-b[2])**2

def fit_hardware(source):
    result=source.copy()
    colors=set(source.getdata())
    nearest=[{c:min(p,key=lambda q:dist(q,c)) for c in colors} for p in palettes]
    costs=[{c:dist(c,q) for c,q in near.items()} for near in nearest]
    for ty in range(0,144,8):
        for tx in range(0,160,8):
            orig=source.crop((tx,ty,tx+8,ty+8))
            counts=Counter(orig.getdata())
            which=min(range(8),key=lambda n:sum(q*costs[n][c] for c,q in counts.items()))
            mapped=orig.copy()
            mapped.putdata([nearest[which][c] for c in orig.getdata()])
            assert set(mapped.getdata())<=set(palettes[which])
            result.paste(mapped,(tx,ty))
    return result

if __name__ == '__main__':
    finished=fit_hardware(img)
    finished.save(OUT/'sunset.png')
    (OUT/'sunset-pal.json').write_text(json.dumps([['#%02X%02X%02X'%c for c in p] for p in palettes],indent=2)+'\n')

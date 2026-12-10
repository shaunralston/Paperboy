"""Blue Hour, a native-pixel Paperboy street study. Run with Python 3 and Pillow."""
from pathlib import Path
import json
import math
import random
from PIL import Image, ImageDraw

DEST = Path(__file__).resolve().parents[1] / "native"
W, H = 160, 144
rng = random.Random(716)
# RGB555 master swatches, shared across the eight tile palettes.
def sw(r,g,b):
    return tuple((n<<3) | (n>>2) for n in (r,g,b))
INK = sw(2,3,6)
ROAD = sw(5,7,12)
BLUE = sw(9,12,18)
SLATE = sw(15,17,23)
LILAC = sw(21,21,27)
PINE = sw(6,12,14)
LEAF = sw(11,18,18)
MINT = sw(22,28,25)
OCHRE = sw(24,14,11)
GOLD = sw(31,25,15)
PALE = sw(31,29,21)
PALETTES = [
    [INK, ROAD, BLUE, SLATE],
    [INK, BLUE, SLATE, LILAC],
    [INK, BLUE, OCHRE, GOLD],
    [INK, SLATE, GOLD, PALE],
    [INK, ROAD, PINE, LEAF],
    [INK, BLUE, LEAF, MINT],
    [INK, ROAD, SLATE, MINT],
    [INK, ROAD, OCHRE, GOLD],
]
art = Image.new('RGB',(W,H),ROAD)
d = ImageDraw.Draw(art)
def poly(points,c):
    d.polygon([(round(x),round(y)) for x,y in points],fill=c)
def line(points,c,w=1):
    d.line([(round(x),round(y)) for x,y in points],fill=c,width=w)
def dot(x,y,c):
    d.point((round(x),round(y)),fill=c)
def rect(x,y,x2,y2,c):
    d.rectangle((round(x),round(y),round(x2),round(y2)),fill=c)
def oval(x,y,x2,y2,c):
    d.ellipse((round(x),round(y),round(x2),round(y2)),fill=c)

# One projection for all architectural surfaces, posts, seams and street furniture.
def iso(t,v,z=0):
    return (round(t-v*.73), round(128-t*.51-v*.48-z))
def plane(coords,c):
    poly([iso(*p) for p in coords],c)
def edge(coords,c,w=1):
    line([iso(*p) for p in coords],c,w)
def ground(t1,t2,v1,v2,c,z=0):
    plane([(t1,v1,z),(t2,v1,z),(t2,v2,z),(t1,v2,z)],c)
def front(t1,t2,v,z1,z2,c):
    plane([(t1,v,z1),(t2,v,z1),(t2,v,z2),(t1,v,z2)],c)
def side(t,v1,v2,z1,z2,c):
    plane([(t,v1,z1),(t,v2,z1),(t,v2,z2),(t,v1,z2)],c)
def box(t1,t2,v1,v2,z1,z2,face,right,top):
    front(t1,t2,v1,z1,z2,face)
    side(t2,v1,v2,z1,z2,right)
    ground(t1,t2,v1,v2,top,z2)
def course(t1,t2,v,z,c):
    edge([(t1,v,z),(t2,v,z)],c)
def vertical(t,v,z1,z2,c):
    edge([(t,v,z1),(t,v,z2)],c)

# The far side pavement just enters at the lower right. Keep the riding lane quiet.
ground(-100,400,-140,-70,PINE)
ground(-100,400,-87,-70,BLUE)
ground(-100,400,-88,-86,INK)
ground(-100,400,-72,-69,INK)
ground(-100,400,-71,-69.5,SLATE)
for t in range(0,240,14):
    edge([(t,-73,0),(t,-85,0)],ROAD)
for t in range(0,220,5):
    gx,gy=iso(t,-90-(t%6))
    line([(gx-1,gy),(gx,gy-1)],LEAF)
for t in range(-40,240,27):
    ground(t,t+12,-38,-39.8,SLATE)
for t,v in [(37,-18),(101,-38),(146,-9),(155,-30),(24,-32),(51,-39),(82,-15)]:
    edge([(t,v,0),(t+2,v,0)],BLUE)
    edge([(t+3,v-2,0),(t+4,v-2,0)],BLUE)

# Pavers and a shadowed street gutter.
ground(-70,340,-3.5,0,INK)
ground(-70,340,-2.1,0,BLUE)
ground(-70,340,0,13,SLATE)
ground(-70,340,0,1.3,LILAC)
ground(-70,340,12.4,14.3,INK)
for t in range(-30,255,11):
    edge([(t,1,0),(t,12,0)],BLUE)
for t in range(-40,255,30):
    edge([(t,-1,0),(t+11,-1,0)],SLATE)
for t in (13,119):
    ground(t,t+9,-3.6,-1,INK)
    for k in range(1,9,2):
        edge([(t+k,-3.6,0),(t+k,-1,0)],BLUE)

# Gardens, clipped hedges and the earthen verge.
ground(-70,310,14,210,PINE)
ground(-70,310,32,150,ROAD)
for k in range(125):
    t,v=rng.randrange(-20,215),rng.randrange(15,35)
    x,y=iso(t,v)
    dot(x,y,LEAF if k%4==0 else ROAD)
    if k%4==0: dot(x+1,y-1,PINE)

# Masonry groupings hint at brick without introducing regular noise.
def bricks(a,b,v,z1,z2):
    for row,z in enumerate(range(z1+2,z2,4)):
        for t in range(a+row%2*4,b,11):
            if rng.random()<.36:
                course(t,min(t+3,b),v,z,SLATE if (row+t)%3 else ROAD)

def window(t,v,bottom,width,height,lit,arched=False):
    # Sill, dressed framing, recessed panel and central sash.
    front(t-1,t+width+1,v,bottom-1,bottom+height+1,INK)
    front(t,t+width,v,bottom,bottom+height,BLUE if not lit else OCHRE)
    front(t+1,t+width-1,v,bottom+1,bottom+height-1,SLATE if not lit else GOLD)
    if lit:
        front(t+1,t+3,v,bottom+3,bottom+height-2,PALE)
        front(t+width-3,t+width-1,v,bottom+1,bottom+height-1,OCHRE)
    vertical(t+width//2,v,bottom,bottom+height,INK)
    course(t,t+width,v,bottom+height*.53,INK)
    course(t-2,t+width+2,v,bottom-2,SLATE)
    course(t-1,t+width+1,v,bottom+height+2,SLATE)
    if arched:
        course(t+1,t+width-1,v,bottom+height+3,LILAC)

def bay(a,v,b=6):
    # A three-sided Victorian bay projects over the planted front lot.
    box(a,a+16,v-5,v,b,b+20,SLATE,BLUE,BLUE)
    front(a+1,a+15,v-5,b+3,b+16,INK)
    window(a+2,v-5,b+5,5,9,True)
    window(a+10,v-5,b+5,4,9,False)
    side(a+16,v-5,v,b+6,b+16,ROAD)
    box(a-1,a+17,v-6,v+1,b+18,b+20,INK,INK,LILAC)
    plane([(a-1,v-6,b+20),(a+17,v-6,b+20),(a+15,v,b+26),(a+1,v,b+26)],BLUE)
    course(a,a+16,v-6,b+20,SLATE)
    course(a+1,a+15,v,b+26,LILAC)
    box(a-1,a+17,v-5,v,b,b+2,BLUE,INK,LILAC)

def turret(a,v):
    # Octagonal bay, standing-seam copper cap and glowing reading room.
    a+=1
    left,right=a+2,a+13
    front(left,right,v-9,5,25,BLUE)
    plane([(a-2,v-4,5),(left,v-9,5),(left,v-9,25),(a-2,v-4,25)],ROAD)
    plane([(right,v-9,5),(a+17,v-4,5),(a+17,v-4,25),(right,v-9,25)],SLATE)
    course(left,right,v-9,7,LILAC)
    course(left,right,v-9,24,INK)
    window(left+2,v-9,11,7,10,True)
    plane([(a+14,v-8,12),(a+16,v-5,12),(a+16,v-5,20),(a+14,v-8,20)],INK)
    # High, flared multicolored cap visible in front of the main building.
    apex=(a+7,v-1,37)
    e=[(a-3,v-3,25),(left-1,v-10,25),(right+1,v-10,25),(a+18,v-4,25)]
    plane([e[0],e[1],apex],INK)
    plane([e[1],e[2],apex],PINE)
    plane([e[2],e[3],apex],BLUE)
    edge([e[1],apex,e[3]],LEAF)
    edge(e,INK); course(left-1,right+1,v-10,24,MINT)
    vertical(a+7,v-1,37,39,MINT)

def stairs(a,v):
    ground(a-1,a+13,13,v-1,BLUE)
    for n in range(4):
        w=v-10+n*2.4
        box(a,a+11,w,w+2.6,0,1.6+n*1.6,INK,ROAD,LILAC if n==3 else SLATE)
    for t in (a-.5,a+11.5):
        for w,z in ((v-10,5),(v-5,8),(v-1,11)):
            vertical(t,w,0,z,INK)
        edge([(t,v-10,5),(t,v-1,11)],SLATE)

def house(a,v,w,h,mansard,lit_side):
    b=a+w
    # Attached buildings retain thin shadow alleys between them.
    box(a,b,v,v+33,0,h,BLUE,ROAD,SLATE)
    front(a,b,v,0,5,ROAD)
    course(a,b,v,5,SLATE)
    bricks(a+2,b-2,v,8,h-3)
    # A recessed side wall and foundation vent.
    side(b,v+6,v+13,11,23,INK)
    side(b,v+7,v+12,12,21,BLUE)
    side(b,v+19,v+26,11,24,INK)
    if lit_side: side(b,v+20,v+24,14,22,OCHRE)
    box(a-1,b+1,v-1,v+34,h-2,h,INK,INK,SLATE)
    if mansard:
        plane([(a-1,v-1,h),(b+1,v-1,h),(b-2,v+4,h+10),(a+3,v+4,h+10)],ROAD)
        plane([(b+1,v-1,h),(b+1,v+32,h),(b-2,v+29,h+10),(b-2,v+4,h+10)],INK)
        ground(a+3,b-2,v+4,v+29,BLUE,h+10)
        course(a+2,b-2,v+4,h+10,LILAC)
        for t in (a+7,a+23):
            front(t-1,t+7,v+1,h+2,h+9,INK)
            front(t,t+6,v+1,h+3,h+8,BLUE)
            front(t+1,t+4,v+1,h+4,h+7,GOLD if t==a+7 else SLATE)
            plane([(t-2,v+1,h+9),(t+3,v+1,h+13),(t+8,v+1,h+9)],SLATE)
    else:
        box(a-1,b+1,v-2,v+33,h,h+3,BLUE,ROAD,LILAC)
        box(a,b,v,v+32,h+3,h+6,ROAD,BLUE,SLATE)
        course(a,b,v,h+6,LILAC)
        for k in range(a+2,b,5):
            vertical(k,v-1,h-2,h+1,SLATE)
    box(a+9,a+14,v+19,v+24,h+7,h+20,BLUE,ROAD,SLATE)
    box(a+8,a+15,v+18,v+25,h+19,h+21,ROAD,INK,LILAC)
    if not mansard:
        # Raised skylight, zinc seams and flues on the blue tar roof.
        roof_z=h+6
        for slit in (11,23):
            edge([(a+2,v+slit,roof_z),(b-2,v+slit,roof_z)],BLUE)
        box(a+19,a+30,v+8,v+16,roof_z,roof_z+2,ROAD,INK,SLATE)
        ground(a+20,a+29,v+9,v+15,BLUE,roof_z+2)
        edge([(a+25,v+9,roof_z+2),(a+25,v+15,roof_z+2)],SLATE)
    for k,t in enumerate((a+4,a+17,a+30)):
        if t+8<b:
            window(t,v,29,7,12,k in (0,2),True)
    course(a,b,v,25,SLATE)
    # A downspout follows the corner and casts a small shadow.
    if mansard:
        vertical(b-2,v,4,h-3,ROAD)
        vertical(b-3,v,6,h-4,SLATE)
    else:
        for q in range(9,44,7):
            front(a,a+3,v,q,q+3,SLATE)
    # Recessed door with transom, pane, brass knob and front stoop.
    ta=a+w-14
    front(ta-1,ta+10,v,6,24,INK)
    front(ta+1,ta+8,v,7,22,ROAD)
    front(ta+1,ta+8,v,19,22,GOLD)
    front(ta+2,ta+6,v,13,17,BLUE)
    x,y=iso(ta+7,v,12); dot(x,y,GOLD)
    if a==62:
        # Stoop lamp warms the middle landing and throws a pale trapezoid
        # over the entry path, indicating the subscriber's target.
        plane([(ta-1,13,0),(ta+14,14,0),(ta+9,v-2,0),(ta+2,v-2,0)],SLATE)
    stairs(ta-1,v)
    if a==62:
        for level in range(4):
            wstep=v-10+level*2.4
            course(ta+2,ta+8-level//2,wstep,1.6+level*1.6,GOLD if level>1 else OCHRE)
    if not mansard:
        # A small pediment over the entrance mirrors the projecting bay roof.
        plane([(ta-3,v-2,24),(ta+11,v-2,24),(ta+4,v-2,30)],INK)
        edge([(ta-3,v-2,24),(ta+4,v-2,30),(ta+11,v-2,24)],SLATE)
        course(ta-2,ta+10,v-2,24,LILAC)
    if a==62: turret(a+3,v)
    elif w>37: bay(a+3,v)
    # Paired lower-storey wall pilasters and a drain at garden level.
    for k in (a+1,b-1):
        vertical(k,v,7,23,ROAD)
    # Understated warm porch sconce.
    x,y=iso(ta-3,v,19)
    rect(x-1,y-1,x+1,y+1,GOLD); dot(x,y-2,INK); dot(x,y+2,INK)
    if a==62:
        rect(x-1,y-2,x+1,y+1,PALE)
        line([(x-2,y-2),(x+2,y-2)],INK)
        dot(x,y-3,LILAC)

# Draw back-to-front along the road to keep projected walls and cornices honest.
for a,v,w,h,m,ls in [(160,34,42,48,False,False),(111,35,44,46,True,False),
                      (62,31,43,48,False,True),(12,34,44,47,True,False),
                      (-39,34,43,48,False,True)]:
    house(a,v,w,h,m,ls)

# Short hedges form little gardens; they never block the post boxes or steps.
def hedge(t,v,n):
    for j in range(n):
        x,y=iso(t+j*3,v)
        oval(x-4,y-5,x+4,y+1,INK)
        oval(x-4,y-6,x+4,y-1,PINE)
        line([(x-3,y-4),(x-1,y-6),(x+1,y-6)],LEAF)
for t,n in [(13,5),(62,4),(111,5),(161,4)]:
    hedge(t+3,16,n)

def mailbox(t,v):
    x,y=iso(t,v)
    line([(x,y),(x+3,y)],INK)
    rect(x-1,y-8,x+1,y,INK); line([(x-1,y-7),(x-1,y-1)],SLATE)
    # Domed mint box and the small raised subscriber flag.
    poly([(x-5,y-11),(x-3,y-13),(x+2,y-14),(x+4,y-12),(x+4,y-8),(x-4,y-5),(x-5,y-6)],INK)
    poly([(x-4,y-11),(x-2,y-12),(x+2,y-13),(x+3,y-11),(x+3,y-9),(x-3,y-7),(x-4,y-7)],LEAF)
    line([(x-4,y-10),(x-3,y-12),(x+1,y-13)],MINT)
    line([(x,y-7),(x,y-10)],INK)
    line([(x+2,y-10),(x+2,y-15),(x+4,y-15)],GOLD)
for t in (24,78,129): mailbox(t,11)

def streetlamp(t,v):
    x,y=iso(t,v)
    ground(t-1,t+15,v-2,v+1,BLUE)
    rect(x-2,y-2,x+2,y,INK)
    rect(x-1,y-19,x+1,y-2,INK)
    line([(x-1,y-18),(x-1,y-4)],SLATE)
    line([(x,y-19),(x,y-32)],INK,2)
    poly([(x-1,y-30),(x-4,y-36),(x-4,y-39),(x+4,y-39),(x+4,y-36),(x+1,y-30)],INK)
    poly([(x-3,y-37),(x+3,y-37),(x+1,y-32),(x-1,y-32)],GOLD)
    line([(x-2,y-37),(x-1,y-34)],PALE)
    poly([(x-5,y-38),(x-1,y-42),(x+1,y-42),(x+5,y-38)],INK)
    line([(x-4,y-39),(x-1,y-41),(x,y-41)],SLATE)
    dot(x,y-43,SLATE)
streetlamp(51,8); streetlamp(151,8)

# Hand-built elm crown with an asymmetric lobed silhouette. The nearest tree
# is deliberately cropped and frames the left edge of the composition.
def elm(x,y):
    poly([(x-5,y+2),(x-1,y-3),(x-2,y-17),(x-8,y-25),(x-7,y-27),(x-1,y-21),
          (x-1,y-30),(x+2,y-30),(x+3,y-19),(x+9,y-25),(x+10,y-23),
          (x+4,y-14),(x+3,y-4),(x+6,y),(x+3,y+1)],INK)
    line([(x,y-18),(x+1,y-13),(x+1,y-3),(x-1,y)],BLUE)
    clusters=[(-9,-29,7),(-14,-34,6),(-8,-40,8),(0,-42,8),(9,-39,7),
              (12,-32,6),(5,-29,8),(-2,-31,8),(4,-47,5)]
    for dx,dy,r in clusters:
        oval(x+dx-r,y+dy-r,x+dx+r,y+dy+r,INK)
    for dx,dy,r in clusters:
        oval(x+dx-r+1,y+dy-r+1,x+dx+r-1,y+dy+r-2,PINE)
        if dy<-30:
            line([(x+dx-r+1,y+dy-1),(x+dx-r+2,y+dy-3),
                  (x+dx-r+4,y+dy-5),(x+dx-r+6,y+dy-5)],LEAF)
    for dx,dy in [(-9,-31),(1,-34),(10,-35),(-3,-41),(6,-43)]:
        line([(x+dx-1,y+dy),(x+dx,y+dy-2),(x+dx+2,y+dy-2)],LEAF)
elm(-1,118)

# A parked, boxy 1980s wagon on the opposite side, with a chrome light strip.
def wagon(t,v):
    ground(t-2,t+28,v-2,v+13,INK)
    box(t,t+27,v-1,v+12,2,6,INK,INK,BLUE)
    box(t,t+28,v,v+12,5,11,PINE,ROAD,LEAF)
    course(t,t+27,v,8,LEAF)
    # Glazing and slanted windshield on the far/front corner of the wagon.
    plane([(t+5,v+1,11),(t+23,v+1,11),(t+20,v+3,17),(t+7,v+3,17)],INK)
    plane([(t+7,v+1.8,12),(t+13,v+1.8,12),(t+13,v+3,16),(t+8,v+3,16)],BLUE)
    plane([(t+15,v+1.8,12),(t+21,v+1.8,12),(t+19,v+3,16),(t+15,v+3,16)],SLATE)
    ground(t+7,t+20,v+3,v+10,LEAF,17)
    course(t+7,t+20,v+3,17,MINT)
    plane([(t+1,v,11),(t+5,v+1,11),(t+7,v+3,17),(t+6,v+11,17),(t+2,v+10,11)],BLUE)
    for k in (5,22):
        x,y=iso(t+k,v,3)
        oval(x-3,y-3,x+3,y+3,INK); rect(x-1,y-1,x+1,y+1,SLATE)
    front(t,t+2,v-.5,6,8,OCHRE)
    # The near rear face has twin taillights, a chrome bumper and plate.
    side(t,v,v+11,5,10,PINE)
    side(t,v+1,v+3,7,9,OCHRE)
    side(t,v+8,v+10,7,9,OCHRE)
    side(t,v+4,v+7,6,8,MINT)
    edge([(t,v,5),(t,v+11,5)],SLATE)
wagon(97,-63)

# Newspaper in flight; only the short pair of trailing pixels indicates speed.
def roll(x,y):
    poly([(x-4,y+1),(x-3,y-1),(x+3,y-4),(x+5,y-3),(x+5,y-1),
          (x-2,y+3),(x-4,y+2)],INK)
    line([(x-3,y+1),(x+3,y-2)],MINT,2)
    line([(x,y-1),(x+1,y+1)],BLUE)
    dot(x+4,y-2,SLATE)
roll(81,84)
line([(86,85),(88,86)],SLATE)
dot(89,88,BLUE)

# Native cyclist. Two tilted wheels, visible hubs, diamond frame and a bank of
# folded papers in a rear pannier. The bright jacket breaks over dark asphalt.
def cyclist(x,y):
    def p(*pairs): return [(x+a,y+b) for a,b in pairs]
    def l(coords,c,w=1): line(p(*coords),c,w)
    def shape(coords,c): poly(p(*coords),c)
    oval(x-15,y+5,x+12,y+11,INK)
    def wheel(cx,cy):
        pts=[(-4,0),(-3,-4),(0,-6),(3,-6),(5,-3),(5,1),(3,5),(0,7),(-3,6),(-4,3),(-4,0)]
        l([(cx+a,cy+b) for a,b in pts],INK,3)
        l([(cx+a,cy+b) for a,b in pts[1:9]],SLATE)
        l([(cx-3,cy+3),(cx-1,cy+5),(cx+1,cy+5)],MINT)
        l([(cx-2,cy-3),(cx,cy),(cx+2,cy+3)],BLUE)
        l([(cx+3,cy-3),(cx,cy),(cx-2,cy+3)],BLUE)
    wheel(-10,4); wheel(7,-3)
    for color,th in ((INK,3),(MINT,1)):
        l([(-10,4),(-4,-5),(0,3),(-10,4)],color,th)
        l([(0,3),(4,-10),(-4,-5)],color,th)
        l([(7,-3),(3,-12),(5,-15),(8,-15)],color,th)
    # Far shoe and rear rack
    l([(-5,-6),(-8,0),(-12,1)],INK,3)
    l([(-9,0),(-12,1)],SLATE)
    l([(-15,-3),(-7,-6),(-3,-6)],INK,2)
    shape([(-17,-8),(-10,-10),(-7,-9),(-8,-4),(-15,-1),(-17,-3)],INK)
    shape([(-16,-7),(-10,-9),(-9,-8),(-10,-5),(-15,-3)],SLATE)
    l([(-16,-8),(-10,-10)],MINT,2)
    l([(-15,-5),(-11,-7)],INK)
    # Seated cyclist leans forward, looking towards the subscriber's mailbox.
    shape([(-8,-11),(-6,-14),(-1,-15),(2,-11),(1,-7),(-3,-6),
           (-1,-3),(-2,0),(-5,1),(-6,-1),(-5,-3),(-9,-7)],INK)
    l([(-6,-10),(-1,-9),(-4,-5),(-3,-2)],BLUE,2)
    l([(-3,-2),(-5,-1)],MINT)
    shape([(-9,-12),(-9,-16),(-6,-19),(-2,-20),(2,-18),(3,-14),
           (6,-14),(7,-12),(5,-10),(1,-11),(-2,-10),(-7,-10)],INK)
    shape([(-8,-13),(-8,-16),(-4,-19),(-1,-19),(1,-17),(1,-13),(-3,-11),(-7,-11)],OCHRE)
    l([(-7,-15),(-6,-17),(-3,-18),(-1,-18)],GOLD,2)
    l([(-3,-17),(-6,-13),(-7,-13)],INK)
    l([(0,-17),(2,-14),(5,-13)],GOLD,2)
    l([(5,-13),(7,-14)],MINT)
    # Warm neck, dark cap turned forwards, and strong head/hood break.
    shape([(-4,-19),(-5,-23),(-4,-26),(0,-27),(3,-25),(3,-23),
           (4,-22),(3,-21),(2,-21),(1,-18),(-2,-18)],INK)
    shape([(-1,-23),(2,-24),(2,-22),(3,-22),(1,-20),(-1,-20)],GOLD)
    l([(-4,-24),(-4,-25),(-2,-26),(0,-26),(2,-25)],SLATE,2)
    l([(-3,-24),(1,-25),(5,-25)],MINT)
    l([(2,-23),(3,-23)],INK)
    l([(-3,-22),(-2,-23)],OCHRE)
cyclist(99,116)

# The 8-pixel HUD uses a bespoke 3x5 font. The three icon shapes are still
# readable when the score digits change.
DIGITS=['111101101101111','010110010010111','111001111100111',
        '111001011001111','101101111001001','111100111001111',
        '111100111101111','111001010010010','111101111101111','111101111001111']
def number(x,y,text):
    for char in text:
        mask=DIGITS[int(char)]
        for pos,on in enumerate(mask):
            if on=='1': dot(x+pos%3,y+pos//3,MINT)
        x+=5
rect(0,0,159,9,INK)
line([(0,9),(159,9)],BLUE)
# Medal / score marker.
poly([(6,2),(7,3),(9,3),(8,5),(8,7),(6,6),(4,7),(4,5),(3,3),(5,3)],MINT)
number(13,2,'00240')
# Tiny rolled newspaper and paper supply.
poly([(68,6),(69,3),(74,1),(77,2),(77,4),(71,7),(69,7)],MINT)
line([(72,3),(74,5)],INK)
number(81,2,'12')
# Heart + lives.
poly([(127,3),(128,2),(129,2),(130,3),(131,2),(132,2),(133,3),
      (133,4),(130,7),(127,4)],MINT)
number(138,2,'03')

# Pick each tile's exact CGB background palette. Quantizing per tile preserves
# the intended flat pixel clusters and never introduces new colors by blending.
def dist(c,p):
    dr,dg,db=(c[i]-p[i] for i in range(3))
    return 2*dr*dr+4*dg*dg+db*db
if __name__ == '__main__':
    out=Image.new('RGB',art.size)
    tiles={}
    for y in range(0,H,8):
        for x in range(0,W,8):
            tile=art.crop((x,y,x+8,y+8))
            colors=tile.getcolors()
            def best_score(palette):
                return sum(freq*min(dist(c,p) for p in palette) for freq,c in colors)
            palette=min(PALETTES,key=best_score)
            mapping={c:min(palette,key=lambda p:dist(c,p)) for _,c in colors}
            final=Image.new('RGB',(8,8))
            pixels=[mapping[tile.getpixel((col,row))] for row in range(8) for col in range(8)]
            final.putdata(pixels)
            assert set(pixels) <= set(palette)
            out.paste(final,(x,y))
            key=tuple(palette.index(c) for c in pixels)
            tiles[key]=1
    out.save(DEST/'blue.png')
    (DEST/'blue-pal.json').write_text(json.dumps([
        ['#'+''.join(f'{c:02X}' for c in rgb) for rgb in palette] for palette in PALETTES
    ],indent=2)+'\n')
    print(f'{W}x{H}, {len(tiles)} tile patterns, {len(PALETTES)} legal palettes')

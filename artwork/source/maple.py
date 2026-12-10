"""Maple Morning. Original 160 x 144 pixel-art study for Paperboy.

Run with Python 3, Pillow and NumPy. The scene is drawn at cartridge resolution.
Ground coordinates (u,v) follow the street and its cross-axis. The last pass
selects one of seven RGB555 palettes independently for each 8 x 8 tile.
"""
from pathlib import Path
import json
import random
import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "native"
def gbc(r,g,b):
    return tuple((v << 3) | (v >> 2) for v in (r,g,b))
ink=gbc(4,5,7)
spruce=gbc(6,10,8)
leaf=gbc(12,17,9)
turf=gbc(22,25,14)
light=gbc(31,29,22)
wine=gbc(12,7,7)
terra=gbc(22,12,10)
clay=gbc(29,18,12)
wood=gbc(17,12,10)
linen=gbc(28,24,17)
road=gbc(15,18,19)
stone=gbc(23,24,21)
jersey=gbc(28,12,8)
glass=gbc(13,20,19)
palettes=[[ink,wood,linen,light],[ink,wine,terra,clay],[spruce,leaf,turf,light],
          [ink,road,stone,light],[ink,glass,stone,light],
          [ink,road,jersey,light],[leaf,turf,stone,light]]

art=Image.new('RGB',(160,144),turf)
d=ImageDraw.Draw(art)
def line(p,c,w=1): d.line(p,fill=c,width=w)
def poly(p,c,o=None): d.polygon(p,fill=c,outline=o)
def dot(x,y,c): d.point((x,y),fill=c)
def oval(x,y,w,h,c,o=None): d.ellipse((x,y,x+w-1,y+h-1),fill=c,outline=o)
def box(x,y,x2,y2,c): d.rectangle((x,y,x2,y2),fill=c)
def pt(u,v,h=0): return (round(u+v),round(135+(v-u)*0.5-h))
def worldline(points,c,w=1): line([pt(*p) for p in points],c,w)
def face(points,c,o=None): poly([pt(*p) for p in points],c,o)
def patch(u,v,w,l,c,o=None):
    face([(u,v),(u+w,v),(u+w,v+l),(u,v+l)],c,o)
def block(u,v,w,l,h,top,side,front,o=ink,base=0):
    face([(u,v,base),(u,v+l,base),(u,v+l,base+h),(u,v,base+h)],side,o)
    face([(u,v+l,base),(u+w,v+l,base),(u+w,v+l,base+h),(u,v+l,base+h)],front,o)
    face([(u,v,base+h),(u+w,v,base+h),(u+w,v+l,base+h),(u,v+l,base+h)],top,o)
def stroke_uv(a,b,col): worldline([a,b],col)

# One continuous road, with deliberate gaps for driveways and rounded kerbs.
patch(-300,-13,700,12,stone)
patch(-300,-10,700,7,light)
patch(-300,-1,700,1,linen)
patch(-300,0,700,52,road)
patch(-300,0,700,2,stone)
patch(-300,2,700,1,ink)
patch(-300,4,700,1,road)
patch(-300,52,700,2,ink)
patch(-300,54,700,2,light)
patch(-300,56,700,3,leaf)
patch(-300,59,700,18,turf)
for u in range(-220,320,18):
    stroke_uv((u,-12),(u,-2),stone)
    stroke_uv((u,0),(u,2),road)
for u in range(-170,290,47):
    patch(u,31,14,1,stone)
    patch(u+1,31,11,1,light)
# Restrained hand-placed asphalt seams and stone flecks.
for u,v in [(29,40),(1,27),(112,42),(114,43),(71,10),(119,16),(132,25),(39,48),(55,35)]:
    x,y=pt(u,v)
    line([(x-2,y+1),(x,y),(x+2,y)],stone)
# Long narrow drain sits flush against the curb.
patch(109,3,9,3,ink)
for edge in (110,112,114,116): stroke_uv((edge,3),(edge,5),road)
for a,b in [(29,20),(126,20)]:
    patch(a,-64,b,62,stone)
    patch(a+2,-64,b-3,61,stone)
    for v in [-43,-23,-12]:
        stroke_uv((a+1,v),(a+b-1,v),road)
    patch(a-1,0,b+2,2,stone)
    stroke_uv((a,1),(a+b,1),light)
for u in [77,162]:
    patch(u,-26,9,15,stone)
    patch(u+1,-26,6,15,light)
    for v in [-19,-14]:
        stroke_uv((u+1,v),(u+8,v),stone)
# Lawns have clusters of three blades instead of random single-pixel noise.
rng=random.Random(821)
for i in range(190):
    x,y=rng.randrange(-5,165),rng.randrange(8,150)
    v=y-135+x/2
    if v > -15 and v<60: continue
    if (28 < x-v < 51 or 125<x-v<147) and v<0: continue
    if i%4:
        line([(x,y),(x+1,y+1),(x+3,y+1)],leaf)
        if i%4==1:dot(x+3,y-1,leaf)
    else: line([(x,y),(x+2,y-1)],light)

def tree(x,y,s=1,seed=0):
    # Contiguous stepped lobes give the maple an irregular but readable crown.
    rr=random.Random(seed)
    def P(arr):return [(round(x+a*s),round(y+b*s)) for a,b in arr]
    def crown(points,c):poly(P(points),c)
    crown([(-7,0),(-14,2),(-13,4),(-5,6),(10,4),(16,0),(14,-2),(3,-2)],leaf)
    crown([(-2,1),(-2,-20),(1,-20),(2,-2),(5,0),(4,2),(1,1),(-3,3),(-5,3)],spruce)
    line(P([(0,0),(0,-16),(4,-20)]),wood)
    line(P([(-1,-10),(-6,-15),(-7,-18)]),spruce)
    def ellipse(cx,cy,w,h,col):
        oval(round(x+(cx-w/2)*s),round(y+(cy-h/2)*s),max(1,round(w*s)),max(1,round(h*s)),col)
    lobes=[(-7,-20,17,14),(-12,-25,11,14),(-8,-30,17,14),(-3,-34,13,12),(4,-33,17,16),(10,-27,14,17),(10,-20,13,12),(2,-19,20,13)]
    for a,b,w,h in lobes:ellipse(a,b,w,h,spruce)
    for a,b,w,h in lobes:ellipse(a-1,b-2,w-3,h-4,leaf)
    for a,b,w,h in [(-10,-29,7,5),(-7,-32,9,7),(-2,-36,7,4),(2,-33,9,6),(-10,-24,8,5),(-3,-26,11,6),(5,-29,9,5),(7,-23,6,4),(-4,-19,6,3)]:
        ellipse(a,b,w,h,turf)
    # Small blocky clusters interrupt the rounded masses of the outer boughs.
    for a,b in [(-13,-25),(-10,-31),(-3,-32),(5,-34),(7,-27),(-7,-22),(3,-23),(-2,-19)]:
        crown([(a-2,b),(a-2,b-1),(a,b-2),(a+2,b-1),(a+3,b),(a+1,b),(a,b+2)],turf)
    for a,b in [(6,-18),(10,-21),(-9,-19),(0,-16),(-5,-20)]:
        line(P([(a-2,b),(a-1,b+1),(a+1,b+1),(a+2,b)]),spruce)
    for a,b in [(-6,-34),(-3,-36),(-11,-28),(2,-33),(-5,-25)]:
        line(P([(a,b),(a+2,b-1),(a+3,b-1)]),light)

def shrub(u,v,w=10):
    x,y=pt(u,v)
    oval(x-w//2-1,y-1,w+3,3,leaf)
    for i in range(-w//2,w//2,4):
        hh=5+(i*i%4)
        oval(x+i-2,y-hh,7,hh+2,spruce)
        oval(x+i-2,y-hh,6,hh-1,leaf)
        line([(x+i-1,y-hh+1),(x+i+1,y-hh)],turf)

def fence(u,v,count):
    stroke_uv((u,v,4),(u+count*4,v,4),wood)
    stroke_uv((u,v,2),(u+count*4,v,2),linen)
    for uu in range(u,u+count*4+1,4):
        x,y=pt(uu,v)
        poly([(x-1,y),(x-1,y-7),(x,y-9),(x+1,y-8),(x+1,y-1)],light)
        line([(x+1,y-7),(x+1,y-1)],wood)

def cottage(u,v,w=45,depth=22,h=19,variant=0):
    # Front faces the pavement at v. The main roof ridge follows the block.
    back=v-depth
    patch(u-2,v-4,w+5,7,leaf)
    block(u,back,w,depth,h,linen,wood,linen)
    # Siding shadows follow the world axis on both exposed planes.
    for z in range(3,h-1,4):
        stroke_uv((u,back+1,z),(u,v-1,z),linen)
        stroke_uv((u+1,v,z),(u+w-1,v,z),wood)
    # Foundation and the high bar separating shiplap from roof fascia.
    stroke_uv((u,v,1),(u+w,v,1),wood)
    stroke_uv((u+1,v,h-2),(u+w-1,v,h-2),light, ) 
    def window(f,ww=8):
        q=u+f
        face([(q-1,v,5),(q+ww+1,v,5),(q+ww+1,v,16),(q-1,v,16)],wood)
        face([(q,v,6),(q+ww,v,6),(q+ww,v,15),(q,v,15)],light)
        face([(q+1,v,7),(q+ww-1,v,7),(q+ww-1,v,14),(q+1,v,14)],ink)
        stroke_uv((q+2,v,8),(q+ww-2,v,8),glass)
        stroke_uv((q+1,v,10),(q+ww-1,v,10),linen)
        stroke_uv((q+ww//2,v,7),(q+ww//2,v,13),linen)
        stroke_uv((q-1,v,5),(q+ww+1,v,5),light)
        for k in [q-3,q+ww+2]:
            stroke_uv((k,v,7),(k,v,15),wood)
    window(5,8);window(w-13,8)
    # Front window flower box in the sun, a rhythm of small cream blooms.
    for offset in (w-14,w-11,w-8):
        x,y=pt(u+offset,v+1,5)
        line([(x-1,y),(x+1,y)],spruce)
        dot(x,y-1,light)
    door=u+20
    face([(door,v,1),(door+7,v,1),(door+7,v,16),(door,v,16)],ink)
    face([(door+1,v,2),(door+6,v,2),(door+6,v,15),(door+1,v,15)],wood)
    face([(door+2,v,9),(door+5,v,9),(door+5,v,14),(door+2,v,14)],light)
    dot(*pt(door+5,v,6),light)
    # Side bay with three projected sash windows.
    for sv in [back+5,back+12]:
        face([(u,sv,7),(u,sv+4,7),(u,sv+4,15),(u,sv,15)],ink)
        stroke_uv((u,sv+1,8),(u,sv+3,8),glass)
        stroke_uv((u,sv,10),(u,sv+4,10),linen)
        stroke_uv((u,sv-1,6),(u,sv+5,6),light)
    u1,u2=u-3,u+w+3
    front=v+3
    rear=back-2
    ridge=(front+rear)/2
    pitch=12
    # Gable end precedes the two slopes.
    face([(u1,rear,h),(u1,ridge,h+pitch),(u1,front,h)],linen,ink)
    for z in [3,6]:
        stroke_uv((u1,ridge-4+z/2,h+z),(u1,ridge+4-z/2,h+z),wood)
    face([(u1,rear,h),(u2,rear,h),(u2,ridge,h+pitch),(u1,ridge,h+pitch)],wine,ink)
    face([(u1,ridge,h+pitch),(u2,ridge,h+pitch),(u2,front,h),(u1,front,h)],terra,ink)
    # Old slate and eaves in staggered bands. Deliberately small clusters.
    for k in range(1,5):
        t=k/5
        pv=ridge+(front-ridge)*t
        z=h+pitch*(1-t)
        stroke_uv((u1+1,pv,z),(u2-1,pv,z),wine)
        for j in range(u1+(k%2)*4+2,u2-1,8):
            ny=min(front,pv+2)
            stroke_uv((j,pv,z),(j,ny,z-(ny-pv)*pitch/(front-ridge)),wine)
            if (j+k)%3:stroke_uv((j+1,pv+0.8,z-1),(min(j+4,u2-1),pv+0.8,z-1),clay)
    stroke_uv((u1,ridge,h+pitch),(u2,ridge,h+pitch),clay)
    stroke_uv((u1,front,h),(u2,front,h),ink)
    stroke_uv((u1,front,h-1),(u2,front,h-1),linen)
    # Brick chimney and offset terracotta chimney cap.
    block(u+w-11,back+4,4,4,10,wine,wine,terra,ink,h+pitch-5)
    for k in [1,4]:
        stroke_uv((u+w-11,back+8,h+pitch+k),(u+w-7,back+8,h+pitch+k),clay)
    block(u+w-12,back+3,6,6,2,clay,wine,terra,ink,h+pitch+4)
    # A narrower shaded veranda keeps the double sash and doorway visible.
    face([(u+17,v,3),(u+32,v,3),(u+32,v,15),(u+17,v,15)],wood)
    face([(u+20,v,3),(u+27,v,3),(u+27,v,15),(u+20,v,15)],ink)
    face([(u+21,v,9),(u+25,v,9),(u+25,v,14),(u+21,v,14)],light)
    dot(*pt(u+26,v,6),linen)
    # Porch stairs, floor, slender posts and a little spindle railing.
    for i in range(3):
        block(u+17,v+4-i,11,3,1,light,wood,linen,wood,i)
    block(u+15,v,17,5,3,linen,wood,wood,ink)
    for q in [u+15,u+31]:
        stroke_uv((q,v+4,3),(q,v+4,17),ink)
        stroke_uv((q+1,v+4,3),(q+1,v+4,17),light)
    stroke_uv((u+15,v+4,8),(u+18,v+4,8),light)
    stroke_uv((u+28,v+4,8),(u+31,v+4,8),light)
    for q in [u+16,u+18,u+28,u+30]:
        stroke_uv((q,v+4,4),(q,v+4,7),linen)
    # Projecting porch gable. Front triangular face is outlined in cream.
    a,b=u+13,u+33
    mid=(a+b)/2
    face([(a,v+6,17),(mid,v+6,24),(b,v+6,17)],linen,ink)
    face([(a,v-2,16),(mid,v-2,24),(mid,v+6,24),(a,v+6,17)],wine,ink)
    face([(mid,v-2,24),(b,v-2,16),(b,v+6,17),(mid,v+6,24)],terra,ink)
    worldline([(a,v+6,17),(mid,v+6,24),(b,v+6,17)],light)
    stroke_uv((a+1,v+6,17),(b-1,v+6,17),wood)
    stroke_uv((mid-1,v+6,20),(mid+1,v+6,20),wood)
    shrub(u+4,v+2,9)
    shrub(u+w-4,v+2,9)

# Behind the central house is a picket fence and the crowns of street trees.
fence(-60,-48,30)
tree(9,33,1.1)
tree(55,25,.85)
tree(97,31,1)
fence(18,-62,57)
cottage(148,-26,48,22,18,1)
tree(118,50,.71)
cottage(59,-28,49,23,22)
tree(4,99,.88)
fence(-5,-16,8)

def mailbox(u,v):
    x,y=pt(u,v)
    poly([(x-1,y),(x+3,y+1),(x+7,y-1),(x+3,y-2)],leaf)
    box(x-1,y-10,x+1,y,wood)
    line([(x-1,y-8),(x-1,y-1)],linen)
    poly([(x-6,y-8),(x-6,y-12),(x-4,y-15),(x+3,y-17),(x+6,y-15),
          (x+6,y-10),(x-1,y-7)],ink)
    poly([(x-4,y-13),(x+3,y-16),(x+5,y-15),(x-1,y-12)],light)
    poly([(x,y-11),(x+5,y-13),(x+5,y-10),(x,y-8)],stone)
    line([(x-5,y-11),(x-3,y-12)],glass)
    line([(x+2,y-13),(x+2,y-18),(x+5,y-18),(x+5,y-16),(x+2,y-16)],terra)
    dot(x+2,y-13,light)
mailbox(103,-13)
mailbox(171,-13)

def wagon(u,v):
    # A parked station wagon, with roof gutters, quarterlight and two bumpers.
    for du in [5,24]:
        x,y=pt(u+du,v+9)
        oval(x-3,y-4,7,6,ink)
        oval(x-1,y-2,3,3,stone)
    block(u,v,30,9,4,glass,road,glass,ink,2)
    block(u+5,v+1,18,7,5,stone,glass,glass,ink,6)
    face([(u+5,v+1,10),(u+5,v+8,10),(u+2,v+8,6),(u+2,v+1,6)],ink)
    stroke_uv((u+4,v+2,8),(u+4,v+6,8),glass)
    for offset,ww in [(6,7),(15,6)]:
        face([(u+offset,v+8,7),(u+offset+ww,v+8,7),(u+offset+ww,v+8,10),(u+offset,v+8,10)],ink)
    stroke_uv((u+2,v+9,4),(u+28,v+9,4),stone)
    stroke_uv((u,v+1,3),(u,v+8,3),light)
    stroke_uv((u+1,v+2,6),(u+1,v+7,6),stone)
    stroke_uv((u+25,v+9,4),(u+29,v+9,4),light)
    stroke_uv((u,v+7,5),(u,v+8,5),terra)
wagon(84,47)

def rider(x,y):
    # Both wheels rotate in the direction of travel along the curb, with
    # the rider seen from behind and slightly to the side.
    poly([(x-11,y+3),(x-7,y+4),(x+10,y-2),(x+13,y-5),(x+12,y-6),(x+4,y-4)],stone)
    def wheel(a,b):
        xx=x+a; yy=y+b
        poly([(xx-4,yy+2),(xx-4,yy-1),(xx-2,yy-4),(xx+1,yy-6),(xx+3,yy-6),
              (xx+4,yy-4),(xx+4,yy-1),(xx+2,yy+3),(xx,yy+5),(xx-3,yy+5)],ink)
        poly([(xx-3,yy+1),(xx-2,yy-2),(xx+1,yy-5),(xx+2,yy-5),(xx+3,yy-3),
              (xx+3,yy-1),(xx+1,yy+2),(xx-1,yy+4),(xx-2,yy+4)],road)
        line([(xx-2,yy+3),(xx,yy),(xx+2,yy-4)],stone)
        dot(xx,yy,light)
    wheel(-7,0);wheel(8,-7)
    def loc(coords):return [(x+a,y+b) for a,b in coords]
    def L(coords,c,w=1):line(loc(coords),c,w)
    def P(coords,c,o=None):poly(loc(coords),c,o)
    # A cream diamond frame, black fork, saddle and swept handlebar.
    L([(-7,0),(-4,-9),(1,-3),(-7,0)],light)
    L([(1,-3),(5,-14),(8,-7)],ink,2)
    L([(-4,-9),(5,-14)],light)
    L([(-4,-10),(-6,-12),(-8,-11)],ink,2)
    L([(5,-13),(4,-16),(7,-17)],light)
    # Far leg, raised knee and substantial shoe.
    L([(-4,-12),(1,-11),(3,-7),(6,-8)],ink,3)
    L([(2,-9),(3,-7)],light)
    # Near leg down on the pedal.
    P([(-7,-14),(-1,-13),(-3,-10),(-4,-7),(-7,-7),(-6,-11)],ink)
    L([(-5,-7),(-4,-4),(-3,-3)],light,2)
    L([(-4,-3),(-1,-3)],ink,2)
    # Angular burnt-orange jersey, elbow and tan paper satchel.
    P([(-8,-13),(-7,-19),(-4,-22),(0,-23),(3,-20),(1,-16),(-3,-14),(-3,-12)],jersey,ink)
    L([(-4,-20),(-3,-21),(0,-21)],jersey)
    L([(1,-19),(3,-17),(6,-18)],light,2)
    L([(0,-21),(-5,-15),(-7,-14)],light)
    P([(-9,-17),(-6,-18),(-2,-16),(-3,-13),(-8,-12),(-10,-13)],light,ink)
    L([(-8,-15),(-6,-16),(-4,-15)],light)
    # Hair, face, projecting cap peak and seam.
    P([(-4,-25),(-2,-28),(2,-28),(4,-25),(5,-23),(3,-21),(0,-20),(-3,-22)],ink)
    P([(0,-25),(4,-25),(4,-24),(5,-23),(4,-22),(2,-22),(2,-21),(0,-22)],light)
    P([(-4,-25),(-4,-27),(-2,-29),(1,-29),(3,-27),(6,-27),(6,-26),(2,-25)],jersey,ink)
    L([(-3,-27),(-2,-28),(1,-28),(2,-27)],jersey,2)
    dot(x+3,y-24,ink)
rider(83,117)

# One flying rolled daily. The two short trails give its arc a direction.
line([(83,91),(82,88)],light)
line([(78,88),(77,86)],stone)
poly([(70,85),(75,81),(78,82),(78,85),(73,89),(70,88)],ink)
poly([(71,85),(75,82),(77,82),(76,84),(72,87),(71,87)],light)
line([(73,84),(75,86)],road)

# The first two tile rows form a predictable dark HUD strip.
box(0,0,159,14,ink)
line([(0,15),(159,15)],wood)
glyphs={
 '0':['111','101','101','101','111'], '1':['010','110','010','010','111'],
 '2':['111','001','111','100','111'], '3':['111','001','111','001','111'],
 '4':['101','101','111','001','001'], '5':['111','100','111','001','111'],
 '6':['111','100','111','101','111'], '7':['111','001','010','010','010'],
 '8':['111','101','111','101','111'], '9':['111','101','111','001','111'],
 'S':['111','100','111','001','111'], 'C':['111','100','100','100','111'],
 'O':['111','101','101','101','111'], 'R':['110','101','110','101','101'],
 'E':['111','100','110','100','111'], 'X':['101','101','010','101','101']}
def label(x,y,txt,c):
    for ch in txt:
        for j,row in enumerate(glyphs[ch]):
            for i,v in enumerate(row):
                if v=='1':dot(x+i,y+j,c)
        x+=4
label(5,5,'SCORE',linen)
label(30,5,'001250',light)
line([(63,3),(63,11)],wood)
poly([(73,8),(78,3),(87,5),(82,11),(74,10)],light)
line([(75,9),(81,10),(85,6)],wood)
line([(78,6),(83,7)],wood)
label(93,5,'12',light)
line([(112,3),(112,11)],wood)
for xx in [121,133,145]:
    poly([(xx,6),(xx+2,4),(xx+4,5),(xx+6,4),(xx+8,6),(xx+8,7),(xx+4,11),(xx,7)],jersey)
    line([(xx+1,6),(xx+2,5)],light)
# GBC tile encoding. Minimise weighted RGB error across each tile while
# protecting silhouettes with higher weighting on high-contrast work.
rgb=np.asarray(art,dtype=np.int32)
output=np.empty_like(rgb)
weight=np.array([.32,.54,.14])
for y in range(0,144,8):
    for x in range(0,160,8):
        tile=rgb[y:y+8,x:x+8]
        best=None
        for palette in palettes:
            colors=np.array(palette)
            dist=((tile[:,:,None,:]-colors[None,None,:,:])**2*weight).sum(axis=3)
            pick=np.argmin(dist,axis=2)
            minimum=np.min(dist,axis=2)
            cost=minimum.sum()+minimum.max()*.5
            if best is None or cost<best[0]:
                best=(cost,colors[pick])
        output[y:y+8,x:x+8]=best[1]
final=Image.fromarray(output.astype('uint8'))
for y in range(0,144,8):
    for x in range(0,160,8):
        pixel_colors={c for _,c in final.crop((x,y,x+8,y+8)).getcolors()}
        assert any(pixel_colors.issubset(set(p)) for p in palettes)
final.save(OUT/'maple.png')
(OUT/'maple-pal.json').write_text(json.dumps([['#%02x%02x%02x'%c for c in p] for p in palettes],indent=2)+'\n')

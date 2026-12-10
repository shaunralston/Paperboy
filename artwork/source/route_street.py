"""Maple Morning delivery route, drawn on the native GBC pixel grid.

Run with Python 3, Pillow and NumPy. This builds the street drawing, its indexed
GB Studio background and the lot targets used by gameplay. The shared cottage,
maple tree and station wagon drawings originate in the approved Maple study.
"""
from pathlib import Path
from collections import Counter
from itertools import groupby
from uuid import uuid5, NAMESPACE_URL
import json
import random
import numpy as np
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[2]
OUT = PROJECT / "artwork" / "native"
W, H = 1152, 640
BUDGET = 252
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
          [ink,jersey,turf,light],[leaf,turf,stone,light]]

art=Image.new('RGB',(W,H),turf)
d=ImageDraw.Draw(art)
def line(p,c,w=1): d.line(p,fill=c,width=w)
def poly(p,c,o=None): d.polygon(p,fill=c,outline=o)
def dot(x,y,c): d.point((x,y),fill=c)
def oval(x,y,w,h,c,o=None): d.ellipse((x,y,x+w-1,y+h-1),fill=c,outline=o)
def box(x,y,x2,y2,c): d.rectangle((x,y,x2,y2),fill=c)
def pt(u,v,h=0): return (round(u+v),round(626+(v-u)*0.5-h))
def worldline(points,c,w=1): line([pt(*p) for p in points],c,w)
def face(points,c,o=None): poly([pt(*p) for p in points],c,o)
def patch(u,v,w,l,c,o=None):
    face([(u,v),(u+w,v),(u+w,v+l),(u,v+l)],c,o)
def block(u,v,w,l,h,top,side,front,o=ink,base=0):
    face([(u,v,base),(u,v+l,base),(u,v+l,base+h),(u,v,base+h)],side,o)
    face([(u,v+l,base),(u+w,v+l,base),(u+w,v+l,base+h),(u,v+l,base+h)],front,o)
    face([(u,v,base+h),(u+w,v,base+h),(u+w,v+l,base+h),(u,v+l,base+h)],top,o)
def stroke_uv(a,b,col): worldline([a,b],col)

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
            if (j-u1+k)%3:stroke_uv((j+1,pv+0.8,z-1),(min(j+4,u2-1),pv+0.8,z-1),clay)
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

def curb(x):
    return 626 - x//2

def raised_flag(draw, x, y):
    draw.rectangle((x+2,y-22,x+3,y-14),fill=ink)
    draw.rectangle((x+3,y-22,x+8,y-18),fill=ink)
    draw.rectangle((x+3,y-21,x+7,y-19),fill=jersey)
    draw.line([(x+2,y-20),(x+2,y-14)],fill=jersey)

def mailbox(x, subscriber, flags_raised=True):
    # Face opens toward the approaching bicycle. The raised signal is also
    # visible in silhouette against the turf, independently of its red color.
    y=curb(x)-4
    poly([(x-1,y),(x+3,y+1),(x+7,y-1),(x+3,y-2)], leaf)
    box(x-1,y-9,x+1,y,wood)
    line([(x-1,y-8),(x-1,y-1)],linen)
    poly([(x-6,y-8),(x-6,y-13),(x-4,y-15),(x+3,y-17),
          (x+6,y-15),(x+6,y-10),(x-1,y-7)],ink)
    poly([(x-3,y-14),(x+3,y-16),(x+5,y-15),(x-1,y-12)],light if subscriber else stone)
    poly([(x,y-11),(x+5,y-13),(x+5,y-10),(x,y-8)],linen if subscriber else road)
    if subscriber:
        line([(x-5,y-12),(x-2,y-13)], light)
        if flags_raised:
            raised_flag(d,x,y)
    else:
        # No-delivery houses have a closed, crossed face and no raised flag.
        poly([(x-6,y-13),(x-1,y-14),(x-1,y-8),(x-6,y-7)],ink)
        line([(x-5,y-12),(x-2,y-9)],light)
        line([(x-2,y-12),(x-5,y-9)],light)

def flowerbed(x,y):
    oval(x-9,y-3,18,5,leaf)
    for a,b in [(-8,-3),(-4,-4),(-2,-1),(2,-5),(5,-3),(8,-3)]:
        line([(x+a,y+b),(x+a,y+b+2)],spruce)
        line([(x+a-1,y+b),(x+a+1,y+b)],light)

def route_art(flags_raised=True):
    # Restrained repeating micro-textures keep the houses dominant in motion.
    for x in range(-64,W+80,16):
        for dy in (-98,-69,-24,68,92,119):
            y=curb(x)+dy
            if ((x//16+dy)%4)==0:
                line([(x,y),(x+1,y+1),(x+3,y)],leaf)
    for v,width,c in [(-13,12,stone),(-11,9,light),(-2,2,linen),(0,54,road),
                      (0,2,stone),(2,1,ink),(54,2,ink),(56,2,light),(58,2,leaf)]:
        patch(-320,v,1900,width,c)
    for u in range(-64,W+64,32):
        stroke_uv((u,-12),(u,-2),stone)
        stroke_uv((u,0),(u,2),road)
    for u in range(-64,W+64,48):
        patch(u,31,13,1,stone)
        patch(u+1,31,10,1,light)
    lots = []
    for i,x in enumerate(range(18,W+64,128)):
        # Lot zero and the far boundary are the houses either side of the route.
        active=1<=i<=8
        sub=active and i not in (3,6)
        ux=x-12
        driveway=x+45
        patch(driveway,-60,15,61,stone)
        for v in [-42,-22,-8]:
            stroke_uv((driveway+1,v),(driveway+14,v),road)
        stroke_uv((driveway,1),(driveway+15,1),light)
        patch(x+8,-31,7,18,stone)
        patch(x+9,-31,5,18,light)
        for v in [-23,-18]:
            stroke_uv((x+9,v),(x+14,v),stone)
        # Behind the cottage the fence gives a continuous property boundary.
        fence(x-8,-73,24)
        tree(x+6,curb(x+6)-77,1.0)
        if i%2:
            tree(x+70,curb(x+70)-81,.8)
        # The alternate roof color and painted shutters distinguish closed houses.
        before=art.copy() if active and not sub else None
        cottage(ux,-32,49,23,22)
        if before is not None:
            bounds=(max(0,x-82),max(0,curb(x)-111),min(W,x+45),min(H,curb(x)-13))
            a,b,c,e=bounds
            if c>a and e>b:
                new=art.crop(bounds)
                old=before.crop(bounds)
                pixels=new.load(); prior=old.load()
                for yy in range(new.height):
                    for xx in range(new.width):
                        color=pixels[xx,yy]
                        if color!=prior[xx,yy] and color in (terra,wine,clay):
                            pixels[xx,yy]={terra:road,wine:ink,clay:stone}[color]
                art.paste(new,(a,b))
        # The tree and flowerbed exchange positions on alternate lots.
        where=x+43 if i%2 else x+59
        tree(where,curb(where)-22,.8)
        if i%2: flowerbed(x-36,curb(x-36)-18)
        else: fence(x-28,-21,6)
        if active:
            mailbox(x,sub,flags_raised)
            lots.append(dict(lot=i,subscriber=sub,mailbox={"x":x,"lane":-16},
                             porch={"x":x-18,"lane":-29}))
        # Storm drains fixed into the outside edge of the sidewalk.
        u=x+58
        patch(u,3,9,3,ink)
        for j in (1,3,5,7): stroke_uv((u+j,3),(u+j,5),road)
    cars=[]
    for center in (354,866):
        wagon(center-15-43,43)
        cars.append(dict(x=center,lane=47,halfWidth=13,halfLane=4))
    return {"worldWidth":W,"worldHeight":H,"curbIntercept":626,"lots":lots,"parkedCars":cars}

def reduce_patterns(tiles,positions,limit,protected=()):
    # Repeat each original indexed tile whenever possible. For the remaining
    # low-use patterns pick the nearest drawing in the same 2-bit shade order.
    # Black-to-paper differences count more than adjacent-shade substitutions.
    count=len(tiles)
    if count<=limit: return np.arange(count)
    f=tiles.reshape(count,64).astype(np.float32)
    norm=(f*f).sum(1)
    dist=np.maximum((norm[:,None]+norm[None,:])-2*(f@f.T),0)
    np.fill_diagonal(dist,np.inf)
    usage=np.bincount(positions,minlength=count).astype(np.float32)
    live=np.ones(count,dtype=bool)
    while live.sum()>limit:
        costs=dist.min(1)*np.sqrt(usage)
        costs[list(protected)]=np.inf
        costs[~live]=np.inf
        discard=int(np.argmin(costs))
        near=int(np.argmin(dist[discard]))
        usage[near]+=usage[discard]
        live[discard]=False
        dist[:,discard]=np.inf
    for i in np.nonzero(live)[0]: dist[i,i]=0
    return np.argmin(dist,1)

def pack(values):
    parts=[]
    for value,group in groupby(values):
        n=sum(1 for _ in group)
        parts.append(f"{value:02x}"+("!" if n==1 else f"{n:x}+"))
    return "".join(parts)

def write_json(path,obj):
    path.write_text(json.dumps(obj,indent=2)+"\n")

def encode_street(art, palettes, key, name, symbol, palette_name, flag, protect_flags=False):
    def resource_id(part):
        return str(uuid5(NAMESPACE_URL, f"paperboy/{key}/{part}"))
    # First quantize identical source tiles together. A typical lot has many
    # repeated curb, fence and roof patterns across the entire 1152 px route.
    rgb=np.asarray(art)
    rows=rgb.reshape(H//8,8,W//8,8,3).transpose(0,2,1,3,4).reshape(-1,8,8,3)
    source,at=np.unique(rows.reshape(-1,192),return_inverse=True,axis=0)
    colors=np.asarray(palettes,dtype=np.int32)
    in_tiles=source.reshape(-1,64,3).astype(np.int32)
    selected=[]; encoded=[]; flag_tiles=[]
    for pixels in in_tiles:
        err=((pixels[:,None,None,:]-colors[None,:,:,:])**2*np.array([.32,.54,.14])).sum(-1)
        scores=err.min(-1)
        cost=scores.sum(0)+scores.max(0)*.5
        if protect_flags:
            cost[5] = np.inf  # Reserve the signal color for subscribers.
        p=int(cost.argmin())
        # The strong red vane on each subscriber box must survive all tile borders.
        if np.any(np.all(pixels==flag,axis=1)):
            p=5
            flag_tiles.append(len(encoded))
        selected.append(p)
        encoded.append(err[:,p].argmin(-1))
    encoded=np.array(encoded,dtype=np.uint8)
    patterns,ids=np.unique(encoded,axis=0,return_inverse=True)
    positions=ids[at]
    protected=set(ids[flag_tiles]) if protect_flags else set()
    mapping=reduce_patterns(patterns,positions,BUDGET,protected)
    tiles=patterns[mapping[positions]].reshape(-1,8,8)
    slots=np.asarray(selected)[at]
    def raster(array):
        return array.reshape(H//8,W//8,8,8,3).transpose(0,2,1,3,4).reshape(H,W,3).astype(np.uint8)
    full=raster(colors[slots[:,None,None],tiles])
    mono=np.asarray([(224,248,207),(134,192,108),(48,104,80),(7,24,33)])
    imgdir=PROJECT/"assets"/"backgrounds"
    Image.fromarray(full).save(OUT/f"{key}.png")
    Image.fromarray(raster(mono[tiles])).save(imgdir/f"{key}.png")
    write_json(imgdir/f"{key}.png.gbsres",dict(_resourceType="background",id=resource_id("bg"),name=name,
               symbol=symbol,tileColors=pack(slots),filename=f"{key}.png",
               width=W//8,height=H//8,imageWidth=W,imageHeight=H,autoColor=False))
    table=[["#%02X%02X%02X"%c for c in pal] for pal in palettes]
    write_json(OUT/f"{key}-pal.json",table)
    for n,pal in enumerate(table):
        write_json(PROJECT/"project"/"palettes"/f"{key}_{n}.gbsres",dict(_resourceType="palette",
                   id=resource_id(f"palette/{n}"),name=f"{palette_name} {n+1}",colors=[c[1:] for c in pal]))
    print(f"{len(patterns)} source tile patterns; {len(set(mapping[positions]))} cartridge patterns")
    print("background",resource_id("bg"),"palettes",*[resource_id(f"palette/{i}") for i in range(len(table))])

def encode():
    encode_street(art, palettes, "route", "Maple Morning Route", "bg_maple_route", "Maple route", jersey)
if __name__=="__main__":
    layout=route_art()
    encode()
    write_json(OUT/"route-layout.json",layout)

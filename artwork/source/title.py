"""Prepare the original illustrated cover for a 160 x 144 GBC Logo scene.

Run with Python 3, NumPy and Pillow. The source illustration lives beside this
script. Use --crop LEFT TOP RIGHT BOTTOM to change the framing (source pixels).
"""
import argparse
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

SCREEN = (160, 144)
SOURCE = Path(__file__).resolve().parent
FONT = {
    "P": ("1110","1001","1110","1000","1000"),
    "R": ("1110","1001","1110","1010","1001"),
    "E": ("1111","1000","1110","1000","1111"),
    "S": ("0111","1000","0110","0001","1110"),
    "T": ("11111","00100","00100","00100","00100"),
    "A": ("0110","1001","1111","1001","1001"),
    " ": ("00",)*5,
}


def oklab(rgb):
    """Lightness/chroma distance, with a little extra weight for colored ink."""
    v = np.asarray(rgb, dtype=np.float32) / 255
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    cones = v @ np.array([[.41222147,.21190350,.08830246],
                          [.53633254,.68069955,.28171884],
                          [.05144599,.10739696,.62997870]], dtype=np.float32)
    return np.cbrt(cones) @ np.array([[.21045426,1.9779985,.02590404],
                                     [.79361779,-2.4285922,.78277177],
                                     [-.00407205,.45059371,-.80867577]], dtype=np.float32) * (1,1.17,1.17)


def distances(a, b):
    return np.maximum(0, (a*a).sum(-1)[:,None] + (b*b).sum(-1)[None,:] - 2*a@b.T)


def rgb555(rgb):
    codes = np.clip(np.rint(rgb * (31/255)), 0, 31).astype(np.uint8)
    return (codes << 3) | (codes >> 2)


def target_image(master, crop, framing, size):
    image = ImageOps.exif_transpose(Image.open(master)).convert("RGB")
    if crop:
        l,t,r,b = crop
        if not (0 <= l < r <= image.width and 0 <= t < b <= image.height):
            raise ValueError(f"Crop {crop} extends outside source size {image.size}")
        image = image.crop(crop)
    if framing == "cover":
        image = ImageOps.fit(image, size, method=Image.Resampling.LANCZOS)
    elif framing == "contain":
        fitted = ImageOps.contain(image, size, method=Image.Resampling.LANCZOS)
        top = (size[1]-fitted.height)//2
        left = (size[0]-fitted.width)//2
        pixels = np.pad(np.asarray(fitted), ((top,size[1]-fitted.height-top),
                        (left,size[0]-fitted.width-left),(0,0)), mode="edge")
        image = Image.fromarray(pixels)
    else:
        image = image.resize(size, Image.Resampling.LANCZOS)
    return image


# Source pigments: navy outline, cobalt sky, periwinkle denim, newsprint,
# complexion, the yellow cap, scarlet bike and neutral steel pedal.
PIGMENTS = [(8,16,55),(0,88,224),(98,137,246),(250,246,225),
            (247,198,153),(255,230,9),(247,55,40),(159,159,158)]


def ink_coverage(master, crop, framing):
    # Separate pigments before reducing the frame. Averaging paper and outline
    # directly would introduce gray dots in features, letters and hat details.
    scale=4
    image=target_image(master,crop,framing,(SCREEN[0]*scale,SCREEN[1]*scale))
    ink=rgb555(np.array(PIGMENTS,dtype=np.float32))
    pixels=oklab(np.asarray(image).reshape(-1,3))
    nearest=distances(pixels,oklab(ink)).argmin(1).reshape(144,scale,160,scale)
    cover=np.stack([(nearest==i).mean((1,3)) for i in range(len(ink))],axis=2)
    # Favour the central group of subpixels at ties; preserve fine drawn lines.
    centre=nearest[:,1:3,:,1:3]
    for i in range(len(ink)):
        cover[:,:,i]+=(centre==i).mean((1,3))*.25
    cover[:,:,0]*=1.08
    return ink[cover.argmax(2)], ink


def choose_palettes(ink, source, plate_tiles):
    """Select eight ink quartets against the color content of all 360 tiles."""
    lab = oklab(ink)
    color_distance = distances(lab,lab)
    per_pixel = distances(source,lab)
    best_color = per_pixel.argmin(1).reshape(144,160)
    tiles = best_color.reshape(18,8,20,8).transpose(0,2,1,3).reshape(-1,64)
    tile_hist = np.zeros((len(tiles),len(ink)),dtype=np.float32)
    for i,tile in enumerate(tiles):
        tile_hist[i] = np.bincount(tile,minlength=len(ink))
    # A small, distinct accent (e.g. the eye or newspaper's ink) has greater
    # visual weight than its raw pixel count. Omit the area covered by the key.
    tile_hist **= .84
    tile_hist[plate_tiles] = 0
    quartets = np.array(list(combinations(range(len(ink)),min(4,len(ink)))),dtype=np.uint8)
    if len(quartets) == 1: return ink[quartets]
    # Cost of each quartet for each histogram, computed in bounded chunks.
    costs = np.empty((len(tiles),len(quartets)),dtype=np.float32)
    for start in range(0,len(quartets),2048):
        subset = quartets[start:start+2048]
        nearest = color_distance[subset].min(1).astype(np.float32)
        costs[:,start:start+len(subset)] = tile_hist @ nearest.T
    picks = [int(costs.sum(axis=0).argmin())]
    best = costs[:,picks[0]].copy()
    for _ in range(min(8,len(quartets))-1):
        improvement = np.maximum(0,best[:,None]-costs).sum(axis=0)
        choice = int(improvement.argmax())
        if choice in picks or improvement[choice] <= 0: break
        picks.append(choice)
        best = np.minimum(best,costs[:,choice])
    # Optimize each palette while holding the seven others fixed.
    if len(picks)>1:
        for _ in range(12):
            prev = picks.copy()
            for i in range(len(picks)):
                alt = costs[:,picks[:i]+picks[i+1:]].min(1)
                improvement = np.maximum(0,alt[:,None]-costs).sum(0)
                picks[i] = int(improvement.argmax())
            if prev==picks: break
    return ink[quartets[picks]]


def print_cover(source, palettes):
    """Per-tile ink assignment from the actual image, without dithering."""
    pixels = source.reshape(18,8,20,8,3).transpose(0,2,1,3,4).reshape(-1,64,3)
    printed = np.zeros((360,64,3),dtype=np.uint8)
    costs = np.full(360,np.inf)
    for pal in palettes:
        d = distances(pixels.reshape(-1,3),oklab(pal)).reshape(360,64,len(pal))
        selected = d.argmin(2)
        nearest = d.min(2)
        err = nearest.sum(1) + 1.8*nearest.max(1)
        better = err<costs
        printed[better] = pal[selected[better]]
        costs[better] = err[better]
    return Image.fromarray(printed.reshape(18,20,8,8,3).transpose(0,2,1,3,4).reshape(144,160,3))


def prompt(im, palettes):
    # Eight complete hardware tiles form a clean tab on the last row. Use an
    # existing high-contrast palette with a dark navy and bright paper color.
    target = oklab([[18,27,50],[255,248,218]])
    pal = min(palettes,key=lambda p: distances(target,oklab(p)).min(1).sum())
    dark,light = [tuple(pal[n]) for n in distances(target,oklab(pal)).argmin(1)]
    d = ImageDraw.Draw(im)
    d.rectangle((48,136,111,143),fill=dark)
    s = "PRESS START"
    widths = [len(FONT[c][0]) for c in s]
    x = 80 - (sum(widths) + len(s)-1)//2
    for c,w in zip(s,widths):
        for y,row in enumerate(FONT[c]):
            for i,v in enumerate(row):
                if v=="1": d.point((x+i,138+y),fill=light)
        x += w+1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=SOURCE/"title-cover-master.png")
    parser.add_argument("--output",type=Path,default=SOURCE.parent/"native")
    parser.add_argument("--crop",nargs=4,type=int)
    parser.add_argument("--framing",choices=("stretch","contain","cover"),default="stretch")
    args = parser.parse_args()
    rgb,swatches = ink_coverage(args.input,args.crop,args.framing)
    lab = oklab(rgb.reshape(-1,3))
    palettes = choose_palettes(swatches,lab,np.arange(346,354))
    out = print_cover(lab,palettes)
    prompt(out,palettes)
    palette_sets = [set(map(tuple,pal)) for pal in palettes]
    for y in range(0,144,8):
        for x in range(0,160,8):
            colors = {c for n,c in out.crop((x,y,x+8,y+8)).getcolors()}
            assert any(colors<=p for p in palette_sets), (x,y)
    args.output.mkdir(parents=True,exist_ok=True)
    out.save(args.output/"title.png")
    table = [["#%02X%02X%02X"%tuple(c) for c in pal] for pal in palettes]
    (args.output/"title-pal.json").write_text(json.dumps(table,indent=2)+"\n")
    print(f"{len(palettes)} RGB555 palettes, 360 verified 8x8 tiles")


if __name__ == "__main__":
    main()

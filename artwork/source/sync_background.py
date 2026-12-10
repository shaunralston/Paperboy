"""Encode a color study into its existing GB Studio background and scene palettes.

Run after editing the art, e.g. python artwork/source/sync_background.py maple.
Scene scripts, the camera, collision data and project settings are preserved.
"""
from argparse import ArgumentParser
from itertools import groupby
from pathlib import Path
import json

from PIL import Image, ImageColor

ARTWORK = Path(__file__).resolve().parents[1]
PROJECT = ARTWORK.parent
SHADES = [ImageColor.getrgb(c) for c in ("#e0f8cf", "#86c06c", "#306850", "#071821")]


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def encode_runs(values):
    result = []
    for value, repeats in groupby(values):
        n = sum(1 for _ in repeats)
        suffix = "!" if n == 1 else f"{n:x}+"
        result.append(f"{value:02x}{suffix}")
    return "".join(result)


def sync(key):
    original = Image.open(ARTWORK / "native" / f"{key}.png").convert("RGB")
    raw = read(ARTWORK / "native" / f"{key}-pal.json")
    palettes = [[ImageColor.getrgb(c) for c in p] for p in raw]
    if not (1 <= len(palettes) <= 8 and all(1 <= len(p) <= 4 for p in palettes)):
        raise ValueError("Use one to eight palettes, with one to four colors per palette.")

    directory = PROJECT / "assets" / "backgrounds"
    metadata_path = directory / f"{key}.png.gbsres"
    background = read(metadata_path)
    if original.size != (background["imageWidth"], background["imageHeight"]):
        raise ValueError("Keep this study at its original dimensions.")
    palette_paths = [PROJECT / "project" / "palettes" / f"{key}_{i}.gbsres" for i in range(len(raw))]
    resources = [read(path) for path in palette_paths]
    indexed = Image.new("RGB", original.size)
    slots = []
    for y in range(0, original.height, 8):
        for x in range(0, original.width, 8):
            tile = original.crop((x, y, x + 8, y + 8))
            colors = {c for _, c in tile.getcolors()}
            slot = next((i for i, pal in enumerate(palettes) if colors.issubset(pal)), None)
            if slot is None:
                raise ValueError(f"Tile at ({x}, {y}) uses colors outside a single supplied palette.")
            slots.append(slot)
            palette = palettes[slot]
            source = tile.load()
            remapped = [SHADES[palette.index(source[col, row])] for row in range(8) for col in range(8)]
            tile.putdata(remapped)
            indexed.paste(tile, (x, y))

    background["tileColors"] = encode_runs(slots)
    indexed.save(directory / background["filename"])
    write(metadata_path, background)
    for path, resource, colors in zip(palette_paths, resources, raw):
        entries = [color.lstrip("#").upper() for color in colors]
        resource["colors"] = (entries + [entries[-1]] * 3)[:4]
        write(path, resource)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("screen", choices=("title", "maple", "sunset", "blue", "proof"))
    sync(parser.parse_args().screen)

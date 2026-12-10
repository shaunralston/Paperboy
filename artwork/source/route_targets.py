"""Export the three street drawings' delivery targets and parked-car footprints."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAYOUTS = ("route-layout.json", "route_sunset-layout.json", "route_blue-layout.json")
streets = [json.loads((ROOT / "artwork/native" / name).read_text()) for name in LAYOUTS]
lines = [
    "/* Generated from the three route layouts by route_targets.py */",
    "typedef struct { uint16_t box_x, porch_x; int8_t box_lane, porch_lane; uint8_t subscriber; } maple_lot_t;",
    "typedef struct { uint16_t x; uint8_t lane, radius_x, radius_lane; } maple_car_t;",
    "static const maple_lot_t route_lots[][8] = {",
]
for street in streets:
    lots = street["lots"]
    if len(lots) != 8 or sum(lot["subscriber"] for lot in lots) != 6:
        raise ValueError("Each route needs eight lots and six subscribers for the HUD.")
    lines.append("    {")
    for lot in lots:
        box, porch = lot["mailbox"], lot["porch"]
        values = box["x"], porch["x"], box["lane"], porch["lane"], int(lot["subscriber"])
        lines.append("        {%d, %d, %d, %d, %d}," % values)
    lines.append("    },")
lines += ["};", "static const maple_car_t route_cars[][2] = {"]
for street in streets:
    if len(street["parkedCars"]) != 2:
        raise ValueError("Each route reserves two collision bits for parked cars.")
    lines.append("    {")
    for car in street["parkedCars"]:
        values = tuple(car[k] for k in ("x", "lane", "halfWidth", "halfLane"))
        lines.append("        {%d, %d, %d, %d}," % values)
    lines.append("    },")
lines += ["};", ""]
(ROOT / "plugins/maple_route/engine/include/maple_targets.h").write_text("\n".join(lines))

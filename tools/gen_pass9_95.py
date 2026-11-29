#!/usr/bin/env python3
"""gen_pass9_95.py - pass 9-95: Nether research stations sit on a cavern floor. Run after 9_93; safe to re-run.

A vanilla jigsaw start in the Nether can only use a fixed height (heightmaps read the bedrock roof), so the stations
landed at a random y 40-70: inside netherrack masses or on top of them. They now use Lithostitched (in the pack):
  lithostitched:jigsaw     start_projection "floor": from a start y sampled at SCAN, walk down the noise column to the
                           first solid block under air (a cave floor) and put the hall's ground level there.
  lithostitched:delegating spawn_condition height_filter: only keep starts whose floor is FLOOR_MIN..FLOOR_MAX, which
                           drops floors under the lava sea (lava isn't solid, so the walk goes through it) and anything
                           too close to the ceiling for the 20-26 tall buildings.
beard_box stays: it clears the cavern around the pieces and fills under them. Building stilts (9-76) are unchanged; the
hall (start piece) has none, so its floor is what lands on the cave floor.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "datapack/data/dying_world/worldgen/structure"
SCAN = (64, 100)
FLOOR_MIN, FLOOR_MAX = 33, 90

for name in ("research_nether", "research_nether_derelict"):
    p = S / f"{name}.json"
    j = json.loads(p.read_text())
    d = j["delegate"] if j.get("type") == "lithostitched:delegating" else j
    d["type"] = "lithostitched:jigsaw"
    d["start_height"] = {"type": "minecraft:uniform", "min_inclusive": {"absolute": SCAN[0]}, "max_inclusive": {"absolute": SCAN[1]}}
    d["start_projection"] = "floor"
    d.pop("project_start_to_heightmap", None)
    out = {"type": "lithostitched:delegating", "delegate": d,
           "spawn_condition": {"type": "lithostitched:height_filter", "range_type": "absolute",
                               "permitted_range": {"min_inclusive": FLOOR_MIN, "max_inclusive": FLOOR_MAX}}}
    p.write_text(json.dumps(out, indent=2) + "\n")
print(f"9-95: Nether stations snap to cave floors (scan from y{SCAN[0]}-{SCAN[1]}, floor y{FLOOR_MIN}-{FLOOR_MAX})")

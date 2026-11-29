#!/usr/bin/env python3
"""gen_pass9_96.py - pass 9-96: Incision's Eroded Yard out, its gore kept as flesh pockets. Run after 9_95; re-runnable.

The Eroded Yard biome itself is swapped for Crimson Forest by kskills_perks 1.3.0 (worldgen.nether_biome_swaps: Incision
injects the biome in code at server start, too late for Biome Replacer). This pass is the data side:
1. Flesh pockets: the gore / eye / nerve / mouth growths re-placed in Crimson Forest (blood) and a smaller watcher set
   in Soul Sand Valley (souls), NeoVitae flavour. All pieces share minecraft:noise_based_count (the same biome-info
   noise), so they cluster together in pockets instead of carpeting the biome; peak density ~40% of Incision's own.
2. Spawns: Purger, See, Seer in Crimson Forest; See, Seer in Soul Sand Valley. Thump is gone (no drops).
3. Incision overrides (neoforge:none) for the Eroded Yard extras that must never generate, even while an old kskills_perks
   leaves the biome in: weatherrack pillars / spikes / fill / ceiling erosion, Mooch patches, Thump spawns.
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "datapack/data"
FULL = {"type": "minecraft:uniform", "min_inclusive": {"above_bottom": 4}, "max_inclusive": {"below_top": 4}}
NOISE = {"noise_factor": 96.0, "noise_offset": -0.35}      # count > 0 only where biome-info noise > 0.35
PEAK = 0.40                                              # pocket centre vs Incision's own density

# name: (Incision count, count_on_every_layer?, generation step)
FLESH = {
    "bloodstalkgen": (95, False, "local_modifications"), "incisiorgoreshed": (80, False, "vegetal_decoration"),
    "goredrop": (50, True, "raw_generation"), "goreysplatceiling": (12, True, "top_layer_modification"),
    "carrionsplat": (60, False, "top_layer_modification"), "hamstringgen": (75, False, "vegetal_decoration"),
    "blinkinghamstringgen": (90, False, "top_layer_modification"), "eyeballgrowth": (85, False, "top_layer_modification"),
    "lashgrowth": (20, False, "top_layer_modification"), "mouthgen": (18, False, "vegetal_decoration"),
    "incisorgen": (19, False, "vegetal_decoration"), "nerve_1": (100, False, "raw_generation"),
}
SETS = {"crimson_forest": list(FLESH), "soul_sand_valley": ["eyeballgrowth", "lashgrowth", "nerve_1", "carrionsplat"]}
SPAWNS = {"crimson_forest": [("purger", 1, 1, 1), ("see", 2, 2, 4), ("seer", 1, 1, 1)],
          "soul_sand_valley": [("see", 2, 2, 3), ("seer", 1, 1, 1)]}
OFF = ["weatherrackpillars", "weatherrackspikes", "weatherrackspikes_2", "weatherrackfill", "ceilingerosion", "moochgen", "thump"]


def w(path, j):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(j, indent=2) + "\n")


def placed(name, biome):
    count, layered, _ = FLESH[name]
    scale = 0.5 if biome == "soul_sand_valley" else 1.0
    ratio = round(count * PEAK * scale / (1 + NOISE["noise_offset"]), 1)
    pl = [{"type": "minecraft:noise_based_count", "noise_to_count_ratio": max(1, int(ratio)), **NOISE},
          {"type": "minecraft:in_square"}]
    if layered:                                    # Incision placed these on every cave layer (floors/ceilings)
        pl = [{"type": "minecraft:noise_based_count", "noise_to_count_ratio": max(1, int(ratio / 6)), **NOISE},
              {"type": "minecraft:count_on_every_layer", "count": 1}]
    pl += [{"type": "minecraft:height_range", "height": FULL}, {"type": "minecraft:biome"}]
    return {"feature": f"incision:{name}", "placement": pl}


def main():
    n = 0
    for biome, names in SETS.items():
        steps = {}
        for name in names:
            w(D / f"dying_world/worldgen/placed_feature/incision/{biome}/{name}.json", placed(name, biome)); n += 1
            steps.setdefault(FLESH[name][2], []).append(f"dying_world:incision/{biome}/{name}")
        for step, feats in steps.items():
            w(D / f"dying_world/neoforge/biome_modifier/incision_flesh_{biome}_{step}.json",
              {"type": "neoforge:add_features", "biomes": f"minecraft:{biome}", "features": feats, "step": step})
        w(D / f"dying_world/neoforge/biome_modifier/incision_spawns_{biome}.json",
          {"type": "neoforge:add_spawns", "biomes": f"minecraft:{biome}",
           "spawners": [{"type": f"incision:{m}", "weight": wt, "minCount": lo, "maxCount": hi} for m, wt, lo, hi in SPAWNS[biome]]})
    for name in OFF:
        w(D / f"incision/neoforge/biome_modifier/{name}_biome_modifier.json", {"type": "neoforge:none"})
    print(f"9-96: {n} flesh-pocket features in {len(SETS)} biomes, spawns added, {len(OFF)} Incision modifiers switched off")


if __name__ == "__main__":
    main()

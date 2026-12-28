#!/usr/bin/env python3
"""Replace the first-pass armor assets with fitted, clean GeoArmorRenderer models."""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("src/main/resources/assets/farthorror")
GEO = ROOT / "geo/armor"
TEX = ROOT / "textures/armor"
ANIM = ROOT / "animations/armor"
for folder in (GEO, TEX, ANIM):
    folder.mkdir(parents=True, exist_ok=True)

# All decorative geometry is merged into the eight bones understood by
# GeckoLib's GeoArmorRenderer. No free-standing child bones are used.
# UV rectangles are unique per cuboid to avoid accidental atlas overlaps.

def make_set(name, palette, extras):
    bones = []
    uv_rects = []
    def add_cube(cubes, origin, size, uv, role="armor", inflate=0.0):
        c = {"origin": list(origin), "size": list(size), "uv": list(uv)}
        if inflate:
            c["inflate"] = inflate
        cubes.append(c)
        u, v = uv
        w = int(math.ceil(2 * (size[0] + size[2])))
        h = int(math.ceil(size[1] + size[2]))
        uv_rects.append((u, v, min(127, u+w-1), min(127, v+h-1), role))

    def bone(name, pivot, pieces):
        cubes = []
        for p in pieces:
            add_cube(cubes, p[0], p[1], p[2], p[3], p[4] if len(p) > 4 else 0.0)
        bones.append({"name": name, "pivot": list(pivot), "cubes": cubes})

    # Head: shell, face guard, brow, rear rim and set-specific crown details.
    head = [
        ((-4.25, 24.0, -4.25), (8.5, 8.0, 8.5), (0, 0), "armor"),
        ((-3.55, 24.8, -4.95), (7.1, 4.1, 0.9), (36, 0), "accent"),
        ((-4.35, 28.1, -4.90), (8.7, 1.25, 0.8), (54, 0), "trim"),
        ((-4.15, 24.4, 3.95), (8.3, 6.7, 0.65), (74, 0), "dark"),
    ]
    if name == "ritual":
        head += [
            ((-4.0, 30.1, -0.75), (1.25, 2.7, 1.35), (82, 0), "accent"),
            ((2.75, 30.1, -0.75), (1.25, 2.7, 1.35), (90, 0), "accent"),
            ((-0.7, 31.0, -1.0), (1.4, 1.8, 1.5), (98, 0), "trim"),
        ]
    elif name == "stalker":
        head += [
            ((-4.45, 28.6, -1.0), (1.0, 3.0, 4.2), (82, 0), "dark"),
            ((3.45, 28.6, -1.0), (1.0, 3.0, 4.2), (90, 0), "dark"),
            ((-2.0, 31.0, -2.0), (4.0, 1.0, 3.0), (98, 0), "accent"),
        ]
    else:
        head += [
            ((-4.0, 28.3, -1.0), (1.4, 2.2, 1.5), (82, 0), "trim"),
            ((2.6, 28.3, -1.0), (1.4, 2.2, 1.5), (90, 0), "trim"),
            ((-3.2, 23.8, -5.0), (6.4, 1.4, 1.0), (98, 0), "accent"),
        ]
    bone("armorHead", (0, 24, 0), head)

    # Torso overlays remain part of the torso bone, so they cannot float.
    body = [
        ((-4.15, 12.0, -2.15), (8.3, 12.0, 4.3), (0, 20), "armor"),
        ((-4.45, 21.3, -2.55), (8.9, 2.5, 5.1), (28, 20), "trim"),
        ((-3.55, 16.2, -2.75), (7.1, 4.0, 0.65), (57, 20), "accent"),
        ((-4.15, 12.5, -2.72), (8.3, 1.2, 0.65), (74, 20), "trim"),
        ((-3.5, 14.0, 2.05), (7.0, 8.0, 0.55), (94, 20), "dark"),
    ]
    if name == "ritual":
        body += [
            ((-1.0, 18.0, -3.0), (2.0, 2.2, 0.45), (114, 20), "accent"),
        ]
    elif name == "stalker":
        body += [
            ((-3.2, 7.5, 2.35), (6.4, 8.5, 0.75), (114, 20), "dark"),
        ]
    else:
        body += [
            ((-3.4, 17.0, -3.05), (6.8, 1.0, 0.45), (114, 20), "trim"),
        ]
    bone("armorBody", (0, 24, 0), body)

    # Arms use the vanilla player pivots and are slightly padded, not oversized.
    for side, sign, u_base, u_shoulder, u_bracer in (
        ("Right", -1, 0, 18, 40),
        ("Left", 1, 62, 80, 102),
    ):
        x0 = -7.0 if sign < 0 else 3.0
        shoulder_x = -7.55 if sign < 0 else 2.35
        bracer_x = -7.25 if sign < 0 else 2.75
        arm = [
            ((x0, 10.0, -2.28), (4.0, 12.0, 4.56), (u_base, 40), "armor"),
            ((shoulder_x, 18.2, -2.75), (5.1, 3.4, 5.5), (u_shoulder, 40), "accent" if name != "stalker" else "dark"),
            ((bracer_x, 10.5, -2.75), (4.5, 5.0, 5.5), (u_bracer, 40), "trim"),
        ]
        if name == "ritual":
            arm.append((((-7.5 if sign < 0 else 2.5), 17.6, -3.05), (5.0, 1.0, 0.55), (u_bracer+20 if sign < 0 else 112, 40), "accent"))
        elif name == "crawler":
            arm.append((((-7.2 if sign < 0 else 2.8), 10.0, -3.0), (4.4, 1.3, 0.65), (u_bracer+20 if sign < 0 else 112, 40), "trim"))
        bone("armor" + side + "Arm", (-5 if sign < 0 else 5, 22, 0), arm)

    # Leggings and boots have separate renderer bones, matching armor slots.
    for side, sign, u_leg, u_knee, u_boot in (
        ("Right", -1, 0, 18, 0),
        ("Left", 1, 38, 56, 24),
    ):
        leg_x = -3.9 if sign < 0 else -0.1
        knee_x = -4.15 if sign < 0 else -0.35
        leg = [
            ((leg_x, 0.0, -2.25), (4.0, 12.0, 4.5), (u_leg, 64), "armor"),
            ((knee_x, 5.2, -2.72), (4.5, 3.5, 5.4), (u_knee, 64), "accent" if name != "stalker" else "dark"),
        ]
        if name == "crawler":
            leg.append((((-4.0 if sign < 0 else -0.2), 1.0, -3.0), (4.2, 1.2, 0.6), (78 if sign < 0 else 98, 64), "trim"))
        bone("armor" + side + "Leg", (-1.9 if sign < 0 else 1.9, 12, 0), leg)
        boot_x = -4.1 if sign < 0 else -0.3
        boot = [
            ((boot_x, -0.2, -3.15), (4.4, 3.4, 6.2), (u_boot, 92), "trim"),
        ]
        bone("armor" + side + "Boot", (-1.9 if sign < 0 else 1.9, 12, 0), boot)

    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": "geometry.farthorror." + name + "_armor",
                "texture_width": 128,
                "texture_height": 128,
                "visible_bounds_width": 2.4,
                "visible_bounds_height": 3.0,
                "visible_bounds_offset": [0, 1.35, 0]
            },
            "bones": bones
        }]
    }
    (GEO / (name + ".geo.json")).write_text(json.dumps(geo, indent=2), encoding="utf-8")

    # A deliberately restrained pixel-art atlas: flat material blocks, bevels,
    # panel seams and a few bright accents instead of random visual noise.
    base, dark, accent, trim, highlight = palette
    img = Image.new("RGBA", (128, 128), base + (255,))
    dr = ImageDraw.Draw(img)
    for x0, y0, x1, y1, role in uv_rects:
        if x1 <= x0 or y1 <= y0:
            continue
        color = {"armor": base, "dark": dark, "accent": accent, "trim": trim}.get(role, base)
        dr.rectangle((x0, y0, x1, y1), fill=color + (255,))
        dr.line((x0, y0, x1, y0), fill=highlight + (255,))
        dr.line((x0, y0, x0, y1), fill=highlight + (255,))
        dr.line((x0, y1, x1, y1), fill=dark + (255,))
        dr.line((x1, y0, x1, y1), fill=dark + (255,))
        # Fine engraved seams; all detail remains aligned to the 128px atlas.
        for xx in range(x0 + 4, x1, 6):
            dr.line((xx, y0 + 2, xx, y1 - 2), fill=dark + (255,))
        if y1 - y0 >= 4:
            yy = y0 + max(2, (y1-y0)//3)
            dr.line((x0 + 2, yy, x1 - 2, yy), fill=accent + (255,))
        # Sparse rivets, not visual static.
        if x1 - x0 >= 7 and y1 - y0 >= 6:
            for px, py in ((x0+2, y0+2), (x1-2, y0+2), (x0+2, y1-2), (x1-2, y1-2)):
                dr.point((px, py), fill=highlight + (255,))
    img.save(TEX / (name + ".png"), optimize=True)

sets = {
    "ritual": ((25, 22, 27), (10, 10, 14), (137, 36, 43), (83, 78, 81), (194, 118, 83)),
    "stalker": ((23, 24, 39), (10, 12, 22), (91, 67, 151), (65, 69, 91), (155, 132, 203)),
    "crawler": ((61, 55, 39), (29, 28, 22), (111, 121, 57), (133, 119, 83), (190, 174, 123)),
}
for set_name, palette in sets.items():
    make_set(set_name, palette, None)

# The old idle clips animated detached child bones. Keep the controller names
# intact, but remove those tracks; fitted armor should follow the player rig.
for set_name in sets:
    animation = {
        "format_version": "1.8.0",
        "animations": {
            "animation." + set_name + ".idle": {
                "loop": True,
                "animation_length": 2.0,
                "bones": {}
            }
        }
    }
    (ANIM / (set_name + ".animation.json")).write_text(json.dumps(animation, indent=2), encoding="utf-8")

# Fail fast if an unsupported child bone slipped into the exported models.
expected = {"armorHead", "armorBody", "armorRightArm", "armorLeftArm",
            "armorRightLeg", "armorLeftLeg", "armorRightBoot", "armorLeftBoot"}
for path in GEO.glob("*.geo.json"):
    data = json.loads(path.read_text(encoding="utf-8"))
    actual = {b["name"] for b in data["minecraft:geometry"][0]["bones"]}
    if actual != expected:
        raise SystemExit(f"{path}: unexpected bone map: {sorted(actual)}")
print("Redesigned 3 armor sets: fitted vanilla armor bones, merged decorations, clean 128x128 atlases.")

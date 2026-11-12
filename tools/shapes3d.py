#!/usr/bin/env python3
"""The Vast family's held models: real shapes built from cuboids (orbs, a three-axis star, an egg, cut gems, a pearl,
wax seals, a crystal, a hammer), each with a small texture of its own drawn here. The same file is copied into each
mod's tools. The inventory keeps the flat sprite: the item
definition picks the shape for every other display context (`minecraft:select` on `minecraft:display_context`,
the way vanilla's trident does it).
"""
import math

T = "#shape"


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def shade(c, k):
    return tuple(max(0, min(255, round(v * k))) for v in c)


def blank():
    return [[(0, 0, 0, 0)] * 16 for _ in range(16)]


def box(f, t, uv, rotation=None, faces=None, uv_rot=None):
    """A cuboid from `f` to `t` whose faces all show texture region `uv` (or `faces`: {side: uv})."""
    out = {"from": list(f), "to": list(t), "faces": {}}
    for side in ("north", "south", "east", "west", "up", "down"):
        region = (faces or {}).get(side, uv)
        face = {"uv": list(region), "texture": T}
        if uv_rot and side in uv_rot:
            face["rotation"] = uv_rot[side]
        out["faces"][side] = face
    if rotation:
        out["rotation"] = rotation
    return out


# Held the way vanilla holds a tool (`item/handheld`): the model is drawn diagonally like a tool's sprite.
TOOL_DISPLAY = {
    "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.85, 0.85, 0.85]},
    "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4.0, 0.5], "scale": [0.85, 0.85, 0.85]},
    "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "fixed": {"rotation": [0, 180, 0], "scale": [1, 1, 1]},
}


def held_model(texture, elements, pose="block"):
    if pose == "tool":
        return {"parent": "minecraft:item/generated", "textures": {"shape": texture, "particle": texture},
                "elements": elements, "display": TOOL_DISPLAY}
    return {"parent": "minecraft:item/generated", "textures": {"shape": texture, "particle": texture},
            "elements": elements,
            # Held and dropped the way a block is (it is a solid thing, centred like one), a little larger.
            "display": {
                "gui": {"rotation": [30, 225, 0], "scale": [0.625, 0.625, 0.625]},
                "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.3, 0.3, 0.3]},
                "fixed": {"rotation": [0, 0, 0], "scale": [0.6, 0.6, 0.6]},
                "head": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.8, 0.8, 0.8]},
                "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.4, 0.4, 0.4]},
                "thirdperson_lefthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.4, 0.4, 0.4]},
                "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, 2.5, 0], "scale": [0.45, 0.45, 0.45]},
                "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, 2.5, 0], "scale": [0.45, 0.45, 0.45]},
            }}


# ---- the orb (the five cores) ------------------------------------------------------------------------------


def orb_texture(inner, outer, ring):
    """Rows 0-11: the orb's skin, lit from the top left; columns 13-15 of rows 0-2: the ring; 13-15 of 4-6: glow."""
    px = blank()
    for y in range(12):
        for x in range(12):
            t = min(1.0, math.hypot(x - 3, y - 3) / 12.0)
            c = mix(inner, outer, t)
            # A little grain, so the faces read as matter, not flat colour.
            if (x * 7 + y * 3) % 5 == 0:
                c = shade(c, 0.92)
            px[y][x] = (*c, 255)
    for y in range(3):
        for x in range(13, 16):
            px[y][x] = (*shade(ring, 1.1 if y == 0 else 0.9 if y == 2 else 1.0), 255)
    for y in range(4, 7):
        for x in range(13, 16):
            px[y][x] = (*mix(inner, (255, 255, 255), 0.5), 255)
    return px


def ball(f_y, t_y, radius, uv, centre=8.0):
    """A ball of `radius` sliced into one-pixel layers from `f_y` to `t_y`; each layer is a square with its
    corners cut (two crossed slabs), so it reads round from every side."""
    els = []
    for y in range(f_y, t_y):
        mid = y + 0.5 - centre
        r = math.sqrt(max(0.0, radius * radius - mid * mid))
        if r < 1:
            continue
        a = round(r * 2) / 2
        b = round(r * 0.72 * 2) / 2
        els.append(box((centre - a, y, centre - b), (centre + a, y + 1, centre + b), uv))
        if a != b:
            els.append(box((centre - b, y, centre - a), (centre + b, y + 1, centre + a), uv))
    return els


def orb_elements():
    skin = (0, 0, 12, 12)
    ring = (13, 0, 16, 3)
    els = ball(3, 13, 5.2, skin)
    # A thin ring round the orb's waist, tipped toward the viewer.
    tilt = {"angle": 22.5, "axis": "x", "origin": [8, 8, 8]}
    for f, t in (((1.5, 7.75, 1.5), (14.5, 8.25, 2)), ((1.5, 7.75, 14), (14.5, 8.25, 14.5)),
                 ((1.5, 7.75, 2), (2, 8.25, 14)), ((14, 7.75, 2), (14.5, 8.25, 14))):
        els.append(box(f, t, ring, rotation=tilt))
    return els


# ---- the star ------------------------------------------------------------------------------------------------


def star_texture(colours):
    """Band k (rows 3k..3k+2, k < 4): white at the middle fading to colour k at both ends. Rows 12-15: the heart."""
    px = blank()
    for k, col in enumerate(colours):
        for y in range(3 * k, 3 * k + 3):
            for x in range(16):
                t = abs(x - 7.5) / 7.5
                c = mix((255, 250, 235), col, min(1.0, t * 1.3))
                if y == 3 * k + 2:
                    c = shade(c, 0.8)
                px[y][x] = (*c, 255)
    for y in range(12, 16):
        for x in range(16):
            px[y][x] = (*mix((255, 255, 255), (255, 236, 190), ((x + y) % 4) / 6), 255)
    return px


def star_elements():
    band = [(0, 3 * k, 16, 3 * k + 2) for k in range(4)]
    tip = [(0, 3 * k, 2, 3 * k + 2) for k in range(4)]
    heart = (4, 12, 12, 16)
    els = [box((5.5, 5.5, 5.5), (10.5, 10.5, 10.5), heart)]
    # The long points: across, up and through.
    els.append(box((0, 7, 7), (16, 9, 9), band[0], faces={"east": tip[0], "west": tip[0]}))
    els.append(box((7, 0, 7), (9, 16, 9), band[1], faces={"up": tip[1], "down": tip[1]},
                   uv_rot={"north": 90, "south": 90, "east": 90, "west": 90}))
    els.append(box((7, 7, 2), (9, 9, 14), band[3], faces={"north": tip[3], "south": tip[3]},
                   uv_rot={"east": 90, "west": 90, "up": 90, "down": 90}))
    # The short points on the diagonals.
    for angle in (45, -45):
        els.append(box((2.5, 7.25, 7.25), (13.5, 8.75, 8.75), band[2], faces={"east": tip[2], "west": tip[2]},
                       rotation={"angle": angle, "axis": "z", "origin": [8, 8, 8]}))
    return els


# ---- the seed --------------------------------------------------------------------------------------------------


def seed_texture(shell, glow, core, leaf):
    """Rows 0-11, columns 0-11: the shell, glowing at its middle; 12-15 of 0-3: the leaf; 12-15 of 4-7: the heart."""
    px = blank()
    for y in range(12):
        for x in range(12):
            d = math.hypot(x - 5.5, y - 6.5) / 7.5
            c = mix(glow, shell, min(1.0, d))
            if (x + 2 * y) % 7 == 0:
                c = shade(c, 1.12)
            px[y][x] = (*c, 255)
    for y in range(4):
        for x in range(12, 16):
            px[y][x] = (*shade(leaf, 1.15 if y < 2 else 0.85), 255)
    for y in range(4, 8):
        for x in range(12, 16):
            px[y][x] = (*core, 255)
    return px


def seed_elements():
    shell = (0, 0, 12, 12)
    leaf = (12, 0, 16, 4)
    els = [
        # An egg: wide in the middle, narrower at both ends.
        box((5, 2, 5), (11, 12, 11), shell),
        box((4, 4, 4), (12, 10, 12), shell),
        box((6, 1, 6), (10, 13, 10), shell),
        # The sprout: a stem and two leaves.
        box((7.5, 13, 7.5), (8.5, 15, 8.5), leaf),
        box((8.5, 14, 7.5), (11, 15, 8.5), leaf, rotation={"angle": 22.5, "axis": "z", "origin": [8.5, 14, 8]}),
        box((5, 14.5, 7.5), (7.5, 15.5, 8.5), leaf, rotation={"angle": -22.5, "axis": "z", "origin": [7.5, 14.5, 8]}),
    ]
    return els


def item_definition(flat_model, held_model_id):
    """The flat sprite in the inventory, the shape everywhere else."""
    return {"model": {"type": "minecraft:select", "property": "minecraft:display_context",
                      "cases": [{"when": ["gui"], "model": {"type": "minecraft:model", "model": flat_model}}],
                      "fallback": {"type": "minecraft:model", "model": held_model_id}}}


# ---- slices: round things out of one-pixel layers ----------------------------------------------------------------


def layers(radii, uv, f_y, centre=8.0, depth=0.72):
    """One layer per entry of `radii` (bottom up from `f_y`): a square of that half-width with its corners cut, as
    deep (front to back) as `depth` times its width."""
    els = []
    for i, r in enumerate(radii):
        if r <= 0:
            continue
        y = f_y + i
        a = round(r * 2) / 2
        b = max(0.5, round(r * depth * 2) / 2)
        els.append(box((centre - a, y, centre - b), (centre + a, y + 1, centre + b), uv))
        c = max(0.5, round(r * 0.7 * 2) / 2)
        d = max(0.5, round(r * depth * 1.25 * 2) / 2)
        if c < a and d > b:
            els.append(box((centre - c, y, centre - d), (centre + c, y + 1, centre + d), uv))
    return els


# ---- cut gems ------------------------------------------------------------------------------------------------------


def gem_texture(colour):
    """Rows 0-11, columns 0-11: facets, light at the top left to deep at the bottom right, with glints; 12-15: shine."""
    px = blank()
    light, deep = mix(colour, (255, 255, 255), 0.45), shade(colour, 0.55)
    for y in range(12):
        for x in range(12):
            t = (x + y) / 22
            c = mix(light, deep, t)
            # Facet edges: a lighter line every few pixels on the diagonal.
            if (x - y) % 4 == 0:
                c = mix(c, (255, 255, 255), 0.25)
            px[y][x] = (*c, 255)
    for y in range(16):
        for x in range(12, 16):
            px[y][x] = (*mix(colour, (255, 255, 255), 0.75), 255)
    for y in range(12, 16):
        for x in range(12):
            px[y][x] = (*shade(colour, 0.8), 255)
    for x, y in ((2, 1), (1, 2), (2, 2), (7, 3)):
        px[y][x] = (255, 255, 255, 255)
    return px


FACET, SHINE = (0, 0, 12, 12), (12, 0, 16, 4)


def gem_elements(cut):
    if cut == "round":
        # A brilliant: a flat table on top, a wide girdle, a pavilion narrowing to a point.
        els = layers([0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6, 6, 5.5, 4.5], FACET, 3)
        els.append(box((5.5, 12.9, 6.5), (10.5, 13.1, 9.5), SHINE))
        return els
    if cut == "square":
        # An emerald cut: a stepped block with bevelled corners.
        return [box((3, 4, 5), (13, 12, 11), FACET), box((4, 3, 4), (12, 13, 12), FACET),
                box((5, 2, 5.5), (11, 14, 10.5), FACET), box((5.5, 13.9, 6), (10.5, 14.1, 10), SHINE)]
    if cut == "tear":
        # A drop: round below, drawn to a point above.
        return layers([2.5, 4, 5, 5.5, 5.5, 5, 4.5, 3.5, 2.5, 1.5, 1, 0.5], FACET, 2)
    # "shard": a leaning crystal with a smaller one at its foot.
    lean = {"angle": 22.5, "axis": "z", "origin": [8, 8, 8]}
    side = {"angle": -22.5, "axis": "z", "origin": [5, 5, 8]}
    return [box((6, 1, 6.5), (10, 12, 9.5), FACET, rotation=lean), box((6.75, 12, 7.25), (9.25, 14, 8.75), FACET, rotation=lean),
            box((7.5, 14, 7.75), (8.5, 15, 8.25), SHINE, rotation=lean),
            box((3, 1, 7), (6, 7, 9), FACET, rotation=side), box((3.75, 7, 7.5), (5.25, 8.5, 8.5), SHINE, rotation=side)]


# ---- a pearl -----------------------------------------------------------------------------------------------------


def pearl_texture(colour):
    px = blank()
    for y in range(12):
        for x in range(12):
            t = min(1.0, math.hypot(x - 3, y - 3) / 12)
            c = mix(mix(colour, (255, 255, 255), 0.6), shade(colour, 0.75), t)
            # A faint rainbow sheen.
            hue = ((x * 3 + y * 2) % 12) / 12
            sheen = (round(200 + 55 * math.cos(hue * 6.28)), round(200 + 55 * math.cos(hue * 6.28 - 2.1)),
                     round(200 + 55 * math.cos(hue * 6.28 + 2.1)))
            px[y][x] = (*mix(c, sheen, 0.12), 255)
    return px


def pearl_elements():
    return ball(3, 13, 5.0, (0, 0, 12, 12))


# ---- wax seals -------------------------------------------------------------------------------------------------------


def seal_texture(colour):
    """Rows 0-11: the wax; 12-15 of 0-3: the raised mark; 12-15 of 4-7: the edge."""
    px = blank()
    for y in range(12):
        for x in range(12):
            c = mix(mix(colour, (255, 255, 255), 0.2), shade(colour, 0.7), (x + y) / 22)
            if (x * 5 + y * 3) % 7 == 0:
                c = shade(c, 0.9)
            px[y][x] = (*c, 255)
    for y in range(4):
        for x in range(12, 16):
            px[y][x] = (*mix(colour, (255, 245, 210), 0.6), 255)
    for y in range(4, 8):
        for x in range(12, 16):
            px[y][x] = (*shade(colour, 0.55), 255)
    return px


def seal_elements():
    wax, mark, edge = (0, 0, 12, 12), (12, 0, 16, 4), (12, 4, 16, 8)
    els = []
    # A round disc standing up, two pixels thick, with a rim of drips.
    for i, r in enumerate([2.5, 4, 5, 5.5, 6, 6, 6, 6, 5.5, 5, 4, 2.5]):
        y = 2 + i
        els.append(box((8 - r, y, 7), (8 + r, y + 1, 9), wax, faces={"east": edge, "west": edge}))
    # The pressed mark: a ring and a star on both faces.
    for z0, z1 in ((6.5, 7), (9, 9.5)):
        els.append(box((5, 7.5, z0), (11, 8.5, z1), mark))
        els.append(box((7.5, 5, z0), (8.5, 11, z1), mark))
        els.append(box((6, 6, z0), (10, 10, z1), mark, rotation={"angle": 45, "axis": "z", "origin": [8, 8, 8]}))
    return els


# ---- a crystal -------------------------------------------------------------------------------------------------------


def crystal_elements():
    lean = {"angle": 22.5, "axis": "z", "origin": [8, 8, 8]}
    back = {"angle": -22.5, "axis": "z", "origin": [10, 4, 8]}
    return [box((6.5, 2, 6.5), (9.5, 12, 9.5), FACET, rotation=lean), box((7.25, 12, 7.25), (8.75, 14.5, 8.75), SHINE, rotation=lean),
            box((9.5, 1, 7), (11.5, 7, 9), FACET, rotation=back), box((10, 7, 7.5), (11, 8.5, 8.5), SHINE, rotation=back),
            box((4, 1, 8), (6, 5, 10), FACET)]


# ---- a hammer ----------------------------------------------------------------------------------------------------------


def hammer_texture(wood, metal):
    """Rows 0-11, columns 0-3: the handle's wood; 4-15: the head's metal; rows 12-15: the grip's wrap."""
    px = blank()
    for y in range(12):
        for x in range(4):
            px[y][x] = (*shade(wood, 1.1 if x == 0 else 0.85 if x == 3 else 1.0), 255)
        for x in range(4, 16):
            c = mix(mix(metal, (255, 255, 255), 0.45), shade(metal, 0.8), (y + x - 4) / 24)
            px[y][x] = (*c, 255)
    for y in range(12, 16):
        for x in range(16):
            px[y][x] = (*shade((0x5A, 0x3A, 0x22), 1.15 if (x + y) % 3 == 0 else 1.0), 255)
    return px


def hammer_elements():
    wood, head, grip, face = (0, 0, 4, 12), (4, 0, 16, 8), (0, 12, 16, 16), (4, 8, 8, 12)
    # Drawn on the diagonal, head at the top right, like a tool's sprite; slimmer than a block, since a held tool
    # is drawn larger than a held block.
    d = {"angle": -45, "axis": "z", "origin": [8, 8, 8]}
    return [box((7.5, 0, 7.5), (8.5, 11, 8.5), wood, rotation=d),
            box((7.25, 0, 7.25), (8.75, 3.5, 8.75), grip, rotation=d),
            box((4.5, 10.5, 6.75), (11.5, 13.5, 9.25), head, faces={"east": face, "west": face}, rotation=d),
            box((3.75, 10.75, 7), (4.5, 13.25, 9), face, rotation=d),
            box((11.5, 10.75, 7), (12.25, 13.25, 9), face, rotation=d)]


def png(pixels):
    """RGBA rows as a PNG file's bytes."""
    import struct
    import zlib
    raw = b"".join(b"\x00" + bytes(c for p in row for c in p) for row in pixels)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", len(pixels[0]), len(pixels), 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def add_shape(files, ns, name, texture, elements, pose="block"):
    """Write `name`'s held shape (its texture and model) and the item definition that shows it everywhere but the
    inventory, which keeps the flat model `<ns>:item/<name>`."""
    files[f"assets/{ns}/textures/item/{name}_shape.png"] = png(texture)
    files[f"assets/{ns}/models/item/{name}_held.json"] = held_model(f"{ns}:item/{name}_shape", elements, pose)
    files[f"assets/{ns}/items/{name}.json"] = item_definition(f"{ns}:item/{name}", f"{ns}:item/{name}_held")

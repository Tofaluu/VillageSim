"""
Generate seamless pixel-art tile textures for the village (Endesga 32 colours only) as PNGs.

Pure Python (no PIL): writes RGBA PNGs with zlib. Output: Content/Art/Textures/Village/T_<name>.png
Run:  python tools/make_village_textures.py

Textures are 64x64 and wrap seamlessly (all noise/cell placement is toroidal). They are imported into Unreal with
nearest filtering / no mipmaps by tools/build_village.py, so the pixels stay crisp ("zero mixels" rule: one tile =
64 px = TILE_UU world units, see build_village.py).
"""
import os
import random
import struct
import zlib

E32 = ["be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633", "e43b44", "f77622", "feae34",
       "fee761", "63c74d", "3e8948", "265c42", "193c3e", "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4",
       "5a6988", "3a4466", "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569"]
C = {name: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for name, h in zip(
    ["rust", "orange", "cream", "tan", "brown", "dbrown", "vdbrown", "darkred", "red", "orange2", "amber", "yellow",
     "lgreen", "green", "dgreen", "vdgreen", "blue", "sky", "cyan", "white", "silver", "grey", "slate", "dslate",
     "navy", "black", "pink", "purple", "magenta", "salmon", "peach", "skin2"], E32)}

N = 64
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Art", "Textures", "Village")


def new(fill):
    return [[fill] * N for _ in range(N)]


def put(img, x, y, c):
    img[y % N][x % N] = c


def write_png(path, img):
    raw = b"".join(b"\x00" + b"".join(bytes(px) + b"\xff" for px in row) for row in img)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def scatter(img, rnd, colours, count, size=(1, 2)):
    """Random small clusters (wrap-around), for grass blades / pebbles / speckle."""
    for _ in range(count):
        x, y = rnd.randrange(N), rnd.randrange(N)
        w, h = rnd.randint(*size), rnd.randint(*size)
        c = rnd.choice(colours)
        for dy in range(h):
            for dx in range(w):
                put(img, x + dx, y + dy, c)


def cobble(rnd):
    """Rounded cobblestones: toroidal Voronoi cells with dark mortar and a lit top-left edge."""
    pts = [(rnd.randrange(N), rnd.randrange(N)) for _ in range(22)]
    # relax a little so cells are even
    for _ in range(3):
        new_pts = []
        for (px, py) in pts:
            sx = sy = n = 0
            for (qx, qy) in pts:
                if (qx, qy) == (px, py):
                    continue
                dx = (qx - px + N / 2) % N - N / 2
                dy = (qy - py + N / 2) % N - N / 2
                d = (dx * dx + dy * dy) ** 0.5
                if d < 14:
                    sx += dx / (d + 0.1); sy += dy / (d + 0.1); n += 1
            new_pts.append(((px - sx * 1.2) % N, (py - sy * 1.2) % N) if n else (px, py))
        pts = new_pts
    shades = [C["grey"], C["silver"], C["slate"], C["grey"], C["silver"]]
    cell_col = [rnd.choice(shades) for _ in pts]
    img = new(C["navy"])
    for y in range(N):
        for x in range(N):
            ds = []
            for i, (px, py) in enumerate(pts):
                dx = (x - px + N / 2) % N - N / 2
                dy = (y - py + N / 2) % N - N / 2
                ds.append((dx * dx + dy * dy, i, dx, dy))
            ds.sort()
            d1, i1, dx, dy = ds[0]
            d2 = ds[1][0]
            if (d2 ** 0.5) - (d1 ** 0.5) < 2.4:
                img[y][x] = C["dslate"]            # mortar
            else:
                base = cell_col[i1]
                # light from the top-left: lit rim on the upper-left, shaded rim on the lower-right
                edge = (d2 ** 0.5) - (d1 ** 0.5)
                if edge < 4.0 and (dx + dy) > 0:
                    base = C["slate"] if base != C["slate"] else C["dslate"]
                elif edge < 4.0 and (dx + dy) < 0:
                    base = C["silver"] if base != C["silver"] else C["white"]
                img[y][x] = base
    scatter(img, rnd, [C["silver"], C["slate"]], 18, (1, 1))
    return img


def grass(rnd):
    img = new(C["green"])
    scatter(img, rnd, [C["dgreen"], C["dgreen"], C["lgreen"]], 160, (1, 2))
    for _ in range(40):                          # taller blades
        x, y = rnd.randrange(N), rnd.randrange(N)
        put(img, x, y, C["lgreen"]); put(img, x, y - 1, C["lgreen"]); put(img, x + 1, y, C["dgreen"])
    scatter(img, rnd, [C["yellow"], C["cream"]], 3, (1, 1))   # a few flowers
    return img


def dirt(rnd):
    img = new(C["brown"])
    scatter(img, rnd, [C["dbrown"], C["dbrown"], C["tan"]], 150, (1, 2))
    scatter(img, rnd, [C["vdbrown"]], 40, (1, 1))
    scatter(img, rnd, [C["silver"], C["grey"]], 14, (1, 2))    # pebbles
    return img


def brick(rnd, palette):
    img = new(C["vdbrown"])                      # mortar
    bh, bw = 8, 16
    for row in range(N // bh):
        off = (row % 2) * (bw // 2)
        for col in range(N // bw + 1):
            x0 = col * bw - off
            base = rnd.choice(palette)
            for y in range(row * bh + 1, row * bh + bh):
                for x in range(x0 + 1, x0 + bw):
                    c = base
                    if y == row * bh + 1:
                        c = C["tan"] if base in (C["brown"], C["rust"], C["orange"]) else C["silver"]
                    elif y == row * bh + bh - 1:
                        c = C["dbrown"] if base in (C["brown"], C["rust"], C["orange"]) else C["slate"]
                    put(img, x, y, c)
    scatter(img, rnd, [C["dbrown"], C["vdbrown"]], 20, (1, 1))
    return img


def stone_wall(rnd):
    return brick(rnd, [C["grey"], C["silver"], C["grey"], C["slate"]])


def brick_wall(rnd):
    return brick(rnd, [C["rust"], C["brown"], C["rust"], C["orange"]])


def plaster(rnd):
    img = new(C["cream"])
    scatter(img, rnd, [C["tan"], C["peach"] if "peach" in C else C["tan"]], 120, (1, 2))
    scatter(img, rnd, [C["white"]], 40, (1, 1))
    for x in range(0, N, 32):                    # timber frame posts
        for y in range(N):
            for w in range(3):
                put(img, x + w, y, C["dbrown"] if w != 0 else C["vdbrown"])
    for y in range(0, N, 32):
        for x in range(N):
            for h in range(3):
                put(img, x, y + h, C["dbrown"] if h != 0 else C["vdbrown"])
    return img


def planks(rnd):
    img = new(C["brown"])
    pw = 8
    for col in range(N // pw):
        shade = rnd.choice([C["brown"], C["dbrown"], C["brown"], C["rust"]])
        for y in range(N):
            for x in range(col * pw, col * pw + pw):
                c = shade
                if x == col * pw:
                    c = C["vdbrown"]
                elif x == col * pw + 1:
                    c = C["tan"] if shade != C["dbrown"] else C["brown"]
                put(img, x, y, c)
        for _ in range(5):                       # grain
            gx, gy = col * pw + rnd.randint(2, pw - 1), rnd.randrange(N)
            for k in range(rnd.randint(3, 7)):
                put(img, gx, gy + k, C["vdbrown"])
        ny = rnd.randrange(N)                    # a nail/knot
        put(img, col * pw + 4, ny, C["vdbrown"]); put(img, col * pw + 5, ny, C["vdbrown"])
    return img


def shingles(rnd):
    img = new(C["vdbrown"])
    sh, sw = 8, 8
    for row in range(N // sh):
        off = (row % 2) * (sw // 2)
        for col in range(N // sw + 1):
            x0 = col * sw - off
            base = rnd.choice([C["darkred"], C["rust"], C["darkred"], C["brown"]])
            for y in range(row * sh, row * sh + sh):
                for x in range(x0, x0 + sw):
                    c = base
                    if y == row * sh:
                        c = C["orange"] if base != C["brown"] else C["tan"]
                    elif y >= row * sh + sh - 2:
                        c = C["vdbrown"] if y == row * sh + sh - 1 else C["dbrown"]
                    elif x == x0:
                        c = C["dbrown"]
                    put(img, x, y, c)
    return img


def leaves(rnd):
    img = new(C["dgreen"])
    scatter(img, rnd, [C["green"], C["green"], C["vdgreen"]], 130, (2, 3))
    scatter(img, rnd, [C["lgreen"]], 45, (1, 2))
    return img


def bark(rnd):
    img = new(C["dbrown"])
    for x in range(N):
        if x % 6 in (0, 1):
            for y in range(N):
                put(img, x, y, C["vdbrown"] if x % 6 == 0 else C["brown"])
    scatter(img, rnd, [C["brown"], C["vdbrown"]], 60, (1, 3))
    return img


def metal(rnd):
    img = new(C["slate"])
    scatter(img, rnd, [C["grey"], C["dslate"], C["slate"]], 90, (1, 3))
    return img


TEXTURES = {
    "Cobble": cobble, "Grass": grass, "Dirt": dirt, "StoneWall": stone_wall, "BrickWall": brick_wall,
    "Plaster": plaster, "Planks": planks, "Shingles": shingles, "Leaves": leaves, "Bark": bark, "Metal": metal,
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i, (name, fn) in enumerate(TEXTURES.items()):
        rnd = random.Random(1000 + i * 17)       # deterministic: re-running gives identical textures
        path = os.path.join(OUT, "T_%s.png" % name)
        write_png(path, fn(rnd))
        print("wrote", path)

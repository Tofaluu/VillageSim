"""Draw the shared 9-slice frame, tail and 16-pixel HUD icons in Endesga 32."""
from pathlib import Path

from PIL import Image, ImageDraw


OUTPUT = Path(__file__).resolve().parents[1] / "Saved" / "VillageUI"
INK = "#181425"
SHADE = "#262b44"
TRIM = "#e4a672"
LIGHT = "#ead4aa"
COPPER = "#b86f50"

# Each icon is drawn on the same source grid as the frame. Outlines use the ink
# or the item's darkest shade, so silhouettes read inside the dark HUD panel.
ICONS = {
    "Coin": (["................", ".....oooooo.....", "...ooYYYYYYoo...", "..oYYyyyyyyYYo..",
              "..oYyYYyyYyyYo..", ".oYYyYyyYYyyYYo.", ".oYyyYyYYYyyyYo.", ".oYyyYyyYyyyyYo.",
              ".oYyyYyyYyyyyYo.", ".oYyyYyYYYyyyYo.", ".oYYyyYYYyyyYYo.", "..oYYyyyyyyYYo..",
              "..ooYYYYYYYYoo..", "...ooYYYYYYoo...", ".....oooooo.....", "................"],
             {"o": "#733e39", "Y": "#fee761", "y": "#feae34"}),
    "IronOre": (["................", "................", ".......dd.......", ".....ddBBdd.....",
                 "...ddBBbBbBdd...", "..dBBbBBbbBbbd..", "..dBBBbbbbbbbbd.", ".dBBbbbSSbbbbsd.",
                 ".dBbbSSbbbssssd.", ".dbbbbbbssSSssd.", ".dssbbbsssssssd.", "..dssssssssssd..",
                 "...ddssssssdd...", ".....dddddd.....", "................", "................"],
                {"d": SHADE, "B": "#c0cbdc", "b": "#8b9bb4", "S": "#5a6988", "s": "#3a4466"}),
    "Charcoal": (["................", "................", "......dd........", "....ddGGdd......",
                  "...dGGgGggdd....", "..dGGgggGggGdd..", "..dgGggggGgggd..", ".dGgGggsdgggssd.",
                  ".dggggsddggsssd.", ".dgggdgGggsgssd.", ".dggddsGgssgssd.", "..ddsggggssssd..",
                  "...ddssssssdd...", ".....dddddd.....", "................", "................"],
                 {"d": SHADE, "G": "#8b9bb4", "g": "#5a6988", "s": "#3a4466"}),
    "Horseshoe": (["................", "................", "..BBBB....BBBB..", ".dBbbb....bbbBd.",
                   ".dBbds....sdbBd.", ".dBbs......sbBd.", ".dBb........bBd.", ".dBb........bBd.",
                   ".dBbs......sbBd.", "..dBbs....sbBd..", "..dBBbs..sbBbd..", "...dBBBbbBBbd...",
                   "....ddBBBBdd....", "......dddd......", "................", "................"],
                  {"d": "#3a4466", "B": "#c0cbdc", "b": "#8b9bb4", "s": "#5a6988"}),
    "Bread": (["................", "................", "................", "......oooo......",
               "....ooCCCCoo....", "...oCLCCLCCoo...", "..oCLCCLCCLCCo..", ".oCCCCLCCLCCCCo.",
               ".oCCCLCCLCCCCCo.", ".oCCLCCLCCCCcco.", ".oCCCCCCCCCccco.", "..oCCCCCCccccoo.",
               "...ooCcccccoo...", ".....oooooo.....", "................", "................"],
              {"o": "#733e39", "C": "#d77643", "L": TRIM, "c": COPPER}),
    "Ale": (["................", ".....LLL........", "...LLFLLL.......", "..LFFFFFFLL.....",
             "..oYLFFYLfoo....", "..oYYYYYfCYoo...", "..oYcYYcfCo.o...", "..oYcYYcfCo.o...",
             "..oYcYYcfCoyo...", "..oYcYYcfCooo...", "..oYcYccfCo.....", "..oYYcccfCo.....",
             "..oCCCCCCCo.....", "...ooooooo......", "................", "................"],
            {"o": "#733e39", "L": "#ffffff", "F": LIGHT, "f": "#e8b796", "Y": "#feae34",
             "y": TRIM, "c": "#d77643", "C": COPPER}),
    "HealingHerb": (["................", "..........gG....", ".........gGGg...", "........gGGGg...",
                     "..gGg...gGGg....", "..gGGg..GGg.gGg.", "...gGGg.Gg.gGGg.", "....gGGgg.gGGg..",
                     ".....gGGggGGg...", "......gggGGg....", "...gGGgGGgg.....", "..gGGGGgg.......",
                     "...gggGG........", "....gGg.........", "...gg...........", "................"],
                    {"G": "#63c74d", "g": "#3e8948"}),
    "IronDagger": (["................", "............B...", "...........BB...", "..........BBb...",
                    ".........BBbd...", "........BBbd....", ".......BBbd.....", "......BBbd......",
                    "....L.Bbd.......", "....oLoL........", "...oCcCoL.......", "..oCcCoooL......",
                    ".oCcCo..o.......", ".LLCo...........", ".oLo............", "................"],
                   {"B": "#c0cbdc", "b": "#8b9bb4", "d": "#5a6988", "L": LIGHT,
                    "o": "#733e39", "C": TRIM, "c": COPPER}),
    "Grain": (["................", ".....o...o......", ".....oLLLo......", "......oLo.......",
               ".....ooooo......", "....oLCLCLo.....", "...oLCLCLCCo....", "...oLLCLCCCo....",
               "..oLLLCLCCCCo...", "..oLLCLCCCCCo...", "..oLLCCCCCCco...", "..oLCCCCCCcco...",
               "...oooCCcooo....", "......ooo.......", "................", "................"],
              {"o": "#733e39", "L": LIGHT, "C": TRIM, "c": COPPER}),
    "Nails": (["................", "................", "..BBB...........", "..ddB...BBB.....",
               "...bb...ddB.....", "...bb....bb.....", "..oooo...bb.....", "..oLCoB..bb.....",
               "...bboLoobb.....", "...bd.ooLCo.....", "...d...oCCb.....", ".........bb.....",
               ".........bd.....", ".........d......", "................", "................"],
              {"B": "#c0cbdc", "b": "#8b9bb4", "d": "#5a6988", "o": "#733e39", "L": LIGHT, "C": COPPER}),
    "Sun": (["................", ".......LL.......", "...L...LL...L...", "..LL........LL..",
             "....L.YYYY.L....", ".....YYYYYY.....", "....YYYYYYYY....", ".LL.YYYLYYYY.LL.",
             ".LL.YYYLYYYY.LL.", "....YYYYYYYY....", ".....YYYYYY.....", "....L.YYYY.L....",
             "..LL........LL..", "...L...LL...L...", ".......LL.......", "................"],
            {"L": LIGHT, "Y": "#feae34"}),
    "Moon": (["................", ".......BBB......", ".....BBbb.......", "....BBbb........",
              "...BBbb.........", "...BBb.....L....", "..BBbb....LLL...", "..BBbb.....L....",
              "..BBBbb.........", "..BBBbbb........", "...BBBbbbbbb....", "...BBBBBBBB.....",
              "....BBBBBB......", "......BB........", "................", "................"],
             {"B": "#c0cbdc", "b": "#8b9bb4", "L": LIGHT}),
}


def save_grid(name, rows, colours):
    assert len(rows) == 16 and all(len(row) == 16 for row in rows), name
    image = Image.new("RGBA", (16, 16))
    image.putdata([tuple(bytes.fromhex(colours[pixel][1:])) + (255,) if pixel != "." else (0, 0, 0, 0)
                   for row in rows for pixel in row])
    image.save(OUTPUT / f"{name}.png")


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    frame = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(frame)
    draw.polygon([(2, 0), (13, 0), (15, 2), (15, 13), (13, 15), (2, 15), (0, 13), (0, 2)], fill=INK)
    draw.polygon([(2, 1), (13, 1), (14, 2), (14, 13), (13, 14), (2, 14), (1, 13), (1, 2)], fill=TRIM)
    draw.rectangle((2, 2, 13, 13), fill=COPPER)
    draw.rectangle((3, 3, 12, 12), fill=SHADE)
    draw.rectangle((4, 4, 11, 11), fill=INK)
    draw.line((3, 1, 12, 1), fill=LIGHT)
    draw.line((1, 3, 1, 12), fill=LIGHT)
    # Slate's box renderer sizes its margins from the texture, so bake the
    # integer 2x scale into the source supplied to Unreal.
    frame.resize((32, 32), Image.Resampling.NEAREST).save(OUTPUT / "Frame.png")

    tail = Image.new("RGBA", (12, 8))
    draw = ImageDraw.Draw(tail)
    draw.polygon([(0, 0), (11, 0), (11, 2), (6, 7), (5, 7), (0, 2)], fill=INK)
    draw.polygon([(1, 0), (10, 0), (10, 2), (6, 6), (5, 6), (1, 2)], fill=TRIM)
    draw.polygon([(2, 0), (9, 0), (5, 4)], fill=INK)
    tail.save(OUTPUT / "Tail.png")

    for name, (rows, colours) in ICONS.items():
        save_grid(name, rows, colours)


if __name__ == "__main__":
    main()

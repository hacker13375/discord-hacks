#!/usr/bin/env python3
"""
Generate the PC Tweaker logo as pc-tweaker.ico (multi-size) and pc-tweaker.png.
A rounded-square badge with a blue->violet gradient and three white "tweak
sliders" with knobs. Run:  python3 gen_icon.py
"""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
S = 256
TOP = (0x6b, 0x74, 0xff)      # gradient top
BOT = (0x8b, 0x5c, 0xf6)      # gradient bottom
WHITE = (255, 255, 255, 255)


def lerp(a, b, t):
    return int(a + (b - a) * t)


def make():
    # --- gradient fill ---
    grad = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gp = grad.load()
    for y in range(S):
        t = y / (S - 1.0)
        r, g, b = lerp(TOP[0], BOT[0], t), lerp(TOP[1], BOT[1], t), lerp(TOP[2], BOT[2], t)
        for x in range(S):
            gp[x, y] = (r, g, b, 255)

    # --- rounded-square mask ---
    m = 8
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([m, m, S - m, S - m], radius=58, fill=255)

    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)

    # subtle top highlight
    hi = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(hi).rounded_rectangle([m, m, S - m, int(S * 0.5)], radius=58,
                                         fill=(255, 255, 255, 34))
    img = Image.alpha_composite(img, Image.composite(hi, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))
    d = ImageDraw.Draw(img)

    # three slider bars (capsules) + knobs, scaled from a 48px grid
    k = S / 48.0
    bars = [(13, 35, 17, 29), (13, 35, 24, 18), (13, 35, 31, 32)]  # x1,x2,y,knob_x
    bw = int(3.2 * k)
    for x1, x2, y, kx in bars:
        y0 = int(y * k)
        d.rounded_rectangle([int(x1 * k), y0 - bw // 2, int(x2 * k), y0 + bw // 2],
                            radius=bw // 2, fill=WHITE)
    # knobs: accent-ringed white dots
    knob_r = int(4.6 * k)
    for x1, x2, y, kx in bars:
        cx, cy = int(kx * k), int(y * k)
        d.ellipse([cx - knob_r, cy - knob_r, cx + knob_r, cy + knob_r], fill=(45, 49, 120, 255))
        ir = knob_r - int(0.9 * k)
        d.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=WHITE)

    return img


def main():
    img = make()
    png = os.path.join(HERE, "pc-tweaker.png")
    ico = os.path.join(HERE, "pc-tweaker.ico")
    img.save(png)
    sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
    img.save(ico, sizes=sizes)
    print("Wrote", png)
    print("Wrote", ico, "sizes:", ",".join("%dx%d" % s for s in sizes))


if __name__ == "__main__":
    main()

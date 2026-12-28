"""Plot the manuscript figure from the repository root."""
from pathlib import Path
from matplotlib.font_manager import FontProperties, findfont
Path("generated").mkdir(exist_ok=True)
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


N = 8
LAMBDA = 0.8
K = 2
PAIR_COUNT = math.comb(N, 2)


def path_fidelity(p, ell):
    return (1.0 + p**ell * LAMBDA ** (ell - 1)) / 2.0


def chain_fidelity(p):
    return sum((N - ell) * path_fidelity(p, ell)
               for ell in range(1, N)) / PAIR_COUNT


def star_fidelity(p):
    return ((N - 1) * path_fidelity(p, 1)
            + math.comb(N - 1, 2) * path_fidelity(p, 2)) / PAIR_COUNT


def ring_fidelity(p):
    return (N * sum(path_fidelity(p, ell) for ell in range(1, N // 2))
            + (N / 2) * path_fidelity(p, N // 2)) / PAIR_COUNT


def flower_fidelity(p):
    return (math.comb(K + 1, 2) * path_fidelity(p, 2)
            + sum((N - ell) * path_fidelity(p, ell)
                  for ell in range(1, N - K))) / PAIR_COUNT


def dashed_line(draw, xy0, xy1, fill, width, dash=30, gap=18):
    x0, y0 = xy0
    x1, y1 = xy1
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    if length == 0:
        return
    ux, uy = dx / length, dy / length
    s = 0.0
    while s < length:
        e = min(s + dash, length)
        draw.line((x0 + ux*s, y0 + uy*s, x0 + ux*e, y0 + uy*e),
                  fill=fill, width=width)
        s += dash + gap


def marker(draw, x, y, shape, color, radius=12):
    white = "#FFFFFF"
    w = 5
    if shape == "circle":
        draw.ellipse((x-radius, y-radius, x+radius, y+radius),
                     fill=white, outline=color, width=w)
    elif shape == "square":
        draw.rectangle((x-radius, y-radius, x+radius, y+radius),
                       fill=white, outline=color, width=w)
    elif shape == "diamond":
        pts = [(x, y-radius-2), (x+radius+2, y),
               (x, y+radius+2), (x-radius-2, y)]
        draw.polygon(pts, fill=white)
        draw.line(pts + [pts[0]], fill=color, width=w, joint="curve")
    elif shape == "triangle":
        pts = [(x, y-radius-3), (x+radius+3, y+radius),
               (x-radius-3, y+radius)]
        draw.polygon(pts, fill=white)
        draw.line(pts + [pts[0]], fill=color, width=w, joint="curve")


W, H = 3600, 2400
img = Image.new("RGB", (W, H), "white")
draw = ImageDraw.Draw(img)

FONT = findfont(FontProperties(family="DejaVu Sans", weight="normal"))
FONT_BOLD = findfont(FontProperties(family="DejaVu Sans", weight="bold"))
font_title = ImageFont.truetype(FONT_BOLD, 74)
font_axis = ImageFont.truetype(FONT, 66)
font_tick = ImageFont.truetype(FONT, 52)
font_legend = ImageFont.truetype(FONT, 53)
font_legend_sub = ImageFont.truetype(FONT, 36)

left, right = 390, 3440
top, bottom = 235, 2080
plot_w, plot_h = right-left, bottom-top
ymin, ymax = 0.49, 0.94


def xp(v):
    return left + v * plot_w


def yp(v):
    return bottom - (v-ymin)/(ymax-ymin) * plot_h


grid = "#D8D8D8"
for xv in np.linspace(0, 1, 6):
    x = int(xp(float(xv)))
    draw.line((x, top, x, bottom), fill=grid, width=3)
    draw.line((x, bottom, x, bottom+16), fill="black", width=4)
    label = f"{xv:.1f}"
    box = draw.textbbox((0, 0), label, font=font_tick)
    draw.text((x-(box[2]-box[0])/2, bottom+26), label,
              font=font_tick, fill="black")

for yv in np.arange(0.50, 0.91, 0.05):
    y = int(yp(float(yv)))
    draw.line((left, y, right, y), fill=grid, width=3)
    draw.line((left-16, y, left, y), fill="black", width=4)
    label = f"{yv:.2f}" if round(yv*100) % 10 else f"{yv:.1f}"
    box = draw.textbbox((0, 0), label, font=font_tick)
    draw.text((left-30-(box[2]-box[0]), y-(box[3]-box[1])/2-5),
              label, font=font_tick, fill="black")

draw.rectangle((left, top, right, bottom), outline="black", width=5)

p = np.linspace(0.0, 1.0, 501)
specs = [
    ("Chain", chain_fidelity, "#0072B2", "circle"),
    ("Star", star_fidelity, "#D55E00", "square"),
    ("Flower", flower_fidelity, "#009E73", "diamond"),
    ("Ring", ring_fidelity, "#CC79A7", "triangle"),
]

computed = {}
for name, fn, color, shape in specs:
    values = np.array([fn(float(v)) for v in p])
    computed[name] = values
    pts = [(int(xp(float(px))), int(yp(float(py))))
           for px, py in zip(p, values)]
    draw.line(pts, fill=color, width=11, joint="curve")
    for idx in range(0, len(pts), 62):
        marker(draw, *pts[idx], shape, color)
    marker(draw, *pts[-1], shape, color)

y_thr = int(yp(2/3))
dashed_line(draw, (left, y_thr), (right, y_thr), "black", 7, 40, 24)

title = "Topology comparison (λ = 0.8, N = 8)"
box = draw.textbbox((0, 0), title, font=font_title)
draw.text(((W-(box[2]-box[0]))/2, 65), title,
          font=font_title, fill="black")

xlabel = "Werner parameter  p"
box = draw.textbbox((0, 0), xlabel, font=font_axis)
draw.text(((left+right-(box[2]-box[0]))/2, 2220), xlabel,
          font=font_axis, fill="black")

ylabel_layer = Image.new("RGBA", (620, 120), (255, 255, 255, 0))
yd = ImageDraw.Draw(ylabel_layer)
yd.text((0, 28), "F", font=ImageFont.truetype(FONT, 76), fill="black")
yd.text((47, 8), "max", font=ImageFont.truetype(FONT, 39), fill="black")
yd.text((47, 67), "avg", font=ImageFont.truetype(FONT, 39), fill="black")
ylabel_layer = ylabel_layer.crop(ylabel_layer.getbbox()).rotate(90, expand=True)
img.paste(ylabel_layer, (75, int((top+bottom-ylabel_layer.height)/2)), ylabel_layer)

lx0, ly0, lx1, ly1 = 445, 300, 1690, 745
draw.rectangle((lx0, ly0, lx1, ly1), fill="#FFFFFF", outline="#A8A8A8", width=3)
legend_items = specs + [("Classical threshold  F = 2/3", None, "black", None)]
for i, (name, _, color, shape) in enumerate(legend_items):
    y = ly0 + 55 + i*79
    if shape:
        draw.line((lx0+45, y, lx0+205, y), fill=color, width=10)
        marker(draw, lx0+125, y, shape, color, radius=11)
    else:
        dashed_line(draw, (lx0+45, y), (lx0+205, y), "black", 7, 32, 18)
    if name == "Flower":
        tx, ty = lx0+245, y-30
        draw.text((tx, ty), "Flower", font=font_legend, fill="black")
        flower_width = draw.textlength("Flower", font=font_legend)
        draw.text((tx+flower_width+2, ty+25), "2",
                  font=font_legend_sub, fill="black")
    else:
        draw.text((lx0+245, y-30), name, font=font_legend, fill="black")

png_path = "generated/topology_comparison_without_complete.png"
pdf_path = "generated/topology_comparison_without_complete.pdf"
img.save(png_path, dpi=(600, 600), optimize=True)

pdf_w = 7.2 * 72
pdf_h = pdf_w * H / W
c = canvas.Canvas(pdf_path, pagesize=(pdf_w, pdf_h))
c.drawImage(ImageReader(img), 0, 0, width=pdf_w, height=pdf_h,
            preserveAspectRatio=True, mask="auto")
c.showPage()
c.save()

for name, values in computed.items():
    above = np.flatnonzero(values > 2/3)
    threshold = p[above[0]] if len(above) else float("nan")
    print(f"{name}: first sampled p above 2/3 = {threshold:.3f}")

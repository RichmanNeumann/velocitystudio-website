#!/usr/bin/env python
"""Build the week-one ad kit from the site's assets.

Outputs ads/week1/<concept>-<ratio>.(mp4|jpg). Videos: text cards drawn with
Pillow, site clips fitted with a blurred fill, burned-in captions, hard cuts,
30 fps H.264, muted. Images composed directly.

  python scripts/build-ads.py            everything
  python scripts/build-ads.py V1 I2      a subset
"""
import os, subprocess, sys, tempfile, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / 'images' / 'home'
OUT = ROOT / 'ads' / 'week1'
TMP = Path(tempfile.mkdtemp(prefix='vsads_'))
FONTS = Path('C:/Windows/Fonts')
FPS = 30

DARK, FOREST, TEAL, TEAL_LT, GOLD, GOLD_LT, OFF, WHITE = '#1C1C1C', '#162F26', '#2D8B6E', '#5BE0B0', '#C9942B', '#E6B84A', '#F0EDE6', '#FFFFFF'
RATIOS = {'4x5': (1080, 1350), '9x16': (1080, 1920), '1x1': (1080, 1080)}


def font(size, bold=True):
    for name in (['segoeuib.ttf', 'arialbd.ttf'] if bold else ['segoeui.ttf', 'arial.ttf']):
        p = FONTS / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def safe(w, h):
    """Text-safe box: (x0, y0, x1, y1). Reels UI eats the top and bottom of 9:16."""
    m = int(w * 0.08)
    top = int(h * 0.14) if h > w * 1.4 else int(h * 0.09)
    bot = int(h * 0.20) if h > w * 1.4 else int(h * 0.09)
    return (m, top, w - m, h - bot)


def wrap(draw, text, f, max_w):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if draw.textlength(t, font=f) <= max_w:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_block(draw, box, text, size, color=WHITE, bold=True, align='left', anchor='top', y=None, lh=1.12):
    """Draw wrapped text in box. anchor: top|center|bottom. Returns bottom y."""
    x0, y0, x1, y1 = box
    f = font(size, bold)
    lines = wrap(draw, text, f, x1 - x0)
    line_h = int(size * lh)
    total = line_h * len(lines)
    if y is None:
        y = y0 if anchor == 'top' else (y0 + y1 - total) // 2 if anchor == 'center' else y1 - total
    for ln in lines:
        tw = draw.textlength(ln, font=f)
        x = x0 if align == 'left' else (x0 + x1 - tw) / 2 if align == 'center' else x1 - tw
        draw.text((x, y), ln, font=f, fill=color)
        y += line_h
    return y


def gradient_bar(img, x0, x1, y, thick=12):
    d = ImageDraw.Draw(img)
    c0, c1 = Image.new('RGB', (1, 1), TEAL_LT).getpixel((0, 0)), Image.new('RGB', (1, 1), GOLD_LT).getpixel((0, 0))
    for x in range(x0, x1):
        t = (x - x0) / max(1, x1 - x0)
        c = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
        d.line([(x, y), (x, y + thick)], fill=c)
    r = thick + 8
    d.ellipse((x0 - r, y + thick // 2 - r, x0 + r, y + thick // 2 + r), fill=TEAL_LT)
    d.ellipse((x1 - r, y + thick // 2 - r, x1 + r, y + thick // 2 + r), fill=GOLD_LT)


def button(img, cx, y, label, w=None):
    d = ImageDraw.Draw(img)
    f = font(44)
    tw = d.textlength(label, font=f)
    w = w or int(tw + 120)
    d.rounded_rectangle((cx - w // 2, y, cx + w // 2, y + 110), radius=16, fill=TEAL)
    d.text((cx - tw / 2, y + 28), label, font=f, fill=WHITE)
    return y + 110


def fit_cover(img, w, h):
    iw, ih = img.size
    s = max(w / iw, h / ih)
    img = img.resize((int(iw * s) + 1, int(ih * s) + 1), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def tile(path, w, h, radius=18):
    im = fit_cover(Image.open(path).convert('RGB'), w, h)
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), radius=radius, fill=255)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.paste(im, (0, 0), mask)
    return out


def canvas(w, h, bg=DARK):
    return Image.new('RGB', (w, h), bg)


# ─── video helpers ────────────────────────────────────────────────────────────
def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def seg_from_png(png, dur, out, w, h, zoom=False):
    vf = f'scale={w}:{h}'
    if zoom:  # slow push-in
        vf = f"scale={w*2}:{h*2},zoompan=z='1+0.04*in/({dur*FPS})':d={int(dur*FPS)}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={w}x{h}:fps={FPS}"
        run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', str(png), '-t', str(dur), '-vf', vf, '-r', str(FPS), '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', str(out)])
        return
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', str(png), '-t', str(dur), '-vf', vf, '-r', str(FPS), '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', str(out)])


def seg_from_clip(clip, overlay_png, dur, out, w, h, start=0):
    """Clip fitted inside WxH over a blurred cover of itself, overlay PNG on top."""
    vf = (f"[0:v]split=2[bg][fg];[bg]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=30:4,eq=brightness=-0.15[bgb];"
          f"[fg]scale={w}:{h}:force_original_aspect_ratio=decrease[fgs];[bgb][fgs]overlay=(W-w)/2:(H-h)/2[base];[base][1:v]overlay=0:0,fps={FPS}")
    run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(start), '-i', str(clip), '-loop', '1', '-i', str(overlay_png), '-t', str(dur), '-filter_complex', vf, '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', str(out)])


def seg_scroll_grid(grid_png, dur, out, w, h, px_per_s):
    vf = f"crop=w={w}:h={h}:x=0:y='min(ih-{h},t*{px_per_s})',fps={FPS}"
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', str(grid_png), '-t', str(dur), '-vf', vf, '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', str(out)])


def concat(segs, out):
    lst = TMP / (out.stem + '.txt')
    lst.write_text(''.join(f"file '{Path(s).as_posix()}'\n" for s in segs))
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', str(out)])


# ─── cards ────────────────────────────────────────────────────────────────────
def overlay_caption(w, h, text, size=None, pos='bottom', eyebrow=None):
    """Transparent PNG with a dark band and caption for compositing over a clip."""
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe(w, h)
    size = size or int(w * 0.062)
    f = font(size)
    lines = wrap(d, text, f, x1 - x0)
    lh = int(size * 1.12); block = lh * len(lines) + (int(size * 0.9) if eyebrow else 0)
    y = (y1 - block - 40) if pos == 'bottom' else y0 + 20
    band = Image.new('RGBA', (w, block + 120), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for i in range(band.height):
        bd.line([(0, i), (w, i)], fill=(20, 20, 20, int(170 * min(1, i / 40) if pos == 'bottom' else 170 * min(1, (band.height - i) / 40))))
    img.alpha_composite(band, (0, y - 60))
    if eyebrow:
        d.text((x0, y), eyebrow, font=font(int(size * 0.5)), fill=TEAL_LT); y += int(size * 0.9)
    for ln in lines:
        d.text((x0, y), ln, font=f, fill=WHITE); y += lh
    return img


def card_text(w, h, headline, sub=None, bg=DARK, eyebrow=None, accent=GOLD_LT, cta=None, url=None):
    img = canvas(w, h, bg); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe(w, h)
    size = int(w * 0.085)
    f = font(size); lines = wrap(d, headline, f, x1 - x0)
    lh = int(size * 1.08)
    subf = font(int(w * 0.042), False) if sub else None
    sub_lines = wrap(d, sub, subf, x1 - x0) if sub else []
    total = lh * len(lines) + (len(sub_lines) * int(w * 0.042 * 1.3) + 40 if sub else 0) + (int(w * 0.04) + 20 if eyebrow else 0) + (170 if cta else 0)
    y = (y0 + y1 - total) // 2
    if eyebrow:
        d.text((x0, y), eyebrow.upper(), font=font(int(w * 0.03)), fill=TEAL_LT); y += int(w * 0.04) + 20
    for ln in lines:
        d.text((x0, y), ln, font=f, fill=WHITE); y += lh
    if sub:
        y += 40
        for ln in sub_lines:
            d.text((x0, y), ln, font=subf, fill=(255, 255, 255, 200) if False else '#D9D4CA'); y += int(w * 0.042 * 1.3)
    if cta:
        y += 50; y = button(img, w // 2, y, cta)
        if url:
            d.text(((w - d.textlength(url, font=font(int(w * 0.036), False))) / 2, y + 24), url, font=font(int(w * 0.036), False), fill='#D9D4CA')
    return img


def card_spectrum(w, h, title, left=('500 sq ft ADU', '5 business days · from $6,000'), right=('4,000 sq ft house', '10 business days · from $17,000'), sub=None, tiles=None, cta=None, url=None, bg=DARK):
    img = canvas(w, h, bg); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe(w, h)
    y = y0 + 10
    y = draw_block(d, (x0, y, x1, y1), title, int(w * 0.072)) + 50
    f1, f2 = font(int(w * 0.04)), font(int(w * 0.03), False)
    d.text((x0, y), left[0], font=f1, fill=WHITE); d.text((x1 - d.textlength(right[0], font=f1), y), right[0], font=f1, fill=WHITE); y += int(w * 0.05)
    d.text((x0, y), left[1], font=f2, fill=TEAL_LT); d.text((x1 - d.textlength(right[1], font=f2), y), right[1], font=f2, fill=GOLD_LT); y += int(w * 0.06)
    gradient_bar(img, x0 + 12, x1 - 12, y); y += 60
    if sub:
        y = draw_block(d, (x0, y, x1, y1), sub, int(w * 0.034), '#D9D4CA', False) + 30
    if tiles:
        n = len(tiles); gap = 20; tw = (x1 - x0 - gap * (n - 1)) // n; th = int(tw * 2 / 3)
        if y + th < y1 - (180 if cta else 0):
            for i, t in enumerate(tiles):
                img.paste(tile(t, tw, th), (x0 + i * (tw + gap), y), tile(t, tw, th));
            y += th + 40
    if cta:
        y = max(y, y1 - 190); button(img, w // 2, y, cta)
        if url:
            d.text(((w - d.textlength(url, font=f2)) / 2, y + 134), url, font=f2, fill='#D9D4CA')
    return img


def card_sheets(w, h, caption, tiles, bg=DARK):
    img = canvas(w, h, bg); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe(w, h)
    n = len(tiles); gap = 24; tw = x1 - x0; th = int(tw * 2 / 3)
    if n * th + (n - 1) * gap > (y1 - y0) * 0.72:  # fan them: overlapping offsets
        step = int(((y1 - y0) * 0.72 - th) / max(1, n - 1))
        for i, t in enumerate(tiles):
            tt = tile(t, tw - i * 40, int((tw - i * 40) * 2 / 3)); img.paste(tt, (x0 + i * 20, y0 + i * step), tt)
        y = y0 + int((y1 - y0) * 0.72) + 30
    else:
        y = y0
        for t in tiles:
            tt = tile(t, tw, th); img.paste(tt, (x0, y), tt); y += th + gap
        y += 10
    draw_block(d, (x0, y, x1, y1), caption, int(w * 0.06), WHITE, True, 'left', 'top')
    return img


def grid_png(w, h, tiles_list, cols=3, gap=14):
    tw = (w - gap * (cols - 1)) // cols; th = int(tw * 2 / 3)
    rows = (len(tiles_list) + cols - 1) // cols
    img = canvas(w, rows * (th + gap), DARK)
    for i, t in enumerate(tiles_list):
        r, c = divmod(i, cols); tt = tile(t, tw, th, 10); img.paste(tt, (c * (tw + gap), r * (th + gap)), tt)
    return img


def save(img, path):
    # PNG keeps alpha (overlays depend on it); JPG flattens to RGB.
    if path.suffix == '.png':
        img.save(path, 'PNG')
    else:
        img.convert('RGB').save(path, 'JPEG', quality=90, optimize=True)


# ─── concepts ─────────────────────────────────────────────────────────────────
HG = lambda n: HOME / f'hero-grid-{n:02d}.jpg'
URL = 'velocitystud.io'
SOLUTION = 'Full permit sets for ADUs and homes under 3,000 sq ft, in one to two weeks.'


def build_V1(ratio):
    w, h = RATIOS[ratio]; segs = []
    p = TMP / f'v1-{ratio}'; p.mkdir(exist_ok=True)
    g = grid_png(w, h, [HG(n) for n in range(1, 25)] * 2)  # 16 rows: never scrolls off the end
    save(g, p / 'grid.png'); seg_scroll_grid(p / 'grid.png', 1.2, p / 's1.mp4', w, h, px_per_s=int(h * 0.55))
    save(overlay_caption(w, h, 'Permit-ready in 5 days.', pos='top'), p / 'o1.png')
    seg_from_clip(p / 's1.mp4', p / 'o1.png', 1.2, p / 's1b.mp4', w, h); segs.append(p / 's1b.mp4')
    # snap to one stamped floor plan
    plan = canvas(w, h, DARK); x0, y0, x1, y1 = safe(w, h); tw = x1 - x0; th = int(tw * 2 / 3)
    tt = tile(HG(7), tw, th); plan.paste(tt, (x0, (h - th) // 2), tt)
    save(plan, p / 'c1c.png'); seg_from_png(p / 'c1c.png', 0.8, p / 's1c.mp4', w, h, zoom=True)
    seg_from_clip(p / 's1c.mp4', p / 'o1.png', 0.8, p / 's1d.mp4', w, h); segs.append(p / 's1d.mp4')
    save(card_text(w, h, 'Waiting months for drawings?', eyebrow='Permits are usually painful'), p / 'c2.png'); seg_from_png(p / 'c2.png', 2.0, p / 's2.mp4', w, h, zoom=True); segs.append(p / 's2.mp4')
    save(overlay_caption(w, h, SOLUTION), p / 'o3.png'); seg_from_clip(HOME / 'solution-call.mp4', p / 'o3.png', 3.0, p / 's3.mp4', w, h, start=1); segs.append(p / 's3.mp4')
    save(card_spectrum(w, h, 'From $6,000.', sub='Stamped, engineered, Title 24 included.'), p / 'c4.png'); seg_from_png(p / 'c4.png', 2.0, p / 's4.mp4', w, h, zoom=True); segs.append(p / 's4.mp4')
    save(card_sheets(w, h, 'Every sheet the city asks for.', [HG(1), HG(3), HG(5)]), p / 'c5.png'); seg_from_png(p / 'c5.png', 2.0, p / 's5.mp4', w, h, zoom=True); segs.append(p / 's5.mp4')
    save(card_text(w, h, 'Two minutes to see if your lot qualifies.', cta='See if you qualify', url=URL), p / 'c6.png'); seg_from_png(p / 'c6.png', 2.5, p / 's6.mp4', w, h); segs.append(p / 's6.mp4')
    concat(segs, OUT / f'V1-{ratio}.mp4')


def build_V2(ratio):
    w, h = RATIOS[ratio]; segs = []
    p = TMP / f'v2-{ratio}'; p.mkdir(exist_ok=True)
    save(Image.new('RGBA', (w, h), (0, 0, 0, 0)), p / 'blank.png')
    seg_from_clip(HOME / 'pain-desk.mp4', p / 'blank.png', 1.5, p / 's1.mp4', w, h); segs.append(p / 's1.mp4')
    save(overlay_caption(w, h, 'Still waiting on your drafter?', pos='top'), p / 'o2.png'); seg_from_clip(HOME / 'pain-desk.mp4', p / 'o2.png', 2.0, p / 's2.mp4', w, h, start=1.5); segs.append(p / 's2.mp4')
    save(overlay_caption(w, h, 'Days for a reply. Weeks per round. Months for a permit.', pos='top', size=int(w * 0.05)), p / 'o2b.png'); seg_from_clip(HOME / 'pain-desk.mp4', p / 'o2b.png', 2.0, p / 's2b.mp4', w, h, start=3.5); segs.append(p / 's2b.mp4')
    save(overlay_caption(w, h, 'One architect on your project, and only yours. Full permit sets in one to two weeks.', size=int(w * 0.055)), p / 'o3.png'); seg_from_clip(HOME / 'solution-call.mp4', p / 'o3.png', 3.0, p / 's3.mp4', w, h, start=1); segs.append(p / 's3.mp4')
    save(card_text(w, h, '5 days for an ADU. 10 for a house.', sub='From $6,000. Stamped by a California licensed architect.'), p / 'c4.png'); seg_from_png(p / 'c4.png', 1.8, p / 's4.mp4', w, h, zoom=True); segs.append(p / 's4.mp4')
    save(card_text(w, h, 'See if you qualify.', sub='Two minutes. Then a 15-minute call with your exact price.', cta='See if you qualify', url=URL), p / 'c5.png'); seg_from_png(p / 'c5.png', 2.2, p / 's5.mp4', w, h); segs.append(p / 's5.mp4')
    concat(segs, OUT / f'V2-{ratio}.mp4')


def build_I1(ratio):
    w, h = RATIOS[ratio]
    adu = card_spectrum(w, h, 'From $6,000 and 5 days for a small ADU.', sub='Fixed fee by size and location. Days by size. Stamped by a California licensed architect, structural, MEP, and Title 24 included.', tiles=[HG(2), HG(3), HG(8)], cta='See if you qualify', url=URL)
    save(adu, OUT / f'I1-adu-{ratio}.jpg')
    house = card_spectrum(w, h, 'From $17,000 and 10 days for a large home.', sub='Fixed fee by size and location. Days by size. Stamped by a California licensed architect, structural, MEP, and Title 24 included.', tiles=[HG(14), HG(11), HG(22)], cta='See if you qualify', url=URL)
    save(house, OUT / f'I1-house-{ratio}.jpg')


def build_I2(ratio):
    w, h = RATIOS[ratio]
    img = canvas(w, h, FOREST); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe(w, h)
    y = draw_block(d, (x0, y0 + 10, x1, y1), 'The city takes 60 days to review an ADU.', int(w * 0.082), WHITE)
    y = draw_block(d, (x0, y + 30, x1, y1), 'We take 5 to draw it.', int(w * 0.082), GOLD_LT, y=y + 30)
    y = draw_block(d, (x0, y + 40, x1, y1), 'Stamped, permit-ready, and every plan check comment answered within 3 business days.', int(w * 0.036), '#D9D4CA', False, y=y + 40)
    tw = int((x1 - x0) * 0.5); th = int(tw * 2 / 3)
    tt = tile(HG(3), tw, th); img.paste(tt, (x1 - tw, y1 - th - 150), tt)
    button(img, x0 + 190, y1 - 120, 'See if you qualify', w=380)
    d.text((x0, y1 - 0), '', font=font(10))
    save(img, OUT / f'I2-{ratio}.jpg')


# ─── round three (Nov 4): the Video 3 pattern, honest numbers ────────────────
OUT3 = ROOT / 'ads' / 'round3'
R3_URL = 'velocitystud.io'


def photo_cover(path, w, h):
    return fit_cover(Image.open(path).convert('RGB'), w, h)


def big_caption(w, h, lines, pos='top', accent_last=True):
    """Video 3 style: bold uppercase centered lines over a soft dark gradient band.
    `lines` is a list of strings, one per line. The last line is gold when accent_last."""
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe(w, h)
    size = int(w * 0.082)
    f = font(size)
    # shrink until the widest line fits the safe width, with a little air
    while size > 30 and max(d.textlength(ln.upper(), font=f) for ln in lines) > (x1 - x0) * 0.98:
        size -= 2; f = font(size)
    lh = int(size * 1.08)
    block = lh * len(lines)
    band_h = block + int(h * 0.16) + (0 if pos == 'top' else (h - y1) + int(h * 0.06))
    band = Image.new('RGBA', (w, band_h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for i in range(band_h):
        t = (band_h - i) / band_h if pos == 'top' else i / band_h
        bd.line([(0, i), (w, i)], fill=(12, 12, 12, int((190 if pos == 'top' else 235) * min(1, t * (1.6 if pos == 'top' else 4.5)))))
    by = 0 if pos == 'top' else h - band_h
    img.alpha_composite(band, (0, by))
    y = y0 + int(h * 0.02) if pos == 'top' else y1 - block - int(h * 0.02)
    for i, ln in enumerate(lines):
        ln = ln.upper()
        tw = d.textlength(ln, font=f)
        col = GOLD_LT if (accent_last and i == len(lines) - 1) else WHITE
        d.text(((w - tw) / 2 + 3, y + 3), ln, font=f, fill=(0, 0, 0, 140))
        d.text(((w - tw) / 2, y), ln, font=f, fill=col)
        y += lh
    return img


def scene(p, tag, photo, lines, dur, w, h, pos='top'):
    """Photo with a slow push-in and a big caption. Returns the segment path."""
    save(photo_cover(photo, w, h), p / f'{tag}.png')
    seg_from_png(p / f'{tag}.png', dur, p / f'{tag}-z.mp4', w, h, zoom=True)
    save(big_caption(w, h, lines, pos), p / f'{tag}-o.png')
    seg_from_clip(p / f'{tag}-z.mp4', p / f'{tag}-o.png', dur, p / f'{tag}-s.mp4', w, h)
    return p / f'{tag}-s.mp4'


def build_C(ratio):
    """Ad C: the whole house. Three photographed scenes, Video 3 cadence, true numbers, end card."""
    w, h = RATIOS[ratio]; segs = []
    p = TMP / f'c-{ratio}'; p.mkdir(exist_ok=True)
    segs.append(scene(p, 's1', HOME / 'ad-c-house.jpg', ['Permit-ready drawings', 'in 5 to 10', 'business days'], 5.0, w, h))
    segs.append(scene(p, 's2', HOME / 'ad-c-review.jpg', ['Architecture, structural,', 'MEP and Title 24.', 'One contract.'], 5.0, w, h, pos='bottom'))
    segs.append(scene(p, 's3', HOME / 'ad-c-stamp.jpg', ['Stamped by a California', 'licensed architect.'], 4.0, w, h))
    save(card_text(w, h, 'Months to a permit is normal. It should not be.', sub='ADUs, remodels, new homes and duplexes across California. Fixed fee, quoted before you pay.', cta='See if you qualify', url=R3_URL, bg=FOREST), p / 'c4.png')
    seg_from_png(p / 'c4.png', 3.0, p / 's4.mp4', w, h); segs.append(p / 's4.mp4')
    concat(segs, OUT3 / f'C-house-{ratio}.mp4')


def photo_band(img, path, frac):
    """Paste a cover-fitted photo into the top `frac` of the canvas with a soft fade into the card color."""
    w, h = img.size; ph = int(h * frac)
    img.paste(photo_cover(path, w, ph), (0, 0))
    fade_h = int(ph * 0.35)
    fade = Image.new('L', (w, fade_h), 0)
    fd = ImageDraw.Draw(fade)
    for i in range(fade_h):
        fd.line([(0, i), (w, i)], fill=int(255 * (i / fade_h) ** 1.5))
    solid = Image.new('RGB', (w, fade_h), img.getpixel((0, h - 1)))
    img.paste(solid, (0, ph - fade_h), fade)
    return ph


def image_ad(ratio, photo, headline, sub, cta, out, bg=FOREST, frac=None):
    w, h = RATIOS[ratio]
    img = canvas(w, h, bg); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe(w, h)
    tall = h > w * 1.4
    ph = photo_band(img, photo, frac or (0.52 if tall else 0.47))
    y = ph - int(w * 0.06)
    y = draw_block(d, (x0, y, x1, y1), headline, int(w * 0.076), WHITE, y=y)
    y = draw_block(d, (x0, y + 30, x1, y1), sub, int(w * 0.037), '#D9D4CA', False, y=y + 30)
    by = max(y + 50, y1 - 190)
    button(img, w // 2, by, cta)
    f2 = font(int(w * 0.03), False)
    d.text(((w - d.textlength(R3_URL, font=f2)) / 2, by + 134), R3_URL, font=f2, fill='#D9D4CA')
    save(img, OUT3 / f'{out}-{ratio}.jpg')


def build_D(ratio):
    """Ad D: carry. A graded duplex lot, the cost of waiting, our timeline, quoted."""
    image_ad(ratio, HOME / 'ad-d-duplex-site.jpg',
             'Every month without a permit is a loan payment on dirt.',
             'Duplex to fourplex permit sets in 10 to 15 business days. Architecture, structural, MEP and Title 24 under one contract, quoted in writing within one business day.',
             'Get a quote', 'D-carry', bg=DARK)


def build_E(ratio):
    """Ad E: same plan, next lot. A builder, repeat sets, priced per set."""
    image_ad(ratio, HOME / 'ad-e-builder.jpg',
             'Your plan. New lot. Permit set in a week.',
             'We adapt your plan to each lot, re-run structural and Title 24, and stamp a permit-ready set in 5 to 7 business days. Repeat sets for builders, priced per set after the first.',
             'Talk to Richman', 'E-builder', bg=FOREST)


# ─── round four (Dec 2): conversions and remodels, high-home-value zips ──────
# Same cadence as C. No dollar figure on screen: fees follow local market rates,
# and the ads run where the range sits at its upper end.
OUT4 = ROOT / 'ads' / 'round4'
R4_FEES = 'Business days count from the day we start. Fees follow local market rates. Your free rundown gives the exact fee for your address.'


def round4(ratio, tag, scenes, headline, sub):
    w, h = RATIOS[ratio]; segs = []
    p = TMP / f'{tag}-{ratio}'; p.mkdir(exist_ok=True)
    for i, (photo, lines, dur, pos) in enumerate(scenes, 1):
        segs.append(scene(p, f's{i}', photo, lines, dur, w, h, pos=pos))
    save(card_text(w, h, headline, sub=sub, cta='See if you qualify', url=R4_URL, bg=FOREST), p / 'end.png')
    seg_from_png(p / 'end.png', 3.5, p / 'send.mp4', w, h); segs.append(p / 'send.mp4')
    concat(segs, OUT4 / f'{tag}-{ratio}.mp4')


R4_URL = 'velocitystud.io'


def build_G(ratio):
    """Ad G: the garage is already built. Garage-to-ADU conversion."""
    round4(ratio, 'G-garage', [
        (HOME / 'ad-g-garage.jpg', ['Your garage is', 'already built.'], 4.0, 'top'),
        (HOME / 'ad-g-inside.jpg', ['Permit-ready ADU plans', 'in 5 business days.'], 5.0, 'top'),
        (HOME / 'ad-c-stamp.jpg', ['Stamped by a California', 'licensed architect.'], 4.0, 'top'),
    ], 'No new foundation to pour.',
        'We tell you in our first email if your lot needs a survey or soils report. ' + R4_FEES)


def build_H(ratio):
    """Ad H: room for family, inside the walls you already have. Interior ADU conversion."""
    round4(ratio, 'H-family', [
        (HOME / 'ad-h-family.jpg', ['Room for', 'family.'], 4.0, 'top'),
        (HOME / 'ad-h-basement.jpg', ['Inside the walls', 'you already have.'], 5.0, 'top'),
        (HOME / 'ad-c-stamp.jpg', ['Permit-ready in', '5 business days.'], 4.0, 'top'),
    ], 'An interior ADU, permit-ready.',
        'Conversions inside your existing walls across California. Structural, MEP and Title 24 included. ' + R4_FEES)


def build_R(ratio):
    """Ad R: walls coming out? Remodel permit set in 7 business days."""
    round4(ratio, 'R-remodel', [
        (HOME / 'ad-r-studs.jpg', ['Walls', 'coming out?'], 4.0, 'top'),
        (HOME / 'ad-r-plans.jpg', ['Stamped remodel plans', 'in 7 business days.'], 5.0, 'bottom'),
        (HOME / 'ad-c-stamp.jpg', ['Structural, MEP and', 'Title 24 included.'], 4.0, 'top'),
    ], 'Tired of waiting on remodel drawings?',
        'Kitchens, baths and moved walls across California, drawn, engineered and stamped by one team. ' + R4_FEES)


# ─── round five (Dec 3): stalled permits, owners who already hold their documents ──
# Same cadence as C and round four. Unblocked projects: the owner already has the
# survey, soils report or earlier plans, so drawings can start once we start.
OUT5 = ROOT / 'ads' / 'round5'
R5_FEES = 'Business days count from the day we start. Fees follow local market rates. Your free rundown gives the fee for your address.'


def round5(ratio, tag, scenes, headline, sub):
    w, h = RATIOS[ratio]; segs = []
    p = TMP / f'{tag}-{ratio}'; p.mkdir(exist_ok=True)
    for i, (photo, lines, dur, pos) in enumerate(scenes, 1):
        segs.append(scene(p, f's{i}', photo, lines, dur, w, h, pos=pos))
    save(card_text(w, h, headline, sub=sub, cta='See if you qualify', url=R4_URL, bg=FOREST), p / 'end.png')
    seg_from_png(p / 'end.png', 3.5, p / 'send.mp4', w, h); segs.append(p / 'send.mp4')
    concat(segs, OUT5 / f'{tag}-{ratio}.mp4')


def build_S(ratio):
    """Ad S: permit stalled? We redraw the set and answer the comments so it is ready to resubmit. No speed claim (none approved for this service)."""
    round5(ratio, 'S-stalled', [
        (HOME / 'ad-s-stalled.jpg', ['Permit', 'stalled?'], 4.0, 'top'),
        (HOME / 'ad-s-redraw.jpg', ['We redraw it and', 'answer the comments.'], 5.0, 'top'),
        (HOME / 'ad-c-stamp.jpg', ['Redrawn and ready', 'to resubmit.'], 4.0, 'top'),
    ], 'Existing surveys and reports can help.',
        "Send your plans, the city's comments and the survey and reports you already have. In our first email we tell you which documents your project needs. ADUs, large additions and new homes across California. Fees follow local market rates. Your free rundown gives the fee for your address.")


def build_S2(ratio):
    """Ad S2: a survey on hand can mean an earlier start. Bring what you have."""
    round5(ratio, 'S2-docs', [
        (HOME / 'ad-s2-docs.jpg', ['A survey', 'on hand?'], 4.0, 'top'),
        (HOME / 'ad-s-redraw.jpg', ['Then work can', 'start sooner.'], 5.0, 'top'),
        (HOME / 'ad-c-stamp.jpg', ['Ready to submit 5 to 10 business', 'days after we start.'], 4.0, 'top'),
    ], 'Bring what you already have.',
        'Survey, soils report, arborist report or plans from an earlier designer. In our first email we check what your project needs and ask local firms for quotes on anything missing. ADUs, large additions and new homes across California. ' + R5_FEES)


# ─── round six (Dec 5): LA fire rebuilds (Palisades, Malibu, Altadena) ────────
# Claims match fire-rebuild.html word for word where possible: 8 to 10 business
# days by size from the day we start, no size percent (the City and County limits
# differ), no insurance or legal advice, no fixed fee. Images show the rebuild
# ahead, never ruins.
OUT6 = ROOT / 'ads' / 'round6'
R6_URL = 'velocitystud.io/fire-rebuild'


def build_F1(ratio):
    """Ad F1: whole-house rebuild, ad C cadence. Three scenes and an end card."""
    w, h = RATIOS[ratio]; segs = []
    p = TMP / f'F1-{ratio}'; p.mkdir(exist_ok=True)
    segs.append(scene(p, 's1', HOME / 'ad-f-frame.jpg', ['Planning your', 'rebuild?'], 4.0, w, h))
    segs.append(scene(p, 's2', HOME / 'ad-f-lot.jpg', ['Permit-ready plans', 'in 8 to 10', 'business days.'], 5.0, w, h))
    segs.append(scene(p, 's3', HOME / 'ad-c-stamp.jpg', ['Stamped by a California', 'licensed architect.'], 4.0, w, h))
    save(card_text(w, h, 'We check your rebuild path first.',
                   sub='We work in the Palisades, Malibu and Altadena. We check the like-for-like path for your parcel before you pay, and the city or county makes the final call. '
                       'Business days count from the day we start, by home size. Fees follow local market rates.',
                   cta='Get your permit path', url=R6_URL, bg=FOREST), p / 'end.png')
    seg_from_png(p / 'end.png', 4.0, p / 'send.mp4', w, h); segs.append(p / 'send.mp4')
    concat(segs, OUT6 / f'F1-rebuild-{ratio}.mp4')


def build_F2(ratio):
    """Ad F2: plain, text-led card. What we deliver for a rebuild, in three lines."""
    w, h = RATIOS[ratio]
    img = canvas(w, h, FOREST); d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = safe(w, h)
    tall = h > w * 1.4
    lines = ['Stamped by a California licensed architect.',
             'Structural, MEP and Title 24 in one set.',
             'We know the City and County rebuild paths.']
    sq = h < w * 1.1
    hs, bs, ns = int(w * (0.10 if tall else 0.072 if sq else 0.088)), int(w * (0.04 if not sq else 0.036)), int(w * (0.032 if not sq else 0.029))
    # measure the block so it sits centered in the safe box
    hf, bf, nf = font(hs), font(bs), font(ns, False)
    head = wrap(d, 'Permit-ready rebuild drawings.', hf, x1 - x0)
    bl = [wrap(d, t, bf, x1 - x0 - 70) for t in lines]
    note = wrap(d, 'We check the like-for-like path for your parcel before you pay. Fees follow local market rates.', nf, x1 - x0)
    gap_b = int(bs * (0.9 if tall else 0.3 if sq else 0.55))
    total = (int(w * 0.03) + 40) + len(head) * int(hs * 1.06) + int(hs * 0.42) + 12 + (40 if sq else 60) \
        + sum(len(b) * int(bs * 1.2) for b in bl) + gap_b * (len(bl) - 1) + 30 + len(note) * int(ns * 1.35) + (36 if sq else 60) + 110 + 50
    y = max(y0, (y0 + y1 - total) // 2)
    d.text((x0, y), 'PALISADES  ·  MALIBU  ·  ALTADENA', font=font(int(w * 0.03)), fill=TEAL_LT); y += int(w * 0.03) + 40
    for ln in head:
        d.text((x0, y), ln, font=hf, fill=WHITE); y += int(hs * 1.06)
    y += int(hs * 0.42); gradient_bar(img, x0 + 12, x1 - 12, y); y += 12 + (40 if sq else 60)
    for b in bl:
        r = int(bs * 0.42); cy = y + int(bs * 0.7)
        d.ellipse((x0, cy - r, x0 + 2 * r, cy + r), fill=TEAL)
        d.line([(x0 + r * 0.5, cy), (x0 + r * 0.9, cy + r * 0.4), (x0 + r * 1.5, cy - r * 0.45)], fill=WHITE, width=max(3, r // 4))
        for ln in b:
            d.text((x0 + 70, y), ln, font=bf, fill=WHITE); y += int(bs * 1.2)
        y += gap_b
    y += 30 - gap_b
    for ln in note:
        d.text((x0, y), ln, font=nf, fill='#D9D4CA'); y += int(ns * 1.35)
    by = max(y + 60, y1 - 190) if tall else y + (36 if sq else 60)
    button(img, w // 2, by, 'Get your permit path')
    f2 = font(int(w * 0.03), False)
    d.text(((w - d.textlength(R6_URL, font=f2)) / 2, by + 134), R6_URL, font=f2, fill='#D9D4CA')
    save(img, OUT6 / f'F2-text-{ratio}.jpg')


BUILDERS = {'V1': build_V1, 'V2': build_V2, 'I1': build_I1, 'I2': build_I2, 'C': build_C, 'D': build_D, 'E': build_E,
            'G': build_G, 'H': build_H, 'R': build_R, 'S': build_S, 'S2': build_S2, 'F1': build_F1, 'F2': build_F2}

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); OUT3.mkdir(parents=True, exist_ok=True); OUT4.mkdir(parents=True, exist_ok=True); OUT5.mkdir(parents=True, exist_ok=True); OUT6.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[1:] or list(BUILDERS)
    for k in wanted:
        for ratio in RATIOS:
            BUILDERS[k](ratio)
            print('built', k, ratio, flush=True)
    for f in sorted(list(OUT.iterdir()) + list(OUT3.iterdir()) + list(OUT4.iterdir()) + list(OUT5.iterdir()) + list(OUT6.iterdir())):
        print(f'  {f.name:22s} {f.stat().st_size // 1024:6d} KB')

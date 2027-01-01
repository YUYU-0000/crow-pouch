"""画像素动图常用的几样。直接跑可以把动图拼成一张：python pixel.py a.gif 0.5,1,2.5"""
import sys
from collections import Counter
from PIL import Image


def edge(im, color):
    """给露在外面的颜色补上描边"""
    out, (w, h) = im.copy(), im.size
    for y in range(h):
        for x in range(w):
            if im.getpixel((x, y))[3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if 0 <= u < w and 0 <= v < h:
                    p = im.getpixel((u, v))
                    if p[3] and p[:3] != tuple(color):
                        out.putpixel((x, y), tuple(color) + (255,))
                        break
    return out


def cut_rows(im, rows, col=5):
    """抽掉几行来压扁，同时在 col 那列加宽同样的格数。rows 挑身子里的行，别挑脸"""
    cut, k = set(rows), len(rows)
    ys = [y for y in range(im.height) if y not in cut]
    xs = list(range(col)) + [col] * k + list(range(col, im.width))
    out = Image.new('RGBA', (len(xs), len(ys)))
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            out.putpixel((i, j), im.getpixel((x, y)))
    return out


def recolor(im, table):
    """table 写成 {(旧色): (新色)}，透明度不动"""
    out = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] and p[:3] in table:
                out.putpixel((x, y), tuple(table[p[:3]]) + (p[3],))
    return out


def save_gif(frames, path, scale=8, ms=60, keep=()):
    """frames 是原大小的图。keep 放一定要留住的颜色，眼睛腮红眼泪这些"""
    frames = [f.convert('RGB') for f in frames]
    count = Counter()
    for f in frames:
        count.update({c: n for n, c in f.getcolors(1 << 24)})
    keep = [tuple(c) for c in keep]
    colors = (keep + [c for c, _ in count.most_common() if c not in keep])[:254]
    pal = Image.new('P', (1, 1))
    pal.putpalette([v for c in colors for v in c] + [0] * (768 - 3 * len(colors)))
    big = [f.resize((f.width * scale, f.height * scale), 0).quantize(palette=pal, dither=0) for f in frames]
    big[0].save(path, save_all=True, append_images=big[1:], duration=ms, loop=0, disposal=1, optimize=False)


def relight(im, mask, pattern, reach=6, gain=1.0):
    """换花纹，留光照。mask 是要换的格子，pattern(x, y) 返回那一格的 (r, g, b) 倍数，平均是 1"""
    import numpy as np
    src = np.array(im.convert('RGB')).astype(float)
    m = np.array(mask.convert('L')) > 127
    out = src.copy()
    for y, x in zip(*np.nonzero(m)):
        ys, xs = slice(max(0, y - reach), y + reach + 1), slice(max(0, x - reach), x + reach + 1)
        light = src[ys, xs][m[ys, xs]].mean(0)
        out[y, x] = np.clip(light * gain * np.array(pattern(x, y)), 0, 255)
    return Image.fromarray(out.round().astype('uint8'))


def sheet(path, times, out='sheet.png', width=300, cols=6):
    """按秒数挑几帧拼成一张"""
    g, starts, t = Image.open(path), [], 0
    for k in range(g.n_frames):
        g.seek(k)
        starts.append(t)
        t += g.info.get('duration', 100)
    w, h = width, round(width * g.height / g.width)
    page = Image.new('RGB', (min(len(times), cols) * (w + 4), -(-len(times) // cols) * (h + 4)))
    for i, s in enumerate(times):
        g.seek(max(k for k, a in enumerate(starts) if a <= s * 1000))
        page.paste(g.convert('RGB').resize((w, h), 0), (i % cols * (w + 4), i // cols * (h + 4)))
    page.save(out)
    print('存到', out, '全长', t / 1000, '秒')


if __name__ == '__main__':
    sheet(sys.argv[1], [float(v) for v in sys.argv[2].split(',')])

"""Procedural backgrounds for the YouTube Shorts (no stock photos: the photo sites are blocked from the build
machine, and generated skies carry no licence questions). Each is drawn 20% larger than the 1080x1920 frame so
the video can drift slowly across it.

    python3 youtube/backgrounds.py      # writes youtube/bg/<name>.jpg
"""
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1296, 2304


def noise(seed, scale, octaves=5):
    rng = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(scale * 2 ** o))
        small = rng.random((max(2, int(s * H / W)), s)).astype(np.float32)
        layer = np.asarray(Image.fromarray(small * 255).resize((W, H), Image.BICUBIC), np.float32) / 255
        out += amp * layer; tot += amp; amp *= 0.5
    return out / tot


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grad(stops):
    """Vertical gradient from (pos, (r, g, b)) stops."""
    y = np.linspace(0, 1, H)[:, None]
    out = np.zeros((H, 1, 3), np.float32)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        t = np.clip((y - p0) / (p1 - p0), 0, 1)
        m = ((y >= p0) & (y <= p1)).astype(np.float32)
        out += m[..., None] * (np.array(c0) + (np.array(c1) - np.array(c0)) * t[..., None])
    return np.repeat(out, W, axis=1)


def glow(cx, cy, rx, ry):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.exp(-(((x - cx * W) / (rx * W)) ** 2 + ((y - cy * H) / (ry * H)) ** 2))


def clouds(img, seed, cover, dark, lit, glow_map, scale=3, stretch=True):
    n = noise(seed, scale)
    if stretch:   # long horizontal cloud banks
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W // 3, H)).resize((W, H), Image.BICUBIC), np.float32) / 255
    m = smooth(n, 1 - cover, 1 - cover + 0.22)
    col = np.array(dark)[None, None] * (1 - glow_map[..., None]) + np.array(lit)[None, None] * glow_map[..., None]
    return img * (1 - m[..., None]) + col * m[..., None]


def golden():
    sky = grad([(0, (12, 10, 18)), (0.35, (40, 26, 24)), (0.6, (150, 82, 36)), (0.68, (214, 140, 58)), (0.74, (60, 34, 18)), (1, (10, 7, 6))])
    g = glow(0.5, 0.66, 0.55, 0.10)
    sky = sky + g[..., None] * np.array([90, 55, 15])
    sky = clouds(sky, 7, 0.68, (28, 20, 22), (230, 150, 70), glow(0.5, 0.66, 0.9, 0.22))
    land = smooth(np.linspace(0, 1, H), 0.715, 0.73)[:, None, None]
    return sky * (1 - land) + np.array([8, 6, 5]) * land


def night():
    sky = grad([(0, (4, 6, 18)), (0.55, (14, 22, 52)), (0.8, (34, 44, 84)), (1, (8, 10, 22))])
    sky = clouds(sky, 11, 0.45, (12, 18, 40), (40, 52, 92), glow(0.5, 0.8, 0.9, 0.3), scale=4)
    rng = np.random.default_rng(3)
    stars = np.zeros((H, W), np.float32)
    ys, xs = rng.integers(0, int(H * 0.7), 1400), rng.integers(0, W, 1400)
    stars[ys, xs] = rng.random(1400) ** 3 * 255
    stars = np.asarray(Image.fromarray(stars.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)), np.float32) * 3.2
    return sky + stars[..., None]


def dawn():
    sky = grad([(0, (22, 14, 34)), (0.4, (70, 40, 72)), (0.62, (190, 110, 110)), (0.7, (240, 170, 130)), (0.76, (70, 40, 50)), (1, (14, 9, 14))])
    sky = clouds(sky, 23, 0.66, (40, 26, 44), (245, 160, 140), glow(0.5, 0.68, 0.9, 0.2))
    land = smooth(np.linspace(0, 1, H), 0.745, 0.76)[:, None, None]
    return sky * (1 - land) + np.array([12, 8, 12]) * land


def rays():
    base = grad([(0, (46, 34, 22)), (0.5, (22, 16, 12)), (1, (6, 5, 4))])
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = np.arctan2(x - W * 0.5, y + H * 0.15)
    beams = 0.6 * (np.sin(ang * 34) * 0.5 + 0.5) ** 3 + 0.5 * (np.sin(ang * 13 + 1.3) * 0.5 + 0.5) ** 4
    fall = np.exp(-(y / (H * 0.75)) ** 2)
    light = beams * fall * glow(0.5, 0.0, 0.7, 0.8)
    light = np.asarray(Image.fromarray(np.clip(light * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    out = base + light[..., None] * np.array([110, 80, 42])
    out = out + glow(0.5, -0.05, 0.35, 0.25)[..., None] * np.array([120, 90, 50])
    dust = noise(5, 40, 2)
    return out * (0.92 + 0.16 * dust[..., None])


BACKGROUNDS = {"golden": golden, "night": night, "dawn": dawn, "rays": rays}


def path(name):
    return os.path.join(HERE, "bg", f"{name}.jpg")


def make(name):
    arr = BACKGROUNDS[name]()
    grain = np.random.default_rng(9).normal(0, 2.0, (H, W, 1))
    img = Image.fromarray(np.clip(arr + grain, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    os.makedirs(os.path.dirname(path(name)), exist_ok=True)
    img.save(path(name), quality=92)
    return path(name)


if __name__ == "__main__":
    for n in BACKGROUNDS:
        print(make(n))

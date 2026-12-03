"""Build the app slides from real screenshots of the current app (web/app/, copied from the owner's design canvas
"Scripture Spark - Core Screens", 2026-12-03):

  web/promo.jpg      last slide of every carousel: "Read Scripture together." + the Home screen in a phone
  web/app_steps.jpg  "How it works" (Connect, Read, Reflect, Unlock) for the app stories

1080x1440; nothing important below y = 1130 (TikTok's caption covers the bottom ~250-310 px).
    python3 story/make_app_slides.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
APP = os.path.join(ROOT, "web", "app")
FONT = os.path.join(ROOT, "youtube", "fonts", "DMSans.ttf")
PURPLE, DEEP, CREAM, YELLOW, INK = (75, 42, 140), (52, 28, 104), (251, 233, 221), (248, 207, 60), (43, 27, 77)
W, H = 1080, 1440


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


def centered(d, y, text, f, fill):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


def rounded(img, r):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), r, fill=255)
    out = img.convert("RGBA"); out.putalpha(m); return out


def phone(shot, width):
    """The screenshot inside a simple dark phone frame with a soft shadow."""
    s = Image.open(shot).convert("RGB")
    sw = width - 36; sh = round(s.height * sw / s.width)
    s = rounded(s.resize((sw, sh), Image.LANCZOS), 54)
    frame = Image.new("RGBA", (width, sh + 36), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, width - 1, sh + 35), 70, fill=(24, 16, 40, 255))
    frame.alpha_composite(s, (18, 18))
    return frame


def promo():
    img = Image.new("RGBA", (W, H), PURPLE + (255,))
    d = ImageDraw.Draw(img)
    for r, a in ((700, 40), (460, 40)):   # soft glow behind the phone
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((W / 2 - r, 900 - r, W / 2 + r, 900 + r), fill=(120, 80, 200, a))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(img)
    centered(d, 80, "Read Scripture", font(96), (255, 255, 255))
    centered(d, 182, "together.", font(96), YELLOW)
    centered(d, 306, "One chapter a day with a friend or your spouse.", font(36, "Medium"), (233, 222, 255))
    # yellow pill like the app's buttons
    f = font(36); t = "Search “Scripture Spark” in the App Store"
    tw = d.textlength(t, font=f); x0 = (W - tw) / 2 - 36
    d.rounded_rectangle((x0, 372, W - x0, 446), 37, fill=YELLOW)
    centered(d, 384, t, f, INK)
    p = phone(os.path.join(APP, "home.png"), 560)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(((W - 560) / 2 + 10, 520, (W + 560) / 2 + 10, H + 200), 70, fill=(10, 5, 30, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
    img.alpha_composite(p, ((W - p.width) // 2, 500))
    img.convert("RGB").save(os.path.join(ROOT, "web", "promo.jpg"), quality=92)


def steps():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    centered(d, 40, "How it works", font(80), INK)
    centered(d, 134, "Read the Bible together, one chapter a day.", font(34, "Medium"), (110, 88, 150))
    # each onboarding screen cropped to its illustration, 2 x 2, with the app's own step titles and lines underneath
    labels = [("1. Connect", "Pair up with a friend or your spouse."), ("2. Read", "Read one chapter a day, together."),
              ("3. Reflect", "Answer a couple of short questions."), ("4. Unlock", "Then see each other's answers.")]
    cw = 300; chh = round(cw * 900 / 780)
    for i, n in enumerate(("02", "03", "04", "05")):
        s = Image.open(os.path.join(APP, f"how-{n}.png")).convert("RGB").crop((0, 160, 780, 1060))
        s = rounded(s.resize((cw, chh), Image.LANCZOS), 30)
        x = 170 + (i % 2) * (cw + 140); y = 206 + (i // 2) * (chh + 112)
        img.paste(s, (x, y), s)
        t, sub = labels[i]
        f1, f2 = font(36), font(24, "Medium")
        d.text((x + (cw - d.textlength(t, font=f1)) / 2, y + chh + 12), t, font=f1, fill=INK)
        d.text((x + (cw - d.textlength(sub, font=f2)) / 2, y + chh + 60), sub, font=f2, fill=(110, 88, 150))
    img.save(os.path.join(ROOT, "web", "app_steps.jpg"), quality=92)


if __name__ == "__main__":
    promo(); steps(); print("wrote web/promo.jpg and web/app_steps.jpg")

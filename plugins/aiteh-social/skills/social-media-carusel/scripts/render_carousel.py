#!/usr/bin/env python3
"""Generează un carusel (PNG-uri 1080x1350, PDF pentru LinkedIn, previzualizare) din două fișiere JSON.

Folosire:
    python3 render_carousel.py --spec carousel.json --style style.json --out folder_iesire

- `style.json`: stilul brandului, construit din profilul brandului (unealta MCP
  `get_brand_profile`): culori, fonturi, logo, decor. Scriptul nu are valori de brand proprii.
- `carousel.json`: conținutul caruselului:
{
  "series_title": "...",                      // opțional, apare mic pe copertă
  "label_a": "...", "label_b": "...",         // obligatorii dacă există slide-uri comparison
  "slides": [
    {"type": "cover", "title": "...", "subtitle": "...", "prompt": "..."},
    {"type": "comparison", "subject": "...", "a": "...", "b": "..."},
    {"type": "text", "title": "...", "text": "..."},
    {"type": "final", "title": "...", "cta": "...", "subtext": "..."}
  ]
}
"""
import argparse
import json
import os
import re

from PIL import Image, ImageDraw, ImageFont

# Fontul de rezervă, când profilul brandului nu are fonturi: un font de sistem cu diacritice românești.
# Pluginul nu aduce fonturi proprii. Se ia primul fișier găsit din listă.
_WINDOWS_FONTS = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
SYSTEM_FONTS = {
    "bold": [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        os.path.join(_WINDOWS_FONTS, "arialbd.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
    ],
    "regular": [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        os.path.join(_WINDOWS_FONTS, "arial.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf",
    ],
}


def system_font(weight):
    """Calea primului font de sistem găsit pentru greutatea cerută, sau None."""
    return next((p for p in SYSTEM_FONTS[weight] if os.path.isfile(p)), None)


NO_SYSTEM_FONT = ("Nu am găsit pe acest calculator un font de rezervă (Arial, DejaVu Sans sau Liberation Sans). "
                  "Pune fonturile brandului în profil sau dă în stil calea unui font.")

FONT_ROLES = {"heading": "bold", "body": "regular"}
W, H = 1080, 1350
M = 84  # margine
HEX = re.compile(r"^#?([0-9a-fA-F]{6})$")
WHITE, BLACK = (255, 255, 255), (0, 0, 0)
SLIDE_TYPES = ("cover", "comparison", "text", "final")


class StyleError(ValueError):
    """Stilul sau specificația sunt incomplete ori greșite; mesajul e pentru persoană."""


# ---------- culori ----------

def hex_to_rgb(value):
    m = HEX.match(str(value or "").strip())
    if not m:
        raise StyleError(f"Culoarea „{value}” nu e un cod hex de forma #RRGGBB.")
    h = m.group(1)
    return tuple(int(h[i:i + 2], 16) for i in range(0, 6, 2))


def luminance(rgb):
    def chan(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (chan(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def readable_on(background, preferred=None, minimum=4.5):
    if preferred is not None and contrast(preferred, background) >= minimum:
        return preferred
    return WHITE if contrast(WHITE, background) >= contrast(BLACK, background) else BLACK


def mix(a, b, t):
    """Amestecă două culori: t=0 dă a, t=1 dă b."""
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def shade(rgb, amount):
    """Varianta mai închisă (sau mai deschisă, pentru fundaluri foarte închise) a unei culori, pentru decor."""
    target = BLACK if luminance(rgb) > 0.03 else WHITE
    return mix(rgb, target, amount)


# ---------- stilul brandului ----------

def load_style(raw):
    if not isinstance(raw, dict):
        raise StyleError("Stilul brandului trebuie să fie un obiect JSON.")
    colors = raw.get("colors") or {}
    missing = [k for k in ("primary", "accent") if not colors.get(k)]
    if missing:
        raise StyleError("Lipsesc culorile brandului: " + ", ".join(f"colors.{k}" for k in missing)
                         + ". Ia-le din profilul brandului (visualIdentity.colors).")
    primary = hex_to_rgb(colors["primary"])
    accent = hex_to_rgb(colors["accent"])
    background = hex_to_rgb(colors["background"]) if colors.get("background") else primary
    text = hex_to_rgb(colors["text"]) if colors.get("text") else None

    given = raw.get("fonts") or {}
    for role in given:
        if role not in FONT_ROLES:
            raise StyleError(f"Rol de font necunoscut: {role} (se acceptă heading și body).")
    fonts = {role: given.get(role) or system_font(weight) for role, weight in FONT_ROLES.items()}
    if not all(fonts.values()):
        raise StyleError(NO_SYSTEM_FONT)
    for path in fonts.values():
        if not os.path.isfile(path):
            raise StyleError(f"Fontul „{path}” nu există.")
    logo = raw.get("logo") or None
    if logo and not os.path.isfile(logo):
        raise StyleError(f"Logo-ul „{logo}” nu există.")
    decor = raw.get("decor") or "circles"
    if decor not in ("circles", "none"):
        raise StyleError("decor trebuie să fie circles sau none.")

    on_bg = readable_on(background, WHITE)
    surface = WHITE
    surface_text = readable_on(surface, text or primary)
    return {
        "background": background,
        "on_background": on_bg,
        "muted": mix(on_bg, background, 0.3),
        "decor": shade(background, 0.14),
        "decor_kind": decor,
        "card_a": shade(background, 0.14),
        "card_a_text": mix(on_bg, background, 0.2),
        "card_b": surface,
        "card_b_text": surface_text,
        "card_b_label": accent if contrast(accent, surface) >= 3 else surface_text,
        "accent": accent,
        "on_accent": readable_on(accent, WHITE),
        "fonts": fonts,
        "logo": logo,
    }


def validate_spec(spec):
    slides = spec.get("slides") or []
    if not slides:
        raise StyleError("Caruselul nu are slide-uri (slides).")
    for i, s in enumerate(slides, 1):
        if s.get("type") not in SLIDE_TYPES:
            raise StyleError(f"Slide-ul {i} are tipul „{s.get('type')}”; tipuri acceptate: {', '.join(SLIDE_TYPES)}.")
    if any(s["type"] == "comparison" for s in slides) and not (spec.get("label_a") and spec.get("label_b")):
        raise StyleError("Slide-urile comparison cer label_a și label_b în specificație.")
    return slides


# ---------- desen ----------

class Renderer:
    def __init__(self, style):
        self.s = style

    def font(self, role, size):
        return ImageFont.truetype(self.s["fonts"][role], size)

    @staticmethod
    def wrap(d, text, f, width):
        lines = []
        for par in text.split("\n"):
            cur = ""
            for w in par.split():
                t = (cur + " " + w).strip()
                if d.textlength(t, font=f) <= width:
                    cur = t
                else:
                    if cur:
                        lines.append(cur)
                    cur = w
            lines.append(cur)
        return lines

    def write(self, d, xy, text, f, color, width, spacing=1.18, center=False):
        x, y = xy
        for line in self.wrap(d, text, f, width):
            dx = (width - d.textlength(line, font=f)) / 2 if center else 0
            d.text((x + dx, y), line, font=f, fill=color)
            y += int(f.size * spacing)
        return y

    def height(self, d, text, f, width, spacing=1.18):
        return len(self.wrap(d, text, f, width)) * int(f.size * spacing)

    def background(self, variant):
        im = Image.new("RGB", (W, H), self.s["background"])
        if self.s["decor_kind"] == "circles":
            d = ImageDraw.Draw(im)
            positions = [[(-180, 820, 460), (760, -160, 420), (820, 1050, 260)],
                         [(700, 900, 520), (-140, -120, 360)],
                         [(-220, 260, 420), (780, 1120, 330), (860, -90, 240)]][variant % 3]
            for cx, cy, r in positions:
                d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=self.s["decor"], width=int(r * 0.42))
        return im

    def logo(self, im, size=86, pos=None):
        if not self.s["logo"]:
            return
        lg = Image.open(self.s["logo"]).convert("RGBA")
        lg = lg.resize((size, int(lg.height * size / lg.width)), Image.LANCZOS)
        im.paste(lg, pos or (W - M - size, H - M - lg.height + 10), lg)

    def number(self, d, i, n):
        d.text((M, H - M - 18), f"{i}/{n}", font=self.font("body", 30), fill=self.s["muted"])

    def card(self, d, box, fill, label, label_color, text, text_color, f_text):
        x0, y0, x1, _ = box
        d.rounded_rectangle(box, radius=34, fill=fill)
        d.text((x0 + 52, y0 + 46), label, font=self.font("heading", 38), fill=label_color)
        self.write(d, (x0 + 52, y0 + 116), text, f_text, text_color, x1 - x0 - 104, 1.22)

    def cover(self, s, spec, i, n):
        st = self.s
        im = self.background(0)
        d = ImageDraw.Draw(im)
        if spec.get("series_title"):
            f = self.font("heading", 34)
            tw = d.textlength(spec["series_title"], font=f)
            d.rounded_rectangle([M, 150, M + tw + 56, 214], radius=32, fill=st["accent"])
            d.text((M + 28, 160), spec["series_title"], font=f, fill=st["on_accent"])
        ft, fsub = self.font("heading", 124), self.font("body", 48)
        h = self.height(d, s["title"], ft, W - 2 * M, 1.05)
        if s.get("subtitle"):
            h += 50 + self.height(d, s["subtitle"], fsub, W - 2 * M, 1.25)
        y = max(280, (H - h) / 2 - 20)
        y = self.write(d, (M, y), s["title"], ft, st["on_background"], W - 2 * M, 1.05)
        if s.get("subtitle"):
            self.write(d, (M, y + 50), s["subtitle"], fsub, st["muted"], W - 2 * M, 1.25)
        if s.get("prompt"):
            f = self.font("heading", 38)
            tx = W - M - 46 - d.textlength(s["prompt"], font=f)
            d.text((tx, H - M - 30), s["prompt"], font=f, fill=st["on_background"])
            ay = H - M - 30 + 24  # săgeată desenată, ca să nu depindă de font
            d.line([(W - M - 34, ay), (W - M, ay)], fill=st["on_background"], width=6)
            d.polygon([(W - M + 4, ay), (W - M - 14, ay - 14), (W - M - 14, ay + 14)], fill=st["on_background"])
        self.logo(im, 86, (M, H - M - 92))
        return im

    def comparison(self, s, spec, i, n):
        st = self.s
        im = self.background(i)
        d = ImageDraw.Draw(im)
        fs, fa, fb = self.font("heading", 70), self.font("body", 50), self.font("heading", 50)
        width = W - 2 * M
        hs = self.height(d, s["subject"], fs, width, 1.1)
        ha = 116 + self.height(d, s["a"], fa, width - 104, 1.22) + 46
        hb = 116 + self.height(d, s["b"], fb, width - 104, 1.22) + 46
        total = hs + 56 + ha + 34 + hb
        y = max(110, (H - 120 - total) / 2)  # bloc centrat pe verticală, deasupra subsolului
        y = self.write(d, (M, y), s["subject"], fs, st["on_background"], width, 1.1) + 56
        self.card(d, (M, y, W - M, y + ha), st["card_a"], spec["label_a"], st["muted"], s["a"], st["card_a_text"], fa)
        y2 = y + ha + 34
        self.card(d, (M, y2, W - M, y2 + hb), st["card_b"], spec["label_b"], st["card_b_label"], s["b"],
                  st["card_b_text"], fb)
        self.number(d, i, n)
        self.logo(im)
        return im

    def text(self, s, spec, i, n):
        st = self.s
        im = self.background(i)
        d = ImageDraw.Draw(im)
        y = self.write(d, (M, 180), s["title"], self.font("heading", 76), st["on_background"], W - 2 * M, 1.1)
        self.write(d, (M, y + 50), s["text"], self.font("body", 46), st["muted"], W - 2 * M, 1.3)
        self.number(d, i, n)
        self.logo(im)
        return im

    def final(self, s, spec, i, n):
        st = self.s
        im = self.background(2)
        d = ImageDraw.Draw(im)
        ft = self.font("heading", 84)
        h = self.height(d, s["title"], ft, W - 2 * M, 1.1)
        y = self.write(d, (M, (H - h) / 2 - 170), s["title"], ft, st["on_background"], W - 2 * M, 1.1, center=True)
        if s.get("cta"):
            f = self.font("heading", 44)
            tw = d.textlength(s["cta"], font=f)
            x0 = (W - tw) / 2 - 50
            d.rounded_rectangle([x0, y + 70, x0 + tw + 100, y + 70 + 104], radius=52, fill=st["accent"])
            d.text((x0 + 50, y + 98), s["cta"], font=f, fill=st["on_accent"])
            y += 70 + 104
        if s.get("subtext"):
            self.write(d, (M, y + 36), s["subtext"], self.font("body", 38), st["muted"], W - 2 * M, 1.25, center=True)
        self.logo(im, 120, ((W - 120) // 2, H - M - 130))
        return im

    def render(self, slide, spec, i, n):
        return getattr(self, slide["type"])(slide, spec, i, n)


def render_carousel(spec, style_raw, out):
    style = load_style(style_raw)
    slides = validate_spec(spec)
    os.makedirs(out, exist_ok=True)
    r = Renderer(style)
    files = []
    for i, s in enumerate(slides, 1):
        p = os.path.join(out, f"slide_{i:02d}.png")
        r.render(s, spec, i, len(slides)).save(p, optimize=True)
        files.append(p)
    # PDF pentru LinkedIn (acolo caruselul se postează ca document)
    imgs = [Image.open(p).convert("RGB") for p in files]
    imgs[0].save(os.path.join(out, "carousel.pdf"), save_all=True, append_images=imgs[1:], resolution=150)
    # previzualizare: toate slide-urile pe un rând, pentru verificare
    small = [Image.open(p).resize((270, 338)) for p in files]
    prev = Image.new("RGB", (270 * len(small) + 10 * (len(small) - 1), 338), (30, 30, 30))
    for k, m in enumerate(small):
        prev.paste(m, (k * 280, 0))
    prev.save(os.path.join(out, "preview.png"))
    return files


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--style", required=True, help="Stilul brandului, construit din profilul brandului")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    with open(a.spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    with open(a.style, encoding="utf-8") as fh:
        style = json.load(fh)
    try:
        files = render_carousel(spec, style, a.out)
    except StyleError as e:
        raise SystemExit(str(e))
    print("\n".join(files))


if __name__ == "__main__":
    main()

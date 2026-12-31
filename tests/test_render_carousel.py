"""Generatorul de carusele primește stilul brandului din profil și nu are valori de brand proprii."""
import json
import os
import shutil
import tempfile
import unittest

from PIL import Image

from helpers import SKILLS, carousel_module

rc = carousel_module()
EXAMPLE = os.path.join(SKILLS, "social-media-carusel", "examples", "example_carousel.json")


def example_spec():
    with open(EXAMPLE, encoding="utf-8") as fh:
        return json.load(fh)


class CarouselStyleTests(unittest.TestCase):
    def test_missing_minimum_colors_are_refused(self):
        with self.assertRaises(rc.StyleError) as ctx:
            rc.load_style({"colors": {"accent": "#FF8800"}})
        self.assertIn("colors.primary", str(ctx.exception))

    def test_unknown_font_role_is_refused(self):
        with self.assertRaises(rc.StyleError):
            rc.load_style({"colors": {"primary": "#112233", "accent": "#FF8800"}, "fonts": {"titlu": "x.ttf"}})

    def test_text_colors_follow_contrast(self):
        dark = rc.load_style({"colors": {"primary": "#112233", "accent": "#FF8800"}})
        light = rc.load_style({"colors": {"primary": "#F4EEE0", "accent": "#0A7A3B"}})
        self.assertEqual(dark["on_background"], rc.WHITE)
        self.assertEqual(light["on_background"], rc.BLACK)

    def test_comparison_requires_labels_from_the_spec(self):
        spec = example_spec()
        del spec["label_a"]
        with self.assertRaises(rc.StyleError):
            rc.validate_spec(spec)

    def test_unknown_slide_type_is_refused(self):
        with self.assertRaises(rc.StyleError):
            rc.validate_spec({"slides": [{"type": "coperta"}]})

    def test_fallback_system_fonts_have_romanian_diacritics(self):
        from PIL import ImageFont
        found = [p for w in ("bold", "regular") for p in rc.SYSTEM_FONTS[w] if os.path.isfile(p)]
        if not found:
            self.skipTest("niciun font de rezervă pe acest calculator")
        for path in found:
            f = ImageFont.truetype(path, 40)
            # un glif lipsă e desenat ca dreptunghiul .notdef, același pentru orice caracter lipsă
            notdef = f.getmask("￿").getbbox()
            for ch in "șțăâîȘȚĂÂÎ":
                self.assertNotEqual(f.getmask(ch).getbbox(), notdef, f"{os.path.basename(path)}: {ch}")


class CarouselRenderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="test_carousel_")
        self.logo = os.path.join(self.tmp, "logo.png")
        Image.new("RGBA", (300, 300), (10, 200, 30, 255)).save(self.logo)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def render(self, style, name):
        out = os.path.join(self.tmp, name)
        files = rc.render_carousel(example_spec(), style, out)
        return out, files

    def test_background_and_logo_come_from_the_style(self):
        style = {"colors": {"primary": "#112233", "accent": "#FF8800", "background": "#5A2D82"}, "logo": self.logo}
        out, files = self.render(style, "brand_a")
        self.assertEqual(len(files), 6)
        cover = Image.open(files[0]).convert("RGB")
        self.assertEqual(cover.getpixel((5, 5)), (0x5A, 0x2D, 0x82))
        self.assertEqual(cover.getpixel((rc.M + 40, rc.H - rc.M - 92 + 40)), (10, 200, 30))
        for name in ("carousel.pdf", "preview.png"):
            self.assertTrue(os.path.isfile(os.path.join(out, name)))

    def test_another_brand_gives_another_look_and_no_logo_when_missing(self):
        style = {"colors": {"primary": "#F4EEE0", "accent": "#0A7A3B"}, "decor": "none"}
        _, files = self.render(style, "brand_b")
        cover = Image.open(files[0]).convert("RGB")
        self.assertEqual(cover.getpixel((5, 5)), (0xF4, 0xEE, 0xE0))
        # fără logo în profil, colțul logo-ului rămâne fundal
        self.assertEqual(cover.getpixel((rc.M + 40, rc.H - rc.M - 92 + 40)), (0xF4, 0xEE, 0xE0))

    def test_brand_fonts_are_used_when_given(self):
        font = os.path.join(self.tmp, "Brand-Heading.ttf")
        shutil.copy(rc.system_font("regular"), font)
        style = rc.load_style({"colors": {"primary": "#112233", "accent": "#FF8800"}, "fonts": {"heading": font}})
        self.assertEqual(style["fonts"]["heading"], font)
        self.assertEqual(style["fonts"]["body"], rc.system_font("regular"))

    def test_without_brand_fonts_or_system_font_the_style_is_refused(self):
        from unittest import mock
        with mock.patch.object(rc, "system_font", return_value=None):
            with self.assertRaises(rc.StyleError):
                rc.load_style({"colors": {"primary": "#112233", "accent": "#FF8800"}})


if __name__ == "__main__":
    unittest.main()

"""Montajul video primește stilul brandului din profil și nu are valori de brand proprii."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

from helpers import video_module

av = video_module()
HAS_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
HAS_LIBASS = HAS_FFMPEG and any(
    line.split()[1:2] == ["subtitles"]
    for line in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout.splitlines()
)

# Două branduri inventate, cu palete foarte diferite.
DARK_BRAND = {"colors": {"primary": "#112233", "accent": "#FF8800", "background": "#223344"}}
LIGHT_BRAND = {"colors": {"primary": "#F4EEE0", "accent": "#0A7A3B"}}


class StyleTests(unittest.TestCase):
    def test_missing_minimum_colors_are_refused_with_a_clear_message(self):
        with self.assertRaises(av.StyleError) as ctx:
            av.load_style({"colors": {"primary": "#112233"}})
        self.assertIn("colors.accent", str(ctx.exception))
        with self.assertRaises(av.StyleError):
            av.load_style({})

    def test_invalid_hex_is_refused(self):
        with self.assertRaises(av.StyleError):
            av.load_style({"colors": {"primary": "albastru", "accent": "#FF8800"}})

    def test_colors_come_from_the_style(self):
        style = av.load_style(DARK_BRAND)
        self.assertEqual(style["primary"], (0x11, 0x22, 0x33))
        self.assertEqual(style["accent"], (0xFF, 0x88, 0x00))
        self.assertEqual(style["background"], (0x22, 0x33, 0x44))

    def test_background_defaults_to_primary(self):
        style = av.load_style(LIGHT_BRAND)
        self.assertEqual(style["background"], style["primary"])

    def test_text_on_band_is_readable_on_light_and_dark_brands(self):
        self.assertEqual(av.load_style(DARK_BRAND)["band_text"], av.WHITE)
        self.assertEqual(av.load_style(LIGHT_BRAND)["band_text"], av.BLACK)

    def test_default_font_is_a_system_font_and_brand_font_is_used_when_given(self):
        self.assertEqual(av.load_style(DARK_BRAND)["heading_font"], av.system_font("bold"))
        tmp = tempfile.mkdtemp()
        try:
            font = os.path.join(tmp, "Brand-Heavy.ttf")
            shutil.copy(av.system_font("bold"), font)
            style = av.load_style(dict(DARK_BRAND, fonts={"heading": font}))
            self.assertEqual(style["heading_font"], font)
        finally:
            shutil.rmtree(tmp)

    def test_missing_logo_or_outro_file_is_refused(self):
        with self.assertRaises(av.StyleError):
            av.load_style(dict(DARK_BRAND, logo="/nu/exista/logo.png"))
        with self.assertRaises(av.StyleError):
            av.load_style(dict(DARK_BRAND, outro="/nu/exista/outro.mp4"))

    def test_no_logo_and_no_outro_by_default(self):
        style = av.load_style(DARK_BRAND)
        self.assertIsNone(style["logo"])
        self.assertIsNone(style["outro"])
        plan = av.resolve_plan({}, style)
        self.assertIsNone(av.outro_path(plan, style))


class CutStyleTests(unittest.TestCase):
    def test_default_is_natural_with_fewer_cuts(self):
        plan = av.resolve_plan({}, av.load_style(DARK_BRAND))
        self.assertEqual(plan["zoom"], "none")
        self.assertEqual(plan["min_pause"], av.CUT_PRESETS[("natural", "fewer")]["min_pause"])

    def test_dynamic_more_cuts_more_and_zooms(self):
        style = av.load_style(dict(DARK_BRAND, video={"cut_style": "dynamic", "cut_density": "more"}))
        plan = av.resolve_plan({}, style)
        self.assertEqual(plan["zoom"], "alternate")
        self.assertLess(plan["min_pause"], av.CUT_PRESETS[("natural", "fewer")]["min_pause"])

    def test_every_profile_combination_has_a_preset(self):
        for cut_style in ("natural", "dynamic"):
            for density in ("fewer", "more"):
                style = av.load_style(dict(DARK_BRAND, video={"cut_style": cut_style, "cut_density": density}))
                self.assertIn(av.resolve_plan({}, style)["zoom"], ("alternate", "none"))

    def test_unknown_cut_style_is_refused(self):
        with self.assertRaises(av.StyleError):
            av.load_style(dict(DARK_BRAND, video={"cut_style": "trendy"}))

    def test_plan_overrides_the_preset(self):
        plan = av.resolve_plan({"zoom": "alternate", "min_pause": 1.0}, av.load_style(DARK_BRAND))
        self.assertEqual(plan["zoom"], "alternate")
        self.assertEqual(plan["min_pause"], 1.0)

    def test_pauses_are_cut(self):
        plan = av.resolve_plan({}, av.load_style(DARK_BRAND))
        seg = av.kept_segments(10.0, plan, [(3.0, 5.0)])
        self.assertEqual(len(seg), 2)
        self.assertAlmostEqual(seg[0][1], 3.0 + plan["margin"], places=3)


class FfmpegCheckTests(unittest.TestCase):
    """Montajul se oprește cu un mesaj clar când ffmpeg lipsește sau nu are libass."""

    def run_check(self, which, filters_output):
        from unittest import mock
        done = subprocess.CompletedProcess([], 0, stdout=filters_output, stderr="")
        with mock.patch.object(av.shutil, "which", side_effect=which), \
                mock.patch.object(av.subprocess, "run", return_value=done):
            av.check_ffmpeg()

    def test_missing_ffmpeg_is_named(self):
        with self.assertRaises(SystemExit) as e:
            self.run_check(lambda p: None, "")
        self.assertIn("ffmpeg", str(e.exception))

    def test_ffmpeg_without_libass_is_refused_with_a_clear_message(self):
        with self.assertRaises(SystemExit) as e:
            self.run_check(lambda p: "/bin/" + p, " ... scale             V->V       Scale the input video size\n")
        self.assertIn("libass", str(e.exception))

    def test_ffmpeg_with_libass_passes(self):
        self.run_check(lambda p: "/bin/" + p, " ... subtitles         V->V       Render text subtitles\n")


class AssTests(unittest.TestCase):
    def test_ass_uses_brand_colors_and_font(self):
        style = av.load_style(DARK_BRAND)
        plan = av.resolve_plan({"hook": {"text": "Știi unde e firma ta?"}, "keywords": ["firma"],
                                "cta": {"text": "Scrie-ne"}}, style)
        ass, _ = av.build_ass(plan, [(0.0, 10.0)], 10.0, style)
        self.assertIn(av.ass_color((0x11, 0x22, 0x33)), ass)  # banda: primary
        self.assertIn(av.ass_color((0xFF, 0x88, 0x00)), ass)  # cuvântul cheie și CTA: accent
        self.assertIn(f"Style: Hook,{av.font_family(av.system_font('bold'))},", ass)

    def test_ass_changes_with_another_brand(self):
        a, _ = av.build_ass(av.resolve_plan({}, av.load_style(DARK_BRAND)), [(0.0, 5.0)], 5.0,
                            av.load_style(DARK_BRAND))
        b, _ = av.build_ass(av.resolve_plan({}, av.load_style(LIGHT_BRAND)), [(0.0, 5.0)], 5.0,
                            av.load_style(LIGHT_BRAND))
        self.assertNotEqual(a, b)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


def pixel_at(video, t, xy):
    frame = video + f".{t}.png"
    ffmpeg("-ss", str(t), "-i", video, "-frames:v", "1", frame)
    return Image.open(frame).convert("RGB").getpixel(xy)


@unittest.skipUnless(HAS_LIBASS, "ffmpeg cu libass lipsește")
class AssembleEndToEndTests(unittest.TestCase):
    """Montaj real pe un clip sintetic: vorbire, pauză, vorbire."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="test_video_")
        cls.raw = os.path.join(cls.tmp, "raw.mp4")
        ffmpeg("-f", "lavfi", "-i", "testsrc=size=1280x720:rate=30:duration=6",
               "-f", "lavfi", "-i", "aevalsrc='if(between(t,2,3.5),0,0.5*sin(440*2*PI*t))':s=48000:d=6",
               "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", cls.raw)
        cls.logo = os.path.join(cls.tmp, "logo.png")
        Image.new("RGBA", (200, 200), (10, 200, 30, 255)).save(cls.logo)
        cls.outro = os.path.join(cls.tmp, "outro.mp4")
        ffmpeg("-f", "lavfi", "-i", "color=c=0xC81E1E:size=1080x1920:rate=30:duration=1.5",
               "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "1.5",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", cls.outro)
        cls.plan = os.path.join(cls.tmp, "plan.json")
        with open(cls.plan, "w", encoding="utf-8") as fh:
            json.dump({"hook": {"text": "Întrebare de test?", "duration": 1.5}, "cta": {"text": "Pasul următor"}}, fh)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def assemble(self, style, name):
        style_path = os.path.join(self.tmp, name + "_style.json")
        with open(style_path, "w", encoding="utf-8") as fh:
            json.dump(style, fh)
        out = os.path.join(self.tmp, name + ".mp4")
        r = subprocess.run([sys.executable, av.__file__, "--input", self.raw, "--plan", self.plan,
                            "--style", style_path, "--output", out], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        with open(os.path.splitext(out)[0] + "_report.json", encoding="utf-8") as fh:
            return out, json.load(fh)

    def test_brand_logo_and_outro_from_the_profile_are_used(self):
        style = dict(DARK_BRAND, logo=self.logo, outro=self.outro)
        out, report = self.assemble(style, "with_brand_files")
        self.assertTrue(report["logo"])
        self.assertTrue(report["outro"])
        self.assertGreaterEqual(report["cuts"], 1)  # pauza din mijloc a fost tăiată
        # logo-ul mic, sus în dreapta, pe tot clipul
        r, g, b = pixel_at(out, 0.5, (1080 - 48 - 48, 110 + 48))
        self.assertGreater(g, 150)
        self.assertLess(r, 80)
        # outro-ul brandului la final
        r, g, b = pixel_at(out, report["final_duration"] - 0.3, (540, 960))
        self.assertGreater(r, 170)
        self.assertLess(g, 70)
        self.assertAlmostEqual(report["final_duration"], report["duration_after_cuts"] + 1.5, delta=0.3)

    def test_without_logo_and_outro_in_the_profile_none_is_added(self):
        out, report = self.assemble(DARK_BRAND, "without_brand_files")
        self.assertFalse(report["logo"])
        self.assertFalse(report["outro"])
        self.assertAlmostEqual(report["final_duration"], report["duration_after_cuts"], delta=0.3)

    def test_incomplete_style_stops_with_a_message(self):
        style_path = os.path.join(self.tmp, "bad_style.json")
        with open(style_path, "w", encoding="utf-8") as fh:
            json.dump({"colors": {}}, fh)
        r = subprocess.run([sys.executable, av.__file__, "--input", self.raw, "--plan", self.plan,
                            "--style", style_path, "--output", os.path.join(self.tmp, "x.mp4")],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Lipsesc culorile brandului", r.stderr)


if __name__ == "__main__":
    unittest.main()

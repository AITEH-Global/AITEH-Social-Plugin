#!/usr/bin/env python3
"""Montaj automat pentru clipuri verticale (TikTok, Reels, LinkedIn).

Folosire:
    python3 assemble_video.py --input brut.mp4 --plan plan.json --style style.json --output final.mp4

Două fișiere JSON separate:
- `style.json`: stilul brandului, construit din profilul brandului (unealta MCP
  `get_brand_profile`): culori, fonturi, logo, outro, stilul tăieturilor. Scriptul nu are
  nicio valoare de brand proprie; fără culorile minime se oprește cu o eroare clară.
- `plan.json`: montajul acestui clip (hook, tăieturi manuale, subtitrări, inserturi, CTA).
  Toate timpurile din plan sunt în secunde, pe timeline-ul clipului BRUT (înainte de tăieri).

Câmpurile sunt descrise în SKILL.md.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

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
W, H, FPS = 1080, 1920, 30

# Valorile implicite ale agentului (nu ale unui brand): cum se montează când planul nu spune altceva.
PLAN_DEFAULTS = {
    "cut_pauses": True,
    "silence_db": -35,
    "manual_cuts": [],
    "zoom_factor": 1.08,
    "hook": None,
    "subtitles_srt": None,
    "subtitles_text": None,
    "keywords": [],
    "words_per_screen": 4,
    "inserts": [],
    "cta": None,
    "logo": True,
    "intro": None,
    "outro": True,
    "loudness_normalization": True,
    "quality": "fast",
}

# Stilul tăieturilor din profil (grupa `video`): `cutStyle` × `cutDensity`.
# natural = fără zoom între tăieturi; dynamic = zoom alternativ, ca să ascundă săritura.
# fewer = se taie doar pauzele lungi, cu marjă mai mare; more = și pauzele scurte.
CUT_PRESETS = {
    ("natural", "fewer"): {"min_pause": 0.6, "margin": 0.15, "zoom": "none"},
    ("natural", "more"): {"min_pause": 0.4, "margin": 0.12, "zoom": "none"},
    ("dynamic", "fewer"): {"min_pause": 0.5, "margin": 0.12, "zoom": "alternate"},
    ("dynamic", "more"): {"min_pause": 0.3, "margin": 0.08, "zoom": "alternate"},
}
DEFAULT_CUT_STYLE, DEFAULT_CUT_DENSITY = "natural", "fewer"

HEX = re.compile(r"^#?([0-9a-fA-F]{6})$")
WHITE, BLACK = (255, 255, 255), (0, 0, 0)


class StyleError(ValueError):
    """Stilul brandului e incomplet sau greșit; mesajul e pentru persoană."""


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


def readable_on(background, preferred=None):
    """Culoarea de text lizibilă pe un fundal: cea preferată dacă are contrast destul, altfel alb sau negru."""
    if preferred is not None and contrast(preferred, background) >= 4.5:
        return preferred
    return WHITE if contrast(WHITE, background) >= contrast(BLACK, background) else BLACK


def ass_color(rgb):
    r, g, b = rgb
    return f"&H00{b:02X}{g:02X}{r:02X}"


def ffmpeg_color(rgb):
    return "0x{:02X}{:02X}{:02X}".format(*rgb)


# ---------- stilul brandului ----------

def load_style(raw):
    """Validează stilul brandului și calculează culorile derivate (text lizibil pe fiecare fundal)."""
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

    fonts = raw.get("fonts") or {}
    heading_font = fonts.get("heading") or system_font("bold")
    if not heading_font:
        raise StyleError(NO_SYSTEM_FONT)
    if not os.path.isfile(heading_font):
        raise StyleError(f"Fontul „{heading_font}” nu există.")

    video = raw.get("video") or {}
    cut_style = video.get("cut_style") or DEFAULT_CUT_STYLE
    cut_density = video.get("cut_density") or DEFAULT_CUT_DENSITY
    if (cut_style, cut_density) not in CUT_PRESETS:
        raise StyleError("video.cut_style trebuie să fie natural sau dynamic, iar video.cut_density fewer sau more.")

    for key in ("logo", "outro"):
        path = raw.get(key)
        if path and not os.path.isfile(path):
            raise StyleError(f"Fișierul pentru {key} („{path}”) nu există.")

    band_text = readable_on(primary, WHITE)
    keyword = accent if contrast(accent, primary) >= 2.0 else readable_on(primary)
    return {
        "primary": primary,
        "accent": accent,
        "background": background,
        "text": text,
        "band_text": band_text,
        "keyword": keyword,
        "cta_text": readable_on(accent, WHITE),
        "heading_font": heading_font,
        "font_family": font_family(heading_font),
        "logo": raw.get("logo") or None,
        "outro": raw.get("outro") or None,
        "cut_style": cut_style,
        "cut_density": cut_density,
    }


def font_family(path):
    """Numele familiei fontului, cum îl caută libass."""
    try:
        from PIL import ImageFont
        return ImageFont.truetype(path, 20).getname()[0]
    except Exception:  # fără Pillow: numele fișierului, fără greutate
        return os.path.splitext(os.path.basename(path))[0].split("-")[0]


def resolve_plan(raw_plan, style):
    """Planul final: implicitele agentului, peste ele stilul tăieturilor din profil, peste ele planul clipului."""
    plan = dict(PLAN_DEFAULTS)
    plan.update(CUT_PRESETS[(style["cut_style"], style["cut_density"])])
    plan.update(raw_plan or {})
    if plan["zoom"] not in ("alternate", "none"):
        raise StyleError("zoom trebuie să fie alternate sau none.")
    return plan


# ---------- ffmpeg ----------

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"Comanda a eșuat: {' '.join(cmd[:6])} ...")
    return r


def check_ffmpeg():
    """Oprește montajul cu un mesaj clar dacă ffmpeg lipsește sau nu are filtrul de subtitrări (libass)."""
    missing = [p for p in ("ffmpeg", "ffprobe") if not shutil.which(p)]
    if missing:
        raise SystemExit(f"Lipsește {', '.join(missing)} pe acest calculator: montajul are nevoie de ffmpeg cu libass.")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True)
    if not any(line.split()[1:2] == ["subtitles"] for line in r.stdout.splitlines()):
        raise SystemExit("ffmpeg de pe acest calculator nu are filtrul de subtitrări (e construit fără libass): "
                         "montajul are nevoie de o versiune de ffmpeg cu libass.")


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
             "-of", "json", path])
    j = json.loads(r.stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = any(s["codec_type"] == "audio" for s in j["streams"])
    return float(j["format"]["duration"]), (v or {}).get("width"), (v or {}).get("height"), a


def silences(path, threshold_db, min_pause):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af",
                        f"silencedetect=noise={threshold_db}dB:d={min_pause}", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(st, en + [None] * (len(st) - len(en))))


def kept_segments(duration, plan, pauses):
    """Intervalele păstrate din clipul brut, după pauze și tăieturile manuale."""
    kept = [(0.0, duration)]
    if plan["cut_pauses"] and pauses is not None:
        kept, cursor = [], 0.0
        for s, e in pauses:
            e = duration if e is None else e
            a, b = cursor, min(duration, s + plan["margin"])
            if b - a > 0.05:
                kept.append((a, b))
            cursor = max(0.0, e - plan["margin"])
        if duration - cursor > 0.05:
            kept.append((cursor, duration))
    for (cs, ce) in plan["manual_cuts"]:
        new = []
        for a, b in kept:
            if ce <= a or cs >= b:
                new.append((a, b))
                continue
            if cs > a:
                new.append((a, cs))
            if ce < b:
                new.append((ce, b))
        kept = new
    kept = [(round(a, 3), round(b, 3)) for a, b in kept if b - a >= 0.25]
    if not kept:
        raise SystemExit("După tăieri nu a rămas nimic. Verifică pragul de liniște sau tăieturile manuale.")
    return kept


def time_map(seg):
    """Transformă un timp de pe clipul brut în timp pe clipul tăiat."""
    def f(t, direction="before"):
        acc = 0.0
        for a, b in seg:
            if t < a:
                return acc
            if a <= t <= b:
                return acc + (t - a)
            acc += b - a
        return acc
    return f


def frame_filter(z, landscape):
    zw, zh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
    if landscape:
        return (f"split=2[bg][fg];[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                f"boxblur=30:5,eq=brightness=-0.08[bgb];[fg]scale={int(W * z) // 2 * 2}:-2[fgs];"
                f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2,crop={W}:{H},fps={FPS},setsar=1")
    return f"scale={zw}:{zh}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"


# ---------- text (ASS) ----------

def ass_time(t):
    t = max(0.0, t)
    h, m = int(t // 3600), int(t % 3600 // 60)
    s = t - h * 3600 - m * 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ass_text(txt, keywords, style):
    txt = txt.replace("{", "(").replace("}", ")").replace("\n", "\\N")
    on, off = ass_color(style["keyword"]), ass_color(style["band_text"])
    for k in keywords:
        txt = re.sub(rf"(?i)\b({re.escape(k)})\b",
                     lambda m: "{\\c" + on + "&}" + m.group(1) + "{\\c" + off + "&}", txt)
    return txt


def chunks(text, n):
    words = text.split()
    return [" ".join(words[i:i + n]) for i in range(0, len(words), n)]


def read_srt(path):
    with open(path, encoding="utf-8") as fh:
        blocks = re.split(r"\n\s*\n", fh.read().strip())
    out = []
    for b in blocks:
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", b)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        s = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        e = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        out.append((s, e, " ".join(line.strip() for line in b[m.end():].strip().splitlines())))
    return out


def build_ass(plan, seg, total, style):
    """Textul de pe ecran (hook, subtitrări, CTA) în culorile și fontul brandului."""
    f = time_map(seg)
    font = style["font_family"]
    band, txt = ass_color(style["primary"]), ass_color(style["band_text"])
    cta_box, cta_txt = ass_color(style["accent"]), ass_color(style["cta_text"])
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
        "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Hook,{font},84,{txt},{txt},{band},{band},-1,0,0,0,100,100,0,0,3,22,0,8,90,90,300,1",
        f"Style: Sub,{font},72,{txt},{txt},{band},{band},-1,0,0,0,100,100,0,0,3,16,0,2,110,110,560,1",
        f"Style: CTA,{font},74,{cta_txt},{cta_txt},{cta_box},{cta_box},-1,0,0,0,100,100,0,0,3,22,0,5,90,90,0,1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    keywords = plan["keywords"]
    if plan["hook"]:
        d = float(plan["hook"].get("duration", 2.5))
        lines.append(f"Dialogue: 2,{ass_time(0)},{ass_time(d)},Hook,,0,0,0,,"
                     "{\\fad(0,200)\\t(0,180,\\fscx106\\fscy106)\\t(180,360,\\fscx100\\fscy100)}"
                     + ass_text(plan["hook"]["text"], keywords, style))
    cues = []
    if plan["subtitles_srt"]:
        for s, e, t in read_srt(plan["subtitles_srt"]):
            ns, ne = f(s, "after"), f(e)
            if ne - ns < 0.15:
                continue
            parts = chunks(t, plan["words_per_screen"])
            step = (ne - ns) / len(parts)
            for i, p in enumerate(parts):
                cues.append((ns + i * step, ns + (i + 1) * step, p))
    elif plan["subtitles_text"]:
        with open(plan["subtitles_text"], encoding="utf-8") as fh:
            parts = chunks(" ".join(fh.read().split()), plan["words_per_screen"])
        start = float(plan["hook"].get("duration", 0)) if plan["hook"] else 0.0
        end = total - (float(plan["cta"].get("duration", 0)) if plan["cta"] else 0.0)
        length = sum(len(p) for p in parts) or 1
        t = start
        for p in parts:
            d = (end - start) * len(p) / length
            cues.append((t, t + d, p))
            t += d
    for s, e, t in cues:
        lines.append(f"Dialogue: 1,{ass_time(s)},{ass_time(e)},Sub,,0,0,0,,{ass_text(t, keywords, style)}")
    if plan["cta"]:
        d = float(plan["cta"].get("duration", 3))
        lines.append(f"Dialogue: 3,{ass_time(total - d)},{ass_time(total)},CTA,,0,0,0,,"
                     "{\\fad(200,0)}" + ass_text(plan["cta"]["text"], [], style))
    return "\n".join(lines) + "\n", len(cues)


def normalize_clip(src, dest, enc):
    d, w, h, a = probe(src)
    landscape = (w or W) / (h or H) > 0.75
    vf = frame_filter(1.0, landscape)
    inp = ["-i", src] if a else ["-i", src, "-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo"]
    run(["ffmpeg", "-y", *inp, "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "0:a" if a else "1:a",
         "-ar", "48000", "-ac", "2", *enc, dest])


def outro_path(plan, style):
    """`outro: true` folosește outro-ul din profil (dacă există); un text e calea altui clip; false îl scoate."""
    if isinstance(plan["outro"], str):
        return plan["outro"]
    return style["outro"] if plan["outro"] else None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--style", required=True, help="Stilul brandului, construit din profilul brandului")
    ap.add_argument("--output", required=True)
    args = ap.parse_args(argv)
    try:
        with open(args.style, encoding="utf-8") as fh:
            style = load_style(json.load(fh))
        with open(args.plan, encoding="utf-8") as fh:
            plan = resolve_plan(json.load(fh), style)
    except StyleError as e:
        raise SystemExit(str(e))
    enc = ["-c:v", "libx264", "-preset", "veryfast" if plan["quality"] == "fast" else "slow", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k"]

    check_ffmpeg()
    duration, w, h, has_audio = probe(args.input)
    landscape = (w or W) / (h or H) > 0.75
    pauses = silences(args.input, plan["silence_db"], plan["min_pause"]) if has_audio else None
    seg = kept_segments(duration, plan, pauses)
    tmp = tempfile.mkdtemp(prefix="montaj_")

    # 1. Tăieturi + cadru vertical + zoom (după stilul tăieturilor)
    parts, n = [], len(seg)
    for i, (a, b) in enumerate(seg):
        z = plan["zoom_factor"] if (plan["zoom"] == "alternate" and i % 2 == 1) else 1.0
        parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,{frame_filter(z, landscape)}[v{i}]")
        if has_audio:
            parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000[a{i}]")
    if has_audio:
        parts.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    else:
        parts.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vc]")
    cut = os.path.join(tmp, "cut.mp4")
    run(["ffmpeg", "-y", "-i", args.input, "-filter_complex", ";".join(parts), "-map", "[vc]",
         *(["-map", "[ac]"] if has_audio else []), *enc, cut])
    total, _, _, _ = probe(cut)
    f = time_map(seg)

    # 2. Suprapuneri: inserturi, logo, text (hook, subtitrări, CTA), sunet.
    # Fontul se copiază într-un folder temporar fără spații, ca filtrul `subtitles` să-l citească sigur.
    fontdir = os.path.join(tmp, "fonts")
    os.makedirs(fontdir)
    shutil.copy(style["heading_font"], fontdir)
    ass_path = os.path.join(tmp, "text.ass")
    ass, n_sub = build_ass(plan, seg, total, style)
    with open(ass_path, "w", encoding="utf-8") as fh:
        fh.write(ass)
    inputs, filt, last, idx = ["-i", cut], [], "0:v", 1
    for k, ins in enumerate(plan["inserts"]):
        a, b = f(float(ins["start"]), "after"), f(float(ins["end"]))
        inputs += ["-loop", "1", "-t", str(total), "-i", ins["image"]]
        if ins.get("mode", "top_half") == "full_screen":
            filt.append(f"[{idx}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,"
                        f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={ffmpeg_color(style['background'])},format=rgba[i{k}]")
            pos = "0:0"
        else:
            filt.append(f"[{idx}:v]scale=980:860:force_original_aspect_ratio=decrease,format=rgba,"
                        f"pad=iw+16:ih+16:8:8:color={ffmpeg_color(style['primary'])}[i{k}]")
            pos = "(W-w)/2:250"
        filt.append(f"[{last}][i{k}]overlay={pos}:enable='between(t,{a:.3f},{b:.3f})'[o{k}]")
        last, idx = f"o{k}", idx + 1
    if plan["logo"] and style["logo"]:
        inputs += ["-i", style["logo"]]
        filt.append(f"[{idx}:v]scale=96:-1,format=rgba,colorchannelmixer=aa=0.9[lg]")
        filt.append(f"[{last}][lg]overlay=W-w-48:110[ol]")
        last, idx = "ol", idx + 1
    filt.append(f"[{last}]subtitles={ass_path}:fontsdir={fontdir}[vf]")
    af = ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11"] if (plan["loudness_normalization"] and has_audio) else []
    body = os.path.join(tmp, "body.mp4")
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[vf]",
         *(["-map", "0:a"] if has_audio else []), *af, "-shortest", *enc, body])

    # 3. Intro / outro
    pieces = []
    if plan["intro"]:
        p = os.path.join(tmp, "intro.mp4")
        normalize_clip(plan["intro"], p, enc)
        pieces.append(p)
    if not has_audio:
        p = os.path.join(tmp, "body_a.mp4")
        run(["ffmpeg", "-y", "-i", body, "-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=48000:cl=stereo",
             "-map", "0:v", "-map", "1:a", "-shortest", *enc, p])
        body = p
    pieces.append(body)
    outro = outro_path(plan, style)
    if outro and os.path.exists(outro):
        p = os.path.join(tmp, "outro.mp4")
        normalize_clip(outro, p, enc)
        pieces.append(p)
    if len(pieces) == 1:
        shutil.copy(pieces[0], args.output)
    else:
        ins = sum((["-i", p] for p in pieces), [])
        nb = len(pieces)
        fc = "".join(f"[{i}:v][{i}:a]" for i in range(nb)) + f"concat=n={nb}:v=1:a=1[v][a]"
        run(["ffmpeg", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", *enc,
             "-movflags", "+faststart", args.output])

    final, _, _, _ = probe(args.output)
    cover = os.path.splitext(args.output)[0] + "_cover.jpg"
    run(["ffmpeg", "-y", "-ss", "0.6", "-i", args.output, "-frames:v", "1", "-q:v", "3", cover])
    report = {
        "raw_duration": round(duration, 2), "duration_after_cuts": round(total, 2), "final_duration": round(final, 2),
        "kept_segments": len(seg), "cuts": max(0, len(seg) - 1), "seconds_cut": round(duration - total, 2),
        "subtitles": n_sub, "cover": cover, "cut_style": style["cut_style"], "cut_density": style["cut_density"],
        "outro": bool(outro), "logo": bool(plan["logo"] and style["logo"]), "segments": seg,
    }
    with open(os.path.splitext(args.output)[0] + "_report.json", "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    print(json.dumps({k: v for k, v in report.items() if k != "segments"}, ensure_ascii=False))
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()

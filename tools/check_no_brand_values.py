#!/usr/bin/env python3
"""Verifică faptul că pluginul nu conține valori de brand scrise de mână.

Pluginul e același pentru toți clienții: culorile, fonturile, logo-ul, outro-ul și tonul vin din
profilul brandului (unealta MCP `get_brand_profile`). Scriptul caută în folderul pluginului:

- coduri de culoare în cod (`#RRGGBB`, `0xRRGGBB`, culori ASS `&H00BBGGRR`, tupluri RGB colorate);
  în Markdown e permis
  doar substituentul `#RRGGBB`;
- nume și date ale unui client anume (produse, domenii, conturi, fonturi de brand);
- „AITEH” altfel decât în numele produsului, „AITEH Social”;
- orice referire la Metricool (publicarea și analiza merg prin aplicația AITEH Social).

Folosire:
    python3 tools/check_no_brand_values.py [folder_plugin]
Iese cu 1 și listează problemele dacă găsește ceva.
"""
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DEFAULT_PLUGIN_DIR = os.path.join(ROOT, "plugins", "aiteh-social")

TEXT_EXTENSIONS = {".py", ".md", ".json", ".txt", ".sh", ".js", ".ts", ".yml", ".yaml"}
CODE_EXTENSIONS = {".py", ".sh", ".js", ".ts"}
# Licența fontului implicit e text terț, nu cod sau instrucțiuni.
SKIPPED_FILES = {"OFL.txt"}

CODE_COLOR = re.compile(r"(?<![\w&])#[0-9a-fA-F]{6}\b|\b0x[0-9a-fA-F]{6}\b|&H[0-9a-fA-F]{8}")
# Culori RGB scrise ca tuplu în cod, de exemplu (82, 69, 138); griurile neutre (r = g = b) sunt permise,
# iar argumentele unei funcții, ca range(0, 6, 2), nu sunt culori.
RGB_TUPLE = re.compile(r"(?<!\w)\((\d{1,3}),\s*(\d{1,3}),\s*(\d{1,3})\)")
DOC_COLOR = re.compile(r"(?<![\w&])#(?!RRGGBB\b)[0-9a-fA-F]{6}\b")

FORBIDDEN_TERMS = [
    "BizAITEH", "Biz AITEH", "NexFlow", "UP&GO", "Business Conștient", "Business Constient",
    "Conscious Business", "Time Efficiency Harmony", "Avenir", "aitehglobal", "aiteh.ro", "aiteh.eu",
    "Metricool", "getBrandSettings", "blogId", "8548026", "Tribul", "logo-a", "Fă-o singur",
]
# Numele produsului poate apărea ca „AITEH Social”, „aiteh-social” sau „AITEH_SOCIAL”.
AITEH_OUTSIDE_PRODUCT_NAME = re.compile(r"AITEH(?![ _-]Social)", re.IGNORECASE)
# Metadatele pluginului, adresa conectorului și README-ul listării din directorul Anthropic (linkuri,
# contact) sunt ale furnizorului (AITEH), nu ale unui brand client: aici se verifică doar culorile.
VENDOR_FILES = {os.path.join(".claude-plugin", "plugin.json"), ".mcp.json", "README.md"}


def iter_text_files(base):
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if not d.startswith(".git") and d != "__pycache__"]
        for name in filenames:
            ext = os.path.splitext(name)[1].lower()
            if ext in TEXT_EXTENSIONS and name not in SKIPPED_FILES:
                yield os.path.join(dirpath, name), ext


def find_problems(base=DEFAULT_PLUGIN_DIR):
    problems = []
    for path, ext in iter_text_files(base):
        rel = os.path.relpath(path, base)
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        color = CODE_COLOR if ext in CODE_EXTENSIONS else DOC_COLOR
        for no, line in enumerate(lines, 1):
            for m in color.finditer(line):
                problems.append(f"{rel}:{no}: cod de culoare scris de mână: {m.group(0)}")
            if ext in CODE_EXTENSIONS:
                for m in RGB_TUPLE.finditer(line):
                    rgb = [int(x) for x in m.groups()]
                    if max(rgb) <= 255 and len(set(rgb)) > 1:
                        problems.append(f"{rel}:{no}: culoare RGB scrisă de mână: {m.group(0)}")
            if rel in VENDOR_FILES:
                continue
            low = line.lower()
            for term in FORBIDDEN_TERMS:
                if term.lower() in low:
                    problems.append(f"{rel}:{no}: valoare a unui brand anume: {term}")
            for _ in AITEH_OUTSIDE_PRODUCT_NAME.finditer(line):
                problems.append(f"{rel}:{no}: „AITEH” în afara numelui produsului: {line.strip()[:80]}")
    return problems


def main(argv):
    base = argv[1] if len(argv) > 1 else DEFAULT_PLUGIN_DIR
    problems = find_problems(base)
    if problems:
        print("Valori de brand găsite în plugin:")
        print("\n".join(problems))
        return 1
    print("Nicio valoare de brand în plugin.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

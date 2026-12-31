"""Funcții comune testelor: încărcarea scripturilor din plugin după cale."""
import importlib.util
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PLUGIN = os.path.join(ROOT, "plugins", "aiteh-social")
SKILLS = os.path.join(PLUGIN, "skills")


def load_module(name, *parts):
    path = os.path.join(*parts)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def video_module():
    return load_module("assemble_video", SKILLS, "social-media-video", "scripts", "assemble_video.py")


def carousel_module():
    return load_module("render_carousel", SKILLS, "social-media-carusel", "scripts", "render_carousel.py")

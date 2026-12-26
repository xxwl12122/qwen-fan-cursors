"""Generate all 18 Qwen Fan Cursors across 2 themes x 3 sizes = 108 HiDPI .cur/.ani files.
Themes: Indigo Fan ("indigo") & Porcelain Moon ("porcelain").
"""

import argparse
import base64
import math
import os
import shutil
import subprocess
import sys
import time
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cursor_io import encode_cur_bytes, write_ani, write_cur

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "build", "assets")


def _find_browser() -> str:
    env_p = os.environ.get("CHROME_PATH")
    if env_p and os.path.isfile(env_p):
        return env_p
    for p in [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]:
        if os.path.isfile(p):
            return p
    raise FileNotFoundError("No Chrome/Edge browser found. Set CHROME_PATH env var.")


CHROME_PATH = _find_browser()
CELL = 256
SIZES_CUR = [32, 48, 64, 96, 128]
SIZES_ANI = [32, 48, 64, 96]

PRESETS = {
    "standard": ("indigo", 0.78, "cursors"),
    "mini": ("indigo", 0.68, "cursors_mini"),
    "large": ("indigo", 0.95, "cursors_large"),
    "porcelain": ("porcelain", 0.78, "cursors_porcelain"),
    "porcelain_mini": ("porcelain", 0.68, "cursors_porcelain_mini"),
    "porcelain_large": ("porcelain", 0.95, "cursors_porcelain_large"),
}


def img_uri(fn: str) -> str:
    with open(os.path.join(ASSETS_DIR, fn), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


ASSETS = {
    "fan": img_uri("prop_fan.png"),
    "emblem": img_uri("prop_emblem.png"),
    "tassel": img_uri("prop_tassel.png"),
    "busy_happy": img_uri("busy_happy_idle.png"),
    "busy_wink": img_uri("busy_wink_idle.png"),
}

INDIGO_DEFS = """
  <defs>
    <linearGradient id="bodyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#4A449C"/>
      <stop offset="50%" stop-color="#292466"/>
      <stop offset="100%" stop-color="#17143D"/>
    </linearGradient>
    <linearGradient id="bodyLight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#6862BE"/>
      <stop offset="100%" stop-color="#2E2872"/>
    </linearGradient>
    <linearGradient id="gold" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFF4D2"/>
      <stop offset="40%" stop-color="#ECC672"/>
      <stop offset="78%" stop-color="#BE8E3C"/>
      <stop offset="100%" stop-color="#7F571C"/>
    </linearGradient>
    <linearGradient id="accent" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#CFD6FF"/>
      <stop offset="48%" stop-color="#6B66EC"/>
      <stop offset="100%" stop-color="#3C329E"/>
    </linearGradient>
    <linearGradient id="fanLeaf" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#F2F4FF"/>
      <stop offset="55%" stop-color="#8C92EC"/>
      <stop offset="100%" stop-color="#342E86"/>
    </linearGradient>
    <radialGradient id="gemGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#EEF2FF" stop-opacity="0.95"/>
      <stop offset="48%" stop-color="#7B74F2" stop-opacity="0.56"/>
      <stop offset="100%" stop-color="#3830A8" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="crimson" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FF869E"/>
      <stop offset="50%" stop-color="#E0325A"/>
      <stop offset="100%" stop-color="#8E1A36"/>
    </linearGradient>
    <linearGradient id="gloveGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="70%" stop-color="#F4F5FF"/>
      <stop offset="100%" stop-color="#D4D8F0"/>
    </linearGradient>
    <filter id="drop" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="3" stdDeviation="3.5" flood-color="#100C2C" flood-opacity="0.42"/>
    </filter>
    <clipPath id="clipPerson"><circle cx="184" cy="182" r="46"/></clipPath>
  </defs>
"""

PORCELAIN_DEFS = INDIGO_DEFS
for _o, _n in [
    ('stop-color="#4A449C"', 'stop-color="#FFFFFF"'),
    ('stop-color="#292466"', 'stop-color="#E3E6FA"'),
    ('stop-color="#17143D"', 'stop-color="#BAC2EC"'),
    ('stop-color="#6862BE"', 'stop-color="#F7F8FF"'),
    ('stop-color="#2E2872"', 'stop-color="#CFD6F6"'),
    ('stop-color="#FFF4D2"', 'stop-color="#EEF2FF"'),
    ('stop-color="#ECC672"', 'stop-color="#7078D8"'),
    ('stop-color="#BE8E3C"', 'stop-color="#3E44A2"'),
    ('stop-color="#7F571C"', 'stop-color="#24266A"'),
    ('flood-color="#100C2C"', 'flood-color="#1D1A4E"'),
]:
    PORCELAIN_DEFS = PORCELAIN_DEFS.replace(_o, _n)


def apply_porcelain(inner: str) -> str:
    for o, n in [
        ("#1A1642", "#1C184C"),
        ("#5852B4", "#F4F6FF"),
        ("#221D58", "#BFC6EA"),
        ("#141038", "#D8DDF5"),
        ("rgba(28,24,72,0.82)", "rgba(240,243,255,0.92)"),
    ]:
        inner = inner.replace(o, n)
    return inner


def scale_about(inner: str, hx64: int, hy64: int, scale: float) -> str:
    hx, hy = hx64 * 4.0, hy64 * 4.0
    return f'<g transform="translate({hx:.2f},{hy:.2f}) scale({scale:.4f}) translate({-hx:.2f},{-hy:.2f})">{inner}</g>'


def swirl_gem(cx: float, cy: float, r: float, rot: float = 0.0, sw: float = 2.6, glow: bool = True) -> str:
    """Qwen signature porcelain-indigo triple-swirl medallion."""
    pg = f'<circle cx="0" cy="0" r="{r*1.32:.2f}" fill="url(#gemGlow)"/>' if glow else ""
    blades = []
    for a in (0, 120, 240):
        blades.append(f'<path d="M 0,{-r*0.18:.2f} Q {r*0.42:.2f},{-r*0.52:.2f} {r*0.56:.2f},{-r*0.04:.2f} Q {r*0.26:.2f},{r*0.06:.2f} 0,{-r*0.18:.2f} Z" fill="#FFFFFF" transform="rotate({a})"/>')
    return f'''<g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.2f})">
      {pg}
      <circle cx="0" cy="0" r="{r:.2f}" fill="url(#gold)" stroke="#1A1642" stroke-width="{sw:.2f}"/>
      <circle cx="0" cy="0" r="{r*0.76:.2f}" fill="url(#accent)" stroke="#1A1642" stroke-width="{max(1.4, sw*0.72):.2f}"/>
      {''.join(blades)}
      <circle cx="0" cy="0" r="{r*0.16:.2f}" fill="#FFF4D2"/>
    </g>'''


def sparkle_svg(cx: float, cy: float, r: float, fill: str = "#FFF2C8", stroke: str = "#1A1642", sw: float = 2.2) -> str:
    d = f"M {cx:.2f},{cy-r:.2f} Q {cx:.2f},{cy:.2f} {cx+r:.2f},{cy:.2f} Q {cx:.2f},{cy:.2f} {cx:.2f},{cy+r:.2f} Q {cx:.2f},{cy:.2f} {cx-r:.2f},{cy:.2f} Q {cx:.2f},{cy:.2f} {cx:.2f},{cy-r:.2f} Z"
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'


def fan_crest(cx: float, cy: float, scale: float = 1.0, rot: float = 0.0) -> str:
    """Pleated Chinese folding-fan crown emblem."""
    arc = "M -48,14 A 50,50 0 0,1 48,14 L 10,22 L -10,22 Z"
    ribs = "".join([f'<line x1="0" y1="22" x2="{46*math.sin(math.radians(a)):.1f}" y2="{22-44*math.cos(math.radians(a)):.1f}" stroke="#1A1642" stroke-width="2.4" opacity="0.65"/>' for a in (-56, -28, 0, 28, 56)])
    return f'''<g transform="translate({cx:.2f},{cy:.2f}) rotate({rot:.2f}) scale({scale:.3f})">
      <path d="{arc}" fill="url(#fanLeaf)" stroke="#FFFFFF" stroke-width="9" stroke-linejoin="round"/>
      <path d="{arc}" fill="url(#fanLeaf)" stroke="#1A1642" stroke-width="4.2" stroke-linejoin="round"/>
      <path d="M -43,10 A 44,44 0 0,1 43,10" fill="none" stroke="url(#gold)" stroke-width="4.5" stroke-linecap="round"/>
      {ribs}
      {swirl_gem(0, 14, 15, rot=0, sw=2.4, glow=False)}
    </g>'''


def normal_arrow_body(scale: float = 1.0, with_dangles: bool = True) -> str:
    d_outer = "M 16,16 L 16,168 L 58,128 L 94,186 L 122,170 L 87,113 L 146,110 Z"
    accent = f'<g transform="translate(86,52) rotate(36)">{fan_crest(0, 0, scale=0.92)}</g>'
    dangles = ""
    if with_dangles:
        dangles = f'''
        <line x1="112" y1="174" x2="119" y2="202" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round"/>
        <line x1="112" y1="174" x2="119" y2="202" stroke="#1A1642" stroke-width="6.5" stroke-linecap="round"/>
        <line x1="112" y1="174" x2="119" y2="202" stroke="url(#gold)" stroke-width="3.2" stroke-linecap="round"/>
        {swirl_gem(120, 214, 17, rot=12, sw=2.4, glow=True)}
        {sparkle_svg(152, 194, 10.5, fill="#FFF2C8", stroke="#1A1642", sw=2.4)}
        '''
    return f'''<g transform="translate(16,16) scale({scale:.4f}) translate(-16,-16)">
      {dangles}
      {accent}
      <path d="{d_outer}" fill="none" stroke="#FFFFFF" stroke-width="18" stroke-linejoin="round"/>
      <path d="{d_outer}" fill="url(#bodyGrad)" stroke="#1A1642" stroke-width="9" stroke-linejoin="round"/>
      <path d="M 22,29 L 22,152 L 58,118 Z" fill="#5852B4"/>
      <path d="M 22,29 L 58,118 L 130,105 Z" fill="#221D58"/>
      <path d="M 20,25 L 20,156 L 58,120 L 94,179 L 114,167 L 80,108 L 136,105 Z" fill="none" stroke="url(#gold)" stroke-width="6.5" stroke-linejoin="round"/>
      <path d="M 16,16 L 34,42 L 22,52 Z" fill="#FFFFFF" opacity="0.90"/>
      {swirl_gem(56, 89, 25, rot=0, sw=2.6, glow=True)}
    </g>'''


def svg_01_normal() -> str:
    return f'<g filter="url(#drop)">{normal_arrow_body(1.10, True)}</g>'


def svg_01_normal_breathe(frame: int, total: int = 8) -> str:
    base = normal_arrow_body(1.10, True)
    if frame == 0:
        return f'<g filter="url(#drop)">{base}</g>'
    p = math.sin((frame / total) * math.pi)
    return f'''<g filter="url(#drop)">
      {base}
      <circle cx="60.0" cy="96.3" r="{26 + 19*p:.2f}" fill="url(#gemGlow)" opacity="{0.30 + 0.65*p:.3f}"/>
      <g transform="translate(60.0,96.3) rotate({(frame-4)*12:.2f})" opacity="{min(1.0, p*1.15):.3f}">
        {sparkle_svg(0, 0, 14 + 13*p, fill="#FFFFFF", stroke="none", sw=0)}
      </g>
      <circle cx="130.4" cy="233.8" r="{8 + 8*p:.2f}" fill="url(#gemGlow)" opacity="{0.3 + 0.6*p:.3f}"/>
    </g>'''


def svg_02_help() -> str:
    q = "M 145,126 C 145,98 219,98 219,128 C 219,154 182,154 182,184"
    return f'''<g filter="url(#drop)">
      {normal_arrow_body(0.80, False)}
      {fan_crest(182, 86, scale=0.80)}
      <path d="{q}" fill="none" stroke="#FFFFFF" stroke-width="44" stroke-linecap="round"/>
      <path d="{q}" fill="none" stroke="#1A1642" stroke-width="34" stroke-linecap="round"/>
      <path d="{q}" fill="none" stroke="url(#gold)" stroke-width="23" stroke-linecap="round"/>
      <path d="M 152,118 C 160,105 202,104 210,120" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity="0.88"/>
      {swirl_gem(182, 222, 21, rot=0, sw=2.6, glow=True)}
    </g>'''


def svg_03_working(frame: int, total: int = 12) -> str:
    t = frame / total
    orbit = t * 360.0
    sway = math.sin(t * 2 * math.pi) * 16.0
    ox1, oy1 = 170 + 44 * math.cos(math.radians(orbit)), 178 + 44 * math.sin(math.radians(orbit))
    ox2, oy2 = 170 + 44 * math.cos(math.radians(orbit + 180)), 178 + 44 * math.sin(math.radians(orbit + 180))
    return f'''<g filter="url(#drop)">
      {normal_arrow_body(0.80, False)}
      <g transform="translate(174,116) rotate({sway:.2f})">
        <image href="{ASSETS['tassel']}" x="-28" y="-6" width="56" height="56" preserveAspectRatio="xMidYMid meet"/>
      </g>
      <circle cx="170" cy="178" r="46" fill="none" stroke="#FFFFFF" stroke-width="14" opacity="0.92"/>
      <circle cx="170" cy="178" r="46" fill="rgba(28,24,72,0.82)" stroke="#1A1642" stroke-width="9"/>
      <circle cx="170" cy="178" r="46" fill="none" stroke="url(#accent)" stroke-width="5.5" stroke-dasharray="48 16" transform="rotate({orbit:.2f},170,178)"/>
      <circle cx="170" cy="178" r="35" fill="none" stroke="url(#gold)" stroke-width="2.6" stroke-dasharray="8 8" transform="rotate({-orbit*0.5:.2f},170,178)"/>
      <g transform="translate(170,178) rotate({orbit:.2f})">
        <image href="{ASSETS['emblem']}" x="-32" y="-32" width="64" height="64" preserveAspectRatio="xMidYMid meet"/>
      </g>
      {sparkle_svg(ox1, oy1, 11, fill="#FFF2C8", stroke="#1A1642", sw=2.2)}
      <circle cx="{ox2:.2f}" cy="{oy2:.2f}" r="9" fill="#9296F8" stroke="#1A1642" stroke-width="2.4"/>
    </g>'''


def svg_04_busy(frame: int, total: int = 16) -> str:
    t = frame / total
    bob = math.sin(t * 2 * math.pi) * 7.5
    sway = math.sin(t * 2 * math.pi) * 14.0
    orbit = t * 360.0
    wink = (9 <= frame <= 13)
    ak = "busy_wink" if wink else "busy_happy"
    tilt = math.sin(t * 2 * math.pi) * 3.0
    sx = 1.0 + 0.025 * math.sin(t * 4 * math.pi)
    sy = 1.0 - 0.025 * math.sin(t * 4 * math.pi)
    orbits = []
    for i in range(4):
        a = math.radians(orbit + i * 90)
        px, py = 128 + 92 * math.cos(a), 128 + 92 * math.sin(a)
        if i % 2 == 0:
            orbits.append(swirl_gem(px, py, 13 + 2.5 * math.sin(t * 4 * math.pi + i), rot=orbit, sw=2.0, glow=False))
        else:
            orbits.append(sparkle_svg(px, py, 13 + 3.0 * math.sin(t * 4 * math.pi + i), fill="#FFF2C8", stroke="#1A1642", sw=2.4))
    return f'''<g filter="url(#drop)">
      <g transform="translate(198,176) rotate({sway:.2f})">
        <image href="{ASSETS['tassel']}" x="-26" y="-8" width="52" height="52" preserveAspectRatio="xMidYMid meet"/>
      </g>
      <circle cx="128" cy="128" r="92" fill="none" stroke="#FFFFFF" stroke-width="11" opacity="0.90"/>
      <circle cx="128" cy="128" r="92" fill="none" stroke="url(#accent)" stroke-width="6.5" stroke-dasharray="58 22" transform="rotate({orbit:.2f},128,128)"/>
      <circle cx="128" cy="128" r="82" fill="none" stroke="url(#gold)" stroke-width="3" stroke-dasharray="10 10" transform="rotate({-orbit:.2f},128,128)"/>
      <g transform="translate(128,{128+bob:.2f}) rotate({tilt:.2f}) scale({sx:.3f},{sy:.3f}) translate(-128,-128)">
        <image href="{ASSETS[ak]}" x="40" y="36" width="176" height="176" preserveAspectRatio="xMidYMid meet"/>
      </g>
      {''.join(orbits)}
    </g>'''


def svg_05_precision() -> str:
    arms = []
    for a in (0, 90, 180, 270):
        arms.append(f'''<g transform="translate(128,128) rotate({a})">
          <polygon points="0,-108 11,-34 0,-22 -11,-34" fill="none" stroke="#FFFFFF" stroke-width="13" stroke-linejoin="round"/>
          <polygon points="0,-108 11,-34 0,-22 -11,-34" fill="url(#bodyGrad)" stroke="#1A1642" stroke-width="5.5" stroke-linejoin="round"/>
          <polygon points="0,-96 4.5,-38 0,-28 -4.5,-38" fill="url(#gold)"/>
        </g>''')
    return f'''<g filter="url(#drop)">
      <circle cx="128" cy="128" r="64" fill="none" stroke="#FFFFFF" stroke-width="10" opacity="0.92"/>
      <circle cx="128" cy="128" r="64" fill="none" stroke="#1A1642" stroke-width="6.5" stroke-dasharray="22 14"/>
      <circle cx="128" cy="128" r="64" fill="none" stroke="url(#gold)" stroke-width="3.5" stroke-dasharray="22 14"/>
      {''.join(arms)}
      <circle cx="128" cy="128" r="10" fill="#7A76F2" stroke="#1A1642" stroke-width="2.6"/>
      <circle cx="128" cy="128" r="3.5" fill="#FFFFFF"/>
    </g>'''


def svg_06_text() -> str:
    d = "M 86,32 L 106,24 L 128,42 L 150,24 L 170,32 L 155,51 L 137,54 L 137,202 L 166,210 L 166,230 L 90,230 L 90,210 L 119,202 L 119,54 L 101,51 Z"
    prism = "M 128,104 L 136,128 L 128,152 L 120,128 Z"
    return f'''<g filter="url(#drop)">
      <path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="15" stroke-linejoin="round"/>
      <path d="{d}" fill="url(#bodyGrad)" stroke="#1A1642" stroke-width="7" stroke-linejoin="round"/>
      <path d="M 96,35 L 116,42 L 102,46 Z" fill="url(#fanLeaf)"/>
      <path d="M 160,35 L 140,42 L 154,46 Z" fill="url(#fanLeaf)"/>
      <rect x="124.5" y="48" width="7" height="162" rx="3.5" fill="url(#gold)"/>
      <rect x="97" y="216" width="62" height="7" rx="3.5" fill="url(#gold)"/>
      <path d="{prism}" fill="url(#accent)" stroke="#1A1642" stroke-width="3.2" stroke-linejoin="round"/>
      <polygon points="128,110 132,128 128,146 124,128" fill="#FFFFFF" opacity="0.86"/>
    </g>'''


def svg_07_handwriting() -> str:
    return f'''<g filter="url(#drop)">
      <g transform="translate(24,232) rotate(-45)">
        <path d="M 206,-6 Q 238,-38 258,-22 Q 238,-2 222,12 Z" fill="url(#fanLeaf)" stroke="#FFFFFF" stroke-width="7" stroke-linejoin="round"/>
        <path d="M 206,-6 Q 238,-38 258,-22 Q 238,-2 222,12 Z" fill="url(#fanLeaf)" stroke="#1A1642" stroke-width="3.5" stroke-linejoin="round"/>
        <path d="M 0,0 L 58,-22 L 204,-20 L 214,0 L 204,20 L 58,22 Z" fill="none" stroke="#FFFFFF" stroke-width="16" stroke-linejoin="round"/>
        <path d="M 0,0 L 56,-21 L 56,21 Z" fill="url(#gold)" stroke="#1A1642" stroke-width="6.5" stroke-linejoin="round"/>
        <line x1="0" y1="0" x2="36" y2="0" stroke="#1A1642" stroke-width="4" stroke-linecap="round"/>
        <circle cx="38" cy="0" r="5" fill="#1A1642"/>
        <path d="M 56,-21 L 198,-19 L 210,0 L 198,19 L 56,21 Z" fill="url(#bodyGrad)" stroke="#1A1642" stroke-width="6.5" stroke-linejoin="round"/>
        <polygon points="58,-15 196,-14 196,-2 58,-2" fill="#5852B4"/>
        <rect x="54" y="-23" width="14" height="46" rx="4" fill="url(#gold)" stroke="#1A1642" stroke-width="4"/>
        <rect x="176" y="-22" width="14" height="44" rx="4" fill="url(#gold)" stroke="#1A1642" stroke-width="4"/>
        <path d="M 88,-18 L 116,18 M 126,-18 L 154,18" stroke="url(#gold)" stroke-width="6" stroke-linecap="round"/>
        {swirl_gem(214, 0, 30, rot=0, sw=2.6, glow=True)}
        {sparkle_svg(10, -24, 9, fill="#FFF2C8", stroke="#1A1642", sw=2.2)}
      </g>
    </g>'''


def svg_08_unavailable() -> str:
    return f'''<g filter="url(#drop)">
      {fan_crest(128, 48, scale=1.24)}
      <circle cx="128" cy="136" r="78" fill="none" stroke="#FFFFFF" stroke-width="38"/>
      {swirl_gem(160, 102, 11, rot=12, sw=1.8, glow=False)}
      {sparkle_svg(96, 170, 8.5, fill="#FFF2C8", stroke="#1A1642", sw=2.0)}
      <line x1="76" y1="84" x2="180" y2="188" stroke="#FFFFFF" stroke-width="31" stroke-linecap="round"/>
      <line x1="76" y1="84" x2="180" y2="188" stroke="#1A1642" stroke-width="24" stroke-linecap="round"/>
      <line x1="76" y1="84" x2="180" y2="188" stroke="url(#crimson)" stroke-width="15" stroke-linecap="round"/>
      <line x1="84" y1="92" x2="172" y2="180" stroke="#FFD2DC" stroke-width="3" stroke-linecap="round" opacity="0.72"/>
      <circle cx="128" cy="136" r="78" fill="none" stroke="#1A1642" stroke-width="28"/>
      <circle cx="128" cy="136" r="78" fill="none" stroke="url(#bodyGrad)" stroke-width="19"/>
      <circle cx="128" cy="136" r="87" fill="none" stroke="url(#gold)" stroke-width="4.2"/>
      <circle cx="128" cy="136" r="69" fill="none" stroke="url(#gold)" stroke-width="4.0"/>
    </g>'''


def double_arrow_svg(angle: float) -> str:
    d = "M 0,-108 L 36,-58 L 15,-62 L 15,62 L 36,58 L 0,108 L -36,58 L -15,62 L -15,-62 L -36,-58 Z"
    return f'''<g filter="url(#drop)">
      <g transform="translate(128,128) rotate({angle})">
        <path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="16" stroke-linejoin="round"/>
        <path d="{d}" fill="url(#bodyGrad)" stroke="#1A1642" stroke-width="8" stroke-linejoin="round"/>
        <polygon points="0,-96 -26,-56 -11,-59 -11,59 -26,56 0,96" fill="#5852B4" opacity="0.58"/>
        <line x1="0" y1="-82" x2="0" y2="82" stroke="url(#gold)" stroke-width="7" stroke-linecap="round"/>
        <path d="M -20,-60 L 0,-90 L 20,-60 M -20,60 L 0,90 L 20,60" fill="none" stroke="url(#gold)" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>
        {swirl_gem(0, 0, 26, rot=-angle, sw=2.6, glow=True)}
      </g>
    </g>'''


def svg_13_move() -> str:
    arms = []
    for a in (0, 90, 180, 270):
        arms.append(f'''<g transform="translate(128,128) rotate({a})">
          <path d="M 0,-108 L 32,-64 L 13,-67 L 13,-24 L -13,-24 L -13,-67 L -32,-64 Z" fill="none" stroke="#FFFFFF" stroke-width="15" stroke-linejoin="round"/>
          <path d="M 0,-108 L 32,-64 L 13,-67 L 13,-24 L -13,-24 L -13,-67 L -32,-64 Z" fill="url(#bodyGrad)" stroke="#1A1642" stroke-width="7.5" stroke-linejoin="round"/>
          <path d="M -18,-66 L 0,-92 L 18,-66" fill="none" stroke="url(#gold)" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>
          <line x1="0" y1="-86" x2="0" y2="-32" stroke="url(#gold)" stroke-width="5" stroke-linecap="round"/>
        </g>''')
    return f'<g filter="url(#drop)">{"".join(arms)}{swirl_gem(128, 128, 29, 0, 2.6, True)}</g>'


def svg_14_alternate() -> str:
    d = "M 128,16 L 194,132 L 152,124 L 152,216 L 128,234 L 104,216 L 104,124 L 62,132 Z"
    return f'''<g filter="url(#drop)">
      {fan_crest(128, 180, scale=1.22, rot=180)}
      <path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="17" stroke-linejoin="round"/>
      <path d="{d}" fill="url(#bodyGrad)" stroke="#1A1642" stroke-width="8.5" stroke-linejoin="round"/>
      <polygon points="128,28 128,224 110,210 110,118 74,124" fill="#5852B4" opacity="0.62"/>
      <path d="M 128,34 L 180,124 L 144,117 L 144,210 L 128,222 L 112,210 L 112,117 L 76,124 Z" fill="none" stroke="url(#gold)" stroke-width="5.5" stroke-linejoin="round"/>
      {swirl_gem(128, 124, 25, 0, 2.6, True)}
    </g>'''


def glove_hand_base() -> str:
    hp = ("M 50,112 L 50,32 Q 50,16 64,16 Q 78,16 78,32 L 78,86 "
          "Q 90,74 102,84 Q 108,88 108,96 Q 120,84 134,94 Q 140,99 140,108 "
          "Q 152,98 164,110 Q 170,118 166,136 L 158,172 Q 150,192 128,196 "
          "L 74,196 Q 52,190 36,158 L 20,128 Q 14,114 26,108 Q 38,104 48,120 Z")
    return f'''
      <path d="{hp}" fill="none" stroke="#FFFFFF" stroke-width="15" stroke-linejoin="round" stroke-linecap="round"/>
      <path d="{hp}" fill="url(#gloveGrad)" stroke="#1A1642" stroke-width="7.5" stroke-linejoin="round" stroke-linecap="round"/>
      <path d="M 78,94 L 78,118 M 108,100 L 108,124 M 138,112 L 136,132" stroke="#6E74A8" stroke-width="4" stroke-linecap="round"/>
      <path d="M 64,138 Q 98,130 132,144" fill="none" stroke="#BEC4E6" stroke-width="3.5" stroke-linecap="round"/>
      <path d="M 62,188 L 152,188 L 158,218 Q 108,232 56,218 Z" fill="url(#bodyGrad)" stroke="#FFFFFF" stroke-width="10" stroke-linejoin="round"/>
      <path d="M 62,188 L 152,188 L 158,218 Q 108,232 56,218 Z" fill="url(#bodyGrad)" stroke="#1A1642" stroke-width="6" stroke-linejoin="round"/>
      <path d="M 62,193 Q 108,204 152,193" fill="none" stroke="url(#gold)" stroke-width="5.5" stroke-linecap="round"/>
      <path d="M 60,213 Q 108,225 154,213" fill="none" stroke="url(#gold)" stroke-width="4" stroke-linecap="round"/>
      {sparkle_svg(108, 204, 11, fill="#FFF2C8", stroke="#1A1642", sw=2.2)}
    '''


def svg_15_link(frame: int, total: int = 10) -> str:
    t = frame / total
    w = math.sin(t * 2 * math.pi)
    sc = 0.88 + 0.24 * w
    return f'''<g filter="url(#drop)">
      <g transform="translate(26,38) rotate({w*16:.2f}) scale({sc:.3f})">{swirl_gem(0, 0, 18, 0, 2.2, True)}</g>
      {sparkle_svg(100, 30, 9.5*sc, fill="#FFF2C8", stroke="#1A1642", sw=2.2)}
      <g transform="translate(194,166) rotate({w*18:.2f})">
        <image href="{ASSETS['tassel']}" x="-34" y="-8" width="68" height="68" preserveAspectRatio="xMidYMid meet"/>
      </g>
      {glove_hand_base()}
      <g transform="translate(174,178) rotate({w*12:.2f}) scale({0.94 + 0.07*math.sin(t*2*math.pi+1.57):.3f})">
        <image href="{ASSETS['fan']}" x="-58" y="-58" width="116" height="116" preserveAspectRatio="xMidYMid meet"/>
      </g>
    </g>'''


def svg_16_pin() -> str:
    pd = "M 184,116 C 154,116 132,138 132,166 C 132,202 184,238 184,238 C 184,238 236,202 236,166 C 236,138 214,116 184,116 Z"
    pi = "M 184,124 C 159,124 140,142 140,166 C 140,196 184,228 184,228 C 184,228 228,196 228,166 C 228,142 209,124 184,124 Z"
    return f'''<g filter="url(#drop)">
      {sparkle_svg(100, 30, 9, fill="#FFF2C8", stroke="#1A1642", sw=2.2)}
      {glove_hand_base()}
      <path d="{pd}" fill="none" stroke="#FFFFFF" stroke-width="15" stroke-linejoin="round"/>
      <path d="{pd}" fill="url(#bodyGrad)" stroke="#1A1642" stroke-width="7.5" stroke-linejoin="round"/>
      <path d="{pi}" fill="none" stroke="url(#gold)" stroke-width="4.5" stroke-linejoin="round"/>
      <circle cx="184" cy="164" r="29" fill="#141038" stroke="url(#gold)" stroke-width="4.5"/>
      {swirl_gem(184, 164, 22, 0, 2.2, True)}
    </g>'''


def svg_17_person() -> str:
    return f'''<g filter="url(#drop)">
      {sparkle_svg(100, 30, 9, fill="#FFF2C8", stroke="#1A1642", sw=2.2)}
      {glove_hand_base()}
      {fan_crest(184, 128, scale=0.78)}
      <circle cx="184" cy="182" r="54" fill="#FFFFFF"/>
      <circle cx="184" cy="182" r="50" fill="url(#bodyLight)" stroke="#1A1642" stroke-width="5.5"/>
      <g clip-path="url(#clipPerson)">
        <image href="{ASSETS['busy_happy']}" x="131" y="130" width="106" height="106" preserveAspectRatio="xMidYMid meet"/>
      </g>
      <circle cx="184" cy="182" r="46" fill="none" stroke="url(#gold)" stroke-width="6"/>
      <circle cx="184" cy="182" r="50" fill="none" stroke="#1A1642" stroke-width="3.2"/>
    </g>'''


def render_svg_batch(svg_contents: List[str], batch_name: str, cols_pairs: int = 4, theme: str = "indigo") -> List[Image.Image]:
    n = len(svg_contents)
    rows = math.ceil(n / cols_pairs)
    tw, th = cols_pairs * 2 * CELL, rows * CELL
    defs = PORCELAIN_DEFS if theme == "porcelain" else INDIGO_DEFS
    cells = []
    for raw in svg_contents:
        inner = apply_porcelain(raw) if theme == "porcelain" else raw
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{CELL}" height="{CELL}" viewBox="0 0 {CELL} {CELL}">{defs}{inner}</svg>'
        cells.append(f'<div class="c w">{svg}</div><div class="c b">{svg}</div>')
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      html,body{{margin:0;padding:0;width:{tw}px;height:{th}px;overflow:hidden;background:#0f0}}
      .g{{display:grid;grid-template-columns:repeat({cols_pairs*2},{CELL}px);grid-auto-rows:{CELL}px;width:{tw}px;height:{th}px}}
      .c{{width:{CELL}px;height:{CELL}px;overflow:hidden}}.w{{background:#fff}}.b{{background:#000}}svg{{display:block;width:{CELL}px;height:{CELL}px}}
    </style></head><body><div class="g">{''.join(cells)}</div></body></html>"""
    tmp = os.path.join(ROOT, "build", f"_tmp_{batch_name}")
    os.makedirs(tmp, exist_ok=True)
    hp, pp = os.path.join(tmp, "s.html"), os.path.join(tmp, "s.png")
    if os.path.exists(pp): os.remove(pp)
    with open(hp, "w", encoding="utf-8") as f: f.write(html)
    print(f"Rendering '{batch_name}': {n} frames -> {tw}x{th}px ...")
    res = subprocess.run([CHROME_PATH, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", f"--window-size={tw},{th}", f"--screenshot={pp}", f"file:///{hp.replace(os.sep, '/')}"], capture_output=True, text=True, timeout=120)
    last, stable = -1, 0
    for _ in range(120):
        if os.path.exists(pp):
            sz = os.path.getsize(pp)
            if sz > 0 and sz == last:
                stable += 1
                if stable >= 2: break
            else: stable = 0
            last = sz
        time.sleep(0.25)
    if res.returncode != 0 or not os.path.exists(pp):
        raise RuntimeError(f"Chrome failed on {batch_name}")
    arr = np.array(Image.open(pp).convert("RGB"), dtype=np.float32)
    out = []
    for i in range(n):
        r, c = divmod(i, cols_pairs)
        cw = arr[r*CELL:(r+1)*CELL, c*2*CELL:(c*2+1)*CELL]
        cb = arr[r*CELL:(r+1)*CELL, (c*2+1)*CELL:(c*2+2)*CELL]
        a = np.clip(1.0 - np.mean(cw - cb, axis=2) / 255.0, 0.0, 1.0)
        rgb = np.zeros_like(cb)
        m = a > 1e-3
        for ch in range(3):
            rgb[:, :, ch] = np.where(m, cb[:, :, ch] / np.maximum(a, 1e-3), 0.0)
        rgba = np.zeros((CELL, CELL, 4), dtype=np.uint8)
        rgba[:, :, :3] = np.round(np.clip(rgb, 0, 255)).astype(np.uint8)
        rgba[:, :, 3] = np.round(a * 255).astype(np.uint8)
        out.append(Image.fromarray(rgba, mode="RGBA"))
    shutil.rmtree(tmp, ignore_errors=True)
    return out


def downsample(img: Image.Image, sizes: List[int]) -> Dict[int, Image.Image]:
    arr = np.array(img, dtype=np.float32)
    a = arr[:, :, 3:4] / 255.0
    prem = Image.fromarray(np.clip(np.concatenate([arr[:, :, :3] * a, arr[:, :, 3:4]], axis=2), 0, 255).astype(np.uint8), mode="RGBA")
    out = {}
    for sz in sizes:
        ra = np.array(prem.resize((sz, sz), Image.Resampling.LANCZOS), dtype=np.float32)
        raf = ra[:, :, 3:4] / 255.0
        rgb = np.where(raf > 1e-3, ra[:, :, :3] / np.maximum(raf, 1e-3), 0.0)
        out[sz] = Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), np.clip(ra[:, :, 3:4], 0, 255)], axis=2).astype(np.uint8), mode="RGBA")
    return out


def hs(hx64: int, hy64: int, sizes: List[int]) -> Dict[int, Tuple[int, int]]:
    return {sz: (round(hx64 * sz / 64.0), round(hy64 * sz / 64.0)) for sz in sizes}


def generate_preset(pname: str, theme: str, scale: float, subdir: str, export_web: bool) -> None:
    out_dir = os.path.join(ROOT, subdir)
    os.makedirs(out_dir, exist_ok=True)
    pdir = os.path.join(ROOT, "build", "frames_preview_porcelain" if theme == "porcelain" else "frames_preview")
    wdir = os.path.join(ROOT, "docs", "web_cursors_porcelain" if theme == "porcelain" else "web_cursors")
    if export_web:
        os.makedirs(pdir, exist_ok=True)
        os.makedirs(wdir, exist_ok=True)
    print(f"\n=== Preset '{pname}' ({theme}, scale={scale}) -> {subdir}/ ===")

    sdefs = [
        ("01_normal", 4, 4, svg_01_normal()), ("02_help", 4, 4, svg_02_help()),
        ("05_precision", 32, 32, svg_05_precision()), ("06_text", 32, 32, svg_06_text()),
        ("07_handwriting", 6, 58, svg_07_handwriting()), ("08_unavailable", 32, 32, svg_08_unavailable()),
        ("09_size_ns", 32, 32, double_arrow_svg(0)), ("10_size_we", 32, 32, double_arrow_svg(90)),
        ("11_size_nwse", 32, 32, double_arrow_svg(-45)), ("12_size_nesw", 32, 32, double_arrow_svg(45)),
        ("13_move", 32, 32, svg_13_move()), ("14_alternate", 32, 4, svg_14_alternate()),
        ("16_pin", 16, 4, svg_16_pin()), ("17_person", 16, 4, svg_17_person()),
    ]
    for (nm, hx, hy, _), im in zip(sdefs, render_svg_batch([scale_about(d[3], d[1], d[2], scale) for d in sdefs], f"{pname}_static", 4, theme)):
        mr = downsample(im, SIZES_CUR)
        if export_web:
            im.save(os.path.join(pdir, f"{nm}.png"))
            mr[48].save(os.path.join(wdir, f"{nm}.png"))
        write_cur(os.path.join(out_dir, f"{nm}.cur"), mr, hs(hx, hy, SIZES_CUR))

    anis = [
        ("01_normal_breathe", 8, 4, [140, 4, 4, 4, 4, 4, 4, 4], 4, 4, svg_01_normal_breathe, 4),
        ("03_working", 12, 4, None, 4, 4, svg_03_working, 4),
        ("04_busy", 16, 4, None, 32, 32, svg_04_busy, 4),
        ("15_link", 10, 5, None, 16, 4, svg_15_link, 5),
    ]
    for stem, nfr, jif, rates, hx, hy, fn, cp in anis:
        imgs = render_svg_batch([scale_about(fn(i, nfr), hx, hy, scale) for i in range(nfr)], f"{pname}_{stem}", cp, theme)
        frames = []
        for i, im in enumerate(imgs):
            mr = downsample(im, SIZES_ANI)
            if export_web:
                im.save(os.path.join(pdir, f"{stem}_f{i:02d}.png"))
                mr[48].save(os.path.join(wdir, f"{stem}_f{i:02d}.png"))
            frames.append(encode_cur_bytes(mr, hs(hx, hy, SIZES_ANI)))
        write_ani(os.path.join(out_dir, f"{stem}.ani"), frames, jiffies=jif, rates=rates, title=f"Qwen Fan {stem}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="all", choices=list(PRESETS.keys()) + ["all"])
    args = ap.parse_args()
    keys = list(PRESETS.keys()) if args.preset == "all" else [args.preset]
    for k in keys:
        th, sc, sd = PRESETS[k]
        generate_preset(k, th, sc, sd, export_web=(k in ("standard", "porcelain")))
    print("\nALL 108 QWEN FAN CURSORS GENERATED!")


if __name__ == "__main__":
    main()

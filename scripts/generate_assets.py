#!/usr/bin/env python3
"""Generate self-hosted static assets for the 0xgf-18 GitHub profile README.

Outputs (relative to repo root):
  assets/banner.svg
  assets/label-featured.svg
  assets/label-tech.svg
  assets/label-contact.svg
  assets/pixel-terminal.gif   (requires Pillow)
  assets/calendar.svg         (via scripts/render_calendar.py, only with --calendar)

No external dependencies for the SVGs. The GIF needs Pillow (`pip install pillow`).
Run: python scripts/generate_assets.py
"""

from __future__ import annotations

import argparse
import math
from html import escape as xml_escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

BG = "#0B0D10"
PANEL = "#0F1318"
SURFACE = "#12161B"
BORDER = "#242B34"
RED = "#FF3B2F"
RED_DIM = "#C92E25"
RED_FAINT = "#7A221B"
INK = "#F2F5F7"
MUTED = "#9AA5B1"
FAINT = "#5F6A76"
MONO = "'JetBrains Mono','Cascadia Code','SFMono-Regular',Consolas,'Liberation Mono',monospace"


def write(name: str, content: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    path = ASSETS / name
    path.write_text(content, encoding="utf-8", newline="\n")
    print(f"wrote {path.relative_to(ROOT)} ({len(content.encode('utf-8')):,} bytes)")


# --------------------------------------------------------------------------
# Banner
# --------------------------------------------------------------------------
BANNER = """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="360" viewBox="0 0 1280 360" role="img" aria-labelledby="title desc">
  <title id="title">Fahad (0xgf-18) — Reverse Engineer</title>
  <desc id="desc">Dark terminal-style banner with red accents, pixel-art open padlock, blinking cursor and scanline animation.</desc>
  <defs>
    <clipPath id="frame"><rect x="2" y="2" width="1276" height="356" rx="16"/></clipPath>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M32 0H0V32" fill="none" stroke="#FFFFFF" stroke-opacity=".035" stroke-width="1"/>
    </pattern>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#000000" fill-opacity=".16"/>
    </pattern>
    <radialGradient id="glowRed" cx="80%" cy="48%" r="42%">
      <stop offset="0" stop-color="#FF3B2F" stop-opacity=".16"/>
      <stop offset=".55" stop-color="#FF3B2F" stop-opacity=".045"/>
      <stop offset="1" stop-color="#FF3B2F" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="vignette" cx="45%" cy="45%" r="78%">
      <stop offset=".55" stop-color="#000000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000000" stop-opacity=".5"/>
    </radialGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FF3B2F" stop-opacity=".9"/>
      <stop offset=".55" stop-color="#FF3B2F" stop-opacity=".25"/>
      <stop offset="1" stop-color="#FF3B2F" stop-opacity="0"/>
    </linearGradient>
    <filter id="redGlow" x="-30%" y="-60%" width="160%" height="220%">
      <feGaussianBlur stdDeviation="5" result="blur"/>
      <feColorMatrix in="blur" type="matrix" values="1 0 0 0 0  0 .2 0 0 0  0 0 .18 0 0  0 0 0 .55 0" result="red"/>
      <feMerge><feMergeNode in="red"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="softGlow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="10"/>
    </filter>
    <clipPath id="typeClip"><rect x="68" y="285" width="0" height="30">
      <animate attributeName="width" begin=".9s" dur="2.4s" fill="freeze" calcMode="spline" keySplines=".25 .1 .25 1" values="0;318"/>
    </rect></clipPath>
    <style>
      .mono { font-family: __MONO__; }
      .eyebrow { font-size: 13px; letter-spacing: 2.6px; fill: #9AA5B1; font-weight: 600; }
      .name { font-size: 98px; letter-spacing: 5px; fill: #F2F5F7; font-weight: 800; }
      .role { font-size: 28px; letter-spacing: 8.4px; fill: #FF3B2F; font-weight: 700; }
      .meta { font-size: 12.5px; letter-spacing: 2.3px; fill: #8B95A1; font-weight: 500; }
      .tag { font-size: 11px; letter-spacing: 2px; fill: #6F7B88; font-weight: 600; }
      .prompt { font-size: 15px; letter-spacing: .4px; fill: #D6DDE4; font-weight: 500; }
      .blink { animation: blink 1.05s steps(1) infinite; }
      .pulse { animation: pulse 2.4s ease-in-out infinite; }
      .drift1 { animation: drift 7s ease-in-out infinite alternate; }
      .drift2 { animation: drift 9s ease-in-out -3s infinite alternate-reverse; }
      .scanbar { animation: scanmove 5.5s linear infinite; }
      .bracket-l { animation: glitchL 6s steps(1) infinite; }
      .bracket-r { animation: glitchR 6s steps(1) -1.2s infinite; }
      @keyframes blink { 0%, 54% { opacity: 1 } 55%, 100% { opacity: 0 } }
      @keyframes pulse { 0%, 100% { opacity: .45 } 50% { opacity: 1 } }
      @keyframes drift { from { transform: translateY(-5px) } to { transform: translateY(6px) } }
      @keyframes scanmove { from { transform: translateY(-40px) } to { transform: translateY(320px) } }
      @keyframes glitchL { 0%, 92%, 100% { transform: translate(0,0); opacity: 1 } 93% { transform: translate(-4px,2px); opacity: .55 } 95% { transform: translate(2px,-2px) } 97% { transform: translate(-1px,1px); opacity: .8 } }
      @keyframes glitchR { 0%, 90%, 100% { transform: translate(0,0); opacity: 1 } 91% { transform: translate(4px,-2px); opacity: .5 } 94% { transform: translate(-2px,2px) } 96% { transform: translate(2px,0); opacity: .75 } }
      @media (prefers-reduced-motion: reduce) { .blink,.pulse,.drift1,.drift2,.scanbar,.bracket-l,.bracket-r { animation: none } }
    </style>
  </defs>

  <!-- base -->
  <rect x="2" y="2" width="1276" height="356" rx="16" fill="#0B0D10"/>
  <g clip-path="url(#frame)">
    <rect x="2" y="2" width="1276" height="356" fill="url(#grid)"/>
    <rect x="2" y="2" width="1276" height="356" fill="url(#glowRed)"/>
    <rect x="2" y="2" width="1276" height="356" fill="url(#vignette)"/>
    <rect x="2" y="2" width="1276" height="356" fill="url(#scan)" opacity=".35"/>

    <!-- top terminal chrome -->
    <rect x="2" y="2" width="1276" height="38" fill="#0D1014" opacity=".92"/>
    <line x1="2" y1="40" x2="1278" y2="40" stroke="#20262E" stroke-width="1"/>
    <circle cx="28" cy="21" r="4.5" fill="#FF3B2F"/>
    <circle cx="44" cy="21" r="4.5" fill="#3A2421"/>
    <circle cx="60" cy="21" r="4.5" fill="#3A2421"/>
    <text x="82" y="25" class="mono tag" fill="#8B95A1">0xgf-18 :: profile.sys</text>
    <text x="1216" y="25" text-anchor="end" class="mono tag" fill="#6F7B88">REV // 2.0</text>
    <circle cx="1250" cy="21" r="3.5" fill="#FF3B2F" class="pulse"/>

    <!-- decorative corner brackets -->
    <g class="mono" fill="#FF3B2F" font-weight="700">
      <text x="46" y="78" font-size="22" class="bracket-l">&lt;</text>
      <text x="1240" y="330" font-size="22" text-anchor="end" class="bracket-r">/&gt;</text>
    </g>
    <path d="M34 66h-12v12M1246 320v12h-12" fill="none" stroke="#FF3B2F" stroke-opacity=".55" stroke-width="1.5"/>

    <!-- left: identity -->
    <g transform="translate(68,86)">
      <rect x="0" y="-21" width="224" height="30" rx="5" fill="#161B22" stroke="#2A323C"/>
      <text x="13" y="-1" class="mono" font-size="12.5" fill="#FF3B2F" font-weight="700">$</text>
      <text x="28" y="-1" class="mono" font-size="12.5" fill="#B8C2CC" letter-spacing=".6">whoami --verbose</text>
    </g>

    <g transform="translate(80,104)">
      <text x="5" y="73" class="mono name" fill="#5B1813" opacity=".55" filter="url(#redGlow)">FAHAD</text>
      <text x="0" y="68" class="mono name">FAHAD<tspan fill="#FF3B2F" class="blink">_</tspan></text>
    </g>

    <text x="72" y="217" class="mono role" filter="url(#redGlow)">REVERSE ENGINEER</text>
    <line x1="72" y1="235" x2="700" y2="235" stroke="url(#rule)" stroke-width="1"/>

    <text x="72" y="258" class="mono meta">ANDROID UNPACKING <tspan fill="#FF3B2F">/</tspan> NATIVE BINARIES <tspan fill="#FF3B2F">/</tspan> .NET ASSEMBLIES</text>

    <g clip-path="url(#typeClip)">
      <text x="70" y="300" class="mono prompt"><tspan fill="#FF3B2F" font-weight="700">$</tspan> unpack. analyze. rebuild. repeat.</text>
    </g>
    <rect x="70" y="286" width="9" height="17" fill="#FF3B2F">
      <animate attributeName="x" begin=".9s" dur="2.4s" fill="freeze" calcMode="spline" keySplines=".25 .1 .25 1" values="70;398"/>
      <animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.48;.5;.98;1" dur="1.05s" repeatCount="indefinite"/>
    </rect>

    <text x="72" y="334" class="mono tag">STATUS: SHIPPING <tspan fill="#FF3B2F">·</tspan> 7 PUBLIC REPOS <tspan fill="#FF3B2F">·</tspan> WINDOWS / LINUX / ANDROID</text>

    <!-- right: holographic padlock / unpacked -->
    <g transform="translate(886,64)">
      <circle cx="176" cy="118" r="144" fill="none" stroke="#FF3B2F" stroke-opacity=".16" stroke-width="1" stroke-dasharray="3 9"/>
      <circle cx="176" cy="118" r="111" fill="none" stroke="#FF3B2F" stroke-opacity=".24" stroke-width="1"/>
      <circle cx="176" cy="118" r="137" fill="none" stroke="#FF3B2F" stroke-opacity=".5" stroke-width="2" stroke-dasharray="58 646" stroke-linecap="round" class="pulse"/>
      <path d="M176 2v24M176 210v24M60 118H36M292 118h24" stroke="#FF3B2F" stroke-opacity=".6" stroke-width="2"/>
      <path d="M85 27l16 17M267 27l-16 17M85 209l16 -17M267 209l-16 -17" stroke="#FF3B2F" stroke-opacity=".35" stroke-width="1.5"/>
      <circle cx="176" cy="118" r="78" fill="#FF3B2F" opacity=".08" filter="url(#softGlow)"/>

      <!-- pixel-art open padlock, 20x20 grid at 8px -->
      <g transform="translate(96,38) scale(8)" shape-rendering="crispEdges">
        <!-- shackle (white, lifted) -->
        <rect x="5" y="3" width="9" height="1" fill="#F2F5F7"/>
        <rect x="4" y="4" width="1" height="2" fill="#F2F5F7"/>
        <rect x="14" y="4" width="1" height="2" fill="#F2F5F7"/>
        <rect x="3" y="6" width="1" height="7" fill="#F2F5F7"/>
        <rect x="15" y="6" width="1" height="3" fill="#F2F5F7"/>
        <rect x="16" y="9" width="1" height="1" fill="#F2F5F7"/>
        <rect x="17" y="10" width="1" height="1" fill="#F2F5F7"/>
        <!-- body -->
        <rect x="3" y="11" width="14" height="1" fill="#FF3B2F"/>
        <rect x="2" y="12" width="1" height="6" fill="#FF3B2F"/>
        <rect x="17" y="12" width="1" height="6" fill="#FF3B2F"/>
        <rect x="3" y="18" width="14" height="1" fill="#FF3B2F"/>
        <rect x="4" y="12" width="12" height="6" fill="#5B1813"/>
        <rect x="4" y="13" width="6" height="1" fill="#7A221B"/>
        <!-- keyhole -->
        <rect x="9" y="13" width="2" height="2" fill="#F2F5F7"/>
        <rect x="9" y="15" width="2" height="2" fill="#F2F5F7"/>
        <!-- pixel sparks -->
        <rect x="4" y="2" width="1" height="1" fill="#FF3B2F"/>
        <rect x="18" y="5" width="1" height="1" fill="#FF3B2F"/>
        <rect x="1" y="15" width="1" height="1" fill="#FF3B2F"/>
        <rect x="19" y="17" width="1" height="1" fill="#3A2421"/>
        <rect x="7" y="20" width="1" height="1" fill="#3A2421"/>
      </g>

      <!-- floating pixels -->
      <g fill="#FF3B2F">
        <rect x="48" y="68" width="6" height="6" opacity=".7" class="drift1"/>
        <rect x="262" y="52" width="4" height="4" opacity=".55" class="drift2"/>
        <rect x="288" y="168" width="7" height="7" opacity=".45" class="drift1"/>
        <rect x="38" y="176" width="4" height="4" opacity=".6" class="drift2"/>
        <rect x="236" y="230" width="5" height="5" opacity=".35" class="drift1"/>
      </g>
      <g fill="#FFFFFF" opacity=".28">
        <rect x="72" y="44" width="2" height="2" class="drift2"/>
        <rect x="280" y="106" width="2" height="2" class="drift1"/>
        <rect x="58" y="210" width="2" height="2" class="drift1"/>
        <rect x="246" y="198" width="2" height="2" class="drift2"/>
      </g>

      <!-- HUD labels -->
      <text x="176" y="266" text-anchor="middle" class="mono tag" fill="#7F8A96" letter-spacing="2.4">UNPACK // ANALYZE // REBUILD</text>
      <rect x="140" y="274" width="72" height="3" rx="1.5" fill="#1C222A"/>
      <rect x="140" y="274" width="46" height="3" rx="1.5" fill="#FF3B2F" class="pulse"/>
    </g>

    <!-- moving scanline -->
    <rect x="2" y="0" width="1276" height="70" fill="#FF3B2F" opacity=".028" class="scanbar"/>

    <!-- edge ticks -->
    <g fill="#FF3B2F" opacity=".6">
      <rect x="760" y="58" width="14" height="2"/>
      <rect x="760" y="64" width="6" height="2"/>
      <rect x="1208" y="290" width="2" height="14"/>
      <rect x="1214" y="290" width="2" height="6"/>
    </g>
  </g>
  <rect x="2" y="2" width="1276" height="356" rx="16" fill="none" stroke="#262E37" stroke-width="1.5"/>
</svg>
""".replace("__MONO__", MONO)


def write_banner() -> None:
    write("banner.svg", BANNER)


# --------------------------------------------------------------------------
# Section label SVGs (no external image service: always renders)
# --------------------------------------------------------------------------
def label_svg(index: str, title: str, subtitle: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="48" viewBox="0 0 900 48" role="img" aria-label="{title}">
  <title>{title}</title>
  <rect x=".5" y="8.5" width="899" height="31" rx="6" fill="{PANEL}" stroke="{BORDER}"/>
  <rect x="10" y="17" width="4" height="14" rx="1" fill="{RED}"/>
  <rect x="16" y="21" width="2" height="6" rx="1" fill="{RED}" opacity=".55"/>
  <text x="28" y="29.5" font-family="{MONO}" font-size="12.5" font-weight="700" letter-spacing="2.4" fill="{INK}">{index} <tspan fill="{RED}">//</tspan> {title}</text>
  <text x="888" y="29.5" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1.6" fill="{FAINT}">{subtitle}</text>
  <line x1="452" y1="24.5" x2="888" y2="24.5" stroke="{BORDER}" stroke-width="1" stroke-dasharray="2 6" opacity=".7"/>
</svg>
"""


def write_labels() -> None:
    # Section order in README: Telemetry -> Arsenal -> Featured Builds -> Snake -> Open Channel.
    write("label-telemetry.svg", label_svg("01", "TELEMETRY", "LIVE GITHUB SIGNAL"))
    write("label-tech.svg", label_svg("02", "ARSENAL", "ONLY WHAT I ACTUALLY USE"))
    write("label-featured.svg", label_svg("03", "FEATURED_BUILDS", "REPOSITORIES / PUBLIC"))
    write("label-snake.svg", label_svg("04", "CONTRIBUTION_SNAKE", "AUTO / DAILY"))
    write("label-contact.svg", label_svg("05", "OPEN_CHANNEL", "COLLABORATE / RESEARCH"))


# --------------------------------------------------------------------------
# Animated pixel-art terminal GIF (needs Pillow)
# --------------------------------------------------------------------------
def write_gif() -> None:
    """A compact pixel-art terminal strip with blinking cursor, marching dots and a pulsing red bar."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("skipping pixel-terminal.gif (Pillow not installed)")
        return

    W, H = 720, 136
    scale = 2  # render at 2x then downsample for crisp pixels? keep exact pixels no AA.
    COL_BG = (11, 13, 16)
    COL_PANEL = (15, 19, 24)
    COL_BORDER = (36, 43, 52)
    COL_GRID = (24, 29, 36)
    COL_TEXT = (242, 245, 247)
    COL_MUTED = (139, 149, 161)
    COL_FAINT = (95, 106, 118)
    COL_RED = (255, 59, 47)
    COL_RED_DIM = (122, 34, 27)
    COL_RED_DARK = (58, 36, 33)

    def font(size: int):
        try:
            return ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", size)
        except Exception:
            try:
                return ImageFont.truetype("DejaVuSansMono-Bold.ttf", size)
            except Exception:
                return ImageFont.load_default()

    f_big = font(18)
    f_small = font(12)
    f_tiny = font(10)

    base = Image.new("RGB", (W, H), COL_BG)
    d = ImageDraw.Draw(base)
    # subtle pixel grid
    for x in range(0, W, 24):
        d.line([(x, 0), (x, H)], fill=(14, 17, 21))
    for y in range(0, H, 24):
        d.line([(0, y), (W, y)], fill=(14, 17, 21))

    # frame and terminal chrome
    d.rounded_rectangle([1, 1, W - 2, H - 2], radius=10, fill=COL_PANEL, outline=COL_BORDER)
    d.rounded_rectangle([1, 1, W - 2, 32], radius=10, fill=(13, 16, 20), outline=COL_BORDER)
    d.rectangle([2, 22, W - 3, 32], fill=(13, 16, 20))
    d.line([(1, 32), (W - 2, 32)], fill=COL_BORDER)
    for cx, col in ((20, COL_RED), (38, COL_RED_DIM), (56, COL_RED_DARK)):
        d.rectangle([cx - 4, 12, cx + 4, 20], fill=col)
    d.text((76, 11), "0xgf-18@bench: ~/unpack", font=f_tiny, fill=(150, 160, 172))
    d.text((W - 20, 11), "REC ●", font=f_tiny, fill=COL_FAINT, anchor="ra")

    # left pixel lock glyph (static decorative)
    px, py, s = 28, 52, 4
    lock = [
        "..WWWWWW..",
        ".W......W.",
        ".W......W.",
        ".W........",
        ".W........",
        "WWWWWWWWWW",
        "W........W",
        "W...WW...W",
        "W...WW...W",
        "W........W",
        "W........W",
        "WWWWWWWWWW",
    ]
    cmap = {"W": COL_RED, ".": None}
    for ry, row in enumerate(lock):
        for rx, ch in enumerate(row):
            if cmap.get(ch):
                d.rectangle([px + rx * s, py + ry * s, px + rx * s + s - 1, py + ry * s + s - 1], fill=cmap[ch])
    d.rectangle([px + 4 * s, py + 7 * s, px + 5 * s, py + 8 * s], fill=COL_TEXT)

    # text lines
    x_text = 96
    cmd = "unpack --target apk --rebuild"
    cmd_w = int(ImageDraw.Draw(base).textlength(cmd, font=f_big))
    d.text((x_text - 30, 50), "$", font=f_big, fill=COL_RED)
    d.text((x_text, 49), cmd, font=f_big, fill=COL_TEXT)
    d.text((x_text, 78), "[ok] detected shell   [ok] key recovered   [ok] dex restored", font=f_small, fill=COL_MUTED)
    d.text((x_text, 100), "Next: analyze -> patch -> sign -> ship", font=f_small, fill=COL_FAINT)

    # pixel progress bar bottom right
    bar_x, bar_y, bar_w, bar_h = 470, 104, 160, 10
    d.rectangle([bar_x, bar_y, bar_x + bar_w, bar_y + bar_h], fill=(18, 22, 27), outline=COL_BORDER)
    d.rectangle([bar_x + 2, bar_y + 2, bar_x + 58, bar_y + bar_h - 2], fill=COL_RED)
    # little marching squares
    for i in range(3):
        d.rectangle([bar_x + 66 + i * 10, bar_y + 2, bar_x + 72 + i * 10, bar_y + bar_h - 2], fill=(122, 34, 27))

    frames = []
    n = 24
    for i in range(n):
        img = base.copy()
        dr = ImageDraw.Draw(img)
        # blinking text cursor after command line
        cursor_on = (i % 12) < 7
        if cursor_on:
            dr.rectangle([x_text + cmd_w + 5, 51, x_text + cmd_w + 16, 69], fill=COL_RED)
        # pulsing status block
        pulse = abs(math.sin(i / n * math.tau))
        pc = (int(180 + 75 * pulse), int(42 + 17 * pulse), int(37 + 10 * pulse))
        dr.rectangle([W - 62, 12, W - 56, 18], fill=pc)
        # marching progress segments
        shift = (i // 2) % 8
        bx = bar_x + 62 + shift * 7
        if bx + 5 < bar_x + bar_w - 2:
            dr.rectangle([bx, bar_y + 2, bx + 5, bar_y + bar_h - 2], fill=COL_RED_DIM)
        # tiny rotating signal bars
        for k in range(4):
            h = 4 + ((i + k * 3) % 6) * 2
            dr.rectangle([W - 110 + k * 8, 80 - h, W - 106 + k * 8, 80], fill=(COL_RED if k == (i // 3) % 4 else COL_RED_DARK))
        frames.append(img)

    # Shared 64-colour palette keeps the animated GIF small and crisp.
    pal_src = base.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    p_frames = [frame.quantize(palette=pal_src, dither=Image.Dither.NONE) for frame in frames]

    gif_path = ASSETS / "pixel-terminal.gif"
    p_frames[0].save(
        gif_path,
        save_all=True,
        append_images=p_frames[1:],
        duration=[90] * len(p_frames),
        loop=0,
        optimize=True,
        disposal=1,
    )
    print(f"wrote {gif_path.relative_to(ROOT)} ({gif_path.stat().st_size:,} bytes, {len(p_frames)} frames)")


PROJECTS = [
    {
        "file": "project-unpacker.svg",
        "index": "01",
        "tag": "ANDROID UNPACKER",
        "title": "unpacker-by-fahad",
        "meta": "TERMUX + DESKTOP",
        "desc": [
            "DPT Shell unpacker + static APK restore, rebuild & sign. Detects the protection stack and",
            "unpacks DPT Shell, LSParanoid, 360 Jiagu/ArkShell, B2Al or PairipProtect — Termux + desktop.",
        ],
        "stack": ["Kotlin", "Python", "YARA", "Gradle", "Shell"],
        "url": "github.com/0xgf-18/unpacker-by-fahad",
        "href": "https://github.com/0xgf-18/unpacker-by-fahad",
    },
    {
        "file": "project-agent.svg",
        "index": "02",
        "tag": "RE KNOWLEDGE AGENT",
        "title": "AGent",
        "meta": "PYTHON 3.10+ / MIT",
        "desc": [
            "File-based, LLM-driven reverse-engineering knowledge-base custodian. Compiles write-ups",
            "into a provenance-tagged markdown wiki and renders an interactive knowledge graph.",
        ],
        "stack": ["Python", "JavaScript", "Markdown", "Knowledge Graph"],
        "url": "github.com/0xgf-18/AGent",
        "href": "https://github.com/0xgf-18/AGent",
    },
    {
        "file": "project-assignment-hub.svg",
        "index": "03",
        "tag": "SUPABASE WEB APP",
        "title": "assignment-hub",
        "meta": "LIVE ON GITHUB PAGES",
        "desc": [
            "Student assignment portal: students upload by roll number; teachers review, download by",
            "name/roll and message students. Static front end on GitHub Pages + Supabase auth, DB & storage.",
        ],
        "stack": ["JavaScript", "HTML", "CSS", "Supabase", "PostgreSQL"],
        "url": "github.com/0xgf-18/assignment-hub",
        "href": "https://github.com/0xgf-18/assignment-hub",
    },
    {
        "file": "project-preston-past-papers.svg",
        "index": "04",
        "tag": "STATIC PORTAL",
        "title": "preston-past-papers",
        "meta": "LIVE ON GITHUB PAGES",
        "desc": [
            "Preston University past-paper portal for six programs — BBA, BBA (IT), BBA (E), BBA (IT) Eve,",
            "BSCS and BSCS (E) — with subject/year listings and a free paper archive. HTML/CSS/JS.",
        ],
        "stack": ["HTML", "CSS", "JavaScript", "SEO"],
        "url": "github.com/0xgf-18/preston-past-papers",
        "href": "https://github.com/0xgf-18/preston-past-papers",
    },
    {
        "file": "project-fahadadminpanel.svg",
        "index": "05",
        "tag": "SINGLE-FILE ADMIN UI",
        "title": "Fahadadminpanel",
        "meta": "LIVE ON GITHUB PAGES",
        "desc": [
            "Single-file HTML admin panel on Firebase Realtime Database REST: bulk key generation,",
            "key editing, expiry and hardware-ID blocking, keys/bans/system views and an in-app guide.",
        ],
        "stack": ["HTML", "CSS", "JavaScript", "Firebase"],
        "url": "github.com/0xgf-18/Fahadadminpanel",
        "href": "https://github.com/0xgf-18/Fahadadminpanel",
    },
]


def project_card_svg(p: dict) -> str:
    width, height = 900, 126
    chips: list[str] = []
    cx = 28
    for tech in p["stack"]:
        # 10px mono with .6px tracking: estimate text width as 6.2px/char.
        w = int(len(tech) * 6.2 + 26)
        chips.append(
            f'<rect x="{cx}" y="95" width="{w}" height="19" rx="4" fill="#141920" stroke="#2A333E" stroke-width="1"/>'
            f'<circle cx="{cx + 9}" cy="104.5" r="1.6" fill="{RED}"/>'
            f'<text x="{cx + 16}" y="108.5" font-family="{MONO}" font-size="10" letter-spacing=".3" fill="#B8C2CC">{xml_escape(tech)}</text>'
        )
        cx += w + 7
    desc_lines = "\n".join(
        f'<text x="28" y="{73 + i * 16}" font-family="{MONO}" font-size="11.5" fill="{MUTED}">{xml_escape(line)}</text>'
        for i, line in enumerate(p["desc"])
    )
    title = xml_escape(p["title"])
    tag = xml_escape(p["tag"])
    meta = xml_escape(p["meta"])
    url = xml_escape(p["url"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{title} — {tag}">
  <title>{title} — {tag}</title>
  <defs>
    <clipPath id="pclip-{p["index"]}"><rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="9"/></clipPath>
    <radialGradient id="pglow-{p["index"]}" cx="100%" cy="0%" r="55%">
      <stop offset="0" stop-color="{RED}" stop-opacity=".10"/>
      <stop offset="1" stop-color="{RED}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#pclip-{p["index"]})">
    <rect width="{width}" height="{height}" fill="{PANEL}"/>
    <rect width="{width}" height="{height}" fill="url(#pglow-{p["index"]})"/>
    <path d="M0 0h900M0 0v126" stroke="#FFFFFF" stroke-opacity=".025"/>
    <rect x="0" y="14" width="3" height="98" fill="{RED}"/>
  </g>
  <rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="9" fill="none" stroke="{BORDER}"/>

  <text x="28" y="25" font-family="{MONO}" font-size="10" font-weight="700" letter-spacing="1.7" fill="{RED}">{p["index"]} <tspan fill="{FAINT}">//</tspan> {tag}</text>
  <text x="{width - 28}" y="25" text-anchor="end" font-family="{MONO}" font-size="9.5" letter-spacing="1.4" fill="{FAINT}">{meta}</text>
  <text x="28" y="50" font-family="{MONO}" font-size="21" font-weight="700" letter-spacing=".2" fill="{INK}">{title}</text>
  {desc_lines}
  {''.join(chips)}
  <text x="{width - 28}" y="108.5" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing=".2" fill="{INK}"><tspan fill="{RED}">→</tspan> {url}</text>
</svg>
"""


def write_projects() -> None:
    for p in PROJECTS:
        write(p["file"], project_card_svg(p))


def group_header_svg(key: str, title: str, items: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="30" viewBox="0 0 900 30" role="img" aria-label="{xml_escape(title)}: {xml_escape(items)}">
  <title>{xml_escape(title)}: {xml_escape(items)}</title>
  <rect x=".5" y=".5" width="899" height="29" rx="5" fill="#0D1116" stroke="{BORDER}"/>
  <rect x="0" y="5" width="2.5" height="20" rx="1" fill="{RED}"/>
  <text x="16" y="19" font-family="{MONO}" font-size="10.5" font-weight="700" letter-spacing="2" fill="{INK}">{xml_escape(title)}</text>
  <text x="884" y="19" text-anchor="end" font-family="{MONO}" font-size="9" letter-spacing="1.3" fill="{FAINT}">{xml_escape(items)}</text>
</svg>
"""


GROUPS = [
    ("group-languages.svg", "LANGUAGES", "C · C++ · PYTHON · C# · KOTLIN · JS · BASH"),
    ("group-frontend.svg", "FRONTEND DEVELOPMENT", "HTML5 · CSS3 · JAVASCRIPT"),
    ("group-backend.svg", "BACKEND DEVELOPMENT", "PYTHON AUTOMATION · SUPABASE · FIREBASE REST"),
    ("group-tools.svg", "TOOLS & PLATFORMS", "RE / ANDROID / GIT / CI / OS"),
    ("group-data.svg", "DATABASES & OTHER TECHNOLOGIES", "POSTGRESQL · SUPABASE · FIREBASE · MARKDOWN · YARA"),
]


def write_groups() -> None:
    for name, title, items in GROUPS:
        write(name, group_header_svg(name, title, items))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-gif", action="store_true")
    parser.add_argument("--calendar", action="store_true", help="also regenerate assets/calendar.svg via render_calendar.py")
    args = parser.parse_args()

    write_banner()
    write_labels()
    write_projects()
    write_groups()
    if not args.skip_gif:
        write_gif()
    if args.calendar:
        import render_calendar  # type: ignore
        render_calendar.render("0xgf-18", ASSETS / "calendar.svg")


if __name__ == "__main__":
    main()

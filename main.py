#!/usr/bin/env python3
"""Draw one page of world news for Friday 27 November 2026.

A single 1024x1024 newspaper page, drawn with Pillow only. No network,
no clock, no randomness: the same run always writes the same bytes.

Stories were checked against AP, Reuters and BBC reporting of the day.
The program writes entry.png to MAKEFUN_OUTPUT_DIR (or /output) and also
to assets/entry.png next to this file, so a local run leaves the image
in the repository.
"""

import hashlib
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (25, 23, 19)
RED = (163, 22, 33)
BLUE = (31, 58, 95)
GREY = (110, 104, 90)
LIGHT_LINE = (190, 182, 160)
FILE_NAME = "entry.png"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


SERIF = "DejaVuSerif-Bold.ttf"
SERIF_REG = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"


def root_dir() -> Path:
    return Path(__file__).resolve().parent


def target_dir() -> Path:
    """Grader output dir: /output unless MAKEFUN_OUTPUT_DIR says otherwise."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if chosen:
        return Path(chosen)
    return Path("/output")


def wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int):
    """Greedy word wrap; returns a list of lines that fit in width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def put_lines(draw, lines, font, x, y, step, fill=INK):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += step
    return y


def rule(draw, x0, x1, y, thick=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=thick)


def kicker(draw, text, x, y, size=15):
    font = load_font(SANS_BOLD, size)
    draw.text((x, y), text, font=font, fill=RED)
    return y + size + 8


def headline(draw, text, font, x, y, width, step):
    lines = wrap(draw, text, font, width)
    return put_lines(draw, lines, font, x, y, step)


def body(draw, text, font, x, y, width, step):
    lines = wrap(draw, text, font, width)
    return put_lines(draw, lines, font, x, y, step)


def draw_lead_art(draw, x0, y0, x1, y1):
    """Dusk over a Kuwaiti industrial site: drone, towers, blast."""
    # Sky bands, deep navy down to a burnt horizon.
    bands = [(18, 28, 58), (38, 52, 96), (96, 62, 78), (196, 96, 52),
             (232, 148, 66)]
    n = len(bands)
    for i, colour in enumerate(bands):
        top = y0 + (y1 - y0) * i // n
        bot = y0 + (y1 - y0) * (i + 1) // n
        draw.rectangle([x0, top, x1, bot], fill=colour)
    # Low sun.
    cx, cy, r = x0 + 70, y0 + 58, 26
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 214, 130))
    # Ground.
    gy = y1 - 52
    draw.rectangle([x0, gy, x1, y1], fill=(24, 22, 20))
    # Facility towers and tanks.
    for tx, tw, th in [(x0 + 30, 26, 74), (x0 + 66, 20, 96), (x0 + 96, 30, 60)]:
        draw.rectangle([tx, gy - th, tx + tw, gy], fill=(46, 44, 42))
        draw.rectangle([tx - 3, gy - th - 10, tx + tw + 3, gy - th], fill=(46, 44, 42))
    draw.ellipse([x1 - 120, gy - 44, x1 - 52, gy], fill=(52, 50, 48))
    draw.ellipse([x1 - 118, gy - 40, x1 - 54, gy - 4], fill=(70, 68, 64))
    # Blast burst above the plant.
    bx, by = x0 + 190, gy - 84
    for rr, colour in [(46, (250, 196, 80)), (34, (240, 128, 40)),
                       (22, (250, 226, 140))]:
        pts = []
        for k in range(12):
            ang = 3.14159 * k / 6
            rad = rr if k % 2 == 0 else rr * 0.55
            pts.append((bx + rad * __import__("math").cos(ang),
                        by + rad * __import__("math").sin(ang)))
        draw.polygon(pts, fill=colour)
    # Smoke puffs.
    for sx, sy, sr in [(bx - 52, by - 34, 16), (bx - 30, by - 52, 20),
                       (bx + 44, by - 44, 14)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 112, 100))
    # Drone silhouette, upper right.
    dx, dy = x1 - 84, y0 + 46
    draw.ellipse([dx - 22, dy - 7, dx + 22, dy + 7], fill=(12, 12, 14))
    for ox in (-34, 34):
        draw.line([(dx + ox - 12, dy - 12), (dx + ox + 12, dy - 12)],
                  fill=(12, 12, 14), width=3)
        draw.ellipse([dx + ox - 5, dy - 16, dx + ox + 5, dy - 8],
                     fill=(12, 12, 14))
    draw.line([(dx, dy + 7), (dx, dy + 22)], fill=(12, 12, 14), width=3)
    # Caption inside the art.
    cap = load_font(SANS, 13)
    draw.text((x0 + 10, y1 - 24), "A drone strike on a Kuwaiti site, Thursday",
              font=cap, fill=(235, 228, 210))


def draw_icon_bars(draw, x, y, s=1.0):
    """Rising bars with a red tag: trade and tariffs."""
    base = y + 44
    heights = [16, 26, 38]
    for i, h in enumerate(heights):
        bx = x + i * 26
        draw.rectangle([bx, base - h, bx + 18, base], fill=BLUE)
    draw.line([(x - 4, base - 46), (x + 78, base - 46)], fill=RED, width=3)
    draw.polygon([(x + 78, base - 52), (x + 78, base - 40), (x + 88, base - 46)],
                 fill=RED)


def draw_icon_flags(draw, x, y):
    """Two small flags on poles: diplomacy."""
    for fx, colour in [(x, (31, 58, 95)), (x + 40, (163, 22, 33))]:
        draw.line([(fx, y), (fx, y + 44)], fill=INK, width=3)
        draw.polygon([(fx, y), (fx + 30, y + 7), (fx, y + 15)], fill=colour)


def draw_icon_bank(draw, x, y):
    """A bank front: pediment, columns, base."""
    draw.polygon([(x, y + 14), (x + 44, y), (x + 88, y + 14)], fill=BLUE)
    for i in range(3):
        cx = x + 10 + i * 30
        draw.rectangle([cx, y + 18, cx + 12, y + 46], fill=BLUE)
    draw.rectangle([x, y + 48, x + 88, y + 54], fill=BLUE)


def draw_icon_ballot(draw, x, y):
    """A ballot box with a tick: an election count."""
    draw.rectangle([x, y + 12, x + 52, y + 54], fill=(236, 228, 208),
                   outline=INK, width=2)
    draw.line([(x + 12, y + 12), (x + 40, y + 12)], fill=INK, width=3)
    draw.line([(x + 58, y + 20), (x + 66, y + 30), (x + 82, y + 6)],
              fill=RED, width=4)
    draw.rectangle([x + 8, y + 34, x + 22, y + 46], fill=BLUE)
    draw.rectangle([x + 28, y + 34, x + 42, y + 46], fill=GREY)


def paint_page() -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    mx = 36
    right = W - mx

    # ---- Masthead ----
    title_font = load_font(SERIF, 62)
    title = "THE WORLD TODAY"
    tw = draw.textlength(title, font=title_font)
    draw.text(((W - tw) / 2, 18), title, font=title_font, fill=INK)
    rule(draw, mx, right, 96, 3)
    rule(draw, mx, right, 102, 1)
    meta_font = load_font(SANS_BOLD, 15)
    draw.text((mx, 110), "FRIDAY, 27 NOVEMBER 2026", font=meta_font, fill=INK)
    mid = "ONE-PAGE WORLD NEWS"
    mw = draw.textlength(mid, font=meta_font)
    draw.text(((W - mw) / 2, 110), mid, font=meta_font, fill=GREY)
    num = "No. 331"
    nw = draw.textlength(num, font=meta_font)
    draw.text((right - nw, 110), num, font=meta_font, fill=INK)

    # ---- Lead story ----
    y = 140
    y = kicker(draw, "MIDDLE EAST  ·  KUWAIT", mx, y, 15)
    lead_head = load_font(SERIF, 37)
    y = headline(draw, "TWO ITALIANS KILLED IN DRONE STRIKE ON KUWAIT PLANT",
                 lead_head, mx, y, 560, 44)
    lead_body = load_font(SANS, 17)
    y = body(draw,
             "A drone strike on a facility in Kuwait on Thursday killed two "
             "Italian defence technicians, Kuwaiti and Italian officials said, "
             "blaming Iran. Tehran denies any role. The men worked for "
             "Rheinmetall Italia, maintaining Skyguard air-defence equipment "
             "at the site.",
             lead_body, mx, y + 6, 560, 24)
    draw_lead_art(draw, 616, 140, right, 428)
    rule(draw, mx, right, 444, 2)

    # ---- Row two: trade and diplomacy ----
    col_w = (right - mx - 24) // 2
    text_w = col_w - 110
    y0 = 460
    # Trade, left.
    x = mx
    yy = kicker(draw, "TRADE", x, y0, 14)
    yy = headline(draw, "ALLIES REJECT U.S. TARIFF CASE",
                  load_font(SERIF, 23), x, yy, col_w, 28)
    yy = body(draw,
              "China, Japan and other trading partners rejected Washington's "
              "justification for new tariffs on 14 economies. Brussels "
              "dismissed the excess-capacity claim as a 15% duty on EU goods "
              "was proposed.",
              load_font(SANS, 15), x, yy + 4, text_w, 21)
    draw_icon_bars(draw, x + col_w - 96, y0 + 84)
    # Diplomacy, right.
    x = mx + col_w + 24
    yy = kicker(draw, "DIPLOMACY", x, y0, 14)
    yy = headline(draw, "TRUMP URGES PUTIN TO END WAR",
                  load_font(SERIF, 23), x, yy, col_w, 28)
    yy = body(draw,
              "President Trump said he urged Vladimir Putin to end military "
              "aggression across Europe during their meeting in Shenzhen last "
              "week, as Kyiv warned of a new mass Russian strike.",
              load_font(SANS, 15), x, yy + 4, text_w, 21)
    draw_icon_flags(draw, x + col_w - 96, y0 + 84)
    draw.line([(mx + col_w + 12, y0), (mx + col_w + 12, y0 + 168)],
              fill=LIGHT_LINE, width=1)
    rule(draw, mx, right, 644, 2)

    # ---- Row three: Europe and the Pacific ----
    y0 = 660
    x = mx
    yy = kicker(draw, "EUROPE", x, y0, 14)
    yy = headline(draw, "DE COS TO LEAD CENTRAL BANK",
                  load_font(SERIF, 23), x, yy, col_w, 28)
    yy = body(draw,
              "European leaders chose Pablo Hernández de Cos, the former "
              "governor of Spain's central bank, to succeed Christine Lagarde "
              "as president of the European Central Bank on 7 February.",
              load_font(SANS, 15), x, yy + 4, text_w, 21)
    draw_icon_bank(draw, x + col_w - 96, y0 + 84)
    x = mx + col_w + 24
    yy = kicker(draw, "PACIFIC", x, y0, 14)
    yy = headline(draw, "NEW ZEALAND VOTE LEAVES HUNG PARLIAMENT",
                  load_font(SERIF, 23), x, yy, col_w, 28)
    yy = body(draw,
              "The official count stripped the coalition of its majority: "
              "National fell to 40 seats, leaving Luxon one seat short and "
              "the Opportunity Party holding the balance.",
              load_font(SANS, 15), x, yy + 4, text_w, 21)
    draw_icon_ballot(draw, x + col_w - 96, y0 + 84)
    draw.line([(mx + col_w + 12, y0), (mx + col_w + 12, y0 + 168)],
              fill=LIGHT_LINE, width=1)
    rule(draw, mx, right, 844, 2)

    # ---- Bottom band: briefs ----
    y0 = 860
    draw.text((mx, y0), "ALSO IN THE NEWS", font=load_font(SANS_BOLD, 14),
              fill=RED)
    bw = (right - mx - 48) // 3
    briefs = [
        ("EBOLA IN CONGO TOPS 12,000 CASES",
         "12,021 cases and 5,904 deaths as fighting disrupts aid, "
         "government data show."),
        ("SANOFI SEALS $41BN INSMED DEAL",
         "The French drugmaker signed the year's biggest biopharma buyout."),
        ("SPACEX CLEARED FOR 1M SATELLITES",
         "The FCC authorised a million-satellite fleet to build AI data "
         "centres in space."),
    ]
    for i, (head, text) in enumerate(briefs):
        x = mx + i * (bw + 24)
        yy = headline(draw, head, load_font(SANS_BOLD, 15), x, y0 + 26, bw, 19)
        body(draw, text, load_font(SANS, 13), x, yy + 2, bw, 17)
    rule(draw, mx, right, 972, 2)
    foot = load_font(SANS, 12)
    draw.text((mx, 982),
              "Hamas weighs its reply to Israeli strikes in Gaza  ·  North Korea halts "
              "some military aid to Russia  ·  Bitcoin holds $60,000 as ETF outflows "
              "hit a record",
              font=foot, fill=GREY)
    draw.text((mx, 1002), "Sources: AP · Reuters · BBC · The Guardian",
              font=foot, fill=GREY)

    return img


def save_bytes(data: bytes, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / FILE_NAME
    path.write_bytes(data)
    return path


def run() -> int:
    from io import BytesIO
    buf = BytesIO()
    paint_page().save(buf, format="PNG")
    data = buf.getvalue()
    out = save_bytes(data, target_dir())
    local = save_bytes(data, root_dir() / "assets")
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {out} ({len(data)} bytes)")
    print(f"also {local}")
    print(f"sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())

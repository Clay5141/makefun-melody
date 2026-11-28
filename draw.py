#!/usr/bin/env python3
"""Render the SYMPHONY 'Your Melody' card as entry.png (1024x1024).

Melody derivation (public SYMPHONY recipe, symphony-opus.pages.dev/melody.js):
  addr20 = keccak256(solana_pubkey_bytes)[0:20]
  h      = keccak256(addr20)
  SCALE  = C-major pentatonic [C4, D4, E4, G4, A4, C5, D5, E5, G5, A5]
  note i = SCALE[h[i] mod 10]
  rhythm = 0.5 beat if h[8+i] even else 1 beat; 1 beat = 0.45 s
Our wallet: Solana y7KFSU31UVQyp1PWbDYScbgaMqSDNG8EvhuvQwFCknj
  -> addr20 = 0x3249558c3b7343c52e4b825566005f585a4a9dfd
  -> notes  = A4, D5, E5, C5, D5, E5, E4, C5
  -> beats  = 0.5, 0.5, 1.0, 1.0, 1.0, 0.5, 1.0, 0.5
  -> pad chord selector h[16] mod 4 = 3 -> C major [48, 52, 55]
Verified with ~/workspace/makefun/melody-derive.py (pure-Python keccak-256,
known test vector keccak256(b'') passed).

Honesty note: we are NOT registered for SYMPHONY Prelude (registration needs
the user's Binance Agent ID + a BNB-chain wallet connect, a user gate), so we
hold no Prelude Pass tokenId and there is no Melody No. to show. The Melody
No. line is rendered honestly as "Melody No. -" with a caption saying so.
No Pass number is invented anywhere in this image.

Deterministic: no timestamps, no randomness; repeated runs are byte-identical.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- melody data (verified derivation, see module docstring) ---
NOTES = ["A4", "D5", "E5", "C5", "D5", "E5", "E4", "C5"]
BEATS = [0.5, 0.5, 1.0, 1.0, 1.0, 0.5, 1.0, 0.5]
DERIVED_ADDR = "0x3249558c3b7343c52e4b825566005f585a4a9dfd"
WALLET = "y7KFSU31UVQyp1PWbDYScbgaMqSDNG8EvhuvQwFCknj"

# --- palette ---
PAPER = (253, 251, 246)
INK = (26, 32, 54)          # deep navy, near-black for notation
GOLD = (176, 141, 60)
SOFT = (90, 96, 116)        # grey-blue for secondary text
STAFF = (60, 66, 90)
RULE = (200, 190, 160)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_MONO = lambda s: font("DejaVuSansMono.ttf", s)


def text_center(draw, cx, y, s, fnt, fill):
    """Draw text centred on cx, top at y; return its height."""
    box = draw.textbbox((0, 0), s, font=fnt)
    w = box[2] - box[0]
    draw.text((cx - w / 2 - box[0], y), s, font=fnt, fill=fill)
    return box[3] - box[1]


def text_left(draw, x, y, s, fnt, fill):
    draw.text((x, y), s, font=fnt, fill=fill)


# Diatonic step index: C=0, D=1, E=2, F=3, G=4, A=5, B=6; index = octave*7 + step.
STEP = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}


def diatonic(note):
    return int(note[1]) * 7 + STEP[note[0]]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- frame: double border ----
    d.rectangle([26, 26, W - 27, H - 27], outline=INK, width=3)
    d.rectangle([38, 38, W - 39, H - 39], outline=GOLD, width=1)

    # ---- header ----
    text_center(d, W // 2, 74, "S Y M P H O N Y", F_SANS_B(34), GOLD)
    d.line([(W // 2 - 130, 132), (W // 2 + 130, 132)], fill=RULE, width=2)
    text_center(d, W // 2, 150, "Your Melody", F_SERIF_B(76), INK)
    text_center(d, W // 2, 244, "Prelude Notes  ·  C-major pentatonic scale",
                F_SANS(25), SOFT)
    text_center(d, W // 2, 284, "1 beat = 0.45 s  ·  8 notes",
                F_SANS_B(24), INK)

    # ---- staff ----
    staff_top = 386
    gap = 22                      # line spacing; one diatonic step = gap/2
    staff_left, staff_right = 96, 928
    for i in range(5):
        y = staff_top + i * gap
        d.line([(staff_left, y), (staff_right, y)], fill=STAFF, width=2)
    # final barline
    d.line([(staff_right, staff_top), (staff_right, staff_top + 4 * gap)],
           fill=STAFF, width=3)
    # treble clef: Noto Music (SMuFL music font) U+1D11E — a real G-clef.
    # (DejaVu Sans renders this codepoint as a hollow tofu box; do not use it.)
    # Glyph bbox at size 150 sits ~9..189px below the draw origin; centre it
    # on the staff middle (staff_top + 2*gap).
    clef = font("NotoMusic-Regular.ttf", 150)
    d.text((102, staff_top + 2 * gap - 99), "\U0001d11e", font=clef, fill=INK)

    # pitch: E4 (diatonic 30) sits on the bottom line.
    bottom_line_y = staff_top + 4 * gap
    e4 = diatonic("E4")

    def note_y(note):
        return bottom_line_y - (diatonic(note) - e4) * (gap // 2)

    x0, x_step = 268, 88
    for i, (note, beats) in enumerate(zip(NOTES, BEATS)):
        cx = x0 + i * x_step
        cy = note_y(note)
        # note head: filled ellipse tilted -20 deg, like real notation
        rx = 17
        head = Image.new("RGBA", (40, 28), (0, 0, 0, 0))
        hd = ImageDraw.Draw(head)
        hd.ellipse([2, 2, 38, 26], fill=INK + (255,))
        head = head.rotate(20, resample=Image.BICUBIC, center=(20, 14))
        img.paste(head, (cx - 20, cy - 14), head)
        # stem up
        d.line([(cx + rx - 2, cy - 4), (cx + rx - 2, cy - 74)],
               fill=INK, width=4)
        if beats == 0.5:
            # quaver flag: slim curved pennant from the stem top
            d.polygon([(cx + rx - 2, cy - 74), (cx + rx + 20, cy - 60),
                       (cx + rx + 15, cy - 47), (cx + rx - 2, cy - 57)],
                      fill=INK)
        # note name + beat value under the staff
        text_center(d, cx, 512, note, F_SANS_B(30), INK)
        beat_txt = "½ beat" if beats == 0.5 else "1 beat"
        text_center(d, cx, 550, beat_txt, F_SANS(21), SOFT)

    # ---- divider ----
    d.line([(120, 612), (W - 120, 612)], fill=RULE, width=2)

    # ---- Melody No. (honest: no pass minted yet) ----
    text_center(d, W // 2, 648, "Melody No.  —", F_SERIF_B(52), INK)
    text_center(d, W // 2, 724,
                "Prelude Pass not yet minted — melody derived from our",
                F_SANS(23), SOFT)
    text_center(d, W // 2, 756,
                "wallet via the public SYMPHONY recipe",
                F_SANS(23), SOFT)

    # ---- provenance ----
    text_center(d, W // 2, 812,
                "Derived address  " + DERIVED_ADDR[:10] + "…" + DERIVED_ADDR[-6:],
                F_MONO(21), SOFT)
    text_center(d, W // 2, 846,
                "Solana wallet  " + WALLET[:10] + "…" + WALLET[-6:],
                F_MONO(21), SOFT)
    text_center(d, W // 2, 884, "Pad chord: C major  (C – E – G)",
                F_SANS(22), SOFT)

    # ---- footer ----
    text_center(d, W // 2, 946, "keccak-256  ·  symphony-opus.pages.dev/melody.js",
                F_SANS(19), SOFT)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()

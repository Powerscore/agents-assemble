"""Draw demo.gif: an illustration of a voice call with the commander in Herdr.

Only the commander's terminal is on screen; the other sessions are in the sidebar.
All sessions and text are made up. Needs Pillow and Windows fonts.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG, SIDE, LINE, SELECT = "#1b1c20", "#111215", "#53565e", "#2a2c33"
TEXT, DIM, WHITE = "#b9bcc4", "#737782", "#f2f3f5"
ORANGE, GREEN, YELLOW, PURPLE = "#d97757", "#7ccf8a", "#e5c07b", "#a78bfa"


def font(name, size):
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


MONO, SYMBOL = font("CascadiaMono.ttf", 16), font("seguisym.ttf", 15)
UI, UI_SMALL = font("segoeui.ttf", 16), font("segoeui.ttf", 14)
CAPTION, WHO = font("segoeui.ttf", 28), font("segoeuib.ttf", 15)
CHAR = MONO.getlength("m")


def write(d, x, y, text, color=TEXT, f=MONO):
    if f is not MONO:
        d.text((x, y), text, font=f, fill=color)
        return
    for c in text:
        symbol = c in "✔✓✻"
        d.text((x, y + (-1 if symbol else 0)), c, font=SYMBOL if symbol else f, fill=color)
        x += CHAR


def wrap(text, width):
    lines = [""]
    for word in text.split():
        if lines[-1] and len(lines[-1]) + len(word) + 1 > width:
            lines.append("")
        lines[-1] += (" " if lines[-1] else "") + word
    return lines


def claude_icon(d, x, y):
    d.rectangle((x + 2, y, x + 14, y + 9), fill=ORANGE)
    d.rectangle((x, y + 3, x + 16, y + 6), fill=ORANGE)
    for leg in (3, 6, 10, 13):
        d.line((x + leg, y + 9, x + leg, y + 12), fill=ORANGE)
    for eye in (5, 11):
        d.line((x + eye, y + 2, x + eye, y + 4), fill=SIDE)


def sidebar(d, s, tick):
    d.rectangle((0, 120, 250, H), fill=SIDE)
    d.rounded_rectangle((8, 128, 242, 160), radius=8, fill="#1d1e23")
    write(d, 20, 133, "Search or run", DIM, UI)
    write(d, 146, 135, "Ctrl+Shift+P", DIM, UI_SMALL)
    write(d, 16, 174, "Spaces", DIM, UI_SMALL)
    spaces = [("commander", "#b39ddb"), ("paper", "#e5c07b"), ("website", "#8ab4f8"),
              ("game", "#a5c98a")]
    for i, (name, color) in enumerate(spaces):
        y = 200 + i * 36
        if name == "commander":
            d.rounded_rectangle((6, y - 4, 244, y + 28), radius=7, fill=SELECT)
        d.rounded_rectangle((18, y + 7, 28, y + 17), radius=3, fill=color)
        write(d, 44, y + 1, name, WHITE if name == "commander" else TEXT, UI)

    d.line((0, 420, 250, 420), fill="#26272d")
    working = ["commander", "game"] + (["paper"] if s["paper_working"] else [])
    write(d, 16, 434, "Agents  4", DIM, UI_SMALL)
    write(d, 16, 466, f"Working  {len(working)}", YELLOW, UI_SMALL)
    y = 494
    for name in working:
        if name == "paper":
            d.rounded_rectangle((6, y - 6, 244, y + 26), radius=7, fill="#2d2a22")
        claude_icon(d, 16, y + 4)
        write(d, 44, y - 1, name, WHITE, UI)
        start = tick * 60 % 360
        d.arc((220, y + 3, 234, y + 17), start, start + 270, fill=YELLOW, width=2)
        y += 36
    write(d, 16, y + 4, f"Idle  {4 - len(working)}", DIM, UI_SMALL)
    write(d, 228, y + 2, "›", DIM, UI)


def terminal(d, s):
    """The commander's Claude Code session, the only one on screen."""
    d.rectangle((250, 120, W, 164), fill=SIDE)
    d.rounded_rectangle((262, 128, 420, 172), radius=10, fill=BG)
    claude_icon(d, 276, 140)
    write(d, 302, 135, "Claude Code", WHITE, UI)
    write(d, 396, 134, "×", DIM, UI)
    write(d, 436, 132, "+", DIM, UI)
    write(d, 1060, 135, "illustration, made-up data", DIM, UI_SMALL)
    d.rectangle((250, 164, W, H), fill=BG)
    claude_icon(d, 268, 178)
    write(d, 294, 173, "Claude Code", WHITE, UI)
    write(d, 398, 173, "~/commander", DIM, UI)

    cols = int((W - 290) / CHAR)
    rows = []
    for kind, text in s["log"]:
        text = {"you": "User (voice): ", "voice": "Claude (voice): ", "tool": "  "}[kind] + text
        for i, line in enumerate(wrap(text, cols)):
            indent = "  " if kind == "tool" and i == 0 else ""
            rows.append((indent + line, {"you": WHITE, "voice": TEXT, "tool": DIM}[kind], kind))
        rows.append(None)
    y = 212
    for row in rows[-17:]:
        if row:
            line, color, kind = row
            if kind == "you":
                d.rectangle((262, y - 2, W - 12, y + 21), fill=SELECT)
            write(d, 270, y, line, color)
        y += 22
    for edge in (604, 640):
        d.line((262, edge, W - 12, edge), fill=LINE)
    write(d, 270, 612, "❯", WHITE)
    d.rectangle((270 + CHAR * 2, 613, 270 + CHAR * 3, 632), fill=DIM)
    write(d, 290, 652, "»", YELLOW)
    write(d, 310, 652, "auto mode on", YELLOW)
    write(d, 310 + CHAR * 13, 652, "(shift+tab to cycle)", DIM)
    write(d, 290, 678, "✔", PURPLE)
    state = "speaking" if s["caption"][0] == "COMMANDER" else "listening"
    write(d, 310, 678, "Call", WHITE)
    write(d, 310 + CHAR * 5, 678, f"· {state} · ctrl+x m to mute · ctrl+x h to hang up", DIM)


def frame(s, tick):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    sidebar(d, s, tick)
    terminal(d, s)

    d.rectangle((0, 0, W, 119), fill="#0b0c0f")
    who, said = s["caption"]
    color = PURPLE if who == "COMMANDER" else GREEN
    d.rectangle((0, 116, W, 119), fill=color)
    d.rounded_rectangle((24, 39, 176, 81), radius=21, fill=color)
    d.text((100, 60), who, font=WHO, fill="#0b0c0f", anchor="mm")
    for i, h in enumerate((10, 22, 34, 18, 28, 12)):
        h = h if (i + tick) % 3 else h // 2
        d.rounded_rectangle((196 + i * 10, 60 - h / 2, 201 + i * 10, 60 + h / 2), radius=2, fill=color)
    lines = wrap(said, 68)
    for i, line in enumerate(lines):
        d.text((276, 60 + (i - (len(lines) - 1) / 2) * 36), line, font=CAPTION, fill=WHITE, anchor="lm")
    return im


frames, times = [], []
s = {"log": [], "paper_working": False, "caption": ("YOU", "")}


def hold(ms):
    for _ in range(max(1, ms // 200)):
        frames.append(frame(s, len(frames)))
        times.append(200)


def speak(who, text, ms):
    words = text.split()
    for i in range(2, len(words) + 2, 2):
        s["caption"] = (who, " ".join(words[:i]))
        frames.append(frame(s, len(frames)))
        times.append(220)
    hold(ms)


def ask(text):
    speak("YOU", text, 500)
    s["log"].append(("you", text))
    hold(400)


def run():
    s["log"].append(("tool", "Ran 1 shell command"))
    hold(800)


def answer(text, ms=1800):
    s["log"].append(("voice", text))
    speak("COMMANDER", text, ms)


ask("What's open?")
run()
answer("The game one is working. The paper and website ones are idle.")
ask("What did the website one do?")
run()
answer("It fixed the menu on phones, and all 18 tests pass.")
ask("Tell the paper one to shorten the abstract.")
run()
s["paper_working"] = True
answer("Sent. The paper one is working on it.", 2500)
s["paper_working"] = False
hold(800)
answer("The paper one is done. The abstract went from 248 words to 152.", 3500)

palette = frames[-1].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
out = Path(__file__).with_name("demo.gif")
frames[0].save(out, save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=True)
print(len(frames), "frames,", sum(times) / 1000, "s,", out.stat().st_size // 1024, "KB")

#!/usr/bin/env python3
"""Render the README's lead GIF: a request, then spec, code, tests, "Ship it", done.

One thing on screen at a time, a few big words, the order told by movement. The request,
the number of passed tests and the order of the steps come from two real sessions (Claude
Haiku 5.5, v1.9.0, 2026-12-23), one in English and one in Traditional Chinese.

Needs Pillow and a Chrome or Chromium binary (not framework dependencies); for the
Chinese one also a Traditional Chinese font (Noto Sans TC, JhengHei, PingFang).

Regenerate:  python demo/render_request_gif.py [output dir]
Output:      docs/assets/request-demo.gif  docs/assets/request-demo-zh.gif
"""
import html
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CHROME = os.environ.get("CHROME") or next(
    (p for p in map(shutil.which, ("chromium", "google-chrome", "chrome", "chromium-browser")) if p),
    "/opt/pw-browsers/chromium",
)
W, H, SCALE = 820, 400, 2
COLOURS = ("#ffffff", "#2ecc7a", "#0d1f18", "#8fd3b0", "#c9d6cf", "#8250df", "#e08a3c")

EN = dict(lang="en", out="request-demo.gif", ask="Add priorities to the todo list",
          words=("Spec", "Code", "Tests"), tests=7, ship="Ship it", done="Committed")
ZH = dict(lang="zh-Hant", out="request-demo-zh.gif", ask="幫待辦清單加上優先順序",
          words=("規格", "程式", "測試"), tests=6, ship="出貨", done="已提交")

CSS = """
*{box-sizing:border-box;margin:0}
body{width:820px;height:400px;overflow:hidden;position:relative;background:#0d1f18;color:#fff;
 font-family:Inter,"Segoe UI","Noto Sans TC","Microsoft JhengHei","PingFang TC",sans-serif}
.mid{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}
.ask{background:#fff;color:#0d1f18;font-size:38px;font-weight:600;line-height:92px;height:92px;padding:0 40px;border-radius:30px;border-bottom-right-radius:8px;white-space:nowrap}
.cur{display:inline-block;width:3px;height:40px;background:#2ecc7a;vertical-align:-7px;margin-left:5px}
.step{gap:56px}
.pic{width:190px;height:210px;position:relative}
.word{font-size:84px;font-weight:700;letter-spacing:-.02em;line-height:1;min-width:250px}
.page{position:absolute;inset:0 18px;background:#fff;border-radius:14px;padding:34px 24px}
.page i{display:block;height:11px;border-radius:6px;background:#c9d6cf;margin-bottom:17px}
.page i:first-child{background:#2ecc7a;height:15px}
.code i{display:block;height:15px;border-radius:8px;margin-bottom:17px}
.code{position:absolute;inset:14px 0}
.num{position:absolute;inset:0;font-size:190px;font-weight:700;line-height:205px;text-align:center;letter-spacing:-.05em}
.dots{position:absolute;left:0;right:0;bottom:30px;display:flex;justify-content:center;gap:12px}
.dots i{width:10px;height:10px;border-radius:5px;background:#33483e}.dots i.on{background:#2ecc7a}
.ship{background:#2ecc7a;color:#0d1f18;font-size:54px;font-weight:700;line-height:112px;height:112px;padding:0 64px;border-radius:56px}
.fill{position:absolute;left:410px;top:200px;border-radius:50%;background:#2ecc7a;transform:translate(-50%,-50%)}
.done{color:#0d1f18;font-size:84px;font-weight:700;gap:32px;letter-spacing:-.02em}
"""
PAGE = (60, 100, 82, 100, 64)
CODE = ((0, 150, "#8250df"), (28, 150, "#ffffff"), (28, 104, "#2ecc7a"), (56, 120, "#ffffff"), (28, 140, "#e08a3c"), (0, 70, "#8250df"))
TICK = '<svg width="{0}" height="{0}" viewBox="0 0 24 24" fill="none"><path d="M4 12.5l5.2 5.2L20 7" stroke="{1}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="24" stroke-dashoffset="{2}"/></svg>'


def ease(p):
    return 1 - (1 - p) ** 3


def page(s, body, dots=None):
    row = "" if dots is None else '<div class="dots">' + "".join(f'<i class="{"on" if i <= dots else ""}"></i>' for i in range(3)) + "</div>"
    return f'<!doctype html><html lang="{s["lang"]}"><meta charset="utf-8"><style>{CSS}</style><body>{body}{row}</body></html>'


def ask(s, typed, out=0.0):
    n = round(len(s["ask"]) * typed)
    text = html.escape(s["ask"][:n]) + ("<i class=cur></i>" if not out else "")
    return page(s, f'<div class="mid" style="transform:translateX({-ease(out) * 900:.0f}px)"><div class="ask">{text}</div></div>')


def step(s, k, drawn, x=0.0):
    """Step k with its picture drawn from 0 to 1; x shifts it sideways."""
    if k == 0:
        pic = '<div class="page">' + "".join(
            f'<i style="width:{w * min(1, max(0, drawn * 5 - i)):.0f}%"></i>' for i, w in enumerate(PAGE)) + "</div>"
    elif k == 1:
        pic = '<div class="code">' + "".join(
            f'<i style="margin-left:{m}px;width:{w * min(1, max(0, drawn * 6 - i)):.0f}px;background:{c}"></i>' for i, (m, w, c) in enumerate(CODE)) + "</div>"
    else:
        n = max(1, round(drawn * s["tests"]))
        pic = f'<div class="num" style="color:{"#2ecc7a" if drawn == 1 else "#ffffff"}">{n}</div>'
    return page(s, f'<div class="mid step" style="transform:translateX({x:.0f}px)"><div class="pic">{pic}</div><div class="word">{s["words"][k]}</div></div>', k)


def ship(s, size):
    return page(s, f'<div class="mid" style="transform:scale({size:.3f})"><div class="ship">{s["ship"]}</div></div>')


def done(s, grow, tick):
    text = f'<div class="mid done">{TICK.format(104, "#0d1f18", round(24 * (1 - tick), 1))}{s["done"]}</div>' if tick else ""
    return page(s, f'<div class="fill" style="width:{grow * 960:.0f}px;height:{grow * 960:.0f}px"></div>{text}')


def story(s):
    f = [(ask(s, i / 10), 70) for i in range(1, 11)] + [(ask(s, 1), 1000)]
    f += [(ask(s, 1, p), 40) for p in (.15, .4, .7)]
    for k in range(3):
        f += [(step(s, k, .01, 820 * (1 - ease(p))), 40) for p in (.2, .45, .7, 1)]
        ticks = s["tests"] if k == 2 else 8
        f += [(step(s, k, i / ticks), 110 if k == 2 else 60) for i in range(1, ticks + 1)]
        f += [(step(s, k, 1), 900 if k == 2 else 550)]
        f += [(step(s, k, 1, -820 * p * p), 40) for p in (.4, .75)]
    f += [(ship(s, z), 40) for z in (.6, .85, 1.04)] + [(ship(s, 1), 900), (ship(s, .92), 110), (ship(s, 1), 70)]
    f += [(done(s, g, 0), 40) for g in (.3, .6, 1)] + [(done(s, 1, t), 60) for t in (.35, .7)] + [(done(s, 1, 1), 2200)]
    return f


def shoot(job):
    source, target = job
    page_file = target.with_suffix(".html")
    page_file.write_text(source, encoding="utf-8")
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        "--disable-background-networking", f"--user-data-dir={profile}",
                        f"--force-device-scale-factor={SCALE}", f"--window-size={W},{H}",
                        f"--screenshot={target}", page_file.as_uri()], check=True, capture_output=True, timeout=50)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "assets"
    out.mkdir(parents=True, exist_ok=True)
    palette = Image.new("RGB", (W * SCALE, H * SCALE), COLOURS[2])
    for n, colour in enumerate(COLOURS):  # flat colours, and the steps between each and the background for smooth edges
        for m in range(16):
            mix = tuple(round(a + (b - a) * m / 15) for a, b in zip(*(bytes.fromhex(c[1:]) for c in (COLOURS[2], colour))))
            palette.paste(mix, (m * 100, n * 100, m * 100 + 100, n * 100 + 100))
    palette = palette.quantize(128)
    with tempfile.TemporaryDirectory() as tmp:
        for s in (EN, ZH):
            frames = story(s)
            files = [Path(tmp) / f"{s['lang']}-{i:03}.png" for i in range(len(frames))]
            with ThreadPoolExecutor(4) as pool:
                list(pool.map(shoot, [(src, f) for (src, _), f in zip(frames, files)]))
            shots = [Image.open(f).convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE) for f in files]
            shots[0].save(out / s["out"], save_all=True, append_images=shots[1:], loop=0, optimize=False,
                          duration=[ms for _, ms in frames], disposal=1)
            print(s["out"], len(shots), "frames", (out / s["out"]).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()

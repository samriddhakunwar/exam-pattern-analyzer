"""Record the demo walkthrough of the app and save docs/media/demo.gif and docs/media/demo.mp4.

Usage (from the project folder, with the app already running):
    streamlit run app/streamlit_app.py --client.toolbarMode viewer
    python scripts/record_demo.py                # uses http://localhost:8501
    python scripts/record_demo.py --url https://exam-pattern-analyzer.streamlit.app

Needs: pip install playwright && python -m playwright install chromium, plus ffmpeg on PATH.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--url", default="http://localhost:8501", help="where the app is running")
parser.add_argument("--out", default=str(ROOT / "docs" / "media"), help="folder for demo.gif and demo.mp4")
parser.add_argument("--keep-raw", action="store_true", help="also keep the raw .webm recording")
args = parser.parse_args()

FFMPEG = shutil.which("ffmpeg")
if not FFMPEG:
    sys.exit("ffmpeg not found on PATH. Install it first (e.g. winget install ffmpeg).")
URL = args.url
OUT = Path(args.out)
OUT.mkdir(parents=True, exist_ok=True)
RAW = Path(tempfile.mkdtemp(prefix="demo_raw_"))

# A visible cursor and a caption bar, injected into the page (video has no real cursor).
INIT = """
(() => {
  const add = () => {
    if (document.getElementById('demo-cursor')) return;
    const c = document.createElement('div');
    c.id = 'demo-cursor';
    c.style.cssText = 'position:fixed;left:-50px;top:-50px;width:22px;height:22px;border-radius:50%;' +
      'background:rgba(255,75,75,.35);border:2px solid rgba(220,40,40,.9);z-index:2147483647;' +
      'pointer-events:none;transform:translate(-50%,-50%);transition:width .12s,height .12s';
    document.body.appendChild(c);
    const cap = document.createElement('div');
    cap.id = 'demo-caption';
    cap.style.cssText = 'position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:2147483646;' +
      'background:rgba(17,24,39,.88);color:#fff;font:600 17px/1.35 "Source Sans Pro",sans-serif;' +
      'padding:9px 18px;border-radius:8px;pointer-events:none;opacity:0;transition:opacity .35s;' +
      'max-width:80%;text-align:center';
    document.body.appendChild(cap);
    document.addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; }, true);
    document.addEventListener('mousedown', () => { c.style.width = c.style.height = '14px'; }, true);
    document.addEventListener('mouseup', () => { c.style.width = c.style.height = '22px'; }, true);
  };
  if (document.body) add(); else document.addEventListener('DOMContentLoaded', add);
})();
"""

pos = [640, 360]


def move_to(page, x, y, steps=25):
    page.mouse.move(x, y, steps=steps)
    pos[0], pos[1] = x, y


def click_locator(page, loc, pause=0.35):
    loc.scroll_into_view_if_needed()
    box = loc.bounding_box()
    x, y = box["x"] + min(box["width"] / 2, 60), box["y"] + box["height"] / 2
    move_to(page, x, y)
    time.sleep(pause)
    page.mouse.down(); time.sleep(0.08); page.mouse.up()
    loc.click()


def caption(page, text):
    page.evaluate("""t => { const c = document.getElementById('demo-caption');
                       if (!c) return; if (!t) { c.style.opacity = 0; return; }
                       c.textContent = t; c.style.opacity = 1; }""", text)


def scroll(page, total, steps=14, delay=0.06):
    move_to(page, 900, 420, steps=10)
    for _ in range(steps):
        page.mouse.wheel(0, total / steps)
        time.sleep(delay)


def nav(page, name):
    click_locator(page, page.get_by_role("link", name=name).first)
    page.wait_for_load_state("networkidle")
    time.sleep(2.2)


with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1,
                              record_video_dir=str(RAW), record_video_size={"width": 1280, "height": 720})
    ctx.add_init_script(INIT)
    page = ctx.new_page()
    t0 = time.monotonic()  # the recording starts when the page is created
    page.goto(URL, wait_until="networkidle")
    page.wait_for_selector("text=Exam Pattern Analyzer", timeout=30000)
    time.sleep(2.5)
    page.evaluate(INIT)
    move_to(page, 700, 300, steps=5)
    trim = max(0.0, time.monotonic() - t0)  # cut the loading screen from the start

    # 1. Home
    caption(page, "Exam Pattern Analyzer: which topics should I study first?")
    time.sleep(3.0)
    move_to(page, 560, 360)
    time.sleep(1.2)
    caption(page, "Read the PDFs  →  match questions to topics  →  score  →  test on a real exam")
    move_to(page, 900, 360, steps=40)
    time.sleep(2.5)

    # 2. Overview
    caption(page, "")
    nav(page, "Overview")
    caption(page, "Overview: 5 past papers, 50 questions, 35 syllabus topics")
    time.sleep(3.0)
    caption(page, "Marks per syllabus unit in each paper")
    scroll(page, 260)
    time.sleep(2.8)
    caption(page, "Do marks follow teaching hours?")
    scroll(page, 420)
    time.sleep(3.0)

    # 3. Topic heatmap
    caption(page, "")
    nav(page, "Topic heatmap")
    caption(page, "Topic heatmap: marks per topic in each past paper")
    time.sleep(2.5)
    scroll(page, 380, steps=18, delay=0.07)
    time.sleep(2.5)

    # 4. Predictions
    caption(page, "")
    nav(page, "Predictions")
    caption(page, "Predictions for Dec 2026, frozen at a git tag before the real exam was compared")
    time.sleep(3.2)
    scroll(page, 240)
    caption(page, "Each topic's score is a simple weighted sum you can inspect")
    time.sleep(2.8)
    scroll(page, -240)
    time.sleep(0.6)
    caption(page, "The predicted question paper, in the university's format")
    click_locator(page, page.get_by_role("tab", name="Predicted paper"))
    time.sleep(2.5)
    scroll(page, 300)
    time.sleep(2.5)

    # 5. Model accuracy
    caption(page, "")
    nav(page, "Model accuracy")
    caption(page, "Tested on the real Dec 2026 paper: 6 of 10 predicted topics were asked")
    time.sleep(3.5)
    caption(page, "Compared honestly with simple baselines: frequency, syllabus hours, random")
    scroll(page, 300)
    time.sleep(3.0)
    exp = page.get_by_text("What do the measures mean?").first
    click_locator(page, exp)
    time.sleep(2.5)
    scroll(page, 300)
    time.sleep(2.5)

    # 6. Upload
    caption(page, "")
    nav(page, "Upload your own (beta)")
    caption(page, "Upload your own syllabus and past papers (beta)")
    time.sleep(3.5)

    # 7. Back home
    caption(page, "")
    nav(page, "Home")
    caption(page, "Live demo and code: github.com/samriddhakunwar/exam-pattern-analyzer")
    time.sleep(3.5)

    video_path = Path(page.video.path())
    ctx.close()
    browser.close()

mp4, gif = OUT / "demo.mp4", OUT / "demo.gif"
print(f"Recorded {video_path.name}; trimming the first {trim:.1f} s (page loading).")
subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{trim:.2f}", "-i", str(video_path),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", "-an", str(mp4)], check=True)
# GIF: 1.5x speed, 8 fps, 800 px wide, 128-colour palette, to stay under ~10 MB for GitHub.
subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{trim:.2f}", "-i", str(video_path), "-vf",
                "setpts=PTS/1.5,fps=8,scale=800:-1:flags=lanczos,split[a][b];"
                "[a]palettegen=max_colors=128:stats_mode=diff[p];"
                "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle", str(gif)], check=True)
if args.keep_raw:
    shutil.copy(video_path, OUT / "demo_raw.webm")
shutil.rmtree(RAW, ignore_errors=True)
for f in (mp4, gif):
    size = f.stat().st_size / 1e6
    print(f"{f}: {size:.1f} MB" + ("  (over 10 MB: consider a shorter walkthrough)" if size > 10 else ""))

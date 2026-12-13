"""OCR images that may hold sample letters; keep those with real text.

usage: ocr_images.py NAME LANGS DIR   -> build/ocr/NAME.md (one section per image with 12+ words)
"""
import concurrent.futures, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
name, langs, d = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
files = sorted((p for p in d.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".gif"}),
               key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", p.name)])


def ocr(p):
    big = ROOT / ".scratch/ocrtmp" / f"{name}-{p.stem}.png"
    big.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["magick", str(p) + "[0]", "-background", "white", "-alpha", "remove", "-colorspace", "gray", "-resize", "2400x2400>", "-resize", "1600x1600<", str(big)], capture_output=True)
    t = subprocess.run(["tesseract", str(big), "-", "-l", langs, "--psm", "4"], capture_output=True, text=True).stdout
    return p, re.sub(r"\n{3,}", "\n\n", t).strip()


out, kept = [], 0
with concurrent.futures.ThreadPoolExecutor(6) as ex:
    for p, t in ex.map(ocr, files):
        if len(re.findall(r"[^\W\d_]{2,}", t)) >= 12:
            out.append(f"=== IMAGE {p.name} ===\n{t}\n")
            kept += 1
(ROOT / "build/ocr").mkdir(exist_ok=True)
(ROOT / f"build/ocr/{name}.md").write_text("\n".join(out))
print(f"{name}: {kept} of {len(files)} images have text, {sum(len(x.split()) for x in out)} words")

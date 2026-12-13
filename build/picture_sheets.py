"""Make contact sheets (3x2, labelled) of the images that hold text, plus unit files with captions and OCR text.
Sheets go to .scratch/sheets/<unit>/NN.jpg; unit text to build/units/<unit>.md."""
import json, pathlib, re, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[1]
FONT = "/System/Library/Fonts/Supplemental/Arial.ttf"
TG = pathlib.Path.home() / "github/telegramFetcher/media/-1001186964193"
IMG = ROOT / ".scratch/img"


def ocr(name):
    t = (ROOT / f"build/ocr/{name}.md").read_text()
    return re.findall(r"=== IMAGE (.+?) ===\n(.*?)(?=\n=== IMAGE |\Z)", t, re.S)


def make(unit, title, author, lang, items):
    d = ROOT / ".scratch/sheets" / unit
    d.mkdir(parents=True, exist_ok=True)
    out = [f"<!-- unit {unit} | {title} | {author} | lang {lang} | pictures -->"]
    for s in range(0, len(items), 6):
        sheet = d / f"{s // 6 + 1:02d}.jpg"
        args = []
        for label, path, *_ in items[s:s + 6]:
            args += ["(", str(path) + "[0]", "-background", "white", "-alpha", "remove", "-resize", "830x860", "-set", "label", label, ")"]
        subprocess.run(["magick", "montage", "-font", FONT, "-pointsize", "20", *args, "-tile", "3x2", "-geometry", "830x860+6+4", "-quality", "85", str(sheet)], check=True)
        out.append(f"\n##### SHEET {sheet}")
        for label, path, caption, text in items[s:s + 6]:
            out.append(f"=== IMAGE {label} | file {path} ===\n" + (f"[post text] {caption}\n" if caption else "") + f"[rough OCR] {re.sub(r'\s+', ' ', text)[:500]}")
    (ROOT / f"build/units/{unit}.md").write_text("\n".join(out) + "\n")
    print(unit, len(items), "images", -(-len(items) // 6), "sheets")


posts = {p["id"]: p for p in map(json.loads, open(ROOT / "sources/telegram/ya_vas_uslyshal.jsonl"))}
tg = [(f"tg {n}", TG / n, re.sub(r"\s+", " ", posts.get(int(n.split(".")[0]), {}).get("text") or "")[:500], t) for n, t in ocr("telegram")]
half = len(tg) // 2
make("pic-telegram--01", "Деловая переписка (Telegram), pictures", "Максим Ильяхов", "ru", tg[:half])
make("pic-telegram--02", "Деловая переписка (Telegram), pictures", "Максим Ильяхов", "ru", tg[half:])
ru = [(f"{b[:5]} {n}", IMG / b / n, "", t) for b in ("tekst-po-polochkam", "pishi-sokrashchay-2025") for n, t in ocr(b)]
make("pic-ilyakhov-books--01", "Текст по полочкам; Пиши, сокращай 2025 (pictures)", "Максим Ильяхов, Людмила Сарычева", "ru", ru)
en = [(f"{b[:7]} {n}", IMG / b / n, "", t) for b in ("smart-brevity", "writing-for-busy-readers", "hbr-better-business-writing", "crucial-accountability") for n, t in ocr(b)]
pages = ROOT / ".scratch/bw-pages"
pages.mkdir(exist_ok=True)
for p in (19, 21, 22, 23, 29, 36, 42, 65, 139, 151, 152, 184, 185, 200, 235, 240, 248, 267, 269):
    subprocess.run(["pdftoppm", "-r", "110", "-png", "-singlefile", "-f", str(p), "-l", str(p), str(ROOT / "books-src/business-writing-with-heart.pdf"), str(pages / f"p{p}")], check=True)
    en.append((f"heart p{p}", pages / f"p{p}.png", "", ""))
make("pic-english-books--01", "Smart Brevity; Writing for Busy Readers; HBR Guide; Crucial Accountability; Business Writing with Heart (pictures)", "various", "en", en)

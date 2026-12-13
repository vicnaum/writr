"""Download captions for the videos in build/videos.txt and turn them into readable text.

usage: fetch_videos.py [channel ...]
Output: sources/youtube/<channel>/<id>.txt (header + one paragraph per minute). Re-runs skip finished videos.
"""
import html, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "sources/youtube"
RAW = ROOT / ".scratch/youtube-raw"
TS = re.compile(r"(?:(\d+):)?(\d+):(\d+)\.\d+\s+-->")


def paragraphs(vtt):
    cues, prev, out, cur, start = [], [], [], [], None
    for ln in vtt.read_text(errors="replace").splitlines():
        m = TS.search(ln)
        if m:
            cues.append((int(m[1] or 0) * 3600 + int(m[2]) * 60 + int(m[3]), []))
        elif cues:
            ln = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", "", ln))).strip()
            if ln:
                cues[-1][1].append(ln)
    for t, lines in cues:  # auto captions repeat the previous line in each cue
        new = [l for l in lines if l not in prev]
        prev = lines
        if not new:
            continue
        if start is None or t - start >= 60:
            if cur:
                out.append(" ".join(cur))
            start, cur = t, [f"[{t // 60:02d}:{t % 60:02d}]"]
        cur += new
    return "\n\n".join(out + [" ".join(cur)])


missing = []
for line in (ROOT / "build/videos.txt").read_text().splitlines():
    if not line or line.startswith("#"):
        continue
    head, ids = line.split(":", 1)
    ch, lang = head.split()
    if sys.argv[1:] and ch not in sys.argv[1:]:
        continue
    (OUT / ch).mkdir(parents=True, exist_ok=True)
    (RAW / ch).mkdir(parents=True, exist_ok=True)
    todo = [i for i in ids.split() if not (OUT / ch / f"{i}.txt").exists()]
    if todo:
        subprocess.run(["yt-dlp", "--no-update", "--ignore-errors", "--skip-download", "--write-subs", "--write-auto-subs",
                        "--sub-langs", f"{lang},{lang}-orig,{lang}-US,{lang}-GB", "--sub-format", "vtt", "--write-info-json",
                        "--sleep-requests", "0.5", "--sleep-subtitles", "2", "-o", str(RAW / ch / "%(id)s.%(ext)s"),
                        *[f"https://www.youtube.com/watch?v={i}" for i in todo]],
                       stdout=subprocess.DEVNULL, stderr=open(RAW / f"{ch}.log", "a"))
    for i in todo:
        info = RAW / ch / f"{i}.info.json"
        vtts = sorted([p for p in (RAW / ch).iterdir() if p.name.startswith(i + ".") and p.suffix == ".vtt"])
        if not vtts or not info.exists():
            missing.append(f"{ch} {i}")
            continue
        d = json.loads(info.read_text())
        manual = [v for v in vtts if v.name[len(i) + 1:-4] in (d.get("subtitles") or {})]
        text = paragraphs((manual or vtts)[0])
        date = d.get("upload_date", "")
        (OUT / ch / f"{i}.txt").write_text(
            f"# {d['title']}\nchannel: {d.get('channel')}\nurl: https://youtu.be/{i}\ndate: {date}\n"
            f"captions: {'manual' if manual else 'auto'}\n\n{text}\n")
    done = [p for p in (OUT / ch).glob("*.txt")]
    print(f"{ch:14} {len(done)}/{len(ids.split())} videos, {sum(len(p.read_text().split()) for p in done)} words", flush=True)
print("missing:", missing or "none")

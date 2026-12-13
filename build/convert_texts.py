"""Turn the downloaded web, Telegram and public-domain sources into readable text in data/texts/ (local only)."""
import json, pathlib, re, subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
WEB, OUT = ROOT / "sources/web", ROOT / "data/texts"
OUT.mkdir(parents=True, exist_ok=True)


def run(*cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, check=True).stdout


def save(name, title, body):
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    (OUT / f"{name}.md").write_text(f"# {title}\n\n{body}\n")
    print(f"{name:28} {len(body.split()):6} words")


# Ilyakhov's channel: posts only, without empty service messages
posts = [json.loads(l) for l in open(ROOT / "sources/telegram/ya_vas_uslyshal.jsonl")]
keep = [p for p in posts if len((p.get("text") or "").split()) > 3]
save("ilyakhov-telegram", "Деловая переписка (t.me/ya_vas_uslyshal), Максим Ильяхов",
     "\n\n".join(f"## {p.get('id') or p.get('msg_id')} | {str(p.get('date') or p.get('timestamp'))[:10]}\n{p['text']}" for p in keep))

# Chesterfield: only the letters that discuss manner vs firmness
raw = (WEB / "chesterfield-letters.txt").read_text(errors="replace").replace("\r", "")
letters = re.split(r"\n(?=LETTER [IVXLC]+)", raw)
hits = [l for l in letters if re.search(r"suaviter|fortiter in re", l)]
save("chesterfield-suaviter", f"Lord Chesterfield, Letters to His Son: the {len(hits)} letters on suaviter in modo, fortiter in re", "\n\n".join(hits))

for name, title in {
    "piekot-mejle.pdf": "Tomasz Piekot (Pracownia Prostej Polszczyzny): Jak pisać eleganckie, a jak proste mejle",
    "uw-prosty-jezyk.pdf": "Uniwersytet Warszawski: prosty język, standard",
    "uam-prosty-jezyk.pdf": "UAM: Prosty język, poradnik (wstęp)",
    "kubrak-grzecznosc.pdf": "J. Kubrak: Grzeczność w języku",
}.items():
    save(name.split(".")[0], title, run("pdftotext", WEB / name, "-"))
save("uwr-mail", "Uniwersytet Wrocławski: Jak poprawnie napisać oficjalny list elektroniczny?", run("pandoc", WEB / "uwr-mail.docx", "-t", "plain", "--wrap=none"))
for name, title in {
    "zpe-grzecznosc.html": "ZPE: grzeczność językowa w korespondencji",
    "infor-etykieta.html": "Infor: etykieta komunikacji mailowej w biznesie",
    "kiplinger-complain.html": "Kiplinger: How to Make a Complaint and Get Results",
}.items():
    text = run("pandoc", "-f", "html", "-t", "plain", "--wrap=none", WEB / name)
    lines = [l for l in text.splitlines() if not re.fullmatch(r"[\s\-\[\]|•]*", l)]
    save(name.split(".")[0], title, "\n".join(lines))

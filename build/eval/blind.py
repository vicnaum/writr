"""Blind comparison: messages only, sides shuffled per case. usage: blind.py FOLDER NAME_A NAME_B SEED
Reads FOLDER/NAME.md (## <letter> sections with a code block), writes FOLDER/blind.md and FOLDER/blind-key.txt."""
import pathlib, random, re, sys
D, a, b, seed = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4])


def load(n):
    t = (D / f"{n}.md").read_text(encoding="utf-8")
    return {s[0]: re.search(r"```\w*\n(.*?)```", s, re.S)[1].strip() for s in re.split(r"(?m)^## ", t)[1:]}


A, B, r = load(a), load(b), random.Random(seed)
out, key = [], []
for c in sorted(A):
    flip = r.random() < .5
    x, y = (B[c], A[c]) if flip else (A[c], B[c])
    key.append(f"{c}: 1={b if flip else a} 2={a if flip else b}")
    out.append(f"## Case {c}\n\n### Version 1\n```\n{x}\n```\n\n### Version 2\n```\n{y}\n```\n")
(D / "blind.md").write_text("\n".join(out), encoding="utf-8")
(D / "blind-key.txt").write_text("\n".join(key) + "\n")

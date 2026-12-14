# /// script
# requires-python = ">=3.11"
# dependencies = ["sentence-transformers>=3", "numpy"]
# ///
"""Does the search find the right chapter rule? Ten invented situations in plain words; the expected rules were named by the agents who
wrote mails for similar cases. Usage: uv run build/eval/rules_eval.py"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from searchlib import Search

Q = [("She writes the price was 'as agreed', but I never proposed it", "08.9"),
     ("Pani pisze, że cena była uzgodniona, a ja nigdy jej nie proponowałem", "08.9"),
     ("A senior colleague insulted my team with my boss in copy", "08.13 08.14"),
     ("Client thinks the small extras are included in the fixed price", "08.2 08.3"),
     ("Wynajmujący nie oddaje kaucji, mówi że czeka na rozliczenie wody", "05.8 07.10 05.10"),
     ("Подрядчик пишет «постараюсь», а мне нужна точная дата", "05.3 11.14 05.9"),
     ("My own mistake cost the client money and she doesn't know yet", "09.1 09.4"),
     ("Firma trzeci raz odpowiada wymijająco, bez terminu wizyty", "05.6 05.9 05.11 05.10"),
     ("Landlady wants a higher rent, I want to offer less", "07.2 07.3"),
     ("В счете сумма больше, чем мы договорились", "07.1 02.5")]
s = Search()
qv = s.embed([q for q, _ in Q])
for w in (0, 0.3):
    ranks = []
    for j, (q, want) in enumerate(Q):
        ids = [r["id"] for r in s.rank("rules", [q], qv[j:j + 1], k=200, depth=200, w_bm=w)]
        ranks.append(min(ids.index(x) + 1 if x in ids else 999 for x in want.split()))
    print(f"word weight {w}: right rule at rank {ranks}, in the top 5: {sum(r <= 5 for r in ranks)} of {len(Q)}")

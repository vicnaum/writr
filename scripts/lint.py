#!/usr/bin/env python3
"""Mechanical checks for a drafted message. Judgement stays with the writer.

usage: lint.py [--lang pl|en|ru] [--rung 1|2|3] [--chat] [file]     (no file: stdin)
ERROR = fix it. WARN = look at it, then decide. Exit code 1 if there are errors.
"""
import re, sys

args = sys.argv[1:]
if "--help" in args or "-h" in args:
    sys.exit(__doc__)


def opt(name):
    if name in args:
        i = args.index(name)
        v = args[i + 1]
        del args[i:i + 2]
        return v


lang, rung = opt("--lang"), int(opt("--rung") or 1)
chat = "--chat" in args
args = [a for a in args if a != "--chat"]
text = (open(args[0], encoding="utf-8").read() if args else sys.stdin.read()).strip()
if not lang:
    lang = "ru" if re.search(r"[а-яё]{3}", text, re.I) else "pl" if re.search(r"[ąćęłńśźż]|dzień|prosz|pozdraw", text, re.I) else "en"
out = []
err = lambda m: out.append(("ERROR", m))
warn = lambda m: out.append(("WARN", m))

# ---------- form
for m in re.finditer(r".{0,25}[–—].{0,25}", text):
    err(f"long dash, use '-': ...{m[0]}...")
GREET = r"^(subject|temat|тема)\s*:|^(dzień dobry|szanown|cześć|hello|hi\b|dear|здравствуйте|добрый|привет)"
BYE = r"^(pozdraw|z poważ|z wyraz|kind regards|best|regards|thanks,|thank you,|с уважением|спасибо,|всего добр)"
lines = [l for l in text.split("\n") if l.strip()]
body = [l for l in lines if not re.search(GREET, l.strip(), re.I) or len(l.split()) > 8]
cut = next((i for i, l in enumerate(body) if re.search(BYE, l.strip(), re.I) and len(l.split()) <= 6), len(body))
body = body[:cut]
btext = "\n".join(body)
words = len(btext.split())
top = 60 if chat else 150
if words > top * 1.3:
    err(f"{words} words; aim for up to {top}")
elif words > top:
    warn(f"{words} words; aim for up to {top}")
if not chat and len(body) > 14:
    warn(f"{len(body)} body lines; aim for 8-12")
for s in re.split(r"(?<=[.!?])\s+|\n", btext):
    if len(s.split()) > 32:
        warn(f"long sentence ({len(s.split())} words): {s[:70]}...")
for p in re.split(r"\n\s*\n", text):
    if len(p.split()) > 70:
        warn(f"heavy paragraph ({len(p.split())} words): {p[:50]}...")

# ---------- asks
q = btext.count("?")
if q > 3:
    warn(f"{q} questions; keep at most 3, the important one alone on its line")
ASK = {"pl": r"\bprosz[ęe]\b|prosić|czy (mog|możemy|mógł|mogł)|będę wdzięczn|potwierdz",
       "en": r"\b(could|can|would|will) (you|we)\b|\bplease\b|\blet me know\b|\bconfirm",
       "ru": r"\bпрошу\b|пожалуйста|\bможете\b|\bмогли бы\b|\bсможете\b|подскажите|\bпришлите\b|\bдайте знать\b|подтверд"}[lang]
if not q and not re.search(ASK, btext, re.I):
    warn("no question and no ask found: what should the reader do?")
DATE = {"pl": r"\bdo (ko[ńn]ca|poniedzia|wtorku|środy|czwartku|pi[ąa]tku|soboty|niedzieli|jutra|dzi[śs]|\d)|\b\d{1,2}[.](\d{1,2}|\s*[a-zśź]{3,})|\b\d{1,2} (stycz|lut|mar|kwiet|maj|czerw|lip|sierp|wrze|pa[źz]dz|listop|grud)|\b(jutro|dziś|w tym tygodniu)\b",
        "en": r"\b(by|on|before|until|this|next) (mon|tue|wed|thu|fri|sat|sun|tomorrow|today|noon|the end|end of|week|\d|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)|\btoday\b|\btomorrow\b|\b\d{1,2} (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)",
        "ru": r"\b(до|к) (конца|понедельник|вторник|сред|четверг|пятниц|суббот|воскресен|завтра|\d)|\bсегодня\b|\bзавтра\b|\b\d{1,2} (янв|фев|мар|апр|ма[яй]|июн|июл|авг|сен|окт|ноя|дек)"}[lang]
sents = re.split(r"(?<=[.!?])\s+|\n", btext)
near = [s for i, s in enumerate(sents) if re.search(ASK, s, re.I) or "?" in s]
if rung >= 2 and re.search(DATE, btext, re.I) and not any(re.search(DATE, s, re.I) for s in near):
    warn("there is a date, but not in the ask itself: is it clear by when?")
bare = len(re.findall({"pl": r"(?<!wdzięczny )\bproszę (też |również )?o\b", "en": r"(?m)(^|[.!?] )please\b", "ru": r"\bпрошу\b"}[lang], btext, re.I))
if bare > 1:
    warn(f"{bare} bare orders ('proszę o' / 'please' / 'прошу'): reads like a form; try 'Czy mogę prosić o...', 'Could you...'")
if not re.search(DATE, btext, re.I):
    (err if rung >= 2 else warn)("no date: when do you need an answer?" + (" (required on rung 2-3)" if rung >= 2 else ""))

# ---------- wording: (pattern, level, hint)
COMMON = [(r"!!+", "e", "one exclamation mark at most"), (r"\b[A-ZĄĆĘŁŃÓŚŹŻА-Я]{5,}\b(?! ?\d)", "w", "capitals shout (fine for a name or code)")]
RULES = {
    "pl": [
        (r"nie rozumiem", "e", "sounds like a charge: 'czy mogliby Państwo wyjaśnić'"),
        (r"jak (już )?(pisałem|wspominałem|mówiłem)|ponownie (pisz|prosz)|po raz (kolejny|drugi|trzeci)", "w", "reproach; give the date of the earlier mail instead"),
        (r"\b(błąd|błędn|pomyłk|pomylili|zapomnieli|zaniedba|wina|winy)\w*", "w", "names a fault; does the fact alone do the job?"),
        (r"żądam|domagam się|natychmiast|niedopuszczaln|skandal|nie do przyjęcia", "e", "threat or heat; name the step and the date"),
        (r"oczywiście powin|powinni(ście| byli| Państwo)|muszą Państwo|musicie", "w", "lecture; try 'zakładałem, że' plus a question"),
        (r"\bwitam\b", "w", "'Dzień dobry'"), (r"z góry (dziękuj|dzięk)", "w", "thanks before they agreed"),
        (r"podbijam|przypominam się", "w", "empty reminder: say what is open and by when"),
        (r"uprzejmie informuj|niniejszym|w nawiązaniu do powyższ|celem (uzysk|wyjaśn)", "w", "officialese"),
        (r"rozumiem (Państwa|Pana|Pani) (uczuc|frustr|emoc)", "e", "cheap empathy; name the concrete effect"),
        (r"\bczy\b[^.?!\n]{3,90}\blub\b[^.?!\n]*\?", "w", "in an either-or question use 'czy', not 'lub'"),
        (r"\b(prosze|dziekuje|wiadomosc|mogliby panstwo|panstwo|czesc|dzien|zalaczni\w+|jesli|byc|sie|pozniej|rowniez|wiec)\b", "w", "Polish letters missing"),
        (r"\b(otwart\w+ (faktur|spraw|kwesti|termin|punkt|rachun)\w*|(faktur|spraw|kwesti|termin|punkt|rachun)\w* (jest|są|pozostaje|pozostają) (wciąż |nadal |jeszcze )?otwart\w+)", "w", "calque of 'open': 'nieopłacona', 'do ustalenia pozostaje'"),
        (r"\bpotrzebuj[ęe]\w* (\w+ )?\w+(ać|eć|ić|yć)\b", "w", "calque of 'I need to': 'chcę', 'muszę'"),
        (r"\b(będ\w+|mieć|mam|potrzebuj\w+|działa\w*|dostępn\w+|ważn\w+) [^.?!\n]{0,30}\bdo (jutra|poniedz\w+|wtorku|środy|czwartku|pi[ąa]tku)\b", "w", "with a state 'do' means 'until': for a deadline write 'najpóźniej w ...'"),
        (r"\b(wysokie|krótkie|późne) uprzedzeni\w+|za krótkim uprzedzeniem", "w", "'uprzedzenie' reads as prejudice: 'z krótkim wyprzedzeniem'"),
        (r"\bSzanown\w+ (Panie|Pani) (?!Dyrektor|Prezes|Doktor|Profesor|Mecenas|Redaktor|Kierowni|Magist|Inżynier|Rektor|Dziekan)[A-ZŁŚŻ][a-ząćęłńóśźż]+", "w", "'Szanowny' doesn't go with a name: 'Dzień dobry, Panie Janie'"),
        (r"\b(robicie|macie|możecie|jesteście|wiecie|chcecie|wasz\w*)\b", "w", "slips out of the Państwo form"),
    ],
    "en": [
        (r"i don'?t understand (this|why|the|your)", "e", "sounds like a charge: 'could you explain...'"),
        (r"as (i )?(already|previously) (mentioned|said|wrote|stated)|per my last|once again|yet again", "w", "reproach; give the date of the earlier mail"),
        (r"\byou (failed|forgot|neglected|should have|never|always|claim)\b|your (mistake|error|fault)", "e", "blame; say what you see"),
        (r"unacceptable|disappoint|ridiculous|immediately|demand\b", "w", "heat; name the step and the date"),
        (r"i (completely |totally |fully )?understand (how you feel|your frustration)", "e", "cheap empathy; name the concrete effect"),
        (r"sorry (that|if) you feel|sorry,? but|any inconvenience", "e", "non-apology"),
        (r"hope this (email|message|finds)|finds you well|thanks in advance|thank you in advance|touch base|circle back|reach out", "w", "empty formula"),
        (r"\b(just|maybe|perhaps|kind of|sort of|a bit|possibly|if it'?s not too much trouble|whenever you (can|get))\b", "w", "hedge: not inside the ask"),
        (r"sorry to bother|i know you'?re busy", "w", "lowers you; go to the point"),
        (r"\bwhy (did|didn'?t|have|haven'?t|are|aren'?t) you\b", "w", "'why' sounds like a charge; use how / what"),
        (r"\basap\b", "w", "give a date and its reason"),
    ],
    "ru": [
        (r"не понимаю,? (почему|зачем|за что|что это)", "e", "звучит как претензия: «подскажите, пожалуйста...»"),
        (r"как я уже (писал|говорил)|в очередной раз|еще раз (прошу|напомин|повтор)|повторно", "w", "упрек; лучше дата прошлого письма"),
        (r"\bвы (забыли|не удосужились|обязаны|должны были|ошиблись)\b|ваш\w* (ошибк|вин)", "e", "обвинение; опишите факт"),
        (r"немедленно|требую|возмущ|недопустим|безобраз", "e", "жар или угроза; назовите шаг и дату"),
        (r"доброго времени суток|заранее (спасибо|благодар)|приносим извинения за (достав|неудоб)", "w", "пустой штамп"),
        (r"\bя? ?понимаю (ваши|вашу) (чувства|эмоции|разочар)", "e", "дешевая эмпатия; назовите конкретное последствие"),
        (r"в связи с (тем|вышеизлож)|настоящим (уведомл|сообща)|вышеуказанн|осуществ\w+|данн(ый|ая|ое|ые|ого|ом|ой|ым|ых) (письм|вопрос|документ|ситуац)|является|в целях|на предмет", "w", "канцелярит"),
        (r"\b(открыт\w* сч[её]т\w*|сч[её]т\w* (ещ[её] )?открыт\w*|открыт\w* риск\w*)", "w", "калька с «open»: «счет не оплачен»"),
        (r"как вы это видите", "w", "калька: «что вы об этом думаете?»"),
        (r"\bпочему вы\b", "w", "«почему вы» звучит как обвинение"), (r"как можно (скорее|быстрее)|\bсрочно\b", "w", "назовите дату и причину"),
    ],
}
for pat, lvl, hint in COMMON + RULES[lang]:
    if "names a fault" in hint and re.search(r"aplikacj|komunikat|zgłoszeni", text, re.I):
        continue  # a bug report may say 'błąd'
    for m in list(re.finditer(pat, text, 0 if pat.startswith(r"\b[A-Z") else re.I | re.M))[:3]:
        a = re.sub(r"\s+", " ", text[max(0, m.start() - 12):m.end() + 12])
        (err if lvl == "e" else warn)(f"'{a.strip()}': {hint}")
UNTIL = {"pl": r"\b(blokad\w*|zablokowani\w*|termin\w*|rezerwacj\w*|przedłużeni\w*|wstrzymani\w*)\b[^.?!\n]{0,45}? do (jutra|dzi[śs]|poniedz\w+|wtorku|środy|czwartku|pi[ąa]tku|\d{1,2} \w+)",
         "en": r"\b(block|keep|hold|pause|reserve)\b[^.?!\n]{0,40}? (until|by) ", "ru": r"\b(заблокир\w+|блокировк\w+|срок\w*|брон\w+)\b[^.?!\n]{0,45}? до (завтра|пятницы|среды|четверга|\d{1,2} \w+)"}[lang]
for m in list(re.finditer(UNTIL, text, re.I))[:2]:
    warn(f"'{m[0]}': could read as 'until that day'? Put the reply day first")
if lang == "pl":
    if re.search(r"^Dzień dobry[^\n]*,\s*\n+\s*(?!Pan|Państ)[A-ZĄĆĘŁŃÓŚŹŻ]", text, re.M):
        warn("after 'Dzień dobry,' Polish goes on in lower case")
    PREP = {"w", "we", "z", "ze", "na", "do", "o", "od", "za", "przez", "dla", "po", "przy", "pod", "nad", "bez"}
    OK = {"mimo", "dlatego", "tylko", "chyba", "zwłaszcza", "i", "a", "oraz", "ale", "lub", "albo", "według", "wśród", "niż", "to"}
    for m in re.finditer(r"(\S+) (że|żeby|który|która|które|których|którym|którego|której|ponieważ)\b", text):
        before = m[1].lower()
        if not re.search(r"[,(\-:;.?!]$", before) and before not in PREP | OK:
            warn(f"comma before '{m[2]}'?: '{m[0]}'")

for lvl, m in sorted(out):
    print(f"{lvl}: {m}")
e = sum(l == "ERROR" for l, _ in out)
print(f"[{lang}, rung {rung}] {words} words, {len(body)} lines, {q} questions | {e} errors, {len(out) - e} warnings")
sys.exit(bool(e))

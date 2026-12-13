# writr

> **Installing with an agent?** Tell Claude Code: *"install writr from vicnaum's GitHub"*. It should follow
> [INSTALL.md](INSTALL.md). If you have the books zip, add: *"and install the books from <path>/writr-books.zip"*.

*Suaviter in modo, fortiter in re* - gentle in manner, firm in substance.

A Claude Code skill (`/writr`) that writes business emails and messages the way a good concierge or a seasoned HR director would:
short, warm, hard to take offence at, and every line carries a fact, a worry, an expectation or an ask. An iron hand in a velvet
glove; a little old money, a little Jeeves. In English, Polish and Russian.

The motto is a Jesuit maxim of around 1600 that Lord Chesterfield kept repeating to his son. Vladimir Tarasov says the same as
«мягко по форме, жестко по содержанию».

## What it does

> **Client:** "these are tiny, I assume they're included, right?"
>
> **writr:** It's good that you asked now, while there's still time to plan this properly. The three features we agreed on
> 2 December will be ready on 22 December, at the fixed price. The CSV export, the dark mode and the login change aren't included
> in that price. Together they are about 5 extra days of work. I'd be glad to do them in January, at the same daily rate as
> before. Which of the three should I plan for January? Could you tell me by Wednesday, 16 December, so that I can reserve the days?

- **write**: from facts to a message (default).
- **polish**: your draft, tightened, every point kept.
- **review**: critique only: what the reader will feel, and what they can skip.
- **reply**: to a mail you received.
- **followup**: paste your mail and their answer; it finds what they skipped and drafts the follow-up.
- **chat** and **meeting**: Slack messages; key sentences and the recap for a meeting.

You get the message, one line on what it does, and at most three short notes. It never sends anything. It remembers your
corrections and your recipients in a private folder outside this repo.

## What's inside

| Layer | Size | Where |
|---|---|---|
| Style | one law, the "fist check", 15 moves, a three-rung escalation ladder, decisions where authors disagree | `STYLE.md` |
| Chapters | 13 situations: rules with sources, lines in EN / RU / PL, avoid -> instead, worked messages | `chapters/` |
| Archive | 4,394 principles, 4,923 lines, 1,653 examples, searchable | `data/archive/`, `scripts/find.py` |
| Checker | length, missing dates, blame words, too many questions, dashes, Polish slips | `scripts/lint.py` |

A line with an id like `[L0123]` is the author's own wording; everything without an id is ours. How it was built and tested:
[DESIGN.md](DESIGN.md).

**Books:** Ильяхов, Сарычева: *Новые правила деловой переписки*, *Пиши, сокращай 2025*, *Текст по полочкам* · Ury: *Getting Past No*,
*The Power of a Positive No* · Fisher, Ury, Patton: *Getting to Yes* · Voss: *Never Split the Difference* · Stone, Patton, Heen:
*Difficult Conversations* · *Crucial Conversations* · *Crucial Accountability* · Jefferson Fisher: *The Next Conversation* · Tannen:
*Talking from 9 to 5* · Rogers, Lasky-Fink: *Writing for Busy Readers* · Gaertner-Johnston: *Business Writing with Heart* · Garner: *HBR
Guide to Better Business Writing* · Berger: *Magic Words* · Phil M. Jones: *Exactly What to Say* · Heinrichs: *Thank You for Arguing* ·
Luntz: *Words That Work* · Cialdini: *Pre-Suasion*, *Yes!* (with Goldstein and Martin) · Rosenberg: *Nonviolent Communication*, *Living
Nonviolent Communication* · VandeHei, Allen, Schwartz: *Smart Brevity* · Meyer: *Setting the Table* · Pinker: *The Sense of Style* ·
Zinsser: *On Writing Well* · Нора Галь: *Слово живое и мертвое* · Чуковский: *Живой как жизнь*

**Also:** Ilyakhov's YouTube playlist and Telegram channel on business letters, The Black Swan Group, Dr. Grace Lee, Exactly What to Say,
*Think Fast, Talk Smart*, The Jefferson Fisher Podcast, Science of People, Chesterfield's *Letters to His Son*, the Tarasov school, Polish
plain-language guides, and Christopher Elliott's complaint guides.

**No book or transcript text is in this repo.** It holds synthesized rules, our own wording, and short quotes (45 words or fewer) for
commentary and reference. Full texts stay local, in git-ignored folders.

## Setup

```bash
git clone https://github.com/vicnaum/writr.git ~/github/writr
cd ~/github/writr && bash setup.sh
export WRITR_HOME=~/somewhere/private   # optional; default ~/.writr
```
Only Python 3 is needed. `setup.sh` checks the tools, creates the private folder and links the repo to `~/.claude/skills/writr`.

## Your private folder

`~/.writr/` (or `$WRITR_HOME`): `profile.md` (name, signature, languages), `lessons.md` (your corrections, which outrank the style
guide), `recipients/` (a note per person or company), `emails/` (optional: a few of your own good mails, so that it sounds like you).

## Plugging in the books (optional)

The skill works without the books: the chapters already distil them. The book layer adds full sample letters and a search in the
original texts. Books are never committed. Two ways:

1. **The books zip (seconds, no tools needed).** On a machine that has them, run `python3 build/make_books_zip.py`. On the other one:
   `bash scripts/install_books.sh /path/to/writr-books.zip`.
2. **Your own ebooks.** Put them into `books-src/`, named as in `build/books.tsv` (column `file`), then run
   `python3 build/convert_books.py`. It needs pandoc, calibre and poppler, and skips what it can't find. This gives the search in the
   books, not the full sample letters of the archive.

Search then shows a fourth group, `books`. Nothing needs indexing.

## Licence

The code is MIT. The knowledge base consists of original summaries and short quotations of the listed works for commentary and
educational reference. All rights to the original books, videos and posts belong to their authors. Buy the books; watch the channels.

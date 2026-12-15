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
| Canon | 1,497 entries in 13 topics, merged from 4,394 principles: rule, why, how, limits, situations, a model sentence in EN / RU / PL, where the authors differ | `data/canon/` |
| Contradictions | 33 conflicts between good authors, what decides, test questions | `data/canon/RECONCILIATION.md` |
| Cases | 480 scenes taken apart: who wanted what, what turned it, the same move in an everyday mail | `data/cases/` |
| Archive | 4,394 principles, 4,923 lines, 1,653 examples | `data/archive/` |
| Search | by situation, in any language: meaning (bge-m3 vectors) + words (BM25) over chapters, canon, cases, archive and books | `scripts/search.py` |
| Index | one page to read whole: main entries, strongest cases, contradictions; plus a complete list per topic | `data/contents/INDEX.md` |
| Map | 33 situations and 49 texts: which rules, which book chapters, which lines | `data/contents/CONTENTS.md` |
| Checker | length, missing dates, blame words, too many questions, dashes, Polish slips | `scripts/lint.py` |

A line with an id like `[L0123]` is the author's own wording; everything without an id is ours. How it was built and tested:
[DESIGN.md](DESIGN.md).

**Books**

*Business letters and messages*
- *Новые правила деловой переписки* (Ильяхов, Сарычева)
- *Текст по полочкам* (Ильяхов)
- *Business Writing with Heart* (Gaertner-Johnston)
- *HBR Guide to Better Business Writing* (Garner)
- *Writing for Busy Readers* (Rogers, Lasky-Fink)
- *Smart Brevity* (VandeHei, Allen, Schwartz)

*Negotiation and saying no*
- *Getting to Yes* (Fisher, Ury, Patton)
- *Getting Past No* (Ury)
- *The Power of a Positive No* (Ury)
- *Never Split the Difference* (Voss)

*Hard conversations*
- *Difficult Conversations* (Stone, Patton, Heen)
- *Crucial Conversations* (Grenny, Patterson, McMillan, Switzler, Gregory)
- *Crucial Accountability* (Grenny, Patterson and others)
- *The Next Conversation* (Jefferson Fisher)
- *Nonviolent Communication* (Rosenberg)
- *Living Nonviolent Communication* (Rosenberg)
- *Talking from 9 to 5* (Tannen)

*Persuasion and word choice*
- *Magic Words* (Berger)
- *Exactly What to Say* (Phil M. Jones)
- *Thank You for Arguing* (Heinrichs)
- *Words That Work* (Luntz)
- *Pre-Suasion* (Cialdini)
- *Yes! 50 Scientifically Proven Ways to Be Persuasive* (Goldstein, Martin, Cialdini)
- *Setting the Table* (Meyer), for the hospitality voice

*Clear style*
- *Пиши, сокращай 2025* (Ильяхов, Сарычева)
- *Слово живое и мертвое* (Нора Галь)
- *Живой как жизнь* (Чуковский)
- *The Sense of Style* (Pinker)
- *On Writing Well* (Zinsser)

**Channels and podcasts**
- Максим Ильяхов: YouTube playlist and Telegram channel on business letters
- The Black Swan Group (Chris Voss and team)
- Dr. Grace Lee
- Exactly What to Say (Phil M. Jones)
- *Think Fast, Talk Smart* (Matt Abrahams)
- The Jefferson Fisher Podcast
- Science of People (Vanessa Van Edwards)
- Talks by Jonah Berger, Todd Rogers and William Ury

**Other**
- Lord Chesterfield, *Letters to His Son*
- The Tarasov school of management struggle
- Polish plain-language and email guides
- Complaint-letter guides (Christopher Elliott and others)

**No book or transcript text is in this repo.** It holds synthesized rules, our own wording, and short quotes (45 words or fewer) for
commentary and reference. Full texts stay local, in git-ignored folders.

## Setup

```bash
git clone https://github.com/vicnaum/writr.git ~/github/writr
cd ~/github/writr && bash setup.sh
export WRITR_HOME=~/somewhere/private   # optional; default ~/.writr
```
`setup.sh` checks the tools, downloads the prebuilt search index, creates the private folder and links the repo to `~/.claude/skills/writr`.

The search by meaning needs [uv](https://docs.astral.sh/uv/). The vectors of all public texts come prebuilt from the GitHub release
([index-bge-m3-v1](https://github.com/vicnaum/writr/releases/tag/index-bge-m3-v1), 41 MB), so only texts changed since then are
computed; the 2.3 GB multilingual model is downloaded once to read your queries. Everything runs on your
machine. Without uv, or with `bash setup.sh --no-model`, Python 3 is enough and the search goes by words only.

## Your private folder

It lives in `~/.writr/` (or `$WRITR_HOME`), outside the repo:

- `profile.md`: name, signature, languages
- `lessons.md`: your corrections, which outrank the style guide
- `recipients/`: a note per person or company
- `emails/`: optional, a few of your own good mails, so that it sounds like you

## Plugging in the books (optional)

The skill works without the books: the chapters already distil them. The book layer adds full sample letters and a search in the
original texts. Books are never committed. Two ways:

1. **The books zip (a few minutes).** On a machine that has them, run `python3 build/make_books_zip.py`. On the other one:
   `bash scripts/install_books.sh /path/to/writr-books.zip`.
2. **Your own ebooks.** Put them into `books-src/`, named as in `build/books.tsv` (column `file`), then run
   `python3 build/convert_books.py`. It needs pandoc, calibre and poppler, and skips what it can't find. This gives the search in the
   books, not the full sample letters of the archive.

3. Afterwards `uv run build/index.py` updates the index (the zip installer does it for you; the zip brings the finished index along, merged with the release vectors).

Search then shows one more group, `books`, and the line numbers in the map point into `data/books/`.

## Licence

The code is MIT. The knowledge base consists of original summaries and short quotations of the listed works for commentary and
educational reference. All rights to the original books, videos and posts belong to their authors. Buy the books; watch the channels.

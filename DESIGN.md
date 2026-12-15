# Design

## The idea

Most polite-mail advice fails in one of two ways: it is warm and can be ignored, or firm and offends. The old maxim *suaviter in
modo, fortiter in re* asks for both at once. Two findings shape the skill:

- **Soften around the ask, never inside it.** Softened points get dropped, above all by people who'd rather not act (Deborah
  Tannen, *Talking from 9 to 5*).
- **The danger of this style is giving away the substance while being nice.** In our first blind test the skill lost to the same
  model without it, for exactly this reason. Hence "The fist check" in `STYLE.md`, done before any polishing of the tone.

## Chapters and canon

A ten-line mail needs a few sharp rules and ready wording for one kind of situation, read right before writing: that is what the chapters
are for. But they cite only 777 of the 4,394 principles and 55 of the 1,653 examples. The rest lay unused until the canon merged
and ordered it. So:

| Layer | Read when |
|---|---|
| `STYLE.md` | always: the law, the fist check, 15 moves, skeleton, ladder of three rungs, decisions where authors disagree |
| `chapters/` | one or two per message: 8-14 rules, lines in EN / RU / PL, avoid -> instead, worked messages, checks |
| search | for every message that isn't trivial: `scripts/search.py`, by situation |
| `data/canon/` | through the search: full entries, their limits, and `RECONCILIATION.md` when two pieces of advice collide |
| `data/cases/` | through the search: one good scene for a hard case |
| `data/contents/INDEX.md` | always, whole (about 10,000 tokens): choosing by eye; the search finds what one wouldn't have looked for |
| `data/contents/` | the map, for hard cases: situation -> rules, book chapters with line numbers, examples, lines |
| books | the passages that search or map point to, if installed |
| the private folder | always: corrections outrank everything else |

`scripts/lint.py` does what a model is bad at: counting words, questions and bare orders, finding a missing date, long dashes,
blame words, and typical slips of people writing Polish as a foreign language.

## Attribution

In chapters, a line with an id (`[L0123]`) is the author's own wording, machine-checked against the source text. A line without an
id is ours: translated, adapted or new. Rules cite principle ids (`[P0123]`). `python3 scripts/search.py P0123` shows the source.

## How it was built

Run once by the author, with the copyrighted inputs present locally.

1. **Convert the books:** `build/convert_books.py` (pandoc, calibre, poppler; `pdf_columns.py` rebuilds side-by-side examples).
   Sample letters that exist only as pictures were read from contact sheets (`picture_sheets.py`).
2. **Fetch** video captions (`fetch_videos.py`, list in `videos.txt`) and a few web texts (`convert_texts.py`).
3. **Split** into reading units (`make_units.py`, `resplit_big.py`, `make_units_cmx.py`).
4. **Extract:** one Claude Opus agent per 2-4 units, brief in `extract-prompt.md`: principles, lines, examples. `check_extract.py`
   checks every quote against the source. 192 units gave 4,394 principles, 4,923 lines, 1,653 examples.
5. **Gather:** `gather.py` gives ids, marks author's wording vs ours, and writes one input file per chapter.
   `publish_archive.py` makes the public archive with short quotes only.
6. **Write the chapters:** one agent per chapter, brief in `chapter-prompt.md`; `check_chapter.py` verifies ids and wording.
7. **Language check** of all Polish and Russian lines by a separate agent (104 corrections). The Polish hasn't been checked by a
   native speaker yet: corrections are very welcome.
8. **Blind tests:** `build/eval/`.
9. **Places:** `build/locate.py` finds the quote of each entry in its book, which gives every entry an exact line.
10. **Map:** `build/book_map.py` finds the chapters of each text; `build/contents.py` joins chapters, places and situation labels
    into `data/contents/`.
11. **Index:** `build/index.py` embeds rules, archive and book passages with BAAI/bge-m3 (one vector space for all languages).
    `scripts/searchlib.py` joins meaning and words by reciprocal rank. Vectors are keyed by a hash of their text, so nothing is
    embedded twice. The public part is a GitHub release (`uv run build/index.py --pack`, tag in `scripts/fetch_index.sh`); setup
    downloads it and the books zip brings the rest, both merged through `data/index/import/`. Book vectors are never published.

## The canon

Scripts and briefs are in `build/canon/`.

1. `cluster.py`: the 4,394 principles grouped by meaning (1,450 clusters), cut into 22 batches.
2. **Drafts** (`draft-prompt.md`, `check_draft.py`): one agent per batch; every principle must end up in an entry or be dropped with a reason.
   2,135 drafts, 3 principles dropped.
3. `gather_topic.py`: close drafts of different batches brought together; **final form** (`final-prompt.md`, `check_final.py`): one agent per topic
   merges, orders and ranks. 1,497 entries, about a fifth of them core. `assemble.py` writes the files.
4. **Checks.** 90 random entries against the sources: 50 faithful, 35 with small slips, 5 wrong in one detail. The slips sat mostly in the
   remarks on disagreeing authors, so all of these were checked: 300 of 335 corrected, above all verdicts of ours that weren't marked as ours. The
   sentences in three languages were proofread by agents: 397 Polish, 309 Russian and 43 English corrections. `patches.json` holds all of them.
5. `reconcile_input.py`: duplicates between topics (29 hidden behind their main entry) and the chapter on contradictions, checked once more.
6. **Cases** (`link.py`, `case-prompt.md`, `check_cases.py`, `assemble_cases.py`): 480 examples chosen so that nearly every core entry has one, each
   analysed next to its passage in the book; 257 strong, 202 useful, 21 thin.

Does it write better mails? A blind test on six new situations, the version with the canon against the same version without it: **6 votes to 6**.
It won where the choice of the move mattered (a touchy boss, a school, parting with an old supplier) and lost where it applied a good idea in the wrong
place, such as an open question to somebody who had already broken two promises. Those lessons went into "The fist check".

## The search

The first version had a plain word search. It missed synonyms and other languages, and the books had no map at all. Measured with
`build/eval/search_eval.py`: 24 invented situations (8 English, 8 Russian, 8 Polish), one raw sentence each; the number is the share
of the top 8 results whose situation label fits. The labels were given when the books were read, before this search existed.

| | English | Russian | Polish | All |
|---|---|---|---|---|
| old word search | 25% | 22% | 14% | 20% |
| meaning + words | 50% | 62% | 56% | 56% |

The canon, added later, is the most accurate group: 65% of its first 8 results fit.

What mattered:

- **A line's vector holds only the situation it is for** ("The customer is wrong but upset"), not its own words. Otherwise the search finds
  look-alikes: 45% vs 56% for lines.
- **Each chapter rule carries four typical situations** (`data/rule-situations.json`), each with its own vector. Rules are general, users are
  concrete: the right rule came into the top 5 in 7 of 10 cases, before in 4 of 10 into the top 6 (`build/eval/rules_eval.py`).
- **The word part gets a small weight** (0.3). At equal weight it pulls the result down to 46%.
- **The chapters' tables are searchable too.** The archive has only 72 Polish lines; the proofread Polish is in the chapters.
- Book passages in which the readers found something useful rank above the others. The table was measured without this bonus.

A label is a rough measure: a result can fit and have another label, or the other way round. Ask with 2-3 angles instead of one sentence.

## Known limits

- Polish rests on a handful of guides; most Polish lines are ours. They were proofread by agents, not yet by a native speaker.
- No legal content: deadlines, consumer rights and contract law are out of scope.
- Tests and judges use the same model family; treat the scores as a hint.

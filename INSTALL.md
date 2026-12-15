# Installing writr - instructions for an agent

A user asks you, for example, "install writr from vicnaum's GitHub" or "...and install the books from this zip". Follow the
steps in order, check each result, and report at the end.

Ground rules: short, readable shell commands; never delete the user's files; if something fails, show the error and the fix you
propose.

## 0. Prerequisites

```bash
git --version; python3 --version
```
You need Python 3.9 or newer, and `uv` for the search by meaning. If `uv --version` fails, ask the user whether to install it
(macOS: `brew install uv`; others: https://docs.astral.sh/uv/). It then downloads its packages and a 2.3 GB model once, so check that
about 5 GB of disk are free. If the user doesn't want that, writr works without it: `bash setup.sh --no-model`, search by words only.

## 1. Clone (or update)

Default location: `~/github/writr`. Use another path only if the user asks for one.
```bash
mkdir -p ~/github && git clone https://github.com/vicnaum/writr.git ~/github/writr
# already installed? update instead:  git -C ~/github/writr pull --ff-only
```

## 2. Link the skill and create the private folder

Ask the user where the private folder should be (their corrections, notes on recipients, own mails). Default: `~/.writr`. Never
inside the repo. If they want another place, add `export WRITR_HOME="/their/path"` to their shell profile (only if it isn't
there yet) and set it in the current shell before the next command.
```bash
cd ~/github/writr && bash setup.sh
```
It downloads the prebuilt index of the public texts from the GitHub release (41 MB) and the search model (2.3 GB, once), so nothing
is computed except texts that changed since the release. Run it in the background. The books zip can come before or after this step:
the vectors are merged, never overwritten.
It ends with "Done.". Read its step 5 line:
- `linked ...` or `skill link OK`: fine.
- `NOTE: ... already exists -> <other path>`: another copy is installed and `/writr` keeps using it. Ask the user before you
  re-point it with the `ln -sfn` command the script printed.

## 3. Books, only if the user has them (optional)

The skill works fully without them. `writr-books.zip` is private and never committed. If the user gave you one:
```bash
cd ~/github/writr && bash scripts/install_books.sh /path/to/writr-books.zip
```
It ends with "Book layer installed: ... texts". It merges the index in the zip with the one there and computes only what is missing. It can be done at any time later.

If the user has their own ebooks instead: put them into `books-src/`, named as in `build/books.tsv` (column `file`; change the
extension there if needed), then run `python3 build/convert_books.py`. It needs pandoc, calibre and poppler (macOS:
`brew install pandoc poppler && brew install --cask calibre`) and skips books it can't find. Then update the index: `uv run build/index.py`.

## 4. Verify

```bash
cd ~/github/writr
uv run scripts/search.py --k 2 "wynajmujący nie oddaje kaucji"
printf 'Dzień dobry,\n\nnie rozumiem tej faktury.\n' | python3 scripts/lint.py --lang pl
readlink ~/.claude/skills/writr
```
Expected: groups `== rules ==`, `== canon ==`, `== ready ==`, `== models ==`, `== cases ==`, `== lines ==` (plus `== books ==` with the book layer), with
English and Russian results for this Polish question ("the landlord won't return the deposit"), and no note about searching by words only; the checker
reports one ERROR for "nie rozumiem"; the link points at this repo, or at the copy the user chose to keep.

## 5. Tell the user

- Where it's installed, where the private folder is, whether the book layer is in.
- Start a new Claude Code session if `/writr` doesn't show up yet.
- How to use it: `/writr` plus the situation in their own words; `/writr polish` plus a draft; `/writr followup` plus their mail
  and the answer.
- It learns: tell it what you'd change in a message and it saves the rule to `lessons.md` in the private folder. Putting a few of
  their own good mails into `emails/` there makes it sound more like them.
- It never sends anything.

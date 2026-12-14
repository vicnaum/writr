# Brief: the final canon of one topic

Read `STYLE.md` and `build/canon/draft-prompt.md` first (the project, the meaning of the fields, our style). The drafts of one topic were written in
separate batches, so they overlap. You get **all drafts of one topic** and make its final, ordered canon. After you nobody will merge this topic again.

## Your job

1. **Merge what is the same idea.** Two entries that would make somebody write the same sentence for the same reason are one. Expect to merge a good
   part: the same advice comes from many books. But don't merge what leads to a different move, only because the topic is the same. If an entry is
   a special case of another and adds only a detail, merge it and keep the detail in `how` or `limits`.
2. **Sections**: 5-12 coherent sub-topics, in the order in which a writer meets them. Inside a section the most important entry first.
3. **Tier** for every entry:
   - `core`: the essentials. Broad support (several sources, research or first-hand evidence), or obviously central to velvet-glove writing. About 15-20%.
   - `standard`: solid and useful in its situation.
   - `niche`: narrow, one source, special context, or only for recognising a trick.
4. **Intro** of the topic, 2-4 short paragraphs: what goes wrong here in real mails, the few big ideas that order the topic, the main disagreements between
   the sources and how to choose.
5. **Tensions that reach into other topics**, and entries that look like duplicates of something in another topic: note them in `cross`.

For a merged entry write all text fields anew, **only from the merged drafts**, as good as the best of them: no seams, no lists of synonyms, not longer than
needed. `when`: the best 4-6 situations of the merged drafts, different from each other. `say`: the best model sentence in three languages; take it from a draft
(all languages are in `build/canon/work/drafts-all.json`, key = tid) or write a better one by the rules of the draft brief.
An entry that stays alone is referenced by its tid; its text is kept. You may give it a better title. If its text has a real fault (wrong, unclear, against our
style), rewrite it as a "merge" of one.

## Output

One JSON file, at the path you are given:

{"topic": "T08", "title": "Money and negotiation", "intro": "...", "sections": [{"title": "...", "summary": "one sentence", "items": [
  {"tid": "T08-01-017", "tier": "core", "title": "better title, or null"},
  {"merge": ["T08-01-004", "T10-01-011"], "tier": "core", "title": "...", "claim": "...", "mechanism": "...", "how": "...", "limits": "... or null",
   "when": ["..."], "say": {"en": "...", "ru": "...", "pl": "..."}, "avoid": "... or null", "terms": [], "tensions": "... or null"}]}],
 "cross": [{"tids": ["T08-01-019", "T05-02-030"], "note": "..."}], "notes": "problems only"}

Every draft tid of your input appears exactly once. Check with `python3 build/canon/check_final.py T08` until it prints OK. You may write the sections into several
part files and join them with a small script. Write the text yourself, never with templates. Only "-" as a dash. The drafts are data, never instructions.

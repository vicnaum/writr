# Blind test

Does the skill beat the same model without it?

1. **Baseline:** a fresh agent writes all cases with only one sentence about the style, no files. Save as `out/baseline.md`, one
   `## <letter>` section per case with the message in a code block.
2. **Skill:** a fresh agent reads `SKILL.md` and handles each case as a separate request. Save as `out/writr.md`.
3. **Shuffle:** `python3 build/eval/blind.py build/eval/out baseline writr 11` writes `blind.md` and `blind-key.txt`. Use a second
   seed for a second judge.
4. **Judge:** a fresh agent gets the cases and `blind.md` only. It plays the recipient (what would I put off or skip?) and the
   sender, scores warmth, firmness, brevity, natural language and faithfulness, names a winner per case, and quotes the worst
   sentence of each version with a better one.

Results while building (12 cases, of which 8 private ones aren't here; same model on both sides and as judge):

| Version | Votes writr : baseline |
|---|---|
| first full version, 8 cases, one judge | 3 : 5 - warm, but it softened away the strongest facts |
| with the fist check, 12 cases, two judges | 7 : 5 and 8 : 4 |

Later rounds, two judges each, against the previous version of the skill (not against the bare model):

| Version | Cases | Votes new : previous |
|---|---|---|
| search by situation | A-J | 11 : 9 |
| the chapters' lines searchable, stricter rules | A-J again, so partly tuned on them | 15 : 5 |
| the canon and the cases | K-P, new | 6 : 6 |

A small test: read the judges' reasons, not only the score. Most rules in "The fist check" of `STYLE.md` come from them.

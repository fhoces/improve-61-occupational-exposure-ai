# Improvement report: Exposure of occupations to artificial intelligence

| | |
|---|---|
| Study | Occupational, industry, and geographic exposure to artificial intelligence: A novel dataset and its potential uses |
| Authors | Edward Felten, Manav Raj and Robert Seamans, 2021 |
| Version used | Strategic Management Journal 42(12), https://doi.org/10.1002/smj.3286, through the authors' public files (the article itself was not read, see section 5) |
| Census score before | 3 of 6: licensed software, needs Stata |
| Census score after | 5 of 6: runs from the processed data the authors posted and the main output matches; marks "our translation" and "the authors' processed data". |
| Date | 24 December 2026 |
| Done by | Claude Opus 5.6, from a plan by the same model, and checked by a second agent, under the census project's improvement protocol |
| Cost | 1.96 dollars at API list prices: 1.07 for the searches, the code and its checks and 0.89 for the second check and this repository. The same agents did another study at the same time, and the cost is divided between the studies |

## 1. Summary
The authors posted their data and code, but the code needs Stata, a paid program. This work translates to Python the part that
scores occupations, abilities and industries. All 774 occupation scores equal the ones the authors published, at three decimals,
which moves the study from 3 to 5 of 6.

## 2. What the authors published
- **GitHub**, https://github.com/AIOE-Data/AIOE, no license stated: two Stata programs, the data they read, and three Excel
  files of results. The version used is commit adca5fc of 3 June 2024. On 24 December 2026 the newest version was of
  22 December 2026. It changes only the README. All files used here are identical in both.
- **One author's page on the measure**, https://robertseamans.com/ai-exposure/ (opened on 1 December 2026): points to the same
  repository.
- **The publisher's page** refused the script (November and December 2026). Any supplement there was not seen.
- Not searched for this study: Zenodo, OSF, Harvard Dataverse, openICPSR and Hugging Face.

## 3. What was improved
- **The occupation scores** (`code/occupation_scores.py`). The program adds up, for each of 52 human abilities, how related it is
  to ten AI applications. It then weighs the abilities by how much each occupation uses them (O*NET) and standardizes the result.
- **The scores by ability and by industry** (`code/run_all.py`), Appendices E and B of the authors' workbook.
- **The comparison** with the workbook, and **wrong versions that must fail** (`test/must_fail.py`).

Two other studies by the same authors use the same formula and the same repository. The three reports share code, and one result
should not be counted twice:

- "How will Language Modelers like ChatGPT Affect Occupations and Industries?", improved at
  https://github.com/fhoces/improve-264-language-modelers-occupations. That work computed the score of this study as a side check.
- "Occupational Heterogeneity in Exposure to Generative AI", improved at
  https://github.com/fhoces/improve-482-exposure-generative-ai.

What is only here: the 2021 score as the main output, the scores by ability and the scores by industry.

## 4. How it was checked
The checks were written and run by the agent that wrote the code. A second agent then wrote its own version of the scores from the
authors' program, before it opened this code, and ran everything again. Its scores are the same (largest gap 0.0000001). It also
planted errors in copies of the code, and the checks caught them. The match rule was fixed before the first run. All lines are in
`out/checks.txt`.

- **Main output, Appendix A: passed.** The same 774 occupations, and 774 of 774 scores equal at three decimals. The largest gap
  before rounding is 0.0000025. Examples: Chief Executives 1.334246 in both; the lowest score, SOC 27-2031, -2.669758 in both.
- **Ability names: passed.** All 52 match between the two data files.
- **Appendix E, scores by ability: passed.** 52 of 52 equal at the three decimals the sheet holds.
- **Appendix B, 243 industries with a four-digit code of their own: passed.** 243 of 243 equal at three decimals.
- **Appendix B, the other 7 industries: the values agree, six titles do not.** These seven share three four-digit codes (3250, 3320 and
  4240). The first run paired by code alone and stopped on them, so this comparison was changed after the first run. Paired by their
  order within the code, 7 of 7 values are equal. Paired by title, 1 of 7: the sheet and the result of the program give six of the
  values to different titles. The match rule of the main output does not use this comparison.
- **Wrong versions: all fail, as they should.** Without one of the ten applications, 3 to 24 of 774 scores are equal. With the
  ability scores shuffled, none. With each O*NET code counted once, 635. With all numbers in double precision, 682.
- **Clean copy: passed.** A run in an empty folder gives identical files. With an input removed, the program stops with a message.
- **Last lines of the program:** main result passed; other checks, 3 of 3 passed.

The result was not a surprise: the side check of 22 December 2026 named above had already shown that the scores agree.

## 5. What it does not do
- It does not start from raw data. The table that links AI applications to abilities is an average of survey answers, and the
  answers are not published. The O*NET file is the authors' extract. This is why the level is 5 and not 6.
- It does not make the scores by county (Appendix C).
- It does not redo the validation exercises of the article. The article was not read, so the numbers to match are those of the
  authors' workbook.
- It scores 774 of the 841 occupations in the authors' list. The others have no O*NET abilities. The authors' program leaves them
  out too.
- The occupation codes are those of the 2010 classification. The README of the authors' repository, in its version of 22 December 2026,
  says that 88 of the 774 do not exist in the 2018 one.
- Stata itself was not run.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that move numbers:

- **Repeated rows.** The authors' program leaves 20 to 34 rows per O*NET code before it averages the codes of an occupation, so some
  codes count more than others. The program is followed as written. Counting each code once moves scores by up to 0.038.
- **Precision.** Stata stores new numbers in single precision. This decides which rows count as repeated. The translation does the
  same. In double precision, scores move by up to 0.014.
- **Employment that is not published** (shown as ** in the industry file) adds nothing to its industry.

## 7. How to get the data
All inputs are public and need no sign-in: https://github.com/AIOE-Data/AIOE/archive/adca5fc2cd0e9a659ff05278b7fa7a53f4f324c1.zip.
Unpack it in the inputs folder and name the unpacked folder `AIOE-main`. Leave the zip of industry data inside it as it is. The
files read and their checksums are in `inputs/SOURCES.tsv`. The repository of this improvement holds no data.

## 8. How to run it
Python 3 with pandas, numpy and openpyxl. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4 and openpyxl 3.1.5. It takes a few
seconds.

From the folder `improved/`:

```
python3 code/run_all.py <inputs folder>
```

## 9. Files
- `code/`: the translation, the comparison and small helpers.
- `test/`: the wrong versions that must fail.
- `inputs/SOURCES.tsv`: files, addresses and checksums.
- `log/`: what was fixed before the run, the first run, and the software used.
- `out/`: checks and choices. The program also writes `aioe.csv`, `ability_exposure.csv` and `aiie.csv`. They repeat the authors'
  published tables row by row, so they are not in the repository.

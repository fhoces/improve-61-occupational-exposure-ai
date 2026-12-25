# The improvement

The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: the one command, `python3 code/run_all.py <inputs folder>`. `code/occupation_scores.py`: the translation. `code/common.py`: small helpers.
- `test/must_fail.py`: wrong versions of the score, each of which must fail the match rule.
- `inputs/SOURCES.tsv`: the files to download, with addresses and checksums.
- `log/`: what was fixed before the first run, the output of the first run, and the software used.
- `out/checks.txt`: every check. `out/choices.tsv`: every choice. `out/aioe.csv`, `out/ability_exposure.csv` and `out/aiie.csv`: made by the program, not kept here.

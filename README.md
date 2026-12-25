# Improvement of "Occupational, industry, and geographic exposure to artificial intelligence: A novel dataset and its potential uses" (Felten, Raj and Seamans)

Strategic Management Journal 42(12), 2021.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors posted their data
and their code, but the code needs Stata. This work translates to Python the part that scores occupations, abilities and industries. All 774
occupation scores equal the published ones at three decimals. Everything is in `improved/`. It holds none of the authors' files.

## Related studies by the same authors

They use the same formula and the same data repository. Each improvement runs alone. One result should not be counted twice.

- "How will Language Modelers like ChatGPT Affect Occupations and Industries?": https://github.com/fhoces/improve-264-language-modelers-occupations
- "Occupational Heterogeneity in Exposure to Generative AI": https://github.com/fhoces/improve-482-exposure-generative-ai

## Where to get the original materials

- **The paper**: https://doi.org/10.1002/smj.3286.
- **The authors' data and code** (public, no sign-in, no license stated): https://github.com/AIOE-Data/AIOE. The version used is
  https://github.com/AIOE-Data/AIOE/archive/adca5fc2cd0e9a659ff05278b7fa7a53f4f324c1.zip. Files and checksums: `improved/inputs/SOURCES.tsv`.

## Running

Download the zip above, unpack it in a folder of your choice, and rename the unpacked folder to `AIOE-main`. Then, from the folder `improved/`:

```
python3 code/run_all.py <the folder that holds AIOE-main>
```

Python 3 with pandas, numpy and openpyxl. It takes a few seconds. The program makes the full lists, `out/aioe.csv` (774 occupations),
`out/ability_exposure.csv` (52 abilities) and `out/aiie.csv` (250 industries). They repeat the authors' published tables row by row, so they
are not kept here. The result of every check is in `improved/out/checks.txt`.

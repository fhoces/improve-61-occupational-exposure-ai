"""One command for everything:  python3 code/run_all.py <inputs folder>

The inputs folder holds the authors' repository as AIOE-main/ (see inputs/SOURCES.tsv). Results go to out/.
The scores are computed first, from the .dta files only. The authors' workbook is opened after that, to compare.
"""
import io
import os
import sys
import zipfile

import pandas as pd

from common import Log, compare, need, shown
from occupation_scores import ability_scores, occupation_scores, single, std

if len(sys.argv) != 2:
    raise SystemExit("use: python3 code/run_all.py <inputs folder>")
I = "AIOE-main/Input/"
F = need(sys.argv[1], I + "application_list.dta", I + "mturk_mapping_matrix.dta", I + "abilities_2020.dta", I + "occ_title_2020.dta",
         I + "oes_4dig_naics.zip", "AIOE-main/AIOE_DataAppendix.xlsx")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
os.makedirs(OUT, exist_ok=True)
log = Log()

# ---- the scores (Construction.do, lines 22 to 206)
weights = pd.read_stata(F[0])[["applications", "binary_all"]].rename(columns={"binary_all": "score"})  # lines 23 to 27
matrix, abilities, titles = (pd.read_stata(f) for f in F[1:4])
scores = ability_scores(weights, matrix)
ability_exposure = scores.assign(ability_exposure=std(scores["onet_score"]))[["onet_element", "ability_exposure"]]  # lines 55 to 63
aioe = occupation_scores(abilities, scores, titles, marks=True, report=log.say)


# ---- the exposure by industry (lines 218 to 256)
def industries(aioe):
    with zipfile.ZipFile(F[4]) as z:
        d = pd.read_stata(io.BytesIO(z.read("oes_4dig_naics.dta")), columns=["tot_emp", "occ_code", "naics", "naics_title", "o_group"])
    d = d[d["o_group"] == "detailed"].drop(columns="o_group")  # lines 221 to 224
    n = len(d)
    d["tot_emp"] = pd.to_numeric(d["tot_emp"].str.replace(",", "", regex=False), errors="coerce")  # line 227; "**" becomes missing
    d = d.merge(aioe[["occ_code", "score"]], on="occ_code", how="inner", validate="m:1")  # lines 230 to 234
    log.say(f"industry rows for single occupations: {n}; with a score: {len(d)}; of these with no employment number: {int(d['tot_emp'].isna().sum())}")
    d["naics_emp"] = single(d.groupby("naics")["tot_emp"].transform("sum"))  # line 237
    d["part"] = single(d["score"] * single(d["tot_emp"] / d["naics_emp"]))  # lines 238 and 241
    d["raw"] = single(d.groupby("naics")["part"].transform("sum"))  # line 242
    d = d[["naics", "naics_title", "raw"]].drop_duplicates().reset_index(drop=True)  # lines 245 to 247
    d["aiie"] = std(d["raw"])  # line 250
    return d[["naics", "naics_title", "aiie"]]


aiie = industries(aioe)
aioe.to_csv(os.path.join(OUT, "aioe.csv"), index=False)
ability_exposure.to_csv(os.path.join(OUT, "ability_exposure.csv"), index=False)
aiie.to_csv(os.path.join(OUT, "aiie.csv"), index=False)

# ---- the comparison with the authors' workbook
ours = aioe.set_index("occ_code")["score"]
sheet_a = pd.read_excel(F[5], sheet_name="Appendix A").set_index("SOC Code")["AIOE"]
r = compare(ours, sheet_a)
log.check("1. Main output, Appendix A: same 774 codes, every score equal at three decimals", r["keys"] and r["n"] == 774 and r["equal"] == 774,
          f"{r['equal']} of {len(sheet_a)} equal; codes the same: {r['keys']}; largest gap before rounding {r['gap']:.1e}", main=True)
for k, x, y in r["misses"]:
    log.say(f"      {k}: ours {x:.7f}, theirs {y:.7f}")
for k in ("11-1011", "11-1021", ours.idxmax(), ours.idxmin()):
    log.say(f"      {k}: ours {ours[k]:.7g}, theirs {sheet_a[k]:.7g}")

e = pd.read_excel(F[5], sheet_name="Appendix E")
e["key"] = e.iloc[:, 0].str.lower().str.replace(r"[ -]", "", regex=True).replace("visualcolordetermination", "visualcolordiscrimination")
sheet_e = e.set_index("key")["Ability-Level AI Exposure"]
r = compare(ability_exposure.set_index("onet_element")["ability_exposure"], sheet_e, 3)
log.check("2. Appendix E: 52 abilities, equal at three decimals", r["keys"] and r["n"] == 52 and r["equal"] == 52,
          f"{r['equal']} of {len(sheet_e)} equal; names the same: {r['keys']}; largest gap {r['gap']:.1e}")
for k, x, y in r["misses"][:10]:
    log.say(f"      {k}: ours {x:.7f}, theirs {y:.7f}")

# The sheet gives four digits. 243 industries have a four-digit code of their own and are compared by code. The other seven share three codes
# (3250, 3320, 4240). They are compared by their order within the code, and then once more by title.
sheet_b = pd.read_excel(F[5], sheet_name="Appendix B")
b = pd.DataFrame({"code": sheet_b["NAICS"].astype(str), "title": sheet_b["Industry Title"], "value": sheet_b["AIIE"]})
o = pd.DataFrame({"code": aiie["naics"].astype(str).str[:4], "title": aiie["naics_title"], "value": aiie["aiie"]})
shared_b, shared_o = b["code"].duplicated(keep=False), o["code"].duplicated(keep=False)
r = compare(o[~shared_o].set_index("code")["value"], b[~shared_b].set_index("code")["value"])
log.check("3a. Appendix B, the 243 industries with a four-digit code of their own, equal at three decimals", r["keys"] and r["n"] == 243 and r["equal"] == 243,
          f"{r['equal']} of {r['n']} equal; codes the same: {r['keys']}; largest gap {r['gap']:.1e}")
for k, x, y in r["misses"][:10]:
    log.say(f"      {k}: ours {x:.7f}, theirs {y:.7f}")


def keyed(d, by):
    second = d.groupby("code").cumcount().add(1).astype(str) if by == "order" else d["title"]
    return d.set_index(d["code"] + " " + second)["value"]


r, t = (compare(keyed(o[shared_o], by), keyed(b[shared_b], by)) for by in ("order", "title"))
log.check("3b. Appendix B, the 7 industries that share a code (3250, 3320, 4240), paired by their order within the code", r["keys"] and r["n"] == 7 and r["equal"] == 7,
          f"{r['equal']} of {r['n']} equal; largest gap {r['gap']:.1e}. Paired by title instead: {t['equal']} of {t['n']} equal")

# ---- the tests that must fail the rule of check 1
sys.path.insert(0, os.path.join(os.path.dirname(OUT), "test"))
from must_fail import wrong_versions  # noqa: E402

for name, wrong in wrong_versions(weights, matrix, abilities, titles, scores):
    r = compare(wrong.set_index("occ_code")["score"], sheet_a)
    log.check(f"4. Must fail: {name}", r["equal"] < 774, f"fails the rule, {r['equal']} of 774 equal; largest gap {r['gap']:.4f}", main=True)

sys.exit(log.write(os.path.join(OUT, "checks.txt")))

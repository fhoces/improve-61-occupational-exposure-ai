"""The authors' occupation scores, translated from their Stata code to Python.

The authors have two programs with the same formula: "Input/AIOE, AIIE, and AIGE Construction.do" (2021, lines 22 to 206) and
"Generative AI/Generative AI Master.do" (2023, lines 7 to 124). The comments give the lines as [2021 | 2023].
The one difference that moves a score: the 2021 program marks cognitive and sensory abilities (lines 93 to 143) and keeps the marks when it
removes repeated rows (line 168). Several rows per O*NET code stay, and the averages by occupation count a code once per row.
Pass marks=True to follow the 2021 program, marks=False to follow the 2023 program.

Numbers in this file: 5 and 7 (tops of the O*NET scales), 7 (length of a SOC code). All are in the authors' programs.
Stata calculates in double precision and stores a new variable in single precision. single() does the storing.
"""
import pandas as pd

COGNITIVE = """categoryflexibility deductivereasoning flexibilityofclosure fluencyofideas inductivereasoning informationordering
mathematicalreasoning memorization numberfacility oralcomprehension oralexpression originality perceptualspeed problemsensitivity
selectiveattention spatialorientation speedofclosure timesharing visualization writtencomprehension writtenexpression""".split()  # [95-115 | none]
SENSORY = """auditoryattention depthperception farvision glaresensitivity hearingsensitivity nearvision nightvision peripheralvision
soundlocalization speechclarity speechrecognition visualcolordiscrimination""".split()  # [120-131 | none]


def single(x):
    """Store in single precision, go on in double."""
    return x.astype("float32").astype("float64")


def std(x):
    """Stata's egen std(): mean 0, standard deviation 1 (n minus 1)."""
    return single((x - x.mean()) / x.std(ddof=1))


def ability_scores(weights, matrix):
    """One score per ability: the weighted sum over the ten applications [23-51 | 11-38]. weights: applications, score."""
    d = weights.merge(matrix, on="applications", how="outer", validate="1:1", indicator=True)  # [30 | 17]
    if not (d["_merge"] == "both").all():
        raise SystemExit("an application does not match between the weights and the matrix")
    names = [c for c in matrix.columns if c not in ("application_id", "applications")]
    x = d[names].astype("float64").mul(d["score"].astype("float64"), axis=0)  # [35-37 | 22-24]
    if x.isna().any().any():
        raise SystemExit("a missing value in the weights or the matrix")
    x = x.apply(single)  # xpose stores the turned table [40 | 27]
    return single(x.sum(axis=0)).rename("onet_score").rename_axis("onet_element").reset_index()  # [46-49 | 33-36]


def ability_table(abilities):
    """Level, importance and their product for each O*NET code and ability [65-91 | 42-70]."""
    a = abilities[["onetsoccode", "elementid", "elementname", "scaleid", "datavalue"]].copy()
    name = a["elementname"].str.lower().str.replace(" ", "", regex=False).str.replace("-", "", regex=False)  # [68-74 | 45-51]
    a["onet_element"] = name
    v = a["datavalue"].astype("float64")
    a["scale_importance"] = single((v / 5).where(a["scaleid"] == "IM"))  # [77 | 54]
    a["scale_level"] = single((v / 7).where(a["scaleid"] == "LV"))  # [79 | 56]
    by = a.groupby(["onetsoccode", "elementid"])
    a["level_scaled"] = by["scale_level"].transform("max")  # [81 | 58]
    a["importance_scaled"] = by["scale_importance"].transform("max")  # [83 | 60]
    a["scalar"] = single(a["level_scaled"] * a["importance_scaled"])  # [85 | 62]
    a = a[["onetsoccode", "onet_element", "importance_scaled", "level_scaled", "scalar"]].drop_duplicates()  # [87-89 | 64-66]
    if a.isna().any().any() or a.duplicated(["onetsoccode", "onet_element"]).any():
        raise SystemExit("a missing level or importance, or an ability listed twice for one O*NET code")
    return a.reset_index(drop=True)


def occupation_scores(abilities, scores, titles, marks, report=print):
    """Raw and standardized score per occupation [65-206 | 42-122]."""
    a = ability_table(abilities)
    code = a["onetsoccode"]

    def total(x):  # egen sum(), by(onetsoccode)
        return single(x.groupby(code).transform("sum"))

    keep = ["onetsoccode", "ability_base", "importance_base", "level_base"]
    a["ability_base"] = total(a["scalar"])  # [91 | 68]
    a["importance_base"] = total(a["importance_scaled"])  # [146 | 69]
    a["level_base"] = total(a["level_scaled"])  # [147 | 70]
    if marks:  # [94-143 | none]
        for m, names in (("cognitive", COGNITIVE), ("sensory", SENSORY)):
            if not set(names) <= set(a["onet_element"]):
                raise SystemExit(f"a {m} ability is not in the O*NET table")
            a[m] = a["onet_element"].isin(names).astype("float64")
            a[m + "_scalar"] = single(a[m] * a["scalar"])  # [133-134]
            a[m + "_ability_base"] = total(a[m + "_scalar"])  # [136, 139]
            a[m + "_perc_ability"] = single(a[m + "_ability_base"] / a["ability_base"])  # [137, 140]
            keep += [m, m + "_scalar", m + "_ability_base", m + "_perc_ability"]
        a["remaining_sensory_perc"] = single(a["sensory_ability_base"] / (a["ability_base"] - a["cognitive_ability_base"]))  # [143]
        keep += ["remaining_sensory_perc"]

    n = len(a)
    a = a.merge(scores, on="onet_element", how="outer", validate="m:1", indicator=True)  # [150 | 73]
    if not (a["_merge"] == "both").all() or len(a) != n:
        raise SystemExit("an ability name does not match on both sides")
    code = a["onetsoccode"]
    report(f"ability names that match on both sides: {a['onet_element'].nunique()}; O*NET codes: {code.nunique()}")
    for w, t in (("scalar", "total_weighted_impact"), ("importance_scaled", "imp_weighted_impact"), ("level_scaled", "lvl_weighted_impact")):
        a[t] = total(single(a[w] * a["onet_score"]))  # [156-163 | 79-86]
        keep.append(t)

    r = a[keep].drop_duplicates().copy()  # [166-168 | 89-91]
    per = r.groupby("onetsoccode").size()
    report(f"rows left per O*NET code after the removal of repeated rows: {per.min()} to {per.max()}")

    r["occ_code"] = r["onetsoccode"].str[:7]  # [171 | 94]
    # The other averages of the program (importance, level, cognitive, sensory) do not enter the score and are not made here.
    o = r.groupby("occ_code")[["total_weighted_impact", "ability_base"]].mean().apply(single).reset_index()  # [174, 177 | 97, 100]
    o["raw_score"] = single(o["total_weighted_impact"] / o["ability_base"])  # [189 | 107]
    n = len(o)
    o = o.merge(titles, on="occ_code", how="inner", validate="1:1")  # [195-197 | 113-115]
    report(f"occupations: {n} with abilities, {len(titles)} in the occupation list, {len(o)} in both and kept")
    o["score"] = std(o["raw_score"])  # [199 | 118]
    return o[["occ_code", "occ_title", "raw_score", "score"]]

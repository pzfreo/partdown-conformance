"""Summarize archived evidence by ID without running a compiler or judge."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

from rims import HERE, ROOT, ROUNDS, EXPANSIONS, GEOMETRY, plan

sys.path.insert(0, str(HERE.parent))
from worker import validate  # noqa: E402


def rows(path):
    with (HERE / path).open(newline="") as stream:
        return list(csv.DictReader(stream))


def by_id(path):
    data = rows(path)
    result = {row["id"]: row for row in data}
    assert len(data) == len(result)
    return result


def write_index(writer, base, families, trials):
    """One independent pair of result columns per ID, never a merged verdict."""
    assert base.keys() == by_id(ROOT / "suite/inventory.csv").keys()
    writer.writerow(["id", "category", "historical_family", "combined", "combined_result",
                     "isolated_batch", "isolated", "isolated_result", "isolated_index"])
    for i, row in sorted(base.items()):
        batch, result, tier, path = trials.get(i, ("", "", "", ""))
        assert (ROOT / "suite/cases" / i / "index.json").is_file()
        writer.writerow([i, row["category"], families.get(i, ""), row["outcome"],
                         row["result"], batch, result, tier, path])


def write_generators(writer, base, wins):
    """Summarize the entire benchmark separately from the historical inventory."""
    groups = defaultdict(list)
    for i, row in base.items():
        name, suffix = i.rsplit("-", 1)
        assert len(suffix) == 16 and int(suffix, 16) >= 0
        groups[name].append(i)
    writer.writerow(["generator", "cases", "combined_pass", "unsupported", "excluded",
                     "fail", "refused", "strict_from_unsupported", "strict_from_refused",
                     "strict_from_fail", "unresolved_modelling_cases"])
    table = []
    for name, ids in groups.items():
        counts = Counter(base[i]["outcome"] for i in ids)
        gains = Counter(base[i]["outcome"] for i in ids if i in wins)
        remaining = len(ids) - counts["pass"] - counts["excluded"] - sum(gains.values())
        table.append([name, len(ids), *[counts[k] for k in
                      ("pass", "unsupported", "excluded", "fail", "refused")],
                      *[gains[k] for k in ("unsupported", "refused", "fail")], remaining])
    assert sum(row[1] for row in table) == 5217
    assert sum(sum(row[7:10]) for row in table) == len(wins)
    writer.writerows(sorted(table, key=lambda row: (-row[-1], row[0])))


def audit(index_only=False, generators=False, through=len(ROUNDS)):
    base = by_id(ROOT / "results/combined/outcomes.csv")
    inventory = by_id("inventory.csv")
    survey = by_id("reports/results.csv")
    assert len(base) == 5217 and len(inventory) == 2387
    assert survey.keys() == {i for i, r in inventory.items() if r["sample"]}
    families = {i: row["family"] for i, row in inventory.items()}
    assert Counter(families[i] for i in survey) == dict.fromkeys(families.values(), 3)
    assert len(set(families.values())) == 38
    assert by_id("reports/negative.csv").keys() == {
        i for i, r in survey.items() if r["trial"] == "blocked"
    }
    stages = defaultdict(list)
    for stage in ("reports/holdout", "largest/outcomes", "rims/outcomes"):
        for i in by_id(stage+".csv"):
            stages[families[i]].append(stage.split("/")[0])
    wins = set()
    seen = {}
    trials = {}
    coverage = [stage for number, name in enumerate(ROUNDS, 1)
                for stage in (name, f"extend{number}") if stage in (*ROUNDS, *EXPANSIONS)]
    coverage.append("extend19circles")
    assert set(coverage) == set(ROUNDS) | set(EXPANSIONS)
    if through<len(ROUNDS):
        coverage=[stage for stage in coverage if EXPANSIONS.get(stage,stage) not in ROUNDS[through:]]
    # Keep both the earlier
    # recording and its successor, with an explicit count per stage.
    retries = {
        "extend75": ("extend5", 4),
        "extend60": ("extend5", 1),
        "round59": ("extend5", 9),
        "extend59": ("extend5", 4),
        "round37": ("extend5", 5),
        "round35": ("extend5", 6),
        "extend35": ("extend5", 2),
        "round34": ("extend5", 9),
        "extend34": ("extend5", 2),
        "round33": ("extend5", 9),
        "extend33": ("extend5", 7),
        "round32": ("extend5", 2),
        "extend32": ("extend5", 6),
        "round31": ("extend5", 6),
        "extend31": ("extend5", 11),
        "round6": ("extend2", 3), "round10": ("extend5", 3),
        "round25": ("extend5", 3),
    }
    for n in (11, 12, 13, 15, 16, 17, 18, 22, 23, 24):
        prior = "extend1" if n == 22 else "extend5"
        retries[f"round{n}"] = (prior, 6 if n in (12, 23, 24) else 3)
        retries[f"extend{n}"] = (prior, {16: 1, 17: 5, 23: 4, 24: 2}.get(n, 3))
    # Rounds grouped by geometry may cross the historical inventory.
    # Pin the exact old records for any such repeat, including failures.
    revisits = {
        "round106": {
            "paraboloid-tips-44786d56e997a44c": ("round80","refused"),
            "paraboloid-tips-ad3241900c1a1976": ("round80","refused"),
            "paraboloid-tips-cd97f0c69980c07d": ("round80","refused"),
            "spline-prisms-5047af56fefb81d4": ("round102","refused"),
            "spline-prisms-81015a3ee623fd46": ("round102","refused"),
            "spline-prisms-e208828cf6a3dadf": ("round102","refused"),
            "spline-prisms-5655066fbe0e0416": ("extend96","timeout"),
            "spline-prisms-d05aa952b1148e2b": ("round97","timeout"),
            "spline-prisms-b7f34ce861a18637": ("round102","timeout"),
        },
        "round104": {"chamfer-loft-caps-041312f1c5f7773e": ("round90","unsupported")},
        "round103": {
            "part-gears-meshing-equal-91c29246e1f6e7f7": ("round89","timeout"),
            "part-gears-meshing-pinion-and-wheel-8b7a1d2f01630c05": ("round89","timeout"),
            "part-gear-helical-right-15-f737dd03aff75558": ("round89","timeout"),
            "sweeps-twisted-45d01cd83ce270d5": ("round89","unsupported"),
            "sweeps-twisted-b9dd1be5123dbfad": ("round89","timeout"),
        },
        "round102": {
            "spline-prisms-5047af56fefb81d4": ("round97","refused"),
            "spline-prisms-81015a3ee623fd46": ("round97","refused"),
            "spline-prisms-e208828cf6a3dadf": ("round93","refused"),
            "fillet-spline-prism-rim-326582ca117a231d": ("round94","timeout"),
            "spline-prisms-54e4f9845b8be5c1": ("extend97","refused"),
            "spline-prisms-b7f34ce861a18637": ("round93","timeout"),
            "spline-prisms-dcbf2418f8ed5c2a": ("round97","timeout"),
        },
        "extend96": {"spline-prisms-9bea73ba93803f25": ("round90","unsupported")},
        "round101": {
            "fillet-spline-against-spline-544ba30762aee066": ("round94","refused"),
            "fillet-spline-against-spline-9eccb2877c1a8a42": ("round94","refused"),
            "fillet-spline-against-spline-fb89938152bf8bf7": ("round94","refused"),
            "fillet-spline-walls-at-a-sharp-corner-02e28bf53e203248": ("round95","refused"),
            "fillet-spline-walls-at-a-sharp-corner-19f5ce3efb5e0466": ("round95","timeout"),
            "fillet-spline-walls-at-a-sharp-corner-25ebe5f585549574": ("round95","refused"),
            "fillet-spline-walls-at-a-sharp-corner-56a2203ef7e486ee": ("round95","timeout"),
            "fillet-spline-walls-at-a-sharp-corner-5a64f35ace3b1903": ("round95","timeout"),
            "fillet-spline-walls-at-a-sharp-corner-6ff731905075bad2": ("round95","refused"),
        },
        "round100": {
            "chamfer-spline-against-spline-44106da53b9b3293": ("round99","refused"),
            "chamfer-spline-against-spline-eb8cf57400a51386": ("round99","refused"),
            "chamfer-spline-walls-at-a-sharp-corner-1d501084ad2fc2a3": ("round95","refused"),
            "chamfer-spline-walls-at-a-sharp-corner-53dcdc85d10c1913": ("round95","refused"),
            "chamfer-spline-walls-at-a-sharp-corner-96fa6f4ed865d1d1": ("round95","refused"),
        },
        "round97": {
            "spline-prisms-10c11419dd83630b": ("round96","refused"),
            "spline-prisms-2dac118d578ab1d3": ("round96","refused"),
            "spline-prisms-37e2f828116ea715": ("round96","refused"),
            "spline-prisms-5047af56fefb81d4": ("round92","refused"),
            "spline-prisms-6b020cd46796a72f": ("round96","refused"),
            "spline-prisms-81015a3ee623fd46": ("extend93","refused"),
            "spline-prisms-d05aa952b1148e2b": ("extend93","timeout"),
            "spline-prisms-dcbf2418f8ed5c2a": ("round96","refused"),
            "spline-prisms-f503bd5f1f4d9165": ("round96","refused"),
        },
        "round98": {
        },
        "round99": {
            "chamfer-cut-across-a-knot-then-blended-3b1a967f227a4316": ("round98","refused"),
            "chamfer-spline-against-spline-44106da53b9b3293": ("round98","refused"),
            "chamfer-spline-against-spline-eb8cf57400a51386": ("round98","refused"),
            "fillet-cut-across-a-knot-then-blended-236c07698fd0d140": ("round98","refused"),
        },
        "round96": {
            "spline-prisms-072cec4a05af8d48": ("round90", "unsupported"),
            "spline-prisms-fa67760bb38a91b6": ("round90", "unsupported"),
        },
        "round91": {
            "fillet-uneven-corners-4aff8497372797ce": ("round87", "refused"),
            "fillet-uneven-corners-a17c4708ebe6f8f2": ("round87", "fail"),
            "fillet-uneven-corners-ea945919cb3c6b8c": ("round87", "fail"),
        },
        "round89": {
            "fixture-sew-ball-3fc2af95450d7288": ("round5", "unsupported"),
            "fixture-sew-cone-f5fc1b1a96ce1b55": ("round5", "unsupported"),
            "part-gear-helical-left-30-150ec6914b8b5c6a": ("round82", "timeout"),
            "part-gear-helical-right-15-f737dd03aff75558": ("round82", "timeout"),
            "part-gears-meshing-equal-91c29246e1f6e7f7": ("round82", "timeout"),
            "part-gears-meshing-pinion-and-wheel-8b7a1d2f01630c05": ("round82", "timeout"),
            "sweeps-twisted-45d01cd83ce270d5": ("round82", "unsupported"),
            "sweeps-twisted-b9dd1be5123dbfad": ("round82", "timeout"),
        },
        "extend88": {"sewing-0c740abaaaaa1c4d": ("round5", "unsupported")},
        "round87": {
            "fillet-uneven-corners-015adea5441a06c2": ("round86", "fail"),
            "fillet-uneven-corners-4aff8497372797ce": ("round86", "fail"),
            "fillet-uneven-corners-a17c4708ebe6f8f2": ("round86", "fail"),
            "fillet-uneven-corners-ab64bd5e9bcc657a": ("extend86", "fail"),
            "fillet-uneven-corners-b0bd544355f8321a": ("round85", "fail"),
            "fillet-uneven-corners-b76b9176989a7873": ("round84", "fail"),
            "fillet-uneven-corners-d34e2e6c5f667247": ("extend86", "fail"),
            "fillet-uneven-corners-e26ccf30be882c99": ("extend86", "fail"),
            "fillet-uneven-corners-ea945919cb3c6b8c": ("round86", "fail"),
        },
        "extend86": {
            "fillet-uneven-corners-ab64bd5e9bcc657a": ("round85", "fail"),
            "fillet-uneven-corners-d34e2e6c5f667247": ("round85", "fail"),
            "fillet-uneven-corners-e26ccf30be882c99": ("round85", "fail"),
        },
        "round86": {
            "fillet-uneven-corners-499a24e2a8864c4b": ("round85","fail"),
            "fillet-uneven-corners-4aff8497372797ce": ("round84","fail"),
            "fillet-uneven-corners-9de26d3ebbca165b": ("round84","fail"),
            "fillet-uneven-corners-a17c4708ebe6f8f2": ("round85","fail"),
            "fillet-uneven-corners-cd224ee68d0f61b0": ("round84","fail"),
            "fillet-uneven-corners-ea945919cb3c6b8c": ("round85","fail"),
            "fillet-uneven-corners-f32f5debac5f009a": ("round84","fail"),
        },
        "extend83": {"fillet-setbacks-0bd757e90a13da52": ("sections", "unsupported")},

        "round82": {
            "chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f": ("round69", "fail"),
            "clear-inside-the-box-d3971312fb012d5d": ("round69", "fail"),
            "clear-inside-the-box-eadc16d7a17acb02": ("round69", "fail"),
            "part-gear-helical-right-15-f737dd03aff75558": ("round79", "unsupported"),
            "part-gears-meshing-equal-91c29246e1f6e7f7": ("round80", "timeout"),
            "part-gears-meshing-pinion-and-wheel-8b7a1d2f01630c05": ("round80", "timeout"),
            "sweeps-twisted-45d01cd83ce270d5": ("round79", "refused"),
        },
        "extend81": {"lofts-smooth-004bc7d5e961a7e4": ("sections", "unsupported")},
        "round79": {"sweeps-twisted-15ca7d7c987644df": ("healing", "unsupported")},
        "round75": {
            "stretches-63121c17f5f879c9": ("round59", "refused"),
            "stretches-b5d8278b95ec647e": ("round59", "refused"),
            "stretches-c5efb968d1054ef7": ("round59", "refused"),
            "thread-runout-m12-83db98d7527e898a": ("round43", "unsupported"),
            "thread-runout-m12-on-the-cone-64f96d45ab98ef64": ("round43", "unsupported"),
            "thread-runout-m8-d45c3ab70dc055d7": ("round43", "unsupported"),
            "thread-runout-m8-on-the-shank-a9477b02ed44f8b1": ("round43", "unsupported"),
        },
        "round74": {"lofts-00ec5de2ad180fe1": ("sections", "unsupported")},
        "extend73": {"helices-13edd53819cf39bd": ("round4", "unsupported")},
        "round73": {
            "helices-1ead403ebcbe241b": ("round41", "unsupported"),
            "helices-2adaaaeefaaf2a97": ("round41", "unsupported"),
            "helices-311cc6bd1ef7b5fb": ("round41", "unsupported"),
            "helices-61b598d8b884690c": ("round41", "unsupported"),
            "helices-7b00028e03107e26": ("round41", "unsupported"),
            "helices-8a9c70e095674172": ("round41", "unsupported"),
            "helices-9c93a3bd73ac6825": ("round41", "unsupported"),
            "helices-cc1a4c4c06208453": ("round41", "unsupported"),
            "helices-f05deed2a8404851": ("round41", "unsupported"),
        },
        "round72": {
            "fillet-down-the-crease-of-two-earlier-rounds-c144c2de2d47bc33": ("round37", "unsupported"),
            "fillet-down-the-crease-of-two-earlier-rounds-b3c04e4e8c4cf973": ("round40", "unsupported"),
            "fillet-down-the-crease-of-two-earlier-rounds-256ccd797e58681a": ("round37", "unsupported"),
            "fillet-down-the-crease-of-two-earlier-rounds-e167dba96f7dfff8": ("round40", "unsupported"),
            "fillet-down-the-crease-of-two-earlier-rounds-2c588f0528f6ec8b": ("round37", "unsupported"),
            "fillet-down-the-crease-of-two-earlier-rounds-5c7e9fb3698516db": ("round37", "unsupported"),
        },
        "round71": {
            "delete-closing-42838549ebad6f0c": ("deletions", "unsupported"),
            "delete-closing-f8c82f511f6f699a": ("deletions", "unsupported"),
            "delete-closing-fb0df921b265e6cb": ("deletions", "unsupported"),
            "fillet-post-sunk-into-a-leaning-wall-3473dbc9f094df01": ("extend5", "unsupported"),
            "fillet-post-sunk-into-a-leaning-wall-ab97eef08c128d62": ("extend5", "unsupported"),
            "fillet-post-sunk-into-a-leaning-wall-f556bcdbecdc23ee": ("extend5", "unsupported"),
        },
        "round70": {
            "sweeps-05f66f97793025ad": ("round47", "unsupported"),
            "sweeps-0749162d5d9e3375": ("round47", "unsupported"),
            "sweeps-765374e621190d1f": ("round47", "unsupported"),
            "sweeps-cf8326ecb3033cdb": ("round47", "unsupported"),
            "sweeps-d47b2e1c790f230d": ("round47", "unsupported"),
            "sweeps-dc32fc6393fd06c8": ("round47", "unsupported"),
        },
        "round69": {
            "chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f": ("round66", "refused"),
            "clear-inside-the-box-d3971312fb012d5d": ("round68", "fail"),
            "clear-inside-the-box-eadc16d7a17acb02": ("round68", "fail"),
            "fillet-down-the-crease-wider-0b5d404494fde704": ("round37", "fail"),
            "fillet-down-the-crease-wider-479459c24ee00bac": ("round61", "fail"),
            "fillet-onto-an-earlier-round-turned-321cdf91dcaa3d74": ("round26", "fail"),
            "tangent-to-axis-c3ce32ef108aea44": ("round48", "refused"),
            "tangent-to-axis-cb0284aa689a3c06": ("round48", "refused"),
        },
        "extend68": {"fillet-corner-radius-equals-round-6988d1d73009ec2c": ("extend44", "fail")},
        "round68": {
            "clear-inside-the-box-d3971312fb012d5d": ("round61", "fail"),
            "clear-inside-the-box-eadc16d7a17acb02": ("round61", "fail"),
            "fillet-corner-radius-equals-round-422480fc7ec5d950": ("extend44", "fail"),
            "fillet-corner-radius-equals-round-a2592faf1b3bca98": ("extend44", "fail"),
            "fillet-corner-radius-equals-round-cd6248faba746ad2": ("extend44", "fail"),
            "horn-tori-2be847034ea1a56e": ("round66", "fail"),
            "shell-round-an-inside-corner-222935afa9464033": ("round39", "fail"),
            "shell-round-an-inside-corner-9042741805c5ec5f": ("round39", "fail"),
            "shell-round-an-inside-corner-ef75f45316752963": ("round39", "fail"),
        },
        "round67": {
            "fillet-rim-takes-the-whole-end-6d7dd2370451c697": ("round39", "fail"),
            "fillet-rim-takes-the-whole-end-746e5d5e4bbfa4a2": ("round39", "fail"),
            "fillet-rim-takes-the-whole-end-b88486fc29762cee": ("round39", "fail"),
            "offset-tori-past-the-hole-02186cb79c128848": ("round3", "fail"),
            "offset-tori-past-the-hole-2e50f3612cc3ddd8": ("round48", "fail"),
            "offset-tori-past-the-hole-4c01c692a2443f8c": ("round48", "fail"),
            "lemons-and-apples-0874ded2127e8faa": ("round27", "fail"),
            "lemons-and-apples-d4123836b4a720c0": ("round27", "fail"),
        },
        "extend66": {"chamfer-spheroid-cap-rim-ae0aad38834911d2": ("round64", "fail")},
        "round66": {
            "chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f": ("round61", "fail"),
            "chamfer-spheroid-cap-rim-1414e1e5c71fdae3": ("round63", "fail"),
            "chamfer-spheroid-cap-rim-1fcb12b18346089c": ("round64", "fail"),
            "chamfer-spheroid-cap-rim-2bd348c868ec114e": ("round63", "fail"),
            "fillet-analytic-pairs-ring-ring-18df7f7c093a2a7b": ("round61", "fail"),
            "fillet-analytic-pairs-ring-ring-eb0fd9aacf0a5a73": ("round61", "fail"),
            "horn-tori-2be847034ea1a56e": ("round61", "refused"),
            "spheroids-7f3ba94be87361ea": ("round62", "fail"),
            "spheroids-bd46f6929f7eb475": ("round62", "fail"),
        },
        "extend65": {
            "fillet-spheroid-cap-rim-93d82ce2bac75c52": ("round63", "fail"),
            "fillet-spheroid-cap-rim-f7f68756a67ebd20": ("round63", "fail"),
            "spheroids-114a4a0af73bbe38": ("round19", "unsupported"),
            "spheroids-20c82866f4b965c6": ("round62", "fail"),
            "spheroids-4830992dd20b2515": ("round62", "fail"),
            "spheroids-5a968cd4b12e9baf": ("round62", "fail"),
            "spheroids-85628b412fc588c3": ("round62", "fail"),
            "spheroids-9c9d7aa34680c7b6": ("round62", "fail"),
            "spheroids-e9202b3a252471eb": ("round62", "fail"),
        },
        "round65": {
            "spheroids-891a77f58e391810": ("round19", "unsupported"),
        },
        "extend64": {
            "fillet-groove-mouth-28154eeb7b1a8a61": ("round63", "fail"),
            "fillet-groove-mouth-8dfc7c4ac939579f": ("round63", "fail"),
        },
        "round62": {
        },
        "round61": {
            "chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f": ("round60", "fail"),
            "clear-inside-the-box-d3971312fb012d5d": ("round48", "fail"),
            "clear-inside-the-box-eadc16d7a17acb02": ("round48", "fail"),
            "fillet-analytic-pairs-ring-ring-18df7f7c093a2a7b": ("round60", "fail"),
            "fillet-analytic-pairs-ring-ring-eb0fd9aacf0a5a73": ("round60", "refused"),
            "fillet-down-the-crease-wider-479459c24ee00bac": ("round49", "fail"),
            "horn-tori-2be847034ea1a56e": ("round48", "fail"),
            "near-coincident-boxes-606d4cb2c19f1ee5": ("round49", "fail"),
            "near-coincident-boxes-e35f8199cf77a812": ("round49", "fail"),
        },
        "round60": {
            "chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f": ("extend53", "fail"),
            "fillet-analytic-pairs-ring-ring-eb0fd9aacf0a5a73": ("round53", "fail"),
            "fillet-crowned-bar-on-a-hub-in-two-calls-8339399a2371eb78": ("round34", "unsupported"),
            "fillet-crowned-bar-on-a-hub-in-two-calls-8cb95067f47d0661": ("round40", "unsupported"),
            "fillet-crowned-bar-on-a-hub-in-two-calls-fa77edab642f5414": ("extend5", "unsupported"),
        },
        "round58": {
            "chamfer-convexity-flips-along-an-edge-00a29a5e5ca089d4": ("round3", "unsupported"),
        },
        "extend57": {
            "chamfer-eave-askew-over-a-rounded-rim-77e349bb0af7aca6": ("extend5", "unsupported"),
            "chamfer-eave-askew-over-a-rounded-rim-b88e03325882fd92": ("extend5", "unsupported"),
            "chamfer-eave-askew-over-a-rounded-rim-fe6469f3b7625593": ("extend5", "unsupported"),
            "chamfer-vane-on-a-crown-c6e863333b527da2": ("extend5", "unsupported"),
            "fillet-eave-askew-over-a-rounded-rim-417525d68f910b5c": ("extend5", "unsupported"),
            "fillet-eave-askew-over-a-rounded-rim-500872f351bbc2ed": ("extend5", "unsupported"),
            "fillet-sloped-rim-c77320d21c01f138": ("extend5", "unsupported"),
        },
        "round57": {
            "chamfer-eave-askew-over-a-rounded-rim-747c1f326ad9fd2f": ("extend5", "unsupported"),
            "chamfer-vane-on-a-crown-7cb2ad2aa58d0189": ("extend5", "unsupported"),
            "fillet-eave-askew-over-a-rounded-rim-17d7ca1f241e08db": ("extend5", "unsupported"),
            "fillet-eave-askew-over-a-rounded-rim-d2c45f7073e0a43b": ("extend5", "unsupported"),
            "fillet-sloped-rim-f27a00685ef134aa": ("extend5", "unsupported"),
            "fillet-vane-on-a-crown-74159cdea5ec96dc": ("extend5", "unsupported"),
            "fillet-vane-on-a-crown-cb6fca5921822a4d": ("extend5", "unsupported"),
        },
        "extend56": {
            "fillet-rides-a-hole-rim-in-a-turned-wall-e0c82a4b31875b2e": ("extend1", "unsupported"),
            "fillet-rides-a-rod-root-e9ac2d045bdd3448": ("extend5", "unsupported"),
        },
        "round56": {
            "fillet-rides-a-hole-rim-in-a-turned-wall-1023903e5e782dd4": ("extend1", "unsupported"),
            "fillet-rides-a-leaning-rod-root-62d69b0007100858": ("extend5", "unsupported"),
            "fillet-rides-a-leaning-rod-root-f928150ceb56fae5": ("extend5", "unsupported"),
            "fillet-rides-a-rod-root-7ab47f7f2d8f41ea": ("extend5", "unsupported"),
            "fillet-rides-a-rod-root-ff64cf4252e59210": ("extend5", "unsupported"),
            "fillet-rides-a-rod-root-in-a-turned-wall-4a53a2c539039261": ("extend1", "unsupported"),
            "fillet-rides-a-rod-root-in-a-turned-wall-5e434703fe3f154d": ("extend1", "unsupported"),
        },
        "round55": {
            "fillet-foot-across-a-flat-onto-a-deck-c1aa3a0ae91dd642": ("extend5", "unsupported"),
            "fillet-foot-across-a-flat-onto-a-deck-d99604950cf7a6c7": ("extend5", "unsupported"),
            "fillet-foot-across-a-flat-onto-a-deck-deaadf4c072c4bd5": ("extend5", "unsupported"),
        },
        "extend54": {
            "fillet-analytic-pairs-off-axis-95ce7d25e11ebedd": ("extend5", "unsupported"),
        },
        "round54": {
            "fillet-analytic-pairs-off-axis-161d322fc4dded59": ("extend5", "unsupported"),
            "fillet-analytic-pairs-off-axis-afdd905f7177d94d": ("extend5", "unsupported"),
            "fillet-analytic-pairs-off-axis-e3fd65f377c7e353": ("extend5", "unsupported"),
            "fillet-surface-pair-matrix-773678e9a004fbc3": ("extend5", "unsupported"),
            "fillet-surface-pair-matrix-b5261671ce7ba691": ("extend5", "unsupported"),
        },
        "extend53": {
            "chamfer-analytic-pairs-off-axis-2e982dc69869ad18": ("extend5", "unsupported"),
            "chamfer-analytic-pairs-off-axis-92a73dfa5da173f0": ("extend5", "unsupported"),
            "chamfer-analytic-pairs-ring-ring-28972a50a0fcc67f": ("extend5", "unsupported"),
            "chamfer-surface-pair-matrix-5af75384da195414": ("extend5", "unsupported"),
            "chamfer-surface-pair-matrix-5fa24d21c357d60a": ("extend5", "unsupported"),
            "chamfer-surface-pair-matrix-9b025e59c1d45824": ("extend5", "unsupported"),
        },
        "round53": {
            "chamfer-analytic-pairs-off-axis-713f4a04b9af7533": ("extend5", "unsupported"),
            "chamfer-pipe-tee-junction-79059e0d842119e9": ("extend5", "unsupported"),
            "chamfer-pipe-tee-junction-f80a05123a290a3c": ("extend5", "unsupported"),
            "fillet-analytic-pairs-ring-ring-eb0fd9aacf0a5a73": ("extend5", "unsupported"),
            "fillet-surface-pair-matrix-890ccfb516e8034d": ("extend5", "unsupported"),
        },
        "extend51": {
            "lofts-equal-curved-sections-bad6c3df1fbc7570": ("round19","unsupported"),
        },
        "round51": {
            "fillet-pocket-floor-loop-tight-a17b4072b1a55543": ("round6", "fail"),
            "fillet-pocket-floor-loop-tight-d07c46dfa57f7622": ("round6", "fail"),
            "fillet-pocket-floor-loop-tight-da6d810b0ce9b59f": ("round6", "fail"),
            "lofts-equal-curved-sections-0602adf6bf28edc3": ("round9", "unsupported"),
            "lofts-equal-curved-sections-b00f0de0aeaf35eb": ("round9", "unsupported"),
        },
        "extend50": {
            "fillet-leaning-cylinder-foot-789ec3235c2b783c": ("extend5", "unsupported"),
            "fillet-pipe-tee-junction-0671b8fa5e5e11ea": ("extend5", "unsupported"),
            "fillet-pipe-tee-junction-a83928fac32d4c83": ("extend5", "unsupported"),
            "fillet-pipe-tee-junction-e69078ebd1845206": ("extend5", "unsupported"),
            "fillet-pipe-tee-junction-f94cd866ffa890d4": ("extend5", "unsupported"),
        },
        "round50": {
            "fillet-leaning-cylinder-foot-378ee6da252c6fed": ("extend5", "unsupported"),
            "fillet-leaning-cylinder-foot-a6a7f8de407eb503": ("extend5", "unsupported"),
            "fillet-pipe-tee-junction-03cefb0a6c3e7f17": ("extend5", "unsupported"),
            "fillet-pipe-tee-junction-d0d39e509464ca1f": ("extend5", "unsupported"),
        },
        "round49": {
            "fillet-down-the-crease-wider-479459c24ee00bac": ("round48", "fail"),
        },
        "round48": {
            "clear-inside-the-box-d3971312fb012d5d": ("round27", "fail"),
            "clear-inside-the-box-eadc16d7a17acb02": ("round27", "fail"),
            "fillet-down-the-crease-wider-479459c24ee00bac": ("round40", "fail"),
            "horn-tori-2be847034ea1a56e": ("round29", "refused"),
            "offset-tori-past-the-hole-2e50f3612cc3ddd8": ("round22", "fail"),
            "tangent-to-axis-c3ce32ef108aea44": ("round29", "refused"),
            "tangent-to-axis-cb0284aa689a3c06": ("round29", "refused"),
        },
        "round47": {
            "sweeps-05f66f97793025ad": ("healing", "unsupported"),
            "sweeps-0749162d5d9e3375": ("round38", "unsupported"),
            "sweeps-765374e621190d1f": ("round38", "unsupported"),
            "sweeps-cf8326ecb3033cdb": ("round38", "unsupported"),
            "sweeps-d47b2e1c790f230d": ("round38", "unsupported"),
            "sweeps-d6027479838bf6eb": ("round38", "unsupported"),
            "sweeps-f4ec4687869e532d": ("round38", "unsupported"),
        },
        "round46": {
            "fillet-crossing-an-earlier-round-tight-0c35e393d7facd58": ("round40", "fail"),
            "fillet-crossing-an-earlier-round-tight-0e7f639856d86d65": ("round40", "fail"),
            "fillet-crossing-an-earlier-round-tight-38bad2d9c0790bfb": ("round40", "fail"),
            "fillet-second-round-wider-than-the-first-25ce54b80977fe2d": ("round25", "fail"),
            "fillet-second-round-wider-than-the-first-b293291acfa18dc3": ("round25", "fail"),
        },
        "extend44": {
            "fillet-corner-radius-equals-round-422480fc7ec5d950": ("round39", "fail"),
            "fillet-corner-radius-equals-round-6988d1d73009ec2c": ("round39", "fail"),
            "fillet-corner-radius-equals-round-a2592faf1b3bca98": ("round39", "fail"),
        },
        "round44": {
            "fillet-corner-radius-equals-round-10e4686733da79ed": ("round26", "refused"),
            "fillet-corner-radius-equals-round-7b2a4924ddf35c5d": ("round26", "refused"),
            "fillet-plate-all-edges-at-half-thickness-013968220f283b30": ("round4", "refused"),
            "fillet-plate-all-edges-at-half-thickness-0ec3f3ffef52f23f": ("round26", "refused"),
            "fillet-plate-all-edges-at-half-thickness-bf69107706ab8325": ("round26", "refused"),
            "fillet-top-loop-with-tight-corners-191386f041b1f430": ("round6", "fail"),
            "fillet-top-loop-with-tight-corners-4fc2c785599cf1ee": ("round6", "fail"),
            "fillet-top-loop-with-tight-corners-66e4ff0814d8c0a4": ("round6", "fail"),
        },
        "round43": {"chamfered-threaded-rod-e916d108e6b303bc": ("round4", "unsupported")},
        "round42": {"part-fasteners-compression-spring-634107188044b5c9": ("round4", "unsupported")},
        "round40": {
            "fillet-crowned-bar-on-a-hub-in-two-calls-2b9db86bf7fb1bc1": ("extend5", "unsupported"),
            "fillet-crowned-bar-on-a-hub-in-two-calls-8cb95067f47d0661": ("extend5", "unsupported"),
            "fillet-crowned-bar-on-a-hub-in-two-calls-96132969f986cf37": ("extend5", "unsupported"),
            "fillet-down-the-crease-of-two-earlier-rounds-b3c04e4e8c4cf973": ("extend5", "unsupported"),
            "fillet-down-the-crease-of-two-earlier-rounds-e167dba96f7dfff8": ("round37", "unsupported"),
        },
        "round39": {
            "fillet-rim-takes-the-whole-end-6d7dd2370451c697": ("round28", "fail"),
            "fillet-rim-takes-the-whole-end-746e5d5e4bbfa4a2": ("round28", "fail"),
            "fillet-rim-takes-the-whole-end-b88486fc29762cee": ("round28", "fail"),
            "shell-round-an-inside-corner-222935afa9464033": ("round6", "fail"),
            "shell-round-an-inside-corner-9042741805c5ec5f": ("round6", "fail"),
            "shell-round-an-inside-corner-ef75f45316752963": ("round6", "fail"),
        },
        "round30": {
            "invalid-blend-sizes-b3b2058310ad528d": ("extend5", "unsupported"),
            "invalid-blend-sizes-e653f8d58f9abf93": ("extend5", "unsupported"),
            "invalid-blend-sizes-ece42e004910d12c": ("extend5", "unsupported"),
            "delete-closing-6c69b59f411222f6": ("deletions", "unsupported"),
            "delete-closing-a57cdc1ecefb007f": ("deletions", "unsupported"),
            "delete-closing-dc8e0f95c3e0b2a9": ("deletions", "unsupported"),
        },
        "round29": {
            "tangent-to-axis-c3ce32ef108aea44": ("round28", "refused"),
            "tangent-to-axis-cb0284aa689a3c06": ("round28", "refused"),
        },
        "round28": {
            "tangent-to-axis-c3ce32ef108aea44": ("extend1", "refused"),
            "tangent-to-axis-cb0284aa689a3c06": ("extend1", "refused"),
        },
        "round26": {
            "fillet-onto-an-earlier-round-turned-321cdf91dcaa3d74": ("extend22", "fail"),
            "fillet-corners-rounded-by-a-call-then-the-top-loop-62b53664c573976f":
                ("extend5", "unsupported"),
        }
    }
    for name in ("sections", "healing", "deletions", "contacts", *coverage):
        folder = HERE / ("coverage" if name in coverage else "") / name
        outcomes = by_id(folder / "outcomes.csv")
        ids, extra = plan(name)
        assert outcomes.keys() == ids.keys()
        if name in ("round92","round93","extend97","extend96","extend93","round94","round95","round96","round97","round98","round99","extend99","round100","round101","round102","round103","round104","round105","extend105","round106","extend106"):
            live=by_id(folder/"live.csv")
            timeouts = {"round102":"spline-prisms-b7f34ce861a18637",
                        "round93":"spline-prisms-b7f34ce861a18637",
                        "extend96":"spline-prisms-5655066fbe0e0416"}
            replay=by_id(folder/"replay.csv") if name in timeouts else outcomes
            assert live.keys()==replay.keys()==ids.keys()
            for i,r in outcomes.items():
                if name=="round102" and i==timeouts.get(name):
                    assert replay[i]==r and r["outcome"]==r["result"]=="timeout"
                    assert (live[i]["outcome"],live[i]["result"])==("pass","1e-7")
                elif i==timeouts.get(name):
                    # Keep the live timeout uncredited despite a successful replay.
                    assert live[i]==r and r["outcome"]==r["result"]=="timeout"
                    assert (replay[i]["outcome"],replay[i]["result"])==("pass","1e-7")
                else:
                    assert (r["outcome"],r["result"])==(live[i]["outcome"],live[i]["result"])
                    assert r==replay[i]
        repeated = seen.keys() & ids.keys()
        prior, expected = retries.get(name, (None, 0))
        if name in revisits:
            assert {i: seen[i] for i in repeated} == revisits[name]
        else:
            assert len(repeated) == expected
            assert all(seen[i] == (prior, "unsupported") for i in repeated)
        assert repeated.isdisjoint(wins)
        seen.update({i: (name, row["outcome"]) for i, row in outcomes.items()})
        assert {p.name for p in (folder / "cases").iterdir()} == ids.keys()
        for i, r in outcomes.items():
            assert base[i]["outcome"] in ("unsupported", "refused", "fail")
            if name not in GEOMETRY and name not in ("extend44", "extend67", "extend68", "extend91", "extend97", "extend96", "extend93", "extend99", "extend105", "extend106"):
                assert families[i] == ids[i]
            stages[families.get(i, "Outside inventory")].append(name)
            if r["outcome"] == "pass":
                assert r["result"] == "1e-7"
                wins.add(i)
            index = folder / "cases" / i / "index.json"
            trials[i] = (name, r["outcome"], r["result"], index.relative_to(ROOT))
            record = json.loads(index.read_text())
            assert record["case"] == i
            if name in ("round51", "extend51", "round52", "extend52", "round53", "extend53", "round54", "extend54", "round55", "extend55", "round56", "extend56", "round57", "extend57", "round58", "extend58", "round59", "extend59", "round60", "extend60", "round61", "round62", "round63", "round64", "extend64", "round65", "extend65", "round66", "extend66", "round67", "extend67", "round68", "extend68", "round69", "round70", "round71", "round72", "extend72", "round73", "extend73", "round74", "extend74", "round75", "extend75"):
                assert all("file" in step for step in record["steps"])
                if i.startswith("fillet-pocket-floor-loop-tight-"):
                    last = record["steps"][-1]
                    assert last["op"]=="difference"
                    assert (index.parent/last["file"]).read_text().count("axis:y,at:0")==2
            files = {s["file"] for s in record["steps"] if "file" in s}
            if name in ("round91","extend91") and i.startswith("chamfer-two-elliptic-drum-"):
                from families.drum import audit
                audit(record,index.parent)
                continue
            if name in ("round91","round84","extend84","round85","extend85","round86","extend86","round87"):
                from families.uneven import audit
                audit(record,index.parent)
                continue
            if name in ("round92","round93","extend97","extend96","extend93","round94","round95","round96","round97","round98","round99","extend99","round100","round101","round102"):
                from families.projected import audit
                audit(record,index.parent)
                continue
            if name in ("round106","extend106"):
                from families.pole import audit
                audit(record,index.parent)
                continue
            if name in ("round104","round105","extend105"):
                from families.extended import audit
                audit(record,index.parent)
                if name=="round104" and "-turned-spline-rim-" in i:
                    direct=ROOT/"diagnostics/extended/direct"
                    alt=direct/"cases"/i
                    original=json.loads((alt/"index.json").read_text())
                    assert original["case"]==i and r["outcome"]=="pass"
                    assert [s["request"] for s in original["steps"]]==[s["request"] for s in record["steps"]]
                    for mode in ("live.csv","outcomes.csv"):
                        assert by_id(direct/mode)[i]["outcome"]=="refused"
                    audit(original,alt,direct=True)
                continue
            if name == "round103":
                from families.drive import audit
                audit(record,index.parent)
                continue
            if name == "round90":
                from families.cubic import verify
                from families.imported import audit
                if i.startswith("tangent-to-axis-"):
                    assert record["steps"] and r["outcome"]=="pass"
                    audit(record, index.parent, verify)
                else:
                    assert record["steps"] and r["outcome"]=="unsupported"
                    assert all("unsupported" in s and not {"file","tool"} & s.keys()
                               for s in record["steps"])
                    assert not files and not list(index.parent.glob("*.part"))
                continue
            if name == "round89" and i.startswith("fixture-sew-"):
                from families.quadratic import check
                assert files == {"01-read.part"} == {p.name for p in index.parent.glob("*.part")}
                assert len(record["steps"]) == 1
                check((index.parent/"01-read.part").read_text())
                continue
            if name in ("round89","round79","extend79","round80","round81","extend81","round82","round83","extend83"):
                if name in ("round83","extend83"):
                    from families.setback import check
                elif name in ("round82","round89"):
                    from families.recheck import check
                elif name in ("round81","extend81"):
                    from families.collars import check
                elif name=="round80":
                    from families.elliptic_teeth import check
                else:
                    from families.twisted import check
                from families.imported import audit
                for step in record["steps"]:
                    if "unsupported" in step:
                        assert r["outcome"]=="unsupported" and "file" not in step and "tool" not in step
                saved = [s for s in record["steps"] if "unsupported" not in s]
                audit(dict(steps=saved), index.parent, check)
                continue
            if name in ("round78", "extend78"):
                from families.bowed import verify
                from families.imported import audit
                audit(record, index.parent, verify)
                continue
            if name in ("round75", "extend75"):
                from families.posed import check
                from families.imported import audit
                audit(record, index.parent, check)
                continue
            if name in ("round74", "extend74"):
                from families.loft_tools import check
                from families.imported import audit
                audit(record, index.parent, check)
                continue
            if name in ("round73", "extend73"):
                from families.imported import audit
                audit(record, index.parent)
                continue
            assert files == {p.name for p in index.parent.glob("*.part")}
            if name in coverage:
                for file in files:
                    text = (index.parent / file).read_text()
                    if name in ("round88", "extend88"):
                        from families.sewing import check
                        assert files == {"01-read.part"} and len(record["steps"]) == 1
                        check(text)
                        continue
                    if name == "round77":
                        from families.quadratic import check
                        check(text)
                        continue
                    if name == "round76":
                        from families.shoulders import check
                        check(text)
                        continue
                    if name in ("round72", "extend72"):
                        from families.near_edges import check
                        check(text)
                        continue
                    if name == "round71":
                        from families.sunken import check
                        check(text)
                        continue
                    if name == "round70":
                        from families.cavities import check
                        check(text)
                        continue
                    if name == "round69":
                        from families.trimmed import check
                        check(text)
                        continue
                    if name in ("round68", "extend68"):
                        from families.round_sections import check
                        check(text)
                        continue
                    if name in ("round67", "extend67"):
                        from families.clipped_circles import check
                        check(text)
                        continue
                    if name in ("round66", "extend66"):
                        from families.reflected import check
                        check(text)
                        continue
                    if name in ("round65", "extend65"):
                        from families.cap_turns import check
                        check(text)
                        continue
                    if name in ("round64", "extend64"):
                        from families.meridian_cuts import check
                        check(text)
                        continue
                    if name == "round63":
                        from families.oval_edges import check
                        check(text)
                        continue
                    if name in ("round62","extend62"):
                        from families.spheroids import check
                        check(text)
                        continue
                    if name == "round61":
                        from families.analytic_edges import check
                        check(text)
                        continue
                    if name in ("round60", "extend60"):
                        from families.remaining_edges import check
                        check(text)
                        continue
                    if name in ("round59", "extend59"):
                        from families.affine_round import check
                        check(text)
                        op, = {s["op"] for s in record["steps"] if s["file"] == file}
                        if op in ("affine", "transform"):
                            if GEOMETRY["round59"](i) == "Stretched cones":
                                assert text.count("ellipse(") == 2 and "loft(" in text
                            else:
                                assert text.count("ellipse(") == 1 and text.count("cut(") == 2
                        continue
                    if name in ("round58", "extend58"):
                        from families.ruled_edges import check
                        check(text)
                        op, = {s["op"] for s in record["steps"] if s.get("file") == file}
                        if op in ("chamfer", "fillet"):
                            assert i.startswith(op+"-")
                            assert f"  finish = {op}(edges(" in text
                        else:
                            assert "  finish = " not in text
                        continue
                    # R085a. Validate the two sketches exactly as sections.loft does.
                    suffix = "  body0 = loft([plan0,plan1])\n}\n"
                    if name in ("round7", "extend7") and text.endswith(suffix):
                        assert i.startswith("fillet-variable-")
                        assert text.count("  sketch ") == 2
                        assert all(f"  sketch plan{n} on xy(" in text for n in range(2))
                        text = text[:-len(suffix)] + "}\n"
                    if name in ("round53", "extend53", "round54", "extend54", "round55", "extend55", "round56", "extend56", "round57", "extend57"):
                        from families.analytic_edges import check
                        check(text)
                        op, = {s["op"] for s in record["steps"] if s["file"] == file}
                        if op in ("fillet", "chamfer"):
                            assert i.startswith(op + "-")
                            assert f"  finish = {op}(edges(near: " in text
                        else:
                            assert "  finish = " not in text
                        continue
                    if name in ("round52", "extend52"):
                        from families.oval_treatments import check
                        check(text)
                        ops = {s["op"] for s in record["steps"] if s["file"] == file}
                        op, = ops
                        if op in ("chamfer", "fillet"):
                            assert i.startswith(op + "-")
                            selector = "near:" if "-foot-and-hole-" in i else "body0.end,"
                            assert f"  finish = {op}(edges({selector}" in text
                        else:
                            assert "  finish = " not in text
                        continue
                    if name in ("round51","extend51"):
                        from families.oval_loops import check
                        check(text)
                        continue
                    if name in ("round50","extend50"):
                        from families.near_edges import check
                        check(text)
                        continue
                    if name in ("round44","extend44","round45","extend45","round46","extend46","round47"):
                        from families.placed_rims import validate_finish
                        validate_finish(text)
                    elif name in ("round41", "round42", "extend42", "round43"):
                        from families.screws import validate_screw
                        validate_screw(text)
                    else:
                        validate(text)
    # Complete alternative triples keep their own outcomes. A new strict
    # win can fill a gap but never replaces a previous strict recording.
    from families.uneven import audit
    for parent,variant in (("round84","wide"),("round87","small"),("round87","middle"),("round87","small-unit")):
        stage = parent+"/"+variant
        alternate = HERE/"coverage"/stage
        results = by_id(alternate/"outcomes.csv")
        assert set(results)==set(plan(parent)[0])=={p.name for p in (alternate/"cases").iterdir()}
        if parent=="round87":
            live = by_id(alternate/"live.csv")
            assert live.keys()==results.keys()
            assert all((live[i]["outcome"],live[i]["result"])==(r["outcome"],r["result"])
                       for i,r in results.items())
        for i,row in results.items():
            index = alternate/"cases"/i/"index.json"
            audit(json.loads(index.read_text()),index.parent)
            if row["outcome"]=="pass" and i not in wins:
                assert row["result"]=="1e-7" and trials[i][0]==parent
                wins.add(i)
                trials[i] = (stage,"pass","1e-7",index.relative_to(ROOT))
                stages[families[i]].append(stage)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if generators:
        return write_generators(writer, base, wins)
    if index_only:
        return write_index(writer, base, families, trials)
    writer.writerow(["family", "inventory", "combined_pass", "unsupported", "excluded",
                     "fail", "refused", "initial_samples", "follow_up", "isolated_strict",
                     "remaining_unsupported_without_isolated_pass",
                     "strict_from_unsupported", "strict_from_refused", "strict_from_fail"])
    for family, size in Counter(families.values()).most_common():
        group = {i for i in families if families[i] == family}
        count = Counter(base[i]["outcome"] for i in group)
        assert count["excluded"] == size or stages[family]
        assert sum(count.values()) == size
        outstanding = sum(base[i]["outcome"] == "unsupported" for i in group-wins)
        improved = Counter(base[i]["outcome"] for i in group & wins)
        assert improved.keys() <= {"unsupported", "refused", "fail"}
        assert improved["unsupported"] + outstanding == count["unsupported"]
        writer.writerow([family, size, *[count[k] for k in
                         ("pass", "unsupported", "excluded", "fail", "refused")],
                         len(group & survey.keys()), " ".join(dict.fromkeys(stages[family]))
                         or "excluded survey only", len(group & wins), outstanding,
                         improved["unsupported"], improved["refused"], improved["fail"]])
    print("Isolated strict passes by previous outcome",
          Counter(base[i]["outcome"] for i in wins), file=sys.stderr)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable audit assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through",type=int,choices=range(91,len(ROUNDS)+1),default=len(ROUNDS),
                        help="only include completed rounds up to this number")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--index", action="store_true", help="list all 5,217 cases")
    mode.add_argument("--generators", action="store_true", help="group all cases by generator")
    args = parser.parse_args()
    audit(index_only=args.index, generators=args.generators,through=args.through)

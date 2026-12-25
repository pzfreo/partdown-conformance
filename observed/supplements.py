"""Join separately verified B18/B22 results to the frozen exclusions by ID."""
import csv
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def read(path):
    with (HERE/path).open(newline="") as f:
        rows = list(csv.DictReader(f))
    result = {r["id"]:r for r in rows}
    assert len(rows)==len(result)
    return result


def main():
    exclusions = read("families/exclusions.csv")
    assert len(exclusions)==428
    seen = {}
    for sub,category,kind in (("exchange","STEP fixture","1e-7"),
                              ("exchange/components","STEP fixture","1e-7"),
                              ("exchange/recovery","STEP fixture","1e-7"),
                              ("exchange/markings","STEP fixture","1e-7"),
                              ("exchange/strips","STEP fixture","1e-7"),
                              ("exchange/chains","STEP fixture","1e-7"),
                              ("exchange/surfaces","STEP fixture","1e-7"),
                              ("rejections/limits","unverified rejection policy","refused-as-required"),
                              ("rejections/fillets","unverified rejection policy","refused-as-required"),
                              ("rejections/profiles","unverified rejection policy","refused-as-required"),
                              ("rejections/displacement","unverified rejection policy","refused-as-required"),
                              ("rejections/planes","unverified rejection policy","refused-as-required"),
                              ("rejections/contacts","unverified rejection policy","refused-as-required"),
                              ("rejections/joints","unverified rejection policy","refused-as-required"),
                              ("rejections/winding","unverified rejection policy","refused-as-required"),
                              ("rejections/folds","unverified rejection policy","refused-as-required"),
                              ("rejections/rolling","unverified rejection policy","refused-as-required"),
                              ("rejections/selectors","unverified rejection policy","refused-as-required"),
                              ("rejections","unverified rejection policy","refused-as-required"),
                              ("rejections/meridians","unverified rejection policy","refused-as-required")):
        selection = read(sub+"/selection.csv")
        phases=("pilot",) if sub in ("exchange/components","exchange/recovery","exchange/markings","exchange/strips","rejections/winding") else ("pilot","expand")
        assert {r["phase"] for r in selection.values()}==set(phases)
        for phase in phases:
            base = Path(sub)/phase
            live, replay = [read(base/name) for name in ("live.csv","outcomes.csv")]
            assert live.keys()==replay.keys()=={i for i,r in selection.items() if r["phase"]==phase}
            for i in live:
                assert i not in seen and exclusions[i]["exclusion"]==category
                if sub=="exchange/components" and i not in {
                    "fixture-assembly-82a4fab83ab2291b","fixture-parabola-prism-39f72df6f1225ec2",
                    "step-nist-0767b06112d3319b"}:
                    assert all((r[i]["outcome"],r[i]["result"])==("unsupported","unsupported")
                               for r in (live,replay))
                    continue
                group=selection[i]["family"]
                blocked=(sub=="rejections/folds" and (group=="Retrace" or
                         group=="Dip" and not i.endswith("013117eb896de564")))
                blocked |= sub=="exchange/markings" and i!="step-nist-929023a20ca7bd13"
                blocked |= sub=="exchange/strips" and i!="step-nist-521a271867ce2368"
                blocked |= sub=="rejections/winding" and i!="dips-past-axis-992917923c06e656"
                if (blocked or (sub=="exchange/recovery" and
                                (group=="Crossed bores" or i.startswith("fixture-void-outside-")))
                            or (sub=="rejections/planes" and group=="Crossed outline")
                            or (sub=="rejections/joints" and group=="Crossing arc")):
                    assert all((r[i]["outcome"],r[i]["result"])==("unsupported","unsupported")
                               for r in (live,replay))
                    continue
                assert all((r[i]["outcome"],r[i]["result"])==("pass",kind) for r in (live,replay))
                index = base/"cases"/i/"index.json"
                assert (HERE/index).is_file()
                # The NIST file test checks read success and validity only.
                # Do not promote the report's generic result label to a mass tier.
                seen[i] = ("Q1+Q2" if i.startswith("step-nist-") else kind),index
    w = csv.writer(sys.stdout,lineterminator="\n")
    w.writerow(["id","published_exclusion","supplement_result","index"])
    for i,row in sorted(exclusions.items()):
        w.writerow([i,row["exclusion"],*seen.get(i,("",""))])
    print(Counter(k for k,_ in seen.values()),len(exclusions)-len(seen),"remaining",file=sys.stderr)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    main()

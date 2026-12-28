"""Check the output files and numerical results against the manuscript."""
import csv
from pathlib import Path
from math import isclose, isnan
from PIL import Image


def read(name):
    with Path("generated", name+".csv").open(newline="") as file:
        return list(csv.reader(file))[1:]


def check(actual, expected, digits):
    assert len(actual)==len(expected)
    for row, target in zip(actual, expected):
        assert row[0]==target[0] and len(row)==len(target)
        for value, want, places in zip(row[1:], target[1:], digits):
            if want is None:
                assert isnan(float(value))
            else:
                assert round(float(value), places)==want, (row, target)


def verify():
    for i in range(1,16):
        with Image.open(f"generated/fig{i:02}.png") as im:
            im.verify()
    check(read("table_I"), [
        ("Star",.6695,.4400,.1350,3.26), ("Ring",.6400,.3596,.1082,3.32),
        ("Flower2",.6291,.3368,.1042,3.23), ("Chain",.6160,.2952,.0874,3.38)
    ], [4,4,4,2])
    check(read("table_II"), [
        ("0.6",.679,.922,None,None), ("0.65",.539,.758,.843,.960),
        ("0.7",.431,.622,.706,.820), ("0.75",.346,.509,.592,.701),
        ("0.8",.278,.414,.495,.598)
    ], [3]*4)
    rows = read("table_III")
    check([r[:4] for r in rows], [
        ("Star",.431,.431,0), ("Chain",.820,.763,7),
        ("Ring",.622,.531,15), ("Flower2",.706,.496,30)
    ], [3,3,0])
    assert all(isclose(float(r[-1]),2/3,abs_tol=1e-8) for r in rows)
    assert [round(float(r[2]),3) for r in read("thresholds")]==[.566,.638,.666,.708]
    for name, expected in {"Star":[.43], "Chain":[.29,1,1,1,1,.29],
                           "Flower2":[1,.98,.01,0], "Ring":[0,.12,1,1,1,1,.12,0]}.items():
        assert [round(float(r[2]),2) for r in read("nodes_"+name)]==expected
    cross = read("crossover")
    assert len(cross)==152 and {int(r[-1]) for r in cross}=={3,4,5,6}
    assert next(r[-1] for r in cross if r[:3]==["8","0.7","0.8"])=="3"
    assert next(int(r[0]) for r in read("upgrades") if float(r[1])>=2/3)==4
    print("Verified 15 figure files, Tables I–III, thresholds, placements and crossovers.")


if __name__ == "__main__":
    verify()

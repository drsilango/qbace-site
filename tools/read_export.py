#!/usr/bin/env python3
"""Inspect a QBace module export before converting it.

Run this first on any xlsx or csv from the admin panel. It reports the
sheets, the columns and one complete row, so the mapping to the page
generator is decided from what the file actually contains rather than
from a guess.

    python3 tools/read_export.py <file.xlsx>
"""
import sys, os, json

def show(df, label):
    print("\n" + "=" * 62)
    print("SHEET: %s" % label)
    print("=" * 62)
    print("rows: %d    columns: %d" % (len(df), len(df.columns)))
    print("\ncolumns, in order:")
    for i, c in enumerate(df.columns, 1):
        filled = int(df[c].notna().sum())
        sample = ""
        nn = df[c].dropna()
        if len(nn):
            sample = str(nn.iloc[0]).replace("\n", " ")
            if len(sample) > 70:
                sample = sample[:70] + "..."
        print("  %2d. %-28s %4d/%d filled   %s" % (i, str(c)[:28], filled, len(df), sample))

    if len(df):
        print("\nfirst row, in full:")
        row = df.iloc[0]
        for c in df.columns:
            v = row[c]
            if v is None or (isinstance(v, float) and v != v):
                v = "(empty)"
            v = str(v)
            print("\n  --- %s ---" % c)
            for line in v.split("\n"):
                print("      " + line)

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = sys.argv[1]
    if not os.path.exists(path):
        print("not found: %s" % path)
        sys.exit(1)

    import pandas as pd
    pd.set_option("display.max_colwidth", None)

    if path.lower().endswith((".csv", ".tsv")):
        sep = "\t" if path.lower().endswith(".tsv") else ","
        show(pd.read_csv(path, sep=sep, dtype=str), os.path.basename(path))
    else:
        xl = pd.ExcelFile(path)
        print("sheets found: %s" % ", ".join(xl.sheet_names))
        for name in xl.sheet_names:
            show(xl.parse(name, dtype=str), name)

    print("\n" + "=" * 62)
    print("The page generator needs, per question: subject, module name,")
    print("stem, four options, which option is correct, and the Identify,")
    print("Decide and Remember parts of the explanation.")
    print("=" * 62)

if __name__ == "__main__":
    main()

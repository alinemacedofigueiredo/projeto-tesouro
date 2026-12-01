# -*- coding: utf-8 -*-
"""Confere ponto por ponto a nota da Warren Rena contra os nossos dados."""
import io
import sys

import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = "data/processed/%s.csv"
SET, OUT = "2026-09-30", "2026-10-31"


def cab(t):
    print("\n" + "=" * 74 + "\n" + t + "\n" + "=" * 74)


# ---------------------------------------------------------------- detentores
cab("1. DETENTORES: nao-residentes e 10,0% ou 13,9%?")
d = pd.read_csv(P % "detentores")
print("colunas:", list(d.columns))
for c in d.columns:
    if d[c].dtype == object and c != "data":
        print("  %-12s %s" % (c, sorted(map(str, d[c].dropna().unique()))[:12]))
sub = d[d.data.isin([SET, OUT])]
piv = sub.pivot_table(index="data", columns=sub.columns[1],
                      values=[c for c in d.columns if "valor" in c
                              or "pct" in c][0], aggfunc="sum")
print()
print(piv.round(2).to_string())

# -------------------------------------------------------- detentor x titulo
cab("2. PREVIDENCIA EM NTN-B (+48,4?) E NAO-RESIDENTE EM NTN-F / LTN")
dt = pd.read_csv(P % "detentores_por_titulo")
print("colunas:", list(dt.columns))
for c in dt.columns:
    if dt[c].dtype == object and c != "data":
        print("  %-12s %s" % (c, sorted(map(str, dt[c].dropna().unique()))[:12]))
print()
print(dt[dt.data == OUT].head(10).to_string(index=False))

# -*- coding: utf-8 -*-
"""Pontos 2 e 10: emissao semanal para cada ponto da banda, e a torre de 03/27."""
import io
import sys

import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = "data/processed/%s.csv"


def cab(t):
    print("\n" + "=" * 74 + "\n" + t + "\n" + "=" * 74)


cab("A. de onde sai a emissao liquida -- resultado_mensal.csv")
rm = pd.read_csv(P % "resultado_mensal")
print("colunas:", list(rm.columns))
for col in rm.columns:
    if rm[col].dtype == object and col != "data":
        print("  %-16s %s" % (col, sorted(map(str, rm[col].dropna().unique()))[:12]))
print(rm.tail(6).to_string(index=False))

cab("B. cronograma de vencimentos -- cronograma_vencimentos.csv")
cv = pd.read_csv(P % "cronograma_vencimentos")
print("colunas:", list(cv.columns))
for col in cv.columns:
    if cv[col].dtype == object:
        print("  %-16s %s" % (col, sorted(map(str, cv[col].dropna().unique()))[:12]))
print(cv.head(8).to_string(index=False))

cab("C. reserva de liquidez -- ultimas linhas")
r = pd.read_csv(P % "reserva_liquidez").sort_values("data")
print("colunas:", list(r.columns))
print(r.tail(6).to_string(index=False))

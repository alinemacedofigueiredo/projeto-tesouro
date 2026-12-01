# -*- coding: utf-8 -*-
"""Mede o que os pontos 2, 7 e 10 dela exigem. Nada estimado.

7)  o custo 12m da DPMFi em dez/25 era 8,97%? Imprime a SERIE TODA, nivel por
    nivel e entidade por entidade, para ver se eu peguei a linha certa.
2)  quanto emitir por semana para fechar no piso / meio / teto da banda.
10) a torre de marco/27 contra o colchao.
"""
import io
import sys

import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = "data/processed/%s.csv"
OUT_MES, DEZ = "2026-10-31", "2025-12-31"


def cab(t):
    print("\n" + "=" * 74 + "\n" + t + "\n" + "=" * 74)


# ============================================================ 7. CUSTO 12m
cab("7. CUSTO ACUMULADO 12m -- a serie toda, por nivel e entidade")
cm = pd.read_csv(P % "custo_medio")
print("colunas:", list(cm.columns))
print("medidas:", sorted(cm['medida'].dropna().unique()))
print("niveis :", sorted(cm['nivel'].dropna().unique()))
print("entidades:", sorted(map(str, cm['entidade'].dropna().unique())))

for medida in sorted(cm["medida"].dropna().unique()):
    sub = cm[cm["medida"] == medida]
    for (nivel, ent), g in sub.groupby(["nivel", "entidade"], dropna=False):
        s = g.set_index("data")["custo_aa_pct"].sort_index()
        s12 = s[s.index >= "2025-10-31"]
        if s12.empty:
            continue
        print("\n%-13s %-6s %-22s  n=%d" % (medida, nivel, str(ent), len(s)))
        print("   " + "  ".join("%s=%.2f" % (d[2:7], v)
                                for d, v in s12.items()))

# ======================================================= 2. EMISSAO SEMANAL
cab("2. QUANTO EMITIR POR SEMANA ATE 31/12 PARA CAIR EM CADA PONTO DA BANDA")
c = pd.read_csv(P % "composicao_dpf")
piv = c.pivot_table(index="data", columns="indexador",
                    values="valor_milhoes", aggfunc="sum")
piv["TOTAL"] = piv.sum(axis=1)
est_out = piv.loc[OUT_MES, "TOTAL"] / 1000
est_dez = piv.loc[DEZ, "TOTAL"] / 1000
print("estoque DPF out/26 = %.1f bi | dez/25 = %.1f bi" % (est_out, est_dez))

# carrego medido: variacao do estoque menos emissao liquida, dez/25 -> out/26
em = pd.read_csv(P % "emissao_resgate")
print("\nemissao_resgate colunas:", list(em.columns))
for col in em.columns:
    if em[col].dtype == object and col != "data":
        print("  %-14s %s" % (col, sorted(map(str, em[col].dropna().unique()))[:10]))

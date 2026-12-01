# -*- coding: utf-8 -*-
"""Testa a formula do indice de liquidez e monta a conta da emissao semanal."""
import io
import sys

import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
P = "data/processed/%s.csv"


def cab(t):
    print("\n" + "=" * 74 + "\n" + t + "\n" + "=" * 74)


cv = pd.read_csv(P % "cronograma_vencimentos")
r = pd.read_csv(P % "reserva_liquidez").sort_values("data")

cab("1. O INDICE E 'colchao / vencimento medio mensal'? testa em varias datas")
print("refs no cronograma:", sorted(cv.data_referencia.unique())[-6:])
for ref in sorted(cv.data_referencia.unique())[-6:]:
    m = cv[(cv.data_referencia == ref) & (cv.faixa == "mensal")]
    s = m.groupby("mes_vencimento")["valor_milhoes"].sum().sort_index()
    linha = r[r.data == ref]
    if linha.empty or s.empty:
        continue
    res = linha.reserva_milhoes.iloc[0]
    pub = linha.indice_liquidez_meses.iloc[0]
    for n in (12, 6):
        venc = s.iloc[:n].sum()
        if venc <= 0:
            continue
        print("%s  colchao=%8.1f bi | %2dm venc=%8.1f bi | media=%7.1f"
              " | calc=%5.2f  publicado=%5.2f  dif=%+5.2f"
              % (ref, res / 1000, n, venc / 1000, venc / n / 1000,
                 res / (venc / n), pub, res / (venc / n) - pub))
    # cobertura: ate que mes o colchao chega
    ac, ate = 0.0, None
    for d, v in s.items():
        if ac + v > res:
            break
        ac += v
        ate = d
    print("        cobertura integral ate %s (%.1f bi), sobra %.1f bi"
          % (ate, ac / 1000, (res - ac) / 1000))

cab("2. A TORRE DE MARCO/27, do cronograma de 31/10/2026")
m = cv[(cv.data_referencia == "2026-10-31") & (cv.faixa == "mensal")]
s = m.groupby("mes_vencimento")["valor_milhoes"].sum().sort_index()
res = r[r.data == "2026-10-31"].reserva_milhoes.iloc[0]
torre = s.get("2027-03-31", float("nan"))
print("torre 03/2027 = %.1f bi   colchao = %.1f bi   colchao/torre = %.2fx"
      % (torre / 1000, res / 1000, res / torre))
ac = s.loc[:"2027-03-31"].sum()
print("vencimentos de nov/26 a mar/27 = %.1f bi -> colchao cobre e sobram "
      "%.1f bi" % (ac / 1000, (res - ac) / 1000))
det = m[m.mes_vencimento == "2027-03-31"].groupby("grupo_titulo")[
    "valor_milhoes"].sum()
print("\ncomposicao da torre (R$ bi):")
print((det / 1000).round(1).to_string())

cab("3. EMISSAO SEMANAL PARA CADA PONTO DA BANDA (alvo 31/12/2026)")
c = pd.read_csv(P % "composicao_dpf")
piv = c.pivot_table(index="data", columns="indexador",
                    values="valor_milhoes", aggfunc="sum")
EST_OUT = piv.loc["2026-10-31"].sum() / 1000
EST_DEZ25 = piv.loc["2025-12-31"].sum() / 1000
print("estoque out/26 = %.1f | dez/25 = %.1f" % (EST_OUT, EST_DEZ25))

f = pd.read_csv(P % "funding_por_indexador")
f = f[f.esfera == "DPMFi"]
fp = f.pivot_table(index="data", columns="operacao", values="valor_milhoes",
                   aggfunc="sum")
fp["liquida"] = fp.get("emissao", 0) - fp.get("resgate", 0)
no_ano = fp.loc["2026-01-31":"2026-10-31", "liquida"].sum() / 1000
print("emissao liquida DPMFi acumulada 2026 (jan a out) = %+.1f bi" % no_ano)
print("   bruto emitido no ano = %.1f bi | resgatado = %.1f bi"
      % (fp.loc["2026-01-31":"2026-10-31", "emissao"].sum() / 1000,
         fp.loc["2026-01-31":"2026-10-31", "resgate"].sum() / 1000))

VAR = EST_OUT - EST_DEZ25
CARREGO = VAR - no_ano
print("\nvariacao do estoque = %+.1f | liquida = %+.1f | carrego = %+.1f"
      " (%.1f/mes)" % (VAR, no_ano, CARREGO, CARREGO / 10))

venc_nov = s.get("2026-11-30", 0) / 1000
venc_dez = s.get("2026-12-31", 0) / 1000
print("vencimentos nov/26 = %.1f bi | dez/26 = %.1f bi" % (venc_nov, venc_dez))

base = EST_OUT + 2 * CARREGO / 10
print("\nestoque projetado 31/12 so com carrego, SEM emissao liquida = %.1f"
      % base)
print("\nbanda do DPF 2026 revisado: 9.700 a 10.300 (meio 10.000)")
for nome, alvo in (("piso", 9700.0), ("meio", 10000.0), ("teto", 10300.0)):
    falta = alvo - base
    print("  %-5s %8.1f -> precisa de %+8.1f bi de emissao LIQUIDA" %
          (nome, alvo, falta))

# -*- coding: utf-8 -*-
"""Relatorio do RMD de outubro/2026 -- parte 1: medir e desenhar.

Regra deste arquivo: numero nenhum e digitado a partir de lembranca.
  * OFICIAL = lido do texto da apresentacao do RMD de outubro (PDF do Tesouro),
    com a pagina anotada. Esses prevalecem, por decisao dela.
  * medido  = calculado aqui, dos CSVs de data/processed.
Quando os dois existem para a mesma coisa, o script COMPARA e grita se diferir.

Grava: PNGs em <scratch>/rel2/*.png e o contexto em <scratch>/rel2/ctx.json
"""
import io
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False      # senao "R$" vira formula
import matplotlib.pyplot as plt                                   # noqa: E402
import pandas as pd                                               # noqa: E402

sys.path.insert(0, "src")
from tesouro.graficos import estilo                               # noqa: E402

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
estilo.aplicar_estilo()

SAIDA = os.path.join(os.environ.get("SCRATCH", "."), "rel2")
os.makedirs(SAIDA, exist_ok=True)
P = "data/processed/%s.csv"
DEZ, SET, OUT = "2025-12-31", "2026-09-30", "2026-10-31"

AZUL, VERDE, VERM, CINZA, BANDA = "#1f6feb", "#1a7f37", "#c00000", "#8b949e", \
    "#bf8700"
problemas = []


def confere(rotulo, medido, oficial, tol=0.15):
    """Compara o nosso numero com o publicado. Tolerancia em unidades."""
    d = medido - oficial
    ok = abs(d) <= tol
    print("   %-46s medido %10.2f  oficial %10.2f  dif %+7.2f  %s"
          % (rotulo, medido, oficial, d, "ok" if ok else "<<< DIVERGE"))
    if not ok:
        problemas.append((rotulo, medido, oficial, d))
    return oficial


def cab(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


# =========================================================== OFICIAL (do PDF)
# Apresentacao-RMD Outubro26.pdf. Pagina entre parenteses.
O = dict(
    est_dez=8635.1, est_set=9383.0, est_out=9500.6,              # (5)
    dpmfi_out=9139.1,                                            # (5)
    pref_out=1977.8, ipca_out=2232.3, flut_out=4930.0,           # (5)
    camb_out=360.4,                                              # (5)
    pref_set=1983.6, ipca_set=2213.6, flut_set=4841.5,           # (5)
    camb_set=344.3,                                              # (5)
    liq_out_dpf=4.45, liq_out_dpmfi=5.43,                        # (4)
    liq_ano_dpf=-32.1, juros_ano=897.6, var_ano=865.5,           # (5)
    juros_out=113.2, var_out=117.6,                              # (5)
    emis_out_dpmfi=138.01, resg_out_dpmfi=132.57,                # (4)
    resg_td_out=7.69,                                            # (11)
    pref_liq=-25.59, ipca_liq=-2.17, flut_liq=33.19,             # (4)
    custo_dpf_set=12.63, custo_dpf_out=12.72,                    # (9)
    custo_dpmfi_set=13.03, custo_dpmfi_out=12.99,                # (9)
    cme_set=13.89, cme_out=13.78, cme_dez=13.81,                 # (9)
    custo_dpmfi_dez=12.65,                                       # (9)
    prazo_dpf_set=4.10, prazo_dpf_out=4.04,                      # (8)
    prazo_emis_set=4.58, prazo_emis_out=3.89,                    # (8)
    vinc_set=19.95, vinc_out=20.29,                              # (8)
    res_set=1272.56, res_out=1254.09, idx_set=7.71, idx_out=8.10,  # (10)
    of_out=125.3, of_nov=108.6,                                  # (14)
    of_out_flut=31.5, of_out_pref=72.2, of_out_ipca=21.7,        # (14)
    of_nov_flut=22.4, of_nov_pref=70.7, of_nov_ipca=15.5,        # (14)
    det_instfin=-1.5, det_fundos=-33.2, det_prev=62.4,           # (7)
    det_naores=47.7,                                             # (7)
)

# ============================================================ 1. ESTOQUE
cab("1. ESTOQUE E COMPOSICAO")
c = pd.read_csv(P % "composicao_dpf")
piv = c.pivot_table(index="data", columns="indexador",
                    values="valor_milhoes", aggfunc="sum") / 1000
piv["TOTAL"] = piv.sum(axis=1)
confere("estoque DPF dez/25", piv.loc[DEZ, "TOTAL"], O["est_dez"])
confere("estoque DPF set/26", piv.loc[SET, "TOTAL"], O["est_set"])
confere("estoque DPF out/26", piv.loc[OUT, "TOTAL"], O["est_out"])

CHAVES = [("Prefixado", "pref"), ("Índice Preços", "ipca"),
          ("Taxa Flutuante", "flut"), ("Câmbio", "camb")]
pct_out, pct_set = {}, {}
for col, k in CHAVES:
    confere("estoque %s out/26" % k, piv.loc[OUT, col], O["%s_out" % k])
    pct_out[k] = O["%s_out" % k] / O["est_out"] * 100
    pct_set[k] = O["%s_set" % k] / O["est_set"] * 100
print("   composicao out/26: " + "  ".join(
    "%s=%.2f%%" % (k, v) for k, v in pct_out.items()))
print("   composicao set/26: " + "  ".join(
    "%s=%.2f%%" % (k, v) for k, v in pct_set.items()))

b = pd.read_csv("referencia/paf_bandas.csv")
b26 = b[(b.ano == 2026) & (b.versao == "revisado")].set_index("indicador")
BANDAS = {k: (b26.loc[i, "minimo"], b26.loc[i, "maximo"]) for k, i in
          (("pref", "prefixado_pct"), ("ipca", "indice_precos_pct"),
           ("flut", "taxa_flutuante_pct"), ("camb", "cambio_pct"))}
PISO, TETO = b26.loc["estoque_bilhoes", ["minimo", "maximo"]]
B_PRAZO = tuple(b26.loc["prazo_medio_anos", ["minimo", "maximo"]])
B_VINC = tuple(b26.loc["vincendo_12m_pct", ["minimo", "maximo"]])
print("   bandas: %s | estoque %.0f-%.0f | prazo %.1f-%.1f | vinc %.0f-%.0f"
      % (BANDAS, PISO, TETO, B_PRAZO[0], B_PRAZO[1], B_VINC[0], B_VINC[1]))

# rolagem ate 25/11
import datetime as dt                                             # noqa: E402
from tesouro import rolagem                                       # noqa: E402

rol = rolagem.estoque_em(dt.date(2026, 11, 25))
EST_HOJE = rol.sum() / 1000
pct_hoje = {k: rol[col] / rol.sum() * 100 for col, k in CHAVES}
print("   rolado 25/11: total %.1f | %s" % (
    EST_HOJE, "  ".join("%s=%.2f%%" % (k, v) for k, v in pct_hoje.items())))

# ============================================================ 2. EMISSAO
cab("2. EMISSAO, RESGATE E O VENCIMENTO QUE EXPLICA OUTUBRO")
e = pd.read_csv(P % "estoque_titulos_vencimento")
v = e[(e.data == SET) & e.vencimento.astype(str).str.startswith("2026-10")]
LTN_OUT = v.financeiro_milhoes.sum() / 1000
print("   vencimentos de out/26 no estoque de 30/09:")
print(v[["titulo", "vencimento", "financeiro_milhoes"]].to_string(index=False))

la = pd.read_csv(P % "leiloes", parse_dates=["data_leilao", "data_liquidacao"])
lb = pd.read_csv(P % "leiloes_recentes",
                 parse_dates=["data_leilao", "data_liquidacao"])
L = pd.concat([la, lb], ignore_index=True)
out_mes = L[(L.data_leilao >= "2026-10-01") & (L.data_leilao <= "2026-10-31")]
rec = out_mes[out_mes.tipo_leilao.isin(["Compra", "Extra Compra"])]
RECOMPRA = rec.financeiro_milhoes.sum() / 1000
rec_papel = (rec.groupby("titulo").financeiro_milhoes.sum() / 1000).round(2)
print("   recompra de out/26: %.2f bi  %s" % (RECOMPRA, dict(rec_papel)))

# ofertas publicas por liquidacao (e assim que a tabela oficial fecha)
GRP = {"LFT": "flut", "LTN": "pref", "NTN-F": "pref", "NTN-B": "ipca"}
vd = L[L.tipo_leilao.isin(["Venda", "Extra Venda"])]
om = vd[(vd.data_liquidacao >= "2026-10-01")
        & (vd.data_liquidacao <= "2026-10-31")]
s = om.assign(g=om.titulo.map(GRP)).groupby("g").financeiro_milhoes.sum() / 1000
for k in ("flut", "pref", "ipca"):
    confere("ofertas publicas out/26 %s" % k, s.get(k, 0),
            O["of_out_%s" % k], 0.5)
confere("ofertas publicas out/26 total", s.sum(), O["of_out"], 0.5)

RESG_OP = O["resg_out_dpmfi"] - O["resg_td_out"]
LIQ_OP = O["of_out"] - RESG_OP
print("   resgates de ofertas publicas = %.2f - %.2f = %.2f"
      % (O["resg_out_dpmfi"], O["resg_td_out"], RESG_OP))
print("   liquida de ofertas publicas  = %.2f - %.2f = %+.2f bi"
      % (O["of_out"], RESG_OP, LIQ_OP))
RESIDUO_RESG = O["resg_out_dpmfi"] - (LTN_OUT + RECOMPRA + O["resg_td_out"])
print("   resgates nomeados: LTN %.2f + recompra %.2f + TD %.2f = %.2f"
      " (residuo %.2f)" % (LTN_OUT, RECOMPRA, O["resg_td_out"],
                           LTN_OUT + RECOMPRA + O["resg_td_out"],
                           RESIDUO_RESG))

# vendas liquidas acumuladas e ritmo semanal


def ritmo(ini, fim):
    s_ = L[(L.data_leilao >= ini) & (L.data_leilao <= fim)]
    ven = s_[s_.tipo_leilao.isin(["Venda", "Extra Venda"])]
    com = s_[s_.tipo_leilao.isin(["Compra", "Extra Compra"])]
    liq = (ven.financeiro_milhoes.sum() - com.financeiro_milhoes.sum()) / 1000
    sem = ven.data_leilao.dt.to_period("W").nunique()
    return liq, sem, liq / sem


VL_OUT, _, _ = ritmo("2026-01-01", "2026-10-31")
VL_NOV, SEM26, RITMO26 = ritmo("2026-01-01", "2026-11-26")
_, _, RITMO25 = ritmo("2025-01-01", "2025-12-31")
print("   vendas liquidas: ate 31/10 %.1f | ate 26/11 %.1f (%d semanas,"
      " %.1f/sem) | 2025 %.1f/sem" % (VL_OUT, VL_NOV, SEM26, RITMO26, RITMO25))

# serie mensal de emissao e resgate da DPMFi, MEDIDA, e conferida contra os
# numeros do grafico do Anexo 1.3. Na primeira versao eu digitei essas series
# lendo a camada de texto do PDF e troquei resgates por emissoes.
PDF_EMIS = [163, 169, 65, 146, 143, 93, 201, 166, 149, 198, 211, 189, 138]
PDF_RESG = [120, 27, 5, 213, 40, 396, 133, 31, 6, 260, 295, 186, 133]
fu = pd.read_csv(P % "funding_por_indexador")
fu = fu[fu.esfera == "DPMFi"]
FLUXO = fu.pivot_table(index="data", columns="operacao",
                       values="valor_milhoes", aggfunc="sum") / 1000
FLUXO = FLUXO.loc["2025-10-31":OUT]
FLUXO["liquida"] = FLUXO["emissao"] - FLUXO["resgate"]
print("   serie mensal da DPMFi, medida contra o grafico do Anexo 1.3:")
for i, (d_, linha) in enumerate(FLUXO.iterrows()):
    confere("  %s emissao" % d_[:7], linha["emissao"], PDF_EMIS[i], 1.0)
    confere("  %s resgate" % d_[:7], linha["resgate"], PDF_RESG[i], 1.0)
confere("liquida acumulada 2026 (jan-out)",
        FLUXO.loc["2026-01-31":OUT, "liquida"].sum(), -56.1, 0.5)

# ============================================================ 3. A BANDA
cab("3. QUANTO EMITIR POR SEMANA PARA CADA PONTO DA BANDA")
CARREGO_MES = O["juros_ano"] / 10
BASE_DEZ = O["est_out"] + 2 * CARREGO_MES
print("   carrego medio 2026 = %.2f bi/mes (publicado, nao residuo)"
      % CARREGO_MES)
print("   nov+dez a esse ritmo = %.1f bi -> fecha em %.1f" %
      (2 * CARREGO_MES, BASE_DEZ))
print("   (a ritmo de outubro, %.1f bi -> fecha em %.1f)"
      % (2 * O["juros_out"], O["est_out"] + 2 * O["juros_out"]))

from tesouro import calendario_leiloes as cl                      # noqa: E402

dias = [d for d in cl.dias_possiveis(dt.date(2026, 12, 2), dt.date(2026, 12, 31))
        if not cl.fora_pela_regra_do_fim_do_ano(d)]
N_DIAS = len(dias)
N_SEM = len(set(d.isocalendar()[1] for d in dias))
print("   dias de leilao restantes: %d em %d semanas (%s)"
      % (N_DIAS, N_SEM, ", ".join(d.strftime("%d/%m") for d in dias)))

cv = pd.read_csv(P % "cronograma_vencimentos")
men = cv[(cv.data_referencia == OUT) & (cv.faixa == "mensal")]
VENC = (men.groupby("mes_vencimento").valor_milhoes.sum() / 1000).sort_index()
VENC_DEZ = VENC.get("2026-12-31", 0.0)
VENC_12M = VENC.iloc[:12].sum()
TORRE = VENC.get("2027-03-31", 0.0)
torre_papel = (men[men.mes_vencimento == "2027-03-31"]
               .groupby("grupo_titulo").valor_milhoes.sum() / 1000)
print("   vencimentos: dez/26 %.1f | 12 meses %.1f | torre 03/27 %.1f"
      % (VENC_DEZ, VENC_12M, TORRE))
print("   torre por papel: %s" % dict(torre_papel.round(1)))

ALVOS = {}
for nome, alvo in (("piso", PISO), ("meio", (PISO + TETO) / 2), ("teto", TETO)):
    falta = alvo - BASE_DEZ
    ALVOS[nome] = (alvo, falta, falta / N_SEM, falta / N_SEM / RITMO26)
    print("   %-5s %7.0f -> falta %+8.1f -> %+7.1f bi/semana (%.1fx o ritmo"
          " liquido do ano)" % (nome, alvo, falta, falta / N_SEM,
                                falta / N_SEM / RITMO26))

# ============================================================ 4. COLCHAO
cab("4. COLCHAO, COBERTURA E A TORRE")
res = pd.read_csv(P % "reserva_liquidez").set_index("data").sort_index()
confere("reserva out/26", res.loc[OUT, "reserva_milhoes"] / 1000, O["res_out"])
confere("indice de liquidez out/26", res.loc[OUT, "indice_liquidez_meses"],
        O["idx_out"], 0.01)
PRU = res.loc[OUT, "valor_prudencial_milhoes"] / 1000
ac, ATE = 0.0, None
for d_, v_ in VENC.items():
    if ac + v_ > O["res_out"]:
        break
    ac += v_
    ATE = d_
COB_ACUM, COB_ATE = ac, ATE
VENC_ATE_TORRE = VENC.loc[:"2027-03-31"].sum()
print("   colchao %.1f | prudencial(3m) %.1f | cobre integral ate %s (%.1f bi)"
      % (O["res_out"], PRU, COB_ATE, COB_ACUM))
print("   torre %.1f -> colchao/torre = %.2fx | pagando tudo ate ela (%.1f)"
      " sobram %.1f" % (TORRE, O["res_out"] / TORRE, VENC_ATE_TORRE,
                        O["res_out"] - VENC_ATE_TORRE))

# ============================================================ 5. DETENTORES
cab("5. DETENTORES")
det = pd.read_csv(P % "detentores")
dpiv = det.pivot_table(index="data", columns="detentor",
                       values="valor_milhoes", aggfunc="sum") / 1000
dpct = dpiv.div(dpiv.sum(axis=1), axis=0) * 100
NOMES = {"Instituições Financeiras 1": "Inst. Financeiras",
         "Fundos de Investimento 2": "Fundos",
         "Previdência 3": "Previdência",
         "Não-residentes 4": "Não-residentes",
         "Governo 5": "Governo", "Seguradoras 6": "Seguradoras",
         "Outros 7": "Outros", "Tesouro Direto": "Tesouro Direto"}
DET = {}
for col, curto in NOMES.items():
    DET[curto] = dict(dif=dpiv.loc[OUT, col] - dpiv.loc[SET, col],
                      pct_set=dpct.loc[SET, col], pct_out=dpct.loc[OUT, col])
for k, chave in (("Inst. Financeiras", "det_instfin"), ("Fundos", "det_fundos"),
                 ("Previdência", "det_prev"),
                 ("Não-residentes", "det_naores")):
    confere("variacao %s" % k, DET[k]["dif"], O[chave], 0.2)
print("   nao-residentes: %.2f%% -> %.2f%%  (o 13,9%% do PDF e Demais Grupos)"
      % (DET["Não-residentes"]["pct_set"],
         DET["Não-residentes"]["pct_out"]))

dt_ = pd.read_csv(P % "detentores_por_titulo")
ss = dt_[dt_.data.isin([SET, OUT])]
prev = ss[ss.detentor == "Previdência"].pivot_table(
    index="titulo", columns="data", values="valor_milhoes", aggfunc="sum") / 1000
PREV_PAPEL = (prev[OUT] - prev[SET]).round(2).to_dict()
tot_t = ss.pivot_table(index="titulo", columns="data",
                       values="valor_milhoes", aggfunc="sum")
nr = ss[ss.detentor == "Não-residente"].pivot_table(
    index="titulo", columns="data", values="valor_milhoes", aggfunc="sum")
NR_PCT = {t: (nr.loc[t, SET] / tot_t.loc[t, SET] * 100,
              nr.loc[t, OUT] / tot_t.loc[t, OUT] * 100) for t in nr.index}
print("   previdencia por papel: %s" % PREV_PAPEL)
print("   nao-residente por papel (set->out %%): %s"
      % {k: (round(a, 2), round(bb, 2)) for k, (a, bb) in NR_PCT.items()})

# ============================================================ 6. PRAZO
cab("6. PRAZO MEDIO DAS EMISSOES")
pe = pd.read_csv(P % "prazo_medio_emissoes")
pp = pe.pivot_table(index="data", columns="indexador", values="prazo_anos")
PRAZO = {}
for col in pp.columns:
    if "NBCE" in col:
        continue
    PRAZO[col] = (pp.loc[DEZ, col], pp.loc[SET, col], pp.loc[OUT, col])
    print("   %-18s dez/25 %.2f  set/26 %.2f  out/26 %.2f" % ((col,) + PRAZO[col]))
print("   OFICIAL agregado DPMFi: %.2f -> %.2f anos (o CSV so tem a abertura)"
      % (O["prazo_emis_set"], O["prazo_emis_out"]))

# ============================================================== GRAFICOS
cab("GRAFICOS")
# strftime devolve "Nov/26" e "Dec/26" em ingles nesta maquina.
MES_PT = ("jan", "fev", "mar", "abr", "mai", "jun",
          "jul", "ago", "set", "out", "nov", "dez")


def mes_pt(quando):
    q = pd.Timestamp(quando)
    return "%s/%02d" % (MES_PT[q.month - 1], q.year % 100)


MESES = ["dez/25", "jan/26", "fev/26", "mar/26", "abr/26", "mai/26", "jun/26",
         "jul/26", "ago/26", "set/26", "out/26"]


def g_banda(ax):
    """Estoque contra a banda, e o que falta ate 31/12."""
    serie = piv.loc["2025-12-31":, "TOTAL"]
    x = pd.to_datetime(serie.index)
    ax.axhspan(PISO, TETO, color=BANDA, alpha=0.13,
               label="banda do PAF 2026: %s a %s"
               % (_br(PISO, 0), _br(TETO, 0)))
    ax.axhline(PISO, color=BANDA, lw=1.1, ls="--")
    ax.axhline(TETO, color=BANDA, lw=1.1, ls="--")
    ax.plot(x, serie.values, color=AZUL, lw=2.3, marker="o", ms=3.5,
            label="estoque do DPF (RMD)")
    ax.plot([pd.Timestamp("2026-11-25")], [EST_HOJE], marker="D", ms=6,
            color=VERDE, label="rolado até 25/11: %s" % _br(EST_HOJE, 1))
    ax.plot([pd.Timestamp("2026-12-31")], [BASE_DEZ], marker="*", ms=12,
            color=VERM, label="31/12 s\u00f3 com carrego: %s" % _br(BASE_DEZ, 1))
    ax.annotate("%s abaixo do piso" % _br(PISO - O["est_out"], 1),
                xy=(x[-1], O["est_out"]), xytext=(-10, -34),
                textcoords="offset points", fontsize=8.5, color=VERM,
                ha="right", arrowprops=dict(arrowstyle="->", color=VERM, lw=1))
    ax.set_ylabel("R$ bi")
    ax.set_ylim(8400, 10500)
    marcas = list(x) + [pd.Timestamp("2026-12-31")]
    ax.set_xticks(marcas)
    ax.set_xticklabels([mes_pt(m) for m in marcas], fontsize=8, rotation=45,
                       ha="right")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("O estoque e a banda: a distância que sobrou para "
                 "dezembro", loc="left", fontsize=11, weight="bold")


def g_liquida(ax):
    """Emissao, resgate e liquida da DPMFi, mes a mes. Medido, nao digitado."""
    rot = [mes_pt(d) for d in FLUXO.index]
    ix = list(range(len(FLUXO)))
    ax.bar([i - 0.2 for i in ix], FLUXO["emissao"].values, width=0.4,
           color=AZUL, label="emiss\u00f5es")
    ax.bar([i + 0.2 for i in ix], FLUXO["resgate"].values, width=0.4,
           color=CINZA, label="resgates")
    ax.plot(ix, FLUXO["liquida"].values, color=VERM, lw=2.2, marker="o", ms=4,
            label="l\u00edquida do m\u00eas")
    ax.axhline(0, color="#16191d", lw=0.9)
    ax.set_xticks(ix)
    ax.set_xticklabels(rot, fontsize=8, rotation=45, ha="right")
    ax.set_ylabel("R$ bi")
    k = len(ix) - 1
    ax.annotate("resgate de %s bi,\ndos quais %s\nda LTN 01/10"
                % (_br(FLUXO["resgate"].iloc[-1], 1), _br(LTN_OUT, 1)),
                xy=(k + 0.2, FLUXO["resgate"].iloc[-1]), xytext=(-104, 86),
                textcoords="offset points", fontsize=8.2,
                arrowprops=dict(arrowstyle="->", lw=1))
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper left")
    ax.set_title("Emiss\u00f5es e resgates da DPMFi, m\u00eas a m\u00eas",
                 loc="left", fontsize=11, weight="bold")


def g_composicao(ax):
    """Posicao dentro da propria banda: 0 = piso, 1 = teto.

    Com o eixo em % absoluto (0 a 53) a folga de cada indicador -- que e o
    assunto -- ocupava poucos pixels e nao se via.
    """
    rot = {"pref": "Prefixado", "ipca": "\u00cdndice de pre\u00e7os",
           "flut": "Taxa flutuante", "camb": "C\u00e2mbio"}
    ks = ["pref", "ipca", "flut", "camb"]

    def pos(valor, k):
        lo, hi = BANDAS[k]
        return (valor - lo) / (hi - lo)

    ax.axvspan(0, 1, color=BANDA, alpha=0.13)
    for borda in (0, 1):
        ax.axvline(borda, color=BANDA, lw=1.4)
    for i, k in enumerate(ks):
        ax.plot([pos(pct_set[k], k), pos(pct_out[k], k)], [i, i],
                color="#d6dae0", lw=2.4, zorder=1, solid_capstyle="round")
        ax.scatter(pos(pct_set[k], k), i, s=44, color=CINZA, zorder=3,
                   label="set/26" if i == 0 else None)
        ax.scatter(pos(pct_hoje[k], k), i, s=52, color=VERDE, marker="D",
                   zorder=4, label="rolado 25/11" if i == 0 else None)
        ax.scatter(pos(pct_out[k], k), i, s=96, color=AZUL, zorder=5,
                   label="out/26 (RMD)" if i == 0 else None)
        ax.text(pos(pct_out[k], k), i - 0.30, "%s%%" % _br(pct_out[k]),
                fontsize=8.8, ha="center", color=AZUL, weight="bold")
        folga = min(pct_out[k] - BANDAS[k][0], BANDAS[k][1] - pct_out[k])
        perto = "piso" if pct_out[k] - BANDAS[k][0] < \
            BANDAS[k][1] - pct_out[k] else "teto"
        ax.text(1.06, i, "%s pp do %s" % (_br(folga), perto), fontsize=8.2,
                va="center", color="#5b6470")
    ax.set_yticks(range(len(ks)))
    ax.set_yticklabels(["%s\n%s a %s%%" % (rot[k], _br(BANDAS[k][0], 0),
                                           _br(BANDAS[k][1], 0)) for k in ks],
                       fontsize=8.8)
    ax.invert_yaxis()
    ax.set_xlim(-0.14, 1.42)
    ax.set_xticks([0, 0.5, 1])
    ax.set_xticklabels(["piso", "meio da banda", "teto"], fontsize=8.6)
    ax.set_ylim(len(ks) - 0.45, -0.75)
    ax.legend(frameon=False, fontsize=8, loc="upper right", ncol=3)
    ax.set_title("Onde cada indicador est\u00e1 dentro da sua banda",
                 loc="left", fontsize=11, weight="bold")


def g_custo(ax):
    """Custo do estoque e das emissoes da DPMFi, 12 meses."""
    cm = pd.read_csv(P % "custo_medio", parse_dates=["data"])
    ag = cm[(cm.nivel == "DPMFi") & cm.entidade.isna() & cm.titulo.isna()]
    pv = ag.pivot_table(index="data", columns="medida", values="custo_aa_pct")
    pv = pv[pv.index >= "2021-01-01"]
    ax.plot(pv.index, pv["acum_12m"], color=AZUL, lw=2.2,
            label="custo do estoque")
    ax.plot(pv.index, pv["emissoes_12m"], color=VERM, lw=2.2,
            label="custo das emissões")
    ax.fill_between(pv.index, pv["acum_12m"], pv["emissoes_12m"],
                    where=pv["emissoes_12m"] >= pv["acum_12m"],
                    color=VERM, alpha=0.10)
    ax.scatter([pd.Timestamp(OUT)] * 2, [O["custo_dpmfi_out"], O["cme_out"]],
               s=44, color=["#16191d", "#16191d"], zorder=5)
    ax.annotate("%s%%" % _br(O["custo_dpmfi_out"]), xy=(pd.Timestamp(OUT),
                O["custo_dpmfi_out"]), xytext=(8, -12),
                textcoords="offset points", fontsize=9, color=AZUL,
                weight="bold")
    ax.annotate("%s%%" % _br(O["cme_out"]), xy=(pd.Timestamp(OUT), O["cme_out"]),
                xytext=(8, 4), textcoords="offset points", fontsize=9,
                color=VERM, weight="bold")
    ax.set_ylabel("% a.a., acumulado em 12 meses")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("Custo médio da DPMFi: estoque e emissões",
                 loc="left", fontsize=11, weight="bold")


def g_prazo(ax):
    """Prazo medio das emissoes por indexador, dez/25 -> out/26."""
    ks = [k for k in PRAZO]
    x = range(len(ks))
    ax.bar([i - 0.22 for i in x], [PRAZO[k][0] for k in ks], width=0.22,
           color=CINZA, label="dez/25")
    ax.bar([i for i in x], [PRAZO[k][1] for k in ks], width=0.22,
           color="#9ecbff", label="set/26")
    ax.bar([i + 0.22 for i in x], [PRAZO[k][2] for k in ks], width=0.22,
           color=AZUL, label="out/26")
    for i, k in enumerate(ks):
        ax.text(i + 0.22, PRAZO[k][2] + 0.09, _br(PRAZO[k][2]), ha="center",
                fontsize=8.3, color=AZUL, weight="bold")
    ax.set_xticks(list(x))
    ax.set_xticklabels(ks, fontsize=9)
    ax.set_ylabel("anos")
    ax.legend(frameon=False, fontsize=8, ncol=3)
    ax.set_title("Prazo médio das emissões, por indexador "
                 "(agregado DPMFi: %s → %s anos)"
                 % (_br(O["prazo_emis_set"]), _br(O["prazo_emis_out"])),
                 loc="left", fontsize=10.4, weight="bold")


def g_detentores(ax):
    """Variacao do estoque por grupo, set->out."""
    itens = sorted(((v["dif"], k) for k, v in DET.items()))
    vals = [i[0] for i in itens]
    nomes = [i[1] for i in itens]
    ax.barh(range(len(vals)), vals,
            color=[VERDE if x >= 0 else VERM for x in vals])
    ax.set_yticks(range(len(vals)))
    ax.set_yticklabels(nomes, fontsize=9)
    ax.axvline(0, color="#16191d", lw=0.8)
    for i, x in enumerate(vals):
        ax.text(x + (2.2 if x >= 0 else -2.2), i,
                ("+" if x >= 0 else "") + _br(x, 1), va="center",
                ha="left" if x >= 0 else "right", fontsize=8.3)
    ax.set_xlim(min(vals) * 1.5, max(vals) * 1.4)
    ax.set_xlabel("variação do estoque em poder do grupo, "
                  "set → out (R$ bi)")
    ax.set_title("Quem comprou e quem vendeu em outubro", loc="left",
                 fontsize=11, weight="bold")


def g_colchao(ax):
    """Reserva e indice, com o prudencial."""
    s_ = res[res.index >= "2024-10-31"]
    x = pd.to_datetime(s_.index)
    ax.bar(x, s_["reserva_milhoes"] / 1000, width=20, color=AZUL, alpha=0.55,
           label="reserva de liquidez")
    ax.plot(x, s_["valor_prudencial_milhoes"] / 1000, color=CINZA, lw=1.4,
            ls="--", label="valor prudencial (3 meses)")
    ax2 = ax.twinx()
    ax2.plot(x, s_["indice_liquidez_meses"], color=BANDA, lw=2.2, marker="o",
             ms=3, label="índice de liquidez (meses)")
    ax2.set_ylabel("meses de cobertura", color=BANDA)
    ax2.set_ylim(0, 12)
    ax.set_ylabel("R$ bi")
    ax.set_xticks(list(x))
    ax.set_xticklabels([mes_pt(d) for d in x], fontsize=7.6, rotation=45,
                       ha="right")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("Colchão de liquidez: %s bi e %s meses"
                 % (_br(O["res_out"], 1), _br(O["idx_out"])), loc="left",
                 fontsize=11, weight="bold")


def g_perfil(ax):
    """O perfil de vencimentos contra o colchao -- responde a torre de 03/27."""
    s_ = VENC.iloc[:14]
    rot = [mes_pt(d) for d in s_.index]
    x = range(len(s_))
    cores = [VERM if d == "2027-03-31" else AZUL for d in s_.index]
    ax.bar(list(x), s_.values, color=cores, width=0.68)
    acum = s_.cumsum()
    ax2 = ax.twinx()
    ax2.plot(list(x), acum.values, color="#16191d", lw=1.8, marker="o", ms=3,
             label="vencimentos acumulados")
    ax2.axhline(O["res_out"], color=VERDE, lw=1.8, ls="--",
                label="colchão: %s bi" % _br(O["res_out"], 1))
    ax2.set_ylabel("acumulado (R$ bi)")
    ax2.set_ylim(0, 2100)
    j = list(s_.index).index(COB_ATE)
    ax2.annotate("o colchão cobre tudo até aqui",
                 xy=(j, acum.iloc[j]), xytext=(-6, 30),
                 textcoords="offset points", fontsize=8.4, color=VERDE,
                 ha="right", arrowprops=dict(arrowstyle="->", color=VERDE,
                                             lw=1.1))
    k = list(s_.index).index("2027-03-31")
    ax.annotate("torre de mar/27\n%s bi, %s de LFT"
                % (_br(TORRE, 1), _br(torre_papel.get("LFT", 0), 1)),
                xy=(k, TORRE), xytext=(14, 10), textcoords="offset points",
                fontsize=8.4, color=VERM, weight="bold",
                arrowprops=dict(arrowstyle="->", color=VERM, lw=1.1))
    ax.set_xticks(list(x))
    ax.set_xticklabels(rot, fontsize=8, rotation=45, ha="right")
    ax.set_ylabel("vencimento do mês (R$ bi)")
    ax.set_ylim(0, 700)
    ax2.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("Perfil de vencimentos e o alcance do colchão",
                 loc="left", fontsize=11, weight="bold")


def _br(valor, casas=2):
    return ("{:,.%df}" % casas).format(valor).replace(
        ",", "\x00").replace(".", ",").replace("\x00", ".")


GRAFICOS = [("banda", g_banda, (9.6, 4.4)),
            ("liquida", g_liquida, (9.6, 4.2)),
            ("composicao", g_composicao, (9.6, 4.0)),
            ("custo", g_custo, (9.6, 4.0)),
            ("prazo", g_prazo, (9.6, 3.9)),
            ("detentores", g_detentores, (9.6, 4.1)),
            ("colchao", g_colchao, (9.6, 4.0)),
            ("perfil", g_perfil, (9.6, 4.4))]

for nome, fn, tam in GRAFICOS:
    fig, ax = plt.subplots(figsize=tam)
    fn(ax)
    ax.spines["top"].set_visible(False)
    if len(fig.axes) == 1:
        ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(SAIDA, nome + ".png"), format="png", dpi=150,
                bbox_inches="tight")
    plt.close(fig)
    print("   desenhado %s" % nome)

# ================================================================== CONTEXTO
CTX = dict(
    O=O, pct_out=pct_out, pct_set=pct_set, pct_hoje=pct_hoje,
    bandas={k: list(v) for k, v in BANDAS.items()},
    piso=PISO, teto=TETO, b_prazo=list(B_PRAZO), b_vinc=list(B_VINC),
    est_hoje=EST_HOJE, ltn_out=LTN_OUT, recompra=RECOMPRA,
    rec_papel={k: float(v) for k, v in rec_papel.items()},
    resg_op=RESG_OP, liq_op=LIQ_OP, residuo_resg=RESIDUO_RESG,
    vl_out=VL_OUT, vl_nov=VL_NOV, ritmo26=RITMO26, ritmo25=RITMO25,
    sem26=SEM26, carrego_mes=CARREGO_MES, base_dez=BASE_DEZ,
    n_dias=N_DIAS, n_sem=N_SEM,
    dias=[d.strftime("%d/%m") for d in dias],
    venc_dez=VENC_DEZ, venc_12m=VENC_12M, torre=TORRE,
    torre_lft=float(torre_papel.get("LFT", 0)),
    alvos={k: list(v) for k, v in ALVOS.items()},
    pru=PRU, cob_acum=COB_ACUM, cob_ate=COB_ATE,
    venc_ate_torre=VENC_ATE_TORRE,
    det={k: {kk: float(vv) for kk, vv in v.items()} for k, v in DET.items()},
    prev_papel={k: float(v) for k, v in PREV_PAPEL.items()},
    nr_pct={k: [float(a), float(bb)] for k, (a, bb) in NR_PCT.items()},
    prazo={k: list(map(float, v)) for k, v in PRAZO.items()},
)
with open(os.path.join(SAIDA, "ctx.json"), "w", encoding="utf-8") as fh:
    json.dump(CTX, fh, ensure_ascii=False, indent=1, default=float)

cab("DIVERGENCIAS")
if problemas:
    for p in problemas:
        print("   %-46s medido %.2f  oficial %.2f  dif %+.2f" % p)
    print("\n   %d DIVERGENCIA(S) -- resolver antes de escrever." % len(problemas))
else:
    print("   nenhuma: todo numero medido bate com o publicado na tolerancia.")
print("\ncontexto em %s" % os.path.join(SAIDA, "ctx.json"))

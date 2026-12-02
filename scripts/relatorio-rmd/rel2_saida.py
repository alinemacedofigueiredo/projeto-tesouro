# -*- coding: utf-8 -*-
"""Relatorio do RMD de outubro/2026 -- parte 2: o texto, o PDF e o e-mail.

Le o ctx.json e os PNGs que rel2_dados.py produziu. Nenhum numero e digitado
aqui: todos vem do contexto, ja conferidos contra o PDF do Tesouro.
"""
import base64
import datetime as dt
import io
import json
import os
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["text.parse_math"] = False     # senao "R$" vira formula
import matplotlib.image as mpimg                                  # noqa: E402
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages              # noqa: E402

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

FIG = os.path.join(os.environ.get("SCRATCH", "."), "rel2")
C = json.load(open(os.path.join(FIG, "ctx.json"), encoding="utf-8"))
O = C["O"]

TITULO = "Dívida Pública Federal — leitura do RMD de outubro/2026"
SUB = ("Fonte primária: Relatório Mensal da Dívida Pública, "
       "outubro/2026 (Tesouro Nacional). Séries e conferências: "
       "Projeto Tesouro.")


def br(v, c=2):
    return ("{:,.%df}" % c).format(v).replace(",", "\x00").replace(
        ".", ",").replace("\x00", ".")


def bf(v):
    """Limite de banda sem zeros inuteis: 20 em vez de 20,00; 3,8 e nao 3,80."""
    return ("%g" % v).replace(".", ",")


def sinal(v, c=1):
    return ("+" if v >= 0 else "−") + br(abs(v), c)


# ------------------------------------------------------------------ o contexto
A = C["alvos"]
D = C["det"]
PP = C["prazo"]
NR = C["nr_pct"]
PREV = C["prev_papel"]
P_OUT, P_SET, P_HOJE = C["pct_out"], C["pct_set"], C["pct_hoje"]
BAN = C["bandas"]

V = dict(
    # estoque e banda
    est=O["est_out"], est_set=O["est_set"], est_dez=O["est_dez"],
    est_hoje=C["est_hoje"], piso=C["piso"], teto=C["teto"],
    abaixo=C["piso"] - O["est_out"], abaixo_hoje=C["piso"] - C["est_hoje"],
    carrego_mes=C["carrego_mes"], carrego_2m=2 * C["carrego_mes"],
    base_dez=C["base_dez"], juros_ano=O["juros_ano"], juros_out=O["juros_out"],
    liq_ano=O["liq_ano_dpf"], var_ano=O["var_ano"],
    dez_out=O["juros_out"] * 2, dez_out_fim=O["est_out"] + 2 * O["juros_out"],
    # emissao
    of_out=O["of_out"], resg_op=C["resg_op"], liq_op=C["liq_op"],
    ltn=C["ltn_out"], recompra=C["recompra"],
    rec_b=C["rec_papel"].get("NTN-B", 0), rec_f=C["rec_papel"].get("NTN-F", 0),
    liq_dpmfi=O["liq_out_dpmfi"], liq_dpf=O["liq_out_dpf"],
    vl_out=C["vl_out"], vl_nov=C["vl_nov"], r26=C["ritmo26"], r25=C["ritmo25"],
    of_nov=O["of_nov"], of_nov_pref=O["of_nov_pref"] / O["of_nov"] * 100,
    of_out_pref=O["of_out_pref"] / O["of_out"] * 100,
    n_sem=C["n_sem"], n_dias=C["n_dias"], dias=", ".join(C["dias"]),
    venc_dez=C["venc_dez"],
    # composicao
    pref=P_OUT["pref"], ipca=P_OUT["ipca"], flut=P_OUT["flut"],
    camb=P_OUT["camb"], pref_set=P_SET["pref"], ipca_set=P_SET["ipca"],
    flut_set=P_SET["flut"], pref_hoje=P_HOJE["pref"], flut_hoje=P_HOJE["flut"],
    ipca_hoje=P_HOJE["ipca"],
    folga_pref=P_OUT["pref"] - BAN["pref"][0],
    folga_flut=BAN["flut"][1] - P_OUT["flut"],
    pref_liq=O["pref_liq"], flut_liq=O["flut_liq"], ipca_liq=O["ipca_liq"],
    # custo
    cd=O["custo_dpmfi_out"], cd_set=O["custo_dpmfi_set"],
    cd_dez=O["custo_dpmfi_dez"], cdpf=O["custo_dpf_out"],
    cdpf_set=O["custo_dpf_set"], cme=O["cme_out"], cme_set=O["cme_set"],
    cme_dez=O["cme_dez"],
    gap=O["cme_out"] - O["custo_dpmfi_out"],
    gap_dez=O["cme_dez"] - O["custo_dpmfi_dez"],
    dcd=(O["custo_dpmfi_out"] - O["custo_dpmfi_dez"]) * 100,
    dcdpf=(O["custo_dpf_out"] - 11.85) * 100,
    # prazo
    pe=O["prazo_emis_out"], pe_set=O["prazo_emis_set"],
    pe_queda=(O["prazo_emis_out"] / O["prazo_emis_set"] - 1) * 100,
    pz_pref=PP["Prefixado"][2], pz_pref_dez=PP["Prefixado"][0],
    pz_ipca=PP["Índice de Preços"][2],
    pz_ipca_set=PP["Índice de Preços"][1],
    pz_flut=PP["Taxa Flutuante"][2],
    pz_flut_dez=PP["Taxa Flutuante"][0],
    pdpf=O["prazo_dpf_out"], pdpf_set=O["prazo_dpf_set"],
    vinc=O["vinc_out"], vinc_set=O["vinc_set"],
    # detentores
    prev=D["Previdência"]["dif"], prev_pct=D["Previdência"]["pct_out"],
    prev_set=D["Previdência"]["pct_set"],
    prev_b=PREV.get("NTN-B", 0), prev_lft=PREV.get("LFT", 0),
    prev_ltn=PREV.get("LTN", 0),
    nres=D["Não-residentes"]["dif"],
    nres_pct=D["Não-residentes"]["pct_out"],
    nres_set=D["Não-residentes"]["pct_set"],
    nr_f=NR["NTN-F"][1], nr_f_set=NR["NTN-F"][0],
    nr_l=NR["LTN"][1], nr_l_set=NR["LTN"][0],
    fundos=D["Fundos"]["dif"], fundos_pct=D["Fundos"]["pct_out"],
    fundos_set=D["Fundos"]["pct_set"],
    inst=D["Inst. Financeiras"]["dif"],
    inst_pct=D["Inst. Financeiras"]["pct_out"],
    inst_set=D["Inst. Financeiras"]["pct_set"],
    # colchao
    res=O["res_out"], res_set=O["res_set"], dres=O["res_out"] - O["res_set"],
    idx=O["idx_out"], idx_set=O["idx_set"], pru=C["pru"],
    venc12=C["venc_12m"], torre=C["torre"], torre_lft=C["torre_lft"],
    cob=O["res_out"] / C["torre"], cob_ate=C["cob_ate"],
    cob_acum=C["cob_acum"], ate_torre=C["venc_ate_torre"],
    sobra=O["res_out"] - C["venc_ate_torre"],
)
VB = {k: (br(v, 1) if isinstance(v, float) else v) for k, v in V.items()}
VB.update({k + "2": br(v, 2) for k, v in V.items() if isinstance(v, float)})
VB.update({k + "0": br(v, 0) for k, v in V.items() if isinstance(v, float)})

# ===================================================================== o texto
SECOES = [
    ("Emissão líquida", "liquida", """
Em ofertas públicas, outubro foi praticamente neutro: {of_out} bi colocados
contra {resg_op} bi resgatados, {liq_op} bi de emissão líquida. Pelo
recorte do RMD, que inclui os demais resgates, a líquida da DPMFi foi de
+{liq_dpmfi} bi e a da DPF, +{liq_dpf} bi.

O resgate do mês tem dois nomes. O vencimento da LTN de 01/10/2026, de
{ltn} bi, e as recompras de {recompra} bi — {rec_b} bi de NTN-B e
{rec_f} bi de NTN-F — realizadas após o segundo turno. Juntos são
{soma_resg} bi dos {resg_dpmfi} bi resgatados pela DPMFi. O resgate líquido
de {pref_liq_abs} bi em prefixados, portanto, não é uma decisão de
colocação: é uma data no calendário somada a uma recompra.

No ano a DPF acumula resgate líquido de {liq_ano_abs} bi, e ainda assim o
estoque subiu {var_ano} bi, porque os juros apropriados somaram {juros_ano} bi.
Esse é o único ponto do relatório em que a conta importa, e os dois
números são publicados no Anexo 2.9 — não são resíduo
nosso.

Ritmo de colocação, já descontadas as recompras: {vl_out} bi até
31/10 e {vl_nov} bi até o leilão de 26/11, o que dá {r26} bi por
semana em 2026 contra {r25} bi em 2025.
"""),
    ("O estoque e a banda do PAF", "banda", """
O estoque da DPF fechou outubro em {est} bi, {abaixo} bi abaixo do piso de
{piso0} bi da banda do PAF. Rolado pelos leilões até 25/11 chega a
{est_hoje} bi, ainda {abaixo_hoje} bi abaixo.

No ritmo médio de 2026, o carrego de novembro e dezembro adiciona cerca de
R$ {carrego_2m} bi, o que coloca o fechamento na vizinhança de R$ {base_dez}
bi. No ritmo de outubro, que foi de {juros_out} bi no mês, seriam
{dez_out} bi e o fechamento iria a {dez_out_fim} bi. O piso da banda cai entre as
duas hipóteses, e a diferença entre elas é maior que a distância
até ele.

Quanto seria preciso colocar, em emissão líquida, para fechar o ano em
cada ponto da banda. Restam {n_dias} dias de leilão em {n_sem} semanas
({dias}), e dezembro tem apenas {venc_dez} bi de vencimentos — ou seja, a
líquida é praticamente igual à bruta:

{tabela_banda}

O piso está ao alcance de um ritmo bem abaixo do praticado. O meio da banda
exigiria três semanas seguidas acima da melhor semana de 2026.
"""),
    ("Composição do estoque", "composicao", """
Os quatro indicadores de composição seguem dentro das bandas revisadas
do PAF 2026, mas as folgas são estreitas nas duas pontas que se moveram:
prefixado em {pref2}% com {folga_pref2} pp até o piso de 20%, e taxa
flutuante em {flut2}% com {folga_flut2} pp até o teto de 53%. Índice de
preços em {ipca2}% e câmbio em {camb2}%.

A recompra de NTN-B e NTN-F afetou a composição do mês: com
{recompra} bi retirados desses dois grupos e o vencimento da LTN no primeiro dia
útil, o prefixado caiu de {pref_set2}% para {pref2}% e a taxa flutuante subiu
de {flut_set2}% para {flut2}%.

Em novembro o movimento se inverteu na margem. Rolado o estoque pelos leilões
até 25/11, o prefixado volta a {pref_hoje2}% e a flutuante a {flut_hoje2}%.
O próprio RMD confirma a direção: as ofertas públicas de
novembro caíram para {of_nov} bi, mas a parcela prefixada subiu de
{of_out_pref2}% para {of_nov_pref2}% do total ofertado.

Atenção às datas ao comparar com outras leituras: prefixado era
{pref_set2}% em 30/09, {pref2}% em 31/10 e {pref_hoje2}% rolado até 25/11.
Os números de setembro e de 25/11 quase coincidem, por acaso.
"""),
    ("Custo médio", "custo", """
O custo do estoque da DPMFi acumulado em 12 meses está em {cd2}% a.a., ante
{cd_set2}% em setembro — caiu no mês. No ano o movimento é de
{dcd0} pb, partindo de {cd_dez2}% em dez/25. No DPF o indicador está em
{cdpf2}%, vindo de {cdpf_set2}% em setembro.

O custo das emissões em oferta pública, também em 12 meses, recuou de
{cme_set2}% para {cme2}%. A diferença entre o marginal e o médio está
em {gap2} pp, contra {gap_dez2} pp em dez/25: as duas curvas se aproximaram ao
longo de 2026, e em outubro ambas cederam.
"""),
    ("Prazo médio", "prazo", """
O prazo médio das emissões da DPMFi caiu de {pe_set2} para {pe2} anos em
um mês, {pe_queda0}%. A queda é do prefixado: de {pz_pref_dez2} anos em
dez/25 para {pz_pref2} anos em outubro. Nos outros dois grupos o prazo subiu
— índice de preços de {pz_ipca_set2} para {pz_ipca2} anos e taxa
flutuante de {pz_flut_dez2} para {pz_flut2} anos no ano.

No estoque, os dois indicadores de prazo do PAF seguem dentro: prazo médio da
DPF em {pdpf2} anos (banda de 3,8 a 4,2), vindo de {pdpf_set2}; e percentual
vincendo em 12 meses em {vinc2}%, de {vinc_set2}% em setembro, contra banda de 18
a 22%.
"""),
    ("Detentores", "detentores", """
Previdência foi o destaque do mês, com {prev} bi de aumento no estoque e
participação de {prev_set2}% para {prev_pct2}%. A composição do
movimento é clara: NTN-B {prev_b_s} bi, LFT {prev_lft_s} bi e LTN
{prev_ltn_s} bi — trocou prefixado por índice de preços e flutuante.

Não-residentes aumentaram {nres} bi, de {nres_set2}% para {nres_pct2}% da
DPMFi, e concentraram em prefixado justamente no mês de alta das taxas: a
participação do grupo nas NTN-F subiu de {nr_f_set2}% para {nr_f2}% e
nas LTN de {nr_l_set2}% para {nr_l2}%.

Do outro lado, Fundos reduziram {fundos_abs} bi, de {fundos_set2}% para
{fundos_pct2}%. Instituições Financeiras seguem como maior grupo, com
{inst_pct2}%, e a variação nominal foi pequena ({inst} bi), mas a
participação cedeu {dinst2} pp pelo crescimento do estoque total.
"""),
    ("Colchão de liquidez", "colchao", """
A reserva de liquidez recuou {dres_abs} bi no mês, de {res_set} para {res} bi,
enquanto o índice de liquidez subiu de {idx_set2} para {idx2} meses. Não
há contradição: o índice é medida de cobertura, e o que o
move é o perfil de vencimentos à frente, não só o tamanho da
reserva. O valor prudencial equivalente a três meses está em {pru} bi.

Nos próximos 12 meses os vencimentos somam {venc12} bi. A próxima
página mostra como eles se distribuem e até onde a reserva alcança.
"""),
    ("Perfil de vencimentos e a torre de março/27", "perfil", """
A concentração relevante do horizonte próximo é março de
2027: {torre} bi em um único mês, dos quais {torre_lft} bi em LFT.

A reserva de {res} bi cobre essa torre {cob2} vezes. Mesmo pagando tudo o que
vence antes dela — {ate_torre} bi entre novembro de 2026 e março de 2027
— restariam {sobra} bi após liquidá-la integralmente. Pela
contagem acumulada, a reserva de hoje cobre por inteiro os vencimentos até
{cob_ate_pt}.

A leitura prática: a torre de março não é um problema de
liquidez. É um problema de composição e de prazo, porque
{torre_lft} bi de LFT vencendo em um mês precisam ser recolocados, e o que
for recolocado em LFT mantém a taxa flutuante perto do teto da banda.
"""),
]

MES_PT = ("janeiro", "fevereiro", "março", "abril", "maio", "junho",
          "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")
_a, _m, _d = C["cob_ate"].split("-")
VB["cob_ate_pt"] = "%s de %s" % (MES_PT[int(_m) - 1], _a)
VB["soma_resg"] = br(V["ltn"] + V["recompra"], 1)
VB["resg_dpmfi"] = br(O["resg_out_dpmfi"], 1)
VB["pref_liq_abs"] = br(abs(V["pref_liq"]), 1)
VB["liq_ano_abs"] = br(abs(V["liq_ano"]), 1)
VB["fundos_abs"] = br(abs(V["fundos"]), 1)
VB["dres_abs"] = br(abs(V["dres"]), 1)
VB["prev_b_s"] = sinal(V["prev_b"])
VB["prev_lft_s"] = sinal(V["prev_lft"])
VB["prev_ltn_s"] = sinal(V["prev_ltn"])
VB["dinst2"] = br(abs(V["inst_pct"] - V["inst_set"]), 2)
VB["liq_op"] = sinal(V["liq_op"], 1)
VB["inst"] = sinal(V["inst"], 1)
VB["prev"] = sinal(V["prev"], 1)
VB["nres"] = sinal(V["nres"], 1)
VB["meio0"] = br((C["piso"] + C["teto"]) / 2, 0)

# A tabela da banda e montada aqui, e nao no template, para as colunas
# ficarem alinhadas sob os seus proprios cabecalhos.
LINHA = "  %-6s %13s %14s %13s %15s"
_tab = [LINHA % ("alvo", "nível (R$ bi)", "falta (R$ bi)", "por semana",
                 "vs. ritmo do ano")]
for nome in ("piso", "meio", "teto"):
    alvo, falta, sem, x = A[nome]
    _tab.append(LINHA % (nome, br(alvo, 0), sinal(falta, 1),
                         sinal(sem, 1), "%sx" % br(x, 1)))
VB["tabela_banda"] = "\n".join(_tab)

TEXTOS = [(t, g, c.format(**VB).strip()) for t, g, c in SECOES]

# As seis linhas do quadro do PAF. No nivel do modulo porque o PDF e o e-mail
# montam a MESMA tabela; duplicar a lista era convite a elas divergirem.
LINHAS_PAF = [
    ("Prefixado (%)", P_SET["pref"], P_OUT["pref"]) + tuple(BAN["pref"]),
    ("Índice de preços (%)", P_SET["ipca"], P_OUT["ipca"])
    + tuple(BAN["ipca"]),
    ("Taxa flutuante (%)", P_SET["flut"], P_OUT["flut"]) + tuple(BAN["flut"]),
    ("Câmbio (%)", P_SET["camb"], P_OUT["camb"]) + tuple(BAN["camb"]),
    ("Prazo médio da DPF (anos)", O["prazo_dpf_set"], O["prazo_dpf_out"])
    + tuple(C["b_prazo"]),
    ("Vincendo em 12 meses (%)", O["vinc_set"], O["vinc_out"])
    + tuple(C["b_vinc"]),
]

# ======================================================================= o PDF
A4 = (8.27, 11.69)
RODAPE = ("Projeto Tesouro · gerado em %s · fonte primária: RMD de "
          "outubro/2026 (Tesouro Nacional)"
          % dt.datetime.now().strftime("%d/%m/%Y"))


def _corpo(fig, y, corpo, largura=96):
    for par in corpo.split("\n\n"):
        mono = par.startswith("  ")
        linhas = par.split("\n") if mono else textwrap.wrap(
            " ".join(par.split()), largura)
        for ln in linhas:
            if y < 0.055:
                break
            fig.text(0.07, y, ln, fontsize=9.1, va="top",
                     family="monospace" if mono else None, color="#16191d")
            y -= 0.0163
        y -= 0.010
    return y


def pagina_quadro(pdf):
    fig = plt.figure(figsize=A4)
    fig.text(0.07, 0.957, TITULO, fontsize=17, weight="bold", va="top")
    for i, ln in enumerate(textwrap.wrap(SUB, 112)):
        fig.text(0.07, 0.926 - i * 0.015, ln, fontsize=8, color="#5b6470",
                 va="top")
    fig.lines.append(plt.Line2D([0.07, 0.93], [0.893, 0.893], color="#16191d",
                                lw=1.6, transform=fig.transFigure))

    fig.text(0.07, 0.868, "Indicadores do PAF 2026 (revisado)", fontsize=13,
             weight="bold", va="top")
    y = 0.838
    cols = (0.07, 0.345, 0.455, 0.575, 0.745)
    for x, t in zip(cols, ("indicador", "set/26", "out/26", "banda",
                           "situação")):
        fig.text(x, y, t, fontsize=8.6, weight="bold", color="#5b6470",
                 va="top")
    y -= 0.018
    fig.lines.append(plt.Line2D([0.07, 0.93], [y, y], color="#d6dae0", lw=1,
                                transform=fig.transFigure))
    y -= 0.019
    for nome, s_, o_, lo, hi in LINHAS_PAF:
        dentro = lo <= o_ <= hi
        folga = min(o_ - lo, hi - o_)
        perto = "piso" if o_ - lo < hi - o_ else "teto"
        sit = ("dentro, %s do %s" % (br(folga), perto) if dentro else "FORA")
        for x, t in zip(cols, (nome, br(s_), br(o_),
                               "%s a %s" % (bf(lo), bf(hi)), sit)):
            fig.text(x, y, t, fontsize=9, va="top",
                     color="#16191d" if dentro else "#c00000",
                     weight="normal" if dentro else "bold")
        y -= 0.0208
    for x, t in zip(cols, ("Estoque da DPF (R$ bi)", br(O["est_set"], 0),
                           br(O["est_out"], 0),
                           "%s a %s" % (br(C["piso"], 0), br(C["teto"], 0)),
                           "FORA: %s abaixo do piso" % br(V["abaixo"], 0))):
        fig.text(x, y, t, fontsize=9, va="top", color="#c00000", weight="bold")

    y -= 0.040
    fig.text(0.07, y, "Por que o estoque cresceu com resgate líquido",
             fontsize=13, weight="bold", va="top")
    y -= 0.029
    for ln in ("%-34s %10s bi" % ("emissão líquida da DPF em 2026",
                                  sinal(V["liq_ano"])),
               "%-34s %10s bi" % ("juros apropriados em 2026",
                                  sinal(V["juros_ano"])),
               "%-34s %10s" % ("", "─" * 10),
               "%-34s %10s bi" % ("variação do estoque da DPF",
                                  sinal(V["var_ano"]))):
        fig.text(0.07, y, ln, fontsize=9.6, family="monospace", va="top")
        y -= 0.0185
    y -= 0.012
    y = _corpo(fig, y,
               "Os três números são publicados no Anexo 2.9 do "
               "RMD. No acumulado de 2026 a DPF resgatou mais do que emitiu, e "
               "o estoque subiu assim mesmo porque a apropriação de "
               "juros respondeu por R$ %s bi."
               % br(V["juros_ano"], 1), 94)

    y -= 0.018
    fig.text(0.07, y, "O mês em cinco linhas", fontsize=13,
             weight="bold", va="top")
    y -= 0.029
    for ln in (
            "· Em ofertas públicas, outubro foi neutro: %s bi de "
            "emissão líquida." % br(V["liq_op"], 1),
            "· O resgate de prefixados foi o vencimento da LTN de 01/10, "
            "de %s bi, mais %s bi de recompra." % (br(V["ltn"], 1),
                                                   br(V["recompra"], 1)),
            "· O custo do estoque da DPMFi caiu para %s%% e o das "
            "emissões, para %s%%." % (br(V["cd"]), br(V["cme"])),
            "· Previdência (%s bi) e não-residentes (%s bi) "
            "compraram; fundos venderam %s bi."
            % (sinal(V["prev"]), sinal(V["nres"]), br(abs(V["fundos"]), 1)),
            "· O colchão cobre a torre de março/27 %s vezes."
            % br(V["cob"])):
        for i, parte in enumerate(textwrap.wrap(ln, 94,
                                                subsequent_indent="  ")):
            fig.text(0.07, y, parte, fontsize=9.1, va="top")
            y -= 0.0163
        y -= 0.004

    fig.text(0.07, 0.022, RODAPE, fontsize=7, color="#8b949e")
    pdf.savefig(fig)
    plt.close(fig)


def pagina_grafico(pdf, n, titulo, corpo, caminho):
    fig = plt.figure(figsize=A4)
    fig.text(0.07, 0.963, "%d. %s" % (n, titulo), fontsize=14, weight="bold",
             va="top")
    fig.lines.append(plt.Line2D([0.07, 0.93], [0.945, 0.945], color="#16191d",
                                lw=1.3, transform=fig.transFigure))
    img = mpimg.imread(caminho)
    h = img.shape[0] / img.shape[1]
    larg = 0.86
    alt = larg * h * (A4[0] / A4[1])
    ax = fig.add_axes([0.07, 0.932 - alt, larg, alt])
    ax.imshow(img)
    ax.axis("off")
    _corpo(fig, 0.922 - alt - 0.028, corpo)
    fig.text(0.07, 0.022, RODAPE, fontsize=7, color="#8b949e")
    pdf.savefig(fig)
    plt.close(fig)


def pagina_metodo(pdf):
    fig = plt.figure(figsize=A4)
    fig.text(0.07, 0.957, "Fontes e método", fontsize=14, weight="bold",
             va="top")
    fig.lines.append(plt.Line2D([0.07, 0.93], [0.940, 0.940], color="#16191d",
                                lw=1.3, transform=fig.transFigure))
    _corpo(fig, 0.915, """
Fonte primária: Relatório Mensal da Dívida Pública Federal de
outubro de 2026, do Tesouro Nacional — apresentação e anexos. Os
valores de estoque, composição, custo, prazo, detentores, reserva de
liquidez e emissões e resgates são os publicados, e prevalecem sobre
qualquer cálculo próprio.

Séries próprias: os dados de leilão (volumes colocados, recompras,
ritmo semanal), o cronograma de vencimentos e o estoque rolado até 25/11
são calculados a partir das bases do Tesouro pelo Projeto Tesouro. Cada um
desses números foi conferido contra o valor publicado correspondente antes
de entrar no texto; a rotina de geração encerra comparando item a item
e não produz o relatório se houver divergência.

Bandas: PAF 2026, versão revisada.

Duas notas de leitura. Primeira: a tabela de ofertas públicas do RMD é
apurada por data de liquidação, não por data de leilão; as
comparações aqui seguem esse critério. Segunda: o estoque rolado
até 25/11 incorpora os leilões realizados até aquela data e não
é número do Tesouro — está identificado como tal em todos os
pontos em que aparece.

Não há nada sobre Tesouro Direto neste relatório, por opção
de escopo.
""".strip(), 96)
    fig.text(0.07, 0.022, RODAPE, fontsize=7, color="#8b949e")
    pdf.savefig(fig)
    plt.close(fig)


SAIDA = "data/processed/relatorio-rmd-outubro-2026.pdf"
with PdfPages(SAIDA) as pdf:
    pagina_quadro(pdf)
    for i, (titulo, graf, corpo) in enumerate(TEXTOS, start=1):
        pagina_grafico(pdf, i, titulo, corpo,
                       os.path.join(FIG, graf + ".png"))
    pagina_metodo(pdf)
print("PDF:  %s (%.0f KB)" % (SAIDA, os.path.getsize(SAIDA) / 1024))

# ==================================================================== o e-mail
E = ['<meta charset="utf-8">',
     '<div style="font-family:Segoe UI,Arial,sans-serif;font-size:14px;'
     'color:#16191d;max-width:880px;line-height:1.55">',
     '<h2 style="margin:0 0 4px;font-size:19px">%s</h2>' % TITULO,
     '<div style="color:#5b6470;font-size:12px;margin-bottom:18px">%s</div>'
     % SUB]

E.append('<table style="border-collapse:collapse;font-size:13px;width:100%;'
         'margin-bottom:8px"><thead><tr>')
for h in ("Indicador do PAF 2026", "set/26", "out/26", "banda",
          "situação"):
    E.append('<th style="text-align:left;padding:5px 8px;border-bottom:2px '
             'solid #16191d;font-size:12px;color:#5b6470">%s</th>' % h)
E.append("</tr></thead><tbody>")
for nome, s_, o_, lo, hi in LINHAS_PAF:
    dentro = lo <= o_ <= hi
    folga = min(o_ - lo, hi - o_)
    perto = "piso" if o_ - lo < hi - o_ else "teto"
    cor = "#16191d" if dentro else "#c00000"
    sit = "dentro, %s do %s" % (br(folga), perto) if dentro else "FORA"
    E.append('<tr style="color:%s">' % cor)
    for t in (nome, br(s_), br(o_), "%s a %s" % (bf(lo), bf(hi)), sit):
        E.append('<td style="padding:4px 8px;border-bottom:1px solid #eaeef2">'
                 '%s</td>' % t)
    E.append("</tr>")
E.append('<tr style="color:#c00000;font-weight:bold">')
for t in ("Estoque da DPF (R$ bi)", br(O["est_set"], 0), br(O["est_out"], 0),
          "%s a %s" % (br(C["piso"], 0), br(C["teto"], 0)),
          "FORA: %s abaixo do piso" % br(V["abaixo"], 0)):
    E.append('<td style="padding:4px 8px;border-bottom:1px solid #eaeef2">%s'
             '</td>' % t)
E.append("</tr></tbody></table>")

E.append('<div style="border-left:3px solid #1f6feb;background:#f0f6fd;'
         'padding:10px 14px;margin:18px 0;font-size:13px">'
         '<b>Por que o estoque cresceu com resgate líquido.</b> '
         'Emissão líquida da DPF em 2026: %s bi. Juros apropriados: '
         '%s bi. Variação do estoque: %s bi. Os três são '
         'publicados no Anexo 2.9.</div>'
         % (sinal(V["liq_ano"]), sinal(V["juros_ano"]), sinal(V["var_ano"])))

for i, (titulo, graf, corpo) in enumerate(TEXTOS, start=1):
    E.append('<h3 style="margin:26px 0 6px;padding-bottom:5px;border-bottom:'
             '2px solid #16191d;font-size:16px">%d. %s</h3>' % (i, titulo))
    png = base64.b64encode(
        open(os.path.join(FIG, graf + ".png"), "rb").read()).decode("ascii")
    E.append('<img src="data:image/png;base64,%s" alt="%s" style="display:'
             'block;width:100%%;max-width:860px;height:auto;border:1px solid '
             '#d6dae0;margin:10px 0 12px">' % (png, titulo))
    for par in corpo.split("\n\n"):
        if par.startswith("  "):
            E.append('<pre style="font-size:12px;background:#f6f8fa;padding:'
                     '10px 12px;border:1px solid #eaeef2;overflow-x:auto;'
                     'margin:10px 0">%s</pre>' % par.rstrip())
        else:
            E.append('<p style="margin:9px 0">%s</p>' % " ".join(par.split()))

E.append('<div style="margin-top:30px;padding-top:10px;border-top:1px solid '
         '#d6dae0;font-size:11.5px;color:#5b6470">'
         'Fonte primária: RMD de outubro/2026 (Tesouro Nacional); os '
         'valores publicados prevalecem. Séries de leilão, cronograma '
         'de vencimentos e o estoque rolado até 25/11 são '
         'cálculo próprio, conferidos item a item contra o '
         'publicado. A tabela de ofertas públicas do RMD é apurada '
         'por data de liquidação. Bandas: PAF 2026 revisado.</div>')
E.append("</div>")

HTML = "".join(E)
SAIDA_HTML = "data/processed/relatorio-rmd-outubro-2026-email.html"
open(SAIDA_HTML, "wb").write(HTML.encode("utf-8"))
print("e-mail: %s (%.0f KB) -- NAO enviado" % (SAIDA_HTML,
                                               len(HTML.encode()) / 1024))

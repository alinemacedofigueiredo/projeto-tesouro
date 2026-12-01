# -*- coding: utf-8 -*-
"""Extrai do PDF oficial do RMD de outubro os numeros de custo e emissao.

ARMADILHA JA CONHECIDA (memoria 'retratos-em-pdf'): extrair texto de PDF
mistura a ordem das celulas e cola numeros vizinhos. Entao aqui eu NAO
procuro padrao: imprimo a pagina inteira que contem a palavra, com o numero
de pagina, para eu LER com os olhos e nao deixar um regex decidir.
"""
import io
import re
import sys

import pymupdf

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

PDF = r"data/raw/rmd/Apresentação-RMD Outubro26.pdf"
doc = pymupdf.open(PDF)
print("paginas: %d" % doc.page_count)

ALVOS = ("Custo", "custo", "Emiss", "emiss", "Colch", "colch")
paginas = {}
for i, pg in enumerate(doc):
    t = pg.get_text()
    if any(a in t for a in ALVOS):
        paginas[i] = t

print("paginas com as palavras-alvo: %s" % sorted(p + 1 for p in paginas))
for i in sorted(paginas):
    t = paginas[i]
    # so as linhas que tem numero junto da palavra interessa
    linhas = [ln.strip() for ln in t.splitlines() if ln.strip()]
    tem = [ln for ln in linhas
           if re.search(r"(?i)(custo|emiss|colch|liquidez)", ln)]
    if not tem:
        continue
    print("\n" + "=" * 70)
    print("PAGINA %d" % (i + 1))
    print("=" * 70)
    for ln in linhas:
        print("   " + ln)

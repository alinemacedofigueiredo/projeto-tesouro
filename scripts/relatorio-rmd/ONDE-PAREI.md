# Relatório do RMD de outubro/2026

Gera o relatório em PDF e o corpo de e-mail, a partir do RMD publicado pelo Tesouro
e das séries do projeto. Feito em 01–02/12/2026.

## Como rodar

Da raiz do projeto, em duas etapas:

```
SCRATCH=<pasta> python scripts/relatorio-rmd/rel2_dados.py
SCRATCH=<pasta> python scripts/relatorio-rmd/rel2_saida.py
```

`rel2_dados.py` mede tudo e desenha os 8 gráficos. **Ele termina imprimindo um bloco
DIVERGENCIAS**, que compara cada número medido dos nossos CSVs com o publicado no PDF
do Tesouro — composição, estoque, ofertas públicas por grupo, reserva, índice de
liquidez, variação de cada detentor, e a série mensal de emissão e resgate nos 13
meses. Hoje imprime "nenhuma". **Se divergir, resolver antes de escrever ou enviar
qualquer coisa.**

`rel2_saida.py` lê o `ctx.json` e os PNGs e escreve:

- `data/processed/relatorio-rmd-outubro-2026.pdf`
- `data/processed/relatorio-rmd-outubro-2026-email.html` — **não envia**, só grava.

Nenhum número é digitado em `rel2_saida.py`: todos vêm do contexto medido.

## A regra que organiza os dois arquivos

Em `rel2_dados.py` há um bloco `O = dict(...)` com os valores **lidos do PDF do
Tesouro**, cada um com a página anotada. Esses prevalecem. Tudo o mais é medido dos
CSVs e **conferido contra eles**. Quando os dois existem para a mesma coisa, o script
compara e reclama.

## O que esta versão corrigiu da primeira

| | primeira versão | correto |
|---|---|---|
| custo 12m do estoque DPMFi | 10,69% | **12,99%** (pág. 9 do RMD) |
| custo 12m das emissões DPMFi | 13,29% | **13,78%** |
| diferença emissão − estoque | 260 pb | **79 pb**, e estreitando |
| emissão líquida no ano | −56,1 (DPMFi) contra estoque DPF | **−32,1** (DPF) |
| carrego no ano | 921,6 por resíduo | **897,6**, publicado no Anexo 2.9 |
| fechamento projetado 31/12 | 9.718,6 | **9.680,1** |
| série mensal de emissão/resgate | lida trocada do PDF | medida do CSV, confere nos 13 meses |

Causas registradas em [[custo-medio-tem-linha-agregada]] e
[[carrego-o-rmd-publica-nao-calcule]].

Os arquivos da primeira versão ficaram como
`data/processed/NAO-ENVIAR-versao-errada-*`. Podem ser apagados.

## Decisões de conteúdo

- **Sem Tesouro Direto**, por escopo.
- A nota de "o que mudou desde a versão anterior" **não entra** no documento: nada
  chegou a ser enviado, e dizer que um número "circulou" seria falso.
- O prefixado aparece em três datas (21,14% em 30/09, 20,82% em 31/10, 21,10% rolado
  até 25/11) e as três estão datadas no texto, porque a primeira e a terceira quase
  coincidem por acaso.
- A tabela de ofertas públicas do RMD é apurada **por data de liquidação** — ver
  [[conferir-contra-ofertas-publicas]].

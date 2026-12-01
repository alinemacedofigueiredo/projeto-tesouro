# Relatório do RMD de outubro/2026 — estado em 01/12/2026

Interrompido no meio da reescrita, a pedido dela. Este arquivo é o ponto de retomada.

## O que já está pronto e conferido

`rel2_dados.py` mede tudo e desenha os 8 gráficos. Rodar assim, da raiz do projeto:

```
SCRATCH=<pasta> python scripts/relatorio-rmd/rel2_dados.py
```

Ele termina imprimindo **DIVERGENCIAS**. Hoje imprime "nenhuma": todos os números
medidos dos CSVs batem com os publicados no PDF do Tesouro dentro da tolerância.
**Se algum dia divergir, resolver antes de escrever qualquer texto.**

Gráficos em `figuras/`, contexto em `figuras/ctx.json`.

## O que FALTA

1. **Dois gráficos precisam de conserto** (achados ao olhar as imagens, não ao rodar):
   - `composicao.png` — com eixo de 0 a 53% não se enxerga a folga dentro de cada
     banda, que é o ponto do gráfico. Trocar por **posição normalizada dentro da
     banda** (0 = piso, 1 = teto), rotulando o valor real em cada ponto.
   - `liquida.png` — as séries estão **erradas**: eu li os números da camada de texto
     do PDF e troquei resgates por emissões. A correção já está verificada: medir de
     `funding_por_indexador.csv` (esfera DPMFi, pivô por `operacao`), que bate com o
     gráfico do Anexo 1.3 nos 13 meses, com zero divergência.
2. **Escrever o texto** e gerar o PDF + o e-mail. O layout do PDF que funciona está
   no gerador antigo (`pagina_texto`, `pagina_quadro`, `pagina_grafico`), já conferido
   visualmente — reaproveitar.

## Os arquivos antigos foram renomeados, de propósito

`data/processed/NAO-ENVIAR-versao-errada-relatorio-rmd-outubro-2026.pdf` (e o
`-email.html`) são a **versão com os números errados** de custo e de carrego. Ficaram
em disco só para comparação. **Não enviar.**

## As correções que a versão nova tem que levar

### Erros meus na versão antiga

| | versão errada | correto (PDF do Tesouro, pág. 9) |
|---|---|---|
| custo 12m do estoque DPMFi | 10,69% (+172 pb) | **12,99%** (+34 pb no ano, e caiu no mês) |
| custo 12m das emissões DPMFi | 13,29% | **13,78%** (também caiu) |
| diferença emissão − estoque | 260 pb | **79 pb** |
| emissão líquida no ano | −56,1 contra estoque DPF | **−32,1** (DPF); −56,1 é DPMFi |
| carrego no ano | 921,6 por resíduo | **897,6**, publicado no Anexo 2.9 |
| fechamento projetado 31/12 | 9.718,6 | **9.680,1** (19,9 abaixo do piso) |

Causas: [[custo-medio-tem-linha-agregada]] e [[carrego-o-rmd-publica-nao-calcule]].

### Os 10 pontos que ela pediu

1. Não repetir que o carrego importa para a composição. **Uma vez só**: foi resgate
   líquido no ano e mesmo assim o total subiu, por carrego.
2. **Incluir** quanto emitir por semana para piso, meio e teto da banda de estoque.
3. Tirar "A banda de estoque do PAF, portanto, não se fecha por decisão de emissão".
4. Daquele parágrafo, manter **só** a frase do ritmo médio e do fechamento — com os
   números corrigidos (179,5 bi e 9.680,1, não 184,3 e 9.718,6).
5. Tirar a projeção mecânica e o parágrafo "NOVEMBRO JÁ CONTRADIZ". Escrever apenas
   que **houve recompra de alguns papéis e isso afetou a composição**.
6. Tirar o parágrafo do volume bruto caindo.
7. O 8,97% estava errado — ver a tabela acima.
8. Tirar a aritmética de substituição e o parágrafo da NTN-B 2033.
9. Tirar "o encurtamento da emissão ainda não migrou para o estoque".
10. Tirar o parágrafo da divergência do colchão. Pôr o **perfil de vencimentos** junto
    do colchão e responder: 8,1 meses cobre a torre de março/27? **Sim** — torre de
    588,0 bi (587,9 de LFT) contra colchão de 1.254,1, ou **2,13×**; pagando tudo que
    vence antes dela (803,8 bi) ainda sobram 450,3 bi. O colchão cobre integralmente
    até **jul/27**.

Mais: **sem Tesouro Direto**, confirmado por ela duas vezes.

### Os pontos da nota da Warren Rena que entram

Todos conferidos contra os nossos dados; nenhum número dela está errado.

- **LTN 01/10/2026 de 92,2 bi** (medido: 92.152,6 mi) — nomeia a causa do −25,59 de
  prefixado. Dos 100,13 de resgate: 92,15 desse vencimento + 7,11 da recompra de NTN-F.
- **Emissão líquida de ofertas públicas de +0,42 bi** = 125,30 − (132,57 − 7,69).
  Corte mais apertado que o do RMD (DPMFi +5,43 / DPF +4,45).
- **Vendas líquidas**: 1.426,4 bi até 31/10 e 1.535,0 até 26/11; ritmo **33,4 bi por
  semana** em 2026 contra 34,5 em 2025. A minha média de 34,6 era **bruta** — base
  errada para comparar com meta de emissão líquida.
- **Vencimentos da DPMFi em 12 meses: 1,901 tri** (medido 1.900,6).
- **Não-residentes por papel**: NTN-F 40,24 → 41,83%; LTN 26,38 → 27,39%.
- **Previdência**: dos +62,4, **NTN-B +48,42**, LFT +20,63, LTN −9,41, NTN-F −2,96.
- **Não-residentes são 9,58% → 9,99%** da DPMFi. Os 13,9% que eu citei numa mensagem
  são "Demais Grupos" — erro meu ao ler a camada de texto do PDF, não do relatório.

### O que nós temos e a nota dela não tem (vale manter)

Carrego (897,6 no ano, que é a única explicação do +865,5 com líquida negativa);
o estoque contra a banda e a emissão semanal necessária; os **seis** indicadores do PAF
com dentro/fora (inclui prazo médio DPF 4,04 em 3,8–4,2 e vincendo 12m 20,29% em
18–22); a torre de março/27 e o alcance do colchão; prazo médio das emissões
4,58 → 3,89 anos; os 79 pb; e **novembro, que já está no próprio RMD** (ofertas de
125,3 para 108,6 bi, prefixado de 57,6% para 65,1%).

### Um cuidado de redação

O prefixado está em **20,82%** no RMD de 31/10 e em **21,10%** rolado até 25/11.
Setembro era **21,14%**. Os dois últimos quase coincidem por acaso — datar os três
explicitamente no texto para não induzir erro. A rolagem foi conferida: estoque de
prefixado de 1.977,8 para 2.027,2 (+49,4 bi), total 9.608,1.

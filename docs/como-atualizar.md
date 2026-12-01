# Como atualizar o Projeto Tesouro

Este é o documento de operação: o que rodar quando chega dado novo, como saber
se deu certo, e o que fazer quando não dá.

Escrito em 09/09/2026.

## O atalho, para quem nao quer decorar comando

Na area de trabalho tem **Projeto Tesouro - atualizar**. Duplo clique, e ele
abre o menu.

A janela **fica aberta no fim**, de proposito: sem isso ela fecharia junto com o
programa e levaria o resultado embora -- inclusive a `ADVERTENCIA` de RMD
atrasado, que e a ultima linha impressa.

O atalho aponta para `atualizar.cmd`, que mora no projeto e vai no git. O icone
na area de trabalho e so um apontador, e por isso nao esta versionado: se o
projeto mudar de pasta, recria-se o icone e o `.cmd` continua o mesmo.

## O comando

```
cd "C:\Users\lineb\Projetos\Projeto Tesouro"
$env:PYTHONPATH="src"; python -m tesouro.pipeline
```

Sem mais nada, ele **pergunta o que você quer atualizar**:

```
O que voce quer atualizar?

  1. rmd      o RMD novo saiu (mensal) -- baixa o anexo e regrava tudo
  2. leiloes  houve leilao -- baixa os resultados e regrava PAF, emissoes e agenda
  3. paf      voce editou referencia/paf_bandas.csv -- confere e redesenha as bandas
  4. tudo     atualiza as tres fontes e regrava todas as paginas

numero (ou o nome do modo):
```

Responda o número ou o nome. Quem preferir digitar direto, sem menu:

```
$env:PYTHONPATH="src"; python -m tesouro.pipeline --modo leiloes
```

O menu só aparece quando o comando roda **sem argumento nenhum, num terminal de
verdade**. Num agendador o padrão continua sendo `tudo`, como sempre foi — um
programa que espera resposta onde não há ninguém trava calado.

## A oferta do dia, antes de sair resultado

**Desde 24/09/2026 o modo `leiloes` busca o edital sozinho.** Rodar de manhã,
depois das 10h30, já traz as pernas ofertadas — elas aparecem **hachuradas**,
que é a marca de "o resultado ainda não saiu". Quando o resultado sai, rode de
novo: o aceito substitui o teto sozinho, pela ordem dos estágios
(`ofertado` < `aceito` < `planilha`), e a barra fica sólida.

Antes disso a oferta só entrava pela planilha digitada
(`python -m tesouro.leilao_do_dia modelo`), um caminho manual que o pipeline
nunca chamava. O custo disso foi medido: em 20/08/2026 o leilão tinha seis
pernas, só as três NTN-F foram digitadas, e as três LTN — 18 milhões de títulos
contra 3,65 milhões — ficaram fora do gráfico sem que nada avisasse.

**A planilha digitada continua valendo, e continua mandando.** A taxa que você
digita vence a emprestada. O edital automático não tem taxa publicada, então o
DV usa a do leilão anterior daquele papel e marca a linha como `taxa_suposta` —
o erro medido dessa suposição é de 11 bp na mediana. Se a taxa importa no dia,
digite; se não, a barra aparece de qualquer jeito, que é melhor que não aparecer.

## Qual usar, e quanto leva

| modo | quando | o que baixa | o que regrava | tempo medido |
|---|---|---|---|---|
| `leiloes` | terça e quinta — de manhã pela oferta, de tarde pelo resultado | edital e resultados (API) | paf, emissões, agenda | **170 s** |
| `rmd` | uma vez por mês, quando sai o RMD | o anexo do mês | todas as páginas | ~171 s |
| `paf` | quando o Tesouro revisa a banda | nada | dashboard, paf e agenda | **97 s** |
| `tudo` | quando você não tem certeza | as três fontes | todas as páginas | ~191 s |

O de leilões foi medido em 17/09/2026 com coleta de verdade, e o de `paf` em
24/09/2026 (duas rodadas: 96,6 s e 98,0 s). Os outros dois são de 09/09 com
`--sem-coleta`, e subiram um pouco desde então — a página do histórico entrou no
meio.

**A agenda passou a sair no modo `paf` em 24/09/2026.** Ela e a página do PAF
leem o mesmo calendário publicado: uma projeta o fechamento do ano, a outra
mostra dia a dia o que entrou nessa conta. Regravar uma sem a outra deixava as
duas discordando na tela sem nada avisar — e a agenda é justamente onde se
confere a projeção. Foi o que acrescentou os ~28 s.

**Mas o modo `leilões` te dá um número muito antes dos 173 s:** ver a fase
rápida, logo abaixo.

## A fase rápida do modo leilões

Assim que os resultados chegam, o modo `leilões` grava a
**`emissoes-rapida.html`** — a janela de 20 leilões apenas — e avisa no log:

```
=== PAGINA RAPIDA PRONTA: ...\data\processed\emissoes-rapida.html
=== e a janela de 20 leiloes. O e-mail do dia ja pode sair;
    as demais paginas continuam sendo geradas.
```

**Isso sai em ~30 s**, contra os 170 s do modo inteiro. A partir daí o programa
segue sozinho: grava a `emissoes.html` com as cinco janelas, depois as duas
variantes, a página do PAF e a agenda.

**Arquivo próprio, desde 24/09/2026.** Até então a fase rápida escrevia na
própria `emissoes.html` e a fase 2 a substituía ~140 s depois — a versão de
1 MB durava dois minutos. Como ela vira **anexo de e-mail**, precisa continuar
existindo: 1,06 MB passa em qualquer caixa, os 7,25 MB da completa não.

**São dois arquivos, e os dois ficam.** A `emissoes-rapida.html` é a de uma
janela, leve, para anexar; a `emissoes.html` é a completa, de cinco janelas.
As duas dizem no cabeçalho de quando são.

**Antes de mandar o e-mail, confira o cabeçalho da página.** Se ele não mudou,
a atualização não atualizou e você estaria anunciando o leilão de ontem.

O projeto **não manda e-mail**: ele grava as páginas, e o envio é seu, no seu
cliente de e-mail.

**A economia de tempo é modesta, e isso está dito de propósito.** O que os modos
entregam de fato é outra coisa: não tocar na Bloomberg quando ela não é
necessária, não precisar saber qual RMD baixar para acrescentar um leilão, e não
regravar página que aquela fonte não pode ter mudado.

## As três regras que os modos seguem por desenho

**O modo `leiloes` não toca na Bloomberg.** O terminal só existe na máquina da
mesa e fica desligado quase sempre. Tentar a Bloomberg para acrescentar um
leilão ou demora ou falha, e o leilão não depende dela.

**O modo `leiloes` não regrava o dashboard.** Aquelas duas páginas saem do RMD —
estoque, prazo, custo, funding, detentores — e nenhuma delas muda por causa de
um leilão.

**O modo `paf` não baixa nada, e confere antes de desenhar.** A banda entra a
mão: você lê o informe do Tesouro e edita `referencia/paf_bandas.csv`. O modo
valida o arquivo primeiro, e **se ele não passar, nada é redesenhado** e o
comando sai com erro. Banda quebrada não vira gráfico com banda errada.

## Passo a passo de cada situação

### Ao escolher `1`, ele diz qual RMD você tem

Desde 02/10/2026, antes de perguntar qualquer coisa:

```
O RMD que o projeto tem e de julho/2026.        <- o mes que estiver na pasta

Se quiser um mais novo:
  1. abra   https://www.tesourotransparente.gov.br/publicacoes/relatorio-mensal-da-divida-rmd
  2. salve o anexo em   ...\data\raw\rmd
  3. volte aqui e de Enter em branco nas duas perguntas
```

**Por que isso faltava:** o projeto usa o RMD mais recente que encontra em disco
e ficava calado sobre o que não está lá. Em 02/10/2026 ela descobriu por acaso
que estava com o de julho, e a página do PAF projetava o ano inteiro a partir de
uma base de 31/07.

**A URL e a pasta saem do código**, e não escritas na mensagem — caminho
repetido a mão é caminho que fica errado no dia em que o outro muda, e essa
mensagem existe justamente para colar no navegador e no Explorer.

**No menu, e não no fim da rodada.** A primeira versão avisava depois do
`concluido.`, e ela recusou: no fim a informação chega depois de a decisão ter
sido tomada.

### Saiu o RMD do mês

1. rode o comando e escolha `1` (rmd)
2. ele pergunta **qual RMD puxar** — responda o ano e o mês (ex.: `2026`, `8`)
   - Enter em branco nos dois segue com o anexo que já está em `data/raw/rmd/`
3. espere o `concluido.`
4. abra `data/processed/dashboard.html` e confira o cabeçalho: ele diz qual RMD
   está sendo usado

Se o download falhar, salve o anexo a mão em `data/raw/rmd/` pelo navegador e
rode de novo com Enter em branco nas duas perguntas. **Isso sempre funciona, e
não depende de arrumar certificado nenhum.**

### Por que o download falha, e o que muda no banco

Medido em 28/09/2026:

```
site do RMD   AC SERPRO AR46 OV TLS CA 2025    falha
API de leilão GeoTrust TLS RSA CA G10          funciona
```

A API funciona porque a GeoTrust já vem em qualquer máquina. O site do RMD falha
porque a cadeia do SERPRO chega **incompleta** — o navegador contorna buscando o
elo que falta, e o Python não faz isso.

**A verificação de certificado nunca é desligada.** O conserto é apontar o Python
para um pacote de certificados que tenha a cadeia:

```
$env:SSL_CERT_FILE = "C:\caminho\para\ca-bundle.crt"
```

**Isso é propriedade da máquina, e não do projeto** — não há pacote de
certificados dentro do repositório, de propósito. No banco a variável aponta para
o pacote que o TI de lá fornecer, e nada no código muda.

Duas razões para não embutir o pacote aqui, as duas medidas:

- se o banco **inspeciona o tráfego**, o certificado que o Python vê é o do
  banco, e um pacote com o SERPRO dentro não serve para nada;
- em Linux o `SSL_CERT_FILE` **substitui** o padrão em vez de somar (no Windows
  soma — testado). Um pacote só com o SERPRO derrubaria o resto do HTTPS.

Quando o download falha, a mensagem diz **quem assinou** o certificado. Se for o
órgão público, falta o elo da cadeia dele; se for a sua instituição, o tráfego
está sendo inspecionado e o pacote a apontar é o dela.

### Houve leilão

1. rode o comando e escolha `2` (leiloes)
2. em ~30 s aparece o aviso da **página rápida** — a `emissoes-rapida.html`
   com a janela de 20 leilões já está gravada, e o e-mail do dia pode sair
3. **confira o cabeçalho antes de mandar**: ele diz qual foi o último leilão
   puxado e quando liquidou
4. deixe o programa seguir; ele regrava tudo sozinho e termina com `concluido.`

As linhas que entraram pela API e ainda não estão na planilha do Tesouro
aparecem **com hachura** nos gráficos de emissão. Elas somem sozinhas quando a
planilha alcançar.

### O Tesouro revisou a banda do PAF

1. leia o informe e edite `referencia/paf_bandas.csv` a mão
   - a linha `original` fica como está; você acrescenta ou edita a `revisado`
2. rode o comando e escolha `3` (paf)
3. se o validador reclamar, **corrija o CSV** — ele diz a linha
4. confira em `paf.html` que a coluna da banda passou a dizer `revisada`, com a
   original ao lado

### Não sei o que mudou

Escolha `4` (tudo). São três minutos.

## Como saber se deu certo

**A primeira linha** diz qual modo está rodando:

```
modo: leiloes -- houve leilao -- baixa os resultados e regrava PAF, emissoes e agenda
```

**A última linha** tem de ser `concluido.` — sozinha, sem nada depois.

**Se aparecer `ATENCAO:`**, alguma perna falhou e as páginas foram regravadas
com o dado que havia. O comando sai com código diferente de zero e repete a
lista de falhas no fim, perto do `concluido`. Isso é de propósito: falha que
some no meio de um log de trezentas linhas é falha que ninguém vê.

**E toda página diz de onde veio o que ela mostra**, no alto:

```
RMD de julho/2026 (base 31/07/2026) · último leilão 08/09/2026, liquidado em 09/09/2026
```

Se esse cabeçalho não mudou depois de uma atualização, a atualização não
atualizou. Confira isso antes de acreditar no `concluido.`

## Quando dá errado

**"coleta da Bloomberg FALHOU"** — o terminal está desligado, ou o `blpapi` não
está instalado nesta máquina. As páginas saem com o dado de Bloomberg que já
estava em disco. Só atrapalha o DV01 e o decay; o resto não usa.

**"a agenda nao foi regravada"** — a API do Tesouro não respondeu. As outras
páginas estão em dia e a agenda ficou com o calendário da rodada anterior. A
agenda **é** o calendário publicado: sem ele, não sobra página.

**"o resultado do dia NAO foi buscado"** — a API não respondeu. As páginas foram
regravadas sem o leilão de hoje. Rode de novo mais tarde.

**O download da planilha histórica de leilões trava no certificado do SERPRO.**
Isso é conhecido e **não impede nada**: o leilão novo entra pela API, que
responde nesta rede. A planilha só serve para o histórico antigo, que já está em
disco.

**Nunca desligue a verificação de certificado** para contornar qualquer um
desses. Se for preciso, aponte `SSL_CERT_FILE` para o pacote de certificados da
instituição.

### Dia de leilão, com e-mail automático (opção `5`)

Esse modo é de outra natureza: os quatro de cima terminam em minutos, e este
**fica esperando**. Por isso ele é o último da lista.

Rode **antes das 10h**. Ele pergunta ao Outlook se o envio vai funcionar
— agora, e não na hora do despacho — diz para quem vai mandar, lendo
`referencia/destinatarios.txt`, e fica perguntando ao Tesouro.

    $env:PYTHONPATH="src"; python -m tesouro.pipeline --modo hoje

**As duas pontas têm regras opostas, e isso é de propósito:**

| | **Oferta** | **Resultado** |
|---|---|---|
| Espera todos os | vértices do **calendário** | vértices **que foram ofertados** |
| Prazo | **10:35** | **12:00** |
| Se faltar no prazo | **manda assim mesmo**, avisando no corpo quais não puxou | **não manda** |

Oferta incompleta ainda informa o lote que já saiu, e o aviso diz o que falta.
Resultado incompleto diria um **DV01 menor do que o colocado** — e um número
menor não parece errado para quem recebe. Não há aviso que conserte isso.

O resultado se compara contra a **oferta**, e não contra o calendário: a oferta
é a verdade do dia. Se o Tesouro ofertou cinco vértices, são cinco resultados.

**Depois do meio-dia não sai e-mail automático nenhum.**

#### Como ele espera, hora por hora

Não é um pedido por minuto das 10h ao meio-dia. O endpoint de resultados do
Tesouro **não filtra por data**: devolve os 4.708 leilões desde 2018, 2,3 MB,
toda vez. E não dá para perguntar antes se mudou — medido em 05/11/2026, o
servidor responde `HEAD` com `Content-Length` zero e não manda `Last-Modified`
nem `ETag`. Então o desenho é este, e é dela:

| Quando | O que ele pergunta |
|---|---|
| Uma vez, antes do laço | **O histórico inteiro.** Os gráficos e a tabela dos leilões anteriores ficam prontos aqui. |
| Até a oferta sair | **Só o edital** — 0 KB. Enquanto a oferta não saiu, resultado nenhum serve. |
| Da oferta até 11h43 | **Nada.** São uns 68 minutos sem nada a perguntar. |
| De 11h43 ao meio-dia | O resultado, **sem dormir entre os pedidos**. |

Nos últimos minutos antes da oferta (das 10h28) ele também para de dormir.

Na janela morta ele dá **sinal de vida a cada 15 minutos**. Isso existe porque
em 05/11/2026, às 11h25, ela perguntou "ainda está rodando?" com o programa
perfeitamente vivo: calado, ele fica idêntico a travado.

Para mandar só para você num teste, sem mexer na lista da mesa:

    python -m tesouro.pipeline --modo hoje --para voce@banco

Para montar sem mandar nada:

    python -m tesouro.pipeline --modo hoje --ensaio

**Sem ninguém em `referencia/destinatarios.txt`, ele já roda em ensaio.** É de
propósito: "esqueci de configurar" não pode virar "mandou para a lista errada".

#### O que acontece quando dá errado

| Situação | O que ele faz |
|---|---|
| O leilão de hoje não está no calendário | **Termina na hora** e diz. Leilão fora do calendário ainda não tem e-mail automático. |
| A máquina caiu às 10h20 e você rodou de novo | Não remanda a oferta. Espera só o resultado. |
| O Outlook bloqueou o envio automático | **Abre a mensagem pronta na tela**, avisa que NÃO foi enviada, não marca como enviada, não tenta de novo no minuto seguinte, e continua esperando o resultado. |
| Não há `pywin32` ou só há o "novo Outlook" | Avisa no início, cai em ensaio e grava os arquivos para você colar. |
| Um vértice não saiu até o meio-dia | Não manda o resultado, e **nomeia** quais faltaram. |
| O Outlook aceitou o envio e deixou a mensagem **na Caixa de Saída** | Avisa que **NÃO SAIU** e não marca o dia. Ver abaixo. |
| A API do Tesouro ainda não publicou o resultado ao meio-dia | Não manda. Ver abaixo. |

#### `Send()` não envia: ele enfileira

Isto custou o primeiro leilão de verdade. Em 05/11/2026 o `Send()` devolveu
sucesso às 10:43:54 e a mensagem ficou **vinte e cinco minutos na Caixa de
Saída**. O programa disse "e-mail enviado", marcou o dia como enviado, e a
trava do reenvio — que existe para proteger — passou a impedir o envio de uma
coisa que nunca saiu.

Agora a prova é **a pasta Enviados**, e não o retorno do `Send()`: ele procura o
assunto lá dentro e, se não achar, avisa que não saiu e **não marca o dia**.

#### O cache que fazia o laço nunca ver o resultado

**Consertado em 01/12/2026, e vale ler porque foi o defeito mais bem
disfarçado que este projeto teve.**

`api_leiloes.buscar()` guarda a resposta de cada endpoint em memória, **por
processo**. Isso é de propósito: numa rodada de atualização, o mesmo endpoint
é lido por várias etapas e não faz sentido baixar 2,3 MB três vezes.

Mas o modo de dia de leilão **é um processo que roda horas**. Ele baixava o
histórico às 10h40 e, dali até o prazo, cada “pergunta” devolvia os mesmos
bytes. Podia esperar a noite inteira e nunca veria o resultado.

**O que fez isso passar por certo:** o arquivo em `data/raw/` era reescrito a
cada volta, com **mtime novo e conteúdo velho**. Quem olhasse a hora do arquivo
veria “perguntou às 12:00” e concluiria que a API não tinha publicado.

**A medida que decidiu, em 01/12/2026:**

| | Registros | De 01/12 |
|---|---|---|
| A API ao vivo, 11:58:06 | **4.748** | **4** |
| O arquivo gravado pelo laço, 12:00:01 | **4.744** | **0** |

Quatro de diferença: exatamente os quatro vértices do dia.

**O conserto:** `esquece()` passou a aceitar quais endpoints limpar, e o laço
limpa **antes** de cada pergunta — só o `editais` (0 KB) enquanto espera a
oferta, os dois na janela do resultado. Limpar tudo a cada volta desfaria a
economia do histórico carregado uma vez.

**O que isto corrige no que estava escrito aqui antes:** esta seção dizia que
a API publicava depois das 12h e que o prazo de meio-dia estava calibrado
contra a fonte errada. **As duas coisas eram falsas.** O prazo dela sempre
esteve certo — resultado às 11h45, tenta até meio-dia. Quem não perguntava
era o programa.

## O que este projeto NÃO faz sozinho

- **A banda do PAF** entra a mão. O informe do Tesouro usa uma fonte com
  codificação própria e a tabela não sai por código.
- **A Bloomberg** precisa do terminal aberto na máquina da mesa.
- **O anexo do RMD** pode precisar ser baixado pelo navegador, quando o
  certificado do site trava o download automático.
- **Nada aqui decide por você** se um número está certo. As páginas dizem de
  onde veio cada coisa justamente para você julgar.
- **Mandar e-mail só no modo `hoje`**, e só pelo Outlook clássico, e só para
  quem estiver em `referencia/destinatarios.txt`. O projeto nunca vê, nunca
  pede e nunca guarda senha — ele usa a sessão do Outlook que já está aberta.

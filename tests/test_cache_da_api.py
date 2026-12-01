"""O cache por processo da API de leiloes, e por que o laco tem de limpa-lo.

O DEFEITO QUE ESTES TESTES PRENDEM, de 01/12/2026 -- e ele ja tinha acontecido
em 05/11 sem ser percebido:

  api_leiloes.buscar() guarda a resposta de cada endpoint em memoria, por
  PROCESSO. O laco do dia de leilao e um processo que roda horas. Ele baixava
  o historico as 10:40 e, dali ate o prazo, cada "pergunta" devolvia os mesmos
  bytes -- podia esperar a noite inteira e nunca veria o resultado.

O QUE FAZIA O DEFEITO PASSAR POR CERTO: o arquivo em data/raw era reescrito a
cada volta, com mtime novo e CONTEUDO VELHO. Eu olhei o mtime das 12:00:01,
vi que o arquivo nao tinha o dia, e conclui que a API estava atrasada. Estava
lendo um cache e chamando de API.

A MEDIDA QUE DECIDIU, em 01/12/2026:

    a API ao vivo, 11:58:06   4.748 registros, 4 de 01/12
    o arquivo do laco, 12:00:01   4.744 registros, 0 de 01/12

Quatro de diferenca: exatamente os quatro vertices do dia.
"""
import datetime as dt
import io

import pytest

from tesouro import api_leiloes, leilao_hoje


@pytest.fixture(autouse=True)
def _cache_limpo():
    """Nenhum teste daqui pode herdar o guardado de outro."""
    api_leiloes.esquece()
    yield
    api_leiloes.esquece()


def _responde(monkeypatch, paginas):
    """Troca o _abrir por um que devolve uma pagina diferente a cada chamada.

    E assim que se mede "ele perguntou de novo?" sem rede: se a segunda
    resposta chegar, perguntou; se vier a primeira, veio do cache.
    """
    restantes = list(paginas)
    chamadas = []

    class _Resposta(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_):
            self.close()
            return False

    def abrir(url, timeout=None):
        chamadas.append(url)
        corpo = restantes.pop(0) if restantes else paginas[-1]
        return _Resposta(corpo)

    monkeypatch.setattr(api_leiloes, "_abrir", abrir)
    return chamadas


def _pagina(*titulos):
    import json

    return json.dumps({
        "registros": [{"titulo": t, "data_leilao": "01/12/2026",
                       "vencimento": "15/05/2029", "quantidade_aceita": 1,
                       "taxa_media": 7.2} for t in titulos]
    }).encode("utf-8")


# ------------------------------------------- o cache existe, e e de proposito


def test_SEM_limpar_a_segunda_pergunta_vem_do_CACHE(monkeypatch):
    """Primeiro a prova de que o cache e real -- sem ela, os testes de baixo
    poderiam estar passando por nao haver cache nenhum."""
    chamadas = _responde(monkeypatch, [_pagina("LFT"), _pagina("LFT", "NTN-B")])

    primeira, _ = api_leiloes.buscar("editais")
    segunda, _ = api_leiloes.buscar("editais")

    assert len(primeira) == 1
    assert len(segunda) == 1, "a segunda deveria ter vindo do cache"
    assert len(chamadas) == 1, "falou com a rede duas vezes: %s" % chamadas


def test_esquecer_UM_endpoint_faz_ele_perguntar_de_novo(monkeypatch):
    chamadas = _responde(monkeypatch, [_pagina("LFT"), _pagina("LFT", "NTN-B")])

    primeira, _ = api_leiloes.buscar("editais")
    api_leiloes.esquece("editais")
    segunda, _ = api_leiloes.buscar("editais")

    assert len(primeira) == 1
    assert len(segunda) == 2, "perguntou de novo e nao viu a resposta nova"
    assert len(chamadas) == 2


def test_esquecer_UM_endpoint_NAO_joga_fora_os_OUTROS(monkeypatch):
    """A economia dela: o historico de 2,3 MB e baixado UMA vez por rodada, e
    limpar o editais nao pode custar outro download dele."""
    _responde(monkeypatch, [_pagina("LFT"), _pagina("NTN-B"), _pagina("X")])

    api_leiloes.buscar("editais")
    api_leiloes.buscar("resultados")
    api_leiloes.esquece("editais")

    assert "resultados" in api_leiloes._GUARDADO, "jogou fora os 2,3 MB"
    assert "editais" not in api_leiloes._GUARDADO


def test_esquecer_SEM_NOME_continua_limpando_tudo(monkeypatch):
    """Quem chamava esquece() sem argumento antes nao pode mudar de
    comportamento."""
    _responde(monkeypatch, [_pagina("LFT"), _pagina("NTN-B")])

    api_leiloes.buscar("editais")
    api_leiloes.buscar("resultados")
    api_leiloes.esquece()

    assert api_leiloes._GUARDADO == {}


def test_esquecer_nome_que_nao_esta_guardado_NAO_explode():
    api_leiloes.esquece("editais")          # nada guardado ainda
    api_leiloes.esquece("endpoint_que_nao_existe")


# --------------------------- o laco limpa ANTES de cada pergunta, e so o certo


def _laco_sem_coleta(monkeypatch, tipo="ntnb"):
    """Troca a coleta e a leitura por nada: aqui o que se mede e QUEM FOI
    LIMPO, e nao o que a coleta trouxe."""
    monkeypatch.setattr(leilao_hoje.leilao_do_dia, "do_edital",
                        lambda **k: None)
    monkeypatch.setattr(leilao_hoje.leilao_do_dia, "rodar", lambda **k: None)
    monkeypatch.setattr(leilao_hoje, "_tipo_ou_nada", lambda _d: tipo)

    def sem_dados(*a, **k):
        raise LookupError("sem dados neste teste")

    monkeypatch.setattr(leilao_hoje.email_leilao, "dados", sem_dados)

    limpezas = []
    monkeypatch.setattr(api_leiloes, "esquece",
                        lambda *nomes: limpezas.append(nomes))
    return limpezas


def test_na_janela_da_OFERTA_ele_limpa_SO_o_editais(monkeypatch):
    """O historico de 2,3 MB nao pode ser rebaixado a cada volta -- sao duas
    horas de voltas."""
    limpezas = _laco_sem_coleta(monkeypatch)

    leilao_hoje._procura_na_api(dt.date(2026, 12, 1), so_edital=True)

    assert limpezas == [("editais",)], limpezas


def test_na_janela_do_RESULTADO_ele_limpa_os_DOIS(monkeypatch):
    """Aqui o resultado E o que mudou, entao perguntar ao cache e justamente o
    defeito de 01/12/2026."""
    limpezas = _laco_sem_coleta(monkeypatch)

    leilao_hoje._procura_na_api(dt.date(2026, 12, 1), so_edital=False)

    assert limpezas == [("editais", "resultados")], limpezas


def test_ele_limpa_ANTES_de_coletar_e_nao_depois(monkeypatch):
    """Limpar depois nao serve para nada: a coleta daquela volta ja teria lido
    o cache velho, e a limpeza so ajudaria a volta seguinte -- o que mascara o
    defeito em vez de conserta-lo."""
    ordem = []
    monkeypatch.setattr(api_leiloes, "esquece",
                        lambda *n: ordem.append("limpou"))
    monkeypatch.setattr(leilao_hoje.leilao_do_dia, "do_edital",
                        lambda **k: ordem.append("coletou"))
    monkeypatch.setattr(leilao_hoje.leilao_do_dia, "rodar",
                        lambda **k: ordem.append("coletou"))
    monkeypatch.setattr(leilao_hoje, "_tipo_ou_nada", lambda _d: None)

    leilao_hoje._procura_na_api(dt.date(2026, 12, 1), so_edital=True)

    assert ordem[0] == "limpou", ordem

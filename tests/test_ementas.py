"""Coleta de ementas pelo HTML, sem nenhuma requisição."""
import json
from types import SimpleNamespace

import pytest

from mandatos import config, ementas
from mandatos.fonte import Bloqueio, FalhaColeta

PAGINA = ('<h1>Moção Nº {n}/2026</h1><div class="block-text"><span class="title">Ementa</span>'
          '<p>Texto  da\n ementa</p></div>')


class Falso:
    def __init__(self, respostas):
        self.respostas, self.pedidos = list(respostas), []

    def get(self, url):
        self.pedidos.append(url)
        r = self.respostas.pop(0)
        if isinstance(r, Exception):
            raise r
        return SimpleNamespace(content=r.encode())


@pytest.fixture
def pasta(tmp_path):
    (tmp_path / "proposicoes.json").write_text(json.dumps([
        {"id_oficial": str(n), "titulo": f"Moção Nº {n}/2026", "url_origem": f"{config.BASE}/documento/x-{n}"}
        for n in (3, 2, 1)]), encoding="utf-8")
    return tmp_path


def test_extrai_sem_inventar():
    assert ementas.extrair(PAGINA.format(n=1), "Moção Nº 1/2026") == "Texto da ementa"
    assert ementas.extrair("<h1>Moção Nº 1/2026</h1>", "Moção Nº 1/2026") is None
    with pytest.raises(FalhaColeta):
        ementas.extrair("<h1>Confirme que não é robô</h1>", "Moção Nº 1/2026")


def test_le_so_o_que_falta(pasta):
    assert ementas.main(pasta, Falso([PAGINA.format(n=3)]), limite=1) == 0
    c = Falso([PAGINA.format(n=2), FalhaColeta("HTTP 404 em x")])
    assert ementas.main(pasta, c, limite=5) == 0
    assert [u[-1] for u in c.pedidos] == ["2", "1"]
    feitas = ementas.carregar(pasta)
    assert feitas["3"]["ementa"] == "Texto da ementa" and feitas["1"]["ementa"] is None


def test_captcha_para_e_guarda_o_que_leu(pasta):
    c = Falso([PAGINA.format(n=3), Bloqueio("CAPTCHA"), PAGINA.format(n=1)])
    assert ementas.main(pasta, c, limite=5) == 1
    assert len(c.pedidos) == 2 and list(ementas.carregar(pasta)) == ["3"]


def test_limite_maximo(pasta):
    c = Falso([])
    assert ementas.main(pasta, c, limite=config.EMENTAS_POR_EXECUCAO + 1) == 1 and not c.pedidos

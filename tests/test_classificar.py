"""Regras publicadas de bairro, rua, tema e moção, com ementas reais ou no mesmo formato."""
import json

from mandatos import classificar as c, config, dados, site
from tests.test_mandatos import _coleta, local  # noqa: F401


def test_bairro_so_da_lista_oficial():
    assert len(config.BAIRROS) == len(set(config.BAIRROS)) == 43
    assert c.bairros("na Rua X, no Bairro Saguaçú") == ["Saguaçu"]
    assert c.bairros("no bairro Jardim Iririú.") == ["Jardim Iririú"]
    assert c.bairros("no Bairro Distrito Industrial") == []
    assert c.bairros("Escola Costa e Silva") == []


def test_rua_nao_deduz():
    assert c.ruas("na Av. Hermann August Lepper, nº 650") == ["Avenida Hermann August Lepper"]
    assert c.ruas("na rua Ponte Serrada no bairro Comasa") == ["Rua Ponte Serrada"]
    assert c.ruas("da Rua Ladislau stachon, em toda") == []
    assert c.ruas("no cruzamento das ruas Apucarana e Baltazar Buschle") == []


def test_tema_e_mocao():
    assert c.tema("Operação tapa-buraco na Rua X") == "buracos"
    assert c.tema("Algo sem regra") is None
    assert c.tipo_mocao("aprovando Moção, APELA à Prefeitura") == "apelo"
    assert c.tipo_mocao("aprovando Moção em apoio") is None


def test_paginas_e_contagens(local, tmp_path):
    destino = tmp_path / "dados"
    _coleta(local, destino)
    _, props, _ = dados.carregar(destino)
    inds = [p for p in props.values() if p["categoria"] == "melhorias"][:2]
    ementa = "Operação tapa-buraco na Rua <b>, no Bairro Itinga. Operação na Rua Teste, no local."
    (destino / "ementas.json").write_text(json.dumps([
        {"id_oficial": p["id_oficial"], "ementa": ementa} for p in inds]), encoding="utf-8")
    saida = site.gerar(tmp_path / "site", destino)
    busca = json.loads((saida / "busca.json").read_text(encoding="utf-8"))
    assert len(inds) == 2 and [x["b"] for x in busca] == [["Itinga"]] * 2 and busca[0]["e"] == ementa
    pagina = (saida / "bairro/itinga.html").read_text(encoding="utf-8")
    assert pagina.count('class="tit"') == 2 and "Rua &lt;b&gt;" in pagina
    rep = (saida / "repetidos.html").read_text(encoding="utf-8")
    assert "Rua Teste" in rep and "não prova que a Prefeitura ignorou" in rep

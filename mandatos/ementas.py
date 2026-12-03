"""Ementas pelo HTML oficial:  python -m mandatos.ementas --limite 30

O CSV não traz a ementa; ela só existe na página de cada proposição. O robots.txt da Câmara proíbe robôs
nessas páginas: a coleta é decisão explícita do autor (2026-12-02). Começa pelas proposições mais recentes,
em lotes pequenos, e só roda quando chamada. Em 403, 429, CAPTCHA ou login para, sem contornar.
Guarda em dados/ementas.json o que já foi lido, e não lê de novo.
"""
import argparse
import json
import re
import sys
from datetime import datetime

from bs4 import BeautifulSoup

from . import config, dados
from .fonte import Bloqueio, Cliente, FalhaColeta

ARQUIVO = "ementas.json"


def _texto(no):
    return re.sub(r"\s+", " ", no.get_text(" ")).strip() or None if no else None


def extrair(html, titulo):
    """Ementa como está na página. Título diferente do CSV: não é a página esperada, então para."""
    sopa = BeautifulSoup(html, "html.parser")
    if titulo is None or titulo not in [_texto(h) for h in sopa.find_all("h1")]:
        raise FalhaColeta(f"página não corresponde a {titulo!r}; layout mudou ou acesso bloqueado")
    for rotulo in sopa.select(".block-text > span.title"):
        if _texto(rotulo) == "Ementa":
            return _texto(rotulo.find_next_sibling("p"))
    return None


def carregar(pasta):
    p = pasta / ARQUIVO
    if not p.exists():
        return {}
    return {r["id_oficial"]: r for r in json.loads(p.read_text(encoding="utf-8"))}


def main(pasta=dados.PASTA_DADOS, cliente=None, limite=config.EMENTAS_POR_EXECUCAO):
    if not 1 <= limite <= config.EMENTAS_POR_EXECUCAO:
        print(f"limite deve ficar entre 1 e {config.EMENTAS_POR_EXECUCAO}", file=sys.stderr)
        return 1
    cli = cliente or Cliente()
    _, proposicoes, _ = dados.carregar(pasta)
    feitas = carregar(pasta)
    fila = [r for r in proposicoes.values() if r["id_oficial"] not in feitas][:limite]
    lidas, erro = 0, None
    for r in fila:
        url = r["url_origem"]
        try:
            if not url.startswith(config.BASE + "/documento/"):
                raise FalhaColeta(f"URL fora de /documento/: {url}")
            ementa = extrair(cli.get(url).content.decode("utf-8"), r["titulo"])
        except (Bloqueio, FalhaColeta, UnicodeDecodeError) as e:
            if isinstance(e, FalhaColeta) and str(e).startswith("HTTP 404 "):
                ementa = None  # está no CSV, mas a página não existe
            else:
                erro = e
                break
        feitas[r["id_oficial"]] = {"id_oficial": r["id_oficial"], "ementa": ementa, "url_origem": url,
                                   "coletado_em": datetime.now(config.TZ).isoformat(timespec="seconds")}
        lidas += 1
    if lidas:
        dados._escreve_linhas(pasta / ARQUIVO, sorted(feitas.values(), key=lambda x: int(x["id_oficial"])))
    print(f"{lidas} páginas lidas; {len(feitas)} de {len(proposicoes)} proposições no total")
    if erro:
        print(f"COLETA PARADA ({type(erro).__name__}): {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limite", type=int, default=config.EMENTAS_POR_EXECUCAO)
    sys.exit(main(limite=ap.parse_args().limite))

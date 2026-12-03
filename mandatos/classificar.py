"""Classificação automática pela ementa, por regras publicadas em "Como funciona" (#12, #14, #15).
Sem IA e sem aproximação: o que a regra não reconhece fica None ou lista vazia."""
import re
import unicodedata

from . import config


def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s).strip().casefold()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")


# Nomes maiores primeiro, para "Jardim Iririú" não virar outro bairro.
_BAIRROS = sorted(((norm(b), b) for b in config.BAIRROS), key=lambda x: -len(x[0]))


def bairros(ementa):
    """Só o que vem logo depois da palavra "bairro" e é nome exato da lista oficial (sem diferenciar acentos)."""
    texto, out = norm(ementa), []
    for m in re.finditer(r"\bbairro:?\s+", texto):
        resto = texto[m.end():]
        for chave, nome in _BAIRROS:
            if re.match(re.escape(chave) + r"\b", resto):
                if nome not in out:
                    out.append(nome)
                break
    return out


_VIA = re.compile(r"\b(Rua|Avenida|Av\.|Servidão|Estrada|Travessa|Rodovia)\s+", re.I)
_FIM = re.compile(r"[,.;:()\"“”–]|\s-\s|\s(?:no|na|nos|nas|em|entre|até|ao|à|com|próximo|esquina|n[º°]|nº|bairro)\b"
                  r"|\s(?:e|a)\s+(?:a\s+)?(?:rua|avenida|av\.|servidão|estrada|travessa)\b", re.I)
_LIGACAO = {"de", "da", "do", "das", "dos", "e"}


def ruas(ementa):
    """Nome escrito depois de Rua, Avenida etc. Nome com palavra em minúscula inesperada não é aceito."""
    out, fim = [], 0
    for m in _VIA.finditer(ementa or ""):
        if m.start() < fim:
            continue  # "Rua Estrada do Ferro" é uma via só
        resto = ementa[m.end():]
        corte = _FIM.search(resto)
        nome = resto[:corte.start() if corte else len(resto)].strip()
        partes = nome.split()
        if not 1 <= len(partes) <= 7 or partes[-1] in _LIGACAO:
            continue
        if not all(p in _LIGACAO or p[0].isupper() or p[0].isdigit() for p in partes):
            continue
        fim = m.end() + len(nome)
        tipo = "Avenida" if m.group(1).lower() == "av." else m.group(1).capitalize()
        via = f"{tipo} {' '.join(partes)}"
        if norm(via) not in map(norm, out):
            out.append(via)
    return out


def tema(ementa):
    """Primeiro tema da lista (na ordem publicada) com alguma expressão presente na ementa."""
    texto = norm(ementa)
    for t in config.TEMAS:
        if any(re.search(r"\b" + re.escape(norm(e)), texto) for e in t["expressoes"]):
            return t["chave"]
    return None


def tipo_mocao(ementa):
    """Primeiro verbo em MAIÚSCULAS da lista publicada, que é como a Câmara escreve o ato da moção."""
    achados = [(m.start(), t["chave"]) for t in config.TIPOS_MOCAO for v in t["verbos"]
               if (m := re.search(r"\b" + v + r"\b", ementa or ""))]
    return min(achados)[1] if achados else None


def enriquecer(p, ementa):
    """Cópia da proposição com a ementa e as classificações (não altera os dados oficiais)."""
    pedido = p["categoria"] == "melhorias" and ementa
    return {**p, "ementa": ementa,
            "bairros": bairros(ementa) if pedido else [],
            "ruas": ruas(ementa) if pedido else [],
            "tema": tema(ementa) if pedido else None,
            "tipo_mocao": tipo_mocao(ementa) if p["categoria"] == "mocoes" and ementa else None}

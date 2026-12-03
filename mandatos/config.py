"""Configuração do projeto. Tudo que é regra editorial ou identidade fica aqui, em um lugar só."""
from zoneinfo import ZoneInfo

# Identidade pública. O nome da marca ainda não foi decidido: troque só aqui.
# Padrão planejado: MARCA + LOCAL ("<Marca> Joinville", "<Marca> SC", "<Marca> Senado").
MARCA = "Mandatos"          # provisório
LOCAL = "Joinville"
NOME_SITE = f"{MARCA} {LOCAL}"
AUTOR = "Guilherme Alberto Moreira dos Santos"
AUTOR_LINKEDIN = "https://www.linkedin.com/in/guilherme-alberto-moreira-dos-santos-784185145/"
REPOSITORIO = "https://github.com/guimadois/mandatos"
SITE_URL = "https://guimadois.github.io/mandatos/"  # endereço público (links absolutos do Open Graph)

BASE = "https://camara.joinville.br"
INDICE_DADOS_ABERTOS = f"{BASE}/DadosAbertos/download/dados-abertos.json"
DOMINIO_PERMITIDO = "camara.joinville.br"

USER_AGENT = "mandatos-bot/0.3 (projeto pessoal de transparência legislativa)"
INTERVALO_S = 3.0        # no máximo 1 requisição a cada 3 s
TIMEOUT_S = 60           # os CSVs anuais têm até ~8 MB
MAX_RETENTATIVAS = 2
EMENTAS_POR_EXECUCAO = 30  # páginas HTML por vez; na PoC o CAPTCHA veio após ~98 requisições

TZ = ZoneInfo("America/Sao_Paulo")

# Legislatura acompanhada. O site mostra os titulares desta legislatura, como o CSV oficial informa.
LEGISLATURA = "2025 - 2028"
LEGISLATURA_ANO_INICIO = 2025

# Subsídio dos vereadores (#21). Só aparece no site quando valor, lei e link oficial estiverem preenchidos.
# Fonte: texto das leis no Diário Oficial Eletrônico do Município (site da Prefeitura). Nunca de notícia.
# A lei de revisão informa só o percentual: o valor atualizado é calculado e aparece marcado como cálculo.
DOM = "https://wwwold.joinville.sc.gov.br/public/portaladm/pdf/jornal/"
SUBSIDIO = {
    "valor_lei": 19500.00,
    "presidente_lei": 26080.98,  # art. 4º: quem preside a Mesa Diretora
    "lei": "Lei nº 9.503, de 17 de novembro de 2023",
    "lei_url": DOM + "0423404b5a7eea39ca59e91d2d272e43.pdf#page=3",  # Diário Oficial nº 2340, págs. 3–4
    "inicio": "2025-02",         # art. 7º: efeitos a contar de 1º de fevereiro de 2025
    # Estimativa do total pago (#29): cadeiras, não pessoas (suplentes que assumem ocupam a mesma cadeira)
    "cadeiras": 19,
    "cadeiras_fonte": "https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_vagas/consulta_vagas_2024.zip",
    "revisoes": [  # revisão geral anual (art. 5º); em março de 2025 não houve lei de revisão do subsídio
        {"lei": "Lei nº 10.120, de 18 de março de 2026", "pct": 3.81, "desde": "março de 2026", "mes": "2026-03",
         "url": DOM + "1e6e5477837967001495e53a675aefa9.pdf#page=4"},  # Diário Oficial nº 2924, págs. 4–5
    ],
}

# Fotos (#22): Dados Abertos do TSE, Eleições 2024, licença Creative Commons Atribuição (CC BY).
# O site da Câmara não serve: o robots.txt proíbe e não há licença de reuso explícita.
TSE_ANO = 2024
TSE_UF = "SC"
TSE_MUNICIPIO = "JOINVILLE"
TSE_DATASET = "https://dadosabertos.tse.jus.br/dataset/candidatos-2024"
TSE_CONSULTA_URL = "https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/consulta_cand_2024.zip"
TSE_FOTOS_URL = "https://cdn.tse.jus.br/estatistica/sead/eleicoes/eleicoes2024/fotos/foto_cand2024_SC_div.zip"
# Vínculos conferidos manualmente pelo autor (id_oficial da Câmara -> SQ_CANDIDATO do TSE), para quem
# o nome não é idêntico nas duas fontes. Cada um foi conferido por nome, partido e candidatura em Joinville.
TSE_VINCULOS_CONFERIDOS = {
    "202219": "240002114189",  # Dr. Cassiano Ucker = DR CASSIANO (Cassiano Gonçalves Ucker, PL)
    "202226": "240001901933",  # Neto Petters = NETO PETTERS DO NOVO (Italmar José Petters Neto, NOVO)
    "213717": "240001901934",  # Vanessa Venzke Falk = VANESSA FALK (Vanessa Cristina Venzke Falk, NOVO)
}
TSE_LICENCA = "Creative Commons Atribuição"  # como o portal do TSE informa, sem versão
TSE_LICENCA_URL = "http://www.opendefinition.org/licenses/cc-by"  # link usado pelo próprio portal

# Colunas que o CSV oficial precisa ter. Se a Câmara mudar o formato, a coleta para e o site não é republicado.
COLUNAS_DOCUMENTOS = ["Título", "Tipo", "Subtipo", "Número", "Ano", "Data", "Situação",
                      "Protocolo", "Link no site"]
# A autoria vem em um de dois formatos, conforme o ano do arquivo:
#  - 2026 em diante: "Autores" + "Ids dos Autores" (nomes e IDs oficiais)
#  - 2025: só "Autoria" (nomes). Associamos ao vereador pelo nome EXATO da lista oficial e marcamos id_por_nome.
FORMATOS_AUTORIA = [["Autores", "Ids dos Autores"], ["Autoria"]]
COLUNAS_VEREADORES = ["Nome", "Nome Civil", "Partidos", "Legislaturas", "Link no site"]

# Categorias cidadãs PROVISÓRIAS: definidas só pelo tipo oficial do documento, porque o CSV não traz a ementa.
# A mesma regra vale para todos os vereadores e é publicada na página "Como funciona".
CATEGORIAS = [
    {
        "chave": "melhorias",
        "nome": "Pedidos de melhoria",
        "explicacao": "Indicações: o vereador sugere à Prefeitura uma obra ou serviço, como asfalto, "
                      "iluminação ou poda. É um pedido, não uma obra feita.",
        "subtipos": ["Indicação"],
    },
    {
        "chave": "perguntas",
        "nome": "Perguntas e cobranças",
        "explicacao": "Pedidos de informação: o vereador pergunta oficialmente algo à Prefeitura, "
                      "que deve responder.",
        "subtipos": ["Pedido de Informação"],
    },
    {
        "chave": "leis",
        "nome": "Propostas de lei",
        "explicacao": "Projetos de lei, de decreto legislativo, de resolução e propostas de emenda à "
                      "Lei Orgânica. Projeto apresentado não é lei aprovada.",
        "subtipos": ["Projeto de Lei Ordinária", "Projeto de Lei Complementar",
                     "Projeto de Decreto Legislativo", "Projeto de Resolução",
                     "Proposta de Emenda à Lei Orgânica"],
    },
    {
        "chave": "mocoes",
        "nome": "Moções",
        "explicacao": "Manifestações da Câmara: na maioria homenagens e parabéns, mas também apoio, "
                      "pesar ou repúdio. Só as que já têm a ementa lida podem ser separadas por tipo.",
        "subtipos": ["Moção"],
    },
    {
        "chave": "requerimentos",
        "nome": "Requerimentos",
        "explicacao": "Pedidos feitos à própria Câmara, como urgência, retirada de projeto ou "
                      "sessão especial.",
        "subtipos": ["Requerimento"],
    },
]
SUBTIPO_PARA_CATEGORIA = {s: c["chave"] for c in CATEGORIAS for s in c["subtipos"]}

# Validação antes de publicar
MIN_VEREADORES = 15
MAX_VEREADORES = 40
QUEDA_MAXIMA = 0.10      # se um ano perder mais de 10% das proposições de um dia para o outro, não publica

# Canal de correção (preencher antes de publicar o site)
CONTATO_CORRECAO = "https://github.com/guimadois/mandatos/issues"

# Bairros (#12): tabela 3.2 (p. 15) de "Joinville Cidade em Dados 2023 – Ambiente Construído", da Prefeitura.
# O documento informa 43 bairros; a tabela inclui as duas zonas industriais.
BAIRROS_FONTE = ("https://www.joinville.sc.gov.br/wp-content/uploads/2023/12/"
                 "Joinville-Cidade-Dados-2023-%E2%80%93-Ambiente-Construido.pdf#page=15")
BAIRROS = ["Adhemar Garcia", "América", "Anita Garibaldi", "Atiradores", "Aventureiro", "Boa Vista", "Boehmerwald",
           "Bom Retiro", "Bucarein", "Centro", "Comasa", "Costa e Silva", "Dona Francisca", "Espinheiros", "Fátima",
           "Floresta", "Glória", "Guanabara", "Iririú", "Itaum", "Itinga", "Jardim Iririú", "Jardim Paraíso",
           "Jardim Sofia", "Jarivatuba", "João Costa", "Morro do Meio", "Nova Brasília", "Paranaguamirim",
           "Parque Guarani", "Petrópolis", "Pirabeiraba", "Profipo", "Rio Bonito", "Saguaçu", "Santa Catarina",
           "Santo Antônio", "São Marcos", "Ulysses Guimarães", "Vila Cubatão", "Vila Nova", "Zona Industrial Norte",
           "Zona Industrial Tupy"]

# Temas dos pedidos (#14): vale o primeiro da lista com alguma expressão na ementa (início de palavra, sem acentos).
TEMAS = [
    {"chave": "buracos", "nome": "Buracos na rua", "expressoes": ["tapa-buraco", "tapa buraco", "esburac"]},
    {"chave": "rua-sem-asfalto", "nome": "Manutenção de rua sem asfalto",
     "expressoes": ["ensaibramento", "patrolamento", "macadam"]},
    {"chave": "asfalto", "nome": "Asfalto e pavimentação",
     "expressoes": ["recapeamento", "fresagem", "pavimentação", "asfalt"]},
    {"chave": "limpeza", "nome": "Roçada, limpeza e entulho",
     "expressoes": ["roçada", "limpeza", "entulho", "capina"]},
    {"chave": "arvores", "nome": "Poda e árvores", "expressoes": ["poda", "árvore"]},
    {"chave": "iluminacao", "nome": "Iluminação", "expressoes": ["iluminação", "lâmpada", "luminária"]},
    {"chave": "drenagem", "nome": "Drenagem e esgoto",
     "expressoes": ["drenagem", "boca de lobo", "bocas de lobo", "tubulação", "alagamento", "esgoto", "erosão"]},
    {"chave": "transito", "nome": "Trânsito e sinalização",
     "expressoes": ["sinalização", "semáforo", "semafóric", "lombada", "lombo faixa", "faixa elevada",
                    "faixa de pedestre", "terceira pista", "estacionamento"]},
    {"chave": "calcadas", "nome": "Calçadas", "expressoes": ["calçada", "passeio público"]},
]

# Moções (#15): o verbo em maiúsculas que a própria Câmara usa na ementa.
TIPOS_MOCAO = [
    {"chave": "homenagem", "nome": "Homenagem", "verbos": ["PARABENIZA", "APLAUDE", "HOMENAGEIA", "CONGRATULA"]},
    {"chave": "apelo", "nome": "Apelo", "verbos": ["APELA"]},
    {"chave": "apoio", "nome": "Apoio", "verbos": ["APOIA"]},
    {"chave": "pesar", "nome": "Pesar", "verbos": ["PESAR"]},
    {"chave": "repudio", "nome": "Repúdio", "verbos": ["REPUDIA", "REPÚDIO"]},
]

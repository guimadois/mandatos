# mandatos

**Português** · [English](README.en.md)

> `mandatos` é o nome de código do projeto. A marca pública ainda não foi escolhida e fica em um só lugar, `mandatos/config.py` (`MARCA` + `LOCAL`).

Plataforma gratuita que mostra ao cidadão o que cada vereador fez no mandato, usando só dados oficiais. Começa por **Joinville-SC**: pedidos de melhoria, perguntas à Prefeitura, projetos de lei e moções, e cada proposição leva ao documento original na Câmara.

Projeto pessoal de [Guilherme Alberto Moreira dos Santos](https://www.linkedin.com/in/guilherme-alberto-moreira-dos-santos-784185145/). Sem vínculo com a Câmara, partidos ou vereadores.

---

## Estudo de caso

### O problema
Os dados do Legislativo municipal são públicos, mas ficam espalhados num sistema feito para servidores, em linguagem técnica. Em 2026, vários vereadores de Joinville se candidataram a deputado, e o eleitor não tinha um lugar simples para consultar o histórico de cada um. Jornalistas usam portais de "como votou cada parlamentar" para deputados e senadores, mas isso quase não existe no nível municipal.

### A pergunta da prova de conceito
Antes de escrever o produto, uma PoC de poucas horas respondeu uma única pergunta: **dá para coletar automaticamente, de forma confiável e com link para a fonte oficial, as proposições dos vereadores?**

O que ela encontrou:
- **Um portal oficial de Dados Abertos,** com CSVs por ano e um índice JSON oferecidos "para consulta livre e automatizada". Isso mudou a estratégia: passamos a usar a fonte sancionada em vez de raspar páginas.
- **O CSV não tem a ementa** (o resumo da proposição). Ela só existe na página HTML de cada documento.
- **O `robots.txt` proíbe qualquer robô** que não seja dos grandes buscadores. A coleta de ~98 páginas de detalhe, a 1 requisição a cada 3 s, disparou um **CAPTCHA**. A coleta parou automaticamente, sem tentativa de contorno.

| Métrica da PoC | Resultado |
|---|---|
| Proposições coletadas | 91 (a coleta parou no CAPTCHA) |
| Com todos os campos essenciais | 98,9% |
| Duplicatas | 0 |
| CSV × HTML: título e autores | 100% iguais em 90 registros |
| CSV × HTML: situação | 3 divergências (provável defasagem do CSV, não confirmada) |

Veredito: **GO COM RESTRIÇÕES**. O relatório completo está em [`poc/relatorio-poc.md`](poc/relatorio-poc.md).

### Decisões
| Decisão | Por quê |
|---|---|
| **Base: Dados Abertos** (4 requisições/dia) | É o canal autorizado. A ementa vem do HTML, em lotes manuais, contra o `robots.txt`: decisão do autor em 02/12/2026. |
| **Lançar sem ementa** | Melhor publicar menos dado com certeza do que mais dado de forma insustentável. |
| **Validar antes de publicar** | Se a Câmara mudar o formato ou o arquivo vier incompleto (colunas, contagem, datas, URLs, queda >10%), nada é publicado e o site fica com a última versão boa. |
| **Site estático + JSON versionado no git** | Custo zero e quase nenhuma manutenção. O histórico do git vira auditoria dos dados. |
| **Nunca deduzir campos** | O CSV lista partidos como histórico ("PL, PROS"), não como partido atual, e lista titulares sem indicar licença. O site mostra exatamente isso, com o rótulo certo. |
| **Explicar "Arquivado"** | 94% das proposições de 2026 estão "Arquivadas", que para a Câmara é só o fim da tramitação. Sem explicação, o morador leria "rejeitado". |
| **Sem ranking** | Ordem alfabética e a mesma regra para todos. Os dados informam; quem julga é o leitor. |

### Arquitetura
```
Dados Abertos da Câmara ──► mandatos.coletar ──► validação ──► dados/*.json ──► mandatos.site ──► GitHub Pages
  (índice JSON + CSVs)      cliente educado:      falhou?        (git)          Jinja2 → HTML
                            3 s, UA próprio,      não publica
                            para em 403/429/CAPTCHA
```
O GitHub Actions roda tudo diariamente às 04:30, depois que a Câmara regera os arquivos às 03:01.

### Números (dados de 2026)
22 vereadores titulares e 10.340 proposições: 8.789 indicações, 1.029 moções, 276 projetos, 163 requerimentos e 83 pedidos de informação.

### Limitações conhecidas
- Poucas ementas lidas (120 em 02/12/2026): busca por bairro ou rua, temas, ruas repetidas e tipos de moção só cobrem essas. Regras automáticas em "Como funciona".
- Presença e votos nominais existem no site da Câmara, mas só em HTML. Ainda não são coletados.
- **Hoje a coleta automática está bloqueada.** Desde a PoC, a Câmara exige CAPTCHA até para baixar os Dados Abertos, inclusive a partir do GitHub Actions. O robô tenta 1 vez por dia, para no CAPTCHA sem contornar e mantém o site com os últimos dados bons (CSV de 2026, de 25/11/2026).

### Próximos passos
1. Ler ementas no HTML oficial, em lotes manuais de até 30 páginas (`python -m mandatos.ementas`). O `robots.txt` proíbe robôs nessas páginas e a Câmara não autorizou: é decisão do autor. O robô se identifica, espera 3 s entre páginas e para em qualquer bloqueio ou CAPTCHA.
2. Fase 1 completa: 30 dias estável em produção e presença e votos.
3. Expansão: roteiro de viabilidade reaproveitável para outras cidades de SC, depois deputados estaduais, federais e senadores, cujas APIs oficiais já publicam votações nominais.

---

## Rodar localmente

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m mandatos.coletar                                  # baixa os Dados Abertos
.venv/bin/python -m mandatos.coletar --local cache_local --anos 2026  # ou usa arquivos já baixados, sem rede
.venv/bin/python -m mandatos.site                                     # gera _site/
.venv/bin/python -m http.server -d _site 8000 --bind 127.0.0.1        # http://localhost:8000
.venv/bin/python -m pytest -q                                         # testes, sem rede
```

## Atualizar os dados com um comando
O script `atualizar.sh` faz a coleta, valida, gera o site e pergunta antes de publicar.

1. Na primeira vez, prepare o ambiente:
   ```bash
   python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
   ```
2. Rode a coleta automática:
   ```bash
   ./atualizar.sh
   ```
   O script baixa os Dados Abertos, com no máximo 1 requisição a cada 3 s, e valida tudo antes de gravar em `dados/`.
3. Leia o resultado:
   - **"Sem novidades"**: a Câmara não publicou nada novo. Não há o que fazer.
   - **Lista de alterações em `dados/`**: o site foi gerado em `_site/`. Para conferir, rode `.venv/bin/python -m http.server -d _site 8000 --bind 127.0.0.1` e abra http://localhost:8000.
   - **"A Câmara bloqueou a coleta automática"**: siga a atualização manual abaixo. Não tente de novo logo em seguida nem troque de rede ou de User-Agent.
   - **"COLETA NÃO PUBLICADA"** por outro motivo: algum dado veio estranho. `dados/` não muda e o site continua com a última versão boa.
4. Responda `s` à pergunta final para fazer commit e push de `dados/`. Qualquer outra resposta deixa as alterações só na sua máquina.
5. O site só é publicado quando o push vai para o `main`. O script avisa se você estiver em outro ramo.

## Atualização manual (enquanto a coleta automática estiver bloqueada)
1. No navegador, abra https://camara.joinville.br/DadosAbertos e baixe para a pasta `cache_local/`, **com estes nomes exatos**:
   - `dados-abertos.json`: o índice; abra o link do índice e use "Salvar como"
   - `vereadores.csv`
   - `documentos-2025.csv` e `documentos-2026.csv`
2. Rode:
   ```bash
   ./atualizar.sh --manual   # valida sem rede; o "coletado em" é a hora do download
   ```
   O script segue os mesmos passos da coleta automática (3 a 5 acima). Ele recusa arquivos baixados antes da última coleta, para o "coletado em" não voltar no tempo. Sem o script, o equivalente é:
   ```bash
   .venv/bin/python -m mandatos.coletar --local cache_local
   .venv/bin/python -m mandatos.site                         # opcional: conferir em localhost antes de publicar
   git add dados/ && git commit -m "dados: atualização manual de AAAA-MM-DD" && git push
   ```
3. O push no `main` dispara o workflow, que testa, gera e publica o site.

## Fotos dos vereadores (uma vez por eleição)
As fotos vêm dos [Dados Abertos do TSE](https://dadosabertos.tse.jus.br/dataset/candidatos-2024) (Eleições 2024, licença Creative Commons Atribuição), não do site da Câmara. Baixe para `cache_local/tse/` o [`consulta_cand_2024.zip`](https://cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand/consulta_cand_2024.zip) e o [`foto_cand2024_SC_div.zip`](https://cdn.tse.jus.br/estatistica/sead/eleicoes/eleicoes2024/fotos/foto_cand2024_SC_div.zip) (~550 MB) e rode:
```bash
.venv/bin/python -m mandatos.fotos --consulta cache_local/tse/consulta_cand_2024.zip \
                                   --fotos cache_local/tse/foto_cand2024_SC_div.zip
```
O vereador só ganha foto quando o nome é idêntico ao do TSE (candidatos a vereador de Joinville) ou quando o vínculo foi conferido manualmente e registrado em `TSE_VINCULOS_CONFERIDOS`, em `mandatos/config.py`. Quem não casa aparece com as iniciais. O resultado fica em `dados/fotos.json` e `dados/fotos/`.

## Subsídio
`SUBSIDIO` em `mandatos/config.py` guarda o valor da lei que fixou o subsídio (Lei nº 9.503/2023) e cada revisão geral anual (hoje, a Lei nº 10.120/2026, com 3,81%), todos com link para o Diário Oficial do Município. A cada nova lei de revisão, acrescente um item em `revisoes`. O site mostra o valor atualizado como "cálculo nosso", porque as leis de revisão informam só o percentual.

## Publicar
1. Repositório público no GitHub → **Settings → Pages → Source: GitHub Actions**.
2. O workflow [`atualizar.yml`](.github/workflows/atualizar.yml) testa, coleta, valida, grava `dados/` e publica. Se falhar, o GitHub avisa por e-mail.
3. Preencha `REPOSITORIO` e `CONTATO_CORRECAO` em `mandatos/config.py`.

## Estrutura
| Caminho | O que é |
|---|---|
| `mandatos/config.py` | Identidade (marca, autor) e regras editoriais (categorias, legislatura, limites da validação) |
| `mandatos/fonte.py` | Cliente HTTP educado; modo local sem rede |
| `mandatos/dados.py` | CSV → registros, validação, gravação |
| `mandatos/coletar.py` | Coleta diária (CLI) |
| `mandatos/fotos.py` | Fotos dos vereadores a partir dos Dados Abertos do TSE (CLI, manual) |
| `mandatos/site.py`, `mandatos/templates/` | Gerador do site estático |
| `dados/` | Dados publicados (JSON, um registro por linha) |
| `tests/` | Testes com linhas reais dos CSVs oficiais |
| `poc/` | Prova de conceito: relatório, amostra e coletor |

## Créditos e licença
Inspirado no manual *Como criar o Radar da sua cidade*, de Gabriel Damasceno (Hortolândia-SP). Código sob licença [MIT](LICENSE). A imagem de pré-visualização usa a fonte Noto Sans (SIL Open Font License 1.1, em `mandatos/fontes/`). Os dados são da Câmara de Vereadores de Joinville. As fotos são dos Dados Abertos do TSE (Eleições 2024, Creative Commons Atribuição).

#!/usr/bin/env bash
# Atualiza os dados dos vereadores a partir dos Dados Abertos da Câmara.
#
#   ./atualizar.sh            coleta automática (baixa os arquivos, 1 requisição a cada 3 s)
#   ./atualizar.sh --manual   usa os arquivos baixados à mão em cache_local/ (sem rede)
#
# Se a Câmara bloquear (CAPTCHA, 403, 429), o script para e mostra o passo a passo manual.
# Nunca tenta contornar o bloqueio. Commit e push só acontecem depois de confirmação.
set -euo pipefail
cd "$(dirname "$0")"

PY=.venv/bin/python
[ -x "$PY" ] || { echo "Ambiente não encontrado. Rode: python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt"; exit 1; }

MODO=automatico
case "${1:-}" in
  "") ;;
  --manual) MODO=manual ;;
  -h|--help) sed -n 2,8p "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
  *) echo "Opção desconhecida: $1 (use --manual ou --help)"; exit 1 ;;
esac

passos_manual() {
  cat <<'EOF'

Para atualizar à mão:
  1. No navegador, abra https://camara.joinville.br/DadosAbertos
  2. Salve em cache_local/, com estes nomes exatos, substituindo os antigos:
       dados-abertos.json   (abra o link do índice e use "Salvar como")
       vereadores.csv
       documentos-2025.csv
       documentos-2026.csv
  3. Rode: ./atualizar.sh --manual
EOF
}

if ! git diff --quiet -- dados/ || ! git diff --cached --quiet -- dados/; then
  echo "dados/ já tem alterações não commitadas. Resolva antes de atualizar."
  exit 1
fi

if [ "$MODO" = manual ]; then
  # Arquivos baixados antes da última coleta fariam o "coletado em" voltar no tempo.
  if ! "$PY" - <<'EOF'
import json, sys
from datetime import datetime
from pathlib import Path
from mandatos import config
arqs = [f for f in Path("cache_local").iterdir() if f.suffix in (".csv", ".json")] if Path("cache_local").is_dir() else []
if not arqs:
    sys.exit("cache_local/ está vazia.")
baixado = datetime.fromtimestamp(max(f.stat().st_mtime for f in arqs), config.TZ)
meta = Path("dados/meta.json")
if meta.exists():
    ultima = datetime.fromisoformat(json.loads(meta.read_text(encoding="utf-8"))["coletado_em"])
    if baixado <= ultima:
        sys.exit(f"Os arquivos de cache_local/ ({baixado:%d/%m %H:%M}) são mais antigos que a última coleta ({ultima:%d/%m %H:%M}). Baixe de novo.")
EOF
  then
    passos_manual
    exit 1
  fi
fi

echo "== Coleta ($MODO)"
ERROS=$(mktemp)
trap 'rm -f "$ERROS"' EXIT
if [ "$MODO" = manual ]; then
  ARGS=(--local cache_local)
else
  ARGS=()
fi
if ! "$PY" -m mandatos.coletar "${ARGS[@]}" 2> >(tee "$ERROS" >&2); then
  sleep 0.2  # deixa o tee terminar de gravar
  if grep -q "(Bloqueio)" "$ERROS"; then
    echo
    echo "A Câmara bloqueou a coleta automática. Não tente de novo agora nem troque de rede."
    passos_manual
  elif [ "$MODO" = manual ]; then
    echo
    echo "Confira se os 4 arquivos estão em cache_local/ com os nomes exatos."
    passos_manual
  fi
  echo
  echo "Nada foi alterado em dados/: o site continua com a última versão boa."
  exit 1
fi

if git diff --quiet -- dados/ && [ -z "$(git ls-files --others --exclude-standard dados/)" ]; then
  echo "Sem novidades: dados/ não mudou."
  exit 0
fi

echo
echo "== Alterações em dados/"
git status --short -- dados/
git diff --stat -- dados/

echo
echo "== Gerando o site em _site/"
"$PY" -m mandatos.site
echo "Para conferir: $PY -m http.server -d _site 8000 --bind 127.0.0.1  (http://localhost:8000)"

RAMO=$(git branch --show-current)
echo
if [ "$RAMO" != main ]; then
  echo "Atenção: você está no ramo '$RAMO'. Só o push no main publica o site."
fi
read -r -p "Fazer commit de dados/ e push para '$RAMO'? [s/N] " RESP
if [[ "$RESP" =~ ^[sS]$ ]]; then
  git add dados/
  git commit -m "dados: atualização $MODO de $(date +%Y-%m-%d)"
  git push
  echo "Enviado."
else
  echo "Sem commit. As alterações ficaram em dados/ para você revisar."
fi

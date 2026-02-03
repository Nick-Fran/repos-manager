#!/usr/bin/env bash

# --- Configurações ---
set -e

# Garante execução em bash
if [ -z "$BASH_VERSION" ]; then
  echo "❌ Este script precisa ser executado com bash."
  exit 1
fi

# Cores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}📝 Gerador de Release Notes (detecção automática de versões)${NC}"
echo "------------------------------------------------"

# 1) Coleta commits que contêm versões:
#    vX.X.X | v-X.X.X | v.X.X.X
version_commits=$(git log --pretty=format:"%H %s" | grep -E 'v[-.]?[0-9]+\.[0-9]+\.[0-9]+' || true)

if [ -z "$version_commits" ]; then
    echo -e "${RED}ERRO: Nenhum commit de versão encontrado no histórico.${NC}"
    exit 1
fi

declare -A VERSION_TO_COMMIT

# 2) Extrai, normaliza e mapeia versão → commit
while read -r commit subject; do
  if [[ $subject =~ (v[-.]?[0-9]+\.[0-9]+\.[0-9]+) ]]; then
    raw_version="${BASH_REMATCH[1]}"
    normalized_version=$(echo "$raw_version" | sed 's/^v[-.]/v/')
    semver="${normalized_version#v}"
    VERSION_TO_COMMIT["$semver"]="$commit"
  fi
done <<< "$version_commits"

# 3) Ordena versões corretamente (SemVer)
sorted_versions=$(printf "%s\n" "${!VERSION_TO_COMMIT[@]}" | sort -V)

if [ "$(echo "$sorted_versions" | wc -l)" -lt 2 ]; then
    echo -e "${RED}ERRO: É necessário ao menos duas versões para gerar release notes.${NC}"
    exit 1
fi

previous_version=$(echo "$sorted_versions" | tail -n 2 | head -n 1)
latest_version=$(echo "$sorted_versions" | tail -n 1)

previous_commit="${VERSION_TO_COMMIT[$previous_version]}"
latest_commit="${VERSION_TO_COMMIT[$latest_version]}"

echo -e "📦 Versão anterior detectada: ${YELLOW}v$previous_version${NC}"
echo -e "📦 Última versão detectada:   ${GREEN}v$latest_version${NC}"

# 4) Coleta commits entre versões
commit_log=$(git log "$previous_commit..$latest_commit" --pretty=format:"%s")

if [ -z "$commit_log" ]; then
    echo -e "${YELLOW}⚠️ Nenhum commit encontrado entre as versões.${NC}"
    exit 0
fi

release_date=$(git log -1 --pretty=format:"%as" "$latest_commit")

timestamp=$(date "+%Y%m%d%H%M%S")
safe_version=$(echo "v$latest_version" | sed 's/\./_/g')
OUTPUT_FILE="RELEASE_NOTES_${timestamp}_${safe_version}.md"

echo -e "\n${YELLOW}✍️  Gerando o arquivo ${OUTPUT_FILE}...${NC}"

echo "# Release Notes: Versão v$latest_version (${release_date})" > "$OUTPUT_FILE"
echo "" >> "$OUTPUT_FILE"
echo "Esta release inclui as alterações entre as versões \`v$previous_version\` e \`v$latest_version\`." >> "$OUTPUT_FILE"

process_category() {
    local category_name="$1"
    local title="$2"
    local commits="$3"

    local filtered_commits
    filtered_commits=$(echo "$commits" | grep -E "${category_name}(\([^)]+\))?:" || true)

    if [ -n "$filtered_commits" ]; then
        echo -e "\n🔎 ${title} encontrados (${category_name}):"

        # 👉 Print each matched commit immediately
        while read -r line; do
            echo "  ✔ $line"
        done <<< "$filtered_commits"

        # 👉 Still write to release notes file
        echo -e "\n## ${title}\n" >> "$OUTPUT_FILE"
        echo "$filtered_commits" \
          | sed -E "s/.*${category_name}(\([^)]+\))?: //" \
          | sed 's/^/- /' >> "$OUTPUT_FILE"
    fi
}


process_category "feat" "Novas Funcionalidades (Features)" "$commit_log"
process_category "fix" "Correções de Bugs (Fixes)" "$commit_log"
process_category "refactor" "Refatorações de Código (Refactor)" "$commit_log"
process_category "perf" "Melhorias de Performance (Performance)" "$commit_log"
process_category "chore" "Tarefas de Manutenção (Chores)" "$commit_log"
process_category "docs" "Documentação (Docs)" "$commit_log"

echo -e "\n${GREEN}🎉 Arquivo '${OUTPUT_FILE}' gerado com sucesso!${NC}"
echo "------------------------------------------------"
cat "$OUTPUT_FILE"
echo "------------------------------------------------"

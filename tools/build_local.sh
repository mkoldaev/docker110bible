#!/usr/bin/env bash
set -euo pipefail

# Локальная сборка (и опционально публикация) FROM scratch образов для выбранных или всех 110 языков.
# Примеры:
#   ./tools/build_local.sh ru en tt
#   PUSH=1 PLATFORMS="linux/amd64,linux/arm64" ./tools/build_local.sh all

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_ROOT}"

DOCKERHUB_REPO="${DOCKERHUB_REPO:-mkoldaev/bible}"
GHCR_REPO="${GHCR_REPO:-}"
PUSH="${PUSH:-0}"
PLATFORMS="${PLATFORMS:-}"
LATEST_LANG="${LATEST_LANG:-ru}"

if [[ $# -eq 0 || "$1" == "all" ]]; then
  LANGS=($(python3 -c 'import json; print(" ".join(x["code"] for x in json.load(open("config/languages.json"))))'))
else
  LANGS=("$@")
fi

echo "Building ${#LANGS[@]} language image(s)..."

for lang in "${LANGS[@]}"; do
  echo "==> [${lang}] Building FROM scratch image..."
  TAG_ARGS=(-t "${DOCKERHUB_REPO}:${lang}")
  if [[ -n "${LATEST_LANG}" && "${lang}" == "${LATEST_LANG}" ]]; then
    TAG_ARGS+=(-t "${DOCKERHUB_REPO}:latest")
  fi
  if [[ -n "${GHCR_REPO}" ]]; then
    TAG_ARGS+=(-t "${GHCR_REPO}:${lang}")
    if [[ -n "${LATEST_LANG}" && "${lang}" == "${LATEST_LANG}" ]]; then
      TAG_ARGS+=(-t "${GHCR_REPO}:latest")
    fi
  fi

  if [[ -n "${PLATFORMS}" ]]; then
    PUSH_FLAG=()
    if [[ "${PUSH}" == "1" ]]; then
      PUSH_FLAG=(--push)
    else
      PUSH_FLAG=(--load)
    fi
    docker buildx build \
      --platform "${PLATFORMS}" \
      --build-arg "LANG_CODE=${lang}" \
      "${TAG_ARGS[@]}" \
      "${PUSH_FLAG[@]}" \
      .
  else
    docker build \
      --build-arg "LANG_CODE=${lang}" \
      "${TAG_ARGS[@]}" \
      .
    if [[ "${PUSH}" == "1" ]]; then
      docker push "${DOCKERHUB_REPO}:${lang}"
      if [[ -n "${LATEST_LANG}" && "${lang}" == "${LATEST_LANG}" ]]; then
        docker push "${DOCKERHUB_REPO}:latest"
      fi
      if [[ -n "${GHCR_REPO}" ]]; then
        docker push "${GHCR_REPO}:${lang}"
        if [[ -n "${LATEST_LANG}" && "${lang}" == "${LATEST_LANG}" ]]; then
          docker push "${GHCR_REPO}:latest"
        fi
      fi
    fi
  fi
done

echo "Done (${#LANGS[@]} languages)."

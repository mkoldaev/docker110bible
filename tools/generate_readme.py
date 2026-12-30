#!/usr/bin/env python3
"""Генерация README.md с таблицей всех 110 языков из config/languages.json."""

import json
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(REPO_ROOT, "config/languages.json"), "r", encoding="utf-8") as f:
    langs = json.load(f)

rows = []
for idx, item in enumerate(langs, 1):
    code = item["code"]
    native = item["native_name"]
    ru = item["russian_name"]
    en = item["english_name"]
    tr = item["translation_name"]
    ui_badge = "Родной UI" if item.get("has_native_ui") else "EN UI + родные книги"
    rows.append(f"| {idx} | `{code}` | {native} | {ru} / {en} | {tr} | {ui_badge} | `docker run --rm -it mkoldaev/bible:{code}` |")

table_md = "\n".join(rows)

readme = f"""# docker110bible — Священное Писание в Docker `FROM scratch` на 110 языках

Дорогие братья и сестры!  
Да благословит вас Господь Бог!  
Распространяйте Слово Божие всегда и для всех!

Минималистичные автономные Docker-образы **`FROM scratch`** (**~2 МБ** в сжатом виде в реестре / ~7–10 МБ на диске) со встроенным нативным **C++20** консольным ридером и мгновенным полнотекстовым **BM25-поиском** по всей Библии на **110 языках мира**.

Внутри каждого контейнера — **ровно один статически слинкованный бинарный файл (`/bible`, `musl`)** со вшитым текстом Библии из [mkoldaev/BibleXML](https://github.com/mkoldaev/BibleXML) и движком на базе [mkoldaev/BibleFullSearch](https://github.com/mkoldaev/BibleFullSearch): без ОС, без `/bin/sh`, без `libc`, без `ncurses`, без `sqlite` и без внешних файлов.

---

## Быстрый старт

### 1. Интерактивный консольный ридер с полнотекстовым поиском (TUI)

```bash
docker run --rm -it mkoldaev/bible:ru
```

Сразу открыть конкретную книгу и главу (например, Евангелие от Иоанна — 43-я книга, 1-я глава):

```bash
docker run --rm -it mkoldaev/bible:ru 43 1
```

С сохранением закладки (позиции чтения) между запусками:

```bash
docker run --rm -it -v bible_state:/data mkoldaev/bible:ru
```

### 2. Быстрый вывод главы в консоль (100% совместимость со старым `docker50bible`)

```bash
# Евангелие от Иоанна (книга 43), глава 1
docker run --rm mkoldaev/bible:ru 43 1

# 1-я глава указанной книги (например, Псалтирь, псалом 1)
docker run --rm mkoldaev/bible:ru 19

# Без аргументов и без -it — Бытие, глава 1
docker run --rm mkoldaev/bible:ru
```

### 3. Мгновенный полнотекстовый BM25-поиск из CLI

```bash
docker run --rm mkoldaev/bible:ru --search "возлюбил бог мир"
docker run --rm mkoldaev/bible:ru --search '"да будет свет"' --limit 10
docker run --rm mkoldaev/bible:en --search "for god so loved the world" --limit 5
docker run --rm mkoldaev/bible:ru --books
docker run --rm mkoldaev/bible:ru --lang-info
```

### 4. Зеркало в GitHub Container Registry (GHCR)

Все те же multi-arch образы (`linux/amd64` + `linux/arm64`) доступны в GHCR без rate-лимитов Docker Hub:

```bash
docker run --rm -it ghcr.io/mkoldaev/bible:ru
docker run --rm ghcr.io/mkoldaev/bible:en 43 3
```

---

## Горячие клавиши в интерактивном режиме (`-it`)

| Клавиша | Действие | Резервная клавиша |
|---|---|---|
| `→` / `←` | Глава вперёд / назад | — |
| `Shift + →` / `←` | Книга вперёд / назад | `]` / `[` |
| `↑` / `↓`, `PgUp` / `PgDn`, `Home` / `End` | Прокрутка текста главы | `j` / `k`, `Space`, колесо мыши |
| `Ctrl + Shift + C` | Перейти к номеру главы | `c` |
| `Ctrl + Shift + B` | Выбрать книгу по номеру (`1..66`) или названию | `b` |
| `Ctrl + Shift + F` | Полнотекстовый поиск по всей Библии | `f` или `/` |
| `Enter` (в результатах поиска) | Перейти к найденному стиху с подсветкой | — |
| `n` / `N` | Следующий / предыдущий результат поиска | `r` (вернуться к списку) |
| `Ctrl + +` / `-` / `0` | Масштаб текста (VT100 / OSC 66) | `+` / `-` / `0` |
| `Esc` | Закрыть диалог / снять подсветку | — |
| `q` / `Ctrl + Q` | Выход с сохранением позиции чтения | — |

---

## Локальная сборка любого из 110 языков

Сборка полностью автоматизирована через multi-stage `Dockerfile` (`alpine:3.21` + статический `g++ -static` на `musl` → `FROM scratch`):

```bash
# Собрать один язык (XML скачается автоматически из mkoldaev/BibleXML)
docker build --build-arg LANG_CODE=ru -t mkoldaev/bible:ru .

# Собрать несколько языков через скрипт
./tools/build_local.sh ru en de es tt

# Собрать и запушить multi-arch (amd64 + arm64) для всех 110 языков
PUSH=1 PLATFORMS="linux/amd64,linux/arm64" ./tools/build_local.sh all
```

## Автоматическая публикация через GitHub Actions

В репозитории настроен workflow `.github/workflows/publish-docker.yml`:
1. Зайдите в **Actions → Build & Publish 110-Language FROM scratch Images → Run workflow**.
2. Укажите `langs: all` (или список кодов, например `ru,en,tt`), выберите целевые реестры (`push_dockerhub`, `push_ghcr`).
3. Для публикации на Docker Hub добавьте в **Settings → Secrets and variables → Actions** секреты `DOCKERHUB_USERNAME` (`mkoldaev`) и `DOCKERHUB_TOKEN`. Для публикации в GHCR дополнительные секреты не требуются.

---

## Все 110 языков (`mkoldaev/bible:<код>`)

| № | Тег | Язык | Русский / English | Перевод | Интерфейс | Команда запуска |
|---:|---|---|---|---|---|---|
{table_md}
"""

with open(os.path.join(REPO_ROOT, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)

print(f"Generated README.md with {len(langs)} languages.")

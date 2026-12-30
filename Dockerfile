# syntax=docker/dockerfile:1.7

FROM alpine:3.21 AS builder

ARG LANG_CODE=ru
ARG XML_BASE_URL=https://raw.githubusercontent.com/mkoldaev/BibleXML/main

RUN apk add --no-cache \
        g++ \
        make \
        python3 \
        ca-certificates \
        binutils

WORKDIR /src

COPY Makefile ./
COPY config ./config
COPY i18n ./i18n
COPY tools ./tools
COPY src ./src

# Generate embedded C++20 Bible dataset & localized UI from mkoldaev/BibleXML
RUN python3 tools/generate_from_xml.py \
        --lang "${LANG_CODE}" \
        --config config/languages.json \
        --i18n-dir i18n/langs \
        --xml-base-url "${XML_BASE_URL}" \
        --output src/data/bible_lang_data.cpp

# Build fully static musl C++20 binary (zero runtime shared library dependencies)
RUN make -j"$(nproc)" STATIC=1 && \
    strip --strip-all build/bible && \
    ls -lh build/bible && \
    ( ! ldd build/bible 2>&1 | grep -q '=>' )

# Smoke-test embedded binary directly in builder stage
RUN ./build/bible --lang-info && \
    test "$(./build/bible --books | wc -l)" -eq 66 && \
    ./build/bible 43 1 | head -n 5 && \
    SAMPLE_Q="$(./build/bible --lang-info | awk -F= '$1=="sample_query"{print $2}')" && \
    ./build/bible --search "${SAMPLE_Q}" --limit 3 && \
    mkdir -p /out/data && chmod 1777 /out/data

FROM scratch

ARG LANG_CODE=ru

LABEL org.opencontainers.image.title="Holy Bible (${LANG_CODE}) — Standalone TUI & Full-Text Search"
LABEL org.opencontainers.image.description="Minimal FROM scratch C++20 Bible reader with instant BM25 full-text search across 110 languages"
LABEL org.opencontainers.image.source="https://github.com/mkoldaev/docker110bible"
LABEL org.opencontainers.image.url="https://theholybible.site"

ENV TERM=xterm-256color
ENV BIBLE_SEARCH_STATE_FILE=/data/state.conf

COPY --from=builder /src/build/bible /bible
COPY --from=builder /out/data /data

ENTRYPOINT ["/bible"]

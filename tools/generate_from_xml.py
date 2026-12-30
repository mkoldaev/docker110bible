#!/usr/bin/env python3
"""
Генератор встроенного C++20 датасета Библии и строк интерфейса (bible_lang_data.cpp)
из XML-файлов репозитория mkoldaev/BibleXML для всех 110 языков.
"""

import argparse
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET


DEFAULT_XML_BASE_URL = "https://raw.githubusercontent.com/mkoldaev/BibleXML/main"


def escape_cpp_string(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", "")
        .replace("\n", "\\n")
        .replace("\t", "\\t")
    )


def make_short_name(name: str) -> str:
    s = name.strip()
    if len(s) <= 10:
        return s
    parts = s.split()
    if len(parts) >= 2 and parts[0].rstrip(".").isdigit():
        head = parts[0] + " " + parts[1]
        return head[:10] if len(head) > 10 else head
    return s[:9].rstrip() + "."


def extract_sample_query(verse_text: str, is_cjk: bool) -> str:
    s = verse_text.strip()
    if not s:
        return "God"
    if is_cjk:
        # Take a compact substring of non-punctuation characters
        clean = re.sub(r'[\s\.,;:!?\-\(\)\[\]"\'«»„“”।。、！？：；「」『』]+', "", s)
        return clean[:4] if len(clean) >= 4 else (clean or s[:4])
    words = [w for w in re.findall(r"[^\s\.,;:!?\-\(\)\[\]\"'«»„“”।。、！？：；]+", s) if len(w) >= 2]
    if len(words) >= 3:
        return " ".join(words[:3])
    if words:
        return " ".join(words)
    return s[:12]


def extract_sample_phrase(verse_text: str, is_cjk: bool) -> str:
    s = verse_text.strip()
    if not s:
        return '"God"'
    if is_cjk:
        clean = re.sub(r'[\r\n"]+', "", s)
        seg = clean[:4] if len(clean) >= 4 else clean
        return f'"{seg}"'
    words = [w for w in re.findall(r"[^\s\.,;:!?\-\(\)\[\]\"'«»„“”।。、！？：；]+", s) if w]
    seg = " ".join(words[:2]) if len(words) >= 2 else (words[0] if words else s[:10])
    return f'"{seg}"'


def parse_xml_bible(xml_path: str):
    tree = ET.parse(xml_path)
    root = tree.getroot()

    version_el = root.find("./descripion/version")
    if version_el is None:
        version_el = root.find("./description/version")
    version_text = (version_el.text or "").strip() if version_el is not None else ""

    ch_el = root.find("./chapterviews/chapter")
    chapter_word = (ch_el.attrib.get("name") or "").strip() if ch_el is not None else ""

    book_names = []
    for bk in root.findall("./booknames/book"):
        book_names.append((bk.attrib.get("name") or "").strip())

    books_data = []
    for b_idx, bt in enumerate(root.findall("./booktext"), 1):
        chapters = []
        for c_idx, ch in enumerate(bt.findall("./chapter"), 1):
            verses = []
            for v_idx, v in enumerate(ch.findall("./verse"), 1):
                vid = (v.attrib.get("id") or "").strip()
                vnum = v_idx
                if "." in vid:
                    tail = vid.rsplit(".", 1)[-1]
                    if tail.isdigit():
                        vnum = int(tail)
                vtext = "".join(v.itertext()).strip()
                # Collapse any embedded newlines/tabs to single spaces
                vtext = re.sub(r"\s+", " ", vtext)
                verses.append((vnum, vtext))
            if not verses:
                verses = [(1, "[—]")]
            chapters.append(verses)
        if not chapters:
            chapters = [[(1, "[—]")]]
        books_data.append(chapters)

    if len(books_data) != 66:
        raise ValueError(f"Expected 66 <booktext> entries in {xml_path}, got {len(books_data)}")
    if len(book_names) != 66:
        raise ValueError(f"Expected 66 <booknames/book> entries in {xml_path}, got {len(book_names)}")

    return {
        "version": version_text,
        "chapter_word": chapter_word,
        "book_names": book_names,
        "books_data": books_data,
    }


def download_xml(lang_code: str, xml_file: str, base_url: str, dest_path: str):
    url = f"{base_url.rstrip('/')}/{xml_file.lstrip('/')}"
    os.makedirs(os.path.dirname(os.path.abspath(dest_path)), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "docker110bible-builder/2.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    with open(dest_path, "wb") as f:
        f.write(data)
    return dest_path


def build_ui_strings(lang_meta: dict, parsed: dict, i18n_dir: str):
    code = lang_meta["code"]
    i18n_path = os.path.join(i18n_dir, f"{code}.json")
    en_path = os.path.join(i18n_dir, "en.json")

    if os.path.isfile(i18n_path):
        with open(i18n_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        ui = dict(meta["ui"])
        short_names = [b[1] for b in meta["books"]] if len(meta.get("books", [])) == 66 else None
        return ui, short_names, True

    with open(en_path, "r", encoding="utf-8") as f:
        en_meta = json.load(f)

    ui = dict(en_meta["ui"])
    native_name = lang_meta["native_name"]
    translation = lang_meta.get("translation_name") or parsed["version"] or native_name
    ch_word = parsed["chapter_word"] or "Chapter"

    ui["chapter_hdr_tpl"] = f"{{0}} — {ch_word} {{1}} / {{2}}"
    ui["status_left_tpl"] = f" [{{0}}/{{1}}] {{2}} — {ch_word} {{3}}/{{4}} ({{5}} {{6}})"
    ui["help_text"] = (
        f"BibleFullSearch ({code}) — {native_name} ({translation})\n\n"
        "Usage:\n"
        "  bible                     Launch interactive TUI reader\n"
        "  bible [book] [chapter]    Open or print Book (1..66) and Chapter\n"
        "  bible --books             List all 66 books\n"
        "  bible --search \"query\"    Run full-text BM25 search to stdout\n"
        "  bible --print [b] [c]     Force print chapter to stdout\n"
        "  bible --state <file>      Use a custom reading-state file\n"
        "  bible --lang-info         Print embedded language metadata\n"
        "  bible --help              Show this help message\n\n"
        "Interactive keybindings:\n"
        "  → / ←                  Next / previous chapter\n"
        "  Left Shift + → / ←     Next / previous book (also ] / [)\n"
        "  ↑ / ↓, PgUp / PgDn     Scroll chapter text\n"
        "  Ctrl+Shift+C (or c)    Jump to chapter number\n"
        "  Ctrl+Shift+B (or b)    Jump to book by number (1..66) or name\n"
        "  Ctrl+Shift+F (or f,/)  Full-text search across the entire Bible\n"
        "  Ctrl++ / Ctrl+- / ^0   Increase / decrease / reset font size (also + / - / 0)\n"
        "  n / N                  Next / previous search match\n"
        "  q / Ctrl+Q             Quit and save reading position\n"
    )

    is_cjk = bool(lang_meta.get("is_cjk", False))
    # John 3:16 (book 43, chapter 3, verse 16) with safe fallback to Genesis 1:1
    books_data = parsed["books_data"]
    sample_b, sample_c, sample_v = 1, 1, 1
    sample_text = books_data[0][0][0][1]
    if len(books_data) >= 43 and len(books_data[42]) >= 3:
        for vnum, vtxt in books_data[42][2]:
            if vnum == 16 and vtxt.strip():
                sample_b, sample_c, sample_v = 43, 3, 16
                sample_text = vtxt
                break

    ui["sample_search_query"] = extract_sample_query(sample_text, is_cjk)
    ui["sample_book"] = sample_b
    ui["sample_chapter"] = sample_c
    ui["sample_verse"] = sample_v

    gen1_v1 = books_data[0][0][0][1]
    ui["sample_phrase_query"] = extract_sample_phrase(gen1_v1, is_cjk)
    ui["sample_phrase_verse"] = books_data[0][0][0][0]
    return ui, None, False


def main():
    parser = argparse.ArgumentParser(description="Generate embedded C++20 Bible dataset from BibleXML")
    parser.add_argument("--lang", required=True, help="Language code (one of 110 codes in config/languages.json)")
    parser.add_argument("--config", default="config/languages.json", help="Path to 110-language registry JSON")
    parser.add_argument("--i18n-dir", default="i18n/langs", help="Directory with native UI JSON files")
    parser.add_argument("--xml", default="", help="Path to local <lang>bible.xml (optional; downloads if omitted)")
    parser.add_argument("--xml-dir", default="", help="Path to local BibleXML clone root (optional)")
    parser.add_argument("--xml-base-url", default=DEFAULT_XML_BASE_URL, help="Base URL for downloading XML")
    parser.add_argument("--cache-dir", default=".xml_cache", help="Cache directory for downloaded XML")
    parser.add_argument("--output", required=True, help="Output path for src/data/bible_lang_data.cpp")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        langs = json.load(f)
    lang_map = {item["code"]: item for item in langs}
    if args.lang not in lang_map:
        raise SystemExit(f"Unknown language code '{args.lang}'. Available: {len(lang_map)} languages.")
    lang_meta = lang_map[args.lang]

    xml_path = args.xml
    if not xml_path and args.xml_dir:
        candidate = os.path.join(args.xml_dir, lang_meta["xml_file"])
        if os.path.isfile(candidate):
            xml_path = candidate
    if not xml_path:
        cached = os.path.join(args.cache_dir, lang_meta["xml_file"])
        if not os.path.isfile(cached):
            print(f"Downloading {lang_meta['xml_file']} from {args.xml_base_url} ...", flush=True)
            download_xml(args.lang, lang_meta["xml_file"], args.xml_base_url, cached)
        xml_path = cached

    parsed = parse_xml_bible(xml_path)
    ui, i18n_short_names, has_native_ui = build_ui_strings(lang_meta, parsed, args.i18n_dir)

    books_entries = []
    chapters_entries = []
    verses_entries = []

    for b_idx, chapters in enumerate(parsed["books_data"]):
        name = parsed["book_names"][b_idx]
        short_name = i18n_short_names[b_idx] if i18n_short_names else make_short_name(name)
        first_ch = len(chapters_entries)
        books_entries.append((b_idx + 1, name, short_name, first_ch, len(chapters)))
        for c_idx, verses in enumerate(chapters):
            first_v = len(verses_entries)
            chapters_entries.append((b_idx, c_idx + 1, first_v, len(verses)))
            for vnum, vtext in verses:
                byte_len = len(vtext.encode("utf-8"))
                verses_entries.append((b_idx, c_idx + 1, vnum, byte_len, vtext))

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as out:
        out.write(f"// Auto-generated from mkoldaev/BibleXML ({lang_meta['xml_file']}). Do not edit manually.\n")
        out.write('#include "data/bible_data.hpp"\n')
        out.write('#include "i18n/ui_strings.hpp"\n\n')
        out.write("namespace bible {\nnamespace {\n\n")

        out.write("const VerseMeta kVerses[] = {\n")
        for b_idx, ch_num, v_num, blen, text in verses_entries:
            out.write(
                f'    {{{b_idx}U, {ch_num}U, {v_num}U, {blen}U, "{escape_cpp_string(text)}"}},\n'
            )
        out.write("};\n\n")

        out.write("const ChapterMeta kChapters[] = {\n")
        for b_idx, ch_num, first_v, v_cnt in chapters_entries:
            out.write(f"    {{{b_idx}U, {ch_num}U, {first_v}U, {v_cnt}U}},\n")
        out.write("};\n\n")

        out.write("const BookMeta kBooks[] = {\n")
        for num, name, sname, first_ch, ch_cnt in books_entries:
            out.write(
                f'    {{{num}U, "{escape_cpp_string(name)}", "{escape_cpp_string(sname)}", {first_ch}U, {ch_cnt}U}},\n'
            )
        out.write("};\n\n")

        use_ru = "true" if lang_meta.get("use_ru_stemmer", False) else "false"
        is_cjk = "true" if lang_meta.get("is_cjk", False) else "false"
        is_rtl = "true" if lang_meta.get("is_rtl", False) else "false"

        out.write("const BibleDataset kDataset = {\n")
        out.write("    kBooks,\n")
        out.write(f"    {len(books_entries)}U,\n")
        out.write("    kChapters,\n")
        out.write(f"    {len(chapters_entries)}U,\n")
        out.write("    kVerses,\n")
        out.write(f"    {len(verses_entries)}U,\n")
        out.write(f'    "{escape_cpp_string(lang_meta["code"])}",\n')
        out.write(f'    "{escape_cpp_string(lang_meta["native_name"])}",\n')
        out.write(f"    {use_ru},\n")
        out.write(f"    {is_cjk},\n")
        out.write(f"    {is_rtl},\n")
        out.write("};\n\n")

        out.write("const UiStrings kUiStrings = {\n")
        str_fields = [
            ("lang_code", lang_meta["code"]),
            ("lang_native_name", lang_meta["native_name"]),
            ("chapter_hdr_tpl", ui["chapter_hdr_tpl"]),
            ("status_left_tpl", ui["status_left_tpl"]),
            ("verse_word", ui["verse_word"]),
            ("status_hints", ui["status_hints"]),
            ("book_picker_hdr_tpl", ui["book_picker_hdr_tpl"]),
            ("book_row_tpl", ui["book_row_tpl"]),
            ("search_hdr_tpl", ui["search_hdr_tpl"]),
            ("search_partial_tag", ui["search_partial_tag"]),
            ("search_no_results", ui["search_no_results"]),
            ("prompt_chapter_tpl", ui["prompt_chapter_tpl"]),
            ("prompt_book_tpl", ui["prompt_book_tpl"]),
            ("prompt_search", ui["prompt_search"]),
            ("err_enter_num_tpl", ui["err_enter_num_tpl"]),
            ("err_chapter_range_tpl", ui["err_chapter_range_tpl"]),
            ("err_book_range_tpl", ui["err_book_range_tpl"]),
            ("err_book_not_found", ui["err_book_not_found"]),
            ("err_tty_required", ui["err_tty_required"]),
            ("err_unknown_arg", ui["err_unknown_arg"]),
            ("err_use_help", ui["err_use_help"]),
            ("cli_query_tpl", ui["cli_query_tpl"]),
            ("cli_partial_tag", ui["cli_partial_tag"]),
            ("help_text", ui["help_text"]),
            ("sample_search_query", ui["sample_search_query"]),
        ]
        for _fname, val in str_fields:
            out.write(f'    "{escape_cpp_string(val)}",\n')
        out.write(f'    {int(ui["sample_book"])}U,\n')
        out.write(f'    {int(ui["sample_chapter"])}U,\n')
        out.write(f'    {int(ui["sample_verse"])}U,\n')
        out.write(f'    "{escape_cpp_string(ui["sample_phrase_query"])}",\n')
        out.write(f'    {int(ui["sample_phrase_verse"])}U,\n')
        out.write("};\n\n")

        out.write("} // namespace\n\n")
        out.write("const BibleDataset& get_bible() noexcept {\n")
        out.write("    return kDataset;\n")
        out.write("}\n\n")
        out.write("const UiStrings& get_ui_strings() noexcept {\n")
        out.write("    return kUiStrings;\n")
        out.write("}\n\n")
        out.write("} // namespace bible\n")

    print(
        f"Generated {args.output} ({lang_meta['code']} / {lang_meta['native_name']}): "
        f"{len(books_entries)} books, {len(chapters_entries)} chapters, {len(verses_entries)} verses "
        f"(native_ui={has_native_ui}, rtl={is_rtl}, cjk={is_cjk})"
    )


if __name__ == "__main__":
    main()

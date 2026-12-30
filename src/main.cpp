#include "data/bible_data.hpp"
#include "i18n/ui_strings.hpp"
#include "search/search_engine.hpp"
#include "state/app_state.hpp"
#include "tui/app.hpp"

#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>
#include <string_view>
#include <unistd.h>

namespace {

bool parse_positive_u16(std::string_view sv, uint16_t& out) {
    if (sv.empty() || sv.size() > 5) {
        return false;
    }
    uint32_t val = 0;
    for (char c : sv) {
        if (c < '0' || c > '9') {
            return false;
        }
        val = val * 10U + static_cast<uint32_t>(c - '0');
    }
    if (val == 0 || val > 65535U) {
        return false;
    }
    out = static_cast<uint16_t>(val);
    return true;
}

void print_help() {
    const auto& ds = bible::get_bible();
    const auto& ui = bible::get_ui_strings();
    std::cout << ui.help_text << "\n"
              << "Docker / CLI shortcuts (" << ds.lang_code << " — " << ds.lang_name << "):\n"
              << "  docker run --rm -it mkoldaev/bible:" << ds.lang_code << "                 Interactive TUI reader\n"
              << "  docker run --rm -it mkoldaev/bible:" << ds.lang_code << " 43 1            Open Book 43, Chapter 1 in TUI\n"
              << "  docker run --rm     mkoldaev/bible:" << ds.lang_code << " 43 1            Print Book 43, Chapter 1 to stdout\n"
              << "  docker run --rm     mkoldaev/bible:" << ds.lang_code << " --books         List all 66 books\n"
              << "  docker run --rm     mkoldaev/bible:" << ds.lang_code << " --search \"...\"  Full-text BM25 search\n"
              << "  --print / -p [book] [chapter]                         Force print chapter to stdout\n";
}

void print_books() {
    const auto& ds = bible::get_bible();
    for (uint32_t i = 1; i <= ds.book_count; ++i) {
        const auto& bm = ds.book(static_cast<uint16_t>(i));
        std::cout << bm.number << ". " << bm.name << " (" << bm.chapter_count << ")\n";
    }
}

void print_chapter(uint16_t book_num, uint16_t chapter_num) {
    const auto& ds = bible::get_bible();
    const auto& ui = bible::get_ui_strings();
    const auto& bm = ds.book(book_num);
    const auto& ch = ds.chapter(book_num, chapter_num);

    std::cout << bible::format_ui(
                     ui.chapter_hdr_tpl,
                     {bm.name, std::to_string(ch.chapter_num), std::to_string(bm.chapter_count)}
                 )
              << "\n\n";
    for (uint32_t i = 0; i < ch.verse_count; ++i) {
        const auto& v = ds.verses[ch.first_verse + i];
        std::cout << v.verse_num << " " << std::string_view(v.text, v.text_length) << "\n";
    }
}

void print_lang_info() {
    const auto& ds = bible::get_bible();
    const auto& ui = bible::get_ui_strings();
    std::cout << "lang_code=" << ds.lang_code << "\n"
              << "lang_name=" << ds.lang_name << "\n"
              << "book_count=" << ds.book_count << "\n"
              << "chapter_count=" << ds.chapter_count << "\n"
              << "verse_count=" << ds.verse_count << "\n"
              << "book1_name=" << ds.book(1).name << "\n"
              << "book1_chapters=" << ds.book(1).chapter_count << "\n"
              << "book2_name=" << ds.book(2).name << "\n"
              << "book2_chapters=" << ds.book(2).chapter_count << "\n"
              << "book43_name=" << ds.book(43).name << "\n"
              << "book43_chapters=" << ds.book(43).chapter_count << "\n"
              << "prompt_chapter=" << bible::format_ui(ui.prompt_chapter_tpl, {ds.book(2).name, std::to_string(ds.book(2).chapter_count)}) << "\n"
              << "prompt_book=" << bible::format_ui(ui.prompt_book_tpl, {std::to_string(ds.book_count)}) << "\n"
              << "prompt_search=" << ui.prompt_search << "\n"
              << "sample_query=" << ui.sample_search_query << "\n"
              << "sample_book=" << ui.sample_book << "\n"
              << "sample_chapter=" << ui.sample_chapter << "\n"
              << "sample_verse=" << ui.sample_verse << "\n"
              << "sample_phrase=" << ui.sample_phrase_query << "\n"
              << "sample_phrase_verse=" << ui.sample_phrase_verse << "\n";
}

} // namespace

int main(int argc, char** argv) {
    std::string state_path = bible::default_state_file_path();
    std::string cli_search;
    size_t cli_limit = 30;
    bool debug_keys = false;
    bool force_print = false;
    uint16_t pos_book = 0;
    uint16_t pos_chapter = 0;
    int pos_count = 0;

    const auto& ds = bible::get_bible();
    const auto& ui = bible::get_ui_strings();

    for (int i = 1; i < argc; ++i) {
        std::string_view arg(argv[i]);
        if (arg == "--help" || arg == "-h") {
            print_help();
            return 0;
        }
        if (arg == "--lang-info") {
            print_lang_info();
            return 0;
        }
        if (arg == "--books" || arg == "-b") {
            print_books();
            return 0;
        }
        if (arg == "--print" || arg == "-p") {
            force_print = true;
            continue;
        }
        if (arg == "--debug-keys") {
            debug_keys = true;
            continue;
        }
        if ((arg == "--state" || arg == "-s") && i + 1 < argc) {
            state_path = argv[++i];
        } else if ((arg == "--search" || arg == "-f") && i + 1 < argc) {
            cli_search = argv[++i];
        } else if (arg == "--limit" && i + 1 < argc) {
            cli_limit = static_cast<size_t>(std::max(1, std::atoi(argv[++i])));
        } else {
            uint16_t num = 0;
            if (pos_count < 2 && parse_positive_u16(arg, num)) {
                if (pos_count == 0) {
                    pos_book = num;
                } else {
                    pos_chapter = num;
                }
                ++pos_count;
            } else {
                std::cerr << ui.err_unknown_arg << arg << ui.err_use_help;
                return 2;
            }
        }
    }

    if (pos_count > 0) {
        if (pos_book < 1 || pos_book > ds.book_count) {
            std::cerr << bible::format_ui(ui.err_book_range_tpl, {std::to_string(ds.book_count)}) << "\n";
            return 2;
        }
        const auto& bm = ds.book(pos_book);
        if (pos_count == 1) {
            pos_chapter = 1;
        } else if (pos_chapter < 1 || pos_chapter > bm.chapter_count) {
            std::cerr << bible::format_ui(ui.err_chapter_range_tpl, {std::to_string(bm.chapter_count)}) << "\n";
            return 2;
        }
    }

    if (debug_keys) {
        bible::tui::Terminal term;
        if (!term.enter()) {
            std::cerr << ui.err_tty_required;
            return 1;
        }
        term.write_all("Press keys (q to quit):\r\n");
        while (!term.termination_requested()) {
            if (term.poll_input(50) > 0) {
                char buf[64];
                ssize_t n = term.read_bytes(buf, sizeof(buf));
                if (n > 0) {
                    std::string line = "bytes(" + std::to_string(n) + "): ";
                    for (ssize_t k = 0; k < n; ++k) {
                        char hex[8];
                        std::snprintf(hex, sizeof(hex), "%02X ", static_cast<unsigned char>(buf[k]));
                        line += hex;
                    }
                    line += "\r\n";
                    term.write_all(line);
                    if (n == 1 && buf[0] == 'q') break;
                }
            }
        }
        term.leave();
        return 0;
    }

    if (!cli_search.empty()) {
        bible::search::SearchEngine engine(ds);
        auto resp = engine.search(cli_search, cli_limit);
        char ms_buf[32];
        std::snprintf(ms_buf, sizeof(ms_buf), "%.2f", resp.elapsed_ms);
        std::cout << bible::format_ui(
            ui.cli_query_tpl,
            {
                resp.query,
                std::to_string(resp.total_matches),
                resp.partial_fallback ? ui.cli_partial_tag : "",
                ms_buf
            }
        );
        for (const auto& hit : resp.hits) {
            const auto& bm = ds.book(hit.book_num);
            std::cout << "[" << bm.name << " " << hit.chapter_num << ":" << hit.verse_num << "] "
                      << ds.verse_text(hit.verse_id) << "\n";
        }
        return 0;
    }

    const bool has_tty = (::isatty(STDIN_FILENO) != 0 && ::isatty(STDOUT_FILENO) != 0);

    // Non-interactive print mode (explicit --print, piped stdout, or legacy `docker run ... [book] [chapter]` without -it)
    if (force_print || !has_tty) {
        const uint16_t b = (pos_count > 0) ? pos_book : 1U;
        const uint16_t c = (pos_count > 0) ? pos_chapter : 1U;
        print_chapter(b, c);
        if (!force_print && pos_count == 0) {
            std::cerr << "\nTip: run with -it for interactive TUI, --search \"...\" for search, "
                      << "--books to list books, or pass [book] [chapter].\n";
        }
        return 0;
    }

    bible::search::SearchEngine engine(ds);
    bible::tui::App app(ds, engine, std::move(state_path), pos_book, pos_chapter);
    return app.run();
}

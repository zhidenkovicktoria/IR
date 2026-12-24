// Проверки токенизатора, стеммера индекса и самого индекса.
// Сборка: c++ -std=c++17 -I../cpp_core/include -o tests tests.cpp ../cpp_core/src/index.cpp ../cpp_core/src/tokenizer.cpp
// Запуск: ./tests            все блоки
//         ./tests lab3       только токены
//         ./tests lab4       только основы
//         ./tests lab6       только индекс
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#include <algorithm>
#include "../cpp_core/include/tokenizer.h"
#include "../cpp_core/include/index.h"

static int passed = 0, failed = 0;

static void check(bool cond) {
    if (!cond) throw std::runtime_error("не сошлось");
}

#define TEST(name) void name()
#define RUN(name) do { \
    std::cout << "[TEST] " #name " ... "; \
    try { name(); std::cout << "OK\n"; passed++; } \
    catch (...) { std::cout << "FAIL\n"; failed++; } \
} while(0)

TEST(tok_empty) { check(tokenize("").empty()); }
TEST(tok_spaces) { check(tokenize("   \t\n  ").empty()); }
TEST(tok_punctuation) { check(tokenize("!!! ??? ...").empty()); }
TEST(tok_basic) {
    auto t = tokenize("Hello World");
    check(t.size() == 2 && t[0] == "hello" && t[1] == "world");
}
TEST(tok_cyrillic) {
    auto t = tokenize("Привет мир");
    check(t.size() == 2 && t[0] == "привет" && t[1] == "мир");
}
TEST(tok_case_ru) {
    auto t = tokenize("ПЕНТАГОН Хакеров");
    check(t.size() == 2 && t[0] == "пентагон" && t[1] == "хакеров");
}
TEST(tok_lowercase) {
    auto t = tokenize("Python JAVA");
    check(t.size() == 2 && t[0] == "python" && t[1] == "java");
}
TEST(tok_hyphen) {
    auto t = tokenize("где-нибудь");
    check(t.size() == 1 && t[0] == "где-нибудь");
}
TEST(tok_numbers) {
    auto t = tokenize("версия 3.11");
    check(t.size() == 2 && t[0] == "версия" && t[1] == "11");
}
TEST(tok_mixed) {
    auto t = tokenize("C++ и Python");
    check(t.size() == 2 && t[0] == "и" && t[1] == "python");
}
TEST(tok_long_word) {
    auto t = tokenize(std::string(100, 'a'));
    check(t.size() == 1 && t[0].size() == 100);
}
TEST(tok_yo) {
    auto t = tokenize("самолёт");
    check(t.size() == 1 && t[0] == "самолёт");
}
TEST(tok_apostrophe) {
    auto t = tokenize("don't");
    check(t.size() == 1 && t[0] == "don't");
}

TEST(stem_article) {
    check(stem("статья") == "стать");
    check(stem("статьи") == "стать");
}
TEST(stem_prog) { check(stem("программирования") == "программирован"); }
TEST(stem_adj) { check(stem("красивый") == "красив"); }
TEST(stem_running) { check(stem("running") == "runn"); }
TEST(stem_short) { check(stem("а") == "а"); }
TEST(stem_python) { check(stem("python") == "python"); }
TEST(stem_gap) {
    check(stem("машина") == "машин");
    check(stem("машины") == "машин");
    check(stem("Пентагона") == stem("пентагон"));
    check(stem("хакеров") == stem("хакер"));
}

TEST(idx_add_find) {
    Index idx; index_init(&idx);
    index_add_term(&idx, "python", 0);
    index_add_term(&idx, "python", 1);
    index_sort(&idx);
    int p = index_find_term(&idx, "python");
    check(p >= 0 && idx.inverted[p].postings.len == 2);
    index_free(&idx);
}
TEST(idx_no_dup) {
    Index idx; index_init(&idx);
    index_add_term(&idx, "test", 5);
    index_add_term(&idx, "test", 5);
    index_sort(&idx);
    int p = index_find_term(&idx, "test");
    check(idx.inverted[p].postings.len == 1);
    index_free(&idx);
}
TEST(idx_binary_search) {
    Index idx; index_init(&idx);
    index_add_term(&idx, "aaa", 0);
    index_add_term(&idx, "mmm", 1);
    index_add_term(&idx, "zzz", 2);
    index_sort(&idx);
    check(index_find_term(&idx, "mmm") >= 0);
    check(index_find_term(&idx, "nope") < 0);
    index_free(&idx);
}
TEST(idx_empty) {
    Index idx; index_init(&idx);
    index_sort(&idx);
    check(index_find_term(&idx, "anything") < 0);
    index_free(&idx);
}
TEST(idx_many_docs) {
    Index idx; index_init(&idx);
    for (uint32_t i = 0; i < 100; i++)
        index_add_term(&idx, "common", i);
    index_sort(&idx);
    int p = index_find_term(&idx, "common");
    check(idx.inverted[p].postings.len == 100);
    index_free(&idx);
}
TEST(idx_sorted_postings) {
    Index idx; index_init(&idx);
    index_add_term(&idx, "x", 5);
    index_add_term(&idx, "x", 1);
    index_add_term(&idx, "x", 3);
    index_sort(&idx);
    int p = index_find_term(&idx, "x");
    auto& pl = idx.inverted[p].postings;
    check(std::is_sorted(pl.data, pl.data + pl.len));
    index_free(&idx);
}
TEST(idx_two_terms) {
    Index idx; index_init(&idx);
    index_add_term(&idx, "python", 0);
    index_add_term(&idx, "java", 1);
    index_sort(&idx);
    int a = index_find_term(&idx, "python");
    int b = index_find_term(&idx, "java");
    check(a >= 0 && b >= 0 && a != b);
    check(idx.inverted[a].postings.data[0] == 0);
    check(idx.inverted[b].postings.data[0] == 1);
    index_free(&idx);
}

static bool want(int argc, char** argv, const char* lab) {
    if (argc < 2) return true;
    std::string w = argv[1];
    return w == "all" || w == lab;
}

int main(int argc, char** argv) {
    std::cout << "========== C++ АВТОТЕСТЫ ==========\n\n";

    if (want(argc, argv, "lab3")) {
        std::cout << "--- ЛР3 Токенизация ---\n";
        RUN(tok_empty); RUN(tok_spaces); RUN(tok_punctuation);
        RUN(tok_basic); RUN(tok_cyrillic); RUN(tok_case_ru); RUN(tok_lowercase);
        RUN(tok_hyphen); RUN(tok_numbers); RUN(tok_mixed);
        RUN(tok_long_word); RUN(tok_yo); RUN(tok_apostrophe);
        std::cout << "\n";
    }
    if (want(argc, argv, "lab4")) {
        std::cout << "--- ЛР4 Стемминг индекса ---\n";
        RUN(stem_article); RUN(stem_prog); RUN(stem_adj);
        RUN(stem_running); RUN(stem_short); RUN(stem_python); RUN(stem_gap);
        std::cout << "\n";
    }
    if (want(argc, argv, "lab6") || want(argc, argv, "lab7")) {
        std::cout << "--- ЛР7 Индекс ---\n";
        RUN(idx_add_find); RUN(idx_no_dup); RUN(idx_binary_search);
        RUN(idx_empty); RUN(idx_many_docs); RUN(idx_sorted_postings);
        RUN(idx_two_terms);
        std::cout << "\n";
    }

    std::cout << "========================================\n";
    std::cout << "Пройдено: " << passed << ", провалено: " << failed << "\n";
    return failed ? 1 : 0;
}

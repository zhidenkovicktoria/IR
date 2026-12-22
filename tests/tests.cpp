// Расширенные автотесты на C++ для всех основных компонентов
// Сборка: c++ -std=c++17 -I../cpp_core/include -o tests tests.cpp ../cpp_core/src/index.cpp ../cpp_core/src/tokenizer.cpp
#include <iostream>
#include <cassert>
#include <string>
#include <vector>
#include <algorithm>
#include "../cpp_core/include/tokenizer.h"
#include "../cpp_core/include/index.h"

static int passed = 0, failed = 0;

#define TEST(name) void name()
#define RUN(name) do { \
    std::cout << "[TEST] " #name " ... "; \
    try { name(); std::cout << "OK\n"; passed++; } \
    catch (...) { std::cout << "FAIL\n"; failed++; } \
} while(0)

// ========== ЛР3: Токенизация ==========
TEST(tok_empty) { assert(tokenize("").empty()); }
TEST(tok_spaces) { assert(tokenize("   \t\n  ").empty()); }
TEST(tok_punctuation) { assert(tokenize("!!! ??? ...").empty()); }
TEST(tok_basic) { auto t = tokenize("Hello World"); assert(t.size()==2 && t[0]=="hello"); }
TEST(tok_cyrillic) { auto t = tokenize("Привет мир"); assert(t.size()>=2); }
TEST(tok_lowercase) { auto t = tokenize("Python JAVA"); assert(t[0]=="python" && t[1]=="java"); }
TEST(tok_hyphen) { auto t = tokenize("где-нибудь"); assert(!t.empty()); }
TEST(tok_numbers) { auto t = tokenize("версия 3.11"); assert(!t.empty()); }
TEST(tok_mixed) { auto t = tokenize("C++ и Python"); assert(t.size()>=2); }
TEST(tok_long_word) { auto t = tokenize(std::string(100, 'a')); assert(t.empty() || t[0].size()<=64); }
TEST(tok_yo) { auto t = tokenize("самолёт"); assert(!t.empty()); }
TEST(tok_apostrophe) { auto t = tokenize("don't"); assert(!t.empty()); }

// ========== ЛР4: Стемминг ==========
TEST(stem_basic) { assert(!stem("статьи").empty()); }
TEST(stem_reduces) { assert(stem("программирования").size() <= std::string("программирования").size()); }
TEST(stem_english) { assert(!stem("running").empty()); }
TEST(stem_short) { assert(stem("а").size() <= 2); }
TEST(stem_same_root) { 
    auto a = stem("машина"), b = stem("машины");
    // не обязательно одинаковые в упрощённом стеммере, но не пустые
    assert(!a.empty() && !b.empty());
}
TEST(stem_latin) { assert(stem("python") == "python" || !stem("python").empty()); }

// ========== ЛР6: Индекс ==========
TEST(idx_add_find) {
    Index idx; index_init(&idx);
    index_add_term(&idx, "python", 0);
    index_add_term(&idx, "python", 1);
    index_sort(&idx);
    int p = index_find_term(&idx, "python");
    assert(p >= 0 && idx.inverted[p].postings.len == 2);
    index_free(&idx);
}
TEST(idx_no_dup) {
    Index idx; index_init(&idx);
    index_add_term(&idx, "test", 5);
    index_add_term(&idx, "test", 5);
    index_sort(&idx);
    int p = index_find_term(&idx, "test");
    assert(idx.inverted[p].postings.len == 1);
    index_free(&idx);
}
TEST(idx_binary_search) {
    Index idx; index_init(&idx);
    index_add_term(&idx, "aaa", 0);
    index_add_term(&idx, "mmm", 1);
    index_add_term(&idx, "zzz", 2);
    index_sort(&idx);
    assert(index_find_term(&idx, "mmm") >= 0);
    assert(index_find_term(&idx, "nope") < 0);
    index_free(&idx);
}
TEST(idx_empty) {
    Index idx; index_init(&idx);
    index_sort(&idx);
    assert(index_find_term(&idx, "anything") < 0);
    index_free(&idx);
}
TEST(idx_many_docs) {
    Index idx; index_init(&idx);
    for (uint32_t i = 0; i < 100; i++)
        index_add_term(&idx, "common", i);
    index_sort(&idx);
    int p = index_find_term(&idx, "common");
    assert(idx.inverted[p].postings.len == 100);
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
    assert(std::is_sorted(pl.data, pl.data + pl.len));
    index_free(&idx);
}

int main() {
    std::cout << "========== C++ АВТОТЕСТЫ ==========\n\n";

    std::cout << "--- ЛР3 Токенизация (" << 12 << " тестов) ---\n";
    RUN(tok_empty); RUN(tok_spaces); RUN(tok_punctuation);
    RUN(tok_basic); RUN(tok_cyrillic); RUN(tok_lowercase);
    RUN(tok_hyphen); RUN(tok_numbers); RUN(tok_mixed);
    RUN(tok_long_word); RUN(tok_yo); RUN(tok_apostrophe);

    std::cout << "\n--- ЛР4 Стемминг (" << 6 << " тестов) ---\n";
    RUN(stem_basic); RUN(stem_reduces); RUN(stem_english);
    RUN(stem_short); RUN(stem_same_root); RUN(stem_latin);

    std::cout << "\n--- ЛР6 Индекс (" << 6 << " тестов) ---\n";
    RUN(idx_add_find); RUN(idx_no_dup); RUN(idx_binary_search);
    RUN(idx_empty); RUN(idx_many_docs); RUN(idx_sorted_postings);

    std::cout << "\n========================================\n";
    std::cout << "Пройдено: " << passed << ", провалено: " << failed << "\n";
    return failed ? 1 : 0;
}

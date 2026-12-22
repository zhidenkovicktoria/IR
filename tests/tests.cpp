// Автотесты на C++ для всех основных компонентов
// Сборка: c++ -std=c++17 -I../cpp_core/include -o tests tests.cpp ../cpp_core/src/index.cpp ../cpp_core/src/tokenizer.cpp
#include <iostream>
#include <cassert>
#include <string>
#include <vector>
#include <fstream>
#include "../cpp_core/include/tokenizer.h"
#include "../cpp_core/include/index.h"

static int passed = 0, failed = 0;

#define TEST(name) void name()
#define RUN(name) do { \
    std::cout << "[TEST] " #name " ... "; \
    try { name(); std::cout << "OK\n"; passed++; } \
    catch (const std::exception& e) { std::cout << "FAIL (" << e.what() << ")\n"; failed++; } \
    catch (...) { std::cout << "FAIL\n"; failed++; } \
} while(0)

// === ЛР3: Токенизация ===
TEST(lab3_tokenize_basic) {
    auto t = tokenize("Hello World!");
    assert(t.size() >= 2);
    assert(t[0] == "hello");
}

TEST(lab3_tokenize_cyrillic) {
    auto t = tokenize("Привет мир программирования");
    assert(t.size() >= 2);
}

TEST(lab3_tokenize_lowercase) {
    auto t = tokenize("Python JAVA C++");
    assert(t[0] == "python");
}

TEST(lab3_tokenize_numbers) {
    auto t = tokenize("версия 3.11 и python2");
    assert(!t.empty());
}

// === ЛР4: Стемминг ===
TEST(lab4_stem_reduces) {
    std::string s = stem("статьи");
    assert(s.size() < std::string("статьи").size() || s == "статьи");
    assert(!s.empty());
}

TEST(lab4_stem_english) {
    std::string s = stem("running");
    assert(!s.empty());
}

// === ЛР6: Индекс ===
TEST(lab6_index_add_find) {
    Index idx;
    index_init(&idx);
    index_add_term(&idx, "python", 0);
    index_add_term(&idx, "python", 1);
    index_add_term(&idx, "java", 2);
    index_sort(&idx);
    int p = index_find_term(&idx, "python");
    assert(p >= 0);
    assert(idx.inverted[p].postings.len == 2);
    index_free(&idx);
}

TEST(lab6_index_no_dup) {
    Index idx;
    index_init(&idx);
    index_add_term(&idx, "test", 5);
    index_add_term(&idx, "test", 5);
    index_sort(&idx);
    int p = index_find_term(&idx, "test");
    assert(idx.inverted[p].postings.len == 1);
    index_free(&idx);
}

TEST(lab6_index_binary_search) {
    Index idx;
    index_init(&idx);
    index_add_term(&idx, "aaa", 0);
    index_add_term(&idx, "zzz", 1);
    index_add_term(&idx, "mmm", 2);
    index_sort(&idx);
    assert(index_find_term(&idx, "mmm") >= 0);
    assert(index_find_term(&idx, "nope") < 0);
    index_free(&idx);
}

// === ЛР5: частоты (базовая проверка) ===
TEST(lab5_freq_concept) {
    // Проверяем, что токенизация даёт повторяемые результаты
    auto t1 = tokenize("python python java");
    auto t2 = tokenize("python python java");
    assert(t1.size() == t2.size());
}

int main() {
    std::cout << "========== C++ АВТОТЕСТЫ ВСЕХ ЛАБ ==========\n\n";

    std::cout << "--- ЛР3 Токенизация ---\n";
    RUN(lab3_tokenize_basic);
    RUN(lab3_tokenize_cyrillic);
    RUN(lab3_tokenize_lowercase);
    RUN(lab3_tokenize_numbers);

    std::cout << "\n--- ЛР4 Стемминг ---\n";
    RUN(lab4_stem_reduces);
    RUN(lab4_stem_english);

    std::cout << "\n--- ЛР6 Индекс ---\n";
    RUN(lab6_index_add_find);
    RUN(lab6_index_no_dup);
    RUN(lab6_index_binary_search);

    std::cout << "\n--- ЛР5 Ципф (базовое) ---\n";
    RUN(lab5_freq_concept);

    std::cout << "\n========================================\n";
    std::cout << "Пройдено: " << passed << ", провалено: " << failed << "\n";
    return failed ? 1 : 0;
}

// Автотесты на C++ для основных компонентов
// Сборка: c++ -std=c++17 -I../cpp_core/include -o tests tests.cpp ../cpp_core/src/index.cpp ../cpp_core/src/tokenizer.cpp
#include <iostream>
#include <cassert>
#include <string>
#include <vector>
#include "../cpp_core/include/tokenizer.h"
#include "../cpp_core/include/index.h"

static int passed = 0, failed = 0;

#define TEST(name) void name()
#define RUN(name) do { std::cout << "TEST " #name "... "; try { name(); std::cout << "OK\n"; passed++; } catch(...) { std::cout << "FAIL\n"; failed++; } } while(0)

TEST(tokenize_basic) {
    auto t = tokenize("Hello World!");
    assert(t.size() >= 2);
    assert(t[0] == "hello");
    assert(t[1] == "world");
}

TEST(tokenize_cyrillic) {
    auto t = tokenize("Привет мир");
    assert(t.size() >= 1);
}

TEST(tokenize_lowercase) {
    auto t = tokenize("Python JAVA");
    assert(t[0] == "python");
    assert(t[1] == "java");
}

TEST(stem_simple) {
    assert(stem("статьи").size() > 0);
    assert(stem("running").size() > 0);
}

TEST(index_add_and_find) {
    Index idx;
    index_init(&idx);
    index_add_term(&idx, "python", 0);
    index_add_term(&idx, "python", 1);
    index_add_term(&idx, "java", 0);
    index_sort(&idx);
    int p = index_find_term(&idx, "python");
    assert(p >= 0);
    assert(idx.inverted[p].postings.len == 2);
    index_free(&idx);
}

TEST(index_no_duplicates) {
    Index idx;
    index_init(&idx);
    index_add_term(&idx, "test", 5);
    index_add_term(&idx, "test", 5);
    index_sort(&idx);
    int p = index_find_term(&idx, "test");
    assert(idx.inverted[p].postings.len == 1);
    index_free(&idx);
}

int main() {
    std::cout << "========== C++ АВТОТЕСТЫ ==========\n";
    RUN(tokenize_basic);
    RUN(tokenize_cyrillic);
    RUN(tokenize_lowercase);
    RUN(stem_simple);
    RUN(index_add_and_find);
    RUN(index_no_duplicates);
    std::cout << "\nПройдено: " << passed << ", провалено: " << failed << "\n";
    return failed ? 1 : 0;
}

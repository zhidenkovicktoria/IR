#pragma once
#include <cstdint>
#include <cstddef>

// Простые динамические структуры без STL для индекса

struct String {
    char* data;
    size_t len;
    size_t cap;
};

struct IntArray {
    uint32_t* data;
    size_t len;
    size_t cap;
};

struct TermEntry {
    String term;
    IntArray postings;
};

struct ForwardEntry {
    uint32_t id;
    String title;
    String path;
};

struct Index {
    ForwardEntry* forward;
    size_t forward_count;
    TermEntry* inverted;
    size_t inverted_count;
    size_t inverted_cap;
    uint32_t* hash;      // только на время построения, не пишется в файл
    size_t hash_cap;
};

// Функции работы со строками и массивами
void string_init(String* s);
void string_free(String* s);
void string_append(String* s, const char* str, size_t n);
void string_set(String* s, const char* str);

void intarray_init(IntArray* a);
void intarray_free(IntArray* a);
void intarray_push(IntArray* a, uint32_t v);
void intarray_sort(IntArray* a);

void index_init(Index* idx);
void index_free(Index* idx);
void index_add_term(Index* idx, const char* term, uint32_t doc_id);
void index_sort(Index* idx);
int index_find_term(const Index* idx, const char* term); // бинарный поиск, -1 если нет

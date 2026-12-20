#include "index.h"
#include <cstdlib>
#include <cstring>
#include <cstdio>

void string_init(String* s) {
    s->data = nullptr;
    s->len = 0;
    s->cap = 0;
}

void string_free(String* s) {
    free(s->data);
    s->data = nullptr;
    s->len = s->cap = 0;
}

void string_append(String* s, const char* str, size_t n) {
    if (s->len + n + 1 > s->cap) {
        size_t new_cap = s->cap ? s->cap * 2 : 16;
        while (new_cap < s->len + n + 1) new_cap *= 2;
        s->data = (char*)realloc(s->data, new_cap);
        s->cap = new_cap;
    }
    memcpy(s->data + s->len, str, n);
    s->len += n;
    s->data[s->len] = '\0';
}

void string_set(String* s, const char* str) {
    string_free(s);
    string_init(s);
    if (str) string_append(s, str, strlen(str));
}

void intarray_init(IntArray* a) {
    a->data = nullptr;
    a->len = a->cap = 0;
}

void intarray_free(IntArray* a) {
    free(a->data);
    a->data = nullptr;
    a->len = a->cap = 0;
}

void intarray_push(IntArray* a, uint32_t v) {
    if (a->len + 1 > a->cap) {
        size_t new_cap = a->cap ? a->cap * 2 : 8;
        a->data = (uint32_t*)realloc(a->data, new_cap * sizeof(uint32_t));
        a->cap = new_cap;
    }
    a->data[a->len++] = v;
}

static int cmp_uint(const void* a, const void* b) {
    uint32_t x = *(const uint32_t*)a;
    uint32_t y = *(const uint32_t*)b;
    return (x > y) - (x < y);
}

void intarray_sort(IntArray* a) {
    if (a->len > 1)
        qsort(a->data, a->len, sizeof(uint32_t), cmp_uint);
}

void index_init(Index* idx) {
    idx->forward = nullptr;
    idx->forward_count = 0;
    idx->inverted = nullptr;
    idx->inverted_count = 0;
    idx->inverted_cap = 0;
}

void index_free(Index* idx) {
    for (size_t i = 0; i < idx->forward_count; i++) {
        string_free(&idx->forward[i].title);
        string_free(&idx->forward[i].path);
    }
    free(idx->forward);
    for (size_t i = 0; i < idx->inverted_count; i++) {
        string_free(&idx->inverted[i].term);
        intarray_free(&idx->inverted[i].postings);
    }
    free(idx->inverted);
    index_init(idx);
}

void index_add_term(Index* idx, const char* term, uint32_t doc_id) {
    // Линейный поиск (для малого числа термов; после sort будет бинарный)
    for (size_t i = 0; i < idx->inverted_count; i++) {
        if (strcmp(idx->inverted[i].term.data, term) == 0) {
            // Проверяем, нет ли уже этого doc_id
            for (size_t j = 0; j < idx->inverted[i].postings.len; j++) {
                if (idx->inverted[i].postings.data[j] == doc_id) return;
            }
            intarray_push(&idx->inverted[i].postings, doc_id);
            return;
        }
    }
    // Новый терм
    if (idx->inverted_count + 1 > idx->inverted_cap) {
        size_t new_cap = idx->inverted_cap ? idx->inverted_cap * 2 : 64;
        idx->inverted = (TermEntry*)realloc(idx->inverted, new_cap * sizeof(TermEntry));
        idx->inverted_cap = new_cap;
    }
    TermEntry* e = &idx->inverted[idx->inverted_count++];
    string_init(&e->term);
    string_set(&e->term, term);
    intarray_init(&e->postings);
    intarray_push(&e->postings, doc_id);
}

static int cmp_term(const void* a, const void* b) {
    const TermEntry* x = (const TermEntry*)a;
    const TermEntry* y = (const TermEntry*)b;
    return strcmp(x->term.data, y->term.data);
}

void index_sort(Index* idx) {
    if (idx->inverted_count > 1)
        qsort(idx->inverted, idx->inverted_count, sizeof(TermEntry), cmp_term);
    for (size_t i = 0; i < idx->inverted_count; i++)
        intarray_sort(&idx->inverted[i].postings);
}

int index_find_term(const Index* idx, const char* term) {
    int lo = 0, hi = (int)idx->inverted_count - 1;
    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        int cmp = strcmp(idx->inverted[mid].term.data, term);
        if (cmp == 0) return mid;
        if (cmp < 0) lo = mid + 1;
        else hi = mid - 1;
    }
    return -1;
}

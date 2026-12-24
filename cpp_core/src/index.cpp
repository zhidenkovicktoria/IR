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
    idx->hash = nullptr;
    idx->hash_cap = 0;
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
    free(idx->hash);
    index_init(idx);
}

static uint32_t hash_str(const char* s) {
    uint32_t h = 2166136261u;
    for (const unsigned char* p = (const unsigned char*)s; *p; ++p) {
        h ^= *p;
        h *= 16777619u;
    }
    return h;
}

static void hash_rebuild(Index* idx, size_t new_cap) {
    uint32_t* h = (uint32_t*)malloc(new_cap * sizeof(uint32_t));
    for (size_t i = 0; i < new_cap; i++) h[i] = UINT32_MAX;
    uint32_t mask = (uint32_t)new_cap - 1;
    for (size_t i = 0; i < idx->inverted_count; i++) {
        uint32_t slot = hash_str(idx->inverted[i].term.data) & mask;
        while (h[slot] != UINT32_MAX) slot = (slot + 1) & mask;
        h[slot] = (uint32_t)i;
    }
    free(idx->hash);
    idx->hash = h;
    idx->hash_cap = new_cap;
}

static int hash_find(Index* idx, const char* term) {
    if (!idx->hash_cap) return -1;
    uint32_t mask = (uint32_t)idx->hash_cap - 1;
    uint32_t slot = hash_str(term) & mask;
    while (idx->hash[slot] != UINT32_MAX) {
        uint32_t id = idx->hash[slot];
        if (strcmp(idx->inverted[id].term.data, term) == 0) return (int)id;
        slot = (slot + 1) & mask;
    }
    return -1;
}

void index_add_term(Index* idx, const char* term, uint32_t doc_id) {
    if (idx->hash_cap == 0 || (idx->inverted_count + 1) * 10 > idx->hash_cap * 7)
        hash_rebuild(idx, idx->hash_cap ? idx->hash_cap * 2 : 1024);

    int found = hash_find(idx, term);
    if (found >= 0) {
        IntArray* p = &idx->inverted[found].postings;
        if (p->len && p->data[p->len - 1] == doc_id) return;
        intarray_push(p, doc_id);
        return;
    }

    if (idx->inverted_count + 1 > idx->inverted_cap) {
        size_t new_cap = idx->inverted_cap ? idx->inverted_cap * 2 : 64;
        idx->inverted = (TermEntry*)realloc(idx->inverted, new_cap * sizeof(TermEntry));
        idx->inverted_cap = new_cap;
    }
    uint32_t id = (uint32_t)idx->inverted_count++;
    TermEntry* e = &idx->inverted[id];
    string_init(&e->term);
    string_set(&e->term, term);
    intarray_init(&e->postings);
    intarray_push(&e->postings, doc_id);

    uint32_t mask = (uint32_t)idx->hash_cap - 1;
    uint32_t slot = hash_str(term) & mask;
    while (idx->hash[slot] != UINT32_MAX) slot = (slot + 1) & mask;
    idx->hash[slot] = id;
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
    free(idx->hash);
    idx->hash = nullptr;
    idx->hash_cap = 0;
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

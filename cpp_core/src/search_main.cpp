#include "index.h"
#include "tokenizer.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <set>
#include <vector>

// Загрузка индекса (упрощённо, только inverted для поиска)
static Index* load_index(const char* path) {
    FILE* f = fopen(path, "rb");
    if (!f) return nullptr;
    char magic[4];
    fread(magic, 1, 4, f);
    if (memcmp(magic, "BIDX", 4) != 0) { fclose(f); return nullptr; }
    uint16_t ver; fread(&ver, 2, 1, f);
    uint32_t nd, nt;
    fread(&nd, 4, 1, f);
    fread(&nt, 4, 1, f);
    fseek(f, 16, SEEK_CUR); // reserved

    Index* idx = (Index*)calloc(1, sizeof(Index));
    index_init(idx);
    idx->forward = (ForwardEntry*)calloc(nd, sizeof(ForwardEntry));
    idx->forward_count = nd;
    for (uint32_t i = 0; i < nd; i++) {
        fread(&idx->forward[i].id, 4, 1, f);
        uint16_t tl; fread(&tl, 2, 1, f);
        char* tbuf = (char*)malloc(tl + 1);
        fread(tbuf, 1, tl, f); tbuf[tl] = 0;
        string_init(&idx->forward[i].title);
        string_set(&idx->forward[i].title, tbuf);
        free(tbuf);
        uint16_t pl; fread(&pl, 2, 1, f);
        char* pbuf = (char*)malloc(pl + 1);
        fread(pbuf, 1, pl, f); pbuf[pl] = 0;
        string_init(&idx->forward[i].path);
        string_set(&idx->forward[i].path, pbuf);
        free(pbuf);
    }
    idx->inverted = (TermEntry*)calloc(nt, sizeof(TermEntry));
    idx->inverted_count = nt;
    for (uint32_t i = 0; i < nt; i++) {
        uint16_t tl; fread(&tl, 2, 1, f);
        char* tbuf = (char*)malloc(tl + 1);
        fread(tbuf, 1, tl, f); tbuf[tl] = 0;
        string_init(&idx->inverted[i].term);
        string_set(&idx->inverted[i].term, tbuf);
        free(tbuf);
        uint32_t pc; fread(&pc, 4, 1, f);
        intarray_init(&idx->inverted[i].postings);
        for (uint32_t j = 0; j < pc; j++) {
            uint32_t d; fread(&d, 4, 1, f);
            intarray_push(&idx->inverted[i].postings, d);
        }
    }
    fclose(f);
    return idx;
}

// Простой булев поиск (поддержка && || ! и скобок — базовая)
static std::set<uint32_t> get_postings(const Index* idx, const std::string& term) {
    std::set<uint32_t> s;
    std::string st = stem(term);
    int pos = index_find_term(idx, st.c_str());
    if (pos >= 0) {
        for (size_t i = 0; i < idx->inverted[pos].postings.len; i++)
            s.insert(idx->inverted[pos].postings.data[i]);
    }
    return s;
}

int main(int argc, char** argv) {
    if (argc < 2) {
        fprintf(stderr, "Использование: %s <index.bin>\n", argv[0]);
        return 1;
    }
    Index* idx = load_index(argv[1]);
    if (!idx) { fprintf(stderr, "Не удалось загрузить индекс\n"); return 1; }
    printf("Индекс загружен: %zu док., %zu термов\n", idx->forward_count, idx->inverted_count);

    char line[1024];
    while (fgets(line, sizeof(line), stdin)) {
        // Убираем \n
        line[strcspn(line, "\n")] = 0;
        if (!line[0]) continue;

        // Очень простой парсер: разбиваем по пробелам, поддерживаем && || !
        // Для полноценного — рекурсивный спуск (здесь базовая версия)
        std::set<uint32_t> result;
        bool first = true;
        char* tok = strtok(line, " \t");
        std::string op = "&&";
        while (tok) {
            std::string t = tok;
            if (t == "&&" || t == "||") { op = t; tok = strtok(nullptr, " \t"); continue; }
            bool neg = false;
            if (t[0] == '!') { neg = true; t = t.substr(1); }
            auto ps = get_postings(idx, t);
            if (neg) {
                std::set<uint32_t> all;
                for (size_t i = 0; i < idx->forward_count; i++) all.insert(i);
                for (auto d : ps) all.erase(d);
                ps = all;
            }
            if (first) { result = ps; first = false; }
            else if (op == "&&") {
                std::set<uint32_t> inter;
                for (auto d : result) if (ps.count(d)) inter.insert(d);
                result = inter;
            } else {
                for (auto d : ps) result.insert(d);
            }
            tok = strtok(nullptr, " \t");
        }
        printf("Найдено: %zu\n", result.size());
        int shown = 0;
        for (auto d : result) {
            if (shown++ >= 10) { printf("  ...\n"); break; }
            printf("  [%u] %s\n", d, idx->forward[d].title.data);
        }
        printf("\n");
    }
    index_free(idx);
    free(idx);
    return 0;
}

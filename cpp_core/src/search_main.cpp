#include "index.h"
#include "tokenizer.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <set>
#include <vector>
#include <sstream>

static Index* load_index(const char* path) {
    FILE* f = fopen(path, "rb");
    if (!f) return nullptr;
    char magic[4];
    if (fread(magic, 1, 4, f) != 4 || memcmp(magic, "BIDX", 4) != 0) { fclose(f); return nullptr; }
    uint16_t ver; fread(&ver, 2, 1, f);
    uint32_t nd, nt;
    fread(&nd, 4, 1, f);
    fread(&nt, 4, 1, f);
    fseek(f, 16, SEEK_CUR);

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

// Рекурсивный парсер: приоритет ! > &&/пробел > ||
struct Parser {
    const Index* idx;
    std::vector<std::string> tokens;
    size_t pos = 0;
    std::set<uint32_t> all_docs;

    std::string peek() { return pos < tokens.size() ? tokens[pos] : ""; }
    std::string consume() { return pos < tokens.size() ? tokens[pos++] : ""; }

    std::set<uint32_t> parse_or() {
        auto left = parse_and();
        while (peek() == "||") {
            consume();
            auto right = parse_and();
            for (auto d : right) left.insert(d);
        }
        return left;
    }

    std::set<uint32_t> parse_and() {
        auto left = parse_not();
        while (!peek().empty() && peek() != "||" && peek() != ")") {
            if (peek() == "&&") consume();
            auto right = parse_not();
            std::set<uint32_t> inter;
            for (auto d : left) if (right.count(d)) inter.insert(d);
            left = std::move(inter);
        }
        return left;
    }

    std::set<uint32_t> parse_not() {
        if (peek() == "!") {
            consume();
            auto op = parse_not();
            std::set<uint32_t> res = all_docs;
            for (auto d : op) res.erase(d);
            return res;
        }
        return parse_primary();
    }

    std::set<uint32_t> parse_primary() {
        if (peek() == "(") {
            consume();
            auto res = parse_or();
            if (peek() == ")") consume();
            return res;
        }
        std::string t = consume();
        if (t.empty()) return {};
        return get_postings(idx, t);
    }
};

static std::vector<std::string> tokenize_query(const std::string& q) {
    std::vector<std::string> toks;
    std::string s = q;
    for (char& c : s) if (c >= 'A' && c <= 'Z') c += 32;
    // вставляем пробелы вокруг операторов
    std::string tmp;
    for (size_t i = 0; i < s.size(); ) {
        if (s.compare(i, 2, "&&") == 0) { tmp += " && "; i += 2; }
        else if (s.compare(i, 2, "||") == 0) { tmp += " || "; i += 2; }
        else if (s[i] == '!' || s[i] == '(' || s[i] == ')') { tmp += ' '; tmp += s[i]; tmp += ' '; i++; }
        else { tmp += s[i++]; }
    }
    std::istringstream iss(tmp);
    std::string tok;
    while (iss >> tok) toks.push_back(tok);
    return toks;
}

int main(int argc, char** argv) {
    if (argc < 2) {
        fprintf(stderr, "Использование: %s <index.bin>\n", argv[0]);
        return 1;
    }
    Index* idx = load_index(argv[1]);
    if (!idx) { fprintf(stderr, "Не удалось загрузить индекс\n"); return 1; }
    printf("Индекс загружен: %zu документов, %zu термов\n", idx->forward_count, idx->inverted_count);
    fprintf(stderr, "Введите запросы (по одному на строку). Ctrl+D для выхода.\n");

    char line[2048];
    while (fgets(line, sizeof(line), stdin)) {
        line[strcspn(line, "\n")] = 0;
        if (!line[0]) continue;

        Parser p;
        p.idx = idx;
        p.tokens = tokenize_query(line);
        for (size_t i = 0; i < idx->forward_count; i++) p.all_docs.insert(i);
        p.pos = 0;

        auto result = p.parse_or();
        printf("Запрос: %s\nНайдено: %zu\n", line, result.size());
        int shown = 0;
        for (auto d : result) {
            if (shown++ >= 15) { printf("  ... и ещё %zu\n", result.size() - 15); break; }
            printf("  [%u] %s\n", d, idx->forward[d].title.data);
        }
        printf("\n");
    }
    index_free(idx);
    free(idx);
    return 0;
}

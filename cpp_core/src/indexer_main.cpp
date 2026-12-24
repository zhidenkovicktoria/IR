#include "index.h"
#include "tokenizer.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dirent.h>
#include <sys/stat.h>

static char* read_file(const char* path, size_t* out_size) {
    FILE* f = fopen(path, "rb");
    if (!f) return nullptr;
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    char* buf = (char*)malloc(sz + 1);
    fread(buf, 1, sz, f);
    buf[sz] = '\0';
    fclose(f);
    if (out_size) *out_size = sz;
    return buf;
}

static void build_from_dir(Index* idx, const char* dirpath) {
    DIR* d = opendir(dirpath);
    if (!d) { perror("opendir"); return; }
    struct dirent* ent;
    uint32_t doc_id = (uint32_t)idx->forward_count;
    while ((ent = readdir(d))) {
        if (ent->d_name[0] == '.') continue;
        char path[1024];
        snprintf(path, sizeof(path), "%s/%s", dirpath, ent->d_name);
        struct stat st;
        if (stat(path, &st) != 0 || !S_ISREG(st.st_mode)) continue;
        if (!strstr(ent->d_name, ".txt")) continue;

        size_t sz;
        char* text = read_file(path, &sz);
        if (!text) continue;

        auto tokens = tokenize(std::string(text));
        free(text);

        // Forward
        idx->forward = (ForwardEntry*)realloc(idx->forward, (doc_id + 1) * sizeof(ForwardEntry));
        idx->forward[doc_id].id = doc_id;
        string_init(&idx->forward[doc_id].title);
        string_set(&idx->forward[doc_id].title, ent->d_name);
        string_init(&idx->forward[doc_id].path);
        string_set(&idx->forward[doc_id].path, path);
        idx->forward_count = doc_id + 1;

        for (const auto& t : tokens) {
            std::string s = stem(t);
            index_add_term(idx, s.c_str(), doc_id);
        }
        doc_id++;
        if (doc_id % 500 == 0) {
            printf("Обработано документов: %u\n", doc_id);
            fflush(stdout);
        }
    }
    closedir(d);
    printf("Всего документов: %u\n", doc_id);
    index_sort(idx);
}

static void write_index(const Index* idx, const char* outpath) {
    FILE* f = fopen(outpath, "wb");
    if (!f) { perror("fopen"); return; }
    fwrite("BIDX", 1, 4, f);
    uint16_t ver = 1;
    fwrite(&ver, 2, 1, f);
    uint32_t nd = idx->forward_count;
    uint32_t nt = idx->inverted_count;
    fwrite(&nd, 4, 1, f);
    fwrite(&nt, 4, 1, f);
    char reserved[16] = {0};
    fwrite(reserved, 1, 16, f);

    for (size_t i = 0; i < idx->forward_count; i++) {
        fwrite(&idx->forward[i].id, 4, 1, f);
        uint16_t tl = idx->forward[i].title.len;
        fwrite(&tl, 2, 1, f);
        fwrite(idx->forward[i].title.data, 1, tl, f);
        uint16_t pl = idx->forward[i].path.len;
        fwrite(&pl, 2, 1, f);
        fwrite(idx->forward[i].path.data, 1, pl, f);
    }
    for (size_t i = 0; i < idx->inverted_count; i++) {
        uint16_t tl = idx->inverted[i].term.len;
        fwrite(&tl, 2, 1, f);
        fwrite(idx->inverted[i].term.data, 1, tl, f);
        uint32_t pc = idx->inverted[i].postings.len;
        fwrite(&pc, 4, 1, f);
        fwrite(idx->inverted[i].postings.data, 4, pc, f);
    }
    fclose(f);
    printf("Индекс записан: %s (%u док., %u термов)\n", outpath, nd, nt);
}

int main(int argc, char** argv) {
    if (argc < 3) {
        fprintf(stderr, "Использование: %s <директория_txt> [ещё_директории...] <index.bin>\n", argv[0]);
        return 1;
    }
    Index idx;
    index_init(&idx);
    for (int i = 1; i < argc - 1; i++)
        build_from_dir(&idx, argv[i]);
    write_index(&idx, argv[argc - 1]);
    index_free(&idx);
    return 0;
}

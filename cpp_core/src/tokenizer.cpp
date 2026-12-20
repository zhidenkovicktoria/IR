#include "tokenizer.h"
#include <cctype>
#include <algorithm>
#include <cstring>

static bool is_token_char(unsigned char c) {
    return std::isalnum(c) || c == '-' || c == '\'';
}

std::vector<std::string> tokenize(const std::string& text) {
    std::vector<std::string> tokens;
    std::string cur;
    for (unsigned char c : text) {
        char lower = std::tolower(c);
        if (is_token_char(lower)) {
            cur.push_back(lower);
        } else {
            if (cur.size() >= 2) tokens.push_back(cur);
            cur.clear();
        }
    }
    if (cur.size() >= 2) tokens.push_back(cur);
    return tokens;
}

static const char* RU_SUFFIXES[] = {
    "иями", "ями", "ами", "ого", "ему", "ыми", "ими", "ей", "ий", "ый",
    "ой", "ая", "ое", "ов", "ев", "ия", "ам", "ям", "а", "я", "о", "е", "и", nullptr
};
static const char* EN_SUFFIXES[] = {
    "ing", "ed", "es", "ly", "er", "or", "ion", "tion", "ness", nullptr
};

static bool ends_with(const std::string& s, const char* suf) {
    size_t n = strlen(suf);
    return s.size() >= n && s.compare(s.size() - n, n, suf) == 0;
}

static bool has_cyrillic(const std::string& s) {
    for (unsigned char c : s) {
        // упрощённо: байты UTF-8 кириллицы
        if (c >= 0xD0 && c <= 0xD1) return true;
    }
    return false;
}

std::string stem(const std::string& token) {
    if (token.size() <= 3) return token;
    const char** suffixes = has_cyrillic(token) ? RU_SUFFIXES : EN_SUFFIXES;
    for (int i = 0; suffixes[i]; i++) {
        if (ends_with(token, suffixes[i]) && token.size() - strlen(suffixes[i]) >= 3) {
            return token.substr(0, token.size() - strlen(suffixes[i]));
        }
    }
    return token;
}

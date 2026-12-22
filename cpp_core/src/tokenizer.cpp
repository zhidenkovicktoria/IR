#include "tokenizer.h"
#include <cctype>
#include <algorithm>
#include <cstring>

static bool is_token_char(unsigned char c) {
    // ASCII alnum, hyphen, apostrophe, or UTF-8 continuation / Cyrillic lead
    if (std::isalnum(c) || c == '-' || c == '\'') return true;
    if (c >= 0xC0) return true;  // UTF-8 multibyte (кириллица и др.)
    return false;
}

std::vector<std::string> tokenize(const std::string& text) {
    std::vector<std::string> tokens;
    std::string cur;
    for (size_t i = 0; i < text.size(); ) {
        unsigned char c = text[i];
        if (c < 0x80) {
            char lower = std::tolower(c);
            if (std::isalnum(lower) || lower == '-' || lower == '\'') {
                cur.push_back(lower);
            } else {
                if (cur.size() >= 2) tokens.push_back(cur);
                cur.clear();
            }
            i++;
        } else {
            // UTF-8 sequence — считаем частью токена (кириллица)
            cur.push_back(c);
            if ((c & 0xE0) == 0xC0 && i+1 < text.size()) { cur.push_back(text[++i]); }
            else if ((c & 0xF0) == 0xE0 && i+2 < text.size()) { cur.push_back(text[++i]); cur.push_back(text[++i]); }
            i++;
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
